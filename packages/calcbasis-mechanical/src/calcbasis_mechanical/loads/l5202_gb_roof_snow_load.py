"""mechanical/L-5202 — characteristic roof snow load s_k = μ_r s_0, GB 50009-2012 7.1.1 and GB 55001-2021 4.5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .l5203_gb_snow_distribution import roof_coefficients

CALC_ID = "mechanical/L-5202"

GB_50009 = Source(
    title="GB 50009-2012, Load code for the design of building structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="7.1.1, expression (7.1.1); 7.1.2; 7.1.4; 7.1.5",
    note="s_k = μ_r s_0 on the horizontal projection of the roof; 50-year basic snow pressure, 100-year for "
    "snow-sensitive structures; mountain sites without data 1.2 times the value of nearby open flat ground; "
    "combination, frequent and quasi-permanent factors 0.7, 0.6 and 0.5, 0.2, 0 for snow zones I, II, III. "
    "Read from a public full-text copy of the 2012 edition (yuanlin8.com building code library).",
)
GB_55001 = Source(
    title="GB 55001-2021, General code for engineering structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="4.5.1, 4.5.2, 4.5.7",
    note="Snow load is μ_r times the basic snow pressure; snow-sensitive structures are raised by the ratio "
    "of the 100-year to the 50-year snow pressure; factors 0.7, 0.6 and 0.5, 0.2 or 0. Read from a public "
    "full-text copy (yuanlin8.com building code library).",
)

QUASI_PERMANENT = {"I": 0.5, "II": 0.2, "III": 0.0}


def _formula(v, ctx):
    mu = v["distribution_coefficient"]
    roof = v["roof_shape"]
    if mu is not None and roof is not None:
        raise CalcError("conflicting_inputs", f"{CALC_ID}: give distribution_coefficient or roof_shape, not both.", hint="roof_shape computes μ_r (mechanical/L-5203).")  # fmt: skip
    if mu is None:
        if roof is None:
            raise CalcError("missing_input", f"{CALC_ID}: give distribution_coefficient, or roof_shape with its geometry.", hint="μ_r from GB 50009 Table 7.2.1.")  # fmt: skip
        coeffs = roof_coefficients(roof, v["roof_angle"], v["rise"], v["span"])
        mu, mu_max = coeffs["uniform_coefficient"], coeffs["maximum_coefficient"]
    else:
        mu_max = mu
    s0 = v["basic_snow_pressure"]
    if v["snow_sensitive"] == "yes":
        s100 = v["snow_pressure_100_year"]
        if s100 is None:
            raise CalcError("missing_input", f"{CALC_ID}: a snow-sensitive structure needs snow_pressure_100_year.", hint="GB 55001 4.5.2 raises the load by the ratio of the 100-year to the 50-year snow pressure.")  # fmt: skip
        s0 = max(s0, s100)
    if v["site"] == "mountain":
        s0 *= 1.2
    out = {
        "snow_load": mu * s0,
        "snow_load_nonuniform_max": mu_max * s0,
        "snow_pressure_used": s0,
        "distribution_coefficient": mu,
        "combination_factor": 0.7,
        "frequent_factor": 0.6,
    }
    if v["snow_zone"] is not None:
        out["quasi_permanent_factor"] = QUASI_PERMANENT[v["snow_zone"]]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Roof snow load s_k = μ_r s_0 (GB 50009)",
        version="1.0.0",
        summary=(
            "Characteristic snow load on the horizontal projection of a roof by GB 50009-2012 7.1.1 and "
            "GB 55001-2021 4.5.1: s_k = μ_r s_0. μ_r can be given or computed for single-pitch, duopitch and "
            "arch roofs, which also gives the largest non-uniform load. Snow-sensitive structures use the "
            "100-year snow pressure, and mountain sites without data 1.2 times the open-ground value. The "
            "combination, frequent and quasi-permanent factors are returned. City snow pressures are not included."
        ),
        keywords=(
            "GB 50009",
            "GB 55001",
            "snow load",
            "roof snow load",
            "basic snow pressure",
            "snow distribution coefficient",
            "Chinese snow load",
            "雪荷载标准值",
            "屋面雪荷载",
            "基本雪压",
            "积雪分布系数",
            "雪荷载准永久值系数",
            "国标雪荷载",
        ),
        inputs=(
            Param(
                "basic_snow_pressure",
                "Basic snow pressure s_0 (50-year).",
                unit="kPa",
                symbol="s_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=2.0,
                range_reason="basic snow pressures in China are up to about 1.6 kN/m²",
            ),
            Param(
                "distribution_coefficient",
                "Roof snow distribution coefficient μ_r. Optional: or give roof_shape.",
                symbol="μ_r",
                required=False,
                hard_min=0.0,
                hard_max=5.0,
            ),
            Param(
                "roof_shape",
                "single_pitch, duopitch or arch, to compute μ_r. Optional.",
                kind="choice",
                choices=("single_pitch", "duopitch", "arch"),
                required=False,
            ),
            Param(
                "roof_angle",
                "Roof slope α, for pitched roofs.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "rise",
                "Rise f of an arch roof.",
                unit="m",
                symbol="f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "span",
                "Span l of an arch roof.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "snow_sensitive",
                "yes for snow-sensitive structures such as light roofs.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an ordinary structure; light and long-span roofs are often snow-sensitive",
            ),
            Param(
                "snow_pressure_100_year",
                "100-year snow pressure s_100, for snow-sensitive structures.",
                unit="kPa",
                symbol="s_100",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "site",
                "open (flat open ground) or mountain (no local data: 1.2 times, 7.1.4).",
                kind="choice",
                choices=("open", "mountain"),
                default="open",
                default_reason="the basic snow pressure applies as given",
            ),
            Param(
                "snow_zone",
                "Snow zone I, II or III for the quasi-permanent factor. Optional.",
                kind="choice",
                choices=("I", "II", "III"),
                required=False,
            ),
        ),
        outputs=(
            Output("snow_load", "Characteristic roof snow load, uniform distribution.", "kPa", "s_k"),
            Output("snow_load_nonuniform_max", "Largest load of the non-uniform distribution.", "kPa", "s_k,max"),
            Output("snow_pressure_used", "Snow pressure the coefficient was applied to.", "kPa", "s_0,d"),
            Output("distribution_coefficient", "Distribution coefficient used.", "1", "μ_r", intermediate=True),
            Output("combination_factor", "Combination value factor.", "1", "ψ_c", intermediate=True),
            Output("frequent_factor", "Frequent value factor.", "1", "ψ_f", intermediate=True),
            Output(
                "quasi_permanent_factor",
                "Quasi-permanent value factor of the snow zone.",
                "1",
                "ψ_q",
                intermediate=True,
            ),
        ),
        formulas=("s_k = μ_r·s_0", "s_0 → s_100 for snow-sensitive structures; ×1.2 on mountain sites without data"),
        assumptions=("The load acts on the horizontal projection of the roof.",),
        limitations=(
            "City basic snow pressures and snow zones (appendix E.5) are not included.",
            "Only the roof shapes of mechanical/L-5203 are computed; give μ_r for others.",
        ),
        sources=(GB_50009, GB_55001),
        related=("mechanical/L-5203", "mechanical/L-1006", "mechanical/L-1003"),
        formula=_formula,
    )
)
