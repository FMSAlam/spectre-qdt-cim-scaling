# spectre-qdt-cim-scaling

Cadence Spectre netlists and behavioral Verilog-A model for DC sweep, Monte Carlo mismatch, and $N \times 1$ bitline IR-drop scaling simulation of a Quantum-Dot Transistor (QDT) compute-in-memory multiplier cell.

## Files

```text
veriloga/
  qdt.va
netlists/
  qdt_cell.scs
  tb_single_cell.scs
  tb_column_irdrop.scs
scripts/
  parse_psf.py
```

## Requirements

- Cadence Spectre (with Verilog-A / AHDL support)
- Python 2.7 / 3.x (optional, for parsing PSF ASCII outputs to CSV)
- No external foundry PDK required (uses a self-contained square-law Level-1 behavioral model in `veriloga/qdt.va`)

## Usage

Run Spectre from the repository root with `-Iveriloga` so `qdt.va` is resolved automatically:

```bash
# Single-cell 4-state DC sweep & 1000-run Monte Carlo mismatch
spectre -Iveriloga netlists/tb_single_cell.scs

# N x 1 bitline IR-drop scaling (16x1 through 512x1)
spectre -Iveriloga netlists/tb_column_irdrop.scs
```

Parse Spectre PSF ASCII outputs (`tb_single_cell.raw/` and `tb_column_irdrop.raw/`) into CSV summaries:

```bash
python scripts/parse_psf.py
```
