"""Export every number the HTML dashboard needs into dashboard/data.js.

Run:  python make_dashboard_data.py
Reads the same files as the Streamlit app (Empa model via nano_data.py, data/*.csv, R-Nano xlsx,
Eurostat sludge, Google Trends) and writes one JavaScript file: window.DATA = {...}.
"""

import json
import re
from pathlib import Path

import pandas as pd

import nano_data as nd

ROOT = Path(__file__).parent
DATA = ROOT / "data"
OUT = ROOT / "dashboard" / "data.js"


def r(x, nd_=3):
    """Round for compact JSON (keeps 3 significant-ish decimals)."""
    if x is None or pd.isna(x):
        return None
    return round(float(x), nd_)


# ------------------------------------------------------------------ Empa model
def sankey(material, year):
    links = nd.sankey_links(material, year)
    present = set(links.source) | set(links.target)
    nodes = [s for s in nd.STAGES if s in present] + [s for s in nd.SINK_ORDER if s in present]
    size = {n: max(links.loc[links.target == n, "value"].sum(),
                   links.loc[links.source == n, "value"].sum()) for n in nodes}
    col_of = {n: nd.STAGE_COLUMN.get(n, 1.0) for n in nodes}
    xs, ys = [], []
    for n in nodes:
        same = [m for m in nodes if col_of[m] == col_of[n]]
        total = sum(size[m] for m in same) or 1
        before = sum(size[m] for m in same[: same.index(n)])
        gap = 0.04 * (len(same) - 1)
        frac = (before + size[n] / 2) / total
        xs.append(round(min(max(col_of[n], 0.001), 0.999), 3))
        ys.append(round(min(max(0.01 + frac * (0.98 - gap) + gap * same.index(n) / max(len(same) - 1, 1), 0.001), 0.999), 4))
    idx = {n: i for i, n in enumerate(nodes)}
    return {
        "nodes": nodes, "x": xs, "y": ys,
        "links": [[idx[s], idx[t], r(v)] for s, t, v in links[["source", "target", "value"]].itertuples(index=False)],
    }


def share_of(links, source, target):
    out = links.loc[links.source == source, "value"].sum()
    to = links.loc[(links.source == source) & (links.target == target), "value"].sum()
    return r(to / out, 4) if out > 0 and to > 0 else None


model = {}
for m in nd.MATERIALS:
    fates = nd.fates_with_uncertainty(m)
    fz = {}
    for fate in nd.FATES:
        d = fates[fates.fate == fate].set_index("year").reindex(nd.YEARS)
        fz[fate] = {k: [r(v) for v in d[k]] if k in d else None for k in ("mean", "Q25", "Q75")}
    per_year = {}
    for y in nd.YEARS:
        links = nd.sankey_links(m, y)
        per_year[y] = {
            "sankey": sankey(m, y),
            "produced": r(links.loc[links.source == "Production", "value"].sum()),
            "stock": r(links.loc[links.target == nd.IN_USE_STOCK, "value"].sum()),
            "wastewater": r(links.loc[links.target == "Wastewater", "value"].sum()),
            "to_sludge": share_of(links, "Wastewater treatment plant", "Sewage sludge"),
            "sludge_to_soil": share_of(links, "Sewage sludge", "Sludge-treated soil"),
        }
    model[m] = {"fates": fz, "years": per_year,
                "inflow": [r(v) for v in nd.production_over_time(m).reindex(nd.YEARS)]}

# ------------------------------------------------------------------ Google Trends (yearly means, complete years)
tf = DATA / "google_trends_nanotechnology.csv"
lines = tf.read_text(encoding="utf-8-sig").splitlines()
skip = next(i for i, ln in enumerate(lines) if ln.strip().strip('"').lower().startswith(("time", "month", "week")))
g = pd.read_csv(tf, skiprows=skip, encoding="utf-8-sig")
g.columns = ["month", "interest"]
g["interest"] = pd.to_numeric(g["interest"].astype(str).str.replace("<1", "0.5"), errors="coerce")
g["year"] = pd.to_datetime(g["month"]).dt.year
full = g.groupby("year")["interest"].count() == 12
trends = {int(y): r(v, 2) for y, v in g.groupby("year")["interest"].mean()[full].items()}

# ------------------------------------------------------------------ R-Nano (France)
USE_CODE_EN = {
    "pc1": "Adhesives, sealants", "pc2": "Adsorbents", "pc9a": "Coatings and paints",
    "pc9b": "Fillers, putties, plasters", "pc14": "Metal surface treatment products",
    "pc18": "Inks and toners", "pc20": "pH regulators, flocculants, precipitants",
    "pc21": "Laboratory chemicals", "pc28": "Perfumes, fragrances",
    "pc32": "Polymer preparations and compounds", "pc35": "Washing and cleaning products",
    "pc39": "Cosmetics, personal care products",
    "ac1": "Vehicles", "ac2": "Machinery, electrical/electronic articles",
    "ac4": "Stone, plaster, cement, glass and ceramic articles",
    "ac5": "Fabrics, textiles and apparel", "ac6": "Leather articles", "ac7": "Metal articles",
    "ac8": "Paper articles", "ac10": "Rubber articles", "ac13": "Plastic articles",
}
RNANO_IDS = {"TiO2": ("13463-67-7", "titanium dioxide"), "Ag": ("7440-22-4", "silver"),
             "ZnO": ("1314-13-2", "zinc oxide"), "CNT": ("308068-56-6", "carbon nanotube")}


def band_en(band):
    s = str(band).replace(" à ", "–").replace("<=", "≤")
    return re.sub(r"(\d) (\d{3})", r"\1,\2", re.sub(r"\b(\d)(\d{3})\b", r"\1,\2", s))


rn = pd.read_excel(DATA / "tableau-de-synthese-ndeg1.xlsx")
rn.columns = ["name", "cas", "band", "use_code", "use_label", "family", "family_code"]
rn["code"] = rn["use_code"].astype(str).str.strip().str.lower()
rnano = {}
for m, (cas, name) in RNANO_IDS.items():
    x = rn[(rn.cas.astype(str).str.strip() == cas) | (rn.name.astype(str).str.lower() == name)]
    if x.empty:
        rnano[m] = None
        continue
    std = x[x.code.str.fullmatch(r"(pc|ac)\d+[a-z]?") & ~x.code.isin(["pc0", "ac0"])].drop_duplicates("code")
    std = std.assign(kind=std.code.str[:2], num=std.code.str.extract(r"(\d+)")[0].astype(int)) \
             .sort_values(["kind", "num"], ascending=[False, True])
    rnano[m] = {
        "registry_name": x.name.iloc[0],
        "band": " / ".join(band_en(b) for b in x.band.unique()),
        "products": [USE_CODE_EN.get(c, l) for c, l in zip(std.code, std.use_label) if c.startswith("pc")],
        "articles": [USE_CODE_EN.get(c, l) for c, l in zip(std.code, std.use_label) if c.startswith("ac")],
    }

# ------------------------------------------------------------------ Eurostat sewage sludge
d = pd.read_csv(DATA / "eurostat_sludge.csv")
d = d[(d.unit == "THS_T") & (d.plant_type == "URB_TP")]
w = d.pivot_table(index=["country_code", "country", "year"], columns="indicator", values="value", aggfunc="first").reset_index()
w = w[(w.SLD > 0) & w.SLD_AGR.notna()].sort_values("year").groupby("country_code").tail(1)
w["agr"] = w.SLD_AGR / w.SLD
w["comp"] = w.SLD_COMP / w.SLD
w = w.sort_values(["agr", "comp"], ascending=False)
sludge = [{"code": c, "country": n, "year": int(y), "total": r(t), "agr_t": r(a), "agr": r(ag, 4),
           "comp": r(cp, 4)} for c, n, y, t, a, ag, cp in
          w[["country_code", "country", "year", "SLD", "SLD_AGR", "agr", "comp"]].itertuples(index=False)]

# ------------------------------------------------------------------ small CSVs (kept as rows)
def rows(path):
    df = pd.read_csv(path)
    return json.loads(df.to_json(orient="records"))


gap = rows(DATA / "measurement_gap.csv")
for g_ in gap:
    for k in ("material", "compartment", "measurement_status"):
        g_[k] = str(g_[k]).strip().lower() if k != "material" else str(g_[k]).strip()

DATA_OUT = {
    "materials": nd.MATERIALS,
    "names": nd.MATERIAL_NAMES,
    "labels": nd.MATERIAL_LABEL,
    "years": nd.YEARS,
    "env": nd.ENV_COMPARTMENTS,
    "tech": nd.TECH_SINKS,
    "stock_node": nd.IN_USE_STOCK,
    "model": model,
    "trends": trends,
    "rnano": rnano,
    "sludge": sludge,
    "gap": gap,
    "detection": rows(DATA / "detection_vs_predicted.csv"),
    "size": rows(DATA / "size_detection_limits.csv"),
}

OUT.parent.mkdir(exist_ok=True)
OUT.write_text(
    "// Generated by make_dashboard_data.py – do not edit by hand.\n"
    "window.DATA = " + json.dumps(DATA_OUT, ensure_ascii=False, separators=(",", ":")) + ";\n",
    encoding="utf-8",
)
print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")
