"""mechanical/G-8004 — US building code deflection limits, IBC Table 1604.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8004"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# Table 1604.3: (L, S or W, D + L) as the divisor of l; None where the table has a dash.
LIMITS = {
    "roof_plaster_ceiling": (360, 360, 240),
    "roof_nonplaster_ceiling": (240, 240, 180),
    "roof_no_ceiling": (180, 180, 120),
    "floor": (360, None, 240),
    "wall_plaster_finish": (None, 360, None),
    "wall_brittle_finish": (None, 240, None),
    "wall_flexible_finish": (None, 120, None),
    "farm_building": (None, None, 180),
    "greenhouse": (None, None, 120),
    # footnote a: formed metal roofing and siding
    "metal_roofing_siding": (None, None, 60),
    "secondary_roof_member": (150, None, None),
    "secondary_wall_member": (None, 90, None),
}

IBC = Source(
    title="International Building Code, Table 1604.3 Deflection limits, as adopted in 780 CMR (Massachusetts State "
    "Building Code) chapter 16",
    license_status="public_domain",
    note="Read on the published text of 780 CMR 1604.3, which reproduces the IBC table. L / S or W / D + L: roof "
    "members supporting plaster ceiling l/360, l/360, l/240; supporting nonplaster ceiling l/240, l/240, l/180; not "
    "supporting ceiling l/180, l/180, l/120; floor members l/360, –, l/240; exterior walls and interior partitions "
    "with brittle finishes –, l/240, –; with flexible finishes –, l/120, –; farm buildings D + L l/180; greenhouses "
    "l/120. Note a: formed metal roofing and siding: total load l/60; secondary roof members live l/150; secondary "
    "wall members wind l/90. Note f: wind load may be taken as 0.7 times the component and cladding loads (the "
    "factor in this edition; later IBC editions changed it, check the edition in force). Note g: for steel members "
    "the dead load is taken as zero. Note i: for cantilevers l is twice the cantilever length. Adopted building "
    "codes are law and free to read (Veeck v. SBCCI).",
)

NYC = Source(
    title="New York City Building Code (based on the IBC), Table 1604.3 Deflection limits",
    license_status="public_domain",
    note="Read in the public online code library of the city. Exterior walls and interior partitions with plaster or "
    "stucco finishes: S or W l/360. The text of 780 CMR above does not have this row.",
)


def _formula(v, ctx):
    kind = v["member_type"]
    lim_l, lim_sw, lim_t = LIMITS[kind]
    span = v["span"] * (2.0 if v["cantilever"] == "yes" else 1.0)
    d_live, d_sw, d_dead = v["live_deflection"], v["snow_wind_deflection"], v["dead_deflection"]
    if d_live is None and d_sw is None and d_dead is None:
        raise CalcError("missing_input", "Give at least one deflection to check.",
                        hint="Enter live_deflection, snow_wind_deflection or dead_deflection.")  # fmt: skip
    out = {"design_length": span}
    for key, lim in (("live", lim_l), ("snow_wind", lim_sw), ("total", lim_t)):
        out[f"{key}_limit"] = span / lim if lim else None
        out[f"{key}_ratio"] = None
    if d_live is not None and lim_l:
        out["live_ratio"] = d_live / out["live_limit"]
    if d_sw is not None and lim_sw:
        out["snow_wind_ratio"] = d_sw / out["snow_wind_limit"]
    total = None
    if lim_t:
        dead = 0.0 if v["material"] == "steel" else (d_dead or 0.0)
        if kind == "metal_roofing_siding":
            total = dead + (d_live or 0.0) + (d_sw or 0.0)
        elif d_live is not None:
            total = dead + d_live
        if total is not None:
            out["total_ratio"] = total / out["total_limit"]
    out["total_deflection"] = total
    for key in ("live", "snow_wind", "total"):
        r = out[f"{key}_ratio"]
        if r is not None and r > 1.0 + 1e-12:
            ctx.warn(f"{key}_limit_exceeded", f"The {key.replace('_', ' ')} deflection exceeds its limit.")
    if all(out[f"{k}_ratio"] is None for k in ("live", "snow_wind", "total")):
        ctx.warn("nothing_checked", "Table 1604.3 has no limit for the deflections given for this member type.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="US deflection limits to IBC Table 1604.3 (L/360, L/240 and others)",
        version="1.1.0",
        summary=(
            "Deflection limits of IBC Table 1604.3 for roof members, floor members, walls and partitions, farm "
            "buildings, greenhouses and formed metal roofing, with the cantilever rule and the steel dead load rule, "
            "and the ratio of the computed deflections to them."
        ),
        keywords=(
            "IBC 1604.3",
            "deflection limit L/360",
            "L/240 deflection",
            "US deflection limits",
            "美标 挠度限值",
            "IBC 挠度",
        ),
        inputs=(
            Param(
                "member_type",
                "Kind of member, as the rows of Table 1604.3 and its note a.",
                kind="choice",
                choices=tuple(LIMITS),
                symbol="type",
            ),
            Param("span", "Span l (or cantilever length).", unit="mm", symbol="l", **_POS),
            Param(
                "live_deflection",
                "Deflection under live load L.",
                unit="mm",
                symbol="Δ_L",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "snow_wind_deflection",
                "Deflection under snow S or wind W (wind may use 0.7 × components and cladding loads).",
                unit="mm",
                symbol="Δ_S/W",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "dead_deflection",
                "Deflection under dead load D (ignored for steel members).",
                unit="mm",
                symbol="Δ_D",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "material",
                "Member material (note g: dead load taken as zero for steel).",
                kind="choice",
                choices=("steel", "other"),
                symbol="mat",
                required=False,
                default="steel",
                default_reason="Steel members.",
            ),
            Param(
                "cantilever",
                "Whether the member is a cantilever (note i: l = 2 × length).",
                kind="choice",
                choices=("no", "yes"),
                symbol="cant",
                required=False,
                default="no",
                default_reason="Simple span.",
            ),
        ),  # fmt: skip
        outputs=(
            Output("live_limit", "Live load limit.", "mm", "l/n_L"),
            Output("snow_wind_limit", "Snow or wind limit.", "mm", "l/n_S/W"),
            Output("total_limit", "D + L limit.", "mm", "l/n_D+L"),
            Output("live_ratio", "Δ_L over its limit.", "1", "Δ_L/lim"),
            Output("snow_wind_ratio", "Δ_S/W over its limit.", "1", "Δ_S/W/lim"),
            Output("total_ratio", "Δ_D+L over its limit.", "1", "Δ_D+L/lim"),
            Output("design_length", "l used (twice the length for a cantilever).", "mm", "l", intermediate=True),
            Output("total_deflection", "Δ_D + Δ_L used (Δ_D = 0 for steel).", "mm", "Δ_D+L", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "floor: Δ_L ≤ l/360, Δ_D+L ≤ l/240;   roof under L or S: l/360, l/240, l/180 by ceiling",
            "walls: Δ_W ≤ l/240 (brittle), l/120 (flexible);   metal roofing Δ_total ≤ l/60",
            "steel: Δ_D = 0 in D + L;   cantilever: l = 2 × length",
        ),
        assumptions=("Deflections are computed elsewhere from the service loads named in the table.",),
        limitations=(
            "Glass supports (2403), aluminum members (note h), wood creep (note d) and ponding (note e) are not "
            "covered; ponding is checked by G-1009.",
        ),
        sources=(IBC, NYC),
        related=("mechanical/G-8001", "mechanical/G-8006", "mechanical/G-1009"),
        formula=_formula,
    )
)
