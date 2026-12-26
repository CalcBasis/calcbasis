"""mechanical/Y-2202 — drilling torque and thrust in steel and cast iron as a range."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, NPTEL_DRILL, scope_error

CALC_ID = "mechanical/Y-2202"


# constants of torque, exponent of the diameter, exponents of the feed; constants of thrust, exponent of the feed
TABLE = {
    "steel": ((35.0, 55.0), 2.0, (0.6, 0.8), (85.0, 160.0), 0.7),
    "cast_iron": ((20.0, 23.0), 1.9, (0.8, 0.8), (50.0, 50.0), 0.8),
}


def _formula(v, ctx):
    d, feed = v["diameter"], v["feed"]
    if feed > d / 2.0:
        raise scope_error(CALC_ID, "the feed per turn is more than the radius of the drill.", "Check the feed.")
    c1, x, y, c2, w = TABLE[v["material"]]
    parts = [feed**e for e in y]
    scale = GRAVITY * d**x / 1000.0
    out = {
        "low_torque": scale * c1[0] * min(parts),
        "high_torque": scale * c1[1] * max(parts),
        "low_thrust": GRAVITY * c2[0] * d * feed**w,
        "high_thrust": GRAVITY * c2[1] * d * feed**w,
    }
    over = []
    if v["available_torque"] is not None:
        out["torque_use"] = out["high_torque"] / v["available_torque"]
        over.append(out["torque_use"])
    if v["available_thrust"] is not None:
        out["thrust_use"] = out["high_thrust"] / v["available_thrust"]
        over.append(out["thrust_use"])
    if any(x > 1.0 for x in over):
        ctx.warn("machine_may_stall", "At the high end of the range the machine is not strong enough for this hole.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Drilling torque and thrust in steel and cast iron as a range",
        version="1.0.0",
        summary="Range of the torque and thrust of a twist drill in carbon steel, low alloy steel or grey cast iron from diameter and feed with the constants of a published table.",
        keywords=(
            "drilling torque",
            "drilling thrust",
            "cast iron drilling",
            "empirical drilling force",
            "钻削扭矩",
            "钻削轴向力",
            "铸铁钻孔",
            "钻削力经验公式",
        ),
        inputs=(
            Param(
                "material",
                "steel: plain carbon and low alloy steel. cast_iron: grey cast iron of 150 to 190 HB.",
                kind="choice",
                choices=("steel", "cast_iron"),
            ),
            Param("diameter", "Diameter of the drill.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            Param("feed", "Feed per turn.", unit="mm", symbol="f", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "available_torque",
                "Torque of the machine at this speed.",
                unit="N*m",
                symbol="M_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "available_thrust",
                "Feed force of the machine.",
                unit="N",
                symbol="F_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("low_torque", "Low end of the torque.", "N*m", "M_1"),
            Output("high_torque", "High end of the torque.", "N*m", "M_2"),
            Output("low_thrust", "Low end of the thrust.", "N", "F_1"),
            Output("high_thrust", "High end of the thrust.", "N", "F_2"),
            Output("torque_use", "High torque over the torque available.", "1", "u_M"),
            Output("thrust_use", "High thrust over the feed force available.", "1", "u_F"),
        ),
        formulas=(
            "M = g·C_1·d^x·f^y/1000",
            "F = g·C_2·d·f^w",
            "steel: C_1 = 35…55, x = 2, y = 0.8…0.6; C_2 = 85…160, w = 0.7",
            "cast iron: C_1 = 20…23, x = 1.9, y = 0.8; C_2 = 50, w = 0.8",
        ),
        assumptions=(
            "Low and high end take the constants and exponents of the table that give the least and the largest value.",
        ),
        limitations=(
            "The source calls these values approximate. They cover steels of very different strength, so the range is wide.",
            "A pilot hole lowers the thrust a good deal; this is not included.",
        ),
        sources=(NPTEL_DRILL,),
        related=(
            "mechanical/Y-2201",
            "mechanical/Y-2204",
            "mechanical/Y-1005",
        ),
        formula=_formula,
    )
)
