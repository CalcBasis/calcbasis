"""mechanical/A-4401 — notional force and second-order moments of aluminium frames (GB 50429-2007)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._gb50429 import EPS, GB_NOTE, bad, gb50429, load, outside, positive

CALC_ID = "mechanical/A-4401"


def _formula(v, ctx):
    storeys, columns = (min(1.0, sqrt(0.5 + 1.0 / v[name])) for name in ("storeys", "columns"))
    share = v["vertical_force"] * v["drift"] / (v["horizontal_force"] * v["height"] * 1.0e3)
    if share >= 1.0:
        raise outside(CALC_ID, "the storey is not stable: ΣN·Δu is not below ΣH·h.", "Make the frame stiffer.")
    growth = 1.0 / (1.0 - share)
    needed = share > 0.1 * (1.0 + EPS)
    if growth >= 1.33:
        ctx.warn("frame_too_soft", f"The factor {growth:.2f} is 1.33 or more: make the frame stiffer.")
    elif needed:
        ctx.warn("second_order_needed", "The ratio is above 0.1: use second-order moments and the notional force.")
    out = {
        "stability_ratio": share,
        "second_order": 1.0 if needed else 0.0,
        "notional_force": storeys * columns * v["storey_gravity"] / 200.0,
        "sway_factor": growth,
    }
    held, swayed = v["moment_no_sway"], v["moment_sway"]
    if (held is None) != (swayed is None):
        raise bad("Only one of the two moments is given.", "Enter moment_no_sway and moment_sway, or neither.")
    if held is not None:
        out["second_order_moment"] = held + growth * swayed
    return {**out, "storey_number_factor": storeys, "column_number_factor": columns}


register(
    Calculation(
        id=CALC_ID,
        name="Second-order effects in aluminium frames (GB 50429)",
        version="1.0.0",
        summary=(
            "Whether a storey of an aluminium frame needs a second-order analysis by GB 50429-2007, with the notional "
            "horizontal force and the factor that raises the sway moments."
        ),
        keywords=(
            "aluminium frame second-order",
            "notional horizontal force aluminum frame",
            "P-delta aluminium portal frame",
            "铝合金框架 二阶弹性分析",
            "铝合金框架 假想水平力",
            "铝框架 侧移弯矩增大系数",
        ),
        inputs=(
            load("storey_gravity", "Design gravity load that acts at this storey.", "kN", "Q_i"),
            load("vertical_force", "Sum of the design forces in all columns of the storey.", "kN", "ΣN"),
            positive("horizontal_force", "Sum of the horizontal forces at and above the storey.", "kN", "ΣH"),
            load("drift", "First-order sway of the storey under that horizontal force.", "mm", "Δu"),
            positive("height", "Height of the storey.", "m", "h"),
            positive("storeys", "Number of storeys of the frame.", "1", "n_s", whole=True),
            positive("columns", "Number of columns in the storey.", "1", "n_c", whole=True),
            Param(
                "moment_no_sway",
                "First-order end moment of a member with the frame held against sway.",
                unit="kN*m",
                symbol="M_Ib",
                required=False,
            ),
            Param(
                "moment_sway",
                "First-order end moment of the member from the sway of the joints.",
                unit="kN*m",
                symbol="M_Is",
                required=False,
            ),
        ),
        outputs=(
            Output("stability_ratio", "Second-order ratio of the storey.", "1", "θ"),
            Output("second_order", "1 if a second-order analysis is asked for, otherwise 0.", "1", "i_II"),
            Output("notional_force", "Notional horizontal force at the top of the columns.", "kN", "H_n"),
            Output("sway_factor", "Factor for the sway moments.", "1", "α_2"),
            Output("second_order_moment", "Second-order end moment.", "kN*m", "M_II"),
            Output("storey_number_factor", "Factor for the number of storeys.", "1", "k_s", intermediate=True),
            Output("column_number_factor", "Factor for the number of columns.", "1", "k_c", intermediate=True),
        ),
        formulas=(
            "θ = ΣN·Δu/(ΣH·h); second-order analysis for θ > 0.1",
            "H_n = k_c·k_s·Q_i/200",
            "k_s = √(0.5 + 1/n_s) ≤ 1, k_c = √(0.5 + 1/n_c) ≤ 1",
            "α_2 = 1/(1 − θ), M_II = M_Ib + α_2·M_Is",
        ),
        assumptions=("Elastic frame without bracing; the storeys are checked one by one.",),
        limitations=(
            GB_NOTE,
            "The notional forces belong into the analysis that gives the moments.",
            "For α_2 of 1.33 or more the estimate gets poor and the code asks for a stiffer frame.",
        ),
        sources=(gb50429("4.2.4 with commentary", "Limit for second-order analysis, notional force and sway factor."),),
        related=("mechanical/A-4402", "mechanical/A-1002"),
        formula=_formula,
    )
)
