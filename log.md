# Construction log

1. Read the cubic specification and evaluation files. The weight includes all three parity-dressed hopping products as well as density products. The raw checker value and the capped judge points are distinct.
2. Split the six edges at each site into two triples by coordinate parity. The resulting connected pieces of each color are cubes. Assign different endpoint axes to the colors and solve the remaining commutators independently on each cube.
3. Enumerate auxiliary words of weight at most two. With the first word normalized, the three-qubit branch exhausted 442 nodes. Four qubits gave a witness at node 72: `1,18,21,49,80,34,160,138,68,200,132,8` in construction order. The low four bits encode flips and the next four encode phase masks.
4. The unsigned table gave negative identity on the two $xz$ faces. Negate the two upper $x$ edges, preserving the $xy$ faces. Generate signed plaquettes and retain 15 templates. The four auxiliary qubits per cube give one auxiliary qubit per mode.
5. Test in a staging directory, then move the accepted file into `submission` and rerun the unchanged checker. The built-in records version was `5a1640bd845e`. The result was L3, $r=2$, $w=4$, raw value $65$, capped points $50$. The checker verified 881 pair relations, 24 plaquettes, and a local stabilizer window of rank 1998. The periodic stabilizer ranks were 217 and 513 for 216 and 512 modes. Its all-size certificate had residual shape $9\times7$.
6. Check the binary span on cell grids of sides one and two, then check the signed ranks and weights on cell grids $3^3$, $4^3$, and $3\times4\times5$. The cube-cycle kernel also gives a size-independent counting proof.

Inputs: the supplied task statement and test files. Computation: standard-library Python. Official `check.py` SHA-256: `24353fe651ec7e026264adc8430a393ef9298a4cef3b595feb617a4ff3f41670`.
