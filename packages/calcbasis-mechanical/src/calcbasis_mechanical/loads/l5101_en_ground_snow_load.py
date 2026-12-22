"""mechanical/L-5101 — characteristic ground snow load, EN 1991-1-3 Annex C."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_snow import en1991_1_3

CALC_ID = "mechanical/L-5101"

# Table C.1: s_k = (a Z + b) [1 + (A/c)²]
QUADRATIC = {
    "alpine": (0.642, 0.009, 728.0),
    "central_east": (0.264, -0.002, 256.0),
    "greece": (0.420, -0.030, 917.0),
    "iberian_peninsula": (0.190, -0.095, 524.0),
    "mediterranean": (0.498, -0.209, 452.0),
}
# Table C.1: s_k = a Z + b + A/c
LINEAR = {
    "central_west": (0.164, -0.082, 966.0),
    "sweden_finland": (0.790, 0.375, 336.0),
    "uk_ireland": (0.140, -0.1, 501.0),
}


def _formula(v, ctx):
    region, zone, height = v["climatic_region"], v["zone_number"], v["altitude"]
    a, b, c = (QUADRATIC | LINEAR)[region]
    base = a * zone + b
    load = base * (1.0 + (height / c) ** 2) if region in QUADRATIC else base + height / c
    if load <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the expression gives no snow load for zone {zone:g} at this altitude.",
            hint="Check the zone number on the map of the region.",
        )
    if height > 1500.0:
        ctx.warn("high_site", "Above 1500 m ask the national authority or use local records.")
    return {"ground_snow_load": load, "sea_level_load": base}


register(
    Calculation(
        id=CALC_ID,
        name="Ground snow load from zone and altitude (EN 1991-1-3)",
        version="1.0.0",
        summary="Characteristic snow load on the ground from the climatic region, the zone number of the European snow map and the altitude of the site, by EN 1991-1-3 Annex C, Table C.1.",
        keywords=(
            "EN 1991-1-3",
            "ground snow load",
            "snow zone",
            "altitude",
            "characteristic snow load",
            "European snow map",
            "sk",
            "欧标地面雪荷载",
            "雪荷载分区",
            "海拔 雪压",
        ),
        inputs=(
            Param("climatic_region", "Climatic region of Figure C.1.", kind="choice", choices=(*QUADRATIC, *LINEAR)),
            Param("zone_number", "Zone number on the map of the region.", symbol="Z", hard_min=0.5, hard_max=10.0),
            Param(
                "altitude", "Altitude of the site above sea level.", unit="m", symbol="A", hard_min=0.0, hard_max=3000.0
            ),
        ),
        outputs=(
            Output("ground_snow_load", "Characteristic snow load on the ground, 50 years.", "kN/m^2", "s_k"),
            Output("sea_level_load", "Value of the expression at sea level.", "kN/m^2", "s_0"),
        ),
        formulas=(
            "Alpine: s_k = (0.642 Z + 0.009) [1 + (A/728)²]; Central East: (0.264 Z − 0.002) [1 + (A/256)²]",
            "Greece: (0.420 Z − 0.030) [1 + (A/917)²]; Iberian Peninsula: (0.190 Z − 0.095) [1 + (A/524)²]; Mediterranean: (0.498 Z − 0.209) [1 + (A/452)²]",
            "Central West: s_k = 0.164 Z − 0.082 + A/966; Sweden, Finland: 0.790 Z + 0.375 + A/336; UK, Ireland: 0.140 Z − 0.1 + A/501",
        ),
        assumptions=("The zone number is read from the map of the region, Figures C.2 to C.10.",),
        limitations=(
            "The annex is informative. The National Annex gives the values to use and often differs, for example in Germany, the UK and France.",
            "Norway, Iceland, Poland and the Czech Republic have their own maps with loads.",
        ),
        sources=(
            en1991_1_3(
                "Annex C, Table C.1", "Coefficients of the eight altitude expressions read from the table image."
            ),
        ),
        related=(
            "mechanical/L-5102",
            "mechanical/L-1006",
        ),
        formula=_formula,
    )
)
