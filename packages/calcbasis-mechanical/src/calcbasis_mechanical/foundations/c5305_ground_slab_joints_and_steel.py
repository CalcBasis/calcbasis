"""mechanical/C-5305 — Joint spacing and shrinkage steel of a floor slab on ground (DoD)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import dod_floor_slabs, positive
from ._mass import between

CALC_ID = "mechanical/C-5305"
SCOPE = "Follows the DoD guide for concrete floor slabs on ground of 1 March 2025, chapter 6."
INCH, FOOT = 25.4, 0.3048
DEPTHS = tuple(INCH * d for d in (4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0))
SPACINGS = tuple(FOOT * s for s in (11.3, 12.9, 14.4, 15.9, 17.3, 18.6, 20.0, 21.3, 22.5))


def _formula(v, ctx):
    thick = v["thickness"]
    if thick < 0.1:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the guide starts at 4 in (about 100 mm).",
            hint="Use a slab of at least 100 mm.",
        )
    result = {}
    plain = min(between(1000.0 * thick, DEPTHS, SPACINGS), 6.0)
    if v["shrinkage"] == "high":
        plain = min(plain, 24.0 * thick, 4.5)
    result["plain_joint_spacing"] = plain
    limit = plain
    share = None
    if v["steel_area"] is not None:
        share = 100.0 * v["steel_area"] / (1000.0 * 1000.0 * thick)
        result["steel_percent"] = share
        if share > 0.5:
            ctx.warn(
                "no_contraction_joints",
                "With more than 0.5 % steel both ways the guide needs no contraction joints. Cracks stay fine but many.",
            )
            limit = None
        elif share >= 0.05 * (1.0 - 1e-9):
            limit = min((0.0109 * 1000.0 * thick * (v["yield_strength"] * share) ** 2) ** (1.0 / 3.0), 23.0)
            result["reinforced_joint_spacing"] = limit
            if limit < 7.6:
                ctx.warn(
                    "steel_not_useful",
                    "The steel allows less than 7.6 m between joints. The guide then takes a plain slab with closer joints.",
                )
        else:
            ctx.warn(
                "steel_too_low",
                f"The steel is {share:.3g} % of the section. Below 0.05 % it does not count and the joints follow the plain slab.",
            )
    if v["panel_length"] is not None:
        length = v["panel_length"]
        if v["bar_kind"] == "frp" and v["bar_modulus"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: frp needs bar_modulus.", hint="Modulus of the bars from the maker."
            )
        weight = v["unit_weight"] * thick
        stress = 2.0 / 3.0 * v["yield_strength"] if v["bar_kind"] == "steel" else 0.0012 * v["bar_modulus"]
        result["drag_steel"] = 1000.0 * v["friction"] * weight * length / (2.0 * stress)
        if limit is not None:
            result["spacing_utilization"] = 100.0 * length / limit
            if result["spacing_utilization"] > 100.0 * (1.0 + 1e-9):
                ctx.warn("joints_too_far", f"The joints are {length:.4g} m apart, more than {limit:.4g} m.")
        if v["steel_area"] is not None:
            result["steel_utilization"] = 100.0 * result["drag_steel"] / v["steel_area"]
            if result["steel_utilization"] > 100.0 * (1.0 + 1e-9):
                ctx.warn("steel_too_small", "The steel is less than the drag of the ground asks for.")
        if v["panel_width"] is not None:
            shape = max(length, v["panel_width"]) / min(length, v["panel_width"])
            result["panel_ratio"] = shape
            if shape > 1.25 * (1.0 + 1e-9) and share is None:
                ctx.warn(
                    "panel_too_long", f"The panel ratio is {shape:.3g}. The guide asks for 1.25 at most in plain slabs."
                )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Joint spacing and shrinkage steel of a floor slab on ground (DoD)",
        version="1.0.0",
        summary="Spacing of contraction joints and steel against shrinkage for a concrete floor on ground, to the guide of the U.S. Department of Defense: subgrade drag, plain slabs and slabs with 0.05 to 0.5 % steel.",
        keywords=(
            "混凝土地面切缝",
            "混凝土地面多远切一道缝",
            "cut joints in a concrete floor",
            "slab on ground",
            "floor slab",
            "contraction joint",
            "joint spacing",
            "shrinkage steel",
            "subgrade drag",
            "temperature reinforcement",
            "crack control",
            "concrete floor",
            "地坪",
            "地面板",
            "缩缝间距",
            "分仓缝",
            "收缩钢筋",
            "地基摩阻",
            "伸缩缝",
            "UFC",
        ),
        inputs=(
            positive("thickness", "Thickness of the slab.", "m", "h"),
            Param(
                "shrinkage",
                "high for concrete with high shrinkage, normal for others.",
                kind="choice",
                choices=("normal", "high"),
                default="high",
                default_reason="gives closer joints, on the safe side",
            ),
            positive(
                "panel_length",
                "Distance between the joints, or length of the slab between free joints.",
                "m",
                "L",
                False,
            ),
            positive("panel_width", "Width of the panel.", "m", "W", False),
            positive("steel_area", "Steel in one direction per metre.", "mm**2/m", "A_sp", False),
            positive(
                "yield_strength",
                "Yield strength of the steel. The guide counts 420 MPa at most in its drag formula examples.",
                "MPa",
                "f_y",
                default=280.0,
                default_reason="low value of the example of the guide, on the safe side",
            ),
            Param(
                "bar_kind",
                "steel for steel bars, frp for bars of fibre reinforced polymer.",
                kind="choice",
                choices=("steel", "frp"),
                default="steel",
                default_reason="usual bars",
            ),
            positive("bar_modulus", "Modulus of the fibre bars, for frp.", "MPa", "E_f", False),
            positive(
                "friction",
                "Friction factor between slab and ground.",
                "1",
                "μ",
                default=1.5,
                default_reason="value of the example of the guide",
            ),
            positive(
                "unit_weight",
                "Unit weight of the concrete.",
                "kN/m**3",
                "γ_c",
                default=24.0,
                default_reason="normal concrete",
            ),
        ),
        outputs=(
            Output("plain_joint_spacing", "Largest joint spacing of a plain slab.", "m", "L_p"),
            Output("reinforced_joint_spacing", "Largest joint spacing with this steel.", "m", "L_r"),
            Output("steel_percent", "Steel over the section of the slab.", "percent", "ρ"),
            Output("drag_steel", "Steel in one direction against the drag of the ground.", "mm**2/m", "A_s"),
            Output("spacing_utilization", "Distance between the joints over the allowed spacing.", "percent", "η_L"),
            Output("steel_utilization", "Steel for the drag over the steel in the slab.", "percent", "η_s"),
            Output("panel_ratio", "Long over short side of the panel.", "1", "r_p"),
        ),
        formulas=(
            "A_s = μ·γ_c·h·L/(2·f_s)",
            "f_s = 2/3·f_y (steel), f_s = 0.0012·E_f (frp)",
            "L_r = (0.0109·h·(ρ·f_y)²)^(1/3) ≤ 23 m (h in mm, ρ in percent)",
            "L_p ≤ min(24·h, 4.5 m) (high shrinkage)",
        ),
        assumptions=(
            "The slab slides on the ground when it shrinks, and the steel carries the friction of half the panel.",
            "The spacing of a plain slab is read from the graph of the guide, about 2 %, and is 6 m at most.",
            "Cracks form below the saw cuts, so the cuts must come early and be deep enough.",
        ),
        limitations=(
            SCOPE,
            "The guide prefers 4.5 m between joints in plain slabs. Fewer curled edges and tighter cracks are worth the extra cuts.",
            "Loads of wheels and racks are not in this calculation (C-5304).",
            "Joints around columns, walls and pits are extra.",
        ),
        sources=(dod_floor_slabs("6-2", "Joint spacing, subgrade drag and steel."),),
        related=(
            "mechanical/C-5301",
            "mechanical/C-5304",
            "mechanical/C-5409",
        ),
        formula=_formula,
    )
)
