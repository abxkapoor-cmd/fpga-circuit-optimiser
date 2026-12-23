# FPGA circuit optimiser

Give it a formula, and it finds a version that gives the same answers with a smaller FPGA circuit. For example, it turns `a*b + a*c` into `a*(b+c)`, which needs one multiplier instead of two.

I wanted to implement some of the methods in the [ROVER paper](https://arxiv.org/abs/2406.12421) and see what they save on an FPGA.

## How it works
1. The formula goes into an e-graph, and rewrite rules add equivalent versions of it.
2. Each part of the e-graph is scored by an estimate of how many FPGA lookup tables (LUTs) it needs.
3. The version with the lowest score is translated to Verilog.
4. The new circuit is tested against the original on 100,000 random inputs and any answers that differ are counted.
5. Yosys measures the real size of both.

The scores are based on Yosys measurements: 8 LUTs for an 8-bit adder, 103 for an 8x8 multiplier and 0 for a fixed shift. They are scaled by bit width.

## Results
| Original | Found | LUTs before | LUTs after | Saved |
|---|---|---|---|---|
| `a*b + a*c` | `a*(b+c)` | 272 | 132 | 51% |
| `a*b + c*b` | `b*(a+c)` | 270 | 132 | 51% |
| `a*b + a*c + a*d` | `a*((b+c)+d)` | 416 | 149 | 64% |
| `a*b*c + a*b*b` | `a*(b*(b+c))` | 640 | 368 | 42% |
| `a*(b+b) + a*(c+c)` | `(a*(b+c)) << 1` | 268 | 132 | 51% |
| `a*b + c*d` | no change | 276 | 276 | 0% |

Every new circuit matched the original in all 100,000 tests. Sizes are from Yosys 0.72 for Xilinx, with DSP blocks turned off.

## How to run it
You need Python 3.10 or newer, Yosys and Icarus Verilog (both are in OSS CAD Suite).
```
python3 -m pip install egglog
python3 main.py "a*b + a*c"
```
This prints the sizes and saves the new circuit to `best.v`. Formulas can use the letters `a` to `h`, `+`, `*` and brackets.

To get the results table, run `python3 results.py`.

## Limits
- Only supports `+`, `*` and doubling, with 8-bit unsigned inputs.
- Uses 9 rewrite rules. The ROVER paper has about 36.
- The size estimates are often too low. They are only used to choose between versions.
- The scoring doesn't model DSP blocks. With them turned on, `a*b + a*c` still drops from 2 DSPs to 1.
- Random testing is strong evidence, but not a proof.

## Yet to add
- More operations (subtraction, constants, choosers) and more of ROVER's rules
- Check the sizes in Vivado and run a circuit on a real FPGA board
- Score DSP blocks and speed, not just LUTs
- Prove the circuits match instead of random testing
- Read existing Verilog and try it on a real design

## Credit
Based on the e-graph approach in ROVER by Samuel Coward, Theo Drane and George A. Constantinides (IEEE TCAD, 2024), which targets ASICs. This project scores circuits by FPGA LUTs instead. Nextmap (PLDI 2026) also applies ROVER-style rules to FPGAs.
