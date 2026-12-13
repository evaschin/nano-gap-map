"""Nano Blind Spot: where do engineered nanomaterials go in Europe, and does anyone measure them?

Run with:  streamlit run app.py
"""

import math
import re
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

import nano_data as nd

st.set_page_config(page_title="Nano Blind Spot", page_icon="🔬", layout="wide")

# Colours (validated reference palette; emphasis approach: grey pipeline,
# orange = environment, blue = still inside products).
GREY_NODE, GREY_LINK = "#a8a8a8", "rgba(150,150,150,0.30)"
ENV_NODE, ENV_LINK = "#f47230", "rgba(244,114,48,0.60)"
STOCK_NODE, STOCK_LINK = "#257de0", "rgba(37,125,224,0.35)"
SERIES = "#257de0"
ENV_BAND = "rgba(244,114,48,0.18)"
GREY_LINE, GREY_BAND = "#8c8c8c", "rgba(150,150,150,0.20)"

MEASUREMENT_FILE = Path(__file__).parent / "data" / "measurement_gap.csv"
DETECTION_FILE = Path(__file__).parent / "data" / "detection_vs_predicted.csv"
SLUDGE_FILE = Path(__file__).parent / "data" / "eurostat_sludge.csv"
SLUDGE_CITATION = (
    "Eurostat (2026). *Sewage sludge production and disposal* (env_ww_spd), urban wastewater "
    "treatment plants, thousand tonnes. "
    "[doi:10.2908/ENV_WW_SPD](https://doi.org/10.2908/ENV_WW_SPD), data updated 3 Jul 2026."
)
HIGHLIGHT = "AT"  # Austria
# Bar colours: other countries grey; the highlighted country in the app's "environment" orange.
# Dark = agricultural use, light = compost & other applications.
AGR_GREY, COMP_GREY = "#8c8c8c", "#cccccc"
AGR_HI, COMP_HI = ENV_NODE, "#f9ae86"
DETECTION_NOTE = (
    "Predicted values in this chart come from a **Denmark** model (Gottschalk et al. for the "
    "Danish EPA, 2015), **not** the Empa EU model used elsewhere in this app."
)
DATA_CITATION = (
    "Data: Rajkovic S., Bornhöft N.A., van der Weijden R., Nowack B., Adam V. (2020). "
    "*Dynamic probabilistic material flow analysis of engineered nanomaterials in European "
    "waste treatment systems.* Waste Management 113:118–131. Raw results: Zenodo "
    "[10.5281/zenodo.3458969](https://doi.org/10.5281/zenodo.3458969) (CC BY-SA 4.0)."
)


# ------------------------------------------------------------------ cached data
@st.cache_data
def get_links(material: str, year: int) -> pd.DataFrame:
    return nd.sankey_links(material, year)


@st.cache_data
def get_fates(material: str) -> pd.DataFrame:
    return nd.fates_with_uncertainty(material)


@st.cache_data
def sludge_latest() -> pd.DataFrame:
    """Per country, the latest year with both total and agricultural sludge disposal reported
    (urban wastewater treatment plants, thousand tonnes) and the shares that go to fields."""
    d = pd.read_csv(SLUDGE_FILE)
    d = d[(d.unit == "THS_T") & (d.plant_type == "URB_TP")]
    w = d.pivot_table(index=["country_code", "country", "year"], columns="indicator",
                      values="value", aggfunc="first").reset_index()
    w = w[(w.SLD > 0) & w.SLD_AGR.notna()]
    w = w.sort_values("year").groupby("country_code").tail(1)
    w["agr_share"] = w.SLD_AGR / w.SLD
    w["comp_share"] = w.SLD_COMP / w.SLD  # NaN = not reported (different from 0)
    return w.sort_values(["agr_share", "comp_share"], ascending=False).reset_index(drop=True)


def sludge_soil_note(fates: pd.DataFrame) -> str:
    """What the Empa model says about sludge-treated soil for the selected material (2000–year)."""
    name = nd.MATERIAL_NAMES[material]
    env = (fates[fates.year.between(nd.YEARS[0], year) & fates.fate.isin(nd.ENV_COMPARTMENTS)]
           .groupby("fate")["mean"].sum().sort_values(ascending=False))
    if "Sludge-treated soil" not in env.index or env.sum() == 0:
        return f"The Empa model has no sludge-treated-soil flow for {name}."
    share = env["Sludge-treated soil"] / env.sum()
    rank = list(env.index).index("Sludge-treated soil") + 1
    if share < 0.01:
        return (f"For {name}, the Empa model sends under 1% of environmental releases to "
                f"sludge-treated soil ({nd.YEARS[0]}–{year}).")
    where = ("the **largest** environmental destination" if rank == 1
             else f"environmental destination no. {rank} (after {', '.join(env.index[:rank - 1])})")
    return (f"For {name}, the Empa model makes **sludge-treated soil** {where}: "
            f"**{share:.0%}** of everything it releases to the environment, {nd.YEARS[0]}–{year}.")


def share_of(links: pd.DataFrame, source: str, target: str) -> float | None:
    """Fraction of what leaves `source` that goes to `target` in the model (None if no flow)."""
    out = links.loc[links.source == source, "value"].sum()
    to = links.loc[(links.source == source) & (links.target == target), "value"].sum()
    return to / out if out > 0 and to > 0 else None


def sludge_chart(fates: pd.DataFrame, links: pd.DataFrame) -> None:
    """Share of sewage sludge spread on fields, by country, latest year (Eurostat).
    Shown inside an expander, so it uses no expander of its own."""
    if not SLUDGE_FILE.exists():
        st.info("data/eurostat_sludge.csv not found: run  python make_sludge_csv.py")
        return
    d = sludge_latest()
    name = nd.MATERIAL_NAMES[material]
    to_sludge = share_of(links, "Wastewater treatment plant", "Sewage sludge")
    model_soil = share_of(links, "Sewage sludge", "Sludge-treated soil")
    st.markdown(
        "Nanomaterials that go down the drain end up partly in **sewage sludge**, and sludge spread "
        "on farmland brings them back into soil. "
        + (f"In the model, wastewater treatment moves "
           f"{'under 1%' if to_sludge < 0.01 else f'{to_sludge:.0%}'} of the {name} it receives into "
           f"sludge ({year}). " if to_sludge else "")
        + sludge_soil_note(fates)
        + "\n\nThe model uses **one split for the whole EU**"
        + (f": {model_soil:.0%} of sewage sludge goes to soil in {year} (dashed line)" if model_soil else "")
        + ". Eurostat's reported disposal shows that real practice differs widely between countries, "
        "so where the nanomaterial ends up will differ too."
    )

    hi = d.country_code == HIGHLIGHT
    labels = [f"<b>{r.country} · {r.year}</b>" if r.country_code == HIGHLIGHT
              else f"{r.country} · {r.year}" for r in d.itertuples()]
    comp_text = ["not reported" if pd.isna(v) else f"{v:.0%}" for v in d.comp_share]
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Agricultural use", y=labels, x=d.agr_share, orientation="h",
        marker=dict(color=[AGR_HI if h else AGR_GREY for h in hi]),
        customdata=list(zip(d.SLD_AGR, d.SLD)),
        hovertemplate="%{y}<br>Agricultural use: <b>%{x:.0%}</b> "
                      "(%{customdata[0]:,.1f} of %{customdata[1]:,.1f} thousand t)<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        name="Compost & other applications", y=labels, x=d.comp_share.fillna(0), orientation="h",
        marker=dict(color=[COMP_HI if h else COMP_GREY for h in hi]),
        customdata=comp_text,
        hovertemplate="%{y}<br>Compost & other applications: <b>%{customdata}</b><extra></extra>",
    ))
    a = d[hi]
    if len(a):
        a = a.iloc[0]
        comp = "compost/other not reported" if pd.isna(a.comp_share) else f"+ {a.comp_share:.0%} compost & other"
        bar_end = a.agr_share + (0 if pd.isna(a.comp_share) else a.comp_share)
        if model_soil and bar_end < model_soil + 0.01:
            bar_end = model_soil  # start the label right of the dashed line, not across it
        fig.add_annotation(
            y=labels[int(a.name)], x=bar_end,
            text=f"<b>{a.country}: {a.agr_share:.0%} agricultural</b> {comp}",
            showarrow=False, xanchor="left", xshift=8, font=dict(size=13),
        )
    if model_soil:
        fig.add_vline(x=model_soil, line=dict(color="#555555", width=1.5, dash="dash"))
        fig.add_annotation(x=model_soil, y=1.0, yref="paper", yanchor="bottom", xanchor="left",
                           xshift=4, showarrow=False, font=dict(size=12),
                           text=f"Empa model, EU {year}: {model_soil:.0%} of sludge → soil")
    fig.update_layout(
        barmode="stack", height=140 + 22 * len(d), bargap=0.3,
        margin=dict(l=10, r=10, t=30, b=10), hovermode="closest",
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, traceorder="normal"),
    )
    fig.update_yaxes(autorange="reversed", ticks="")
    fig.update_xaxes(range=[0, 1.02], dtick=0.2, tickformat=".0%", gridcolor="rgba(128,128,128,0.2)",
                     title_text="Share of sewage sludge disposed of (urban treatment plants)")
    st.plotly_chart(fig, width="stretch")

    old = d[d.year < d.year.max() - 4]
    st.caption(
        "Dark = spread directly on agricultural land; light = compost and other applications "
        "(some of this also ends up on soil, e.g. landscaping). The rest is landfilled, "
        "incinerated or other. Each country's latest year with data is shown"
        + (f"; for {', '.join(f'{r.country} ({r.year})' for r in old.itertuples())} that is "
           "more than 4 years old" if len(old) else "")
        + ". Light bar missing = 0% or not reported (hover to see which). "
        "Dashed line = the model's mean share of sewage sludge going to soil for the selected year "
        "(model years end in 2020; most Eurostat values are from 2022–2024). The model has one soil "
        "category, so compare the line with dark + light together. " + SLUDGE_CITATION
    )
    st.markdown("**Table: sewage sludge disposal by country**")
    t = d[["country", "year", "SLD", "SLD_AGR", "SLD_COMP", "agr_share", "comp_share"]].copy()
    t[["agr_share", "comp_share"]] = (t[["agr_share", "comp_share"]] * 100).round(1)
    st.dataframe(
        t.rename(columns={"SLD": "disposed, total (thousand t)",
                          "SLD_AGR": "agricultural use (thousand t)",
                          "SLD_COMP": "compost & other (thousand t)",
                          "agr_share": "agricultural (%)", "comp_share": "compost & other (%)"}),
        hide_index=True, width="stretch", height=250,
    )


def fmt_t(x: float) -> str:
    """Human-readable tonnes."""
    if x >= 100:
        return f"{x:,.0f} t"
    if x >= 1:
        return f"{x:,.1f} t"
    return f"{x:,.2g} t"


def intro(text: str) -> None:
    """Short plain-language sentence that opens a tab."""
    st.markdown(f'<p class="intro">{text}</p>', unsafe_allow_html=True)


def takeaway(text: str) -> None:
    """Bold one-line takeaway that closes a tab."""
    st.markdown(f'<div class="takeaway">{text}</div>', unsafe_allow_html=True)


# ------------------------------------------------------------------ look
st.markdown(
    """
<style>
.block-container {max-width: 1150px; padding-top: 2.5rem; padding-bottom: 5rem;}
p.lead {font-size: 1.4rem !important; line-height: 1.5; color: #333; margin: -0.6rem 0 1.4rem 0;}
p.intro {font-size: 1.15rem !important; line-height: 1.55; color: #444; margin: 1.2rem 0 1.4rem 0;}
div.takeaway {font-size: 1.2rem !important; font-weight: 700; line-height: 1.45; margin: 2.2rem 0 2rem 0;
              padding: 0.9rem 1.2rem; border-left: 5px solid #f47230; background: #fff6f0;}
div.hero {font-size: 4.6rem !important; font-weight: 700; line-height: 1; margin: 0.2rem 0 0.3rem 0;}
div.hero span {font-size: 2rem !important; font-weight: 500; color: #666;}
div.hero-label {font-size: 0.95rem !important; color: #555;}
[data-testid="stMetricValue"] div, [data-testid="stMetricValue"] {font-size: 2.6rem !important; font-weight: 600;}
[role="tab"] p, [data-baseweb="tab"] p {font-size: 1.15rem !important; font-weight: 600;}
[role="tab"], [data-baseweb="tab"] {padding: 0.6rem 1rem !important;}
h3 {margin-top: 2rem !important;}
</style>
""",
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ sidebar: material + year only
material = st.sidebar.selectbox(
    "Nanomaterial", nd.MATERIALS, format_func=lambda m: nd.MATERIAL_NAMES[m], index=2
)
year = st.sidebar.slider("Year", min_value=2000, max_value=2020, value=2020)

st.title("Nano Blind Spot")
st.markdown(
    '<p class="lead">Models predict where nanomaterials from everyday products end up in nature – '
    "but almost nobody checks.</p>",
    unsafe_allow_html=True,
)
st.warning(
    "**These are model predictions, not measurements – which is exactly the point.**",
    icon="⚠️",
)


# ------------------------------------------------------------------ page 1
TRENDS_FILE = Path(__file__).parent / "data" / "google_trends_nanotechnology.csv"
# Categorical slots 1-4 of the validated palette, in fixed order (colour follows the material).
ATTENTION_COLOR = "#666666"
SELECTED_INK, OTHER_INK = "#222222", "#c4c4c4"  # selected material vs. the others
HEADLINE_YEARS = range(2004, 2021)  # overlap of Google Trends (2004-) and the Empa model (-2020)


@st.cache_data
def trends_yearly() -> pd.Series:
    """Yearly average of Google Trends monthly interest (0-100), indexed by year.

    Google Trends exports sometimes start with 1-2 extra lines ("Category: ...", blank) before
    the real header, so look for the header line first."""
    lines = TRENDS_FILE.read_text(encoding="utf-8-sig").splitlines()
    skip = next(i for i, ln in enumerate(lines)
                if ln.strip().strip('"').lower().startswith(("time", "month", "week")))
    g = pd.read_csv(TRENDS_FILE, skiprows=skip, encoding="utf-8-sig")
    g.columns = ["month", "interest"]
    # Google writes "<1" for tiny values; count it as 0.5.
    g["interest"] = pd.to_numeric(g["interest"].astype(str).str.replace("<1", "0.5"), errors="coerce")
    g["year"] = pd.to_datetime(g["month"]).dt.year
    full = g.groupby("year")["interest"].count() == 12  # only complete years
    return g.groupby("year")["interest"].mean()[full]


@st.cache_data
def production_table() -> pd.DataFrame:
    return pd.DataFrame({m: nd.production_over_time(m) for m in nd.MATERIALS})


def headlines_chart() -> str | None:
    """'After the headlines': search interest vs. modelled EU production, 2004-2020.
    Returns the takeaway sentence."""
    st.subheader("After the headlines")
    if not TRENDS_FILE.exists():
        st.info("data/google_trends_nanotechnology.csv not found.")
        return None
    t = trends_yearly().reindex(HEADLINE_YEARS)
    p = production_table().reindex(HEADLINE_YEARS)
    y0, y1 = HEADLINE_YEARS[0], HEADLINE_YEARS[-1]

    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True, row_heights=[0.4, 0.6], vertical_spacing=0.12,
        subplot_titles=[
            "Search interest in “nanotechnology” (Google Trends, yearly average, peak = 100)",
            "Modelled amount entering Europe per year (Empa model, tonnes, log scale)",
        ],
    )
    fig.add_trace(go.Scatter(
        x=t.index, y=t.values, mode="lines+markers", line=dict(color=ATTENTION_COLOR, width=2),
        marker=dict(size=6), showlegend=False,
        hovertemplate="%{x}: search interest %{y:.0f}<extra></extra>",
    ), row=1, col=1)
    for yr in (y0, y1):  # label first and last point only
        fig.add_annotation(x=yr, y=t[yr], text=f"{t[yr]:.0f}", showarrow=False, font_color=ATTENTION_COLOR,
                           yshift=14, row=1, col=1)

    order = p.loc[y1].sort_values(ascending=False).index  # top-to-bottom at the line ends
    # Emphasis: the material picked in the sidebar is dark, the others recede to grey.
    for m in sorted(order, key=lambda m: m == material):  # selected material drawn last (on top)
        sel = m == material
        fig.add_trace(go.Scatter(
            x=p.index, y=p[m], mode="lines",
            line=dict(color=SELECTED_INK if sel else OTHER_INK, width=3 if sel else 2),
            name=nd.MATERIAL_LABEL[m], showlegend=False,
            hovertemplate=f"%{{x}}: {nd.MATERIAL_LABEL[m]} %{{y:,.0f}} t<extra></extra>",
        ), row=2, col=1)
        fig.add_annotation(x=y1, y=math.log10(p.loc[y1, m]), xanchor="left", xshift=8,
                           text=f"<b>{nd.MATERIAL_LABEL[m]}</b> {fmt_t(p.loc[y1, m])}", showarrow=False,
                           font=dict(color=SELECTED_INK if sel else "#777777"),
                           row=2, col=1)
    fig.update_yaxes(range=[0, 105], title_text="interest", row=1, col=1,
                     gridcolor="rgba(128,128,128,0.15)")
    fig.update_yaxes(type="log", title_text="tonnes / year", row=2, col=1, dtick=1,
                     gridcolor="rgba(128,128,128,0.15)")
    fig.update_xaxes(range=[y0 - 0.5, y1 + 0.5], dtick=2, gridcolor="rgba(128,128,128,0.15)")
    fig.update_xaxes(showticklabels=True, row=1, col=1)
    fig.update_annotations(selector=dict(xref="paper"), font_size=13, xanchor="left", x=0)
    fig.update_layout(height=560, margin=dict(l=10, r=110, t=40, b=10), hovermode="x unified")
    st.plotly_chart(fig, width="stretch")

    growth = p.loc[y1] / p.loc[y0]
    with st.expander("Details & sources"):
        st.caption(
            f"Search interest dropped from {t[y0]:.0f} ({y0}) to {t[y1]:.0f} ({y1}), "
            f"−{1 - t[y1] / t[y0]:.0%}; over the same years the modelled amount of each nanomaterial "
            f"grew {growth.min():.0f}–{growth.max():.0f}×. Google Trends shows relative search interest "
            "(peak month = 100), not news volume, for one English search term. The amounts are the Empa "
            "model's estimate, not reported statistics. Both panels share the year axis; each has its "
            "own scale. The two trends are shown side by side; this does not show that one causes the other."
        )
    return (f"Public attention fell by {1 - t[y1] / t[y0]:.0%} while the amount of each nanomaterial "
            f"entering Europe grew about {growth.min():.0f}–{growth.max():.0f}×.")


RNANO_FILE = Path(__file__).parent / "data" / "tableau-de-synthese-ndeg1.xlsx"
RNANO_CITATION = (
    "ANSES, R-Nano – *Tableau de synthèse n°1*, Rapport 2025 (declarations for 2024), "
    "[data.gouv.fr](https://www.data.gouv.fr), Licence Ouverte 2.0."
)
# Looked up by CAS number (the registry's generic CAS); the name is a fallback.
RNANO_IDS = {
    "TiO2": ("13463-67-7", "titanium dioxide"),
    "Ag": ("7440-22-4", "silver"),
    "ZnO": ("1314-13-2", "zinc oxide"),
    "CNT": ("308068-56-6", "carbon nanotube"),
}
# Standard ECHA/REACH use-descriptor names in English, for the codes that appear for these
# four materials. Codes not in this list are shown with the registry's French label.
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


def band_en(band: str) -> str:
    """'1000 à 10 000 t' -> '1,000–10,000 t'; '<= 100 g' -> '≤ 100 g'."""
    s = str(band).replace(" à ", "–").replace("<=", "≤")
    return re.sub(r"(\d) (\d{3})", r"\1,\2", re.sub(r"\b(\d)(\d{3})\b", r"\1,\2", s))


@st.cache_data
def rnano_summary() -> pd.DataFrame:
    """Per material: tonnage band and declared standard product (PC) / article (AC) categories."""
    d = pd.read_excel(RNANO_FILE)
    d.columns = ["name", "cas", "band", "use_code", "use_label", "family", "family_code"]
    d["code"] = d["use_code"].astype(str).str.strip().str.lower()
    rows = []
    for m, (cas, name) in RNANO_IDS.items():
        r = d[(d.cas.astype(str).str.strip() == cas) | (d.name.astype(str).str.lower() == name)]
        if r.empty:
            rows.append(dict(material=m, listed=False))
            continue
        std = r[r.code.str.fullmatch(r"(pc|ac)\d+[a-z]?") & ~r.code.isin(["pc0", "ac0"])]
        std = std.drop_duplicates("code")
        std = std.assign(kind=std.code.str[:2],
                         num=std.code.str.extract(r"(\d+)")[0].astype(int)).sort_values(["kind", "num"], ascending=[False, True])
        uses = [(USE_CODE_EN.get(c, l), c.upper()) for c, l in zip(std.code, std.use_label)]
        rows.append(dict(material=m, listed=True, registry_name=r.name.iloc[0], cas=cas,
                         band=" / ".join(band_en(b) for b in r.band.unique()), uses=uses))
    return pd.DataFrame(rows).set_index("material")


# Notes shown under a material's R-Nano box.
RNANO_NOTES = {
    "Ag": (
        "**Low declared amount ≠ little nanosilver in use.** Possible reasons: under-declaration "
        "(ANSES found most declaration data unusable), and nanosilver in imported finished products "
        "may not be declared as a substance. This gap is part of the blind spot."
    ),
}


def short_list(items: list, n: int = 3) -> str:
    """First n items, then '+ k more' (the full list is under Details & sources)."""
    return "; ".join(items[:n]) + (f" *+ {len(items) - n} more*" if len(items) > n else "")


def rnano_boxes() -> None:
    """'Declared in France (R-Nano)': one small box per material."""
    st.subheader("Declared in France (R-Nano)")
    if not RNANO_FILE.exists():
        st.info("data/tableau-de-synthese-ndeg1.xlsx not found.")
        return
    s = rnano_summary()
    for col, m in zip(st.columns(len(nd.MATERIALS)), nd.MATERIALS):
        with col.container(border=True):
            st.markdown(f"**{nd.MATERIAL_NAMES[m]}**")
            if m not in s.index or not s.loc[m, "listed"]:
                st.markdown("*not listed*")
            else:
                r = s.loc[m]
                st.markdown(f"#### {r['band']}")
                st.caption(f"declared tonnage band, France 2024 · registry name: {r['registry_name']}")
                products = [u for u, c in r["uses"] if c.startswith("PC")]
                articles = [u for u, c in r["uses"] if c.startswith("AC")]
                if products:
                    st.markdown(f"**In products:** {short_list(products)}")
                if articles:
                    st.markdown(f"**In articles:** {short_list(articles)}")
                if not products and not articles:
                    st.markdown("*No standard product or article category declared.*")
        if m in RNANO_NOTES:
            col.info(RNANO_NOTES[m], icon="ℹ️")
    with st.expander("Details & sources"):
        st.caption(
            "**Tonnage bands for France only**, not exact amounts and not EU totals: they are not "
            "directly comparable with the Empa model's EU tonnages above. Uses = standard REACH product "
            "(PC) and article (AC) categories declared for the substance, in no particular order (the "
            "registry gives no amount per use); free-text entries are not shown. " + RNANO_CITATION
        )
        for m in nd.MATERIALS:
            if m in s.index and s.loc[m, "listed"]:
                st.markdown(f"**{nd.MATERIAL_NAMES[m]}, all declared uses:** "
                            + "; ".join(f"{u} ({c})" for u, c in s.loc[m, "uses"]))


def tab_get_in() -> None:
    """Tab 1: How does it get in?"""
    intro(
        "Titanium dioxide, zinc oxide, silver and carbon nanotubes are made at the nanoscale for "
        "sunscreen, paint, cosmetics, textiles and electronics. The headlines faded – the amounts did not."
    )
    msg = headlines_chart()
    rnano_boxes()
    if msg:
        takeaway(msg)


def sankey_figure(links: pd.DataFrame, fy: pd.DataFrame) -> go.Figure:
    present = set(links.source) | set(links.target)
    nodes = [s for s in nd.STAGES if s in present] + [s for s in nd.SINK_ORDER if s in present]
    idx = {n: i for i, n in enumerate(nodes)}

    # Fixed positions: x = column of the stage; y = stacked by size within each column.
    size = {n: max(links.loc[links.target == n, "value"].sum(),
                   links.loc[links.source == n, "value"].sum()) for n in nodes}
    col_of = {n: nd.STAGE_COLUMN.get(n, 1.0) for n in nodes}
    node_x, node_y = [], []
    for n in nodes:
        same_col = [m for m in nodes if col_of[m] == col_of[n]]
        total = sum(size[m] for m in same_col) or 1
        before = sum(size[m] for m in same_col[: same_col.index(n)])
        gap = 0.04 * (len(same_col) - 1)
        frac = (before + size[n] / 2) / total
        node_x.append(min(max(col_of[n], 0.001), 0.999))
        node_y.append(min(max(0.01 + frac * (0.98 - gap) + gap * same_col.index(n) / max(len(same_col) - 1, 1), 0.001), 0.999))

    def node_color(n):
        if n in nd.ENV_COMPARTMENTS:
            return ENV_NODE
        if n == nd.IN_USE_STOCK:
            return STOCK_NODE
        return GREY_NODE

    def link_color(t):
        if t in nd.ENV_COMPARTMENTS:
            return ENV_LINK
        if t == nd.IN_USE_STOCK:
            return STOCK_LINK
        return GREY_LINK

    # Hover text for final destinations includes the Q25-Q75 range.
    node_hover = []
    for n in nodes:
        if n in fy.index and "Q25" in fy.columns:
            r = fy.loc[n]
            node_hover.append(f"mean {fmt_t(r['mean'])}<br>Q25–Q75: {fmt_t(r['Q25'])} – {fmt_t(r['Q75'])}")
        else:
            node_hover.append("")

    fig = go.Figure(go.Sankey(
        arrangement="snap", valueformat=",.1f", valuesuffix=" t",
        node=dict(
            label=nodes, x=node_x, y=node_y, color=[node_color(n) for n in nodes],
            pad=14, thickness=14, line=dict(width=0), customdata=node_hover,
            hovertemplate="<b>%{label}</b><br>total %{value}<br>%{customdata}<extra></extra>",
        ),
        link=dict(
            source=[idx[s] for s in links.source], target=[idx[t] for t in links.target],
            value=links.value, color=[link_color(t) for t in links.target],
            hovertemplate="%{source.label} → %{target.label}<br><b>%{value}</b><extra></extra>",
        ),
    ))
    fig.update_layout(height=620, margin=dict(l=10, r=10, t=10, b=10), font=dict(size=12))
    return fig


def small_multiples(f: pd.DataFrame, fate_list: list, total_label: str, shared: bool,
                    color: str, band: str) -> go.Figure:
    panels = fate_list + [total_label]
    fig = make_subplots(rows=2, cols=3, subplot_titles=panels, shared_xaxes=True,
                        shared_yaxes="all" if shared else False,
                        vertical_spacing=0.14, horizontal_spacing=0.07)
    total = f[f.fate.isin(fate_list)].groupby("year", as_index=False)[["mean", "Q25", "Q75"]].sum()
    for i, name in enumerate(panels):
        r, c = i // 3 + 1, i % 3 + 1
        d = total if name == total_label else f[f.fate == name]
        num = ["year"] + [k for k in ("mean", "Q25", "Q75") if k in d.columns]
        d = d[num].set_index("year").reindex(nd.YEARS, fill_value=0.0).reset_index()
        if "Q25" in d.columns:
            fig.add_trace(go.Scatter(x=d.year, y=d.Q75, mode="lines", line=dict(width=0),
                                     hoverinfo="skip", showlegend=False), r, c)
            fig.add_trace(go.Scatter(x=d.year, y=d.Q25, mode="lines", line=dict(width=0),
                                     fill="tonexty", fillcolor=band, showlegend=False,
                                     customdata=d.Q75,
                                     hovertemplate="%{x}: Q25–Q75 %{y:,.1f} – %{customdata:,.1f} t<extra></extra>"),
                          r, c)
        fig.add_trace(go.Scatter(x=d.year, y=d["mean"], mode="lines", line=dict(color=color, width=2),
                                 showlegend=False, hovertemplate="%{x}: mean %{y:,.1f} t<extra></extra>"), r, c)
    fig.update_yaxes(rangemode="tozero", gridcolor="rgba(128,128,128,0.15)", ticksuffix=" t")
    fig.update_xaxes(gridcolor="rgba(128,128,128,0.15)", showticklabels=True)
    fig.update_layout(height=520, margin=dict(l=10, r=10, t=40, b=10), hovermode="closest")
    return fig


def tab_end_up() -> None:
    """Tab 2: Where does it end up?"""
    name = nd.MATERIAL_NAMES[material]
    links = get_links(material, year)
    fates = get_fates(material)
    fy = fates[fates.year == year].set_index("fate")

    produced = links.loc[links.source == "Production", "value"].sum()
    env_by = fy.reindex(nd.ENV_COMPARTMENTS)["mean"].fillna(0)
    env = env_by.sum()
    stock = links.loc[links.target == nd.IN_USE_STOCK, "value"].sum()

    intro(f"Follow {name} from production to where it ends up, as the model estimates it for {year}.")

    c1, c2, c3 = st.columns(3)
    c1.metric("Produced in / imported to Europe", fmt_t(produced))
    c2.metric("Ends up in nature", fmt_t(env),
              help="Surface water + natural & urban soil + sludge-treated soil + subsurface + air, "
                   "by any route (including via sewage sludge).")
    c3.metric("Stays inside products this year", fmt_t(stock),
              help="Added to the in-use stock: it will be released in later years.")

    st.markdown(
        "**How to read this:** follow the bands from left to right – thicker means more tonnes. "
        f'<span style="color:{ENV_NODE}; font-weight:700">Orange</span> = nature (water, soil, air), '
        f'<span style="color:{STOCK_NODE}; font-weight:700">blue</span> = still inside products, '
        f'<span style="color:#888888; font-weight:700">grey</span> = factories, waste and sewage systems.',
        unsafe_allow_html=True,
    )
    st.markdown(
        "**Example – sunscreen:** TiO₂ and ZnO wash off in the shower → the sewage plant catches much "
        "of it in sewage sludge → the sludge is spread on fields → it ends up in *sludge-treated soil*."
    )
    st.plotly_chart(sankey_figure(links, fy), width="stretch")

    if produced > 0 and env > 0:
        top = env_by.idxmax()
        takeaway(f"In {year}, {env / produced:.0%} of the {nd.MATERIAL_LABEL[material]} entering Europe "
                 f"ended up in nature – most of it in {top.lower()}.")

    with st.expander("Over time: how much reaches nature each year"):
        left, right = st.columns([2, 1])
        mode = left.radio("Show", ["Per year", "Cumulative since 2000"], horizontal=True,
                          label_visibility="collapsed")
        shared = right.checkbox("Same y-axis for all panels", value=False)
        f = fates.copy()
        if mode.startswith("Cumulative"):
            f = f.sort_values("year")
            for c in ("mean", "Q25", "Q75"):
                if c in f.columns:
                    f[c] = f.groupby("fate")[c].cumsum()
        st.plotly_chart(small_multiples(f, nd.ENV_COMPARTMENTS, "All five combined", shared,
                                        ENV_NODE, ENV_BAND), width="stretch")
        st.caption(
            "Line = mean, shaded band = 25th–75th percentile of the model's simulations. "
            "The distributions are skewed, so the mean can sit near or above the 75th percentile. "
            "Bands for grouped categories are sums of per-flow percentiles (an approximation). "
            "Each panel has its own y-axis unless you tick the box. "
            + ("No sludge-treated-soil flow exists in the Ag dataset. " if material == "Ag" else "")
        )
        st.markdown("**Waste-system destinations** (landfill, incineration, recycling, export)")
        st.plotly_chart(small_multiples(f, nd.TECH_SINKS, "All five combined ", shared,
                                        GREY_LINE, GREY_BAND), width="stretch")
        st.caption("“Eliminated” means the model counts the material as no longer present as a "
                   "nanomaterial (dissolved, chemically transformed or burned).")

    with st.expander("Sewage sludge on fields: how much each country spreads"):
        sludge_chart(fates, links)

    with st.expander("Details & sources"):
        st.caption(
            "Mean values of Empa's probabilistic model; hover a destination for its Q25–Q75 range. "
            "~150 model nodes are grouped into these stages (see README and nano_data.py). "
            "The sunscreen example is an illustration of one route; the model does not track single products."
        )
        st.markdown(f"**Table: all destinations in {year}**")
        t = fy.reindex([x for x in nd.FATES if x in fy.index]).reset_index()
        t.insert(1, "type", t.fate.map(lambda x: "environment" if x in nd.ENV_COMPARTMENTS else "waste system"))
        st.dataframe(
            t.rename(columns={"fate": "destination", "mean": "mean (t)", "Q25": "Q25 (t)", "Q75": "Q75 (t)"})
            .drop(columns="year").round(2),
            hide_index=True, width="stretch",
        )


# ------------------------------------------------------------------ page 2
# measurement_status values in data/measurement_gap.csv -> label shown (icon + text).
STATUS_LABEL = {
    "routine": "✅ routinely monitored",
    "research_only": "🔬 research studies only",
    "no_method": "❌ no working method",
}
STATUS_COLOR = {"routine": "#0aac23", "research_only": "#fbb315", "no_method": "#dc3c3d"}

# How the compartments in measurement_gap.csv map onto the model's categories.
# Value: (list of model destinations to add up, or "wastewater" for the amount
# entering the wastewater system, or None if the model has no such compartment).
COMPARTMENT_TO_MODEL = {
    "surface water": ["Surface water"],
    "soil (incl. sludge-treated)": ["Natural & urban soil", "Sludge-treated soil"],
    "air": ["Air"],
    "wastewater & sewage sludge": "wastewater",
    "sediment": None,
}
MODEL_NOTE = {
    "surface water": "model: surface water",
    "soil (incl. sludge-treated)": "model: natural & urban soil + sludge-treated soil",
    "air": "model: air",
    "wastewater & sewage sludge": "model: everything entering wastewater (passes through, not a final sink)",
    "sediment": "not in this model (it stops at surface water)",
}


@st.cache_data
def predicted_amounts(year: int) -> pd.DataFrame:
    """material, compartment, predicted, pred_Q25, pred_Q75 for the CSV's compartments."""
    rows = []
    for m in nd.MATERIALS:
        f = get_fates(m)
        f = f[f.year == year].set_index("fate")
        links = get_links(m, year)
        for comp, target in COMPARTMENT_TO_MODEL.items():
            if target is None:
                rows.append(dict(material=m, compartment=comp))
            elif target == "wastewater":
                v = links.loc[links.target == "Wastewater", "value"].sum()
                rows.append(dict(material=m, compartment=comp, predicted=v))
            else:
                sub = f.reindex(target).fillna(0)
                rows.append(dict(material=m, compartment=comp, predicted=sub["mean"].sum(),
                                 pred_Q25=sub["Q25"].sum(), pred_Q75=sub["Q75"].sum()))
    return pd.DataFrame(rows)


def sci(x: float) -> str:
    """1.6e9 -> '1.6×10⁹'; small/medium numbers stay plain."""
    if 0.001 <= abs(x) < 100000:
        return f"{x:,.3g}"
    exp = math.floor(math.log10(abs(x)))
    sup = str(exp).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{x / 10**exp:.3g}×10{sup}"


def detection_chart() -> None:
    """'Can anyone even see it?': predicted concentration vs. detection limit, log scale."""
    if not DETECTION_FILE.exists():
        st.info("data/detection_vs_predicted.csv not found.")
        return
    d = pd.read_csv(DETECTION_FILE)
    st.markdown(
        "Predicted environmental concentration next to the lowest concentration the best "
        "published method can detect. Log scale: each grid line is 10× more."
    )
    st.warning(DETECTION_NOTE, icon="ℹ️")

    titles = [
        f"{r.material} in {r.compartment} ({r.predicted_unit}): detection limit ≈ "
        f"<b>{r.gap_factor_approx:,.0f}×</b> higher than predicted"
        for r in d.itertuples()
    ]
    fig = make_subplots(rows=len(d), cols=1, subplot_titles=titles, vertical_spacing=0.32)
    for i, r in enumerate(d.itertuples(), start=1):
        ranged = r.detection_limit_high > r.detection_limit_low
        dl_label = (f"{sci(r.detection_limit_low)}–{sci(r.detection_limit_high)} {r.detection_unit}"
                    if ranged else f"{sci(r.detection_limit_low)} {r.detection_unit}")
        labels = ["Detection limit<br>(best method)", "Predicted<br>(Denmark model)"]
        # Detection limit: label inside the bar, whisker to the upper end of the reported range.
        fig.add_trace(go.Bar(
            x=[r.detection_limit_low], y=[labels[0]], orientation="h",
            marker_color="#666666",
            text=[dl_label], textposition="inside", insidetextanchor="end",
            insidetextfont=dict(color="#ffffff"),
            error_x=dict(type="data", symmetric=False,
                         array=[r.detection_limit_high - r.detection_limit_low], arrayminus=[0],
                         visible=bool(ranged), color="#666666", thickness=1.2, width=5),
            customdata=[r.detection_method],
            hovertemplate="%{y}: %{x:,.3g}<br>%{customdata}<extra></extra>",
            showlegend=False,
        ), row=i, col=1)
        # Predicted value: short bar, label outside.
        fig.add_trace(go.Bar(
            x=[r.predicted_value], y=[labels[1]], orientation="h",
            marker_color=ENV_NODE,
            text=[f"{sci(r.predicted_value)} {r.predicted_unit}"], textposition="outside",
            cliponaxis=False,
            customdata=[r.predicted_note],
            hovertemplate="%{y}: %{x:,.3g}<br>%{customdata}<extra></extra>",
            showlegend=False,
        ), row=i, col=1)
        fig.update_yaxes(categoryorder="array", categoryarray=labels, row=i, col=1)
        lo = min(r.predicted_value, r.detection_limit_low)
        hi = max(r.predicted_value, r.detection_limit_high)
        fig.update_xaxes(type="log", row=i, col=1,
                         range=[math.floor(math.log10(lo)) - 1, math.ceil(math.log10(hi)) + 1.5],
                         title_text=r.detection_unit, gridcolor="rgba(128,128,128,0.2)",
                         dtick=1, exponentformat="power")
    fig.update_annotations(font_size=13, xanchor="left", x=0)
    fig.update_layout(height=170 + 190 * len(d), margin=dict(l=10, r=10, t=40, b=10), bargap=0.35,
                      barmode="overlay")
    st.plotly_chart(fig, width="stretch")
    st.caption(
        DETECTION_NOTE + " Gap factor = detection limit ÷ predicted value, rounded to an order of "
        "magnitude. Whisker on the detection bar = range of reported detection limits. "
        "Bars on a log scale start at the left edge of the axis, so compare where they end."
    )
    st.markdown("**Sources for this chart**")
    st.dataframe(
        d[["material", "compartment", "predicted_value", "predicted_unit", "predicted_note",
           "predicted_source", "detection_limit_low", "detection_limit_high",
           "detection_unit", "detection_method", "detection_source", "gap_factor_approx"]],
        hide_index=True, width="stretch",
        column_config={"predicted_source": st.column_config.LinkColumn("predicted_source"),
                       "detection_source": st.column_config.LinkColumn("detection_source")},
    )


SIZE_FILE = Path(__file__).parent / "data" / "size_detection_limits.csv"
SIZE_ORDER = ["Ag", "TiO2", "ZnO", "CNT"]
SIZE_SETUPS = [("best", "best lab setup"), ("standard", "standard instrument")]
INVISIBLE, INVISIBLE_SOME, DETECTABLE = "#555555", "#b0b0b0", "#ececec"


def parse_size(v) -> tuple[float, float] | None:
    """'21-80' -> (21, 80); '3.5' -> (3.5, 3.5); empty -> None."""
    s = str(v).strip()
    if s in ("", "nan", "None"):
        return None
    lo, _, hi = s.replace("–", "-").partition("-")
    return float(lo), float(hi or lo)


def size_chart() -> None:
    """'The size blind spot': part of the 0-100 nm range below the method's smallest detectable size."""
    if not SIZE_FILE.exists():
        st.info("data/size_detection_limits.csv not found.")
        return
    d = pd.read_csv(SIZE_FILE).set_index("material")

    shown = set()  # legend entry once per kind
    fig = go.Figure()

    def add(kind, y, x, base, text="", hover=""):
        name = {"track": "detectable (0–100 nm range)", "invisible": "invisible to the method",
                "some": "invisible to some standard instruments", "nodata": "no data"}[kind]
        color = {"track": DETECTABLE, "invisible": INVISIBLE, "some": INVISIBLE_SOME,
                 "nodata": "rgba(0,0,0,0)"}[kind]
        fig.add_trace(go.Bar(
            x=[x], base=[base], y=[[y[0]], [y[1]]], orientation="h", marker_color=color,
            name=name, legendgroup=kind, showlegend=kind not in shown and kind != "nodata",
            text=[text], textposition="inside" if kind in ("track", "nodata") else "outside",
            insidetextanchor="middle", cliponaxis=False,
            textfont=dict(color="#666666") if kind in ("track", "nodata") else None,
            hovertemplate=hover + "<extra></extra>" if hover else None,
            hoverinfo=None if hover else "skip",
        ))
        shown.add(kind)

    for m in SIZE_ORDER:
        for key, label in SIZE_SETUPS:
            y = (nd.MATERIAL_LABEL[m], label)
            size = parse_size(d.loc[m, f"min_detectable_size_nm_{key}"]) if m in d.index else None
            if size is None:
                why = " – this method measures metals, not carbon" if m == "CNT" else ""
                add("nodata", y, 100, 0, text=f"<i>no data found{why}</i>")
                continue
            lo, hi = size
            setup = d.loc[m, "setup_best"] if key == "best" else "standard single-particle ICP-MS"
            add("track", y, 100, 0, hover=f"{nd.MATERIAL_LABEL[m]}, {label}: detectable above {hi:g} nm")
            if hi > lo:
                add("invisible", y, lo, 0, hover=f"{nd.MATERIAL_LABEL[m]}, {label}: invisible below {lo:g} nm")
                add("some", y, hi - lo, lo, text=f"{lo:g}–{hi:g} nm",
                    hover=f"{nd.MATERIAL_LABEL[m]}, {label}: smallest detectable size {lo:g}–{hi:g} nm, "
                          f"depending on instrument<br>{setup}")
            else:
                add("invisible", y, lo, 0, text=f"{lo:g} nm",
                    hover=f"{nd.MATERIAL_LABEL[m]}, {label}: invisible below {lo:g} nm<br>{setup}")

    fig.update_layout(
        barmode="overlay", height=150 + 46 * len(SIZE_ORDER) * len(SIZE_SETUPS),
        margin=dict(l=10, r=10, t=10, b=10), bargap=0.3,
        legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, xanchor="left", traceorder="normal"),
        xaxis=dict(range=[0, 100.5], dtick=10, ticksuffix=" nm", gridcolor="rgba(128,128,128,0.2)",
                   title_text="particle size – the nanomaterial range is under 100 nm (EU definition)"),
        yaxis=dict(autorange="reversed"),
    )
    st.plotly_chart(fig, width="stretch")
    st.caption(
        "Single-particle ICP-MS is the best current method for metal nanoparticles. Particles "
        "smaller than these sizes are invisible to it, and standard instruments miss a large part "
        "of the nano range."
    )
    st.markdown("**Sources for this chart**")
    st.markdown(
        "- **Best lab setup** (Ag 3.5 nm, TiO₂ 12.1 nm): Hadioui M, Knapp G, Azimzada A, "
        "Jreije I, Frechette-Viens L, Wilkinson KJ (2019). *Lowering the Size Detection Limits "
        "of Ag and TiO2 Nanoparticles by Single Particle ICP-MS.* Analytical Chemistry. "
        "[PubMed](https://pubmed.ncbi.nlm.nih.gov/?term=Lowering+the+Size+Detection+Limits+of+Ag+and+TiO2+Nanoparticles+by+Single+Particle+ICP-MS)\n"
        "- **Standard instrument** (21–80 nm, TiO₂ and ZnO): Lee S, Bi X, Reed RB, Ranville JF, "
        "Herckes P, Westerhoff P (2014). *Nanoparticle size detection limits by single particle "
        "ICP-MS for 40 elements.* Environ Sci Technol 48(17):10291–10300. "
        "<https://doi.org/10.1021/es502422v>"
    )
    st.dataframe(
        d.reset_index().replace({"material": nd.MATERIAL_LABEL}), hide_index=True, width="stretch",
        column_config={"source_best": st.column_config.LinkColumn("source_best"),
                       "source_standard": st.column_config.LinkColumn("source_standard")},
    )


def tab_measure() -> None:
    """Tab 3: Can anyone measure it?"""
    intro(
        "For each material and each place in nature, we searched the published literature: "
        "is it routinely monitored there, only studied in research, or is there no working method at all?"
    )
    if not MEASUREMENT_FILE.exists():
        st.error("data/measurement_gap.csv not found.")
        return

    df = pd.read_csv(MEASUREMENT_FILE)
    df.columns = [c.strip().lower() for c in df.columns]
    df["material"] = df["material"].str.strip()
    df["compartment"] = df["compartment"].str.strip().str.lower()
    df["measurement_status"] = df["measurement_status"].str.strip().str.lower()
    df = df.merge(predicted_amounts(year), on=["material", "compartment"], how="left")
    df["status_label"] = df["measurement_status"].map(STATUS_LABEL).fillna(df["measurement_status"])

    # Headline numbers
    n_routine = (df.measurement_status == "routine").sum()
    unmonitored = df.loc[df.measurement_status != "routine"]
    final_sinks = unmonitored[unmonitored.compartment != "wastewater & sewage sludge"]
    c1, c2, c3 = st.columns([1.3, 1, 1])
    c1.markdown(
        f'<div class="hero">{n_routine} <span>of {len(df)}</span></div>'
        '<div class="hero-label">material × compartment pairs routinely monitored</div>',
        unsafe_allow_html=True,
    )
    c2.metric("…with no working method found", f"{(df.measurement_status == 'no_method').sum()}")
    c3.metric(
        f"No routine monitoring found ({year})",
        fmt_t(final_sinks["predicted"].fillna(0).sum()),
        help="Predicted release to water, soil & air. Sum over all four materials of surface water "
             "+ soil + air, for pairs where we found no routine monitoring. Wastewater is excluded "
             "because it is a pathway, not a final destination; subsurface and sediment are not in the table.",
    )

    # Grid: compartments x materials
    st.subheader("Is it measured?")
    order = list(COMPARTMENT_TO_MODEL)
    grid = (
        df.pivot_table(index="compartment", columns="material", values="status_label", aggfunc="first")
        .reindex(index=[c for c in order if c in set(df.compartment)] +
                 sorted(set(df.compartment) - set(order)))
        .reindex(columns=[m for m in nd.MATERIALS if m in set(df.material)])
        .rename(columns=nd.MATERIAL_LABEL)
    )
    st.dataframe(grid.fillna("–"), width="stretch")

    takeaway(f"We found routine monitoring for {n_routine} of {len(df)} material–compartment pairs: "
             "as far as we can tell, the model's predictions go unchecked in the field.")

    dm = df[df.material == material].copy()
    dm["order"] = dm.compartment.map({c: i for i, c in enumerate(order)})
    dm = dm.sort_values("order", ascending=False)

    with st.expander(f"{nd.MATERIAL_NAMES[material]} in {year}: predicted amount vs. monitoring status"):
        has_pred = dm.predicted.notna()
        fig = go.Figure(go.Bar(
            x=dm.predicted.fillna(0),
            y=[c + " (pathway)" if c == "wastewater & sewage sludge" else c for c in dm.compartment],
            orientation="h",
            marker=dict(color=[STATUS_COLOR.get(s, GREY_NODE) for s in dm.measurement_status],
                        opacity=[0.45 if c == "wastewater & sewage sludge" else 1.0 for c in dm.compartment]),
            text=[f"{fmt_t(v)}  ·  {lab}" if ok else f"no model value  ·  {lab}"
                  for v, lab, ok in zip(dm.predicted.fillna(0), dm.status_label, has_pred)],
            textposition="outside",
            cliponaxis=False,
            customdata=[MODEL_NOTE.get(c, "") for c in dm.compartment],
            hovertemplate="%{y}: %{x:,.1f} t/yr<br>%{customdata}<extra></extra>",
            error_x=dict(
                type="data", symmetric=False,
                array=(dm.pred_Q75 - dm.predicted).clip(lower=0).fillna(0),
                arrayminus=(dm.predicted - dm.pred_Q25).clip(lower=0).fillna(0),
                color="rgba(128,128,128,0.8)", thickness=1.2, width=4,
            ),
        ))
        xmax = float((dm[["predicted", "pred_Q75"]].max(axis=1)).max() or 1)
        fig.update_layout(
            height=110 + 55 * len(dm), margin=dict(l=10, r=10, t=10, b=10),
            xaxis=dict(title="tonnes per year (model mean; whiskers Q25–Q75)",
                       range=[0, xmax * 1.9], gridcolor="rgba(128,128,128,0.15)"),
        )
        st.plotly_chart(fig, width="stretch")
        st.caption("Bar colour = monitoring status. Model mapping: "
                   + "; ".join(f"**{k}** → {v}" for k, v in MODEL_NOTE.items()) + ".")

    with st.expander("Can anyone even see it? Detection limits vs. predicted concentrations"):
        detection_chart()

    with st.expander("The size blind spot: particles too small to detect"):
        size_chart()

    with st.expander(f"Evidence table for {nd.MATERIAL_NAMES[material]}"):
        cols = ["compartment", "status_label", "confidence", "best_method", "main_obstacle", "evidence", "source"]
        st.dataframe(
            dm.sort_values("order")[[c for c in cols if c in dm.columns]],
            hide_index=True, width="stretch",
            column_config={"status_label": "status", "source": st.column_config.LinkColumn("source")},
        )

    with st.expander("Details & sources"):
        st.caption(
            "Status, method and obstacle come from our own literature search (data/measurement_gap.csv, "
            "compiled with Claude chat and reviewed by Eva); “confidence” is how sure we are of that "
            "assessment. It was a quick search, not a systematic review: absence of evidence in our "
            "search is not proof that nobody measures it."
        )


def about_section() -> None:
    with st.expander("About the data and methods"):
        st.markdown(
            f"""
{DATA_CITATION}

**What the model is.** Empa's *dynamic probabilistic material flow analysis* estimates, year by
year, how much of each engineered nanomaterial is produced in Europe, put into products,
released during use and disposal, and where it ends up. Every input is a probability
distribution; the model is run many times, giving a mean and percentiles for each flow.

**What this app does with it.** The raw files list 171–244 flows between ~150 model nodes per
material. This app groups those nodes into {len(nd.STAGES)} stages and sorts every end point into
one of {len(nd.FATES)} destinations. In-use stock = what goes into products minus what leaves them
that year. Nothing is re-modelled: all numbers come from the published files.

**What it is not.** These are estimates from a model, not measured concentrations.
Europe (EU) as a whole, model years 2000–2020. Units are not stated in the Zenodo files; we label
them tonnes per year, as in the paper. Stage grouping rules: see nano_data.py → stage_of() and fate_of().
"""
        )


tab1, tab2, tab3 = st.tabs(["How does it get in?", "Where does it end up?", "Can anyone measure it?"])
with tab1:
    tab_get_in()
with tab2:
    tab_end_up()
with tab3:
    tab_measure()

st.divider()
about_section()
st.caption(DATA_CITATION)
