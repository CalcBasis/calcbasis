"""mechanical/J-3603 — reinforced masonry shear wall: allowable shear stress and steel (US manual, 1992)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import PSI, US_LOADS, US_SCOPE, US_STEEL_STRESS, US_STRENGTH, root_stress, tm5809, us_rise

CALC_ID = "mechanical/J-3603"


def _formula(v, ctx):
    strength, rise, length = v["masonry_strength"], us_rise(v), v["length"]
    stress = v["shear"] / (v["equivalent_thickness"] * length)
    shape = v["height"] / length * (0.5 if v["ends"] == "both" else 1.0)
    part = min(shape, 1.0)
    plain = min(root_stress(strength, (4.0 - part) / 3.0), (80.0 - 45.0 * part) * PSI) * rise
    steel = min(root_stress(strength, (4.0 - part) / 2.0), (120.0 - 45.0 * part) * PSI) * rise
    need = 1000.0 * v["shear"] / (US_STEEL_STRESS * rise * length)  # mm² for each metre of height
    use = stress / plain
    if v["steel_area"] is not None and v["steel_spacing"] is not None:
        given = 1000.0 * v["steel_area"] / v["steel_spacing"]
        use = min(use, max(stress / steel, need / given))
    elif use > 1.0 and stress <= steel:
        ctx.warn("shear_steel_needed", "The masonry alone does not carry the shear. Give level steel for all of it.")
    if use > 1.0:
        ctx.warn("overloaded", "The shear stress is larger than the allowable one.")
    return {
        "utilization": use,
        "shear_stress": stress,
        "shape_ratio": shape,
        "allowed_without_steel": plain,
        "allowed_with_steel": steel,
        "steel_needed": need,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced masonry shear wall: allowable shear stress and steel (US manual, 1992)",
        version="1.0.0",
        summary="Shear stress of a masonry wall or pier pushed along its length, the allowable stress with and without shear steel, and the level steel it needs.",
        keywords=(
            "shear wall",
            "pier",
            "in-plane shear",
            "shear reinforcement",
            "剪力墙",
            "剪应力",
            "水平钢筋",
            "masonry",
            "砌体结构",
            "TM 5-809-3",
            "CMU",
            "concrete block",
        ),
        inputs=(
            Param("shear", "Shear force along the wall.", unit="kN", symbol="V", hard_min=0.0),
            Param(
                "length",
                "Length of the wall or pier along the force.",
                unit="m",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("height", "Height of the wall or pier.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "equivalent_thickness",
                "Thickness if grouted solid, otherwise the equivalent thickness, for example from mechanical/J-1112.",
                unit="mm",
                symbol="t_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ends",
                "foot_only: held at the foot, a single storey. both: held at top and foot, a pier or a storey between floors.",
                kind="choice",
                choices=("foot_only", "both"),
                required=False,
                default="foot_only",
                default_reason="the safe side",
            ),
            US_STRENGTH,
            Param(
                "steel_area",
                "Area of one level of shear steel, if there is any.",
                unit="mm**2",
                symbol="A_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_spacing",
                "Upright spacing of the shear steel, if there is any.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            US_LOADS,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("shear_stress", "Shear stress.", "MPa", "f_v"),
            Output("shape_ratio", "Moment over shear times length.", "1", "m_v"),
            Output("allowed_without_steel", "Allowable shear stress without shear steel.", "MPa", "F_vm"),
            Output("allowed_with_steel", "Allowable shear stress with steel for all the shear.", "MPa", "F_vs"),
            Output(
                "steel_needed",
                "Level shear steel for each metre of height, if it carries all the shear.",
                "mm**2/m",
                "A_n",
            ),
        ),
        formulas=(
            "f_v = V/(t_e·d), m_v = h/d or h/(2·d)",
            "m_v < 1: F_vm = (4 - m_v)·√f_m/3 ≤ 80 - 45·m_v, F_vs = (4 - m_v)·√f_m/2 ≤ 120 - 45·m_v (psi)",
            "m_v ≥ 1: F_vm = √f_m ≤ 35, F_vs = 1.5·√f_m ≤ 75 (psi)",
            "A_n = V/(F_s·d)",
        ),
        assumptions=(
            "The moment is h·V for a wall held at the foot only and h·V/2 for one held at both ends.",
            "From a shape ratio of 1 on, the stress stays as it is there. The two sets of equations meet at 1.",
            "Grade 60 bars, 24,000 psi allowed.",
        ),
        limitations=(
            US_SCOPE,
            "Bending and the axial stress of the wall need their own check, for example with mechanical/J-3601.",
            "In earthquake regions other manuals gave more rules for the steel.",
        ),
        sources=(
            tm5809(
                "7-3, 7-4, equations 7-1 to 7-6, Figure 7-1", "Allowable shear stresses, shear stress and shear steel."
            ),
        ),
        related=(
            "mechanical/J-3604",
            "mechanical/J-1112",
            "mechanical/J-3601",
        ),
        formula=_formula,
    )
)
