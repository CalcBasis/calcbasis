"""mechanical/L-3111 — lack of correlation between windward and leeward pressure, EN 1991-1-4 7.2.2(3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_wind import en1991_1_4, interpolate, length

CALC_ID = "mechanical/L-3111"


def correlation_factor(ratio: float) -> float:
    return interpolate(((1.0, 0.85), (5.0, 1.0)), ratio)


def _formula(v, ctx):
    ratio = v["building_height"] / v["building_depth"]
    f = correlation_factor(ratio)
    net = v["cpe_windward"] - v["cpe_leeward"]
    out = {"correlation_factor": f, "height_depth_ratio": ratio, "net_coefficient": f * net}
    if ratio > 5.0:
        ctx.warn("slender", "h/d is above 5: the total force may be based on force coefficients (7.6 to 7.8, 7.9.2).")
    if v["velocity_pressure"] is not None:
        out["net_pressure"] = v["velocity_pressure"] * out["net_coefficient"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lack of correlation of windward and leeward pressure (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Factor 0.85 (h/d ≤ 1) to 1.0 (h/d ≥ 5) that EN 1991-1-4 7.2.2(3) allows on the resulting force of "
            "windward and leeward walls because their peaks do not occur together, and the overall net coefficient "
            "and pressure of the building."
        ),
        keywords=(
            "EN 1991-1-4",
            "lack of correlation",
            "windward leeward",
            "0.85",
            "zones D and E",
            "风压相关性折减",
            "迎风面背风面",
        ),  # fmt: skip
        inputs=(
            length("building_height", "Height of the building.", "h"),
            length("building_depth", "Depth of the building in the wind direction.", "d"),
            Param(
                "cpe_windward", "Coefficient of the windward wall (zone D, positive).", symbol="c_pe,D", hard_min=0.0
            ),
            Param("cpe_leeward", "Coefficient of the leeward wall (zone E, negative).", symbol="c_pe,E", hard_max=0.0),
            Param(
                "velocity_pressure",
                "Peak velocity pressure, for the net pressure.",
                unit="kN/m^2",
                symbol="q_p",
                hard_min=0.0,
                required=False,
            ),  # fmt: skip
        ),
        outputs=(
            Output("net_coefficient", "Net coefficient of both walls with the factor.", "1", "c_net"),
            Output("correlation_factor", "Factor for the lack of correlation.", "1", "k_c"),
            Output("net_pressure", "Net pressure on the building.", "kN/m^2", "w_net"),
            Output("height_depth_ratio", "Height over depth.", "1", "h/d", intermediate=True),
        ),
        formulas=(
            "k_c = 0.85 for h/d ≤ 1, 1.0 for h/d ≥ 5, linear between",
            "c_net = k_c (c_pe,D − c_pe,E)",
            "w_net = q_p c_net",
        ),
        assumptions=("The same velocity pressure applies to both walls when the net pressure is asked for.",),
        limitations=(
            "For the overall force on the structure only, not for single walls or cladding.",
            "The recommendation covers walls (5.3(5)); a National Annex may extend it.",
        ),
        sources=(
            en1991_1_4(
                "7.2.2(3) and 5.3(5)", "Resulting force times 1 for h/d ≥ 5 and 0.85 for h/d ≤ 1, linear between."
            ),  # fmt: skip
        ),
        related=("mechanical/L-3102", "mechanical/L-3009", "mechanical/L-3301"),
        formula=_formula,
    )
)
