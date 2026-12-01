"""Station-to-station OD per year and period from the RODS matrices.
Writes data/ods_YEAR.json {o,d,p,t} where o/d index data/stations.json,
and adds station totals ("ts") to data/years.json.
Usage: python3 -I prep_stn.py RODS_XLSX_DIR WEB_DATA_DIR
"""
import sys, os, json
import pandas as pd, numpy as np

SRC, OUT = sys.argv[1:3]
stations = json.load(open(os.path.join(OUT, "stations.json")))
idx = {s["n"].strip().lower(): i for i, s in enumerate(stations)}
years = json.load(open(os.path.join(OUT, "years.json")))

for Y in years:
    y = Y["year"]
    d = pd.read_excel(os.path.join(SRC, f"ODmatrix_{y}.xlsx"), sheet_name="matrix",
                      skiprows=4, header=None, engine="calamine")
    d = d[pd.to_numeric(d[0], errors="coerce").notna()]          # data rows only
    fo = d[1].astype(str).str.strip().str.lower().map(idx)
    fd = d[3].astype(str).str.strip().str.lower().map(idx)
    miss = sorted(set(d[1].astype(str).str.strip()[fo.isna()]) | set(d[3].astype(str).str.strip()[fd.isna()]))
    keep = fo.notna() & fd.notna() & (fo != fd)
    v = d.loc[keep, 4:9].apply(pd.to_numeric, errors="coerce").fillna(0).to_numpy()
    o = fo[keep].astype(int).to_numpy(); de = fd[keep].astype(int).to_numpy()
    rec = {"year": y, "o": [], "d": [], "p": [], "t": []}
    ts = []
    for p in range(6):
        t = np.round(v[:, p]).astype(int)
        m = t > 0
        rec["o"] += o[m].tolist(); rec["d"] += de[m].tolist()
        rec["p"] += [p + 1] * int(m.sum()); rec["t"] += t[m].tolist()
        ts.append(int(t.sum()))
    Y["ts"] = ts
    json.dump(rec, open(os.path.join(OUT, f"ods_{y}.json"), "w"), separators=(",", ":"))
    dropped = v[~np.isin(np.arange(len(v)), [])].sum()
    print(y, "rows", len(rec["o"]), "AM max", max(t for t, p in zip(rec["t"], rec["p"]) if p == 2),
          "trips", ts, "unmatched", miss)
json.dump(years, open(os.path.join(OUT, "years.json"), "w"), separators=(",", ":"))
