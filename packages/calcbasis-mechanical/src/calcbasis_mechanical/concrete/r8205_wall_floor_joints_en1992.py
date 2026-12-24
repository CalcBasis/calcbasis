"""mechanical/R-8205 — Joints of precast walls and floors (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    ALPHA_CC,
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1992,
)

CALC_ID = "mechanical/R-8205"


def _formula(v, ctx):
    f = v["concrete_strength"]
    check_range("en1992", f, 500.0, CALC_ID)
    fcd = v["long_term_factor"] * f / 1.5
    result = {}
    if v["wall_load"] is not None:
        if v["wall_thickness"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: wall_load needs wall_thickness.",
                hint="Use the thinner wall at the joint.",
            )
        plain = 0.5 * v["wall_thickness"] * fcd
        use = v["wall_load"] / (v["wall_thickness"] * fcd)
        result |= {
            "pressure_ratio": use,
            "plain_limit": plain,
            "bar_limit": 1.2 * plain,
            "wall_use": 100.0 * v["wall_load"] / (1.2 * plain),
            "bar_spacing": min(v["wall_thickness"], 200.0),
        }
        if use > 0.6 * (1.0 + 1e-9):
            ctx.warn(
                "wall_pressure",
                "The load is above 0.6·h·f_cd. The simple bars do not do. Design the bars at the end of the wall for the splitting force.",
            )
        elif use > 0.5 * (1.0 + 1e-9):
            ctx.warn(
                "wall_bars",
                "The load is above 0.5·h·f_cd. Put bars of at least 6 mm at this spacing into the end of the wall.",
            )
    elif v["wall_thickness"] is not None:
        raise CalcError("missing_input", f"{CALC_ID}: wall_thickness needs wall_load.", hint="Load per metre of wall.")
    if v["variable_load"] is not None:
        if v["unit_width"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: variable_load needs unit_width.", hint="Width of one floor unit."
            )
        result["unit_shear"] = v["variable_load"] * v["unit_width"] / 3.0
    elif v["unit_width"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: unit_width needs variable_load.",
            hint="Design value of the variable load on the floor.",
        )
    if v["joint_force"] is not None:
        if v["joint_length"] is None or v["joint_depth"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: joint_force needs joint_length and joint_depth.",
                hint="Length of the joint and depth of the grout in it.",
            )
        stress = v["joint_force"] / (v["joint_length"] * v["joint_depth"])
        limit = 0.10 if v["surface"] == "very_smooth" else 0.15
        result |= {"joint_stress": stress, "joint_limit": limit, "joint_use": 100.0 * stress / limit}
        if stress > limit * (1.0 + 1e-9):
            ctx.warn(
                "joint_shear", "The shear in the joint is above the limit. Add a reinforced topping or indented joints."
            )
    if not result:
        raise CalcError(
            "missing_input", f"{CALC_ID}: nothing to check.", hint="Give wall_load, variable_load or joint_force."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Joints of precast walls and floors (EN 1992-1-1)",
        version="1.0.0",
        summary="Pressure of a wall across a floor joint with the bars it needs, the shear between floor units and the shear in the plane of a precast floor, to EN 1992-1-1, 10.9.2 and 10.9.3.",
        keywords=(
            "precast wall",
            "precast floor",
            "joint",
            "hollow core",
            "diaphragm",
            "shear between units",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "预制墙板",
            "预制楼板",
            "板缝剪力",
            "接缝",
        ),
        inputs=(
            CYLINDER,
            ALPHA_CC,
            positive("wall_load", "Design load of the wall at the joint, per metre.", "kN/m", "N_Ed", False),
            positive("wall_thickness", "Thickness of the wall.", "mm", "h", False),
            positive("variable_load", "Design value of the variable load on the floor.", "kPa", "q_Ed", False),
            positive("unit_width", "Width of one floor unit.", "m", "b_e", False),
            positive(
                "joint_force", "Shear force along a joint when the floor acts as a diaphragm.", "kN", "V_j", False
            ),
            positive("joint_length", "Length of this joint.", "m", "l_j", False),
            positive("joint_depth", "Depth of the grout in the joint.", "mm", "h_j", False),
            Param(
                "surface",
                "Face of the units at the joint. very_smooth: cast against steel, plastic or planed wood. smooth_or_rough: all others.",
                kind="choice",
                choices=("very_smooth", "smooth_or_rough"),
                default="very_smooth",
                default_reason="the stricter case",
            ),
        ),
        outputs=(
            Output("pressure_ratio", "Pressure of the wall over f_cd.", "1", "n_w"),
            Output("plain_limit", "Load that needs no special bars.", "kN/m", "N_1"),
            Output("bar_limit", "Load limit with the simple bars.", "kN/m", "N_2"),
            Output("wall_use", "Load over this limit.", "percent", "η_w"),
            Output("bar_spacing", "Largest spacing of the simple bars.", "mm", "s"),
            Output("unit_shear", "Shear between floor units, per metre of joint.", "kN/m", "v_Ed"),
            Output("joint_stress", "Mean shear stress along the joint.", "MPa", "v_j"),
            Output("joint_limit", "Its limit.", "MPa", "v_1"),
            Output("joint_use", "Stress over the limit.", "percent", "η_j"),
        ),
        formulas=(
            "n_w = N_Ed/(h·f_cd), f_cd = α_cc·f_ck/1.5",
            "N_1 = 0.5·h·f_cd, N_2 = 0.6·h·f_cd",
            "s = min(h, 200 mm)",
            "v_Ed = q_Ed·b_e/3",
            "v_j = V_j/(l_j·h_j)",
            "very smooth faces: v_1 = 0.10 MPa; smooth or rough faces: v_1 = 0.15 MPa",
        ),
        assumptions=(
            "The wall load is even along the wall and has no large eccentricity.",
            "The floor load is even. A point load next to a joint needs a closer analysis.",
        ),
        limitations=(
            SCOPE_EN,
            "The wall below the joint and the bearing of the floor units need their own checks, see R-8106.",
            "The limit for the joint holds when ties around the floor keep the units together.",
            "For indented joints use the interface shear of 6.2.5, see R-8002.",
            "In an earthquake EN 1998-1 has more rules for these joints.",
        ),
        sources=(
            en1992("10.9.2, Figure 10.1", "Walls across a floor joint."),
            en1992("10.9.3 (5), Expression (10.4)", "Shear between floor units."),
            en1992("10.9.3 (12)", "Shear stress in a floor that acts as a diaphragm."),
        ),
        related=(
            "mechanical/R-8106",
            "mechanical/R-5501",
            "mechanical/R-3604",
        ),
        formula=_formula,
    )
)
