"""mechanical/G-6201 — bracing connection interface forces by the uniform force method (equilibrium)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6201"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EQUILIBRIUM = Source(
    title="Uniform force method for a gusset at a beam-column intersection, derived from equilibrium",
    license_status="own_derivation",
    note="Work point at the intersection of the beam and column centrelines; e_b = half the beam depth, e_c = half "
    "the column depth (0 for a web connection). The gusset-to-beam force acts at α from the column face and the "
    "gusset-to-column force at β from the beam flange. Taking the interface forces free of moment requires the "
    "point (α + e_c, β + e_b) to lie on the brace line: α − β·tanθ = e_b·tanθ − e_c. With r = √((α + e_c)² + "
    "(β + e_b)²): H_c = e_c·P/r, V_c = β·P/r, H_b = α·P/r, V_b = e_b·P/r, which sum to P·sinθ and P·cosθ. When "
    "the actual α differs from the ideal ᾱ, the forces are kept and the gusset-to-beam interface also carries "
    "M_b = V_b·(α − ᾱ). This is the uniform force method described by Thornton (AISC Engineering Journal, 1991); "
    "the expressions here were derived and checked by equilibrium, not copied from that paper or the AISC Manual.",
)


def interface_forces(p: float, theta: float, eb: float, ec: float, alpha: float, beta: float) -> dict[str, float]:
    """Interface forces for brace force p at angle theta (radians, from vertical) with α, β satisfying the UFM."""
    r = math.hypot(alpha + ec, beta + eb)
    return {"r": r, "hc": ec * p / r, "vc": beta * p / r, "hb": alpha * p / r, "vb": eb * p / r}


def _formula(v, ctx):
    p, theta = v["brace_force"], math.radians(v["brace_angle"])
    eb, ec, beta = v["beam_depth"] / 2.0, v["column_depth"] / 2.0, v["beta"]
    if v["column_connection"] == "web":
        ec = 0.0
    t = math.tan(theta)
    alpha_bar = eb * t - ec + beta * t
    if alpha_bar <= 0:
        raise CalcError("out_of_scope", f"The ideal α = {alpha_bar:.0f} mm is not positive: the brace is too steep "
                        "for a gusset on the beam with this β.", hint="Increase β or check the brace angle.")  # fmt: skip
    f = interface_forces(p, theta, eb, ec, alpha_bar, beta)
    alpha = v["alpha"] if v["alpha"] is not None else alpha_bar
    mb = f["vb"] * (alpha - alpha_bar) * 1e-3
    if abs(alpha - alpha_bar) > 1e-6 * max(alpha_bar, 1.0):
        ctx.warn("interface_moment", f"The actual α = {alpha:.0f} mm differs from the ideal ᾱ = {alpha_bar:.0f} mm: "
                 f"the gusset-to-beam interface carries a moment of {abs(mb):.1f} kN·m.")  # fmt: skip
    return {
        "column_horizontal": f["hc"],
        "column_vertical": f["vc"],
        "beam_horizontal": f["hb"],
        "beam_vertical": f["vb"],
        "beam_interface_moment": mb,
        "ideal_alpha": alpha_bar,
        "control_distance": f["r"],
        "check_horizontal": round(f["hc"] + f["hb"] - p * math.sin(theta), 9),
        "check_vertical": round(f["vc"] + f["vb"] - p * math.cos(theta), 9),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bracing gusset interface forces by the uniform force method",
        version="1.0.0",
        summary=(
            "Splits a brace force at a beam-column-gusset joint into the forces on the gusset-to-beam and "
            "gusset-to-column interfaces so that neither carries a moment, and reports the moment that appears "
            "when the gusset-to-beam connection is not centred at the ideal α."
        ),
        keywords=(
            "uniform force method",
            "UFM",
            "gusset interface forces",
            "bracing connection",
            "Thornton",
            "均力法",
            "支撑节点板 界面力",
            "节点板 梁柱界面",
        ),
        inputs=(
            Param(
                "brace_force",
                "Axial force in the brace (tension or compression, magnitude).",
                unit="kN",
                symbol="P",
                **_POS,
            ),
            Param(
                "brace_angle",
                "Angle of the brace measured from the vertical (column) axis.",
                unit="deg",
                symbol="θ",
                **_POS,
                hard_max=90.0,
            ),
            Param("beam_depth", "Beam depth.", unit="mm", symbol="d_b", **_POS),
            Param(
                "column_depth", "Column depth (for a connection to the column flange).", unit="mm", symbol="d_c", **_POS
            ),
            Param(
                "column_connection",
                "flange: gusset on the column flange (e_c = d_c/2). web: on the column web (e_c = 0).",
                kind="choice",
                choices=("flange", "web"),
                required=False,
                default="flange",
                default_reason="Strong-axis connection.",
            ),
            Param(
                "beta",
                "Distance from the beam flange to the centroid of the gusset-to-column connection.",
                unit="mm",
                symbol="β",
                hard_min=0.0,
            ),
            Param(
                "alpha",
                "Actual distance from the column face to the centroid of the gusset-to-beam "
                "connection; leave empty to use the ideal value.",
                unit="mm",
                symbol="α",
                required=False,
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("column_horizontal", "Horizontal force on the gusset-to-column interface.", "kN", "H_c"),
            Output("column_vertical", "Vertical (shear) force on the gusset-to-column interface.", "kN", "V_c"),
            Output("beam_horizontal", "Horizontal (shear) force on the gusset-to-beam interface.", "kN", "H_b"),
            Output(
                "beam_vertical",
                "Vertical force on the gusset-to-beam interface, also delivered by the beam to the column.",
                "kN",
                "V_b",
            ),
            Output("beam_interface_moment", "Moment on the gusset-to-beam interface when α ≠ ᾱ.", "kN*m", "M_b"),
            Output("ideal_alpha", "α that makes both interfaces free of moment.", "mm", "ᾱ"),
            Output("control_distance", "r.", "mm", "r", intermediate=True),
            Output("check_horizontal", "H_c + H_b − P·sinθ (should be 0).", "kN", "ΣH", intermediate=True),
            Output("check_vertical", "V_c + V_b − P·cosθ (should be 0).", "kN", "ΣV", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "ᾱ − β·tanθ = e_b·tanθ − e_c",
            "r = √((α + e_c)² + (β + e_b)²)",
            "H_c = e_c·P/r,  V_c = β·P/r,  H_b = α·P/r,  V_b = e_b·P/r",
            "M_b = V_b·(α − ᾱ)",
        ),
        assumptions=(
            "Concentric brace through the work point at the beam and column centrelines; one brace at the joint; "
            "transfer forces from other members not included.",
        ),
        limitations=(
            "Special cases with a gusset on one member only, chevron joints and the beam-to-column connection "
            "design itself are not covered.",
        ),
        sources=(EQUILIBRIUM,),
        related=("mechanical/G-6203", "mechanical/G-6205"),
        formula=_formula,
    )
)
