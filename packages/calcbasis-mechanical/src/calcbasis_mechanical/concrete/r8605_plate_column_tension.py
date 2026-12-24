"""mechanical/R-8605 — Column with a large eccentricity or tie with glued steel plates (GB 50367)."""

from __future__ import annotations

from dataclasses import replace

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    gb50010,
)
from ._strengthen import (
    OLD_CONCRETE,
    OLD_STEEL,
    SCOPE_STRENGTHEN,
    SPARE,
    gb50367,
    old_limit,
    root,
)

CALC_ID = "mechanical/R-8605"


def _formula(v, ctx):
    plate = v["plate_strength"] * v["plate"]
    if v["member"] == "tie":
        bars = v["old_steel_strength"] * v["bars"]
        strength = (bars + plate) / 1e3
        use = v["force"] / strength
        if use > 1.0 + 1e-9:
            ctx.warn("too_weak", "The strengthened tie is still too weak.")
        return {
            "utilization": 100.0 * use,
            "strength": strength,
            "plate_force": plate / 1e3,
            "needed_plate": max(1e3 * v["force"] - bars, 0.0) / v["plate_strength"],
        }
    need = ("moment", "width", "depth", "effective_depth", "old_concrete_strength")
    if any(v[name] is None for name in need):
        raise CalcError("missing_input", f"{CALC_ID}: a column needs {', '.join(need)}.", hint="Give them all.")
    if v["effective_depth"] >= v["depth"] or v["top_bar_edge"] >= v["effective_depth"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below depth, and top_bar_edge below effective_depth.",
            hint="Measure both from the compression face.",
        )
    b, h, h0, top, stress, fy = (
        v["width"],
        v["depth"],
        v["effective_depth"],
        v["top_bar_edge"],
        v["old_concrete_strength"],
        v["old_steel_strength"],
    )
    pull, push = fy * v["bars"], fy * v["top_bars"]
    off = 1e3 * v["moment"] / v["force"] + max(20.0, h / 30.0)
    edge = pull * (h - h0) / (pull + plate)
    arm = off + h / 2.0 - edge

    def force(x):
        return stress * b * x + push - pull - plate

    def balance(x):
        turn = stress * b * x * (h0 - x / 2.0) + push * (h0 - top) + plate * (h - h0)
        return force(x) * arm - turn

    limit = old_limit(fy) * h0
    x = root(balance, 1e-6 * h, h)
    if x > limit * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bars on the far side do not yield (x = {x:.4g} mm, limit {limit:.4g} mm).",
            hint="This rule is only for a large eccentricity. Glued angles (mechanical/R-8505) or a jacket (mechanical/R-8503) fit better.",
        )
    if push > 0.0 and x < 2.0 * top:
        lever = off - h / 2.0 + top
        strength = (pull * (h0 - top) + plate * (h - top)) / lever / 1e3
        ctx.warn("flat_block", "The compressed zone is flat. The moments are taken about the compression bars.")
    else:
        strength = force(x) / 1e3
    use = v["force"] / strength
    if use > 1.0 + 1e-9:
        ctx.warn("too_weak", "The strengthened column is still too weak at this eccentricity.")
    return {
        "utilization": 100.0 * use,
        "strength": strength,
        "plate_force": plate / 1e3,
        "eccentricity": off,
        "arm": arm,
        "block_depth": x,
        "limit_depth": limit,
        "steel_edge": edge,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Column with a large eccentricity or tie with glued steel plates (GB 50367)",
        version="1.0.0",
        summary="Strength of a concrete column that bends so much that its bars yield in tension, with a steel plate glued to the tension face, or of a tie with glued steel plates, to GB 50367.",
        keywords=(
            "strengthening",
            "bonded steel plate",
            "glued plate",
            "large eccentricity",
            "column",
            "tension member",
            "tie",
            "粘贴钢板加固",
            "粘钢加固",
            "大偏心受压",
            "受拉构件",
            "GB 50367",
        ),
        inputs=(
            Param(
                "member",
                "column: a push with a large moment. tie: a central pull.",
                kind="choice",
                choices=("column", "tie"),
            ),
            positive("force", "Design axial force after the work, push for the column, pull for the tie.", "kN", "N"),
            positive("moment", "Design moment of the column with its second-order part.", "kN*m", "M", False),
            positive("width", "Width of the column.", "mm", "b", False),
            positive("depth", "Depth of the column in the direction of bending.", "mm", "h", False),
            positive("effective_depth", "Depth from the compression face to the old tension bars.", "mm", "h_0", False),
            replace(OLD_CONCRETE, required=False),
            positive("bars", "Old tension bars. For a tie all bars.", "mm**2", "A_s0"),
            OLD_STEEL,
            zero("top_bars", "Old compression bars.", "mm**2", "A_s2", "left out"),
            Param(
                "top_bar_edge",
                "Distance from the compression face to these bars.",
                unit="mm",
                symbol="a_2",
                default=40.0,
                default_reason="usual cover",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("plate", "Area of the plates on the tension face. For a tie all plates.", "mm**2", "A_sp"),
            Param(
                "plate_strength",
                "Design strength of the plates.",
                unit="MPa",
                symbol="f_sp",
                default=215.0,
                default_reason="Q235 plate up to 16 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Force against the strength.", "percent", "η"),
            Output("strength", "Strength at this eccentricity, or strength of the tie.", "kN", "N_u"),
            Output("plate_force", "Force in the plates.", "kN", "T_sp"),
            Output("needed_plate", "Area of plates that the tie needs.", "mm**2", "A_n"),
            Output("eccentricity", "Eccentricity with the extra one.", "mm", "e_i"),
            Output("arm", "Distance from the force to the centre of bars and plate.", "mm", "e"),
            Output("block_depth", "Depth of the stress block.", "mm", "x"),
            Output("limit_depth", "Depth up to which the old bars yield.", "mm", "x_b"),
            Output("steel_edge", "Distance from the tension face to the centre of bars and plate.", "mm", "a"),
        ),
        formulas=(
            "Column: N_u = f_c0·b·x + f_y0·A_s2 − f_y0·A_s0 − T_sp, T_sp = f_sp·A_sp",
            "N_u·e = f_c0·b·x·(h_0 − x/2) + f_y0·A_s2·(h_0 − a_2) + T_sp·(h − h_0)",
            "e = e_i + h/2 − a, e_i = M/N + max(20 mm, h/30)",
            "a = f_y0·A_s0·(h − h_0)/(f_y0·A_s0 + T_sp)",
            "x ≤ x_b = ξ_b·h_0",
            "With x < 2·a_2: N_u·(e_i − h/2 + a_2) = f_y0·A_s0·(h_0 − a_2) + T_sp·(h − a_2)",
            "Tie: N_u = f_y0·A_s0 + T_sp, A_n = (N − f_y0·A_s0)/f_sp",
        ),
        assumptions=(
            "The plate is so thin that its centre lies in the tension face.",
            "The plate runs along the column, does not come off, and reaches its design strength together with the bars.",
            "The old bars have E_s = 200000 MPa.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            SPARE,
            "The section is a rectangle, and the old concrete goes up to C50.",
            "The strain that is already there when the plate is glued on is not counted. Take the load off first.",
            "The plates must be anchored at both ends, in the joint or past it (9.5.1).",
            "A small eccentricity is outside this rule of the code.",
            "With x < 2·a_2 the code gives no formula here. The rule of GB/T 50010, 6.2.17, is used.",
        ),
        sources=(
            gb50367(
                "9.4.1, 9.4.2, 9.5.1, 9.5.2", "Columns with a large eccentricity and ties with glued steel plates."
            ),
            gb50010("6.2.5, 6.2.17", "Extra eccentricity and moments about the compression bars."),
        ),
        related=(
            "mechanical/R-8601",
            "mechanical/R-8505",
            "mechanical/R-4105",
            "mechanical/R-8606",
        ),
        formula=_formula,
    )
)
