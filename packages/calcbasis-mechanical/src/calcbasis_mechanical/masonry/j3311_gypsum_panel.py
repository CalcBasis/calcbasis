"""mechanical/J-3311 — wall of hollow gypsum panels filled with concrete (JGJ 217)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CONCRETE, jgj217, missing, scope_error

CALC_ID = "mechanical/J-3311"


_RAISE = {"none": 1.0, "6": 1.0, "7": 1.2, "8": 1.4}  # 5.2.4


def _shear(v, push: float) -> dict:
    if v["moment"] is None:
        raise missing(CALC_ID, "the shear check needs the moment in the plane.", "Give moment.")
    deep = v["length"] - v["bar_distance"]
    if deep <= 0.0:
        raise scope_error(CALC_ID, "the wall is shorter than bar_distance.", "Check length and bar_distance.")
    quake = v["intensity"] != "none"
    ratio = 1000.0 * v["moment"] / (v["shear_force"] * deep)
    counted = min(max(ratio, 0.5), 1.5)
    axial = 0.12 * min(v["force"], 0.2 * push) if v["force"] >= 0.0 else 0.22 * v["force"]
    share = (0.20 if ratio > 2.0 else 0.15) if quake else 0.25
    divisor = 0.9 if quake else 1.0
    capacity = min(max((0.05 - 0.02 * counted) * push + axial, 0.0), share * push) / divisor
    if capacity <= 0.0:
        raise scope_error(CALC_ID, "the tension takes all of the shear strength.", "Use a longer wall or less tension.")
    raised = v["shear_force"] * (_RAISE[v["intensity"]] if v["bottom"] == "yes" else 1.0)
    return {
        "shear_capacity": capacity,
        "raised_shear": raised,
        "shear_use": raised / capacity,
        "span_ratio": counted,
        "section_limit": share * push / divisor,
    }


def _formula(v, ctx):
    thick, slender = v["thickness"], 1000.0 * v["height"] / v["thickness"]
    if slender > 28.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, f"the slenderness of {slender:.4g} is above 28 (5.1.8).", "Use a lower storey.")
    if v["eccentricity"] > 0.225 * thick * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, "the eccentricity is above 0.225 of the thickness.", "Bring the load closer to the axis."
        )
    strength = 0.64 * CONCRETE[v["concrete"]][0]
    push = strength * thick * v["length"] / 1000.0
    factor = (1.0 - 2.0 * v["eccentricity"] / thick) / (1.0 + 0.00048 * slender**2 + 0.000029 * slender**3)
    out = {
        "strength": strength,
        "factor": factor,
        "slenderness": slender,
        "axial_capacity": factor * push / (1.0 if v["intensity"] == "none" else 0.85),
    }
    out["axial_use"] = max(v["force"], 0.0) / out["axial_capacity"]
    if v["shear_force"] is not None:
        out |= _shear(v, push)
    elif v["force"] <= 0.0:
        raise missing(CALC_ID, "a wall in tension is checked for shear only.", "Give shear_force and moment.")
    out["utilization"] = max(out["axial_use"], out.get("shear_use", 0.0))
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("overloaded", "The wall carries less than the design forces.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wall of hollow gypsum panels filled with concrete (JGJ 217)",
        version="1.0.0",
        summary="Compression out of the plane and shear in the plane of a wall of hollow fibre-gypsum panels whose cells are filled with concrete, without and with earthquake.",
        keywords=(
            "glass fibre reinforced gypsum",
            "GFRG panel",
            "rapid wall",
            "filled gypsum panel",
            "shear wall",
            "compression",
            "纤维石膏空心大板",
            "复合墙体",
            "灌芯石膏墙板",
            "受压承载力",
            "受剪承载力",
            "masonry",
            "砌体结构",
            "JGJ 217",
        ),
        inputs=(
            Param(
                "concrete",
                "Concrete in the cells.",
                kind="choice",
                choices=("C20", "C25", "C30", "C35", "C40"),
                required=False,
                default="C25",
                default_reason="common fill",
            ),
            Param(
                "length",
                "Length of the wall in its plane.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Thickness of the panel. The common panel has 120 mm.",
                unit="mm",
                symbol="b",
                required=False,
                default=120.0,
                default_reason="the common panel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Effective height: storey height between floors.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "force",
                "Design axial force on the wall. Tension only for shear, with a minus sign.",
                unit="kN",
                symbol="N",
            ),
            Param(
                "eccentricity",
                "Eccentricity across the thickness.",
                unit="mm",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="load in the axis",
                hard_min=0.0,
            ),
            Param(
                "shear_force",
                "Design shear force in the plane.",
                unit="kN",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment",
                "Design moment in the plane at the same section.",
                unit="kN*m",
                symbol="M",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "bar_distance",
                "From the end of the wall to the centre of the end bars.",
                unit="mm",
                symbol="a_s",
                required=False,
                default=250.0,
                default_reason="bars in the end cells",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "intensity",
                "none: no earthquake. 6, 7, 8: design state with earthquake at this fortification intensity.",
                kind="choice",
                choices=("none", "6", "7", "8"),
                required=False,
                default="none",
                default_reason="load state without earthquake",
            ),
            Param(
                "bottom",
                "yes: strengthened zone at the bottom of the building, whose shear force is raised.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="storey above it",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("axial_capacity", "Axial load that the wall carries.", "kN", "N_u"),
            Output("shear_capacity", "Shear force that the wall carries.", "kN", "V_u"),
            Output("strength", "Design compressive strength of the filled panel.", "MPa", "f_g"),
            Output("factor", "Factor φ for slenderness and eccentricity.", "1", "φ"),
            Output("slenderness", "Height over thickness.", "1", "β"),
            Output("axial_use", "Axial force over its capacity.", "1", "u_N"),
            Output("shear_use", "Shear force over its capacity.", "1", "u_V"),
            Output("raised_shear", "Shear force after the increase for the bottom zone.", "kN", "V_w"),
            Output("span_ratio", "Shear span ratio that counts.", "1", "λ"),
            Output("section_limit", "Most shear force for the section.", "kN", "V_max"),
        ),
        formulas=(
            "N ≤ φ·A·f_g/γ_RE, f_g = 0.64·f_c",
            "φ = (1 - 2·e/b)/(1 + 0.00048·β² + 0.000029·β³)",
            "V ≤ [(0.05 - 0.02·λ)·f_g·b·h + 0.12·N]/γ_RE, λ = M/(V·h_0)",
            "V ≤ 0.25·f_g·b·h; with earthquake 0.20·f_g·b·h/γ_RE for λ > 2, else 0.15·f_g·b·h/γ_RE",
        ),
        assumptions=(
            "Rectangular wall. γ_RE is 0.85 for compression and 0.90 for shear (Table 5.1.2).",
            "The factor φ follows the equation of the commentary. It gives the values of Table 5.2.2 to within its rounding.",
        ),
        limitations=(
            "Follows JGJ 217-2010, for buildings up to six storeys. Look for a later edition before you build.",
            "Bending with axial load in the plane of the wall (5.2.3) needs the end bars and is not covered.",
            "A panel above a door or window is a concrete beam 94 mm wide after its ribs are cut out (5.2.7). Check it as a concrete beam.",
        ),
        sources=(
            jgj217(
                "5.1.2, 5.1.8, 5.2.2, 5.2.4",
                "Equations 5.2.2-1, 5.2.2-2 and 5.2.4-1 to 5.2.4-9, and equation 1 of the commentary on 5.2.2.",
            ),
        ),
        related=(
            "mechanical/J-3301",
            "mechanical/J-3304",
        ),
        formula=_formula,
    )
)
