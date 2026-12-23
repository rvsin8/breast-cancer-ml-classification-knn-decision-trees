# Lean status

## Inventory and toolchain

- Lean source files (`*.lean`): none.
- Lake project files (`lakefile.lean`, `lakefile.toml`): none.
- `lean-toolchain`: none.
- Lean or Lake executable in the environment: neither was found on `PATH`.
- Compilation attempted: no; there is no source or project to compile.
- `sorry` / `admit` / custom axioms: not applicable because there are no Lean
  files to inspect.

## Statement fidelity and proof gaps

There is no formal theorem statement to compare with the informal research
claims. The Bayes total-variation identity reconstructed in
`THEOREM_VERIFICATION.md` is an established mathematical result added to the
audit record, not a formalization and not a repository proof. No proof gaps
were “closed” by changing a theorem statement.

## Reproducible check

From the repository root, `find . -type f -name '*.lean' -print` returns no
Lean files. A Lean verification status should remain “not applicable” until a
formal statement, project configuration, and compiler/toolchain are added.
