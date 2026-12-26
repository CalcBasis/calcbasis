"""mechanical/J-7508 — truss plate joint: contact area, plate width and net wood (US, TPI 1-1985)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TPI_SCOPE, missing, tpi1985

CALC_ID = "mechanical/J-7508"


_DURATION = {"permanent": 0.90, "normal": 1.00, "snow": 1.15, "construction": 1.25, "wind": 1.33}  # 2.1.2
_COATING = {"zinc": 0.0254, "aluminium_zinc": 0.0508, "none": 0.0}  # mm on both sides together, 2.2.6
_LEAST = 375.0 * 0.0044482216152605  # kN


def _formula(v, ctx):
    force, joint = v["force"], v["joint"]
    basic = v["lateral_value"] * (0.8 if v["lumber"] == "green" else 1.0)
    allowed = basic * _DURATION[v["duration"]]
    out = {}
    if joint == "heel":
        if v["chord_angle"] is None:
            raise missing(CALC_ID, "a heel joint needs the angle between the chords.", "Give chord_angle.")
        rise = 12.0 * math.tan(math.radians(v["chord_angle"]))
        out["heel_factor"] = min(0.85, max(0.65, 0.85 - 0.05 * (rise - 2.0)))
        allowed *= out["heel_factor"]
    carried = 0.5 * force if joint in ("compression", "peak") else force
    area = max(500.0 * carried / allowed, 500.0 * _LEAST / basic)
    thickness = (v["plate_thickness"] - _COATING[v["coating"]]) / 0.95
    steel = v["yield_strength"] * thickness * (4.0 / 3.0 if v["duration"] == "wind" else 1.0)
    if joint == "tension" and v["tension_ratio"] is not None:
        out["plate_width"] = 500.0 * force / (0.6 * steel * v["tension_ratio"])
    if v["shear_force"] is not None:
        if v["shear_ratio"] is None:
            raise missing(CALC_ID, "the shear needs the effectiveness of the plate.", "Give shear_ratio.")
        out["shear_length"] = 500.0 * v["shear_force"] / (0.4 * steel * v["shear_ratio"])
    if v["wood_strength"] is not None:
        out["net_depth"] = 1000.0 * force / (v["wood_width"] * v["wood_strength"])
    return {
        "contact_area": area,
        "design_force": carried,
        "allowed_lateral": allowed,
        "design_thickness": thickness,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Truss plate joint: contact area, plate width and net wood (US, TPI 1-1985)",
        version="1.0.0",
        summary="Toothed plates on both sides of a truss joint by the American specification of 1985: contact area at one member, width across the force, length in shear and wood that must be left.",
        keywords=(
            "metal plate connected",
            "toothed plate",
            "heel joint",
            "peak joint",
            "splice",
            "tooth holding",
            "齿板",
            "齿板节点",
            "支座节点",
            "屋脊节点",
            "timber",
            "木结构",
            "TPI 1-1985",
            "truss plate",
        ),
        inputs=(
            Param(
                "force",
                "Axial force of the member at the joint.",
                unit="kN",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joint",
                "heel: chord at the support. tension: member or splice in tension. compression: member or splice in compression with tight wood. peak: top chord at the ridge.",
                kind="choice",
                choices=("heel", "tension", "compression", "peak"),
            ),
            Param(
                "lateral_value",
                "Design value of the teeth from the plate maker, for each unit of contact area of one plate, in dry lumber and for normal load duration.",
                unit="MPa",
                symbol="V_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "duration",
                "The shortest load in the combination.",
                kind="choice",
                choices=("permanent", "normal", "snow", "construction", "wind"),
                required=False,
                default="normal",
                default_reason="ten years",
            ),
            Param(
                "lumber",
                "green: more than 19 % moisture when the truss is made.",
                kind="choice",
                choices=("dry", "green"),
                required=False,
                default="dry",
                default_reason="the usual lumber for trusses",
            ),
            Param(
                "chord_angle",
                "Angle between top and bottom chord, for a heel joint.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "plate_thickness",
                "Least thickness of the plate with its coating.",
                unit="mm",
                symbol="t_min",
                required=False,
                default=0.9144,
                default_reason="20 gauge, 0.036 inch",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "coating",
                "Coating of the plate.",
                kind="choice",
                choices=("zinc", "aluminium_zinc", "none"),
                required=False,
                default="zinc",
                default_reason="galvanized plate",
            ),
            Param(
                "yield_strength",
                "Yield strength of the plate steel.",
                unit="MPa",
                symbol="F_y",
                required=False,
                default=227.5,
                default_reason="33,000 psi, the least of the specification",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tension_ratio",
                "Effectiveness of the plate in tension from tests, in the direction of the force.",
                symbol="R_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "shear_force",
                "Shear force along the joint line.",
                unit="kN",
                symbol="V_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_ratio",
                "Effectiveness of the plate in shear from tests.",
                symbol="R_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "wood_width",
                "Thickness of the lumber, 1.5 inch for a 2x member.",
                unit="mm",
                symbol="b",
                required=False,
                default=38.1,
                default_reason="2x lumber",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wood_strength",
                "Allowable stress of the member along the grain with all its factors.",
                unit="MPa",
                symbol="F",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "contact_area",
                "Contact area of one plate at this member. The same plate lies on the other side.",
                "mm**2",
                "A_p",
            ),
            Output("design_force", "Force the teeth must carry.", "kN", "P_d"),
            Output("allowed_lateral", "Design value of the teeth with its factors.", "MPa", "V_a"),
            Output("heel_factor", "Factor for a heel joint.", "1", "H_R"),
            Output("design_thickness", "Thickness of the steel for tension and shear.", "mm", "t_1"),
            Output("plate_width", "Width of each plate across a tension force.", "mm", "w_p"),
            Output("shear_length", "Length of each plate along the joint line in shear.", "mm", "L_s"),
            Output("net_depth", "Depth of the member that must lie within the plate.", "mm", "h_n"),
        ),
        formulas=(
            "A_p = max(P_d/(2·V_a), 375 lb/(2·V_p·C_M))",
            "V_a = V_p·C_D·C_M·H_R, H_R = 0.85 - 0.05·(12·tan θ - 2) from 0.65 to 0.85",
            "w_p = P/(2·t_1·R_t·0.6·F_y), L_s = V_s/(2·t_1·R_s·0.4·F_y)",
            "t_1 = (t_min - coating)/0.95, h_n = P/(b·F)",
        ),
        assumptions=(
            "Equal plates on both faces of the joint.",
            "In compression and at the ridge the wood itself carries half of the force through tight contact.",
            "Each member needs plates for at least 375 lb.",
            "The rise of a third for the steel applies to wind and earthquakes only.",
        ),
        limitations=(
            TPI_SCOPE,
            "For plates rated by net area, leave out 1/2 inch from the end of the wood along the grain and 1/4 inch from its edge across the grain. A heel plate needs no such deduction.",
            "The design values and the effectiveness ratios are test results of the plate maker for each angle between force, grain and plate.",
            "Plates in lumber treated against fire carry less.",
        ),
        sources=(
            tpi1985("4.1 to 4.9", "Contact area, heel factor, least force, wood contact and net section."),
            tpi1985("2.1.2, 2.2.4 to 2.2.6", "Load duration, stresses and design thickness of the steel."),
        ),
        related=(
            "mechanical/J-8112",
            "mechanical/J-7101",
        ),
        formula=_formula,
    )
)
