"""Load and simplify Empa's dynamic probabilistic material flow results
(Rajkovic et al. 2020, Zenodo 10.5281/zenodo.3458969) for the Streamlit app.

The raw "AllFlows" files list ~170-245 flows per material between ~150 model
nodes. This module groups those nodes into a dozen readable stages for the
Sankey diagram, and sorts every end point ("sink") into a final fate category
(air, surface water, soil, landfill, ...).
"""

from pathlib import Path
import re

import pandas as pd

DATA_DIR = Path(__file__).parent / "Downloaded Data" / "Zenodo"
MATERIALS = ["Ag", "CNT", "TiO2", "ZnO"]
MATERIAL_NAMES = {
    "Ag": "Nano-silver (Ag)",
    "CNT": "Carbon nanotubes (CNT)",
    "TiO2": "Nano-titanium dioxide (TiO₂)",
    "ZnO": "Nano-zinc oxide (ZnO)",
}
# Short label shown on screen (the key "TiO2" stays plain ASCII because it is used in file names).
MATERIAL_LABEL = {m: m.replace("TiO2", "TiO₂") for m in MATERIALS}
STATS = ["mean", "Q25", "Q75", "min", "max", "std"]
YEARS = list(range(2000, 2021))

# ---------------------------------------------------------------- categories
# Final fate categories. The first five are environmental compartments.
ENV_COMPARTMENTS = [
    "Surface water",
    "Natural & urban soil",
    "Sludge-treated soil",
    "Subsurface",
    "Air",
]
TECH_SINKS = [
    "Landfill",
    "Eliminated (dissolved/transformed/burned)",
    "Recycling & reuse",
    "Exported (outside Europe)",
    "Septic-tank sludge",
]
FATES = ENV_COMPARTMENTS + TECH_SINKS
IN_USE_STOCK = "Still inside products (in-use stock)"


def fate_of(sink: str) -> str:
    """Map a terminal model node (nothing flows out of it) to a fate category."""
    s = sink.lower().replace(" ", "").replace("-", "")
    if "subsurface" in s:
        return "Subsurface"
    if "surface" in s:
        return "Surface water"
    if "sludgetreatedsoil" in s:
        return "Sludge-treated soil"
    if "natural&urbansoil" in s:
        return "Natural & urban soil"
    if "onsitesludge" in s:
        return "Septic-tank sludge"
    if s.endswith("air"):
        return "Air"
    if "landfill" in s:
        return "Landfill"
    if "elimination" in s:
        return "Eliminated (dissolved/transformed/burned)"
    if "reprocess" in s or "reuse" in s:
        return "Recycling & reuse"
    if "export" in s:
        return "Exported (outside Europe)"
    raise ValueError(f"Unknown sink node: {sink!r}")


# Stages for the Sankey, in left-to-right order.
STAGES = [
    "Production",
    "Manufacturing",
    "Products (use & end of life)",
    "Wastewater",
    "No sewer connection",
    "Sewer network",
    "On-site (septic) treatment",
    "Wastewater treatment plant",
    "Sewage sludge",
    "Solid waste collection & sorting",
    "Waste incineration",
]
STAGE_ORDER = {name: i for i, name in enumerate(STAGES)}

# Fixed Sankey columns (0 = left, 1 = right) so flows always read left to right.
STAGE_COLUMN = {
    "Production": 0.0,
    "Manufacturing": 0.12,
    "Products (use & end of life)": 0.25,
    "Wastewater": 0.38,
    "Solid waste collection & sorting": 0.38,
    "Sewer network": 0.5,
    "No sewer connection": 0.5,
    "Wastewater treatment plant": 0.62,
    "On-site (septic) treatment": 0.62,
    "Sewage sludge": 0.74,
    "Waste incineration": 0.86,
}
# Top-to-bottom order of the final destinations (right-hand column).
SINK_ORDER = ["Still inside products (in-use stock)"] + ENV_COMPARTMENTS + TECH_SINKS


def stage_of(node: str) -> str:
    """Map an intermediate model node to a Sankey stage."""
    n = node
    if n == "Production":
        return "Production"
    if n == "Manufacture" or n.startswith(("Manuf ", "Waste from manuf")):
        return "Manufacturing"
    if n.endswith("to Wastewater"):
        return "Wastewater"
    if n == "NoSewageSystem":
        return "No sewer connection"
    if n in ("SewageSystem", "EndOfSewer", "STPoverflow"):
        return "Sewer network"
    if n.startswith(("OnsiteTreat", "TreatIOnsite")):
        return "On-site (septic) treatment"
    if n in ("WWTP", "STPeffluent") or re.fullmatch(r"TreatI{1,3}(_2)?", n):
        return "Wastewater treatment plant"
    if n in ("STPsludge", "Sludge Treatment"):
        return "Sewage sludge"
    if n.endswith("to WIP") or n in (
        "Burning", "Remains_burning", "Flyash", "Bottom ash", "Filterash", "Acid Washing",
    ):
        return "Waste incineration"
    if n in ("MMSW", "BattW", "CDW", "PackW", "TextW", "OtherW", "OtherWEEE") or n.startswith(
        ("WEEE", "TextW_", "Sorting_")
    ):
        return "Solid waste collection & sorting"
    # Everything else is "Consumption" or a product category (Paints, Cosmetics_Use, ...).
    return "Products (use & end of life)"


# ---------------------------------------------------------------- loading
def _file_for(material: str, stat: str) -> Path:
    """File names are inconsistent (e.g. '1909AllFlows_Q25_..._Ag', '1909_AllFlows_CNT_mean_...')."""
    for f in DATA_DIR.glob("*AllFlows*.csv"):
        parts = re.split(r"[_.]", f.name)
        if material in parts and stat in parts:
            return f
    raise FileNotFoundError(f"No AllFlows file for {material} / {stat}")


def available_stats(material: str) -> list[str]:
    out = []
    for stat in STATS:
        try:
            _file_for(material, stat)
            out.append(stat)
        except FileNotFoundError:
            pass
    return out


def load_flows(material: str, stat: str = "mean") -> pd.DataFrame:
    """Long table: source, target, year, value (tonnes/year)."""
    df = pd.read_csv(_file_for(material, stat))
    df.columns = ["source", "to", "target"] + [str(c) for c in df.columns[3:]]
    df = df.drop(columns="to")
    # The ZnO files contain one row twice, word for word (STP overflow -> surface
    # water). The official flow-chart file counts it once, so drop exact copies.
    df = df.drop_duplicates()
    df = df.groupby(["source", "target"], as_index=False).sum()
    long = df.melt(id_vars=["source", "target"], var_name="year", value_name="value")
    long["year"] = long["year"].astype(int)
    return long


def fates_over_time(material: str, stat: str = "mean") -> pd.DataFrame:
    """Annual amount reaching each final fate category: columns year, fate, value."""
    flows = load_flows(material, stat)
    sinks = flows[~flows["target"].isin(set(flows["source"]))].copy()
    sinks["fate"] = sinks["target"].map(fate_of)
    return sinks.groupby(["year", "fate"], as_index=False)["value"].sum()


def fates_with_uncertainty(material: str) -> pd.DataFrame:
    """year, fate, mean, Q25, Q75 (Q25/Q75 summed per category, see README limitations)."""
    out = None
    for stat in ("mean", "Q25", "Q75"):
        if stat not in available_stats(material):
            continue
        f = fates_over_time(material, stat).rename(columns={"value": stat})
        out = f if out is None else out.merge(f, on=["year", "fate"], how="outer")
    return out.fillna(0.0)


def sankey_links(material: str, year: int) -> pd.DataFrame:
    """Grouped links for one year: source, target, value, plus an in-use stock link.

    Returns columns source, target, value (tonnes/year, mean).
    """
    flows = load_flows(material, "mean")
    flows = flows[(flows["year"] == year) & (flows["source"] != "Total Inflow")]
    sources = set(flows["source"])

    def node_label(n: str) -> str:
        return stage_of(n) if n in sources else fate_of(n)

    g = flows.assign(source=flows["source"].map(node_label), target=flows["target"].map(node_label))
    g = g[g["source"] != g["target"]]  # flows inside one stage disappear when grouped

    # Links pointing back to an earlier stage (e.g. sorted textiles re-used as products)
    # would draw loops; show them as "Recycling & reuse" instead.
    p = "Products (use & end of life)"
    back = (g["target"] == p) & (g["source"].map(STAGE_ORDER) > STAGE_ORDER[p])
    g.loc[back, "target"] = "Recycling & reuse"

    links = g.groupby(["source", "target"], as_index=False)["value"].sum()

    # What goes into "Products" but does not come out yet is stock still in use.
    stock = links.loc[links.target == p, "value"].sum() - links.loc[links.source == p, "value"].sum()
    if stock > 0:
        links = pd.concat(
            [links, pd.DataFrame([{"source": p, "target": IN_USE_STOCK, "value": stock}])],
            ignore_index=True,
        )
    return links[links["value"] > 0]


def node_balance(links: pd.DataFrame) -> pd.Series:
    """Inflow minus outflow for every intermediate stage (for checking)."""
    inflow = links.groupby("target")["value"].sum()
    outflow = links.groupby("source")["value"].sum()
    return inflow.sub(outflow, fill_value=0).reindex(STAGES).dropna()


def production_over_time(material: str) -> pd.Series:
    """Modelled amount entering the European system per year (mean, tonnes), indexed by year."""
    f = load_flows(material, "mean")
    return f[f["source"] == "Total Inflow"].groupby("year")["value"].sum()
