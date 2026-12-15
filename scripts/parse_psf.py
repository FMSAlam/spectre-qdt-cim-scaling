from __future__ import print_function
import os
import re
import sys
import glob
import csv

VAL_RE = re.compile(
    r'^\s*"([^"]+)"(?:\s+"[^"]+")?\s*\(?\s*([+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)\s*\)?\s*$'
)


def open_csv(path):
    return open(path, "wb") if sys.version_info[0] < 3 else open(path, "w", newline="")


def parse_psf_values(filepath):
    records = []
    curr = {}
    in_value = False
    with open(filepath, "r") as f:
        for line in f:
            s = line.strip()
            if s == "VALUE":
                in_value = True
                continue
            if s == "END":
                if curr:
                    records.append(curr)
                    curr = {}
                in_value = False
                continue
            if not in_value:
                continue
            m = VAL_RE.match(line)
            if m:
                key, val = m.group(1), float(m.group(2))
                if key in curr:
                    records.append(curr)
                    curr = {}
                curr[key] = val
    if curr:
        records.append(curr)
    return records


def export_sweeps(raw_dir="tb_single_cell.raw"):
    files = sorted(glob.glob(os.path.join(raw_dir, "sweep_states-*_dc_sweep.dc")))
    if not files:
        print("Warning: no sweep files found in", raw_dir)
        return
    for idx, fpath in enumerate(files):
        rows = parse_psf_values(fpath)
        out_name = "sweep_state_%d.csv" % idx
        with open_csv(out_name) as f:
            w = csv.writer(f)
            w.writerow(["vin_V", "VA_V", "Idiv_mA", "Ids2_uA"])
            for r in rows:
                w.writerow([
                    "%.8e" % r["vin_val"],
                    "%.8e" % r["Xcell.nodeA"],
                    "%.6f" % (abs(r["Vref_s:p"]) * 1e3),
                    "%.6f" % (r["Vprb_bl:p"] * 1e6),
                ])
        print("Wrote", out_name, "(%d rows)" % len(rows))


def export_mc(raw_dir="tb_single_cell.raw"):
    files = sorted(glob.glob(os.path.join(raw_dir, "mc_run-[0-9]*_dc_mc.dc")))
    if not files:
        print("Warning: no Monte Carlo files found in", raw_dir)
        return
    rows = []
    for fpath in files:
        rows.extend(parse_psf_values(fpath))
    out_name = "mc_results.csv"
    with open_csv(out_name) as f:
        w = csv.writer(f)
        w.writerow(["run", "VA_V", "Idiv_mA", "Ids_uA"])
        for i, r in enumerate(rows, 1):
            w.writerow([
                i,
                "%.8e" % r["Xcell.nodeA"],
                "%.6f" % (abs(r["Vref_s:p"]) * 1e3),
                "%.6f" % (r["Vprb_bl:p"] * 1e6),
            ])
    print("Wrote", out_name, "(%d runs)" % len(rows))


def export_columns(raw_dir="tb_column_irdrop.raw"):
    fpath = os.path.join(raw_dir, "dc_col.dc")
    if not os.path.exists(fpath):
        print("Warning: missing", fpath)
        return
    data = parse_psf_values(fpath)[0]
    i_cell_ideal_uA = 45.0 * (0.30 * 0.100 - 0.5 * (0.100 ** 2))
    sizes = [16, 32, 64, 128, 256, 512]
    out_name = "bitline_irdrop_summary.csv"
    with open_csv(out_name) as f:
        w = csv.writer(f)
        w.writerow(["column_size", "rows", "V_BL_top_mV", "I_actual_uA", "I_ideal_uA", "compression_pct"])
        for n in sizes:
            v_top_mV = data["bl%d_top" % n] * 1e3
            i_act_uA = data["Vprb_col%d:p" % n] * 1e6
            i_id_uA = n * i_cell_ideal_uA
            comp = (1.0 - (i_act_uA / i_id_uA)) * 100.0
            w.writerow([
                "%dx1" % n,
                n,
                "%.4f" % v_top_mV,
                "%.4f" % i_act_uA,
                "%.4f" % i_id_uA,
                "%.2f" % comp,
            ])
    print("Wrote", out_name)


if __name__ == "__main__":
    export_sweeps()
    export_mc()
    export_columns()
