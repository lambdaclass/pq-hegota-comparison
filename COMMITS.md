# Commits, trees and revisions

Every commit below is signed. A commit that is published in `lambdaclass/ethrex` or `lambdaclass/ethlambda`
has a link, and the link is permanent: it names the commit, not a branch. The branches were pushed as they
were measured, without rebasing, squashing or amending. A hash without a link is a commit of a local working
branch that is not published; each has a published commit with the same tree or the same patch, named beside it.

## ethrex (`lambdaclass/ethrex`)

| What | Branch that holds it | Commit | Tree (link: the files at that commit) | Role |
|---|---|---|---|---|
| Baseline | `bogota-devnet-2` | [`c9d292a4997faec4578598805f13ad04c1566c5d`](https://github.com/lambdaclass/ethrex/commit/c9d292a4997faec4578598805f13ad04c1566c5d) | [`fdeb86cf0ec70ce19895ad0837fc3d9f7465d933`](https://github.com/lambdaclass/ethrex/tree/c9d292a4997faec4578598805f13ad04c1566c5d) | the branch every alternative starts from; regression run of the baseline |
| Rust toolchain 1.97.1, common prerequisite | `eip-8504-proof-frames` | [`f3aac51f9252ddab98264507daccd2176d354296`](https://github.com/lambdaclass/ethrex/commit/f3aac51f9252ddab98264507daccd2176d354296) | [`c7109db7a176ceef9f9e0cbe04bf6733bda6c334`](https://github.com/lambdaclass/ethrex/tree/f3aac51f9252ddab98264507daccd2176d354296) | base of the milestone-1 line counts of Alternatives 1, 3 and 4 |
| Rust toolchain 1.97.1, same tree | `eip-8141-proof-frames` | [`9cfa8b9976deaf0735be43fe417fed95ae0804a9`](https://github.com/lambdaclass/ethrex/commit/9cfa8b9976deaf0735be43fe417fed95ae0804a9) | [`c7109db7a176ceef9f9e0cbe04bf6733bda6c334`](https://github.com/lambdaclass/ethrex/tree/9cfa8b9976deaf0735be43fe417fed95ae0804a9) | base of the milestone-1 line count of Alternative 2 |
| Baseline with the harness | `pqx-base` | [`6cf389db73a59770978188ebc9cd37ad31d01953`](https://github.com/lambdaclass/ethrex/commit/6cf389db73a59770978188ebc9cd37ad31d01953) | [`b587397f57d7964202b3959737338dc5e9f9dbc5`](https://github.com/lambdaclass/ethrex/tree/6cf389db73a59770978188ebc9cd37ad31d01953) | **measured** as the baseline |
| Alternative 1, milestone 1, implementation | `eip-8504-proof-frames` | [`897a4fc9ecd869a8b86e99167fef46404ab1c50b`](https://github.com/lambdaclass/ethrex/commit/897a4fc9ecd869a8b86e99167fef46404ab1c50b) | [`6e779835aa3d0fc7c07cadb62dd522da28734b03`](https://github.com/lambdaclass/ethrex/tree/897a4fc9ecd869a8b86e99167fef46404ab1c50b) | head of the milestone-1 line count; regression run |
| Alternative 1, milestone 1, with the harness | `eip-8504-proof-frames` | [`1b8a96a44bf849b7e5a445e3924724ec527fe465`](https://github.com/lambdaclass/ethrex/commit/1b8a96a44bf849b7e5a445e3924724ec527fe465) | [`6b0f4b3e87d92936746b420d31e2c25bebca4077`](https://github.com/lambdaclass/ethrex/tree/1b8a96a44bf849b7e5a445e3924724ec527fe465) | **measured** for milestone 1 |
| Alternative 1, the IStar fork | `eip-8504-proof-frames` | [`eb4b67bad43d6466fe591e68c69e2ffbbfa9e080`](https://github.com/lambdaclass/ethrex/commit/eb4b67bad43d6466fe591e68c69e2ffbbfa9e080) | [`2507199b7919bf41aa7765089316416ac21c67f4`](https://github.com/lambdaclass/ethrex/tree/eb4b67bad43d6466fe591e68c69e2ffbbfa9e080) | reported apart from the proposal |
| Alternative 1, milestone 2 | `eip-8504-proof-frames` | [`4bf8a36b8d0312aefe4771a943c8817a94067f64`](https://github.com/lambdaclass/ethrex/commit/4bf8a36b8d0312aefe4771a943c8817a94067f64) | [`48505021d477a623f6c8a5a3ae3390ecd4bf4b5e`](https://github.com/lambdaclass/ethrex/tree/4bf8a36b8d0312aefe4771a943c8817a94067f64) | branch tip; **measured** for milestone 2 |
| Alternative 2, milestone 1, implementation | `eip-8141-proof-frames` | [`f9256461acad49df759b354edb2a167585522667`](https://github.com/lambdaclass/ethrex/commit/f9256461acad49df759b354edb2a167585522667) | [`a1d8d1f53521d57def4b63c1b3d919df7ace034b`](https://github.com/lambdaclass/ethrex/tree/f9256461acad49df759b354edb2a167585522667) | head of the milestone-1 line count; regression run |
| Alternative 2, milestone 1, with the harness | `eip-8141-proof-frames` | [`af1dc758683ff2adab621dc75077361ef2978db7`](https://github.com/lambdaclass/ethrex/commit/af1dc758683ff2adab621dc75077361ef2978db7) | [`d4f4ef78b0af831716176769f807434294cc4e94`](https://github.com/lambdaclass/ethrex/tree/af1dc758683ff2adab621dc75077361ef2978db7) | **measured** for milestone 1 |
| Alternative 2, the IStar fork | `eip-8141-proof-frames` | [`cb9d8f67614a3eae1b8d9df61e575b83b62c08cf`](https://github.com/lambdaclass/ethrex/commit/cb9d8f67614a3eae1b8d9df61e575b83b62c08cf) | [`8cedf729db91344ea1a6bd0451fa1a02c77faac4`](https://github.com/lambdaclass/ethrex/tree/cb9d8f67614a3eae1b8d9df61e575b83b62c08cf) | reported apart from the proposal |
| Alternative 2, milestone 2 | `eip-8141-proof-frames` | [`a696cc0dca8c5d0378ccb1ef85ff4c62005f7ef5`](https://github.com/lambdaclass/ethrex/commit/a696cc0dca8c5d0378ccb1ef85ff4c62005f7ef5) | [`bba3fd299182e53d9e122e5272f417a301182a64`](https://github.com/lambdaclass/ethrex/tree/a696cc0dca8c5d0378ccb1ef85ff4c62005f7ef5) | branch tip; **measured** for milestone 2 |
| Alternative 3, milestone 1, implementation | `eip-8141-leansphincs-signature-list` | [`24d7d20cf958517d8dcf3e59a9f03d3fd05dd3d0`](https://github.com/lambdaclass/ethrex/commit/24d7d20cf958517d8dcf3e59a9f03d3fd05dd3d0) | [`a34a35bdaefc29f9f101b2c7191b8059db6b3826`](https://github.com/lambdaclass/ethrex/tree/24d7d20cf958517d8dcf3e59a9f03d3fd05dd3d0) | head of the milestone-1 line count; regression run |
| Alternative 3, milestone 1, with the harness | `eip-8141-leansphincs-signature-list` | [`ba032e3075b62201fe45e9c47b0fa8020ad333a0`](https://github.com/lambdaclass/ethrex/commit/ba032e3075b62201fe45e9c47b0fa8020ad333a0) | [`a68e58fdb1c80ca795796ac3d25dda6a66d4fbfd`](https://github.com/lambdaclass/ethrex/tree/ba032e3075b62201fe45e9c47b0fa8020ad333a0) | **measured** for milestone 1 |
| Alternative 3, the IStar fork | `eip-8141-leansphincs-signature-list` | [`d287a35e2b3500748bb11d5d63063b3350ab13c4`](https://github.com/lambdaclass/ethrex/commit/d287a35e2b3500748bb11d5d63063b3350ab13c4) | [`35807ebc62eb3e2d2a2d01c31f522f7580c485e2`](https://github.com/lambdaclass/ethrex/tree/d287a35e2b3500748bb11d5d63063b3350ab13c4) | reported apart from the proposal |
| Alternative 3, milestone 2 | `eip-8141-leansphincs-signature-list` | [`34401096753994ab35360f34addf6686a38d8c7a`](https://github.com/lambdaclass/ethrex/commit/34401096753994ab35360f34addf6686a38d8c7a) | [`4634c666ec8843b4ff7415bd4bc904012df61a8a`](https://github.com/lambdaclass/ethrex/tree/34401096753994ab35360f34addf6686a38d8c7a) | branch tip; **measured** for milestone 2 |
| Alternative 4, milestone 1, implementation | `eip-8141-segregated-claims` | [`cec6323192984e0d2058ca7c54b52433054f6468`](https://github.com/lambdaclass/ethrex/commit/cec6323192984e0d2058ca7c54b52433054f6468) | [`a39a2f3afedcc0efb99c3221f44f1c8f16def9b6`](https://github.com/lambdaclass/ethrex/tree/cec6323192984e0d2058ca7c54b52433054f6468) | head of the milestone-1 line count; regression run |
| Alternative 4, milestone 1, with the harness | `eip-8141-segregated-claims` | [`4e36b45f5a32cfddeec9a4251365df57f447c972`](https://github.com/lambdaclass/ethrex/commit/4e36b45f5a32cfddeec9a4251365df57f447c972) | [`06079b5212213012e1d5ed128b0abdf140ffc414`](https://github.com/lambdaclass/ethrex/tree/4e36b45f5a32cfddeec9a4251365df57f447c972) | **measured** for milestone 1 |
| Alternative 4, the IStar fork | `eip-8141-segregated-claims` | [`d571e66d71c992ea939987088483a8a7d875a418`](https://github.com/lambdaclass/ethrex/commit/d571e66d71c992ea939987088483a8a7d875a418) | [`5f5444219122eda26a3c2b8d912c2d1826c40fb0`](https://github.com/lambdaclass/ethrex/tree/d571e66d71c992ea939987088483a8a7d875a418) | reported apart from the proposal |
| Alternative 4, milestone 2 | `eip-8141-segregated-claims` | [`95da93b97c8bf41946aaee11a6bc7ef688490568`](https://github.com/lambdaclass/ethrex/commit/95da93b97c8bf41946aaee11a6bc7ef688490568) | [`b556ca11e3d3817839e490da34dadc78d68a2bb8`](https://github.com/lambdaclass/ethrex/tree/95da93b97c8bf41946aaee11a6bc7ef688490568) | branch tip; **measured** for milestone 2 |

## ethrex, working branches

The final branches were built by replaying the commits of these working branches in a linear history.
The tips of the working branches have the same trees as the tips of the final branches, and each fork
commit here has the same patch as the fork commit of the final branch. Some runs recorded the working
commit, which is why the hashes are listed. These branches are not published.

| What | Branch that holds it | Commit | Tree (link: the files at that commit) | Role |
|---|---|---|---|---|
| Alternative 1, milestone 2 | `pqx-a1-m2` | `e9ace61cbb42861af7f29d9269cfd2ff30a1f905` | `48505021d477a623f6c8a5a3ae3390ecd4bf4b5e` | regression run of milestone 2; same tree as `4bf8a36b8` |
| Alternative 2, milestone 2 | `pqx-a2-m2` | `3aeb032dfdc38a83cc6cf0a9d76a26f4b38b4d92` | `bba3fd299182e53d9e122e5272f417a301182a64` | regression run of milestone 2; same tree as `a696cc0dc` |
| Alternative 3, milestone 2 | `pqx-a3-m2` | `44d698aa4f61db80df02e1fdd7a0c416b07fbf41` | `4634c666ec8843b4ff7415bd4bc904012df61a8a` | regression run of milestone 2; same tree as `344010967` |
| Alternative 4, milestone 2 | `pqx-a4-m2` | `3b21a4d25762e025506c29f569bf133d5e868c66` | `b556ca11e3d3817839e490da34dadc78d68a2bb8` | regression run of milestone 2; HEAD when the measured milestone-2 tree was copied; same tree as `95da93b97` |
| Alternative 1, the IStar fork | `pqx-a1-m2` | `d55b5494761f0aacab331aa3760cd2c6be0fb1e7` | `bb7c1427051c8efd39753af61684b5947c9ab80e` | commit on which the fork's lines were counted; same patch as `eb4b67bad` |
| Alternative 2, the IStar fork | `pqx-a2-m2` | `57c26b17f69d8ea62d0e5d2659f429e1a90cf2bd` | `660976e0e3fe11f482a387d18c543f523c29268b` | commit on which the fork's lines were counted; same patch as `cb9d8f676` |
| Alternative 3, the IStar fork | `pqx-a3-m2` | `ee703f6f1dd0bf89c6732da9412ff81c313b0136` | `5db10328d129ef5859f3edc74505f71e23ea19c3` | commit on which the fork's lines were counted; same patch as `d287a35e2` |
| Alternative 4, the IStar fork | `pqx-a4-m2` | `0de02f663803cd4b9e318841c8a3a35cac3cc8dc` | `27d1f8c0ab4e584efe741b3e34fafb3a7380551a` | commit on which the fork's lines were counted; same patch as `d571e66d7` |

## ethlambda (`lambdaclass/ethlambda`)

| What | Branch that holds it | Commit | Tree (link: the files at that commit) | Role |
|---|---|---|---|---|
| Base of every count | `main` | [`30ad953c2035d2651d3bccbcb26b313ade010970`](https://github.com/lambdaclass/ethlambda/commit/30ad953c2035d2651d3bccbcb26b313ade010970) | [`a16c1c32e84db92bda8b4cb6053e74352b08b8ad`](https://github.com/lambdaclass/ethlambda/tree/30ad953c2035d2651d3bccbcb26b313ade010970) | the commit the consensus-client changes are counted against |
| Alternatives 1 and 3, milestone 1: the witness list | `eip-8504-proof-frames` | [`7aef8bd75316078010193684715359b26b5c2be6`](https://github.com/lambdaclass/ethlambda/commit/7aef8bd75316078010193684715359b26b5c2be6) | [`691cd102a382a80b8abf2a01041b9c4e8c89f7ab`](https://github.com/lambdaclass/ethlambda/tree/7aef8bd75316078010193684715359b26b5c2be6) | also the tip of `pq-el-devnet-0` |
| Decoding of the payload by epoch | `eip-8504-proof-frames` | [`a09a4b6f27cfd4f783acfc2c3a7e9172754432ad`](https://github.com/lambdaclass/ethlambda/commit/a09a4b6f27cfd4f783acfc2c3a7e9172754432ad) | [`c26d33939994fa1cd2cbbdbac9e2e40148f177f6`](https://github.com/lambdaclass/ethlambda/tree/a09a4b6f27cfd4f783acfc2c3a7e9172754432ad) | charged to no alternative |
| Alternatives 1 and 3, milestone 2: the proof field replaces the list | `eip-8504-proof-frames` | [`ff97b3fc4762b5ebdde0fc3347f3dbbce77c050b`](https://github.com/lambdaclass/ethlambda/commit/ff97b3fc4762b5ebdde0fc3347f3dbbce77c050b) | [`3dd092d4562074847e0b4033ce312c307d456a6c`](https://github.com/lambdaclass/ethlambda/tree/ff97b3fc4762b5ebdde0fc3347f3dbbce77c050b) |  |
| Alternatives 1 and 3, branch tip | `eip-8504-proof-frames` | [`943112440ff0f342e8ebebb46187c90e85263140`](https://github.com/lambdaclass/ethlambda/commit/943112440ff0f342e8ebebb46187c90e85263140) | [`e425c2a61a48c8fe1592eb8d384e60c83eeef396`](https://github.com/lambdaclass/ethlambda/tree/943112440ff0f342e8ebebb46187c90e85263140) | names the epoch after IStar; `eip-8141-leansphincs-signature-list` is the same commit |
| Alternative 2, milestone 2: the proof field | `eip-8141-proof-frames` | [`be5ff38773306f250d88899f0430ab9bddf8bebf`](https://github.com/lambdaclass/ethlambda/commit/be5ff38773306f250d88899f0430ab9bddf8bebf) | [`152475c3ded91428e011454a7283e6e6c2758eca`](https://github.com/lambdaclass/ethlambda/tree/be5ff38773306f250d88899f0430ab9bddf8bebf) | no consensus change at milestone 1 |
| Alternative 2, branch tip | `eip-8141-proof-frames` | [`9d66ae104cc118cb98ba638c38c536b63ec4472f`](https://github.com/lambdaclass/ethlambda/commit/9d66ae104cc118cb98ba638c38c536b63ec4472f) | [`75c1f7390d6e08b32684d0c240f22143afd97b6c`](https://github.com/lambdaclass/ethlambda/tree/9d66ae104cc118cb98ba638c38c536b63ec4472f) | names the epoch after IStar |
| Alternative 4, milestone 1: one opaque byte list | `eip-8141-segregated-claims` | [`44ecfb324c198aac845a92131ab519d84358e2a1`](https://github.com/lambdaclass/ethlambda/commit/44ecfb324c198aac845a92131ab519d84358e2a1) | [`2bdf0fb4c2eac6961cebabfccc90909e07b3ce31`](https://github.com/lambdaclass/ethlambda/tree/44ecfb324c198aac845a92131ab519d84358e2a1) | branch tip; no further change at milestone 2 |
| Alternative 1, milestone 2, variant that appends the proof and keeps the list | `pqx-cl-a1-m2-append` | `2f5c789bb5299c49d0faf4e37e842f42ba160b59` | `f58cceb13d3c7188d7ab5b82d225be5c837bfa9d` | built for comparison; departs from EIP-8288; not published |
| That variant, branch tip | `pqx-cl-a1-m2-append` | `70d6159cfd30bde9d3eea48c5c1fbb6b413a75e0` | `72f3df2fab676ef3aeea3eecf30cd83f01bbd184` | names the epoch after IStar; not published |

One branch per alternative holds both milestones: the Hegotá block (milestone 1), then the aggregation
module, the IStar fork and the block with one aggregate proof (milestone 2). Milestone 1 is measured at the
commit that adds the harness to the milestone-1 implementation, milestone 2 at the tip.

## Trees that were measured

`scripts/push-source.sh` copies a working tree to the measurement host and records its git tree hash
(`data/runs/*.source.txt`). The milestone-2 trees of Alternatives 1, 2 and 3 were copied from the branch tips;
Alternative 4's was copied from its working branch, whose tree is the same as the tip's.

| What | HEAD when copied | Tree measured | Uncommitted paths | Copied |
|---|---|---|---|---|
| Baseline (secp256k1) | [`6cf389db73a59770978188ebc9cd37ad31d01953`](https://github.com/lambdaclass/ethrex/commit/6cf389db73a59770978188ebc9cd37ad31d01953) | `b587397f57d7964202b3959737338dc5e9f9dbc5` | 0 | 2026-11-26T12:42:18Z |
| Alternative 1, milestone 1 | [`1b8a96a44bf849b7e5a445e3924724ec527fe465`](https://github.com/lambdaclass/ethrex/commit/1b8a96a44bf849b7e5a445e3924724ec527fe465) | `6b0f4b3e87d92936746b420d31e2c25bebca4077` | 0 | 2026-11-26T12:42:19Z |
| Alternative 2, milestone 1 | [`af1dc758683ff2adab621dc75077361ef2978db7`](https://github.com/lambdaclass/ethrex/commit/af1dc758683ff2adab621dc75077361ef2978db7) | `d4f4ef78b0af831716176769f807434294cc4e94` | 0 | 2026-11-26T12:42:20Z |
| Alternative 3, milestone 1 | [`ba032e3075b62201fe45e9c47b0fa8020ad333a0`](https://github.com/lambdaclass/ethrex/commit/ba032e3075b62201fe45e9c47b0fa8020ad333a0) | `a68e58fdb1c80ca795796ac3d25dda6a66d4fbfd` | 0 | 2026-11-26T12:42:21Z |
| Alternative 4, milestone 1 | [`4e36b45f5a32cfddeec9a4251365df57f447c972`](https://github.com/lambdaclass/ethrex/commit/4e36b45f5a32cfddeec9a4251365df57f447c972) | `06079b5212213012e1d5ed128b0abdf140ffc414` | 0 | 2026-11-26T13:16:33Z |
| Alternative 1, milestone 2 | [`4bf8a36b8d0312aefe4771a943c8817a94067f64`](https://github.com/lambdaclass/ethrex/commit/4bf8a36b8d0312aefe4771a943c8817a94067f64) | `48505021d477a623f6c8a5a3ae3390ecd4bf4b5e` | 0 | 2026-11-26T14:46:48Z |
| Alternative 2, milestone 2 | [`a696cc0dca8c5d0378ccb1ef85ff4c62005f7ef5`](https://github.com/lambdaclass/ethrex/commit/a696cc0dca8c5d0378ccb1ef85ff4c62005f7ef5) | `bba3fd299182e53d9e122e5272f417a301182a64` | 0 | 2026-11-26T14:46:03Z |
| Alternative 3, milestone 2 | [`34401096753994ab35360f34addf6686a38d8c7a`](https://github.com/lambdaclass/ethrex/commit/34401096753994ab35360f34addf6686a38d8c7a) | `4634c666ec8843b4ff7415bd4bc904012df61a8a` | 0 | 2026-11-26T14:47:31Z |
| Alternative 4, milestone 2 | `3b21a4d25762e025506c29f569bf133d5e868c66` | `b556ca11e3d3817839e490da34dadc78d68a2bb8` | 0 | 2026-11-26T14:07:19Z |

For every row the tree measured is the tree of the commit (checked when this file is written).

## Cryptographic library

leanVM, revision [`92a97c919b2f2d6fe09853090b6b23f781ecec07`](https://github.com/leanEthereum/leanVM/tree/92a97c919b2f2d6fe09853090b6b23f781ecec07):
its `lean_sphincs` crate for native verification (milestone 1) and its `lean_vm` crate with the experimental
prover for aggregation (milestone 2). The same revision on every branch and in `aggbench/`.

## Harness files (identical on every branch that carries the harness)

| File | SHA-256 |
|---|---|
| `lifecycle.rs` | `6c0b7a463ee1220247a30ecb1f1c0e4001cfbf13c560a90327281af528cac025` |
| `checks.rs` | `48d4e610594f7cbe34a904035a38f0bef6c52811b2a1803fa594372692964d5f` |
| `mod.rs` | `91384933af5eb638a47a5ff29c81f33dbe903129b379059952d3ab3a7fc48b28` |

## Specifications

The revisions that the report cites, their permanent links, and which snapshots this repository holds, are in
[`specs/README.md`](specs/README.md).
