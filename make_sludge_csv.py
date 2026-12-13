"""Turn the Eurostat sewage-sludge download into a plain CSV the app can read.

Inputs (both gzip-compressed, read with Python's built-in gzip module):
  data/env_ww_spd.csv.gz       the data (SDMX-CSV), downloaded from
      https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/ENV_WW_SPD/?format=SDMX-CSV&compressed=true
  data/env_ww_spd.sdmx.xml.gz  the dataset's structure file: used only for country and indicator names

Output:
  data/eurostat_sludge.csv     one row per country x year x indicator x plant type x unit

Run with:  python make_sludge_csv.py
"""

import gzip
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent / "data"
SRC = DATA / "env_ww_spd.csv.gz"
STRUCTURE = DATA / "env_ww_spd.sdmx.xml.gz"
OUT = DATA / "eurostat_sludge.csv"

NS = {
    "s": "http://www.sdmx.org/resources/sdmxml/schemas/v2_1/structure",
    "c": "http://www.sdmx.org/resources/sdmxml/schemas/v2_1/common",
}
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"


def code_names(codelist_id: str) -> dict[str, str]:
    """English names for one code list in the structure file, e.g. {'AT': 'Austria'}."""
    with gzip.open(STRUCTURE, "rb") as f:
        root = ET.fromstring(f.read())
    for cl in root.iter(f"{{{NS['s']}}}Codelist"):
        if cl.get("id") == codelist_id:
            names = {}
            for code in cl.findall("s:Code", NS):
                en = [n.text for n in code.findall("c:Name", NS) if n.get(XML_LANG) == "en"]
                names[code.get("id")] = en[0] if en else code.get("id")
            return names
    raise KeyError(codelist_id)


def main() -> None:
    with gzip.open(SRC, "rt", encoding="utf-8") as f:
        raw = pd.read_csv(f)

    out = pd.DataFrame({
        "country_code": raw["geo"],
        "country": raw["geo"].map(code_names("GEO")),
        "year": raw["TIME_PERIOD"],
        "indicator": raw["ww_tpar"],
        "indicator_name": raw["ww_tpar"].map(code_names("WW_TPAR")),
        "plant_type": raw["ww_tp"],
        "unit": raw["unit"],
        "value": raw["OBS_VALUE"],
        "flag": raw["OBS_FLAG"].map(code_names("OBS_FLAG")),
    })
    out = out.sort_values(["country_code", "indicator", "plant_type", "unit", "year"])
    out.to_csv(OUT, index=False)
    print(f"Wrote {len(out):,} rows to {OUT} "
          f"({out.country_code.nunique()} countries, {out.year.min()}–{out.year.max()}; "
          f"Eurostat last update: {raw['LAST UPDATE'].iloc[0]})")


if __name__ == "__main__":
    main()
