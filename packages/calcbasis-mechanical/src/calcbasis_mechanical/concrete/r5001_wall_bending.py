"""mechanical/R-5001 — Concrete wall with axial force and moment (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    gb50010,
    jgj3,
    weak_concrete,
)
from ._column import solve
from ._wall import (
    EDGE_BARS,
    EDGE_COVER,
    FLANGE,
    GAMMA,
    GEOMETRY,
    QUAKE,
    SCOPE_WALL,
    WEB_STEEL,
    wall_of,
)

CALC_ID = "mechanical/R-5001"


def _formula(v, ctx):
    part = wall_of(v, CALC_ID)
    gamma = GAMMA if v["earthquake"] == "yes" else 1.0
    force, moment = gamma * v["force"] * 1000.0, gamma * v["moment"] * 1e6
    if part.shallowest() >= part.limit:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bars at the compressed end lie too deep to yield.",
            hint="Reduce end_cover.",
        )

    def spare(area: float) -> float:
        found = part.strength(force, area)
        return -1.0 if found is None else found["moment"] - moment

    most = 0.05 * part.b * part.h
    if spare(0.0) >= 0.0:
        needed = 0.0
    elif spare(most) < 0.0:
        if v["end_steel"] is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: even bars of 5 % of the section at each end would not carry this load.",
                hint="Use a longer or thicker wall or stronger concrete.",
            )
        needed = None
    else:
        needed = solve(spare, 0.0, most)
    area = v["end_steel"] if v["end_steel"] is not None else needed
    result = {
        "axial_ratio": v["force"]
        * 1000.0
        / (CONCRETE[v["concrete"]][0] * (part.b * part.h + (part.wide - part.b) * part.thick)),
        "limit_depth": part.limit,
        "eccentricity": 1000.0 * v["moment"] / v["force"],
        "end_steel_used": area,
    }
    if needed is not None:
        result["needed_steel"] = needed
    found = part.strength(force, area)
    if found is None:
        ctx.warn("too_weak", "The axial force alone is above the strength of the wall.")
    else:
        result["moment_capacity"] = found["moment"] / gamma / 1e6
        result["utilization"] = 100.0 * moment / found["moment"]
        result["far_stress"] = found["far"]
        result["web_pull"] = found["pull"] / 1000.0
        result["small_eccentricity"] = 1.0 if found["depth"] is not None and found["depth"] > part.limit else 0.0
        if found["depth"] is not None:
            result["block_depth"] = min(found["depth"], part.h)
        if moment > found["moment"] * (1.0 + 1e-9):
            ctx.warn("too_weak", "The wall does not carry this moment.")
    if v["length"] <= 4.0 * v["thickness"]:
        ctx.warn(
            "design_as_column", "This wall is at most four times as long as thick. 7.1.7 asks for a design as a column."
        )
    weak_concrete(v["concrete"], v["steel"], ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Concrete wall with axial force and moment (JGJ 3)",
        version="1.0.0",
        summary="Moment that a concrete shear wall carries in its plane together with an axial compression, and the bars that its ends need, for straight, T- and I-shaped walls to JGJ 3, 7.2.8.",
        keywords=(
            "shear wall",
            "structural wall",
            "wall capacity",
            "boundary element bars",
            "eccentric compression",
            "剪力墙",
            "抗震墙",
            "墙肢",
            "偏心受压",
            "正截面承载力",
            "JGJ 3",
        ),
        inputs=(
            positive("force", "Design axial compression.", "kN", "N"),
            not_negative(
                "moment",
                "Design moment in the plane of the wall. In the bottom zone and above it take the factors of mechanical/R-5004.",
                "kN*m",
                "M",
            ),
            *GEOMETRY,
            EDGE_COVER,
            *FLANGE,
            CONCRETE_GRADE,
            EDGE_BARS,
            WEB_STEEL,
            positive(
                "web_ratio", "Ratio of the vertical bars spread over the wall, all layers together.", "percent", "ρ_w"
            ),
            positive(
                "end_steel",
                "Bars at one end of the wall, the same at the other end. Left out: the needed bars are used.",
                "mm**2",
                "A_s",
                False,
            ),
            QUAKE,
        ),
        outputs=(
            Output("moment_capacity", "Moment that the wall carries with this axial force.", "kN*m", "M_u"),
            Output("utilization", "Moment over strength.", "percent", "η"),
            Output(
                "needed_steel", "Bars that each end needs for the load. Left out if 5 % would not do.", "mm**2", "A_n"
            ),
            Output("end_steel_used", "Bars at each end that the strength is for.", "mm**2", "A_e"),
            Output(
                "block_depth",
                "Depth of the stress block. Left out where the bars at the compressed end do not yield.",
                "mm",
                "x",
            ),
            Output("limit_depth", "Depth up to which the bars at the far end yield.", "mm", "x_b"),
            Output("far_stress", "Stress of the bars at the far end, tension positive.", "MPa", "σ_s"),
            Output("web_pull", "Tension of the spread bars.", "kN", "N_sw"),
            Output("small_eccentricity", "1 if the far bars do not yield in tension, else 0.", "1", "k_s"),
            Output("eccentricity", "Moment over axial force.", "mm", "e_0"),
            Output("axial_ratio", "Axial force over f_c·A, with this design force.", "1", "μ_N"),
        ),
        formulas=(
            "N = A'_s·f'_y − A_s·σ_s − N_sw + N_c, with A'_s = A_s",
            "M_u = A'_s·f'_y·(h_w0 − a'_s) − M_sw + M_c − N·(h_w0 − h_w/2), h_w0 = h_w − a'_s",
            "N_c = α_1·f_c·b_w·x + α_1·f_c·(b'_f − b_w)·min(x, h'_f)",
            "M_c = α_1·f_c·b_w·x·(h_w0 − x/2) + α_1·f_c·(b'_f − b_w)·min(x, h'_f)·(h_w0 − min(x, h'_f)/2)",
            "x ≤ x_b = ξ_b·h_w0: σ_s = f_y, N_sw = (h_w0 − 1.5·x)·b_w·f_yw·ρ_w, M_sw = N_sw·(h_w0 − 1.5·x)/2",
            "x > x_b: σ_s = f_y·(x/h_w0 − β_1)/(ξ_b − β_1), N_sw = M_sw = 0",
            "with an earthquake γ_RE·N and γ_RE·M in place of N and M, γ_RE = 0.85",
        ),
        assumptions=(
            "Plane sections stay plane, and concrete carries no tension.",
            "Both ends have the same bars.",
            "Spread bars count only in tension, beyond 1.5 times the depth of the stress block.",
        ),
        limitations=(
            SCOPE_WALL,
            "A flange at the far end is not counted, which is on the safe side.",
            "The copy of JGJ 3 that was read prints β_c in the formula of σ_s. β_1 of GB/T 50010, 6.2.8 is used, because only that gives f_y at the balanced depth.",
            "Where the bars at the compressed end do not yield, the moment is taken about these bars. JGJ 3 gives no formula for this.",
            "Buckling out of the plane needs mechanical/R-5007, shear mechanical/R-5003.",
        ),
        sources=(
            jgj3("7.2.8, 7.1.7", "Strength of a wall section under compression with bending."),
            gb50010("6.2.6 to 6.2.8, 6.2.14", "Stress block, balanced depth and stress of the bars."),
        ),
        related=(
            "mechanical/R-5002",
            "mechanical/R-5003",
            "mechanical/R-5004",
            "mechanical/R-5103",
        ),
        formula=_formula,
    )
)
