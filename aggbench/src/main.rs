//! Benchmark of leanVM's aggregation of leanSPHINCS signatures, as a block builder would run it.
//!
//! One process measures one configuration, so the peak resident memory it reports belongs to it.
//! A batch of `n` signatures is proven as a tree: leaves of at most `leaf` signatures, then nodes of
//! at most `fan_in` children, until one proof is left. leanVM allows one `aggregate` call at a time
//! in a process, so the tree is built sequentially and its time is the sum of its nodes.
//!
//! Each measured iteration writes one JSON line with every node's time, the root proof's size and
//! the times of verifying it, and nothing is averaged here: the analysis reads the lines.

use lean_vm::lean_sphincs::{self, LeanSphincsPublicKey, LeanSphincsSignature, Message};
use lean_vm::{AggregateClaims, AggregateProof, MAX_RECURSIONS, OutputClaims, aggregate, setup};
use std::fmt::Write as _;
use std::io::Write as _;
use std::path::{Path, PathBuf};
use std::time::Instant;

type Signer = (LeanSphincsPublicKey, Message, LeanSphincsSignature);

struct Args {
    n: usize,
    leaf: usize,
    fan_in: usize,
    leaf_rate: usize,
    node_rate: usize,
    iterations: usize,
    warmup: usize,
    verify_iterations: usize,
    cooldown_ms: u64,
    out: PathBuf,
    cache: PathBuf,
    generate_only: bool,
}

fn parse() -> Args {
    let mut args = Args {
        n: 0,
        leaf: 512,
        fan_in: MAX_RECURSIONS,
        leaf_rate: 1,
        node_rate: 1,
        iterations: 5,
        warmup: 1,
        verify_iterations: 30,
        cooldown_ms: 2000,
        out: PathBuf::from("aggbench.jsonl"),
        cache: PathBuf::from("signers"),
        generate_only: false,
    };
    let mut it = std::env::args().skip(1);
    while let Some(flag) = it.next() {
        let mut value = || it.next().unwrap_or_else(|| panic!("{flag} takes a value"));
        match flag.as_str() {
            "--n" => args.n = value().parse().expect("--n"),
            "--leaf" => args.leaf = value().parse().expect("--leaf"),
            "--fan-in" => args.fan_in = value().parse().expect("--fan-in"),
            "--leaf-rate" => args.leaf_rate = value().parse().expect("--leaf-rate"),
            "--node-rate" => args.node_rate = value().parse().expect("--node-rate"),
            "--iterations" => args.iterations = value().parse().expect("--iterations"),
            "--warmup" => args.warmup = value().parse().expect("--warmup"),
            "--verify-iterations" => args.verify_iterations = value().parse().expect("--verify-iterations"),
            "--cooldown-ms" => args.cooldown_ms = value().parse().expect("--cooldown-ms"),
            "--out" => args.out = PathBuf::from(value()),
            "--cache" => args.cache = PathBuf::from(value()),
            "--generate-only" => args.generate_only = true,
            other => panic!("unknown argument {other}"),
        }
    }
    assert!(args.n > 0, "--n is required");
    assert!(args.leaf > 0, "--leaf must be positive");
    assert!((2..=MAX_RECURSIONS).contains(&args.fan_in), "--fan-in is 2 to {MAX_RECURSIONS}");
    args
}

/// Signer `index`: a key of its own, and a message of its own, both derived from the index.
fn make_signer(index: usize) -> Signer {
    let mut secret = [0x5a; lean_sphincs::SECRET_KEY_LEN];
    secret[..8].copy_from_slice(&(index as u64).to_le_bytes());
    let mut message = [0xa5; lean_sphincs::MESSAGE_LEN];
    message[..8].copy_from_slice(&(index as u64).to_be_bytes());
    let public_key = lean_sphincs::key_gen(&secret);
    let signature = lean_sphincs::sign(&secret, &message);
    (public_key, message, signature)
}

const RECORD: usize = lean_sphincs::PUB_KEY_SIZE + lean_sphincs::MESSAGE_LEN + lean_sphincs::SIG_SIZE;

/// The first `n` signers, read from `cache` and extended there when it holds fewer.
fn signers(n: usize, cache: &Path) -> Vec<Signer> {
    std::fs::create_dir_all(cache).expect("cache directory");
    let file = cache.join("lean_sphincs_signers.bin");
    let mut bytes = std::fs::read(&file).unwrap_or_default();
    bytes.truncate(bytes.len() / RECORD * RECORD);
    let have = bytes.len() / RECORD;
    if have < n {
        let started = Instant::now();
        let threads = std::thread::available_parallelism().map_or(1, |t| t.get());
        let missing: Vec<usize> = (have..n).collect();
        let chunk = missing.len().div_ceil(threads);
        let fresh: Vec<Vec<u8>> = std::thread::scope(|scope| {
            let handles: Vec<_> = missing
                .chunks(chunk)
                .map(|indexes| {
                    scope.spawn(move || {
                        let mut out = Vec::with_capacity(indexes.len() * RECORD);
                        for &index in indexes {
                            let (public_key, message, signature) = make_signer(index);
                            out.extend_from_slice(&public_key.to_bytes());
                            out.extend_from_slice(&message);
                            out.extend_from_slice(&signature.to_bytes());
                        }
                        out
                    })
                })
                .collect();
            handles.into_iter().map(|h| h.join().expect("signer thread")).collect()
        });
        for part in fresh {
            bytes.extend_from_slice(&part);
        }
        std::fs::write(&file, &bytes).expect("write signer cache");
        eprintln!(
            "generated {} signers in {:.1} s ({} cached)",
            n - have,
            started.elapsed().as_secs_f64(),
            bytes.len() / RECORD
        );
    }
    bytes
        .chunks_exact(RECORD)
        .take(n)
        .map(|record| {
            let (public_key, rest) = record.split_at(lean_sphincs::PUB_KEY_SIZE);
            let (message, signature) = rest.split_at(lean_sphincs::MESSAGE_LEN);
            let signer: Signer = (
                LeanSphincsPublicKey::from_bytes(public_key.try_into().expect("key size")),
                message.try_into().expect("message size"),
                LeanSphincsSignature::from_bytes(signature.try_into().expect("signature size")),
            );
            signer
        })
        .collect()
}

/// The process's peak resident set size in bytes.
fn peak_rss_bytes() -> u64 {
    // SAFETY: `getrusage` fills the struct it is given and reads nothing else.
    let usage = unsafe {
        let mut usage: libc::rusage = std::mem::zeroed();
        libc::getrusage(libc::RUSAGE_SELF, &mut usage);
        usage
    };
    let max = usage.ru_maxrss as u64;
    // macOS reports bytes, Linux kilobytes.
    if cfg!(target_os = "macos") { max } else { max * 1024 }
}

struct Run {
    leaf_seconds: Vec<f64>,
    node_seconds: Vec<Vec<f64>>,
    leaf_proof_bytes: Vec<usize>,
    proof: AggregateProof,
    claims: AggregateClaims,
}

/// Proves `signers` as one tree and returns its root.
fn prove_tree(signers: &[Signer], args: &Args) -> Run {
    let mut leaf_seconds = Vec::new();
    let mut leaf_proof_bytes = Vec::new();
    let mut level: Vec<(AggregateClaims, AggregateProof)> = Vec::new();
    for leaf in signers.chunks(args.leaf) {
        let started = Instant::now();
        let node = aggregate(&[], vec![], leaf.to_vec(), None, OutputClaims::All, args.leaf_rate).expect("leaf proves");
        leaf_seconds.push(started.elapsed().as_secs_f64());
        leaf_proof_bytes.push(node.1.to_bytes().len());
        level.push(node);
    }
    let mut node_seconds = Vec::new();
    while level.len() > 1 {
        let mut next = Vec::new();
        let mut seconds = Vec::new();
        for children in level.chunks(args.fan_in) {
            let started = Instant::now();
            let node =
                aggregate(children, vec![], vec![], None, OutputClaims::All, args.node_rate).expect("node proves");
            seconds.push(started.elapsed().as_secs_f64());
            next.push(node);
        }
        node_seconds.push(seconds);
        level = next;
    }
    let (claims, proof) = level.pop().expect("a tree has a root");
    Run {
        leaf_seconds,
        node_seconds,
        leaf_proof_bytes,
        proof,
        claims,
    }
}

fn json_floats(values: &[f64]) -> String {
    let mut out = String::from("[");
    for (i, value) in values.iter().enumerate() {
        if i > 0 {
            out.push(',');
        }
        write!(out, "{value:.6}").expect("write to a string");
    }
    out.push(']');
    out
}

fn main() {
    let args = parse();
    let signers = signers(args.n, &args.cache);
    if args.generate_only {
        return;
    }
    let started = Instant::now();
    setup();
    let setup_seconds = started.elapsed().as_secs_f64();

    // What a block validator rebuilds from the block: the sorted claims the proof must cover.
    let mut expected = AggregateClaims {
        lean_xmss: vec![],
        lean_sphincs: signers.iter().map(|(public_key, message, _)| (*public_key, *message)).collect(),
        da_commitment: None,
    };
    expected.lean_sphincs.sort();

    // Verifying every signature natively, the work a validator does without aggregation.
    let native_single: Vec<f64> = (0..args.verify_iterations)
        .map(|_| {
            let started = Instant::now();
            for (public_key, message, signature) in &signers {
                assert!(lean_sphincs::verify(public_key, message, signature));
            }
            started.elapsed().as_secs_f64()
        })
        .collect();

    let mut out = std::fs::OpenOptions::new().create(true).append(true).open(&args.out).expect("open --out");
    for iteration in 0..args.warmup + args.iterations {
        std::thread::sleep(std::time::Duration::from_millis(args.cooldown_ms));
        let started = Instant::now();
        let run = prove_tree(&signers, &args);
        let total_seconds = started.elapsed().as_secs_f64();
        assert_eq!(run.claims, expected, "the root covers every signature");
        let proof_bytes = run.proof.to_bytes();
        let verify_seconds: Vec<f64> = (0..args.verify_iterations)
            .map(|_| {
                let started = Instant::now();
                let decoded = AggregateProof::from_bytes(&proof_bytes).expect("the proof decodes");
                assert!(decoded.verify(&expected), "the root verifies");
                started.elapsed().as_secs_f64()
            })
            .collect();
        // A proof must not verify for claims it does not cover.
        let mut other = expected.clone();
        other.lean_sphincs[0].1[31] ^= 1;
        other.lean_sphincs.sort();
        assert!(!run.proof.verify(&other), "a substituted claim is rejected");
        let mut fewer = expected.clone();
        if fewer.lean_sphincs.len() > 1 {
            fewer.lean_sphincs.pop();
            assert!(!run.proof.verify(&fewer), "a missing claim is rejected");
        }

        if iteration < args.warmup {
            continue;
        }
        let nodes: Vec<String> = run.node_seconds.iter().map(|level| json_floats(level)).collect();
        let leaf_bytes: Vec<String> = run.leaf_proof_bytes.iter().map(usize::to_string).collect();
        writeln!(
            out,
            "{{\"n\":{},\"leaf\":{},\"fan_in\":{},\"leaf_rate\":{},\"node_rate\":{},\"prover\":\"{}\",\"threads\":\"{}\",\
             \"iteration\":{},\"total_seconds\":{:.6},\"leaf_seconds\":{},\"node_seconds\":[{}],\"leaf_proof_bytes\":[{}],\
             \"proof_bytes\":{},\"verify_seconds\":{},\"native_verify_all_seconds\":{},\"setup_seconds\":{:.6},\
             \"peak_rss_bytes\":{}}}",
            args.n,
            args.leaf,
            args.fan_in,
            args.leaf_rate,
            args.node_rate,
            if cfg!(feature = "experimental_prover") { "experimental" } else { "stable" },
            std::env::var("LEANVM_NUM_THREADS").unwrap_or_else(|_| "default".into()),
            iteration - args.warmup,
            total_seconds,
            json_floats(&run.leaf_seconds),
            nodes.join(","),
            leaf_bytes.join(","),
            proof_bytes.len(),
            json_floats(&verify_seconds),
            json_floats(&native_single),
            setup_seconds,
            peak_rss_bytes(),
        )
        .expect("write --out");
        eprintln!(
            "n={} leaf={} rates={}/{} iteration {}: {:.3} s, proof {} bytes, verify {:.2} ms",
            args.n,
            args.leaf,
            args.leaf_rate,
            args.node_rate,
            iteration - args.warmup,
            total_seconds,
            proof_bytes.len(),
            verify_seconds.iter().sum::<f64>() / verify_seconds.len() as f64 * 1e3,
        );
    }
}
