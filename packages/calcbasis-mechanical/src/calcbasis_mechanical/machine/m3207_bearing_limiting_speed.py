"""mechanical/M-3207 — limiting speed of a rolling bearing corrected for load, and speed factor n·d_m."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-3207"
NSK = Source(
    title="Rolling Bearings (catalogue E1102m)",
    publisher="NSK",
    license_status="cite_only",
    section="5.1 and 5.1.1, figures 5.1 and 5.2, table 5.2, pages A098 and A099",
    url="https://www.nsk.com/content/dam/nsk/common/catalogs/ctrgPdf/e1102m.pdf",
    note="Correction of the limiting speed for the load and for axial load, factors for high-speed operation. The two charts "
    "were read off to about ±0.005.",
)
INSIGHT = Source(
    title="Limiting Speed (Technical Insight)",
    publisher="NSK Americas",
    license_status="cite_only",
    section="page 2, table of correction factors",
    url="https://www.nsk.com/content/dam/nsk/am/en_us/documents/bearings-americas/TI%20Limiting%20Speed.pdf",
    note="Second print of the charts; high-speed factors of cylindrical and spherical roller bearings.",
)
RATIOS = tuple(float(x) for x in range(5, 16))
_BALL = (0.670, 0.744, 0.808, 0.863, 0.909, 0.945, 0.972, 0.990, 1.0, 1.0, 1.0)
_ROLLER = (0.627, 0.698, 0.761, 0.817, 0.866, 0.906, 0.940, 0.966, 0.984, 0.996, 1.0)
_SPHERICAL = (0.708, 0.784, 0.848, 0.900, 0.942, 0.972, 0.991, 1.0, 1.0, 1.0, 1.0)
LOAD = {
    "deep_groove_ball": _BALL,
    "angular_contact_ball": _BALL,
    "cylindrical_roller": _ROLLER,
    "tapered_roller": _ROLLER,
    "spherical_roller": _SPHERICAL,
}
AXIAL_RATIOS = (0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0)
_DOUBLE = (1.0, 0.908, 0.852, 0.810, 0.776, 0.725, 0.687, 0.658, 0.627, 0.600)
AXIAL = {
    "deep_groove_ball": (1.0, 0.989, 0.968, 0.952, 0.940, 0.922, 0.909, 0.900, 0.886, 0.867),
    "angular_contact_ball": (1.0, 1.0, 1.0, 1.0, 1.0, 0.997, 0.993, 0.990, 0.986, 0.978),
    "tapered_roller": _DOUBLE,
    "spherical_roller": _DOUBLE,
}
HIGH_SPEED = {
    "deep_groove_ball": 2.5,
    "angular_contact_ball": 1.5,
    "cylindrical_roller": 2.0,
    "tapered_roller": 2.0,
    "spherical_roller": 1.5,
}


def _read(x: float, xs: tuple[float, ...], ys: tuple[float, ...]) -> float:
    if x <= xs[0]:
        return ys[0]
    for i in range(len(xs) - 1):
        if x <= xs[i + 1]:
            return ys[i] + (x - xs[i]) / (xs[i + 1] - xs[i]) * (ys[i + 1] - ys[i])
    return ys[-1]


def _formula(v, ctx):
    kind = v["bearing_kind"]
    bore, outside = v["bore"], v["outside_diameter"]
    if outside <= bore:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outside diameter ({outside:g} mm) is not larger than the bore ({bore:g} mm).",
            hint="Give the bore d and the outside diameter D of the bearing.",
        )
    ratio = v["dynamic_load_rating"] / v["load"]
    if ratio < RATIOS[0]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: C/P is {ratio:.3g}. The chart starts at 5.",
            hint="Use a larger bearing, or ask the maker for the speed limit under this heavy load.",
        )
    by_load = _read(ratio, RATIOS, LOAD[kind])
    share = v["axial_load"] / v["radial_load"] if v["axial_load"] and v["radial_load"] else 0.0
    if v["axial_load"] and v["radial_load"] is None:
        need(CALC_ID, v, "the effect of the axial load", "radial_load")
    by_axial = 1.0
    if share > AXIAL_RATIOS[0]:
        if kind not in AXIAL or share > AXIAL_RATIOS[-1]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the axial load is {share:.3g} times the radial load, outside of the chart for this bearing.",
                hint="The chart ends at 2 and has no curve for cylindrical roller bearings. Ask the maker for the speed limit.",
            )
        by_axial = _read(share, AXIAL_RATIOS, AXIAL[kind])
    corrected = v["limiting_speed"] * by_load * by_axial
    highest = corrected * HIGH_SPEED[kind]
    speed, mean = v["speed"], (bore + outside) / 2.0
    out = {
        "corrected_speed": corrected,
        "speed_utilization": speed / corrected,
        "load_correction": by_load,
        "axial_correction": by_axial,
        "high_speed_limit": highest,
        "speed_factor": speed * mean / 1e6,
        "bore_speed_factor": speed * bore / 1e6,
    }
    if v["speed_factor_limit"] is not None:
        out["speed_factor_utilization"] = out["speed_factor"] / v["speed_factor_limit"]
        if out["speed_factor_utilization"] > 1.0:
            ctx.warn(
                "factor_too_high",
                "The speed factor n·d_m is above the limit that you gave, such as that of the grease.",
            )
    if speed > highest:
        ctx.warn("far_too_fast", "The speed is above the limit for high-speed operation too. Choose another bearing.")
    elif speed > corrected:
        ctx.warn(
            "too_fast",
            "The speed is above the corrected limiting speed. It is possible only with special measures: closer tolerances, clearance, "
            "cage and jet, mist or air-oil lubrication. Ask the maker.",
        )
    elif speed > 0.7 * v["limiting_speed"]:
        ctx.warn("fast", "The speed is above 70 % of the limiting speed. Choose an oil or grease for high speed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Limiting speed of a rolling bearing and speed factor",
        version="1.0.0",
        summary="Corrects the limiting speed in the bearing catalogue for heavy load and for axial load, compares it with the speed of the "
        "machine and gives the speed factor n·d_m.",
        keywords=(
            "bearing limiting speed",
            "maximum bearing speed",
            "speed factor",
            "ndm value",
            "dn value",
            "DN factor",
            "n dm",
            "high-speed bearing",
            "speed limit correction factor",
            "轴承极限转速",
            "极限转速",
            "dn值",
            "ndm值",
            "速度因数",
            "高速轴承",
        ),
        inputs=(
            Param("bearing_kind", "Kind of bearing.", kind="choice", symbol="kind", choices=tuple(LOAD)),
            positive("speed", "Speed of the machine.", "rpm", "n"),
            positive(
                "limiting_speed",
                "Limiting speed from the catalogue, for grease or for oil as you use it.",
                "rpm",
                "N_max",
            ),
            positive("bore", "Bore of the bearing.", "mm", "d"),
            positive("outside_diameter", "Outside diameter of the bearing.", "mm", "D"),
            positive("dynamic_load_rating", "Basic dynamic load rating.", "kN", "C"),
            positive("load", "Equivalent dynamic load.", "kN", "P"),
            Param(
                "axial_load",
                "Axial load.",
                unit="kN",
                symbol="F_a",
                default=0.0,
                default_reason="radial load only",
                hard_min=0.0,
            ),
            optional("radial_load", "Radial load. Needed with an axial load.", "kN", "F_r"),
            optional(
                "speed_factor_limit",
                "Highest n·d_m in millions of mm/min, such as 0.5 for a common grease. Take it from the data sheet.",
                None,
                "A_lim",
            ),
        ),
        outputs=(
            Output("corrected_speed", "Limiting speed corrected for the loads.", "rpm", "n_lim"),
            Output("speed_utilization", "Speed over corrected limiting speed.", "1", "n/n_lim"),
            Output("load_correction", "Correction for the load ratio C/P.", "1", "f_P"),
            Output("axial_correction", "Correction for the axial load.", "1", "f_a"),
            Output(
                "high_speed_limit", "Highest speed with all measures for high-speed operation. Oil only.", "rpm", "n_hs"
            ),
            Output("speed_factor", "Speed times mean diameter, in millions of mm/min.", "1", "A_m"),
            Output("bore_speed_factor", "Speed times bore, in millions of mm/min.", "1", "A_d"),
            Output("speed_factor_utilization", "Speed factor over its limit.", "1", "A_m/A_lim"),
        ),
        formulas=(
            "n ≤ n_lim = f_P·f_a·N_max",
            "f_P from C/P, f_a from F_a/F_r (charts of the maker)",
            "n_hs = k_hs·n_lim, k_hs = 1.5, 2 or 2.5 by kind of bearing",
            "A_m = n·(D + d)/2/10⁶, A_d = n·d/10⁶",
        ),
        assumptions=(
            "f_P is 1 from C/P = 12 (spherical roller), 13 (ball) or 15 (cylindrical and tapered roller bearings) on.",
            "Below F_a/F_r = 0.2 the axial load needs no correction. The charts are read between points on a straight line.",
            "Both corrections are multiplied.",
        ),
        limitations=(
            "The charts are those of one maker (NSK). Other makers rate their limiting speeds in another way.",
            "The factors for high speed hold for the limiting speed with oil and not for paired angular contact bearings.",
            "Contact seals have their own, lower speed limit. Take it from the catalogue.",
            "The temperature is not checked: see mechanical/M-3206.",
        ),
        sources=(NSK, INSIGHT),
        related=("mechanical/M-3206", "mechanical/M-3205", "mechanical/M-3208", "mechanical/M-3103"),
        formula=_formula,
    )
)
