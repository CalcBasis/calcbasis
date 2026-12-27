"""mechanical/Z-7103 — flow of a rotary table feeder."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TABLE_CODE, TABLE_CONE, G, bisect, one_of, scope_error

CALC_ID = "mechanical/Z-7103"


def _formula(v, ctx):
    one_of(CALC_ID, v, ("plough_radius", "wanted_flow"))
    sleeve, tangent = v["sleeve_diameter"] / 2.0, math.tan(math.radians(v["repose_angle"]))
    foot = sleeve + v["gap"] / tangent

    def ring(depth):  # litres outside the radius foot - depth
        return 2.0 * math.pi * tangent * (foot * depth**2 / 2.0 - depth**3 / 3.0) / 1e6

    per_litre = 6e-5 * v["speed"] * v["bulk_density"]
    most = per_litre * ring(foot - sleeve)
    if v["plough_radius"] is not None:
        tip = v["plough_radius"]
        if not sleeve * (1.0 - 1e-9) <= tip < foot:
            raise scope_error(CALC_ID, "the plough must stand between the sleeve and the foot of the cone.", "Move it.")
        depth = foot - tip
    else:
        if v["wanted_flow"] > most * (1.0 + 1e-9):
            raise scope_error(CALC_ID, f"no more than {most:.4g} t/h are possible.", "Raise the sleeve or the speed.")
        want = min(v["wanted_flow"], most) / per_litre
        depth = bisect(lambda x: ring(x) - want, 0.0, foot - sleeve)
    out = {
        "mass_flow": per_litre * ring(depth),
        "plough_position": foot - depth,
        "cone_radius": foot,
        "volume_per_turn": ring(depth),
        "greatest_flow": most,
        "cutting_depth": depth,
        "greatest_speed": 30.0 / math.pi * math.sqrt(1000.0 * v["friction"] * G / foot),
    }
    if v["speed"] > out["greatest_speed"]:
        ctx.warn("flies_off", "The material slides off the table by itself at this speed.")
    if not 3.0 <= v["speed"] <= 8.0:
        ctx.warn("speed_unusual", "The Indian code names 3 to 8 turns per minute as the usual range.")
    if v["table_diameter"] is not None:
        out["table_margin"] = v["table_diameter"] / 2.0 - foot
        if out["table_margin"] < 0.0:
            ctx.warn("table_too_small", "The cone is wider than the table: material falls over the rim.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flow of a rotary table feeder",
        version="1.0.1",
        summary="Flow of a table feeder from the sleeve, its gap over the table, the angle of repose and the depth of the plough, the plough position for a given flow, the table size it needs and the speed at which the material flies off.",
        keywords=(
            "rotary table feeder",
            "disc feeder",
            "plough",
            "cone of material",
            "圆盘给料机",
            "圆盘喂料机",
            "刮刀",
            "犁板",
            "套筒",
            "给料量",
        ),
        inputs=(
            Param(
                "sleeve_diameter",
                "Inner diameter of the sleeve.",
                unit="mm",
                symbol="D_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gap",
                "Height of the sleeve above the table.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("repose_angle", "Angle of repose on the table.", unit="deg", symbol="β", hard_min=5.0, hard_max=70.0),
            Param(
                "plough_radius",
                "Distance of the plough tip from the centre. Give this or the flow.",
                unit="mm",
                symbol="r_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_flow",
                "Flow wanted.",
                unit="t/h",
                symbol="Q_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed of the table.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "table_diameter",
                "Diameter of the table.",
                unit="mm",
                symbol="D_T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction",
                "Friction factor on the table.",
                symbol="μ",
                required=False,
                default=0.4,
                default_reason="assumed for bulk material on steel",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("mass_flow", "Flow.", "t/h", "Q"),
            Output("plough_position", "Distance of the plough tip from the centre.", "mm", "r"),
            Output("cone_radius", "Radius of the foot of the cone.", "mm", "R_1"),
            Output("volume_per_turn", "Volume that the plough takes per turn.", "L", "V"),
            Output("greatest_flow", "Flow with the plough at the sleeve.", "t/h", "Q_max"),
            Output("cutting_depth", "Depth of the plough in the cone, measured level along the radius.", "mm", "b_p"),
            Output("greatest_speed", "Speed at which the material at the foot flies off.", "rpm", "n_max"),
            Output("table_margin", "Rim of the table that stays free.", "mm", "m_T"),
        ),
        formulas=(
            "R_1 = D_s/2 + h/tan β",
            "V = 2·π·tan β·[R_1·(R_1² − r²)/2 − (R_1³ − r³)/3]/10⁶",
            "Q = 6·10⁻⁵·V·n·ρ",
            "n_max = 30/π·√(1000·μ·g/R_1)",
        ),
        assumptions=(
            "The cone refills completely between two passes of the plough, and its surface stands at the angle of repose.",
            "The plough takes everything outside its tip.",
        ),
        limitations=(
            "Material that hangs in the sleeve or slips on the table gives less.",
            "The table in the Indian code lists the largest flow of each size at 1 t/m³. Compare large results with it.",
        ),
        sources=(
            TABLE_CONE,
            TABLE_CODE,
        ),
        related=(
            "mechanical/Z-7105",
            "mechanical/Z-7106",
            "mechanical/Z-7107",
        ),
        formula=_formula,
    )
)
