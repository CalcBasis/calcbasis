"""mechanical/Y-5101 — press brake force for air bending."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import FAB_FORCE, MIT_SHEET, PLASTIC_BEND, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-5101"


# 575·t²/V short tons per foot for steel of 60 000 psi: 575·2000/12/60000 of σ_b·b·t²/V
_CHART = 575.0 * 2000.0 / 12.0 / 60000.0


def _formula(v, ctx):
    thick, opening, method = v["thickness"], v["die_opening"], v["method"]
    if opening < 4.0 * thick:
        raise scope_error(CALC_ID, "the die opening is less than 4 times the thickness.", "Take a wider die.")
    base = v["tensile_strength"] * v["bend_length"] * thick**2 / 1000.0
    if method == "radii":
        need(CALC_ID, v, ("die_radius", "punch_radius"), "the method radii")
        span = opening - v["die_radius"] - v["punch_radius"]
        if span < opening / 2.0:
            raise scope_error(CALC_ID, "the radii fill more than half of the die opening.", "Use the chart method.")
        force = base / span
    else:
        reject_unused(CALC_ID, v, ("die_radius", "punch_radius"), f"the method {method}")
        force = base / opening * (_CHART if method == "chart" else 1.0)
    out = {
        "force": force,
        "force_per_length": force / v["bend_length"] * 1000.0,
        "recommended_capacity": 1.2 * force,
        "opening_ratio": opening / thick,
    }
    if not 5.99 <= out["opening_ratio"] <= 12.01:
        ctx.warn("unusual_opening", "The die opening is outside 6 to 12 times the thickness, the range of the charts.")
    if v["press_capacity"] is not None:
        out["capacity_use"] = force / v["press_capacity"]
        if out["capacity_use"] > 1.0:
            ctx.warn("press_too_small", "The force is above the capacity: take a wider die or a shorter bend.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Press brake force for air bending",
        version="1.0.0",
        summary="Force to air bend a sheet over a V die by the chart formula of press brake makers, by the formula with the tool radii and by plastic beam theory.",
        keywords=(
            "press brake",
            "bending force",
            "tonnage",
            "air bending",
            "折弯机",
            "折弯力",
            "折弯吨位",
            "空气弯曲",
        ),
        inputs=(
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("bend_length", "Length of the bend.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "tensile_strength",
                "Tensile strength of the sheet.",
                unit="MPa",
                symbol="σ_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("die_opening", "Opening of the V die.", unit="mm", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "method",
                "Formula for the force.",
                kind="choice",
                choices=("chart", "radii", "beam"),
                required=False,
                default="chart",
                default_reason="highest result, the one behind the charts of the makers",
            ),
            Param(
                "die_radius",
                "Radius of the die shoulders, for the method radii.",
                unit="mm",
                symbol="R_d",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "punch_radius",
                "Radius of the punch, for the method radii.",
                unit="mm",
                symbol="R_p",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "press_capacity",
                "Force of the press brake.",
                unit="kN",
                symbol="F_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("force", "Bending force.", "kN", "F"),
            Output("force_per_length", "Force for each metre of bend.", "kN/m", "F_l"),
            Output("recommended_capacity", "Capacity with 20 % in reserve.", "kN", "F_r"),
            Output("opening_ratio", "Die opening over thickness.", "1", "r_V"),
            Output("capacity_use", "Force over the capacity.", "1", "u_F"),
        ),
        formulas=(
            "F = 1.597·σ_b·b·t²/V (chart)",
            "F = σ_b·b·t²/(V − R_d − R_p) (radii)",
            "F = 4·M/V, M = σ_b·b·t²/4 (beam)",
            "F_r = 1.2·F",
        ),
        assumptions=(
            "The sheet touches the punch and the two shoulders of the die only.",
            "Other metals follow the ratio of their tensile strength to that of the steel of the charts.",
        ),
        limitations=(
            "Bottoming and coining need several times this force.",
            "The beam method leaves out friction, hardening and the shorter span when the sheet slides into the die, so it is a lower value.",
            "Short bends must also keep to the load per length that punch and die may carry.",
        ),
        sources=(
            FAB_FORCE,
            PLASTIC_BEND,
            MIT_SHEET,
        ),
        related=(
            "mechanical/Y-5110",
            "mechanical/Y-5104",
            "mechanical/Y-5108",
        ),
        formula=_formula,
    )
)
