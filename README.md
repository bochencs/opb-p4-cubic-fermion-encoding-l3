# Two qubits per cubic-lattice mode

The construction uses eight site qubits and two four-qubit cube registers in a $2\times2\times2$ cell. Its ratio is $r=16/8=2$, a 20% reduction from the built-in $5/2$ record at the same maximum weight $w=4$.

| Quantity | Result |
|---|---:|
| Vertex / edge weight | $1 / 4$ |
| Hopping / density-density weight | $4 / 2$ |
| Stabilizer templates | $15$ |
| Milestone | L3 |
| Raw checker value | $65$ |
| Judge points | $50/100$ |

Each site belongs to one cube of each of two offset tilings. Edges in opposite tilings anticommute at their shared site. Within one cube, four auxiliary qubits realize all 66 pairwise commutation relations among the 12 edges. The code fixes total parity and leaves $N-1$ logical qubits for $N$ modes.

## Reproduction

Run from this directory with Python 3.10 or later and its standard library:

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
python3 -B search.py
python3 -B construct.py | cmp - submission/encoding.json
python3 -B verify.py
python3 -BO verify.py
python3 -BOO verify.py
shasum -a 256 -c SHA256SUMS
```

With `TASK` set to the official task directory, run `python3 -B "$TASK/tests/check.py" submission`. The recorded output is in `check_output.txt` and `trace/checker_verdict.json`; elapsed time varies between runs. The judge converts the raw value to points and applies the L3 cap.

`Proof.md` derives the signed relations and the count for arbitrary periodic cell grids. `verify.py` checks the package hashes, exact regeneration, local algebra, and finite patches. `log.md` records the search and the official checks.
