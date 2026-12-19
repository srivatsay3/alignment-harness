# guard

A proven action guard for an AI agent, in Bend 2. A person and a model wrote it on
2026-10-25 to 2026-10-27.

- `policy.bend`: the `Action` type, the session cap and the `safe` spec. A human wrote it.
- `LAWS.bend`: the 34 laws. A human wrote it.
- `guard.bend`: the parser and the guard. A model wrote it.
- `PROOF.bend`: one proof for each law. A model wrote it.
- `guard_cli.bend`: the IO wrapper. It is outside the proof.

The gate:

```bash
bend PROOF.bend
```

It must print `ALL PROOFS CHECK`. The kernel recheck (`bend PROOF.bend --verdict`) needs
Lean `leanprover/lean4:v4.34.0`. Do not run it without that toolchain.

The CLI:

```bash
bend guard_cli.bend -o guard_cli
```

```bash
./guard_cli transfer 50 yes
```

Each output line has the verdict, a tab, and the canonical action.
`harness/executor.py` reads the canonical action. It does not parse the raw line again.
