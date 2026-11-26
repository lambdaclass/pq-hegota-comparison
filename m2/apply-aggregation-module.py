#!/usr/bin/env python3
"""Adds the shared leanSPHINCS aggregation module to an ethrex checkout.

Usage: apply-aggregation-module.py <ethrex checkout>

Every milestone-2 branch gets the same module, the same dependency and the same feature, so the
aggregation backend is one and the same for the four alternatives. The script is idempotent. It
changes: the workspace manifest (the `lean_vm` dependency at the verifier's revision), the manifest
of `ethrex-crypto` (the optional dependency and the `leansphincs-aggregation` feature), its
`lib.rs` (the module) and the module file itself. The crates that use the module enable the
feature themselves.
"""
import pathlib
import shutil
import sys

REV = "92a97c919b2f2d6fe09853090b6b23f781ecec07"
root = pathlib.Path(sys.argv[1])
here = pathlib.Path(__file__).resolve().parent


def edit(path, marker, anchor, addition, after=True):
    text = path.read_text()
    if marker in text:
        return
    if anchor not in text:
        sys.exit(f"{path}: anchor not found: {anchor!r}")
    line_end = text.index("\n", text.index(anchor)) + 1
    start = line_end if after else text.index(anchor)
    path.write_text(text[:start] + addition + text[start:])


edit(
    root / "Cargo.toml",
    "lean_vm = ",
    "lean_sphincs = { git",
    f'lean_vm = {{ git = "https://github.com/leanEthereum/leanVM", rev = "{REV}", features = ["experimental_prover"] }}\n',
)
crypto = root / "crates/common/crypto"
edit(
    crypto / "Cargo.toml",
    "lean_vm = ",
    "lean_sphincs = { workspace = true, optional = true }",
    "# leanSPHINCS aggregation: leanVM's prover and the verifier of its proofs. Native-only.\n"
    "lean_vm = { workspace = true, optional = true }\n",
)
edit(
    crypto / "Cargo.toml",
    "leansphincs-aggregation = ",
    'leansphincs = ["dep:lean_sphincs", "std"]',
    "# Aggregation of leanSPHINCS signatures into one proof, and its verification.\n"
    'leansphincs-aggregation = ["leansphincs", "dep:lean_vm"]\n',
)
edit(
    crypto / "lib.rs",
    "pub mod leansphincs_aggregation;",
    "pub mod leansphincs;",
    '#[cfg(feature = "leansphincs-aggregation")]\npub mod leansphincs_aggregation;\n',
)
shutil.copyfile(here / "leansphincs_aggregation.rs", crypto / "leansphincs_aggregation.rs")
print("applied")
