# Specifications at the revisions the experiment used

The report cites the specifications as `file.md:LINE`. The files here are the exact texts those
citations refer to: each is byte-identical to the file at the pinned commit of its source (the git
blob hash below is the one the source repository has for that file at that commit). They are not
edited, and they keep their authors' preambles; the authors of each text are those its preamble
lists.

| File here | Document | Source, pinned | Path in the source | Git blob | SHA-256 | Bytes |
|---|---|---|---|---|---|---|
| [`alt1-eip-8504.md`](alt1-eip-8504.md) | Alternative 1: EIP-8504, "Proof frames for leanSPHINCS signatures" | `ethereum/EIPs`, [pull request 12672](https://github.com/ethereum/EIPs/pull/12672), head [`96da3c17047ad31608c40bfe75049db78dc4417d`](https://github.com/ethereum/EIPs/blob/96da3c17047ad31608c40bfe75049db78dc4417d/EIPS/eip-8504.md) | `EIPS/eip-8504.md` | `d5b17df22eaa7a1b705985e76d41378ed12ec712` | `c2e898c21ecc94342e4fbe3490591c01027b91852dabfc1cbaf0c50ae02d976b` | 41,342 |
| [`alt2-eip-8141.md`](alt2-eip-8141.md) | Alternative 2: "Update EIP-8141: Add PROOF frame mode", a rewrite of EIP-8141 | `ethereum/EIPs`, [pull request 12714](https://github.com/ethereum/EIPs/pull/12714), head [`9c7074e01b8698e057aa46363761a902f4e3edd8`](https://github.com/ethereum/EIPs/blob/9c7074e01b8698e057aa46363761a902f4e3edd8/EIPS/eip-8141.md) | `EIPS/eip-8141.md` | `34c100b527b88e46de9991478c48c3263c626bb1` | `76c22e4eb9f64ad01a12a0dc39907cc37073e11a9ed60aae8c01c0afc19dd9d1` | 143,525 |
| not redistributed (see below) | Alternative 3: "Signature list, not proof frames: how 8141 can carry leanSPHINCS, leanPCS and ML-DSA", a design note | [HackMD](https://hackmd.io/@Nerolation/BJEQraRAGe), downloaded 2026-11-26 | the note's Markdown download | n/a | `b51cc9af7446ac7b17a121fd04c97945d1d424321a6a6c858c2ef47636683728` | 6,934 |
| [`alt4-eip-8141.md`](alt4-eip-8141.md) | Alternative 4: "Declarative claims, segregated witnesses, and HASCLAIM", a rewrite of EIP-8141 | `kevaundray/EIPs`, [pull request 7](https://github.com/kevaundray/EIPs/pull/7), head [`787a376141d35b76649be724df8ee629918651c7`](https://github.com/kevaundray/EIPs/blob/787a376141d35b76649be724df8ee629918651c7/EIPS/eip-8141.md) | `EIPS/eip-8141.md` | `431c6ba14f059923af8aca650c4dac56c028f804` | `dc99b49483e867fa2c3e77ff283aff647676ce716cad2620573fd8a4f344c05c` | 142,137 |
| [`eip-8288.md`](eip-8288.md) | EIP-8288, "In-mempool signature and proof aggregation" | `ethereum/EIPs`, branch `master` at [`ade9e9cab7e148bba4cd293f916a4a189cd7a8aa`](https://github.com/ethereum/EIPs/blob/ade9e9cab7e148bba4cd293f916a4a189cd7a8aa/EIPS/eip-8288.md) | `EIPS/eip-8288.md` | `af597a56d3ffe250f8cb64a313fda0159ffc327c` | `0536c4333e5ee8b16bd4dd13a8dfac33f9fa66defc0cd1a2ecabaedf40c9c7c2` | 44,757 |
| [`eip-8141.md`](eip-8141.md) | EIP-8141, "Frame Transaction", the text that Alternatives 1 and 3 extend | `ethereum/EIPs`, branch `master` at [`ade9e9cab7e148bba4cd293f916a4a189cd7a8aa`](https://github.com/ethereum/EIPs/blob/ade9e9cab7e148bba4cd293f916a4a189cd7a8aa/EIPS/eip-8141.md) | `EIPS/eip-8141.md` | `9bc38a368881fa52e1a1a9970274e6511874d13f` | `1c0fe44b0829f587a20c2e7575b55498f579a17b92d683bb73be94395ea16639` | 119,432 |
| [`leanpcs-draft.md`](leanpcs-draft.md) | leanPCS draft | `leanEthereum/leanPCS` at [`38432076ad4b8154f427f4e0eb851e8f799d8dc3`](https://github.com/leanEthereum/leanPCS/blob/38432076ad4b8154f427f4e0eb851e8f799d8dc3/eip-draft_leanPCS.md) | `eip-draft_leanPCS.md` | `e9244bc70f1252611a51928b35a413c7a2d1cb24` | `021c9fe99c6777247dc8cd4c8f78f9178e67f363358a398da5ec76a0f8e90e3b` | 19,751 |

`SHA256SUMS` has the six hashes in the format of `shasum -a 256 -c`.

## Terms of redistribution

- The six files above each end with a "Copyright" section that waives copyright and related rights
  via CC0. They are redistributed here unchanged under that waiver.
- The note of Alternative 3 states no licence, so its text is not redistributed. What is preserved
  is what identifies the snapshot the report cites: the title, the address, the date of the
  download, its length and its SHA-256 (also in `alt3-signature-list.md.sha256`). A copy saved
  from the address as `alt3-signature-list.md` can be checked with
  `shasum -a 256 -c alt3-signature-list.md.sha256`. On 2026-11-26 the Markdown download of the note
  (the address followed by `/download`) still had that hash. The address is not a permanent link:
  the note can change, and the hash is what says whether a copy is the cited one.

## Cryptographic library

leanSPHINCS verification and the aggregation prover come from leanVM at revision
[`92a97c919b2f2d6fe09853090b6b23f781ecec07`](https://github.com/leanEthereum/leanVM/tree/92a97c919b2f2d6fe09853090b6b23f781ecec07)
(crates `lean_sphincs` and `lean_vm`), the same revision on every branch and in `aggbench/`.

## Checking a snapshot against its source

```sh
# The blob hash that git computes for a file here equals the one of the source at the pinned commit.
git hash-object specs/alt1-eip-8504.md
git ls-tree 96da3c17047ad31608c40bfe75049db78dc4417d EIPS/eip-8504.md   # in a clone of the source
```
