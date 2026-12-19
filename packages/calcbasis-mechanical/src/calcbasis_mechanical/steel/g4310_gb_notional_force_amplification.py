"""mechanical/G-4310 — GB 50017 notional horizontal force and P-Δ moment amplification."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4310"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="5.2.1, expressions (5.2.1-1) and (5.2.1-2); 5.4.2, expressions (5.4.2-1) and (5.4.2-2)",
    note="Global initial imperfection of frames: storey value Δ_i = h_i/250·√(0.2 + 1/n_s), or the notional "
    "horizontal force H_ni = G_i/250·√(0.2 + 1/n_s) at the top of each storey, with the square root taken "
    "not less than 2/3 and not more than 1.0, n_s the number of storeys and G_i the total design gravity "
    "load of storey i. Approximate second-order end moments of unbraced frames: M = M_q + α·M_H with "
    "α = 1/(1 − θ); when α exceeds 1.33 the sway stiffness should be increased. The commentary gives the "
    "range of the approximation as 0.1 < θ ≤ 0.25. Method cited; text not reproduced. Checked against a "
    "public online copy of the text of GB 50017-2017 on 2026-12-19.",
)


def storey_root(storeys: int) -> float:
    """√(0.2 + 1/n_s), limited to between 2/3 and 1.0."""
    return min(max(math.sqrt(0.2 + 1.0 / storeys), 2.0 / 3.0), 1.0)


def amplification(theta: float) -> float:
    """α of (5.4.2-2)."""
    return 1.0 / (1.0 - theta)


def _formula(v, ctx):
    root = storey_root(int(v["storey_count"]))
    out = {
        "storey_factor": root,
        "notional_force": v["gravity_load"] / 250.0 * root,
        "notional_force_ratio": root / 250.0,
    }
    if v["storey_height"] is not None:
        out["initial_sway"] = v["storey_height"] / 250.0 * root
    theta = v["second_order_coefficient"]
    if theta is not None:
        if theta >= 1.0:
            raise CalcError(
                "out_of_scope",
                "θ is 1 or more: the storey is at or beyond elastic sway buckling.",
                hint="Increase the sway stiffness; the amplification 1/(1 − θ) has no meaning here.",
            )
        alpha = amplification(theta)
        out["amplification"] = alpha
        if v["gravity_moment"] is not None and v["sway_moment"] is not None:
            out["second_order_moment"] = v["gravity_moment"] + alpha * v["sway_moment"]
        if alpha > 1.33:
            ctx.warn("stiffen_frame", f"α = {alpha:.2f} exceeds 1.33: the sway stiffness should be increased.")
        elif theta <= 0.1:
            ctx.warn("first_order_allowed", "θ ≤ 0.1: first-order analysis may be used without amplification.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Notional horizontal force and P-Δ moment amplification (GB 50017)",
        version="1.0.0",
        summary=(
            "Notional horizontal force and storey out-of-plumb that represent the global initial imperfection "
            "of a frame in GB 50017 clause 5.2.1, and the approximate second-order end moment of clause 5.4.2, "
            "in which only the sway moment is amplified by 1/(1 − θ)."
        ),
        keywords=(
            "GB 50017 notional horizontal force",
            "frame initial imperfection out-of-plumb",
            "P-delta moment amplification factor",
            "second-order moment sway amplification",
            "假想水平力",
            "结构整体初始几何缺陷",
            "二阶弯矩增大系数",
            "P-Δ 效应 弯矩放大",
        ),
        inputs=(
            Param(
                "gravity_load",
                "Total design gravity load of the storey considered.",
                unit="kN",
                symbol="G_i",
                **_POS,
            ),
            Param(
                "storey_count",
                "Total number of storeys of the structure.",
                symbol="n_s",
                whole=True,
                hard_min=1,
                hard_max=200,
            ),
            Param("storey_height", "Height of the storey, for Δ_i.", unit="mm", symbol="h_i", required=False, **_POS),
            Param(
                "second_order_coefficient",
                "Second-order effect coefficient θ of the storey (G-4309), for the amplification.",
                symbol="θ",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "gravity_moment",
                "First-order end moment from vertical loads, with its sign.",
                unit="kN*m",
                symbol="M_q",
                required=False,
            ),
            Param(
                "sway_moment",
                "First-order end moment from horizontal loads, with its sign.",
                unit="kN*m",
                symbol="M_H",
                required=False,
            ),
        ),
        outputs=(
            Output("notional_force", "Notional horizontal force at the top of the storey.", "kN", "H_ni"),
            Output("initial_sway", "Storey value of the global initial imperfection.", "mm", "Δ_i"),
            Output("amplification", "Moment amplification factor.", "1", "α"),
            Output("second_order_moment", "Approximate second-order end moment M_q + α·M_H.", "kN*m", "M_II"),
            Output("storey_factor", "√(0.2 + 1/n_s), between 2/3 and 1.0.", "1", "k_s", intermediate=True),
            Output("notional_force_ratio", "H_ni/G_i.", "1", "H_ni/G_i", intermediate=True),
        ),
        formulas=(
            "H_ni = G_i/250·√(0.2 + 1/n_s)",
            "Δ_i = h_i/250·√(0.2 + 1/n_s)",
            "2/3 ≤ √(0.2 + 1/n_s) ≤ 1.0",
            "M_II = M_q + α·M_H, α = 1/(1 − θ)",
        ),
        assumptions=("The notional forces act in the direction that gives the worst combination with the loads.",),
        limitations=(
            "The amplification applies to unbraced frames; the commentary gives its range as 0.1 < θ ≤ 0.25.",
            "With second-order analysis and these imperfections, columns may be designed with an effective "
            "length factor of 1.0.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-4309", "mechanical/G-4311", "mechanical/G-4307", "mechanical/G-4306"),
        formula=_formula,
    )
)
