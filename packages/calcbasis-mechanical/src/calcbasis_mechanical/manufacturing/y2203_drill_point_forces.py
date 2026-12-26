"""mechanical/Y-2203 — thrust and torque of a drill from its point geometry."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import AUDY_DRILL

CALC_ID = "mechanical/Y-2203"


# factor, then the powers of feed, diameter, web ratio, point angle, chisel angle and helix angle (N, N·mm, mm, degrees)
LAWS = {
    "thrust": (101.892, 0.67, 0.967, 0.379, 0.397, 0.265, -0.233),
    "coated_thrust": (56.625, 0.519, 0.971, 0.461, 0.308, 0.405, -0.216),
    "coated_torque": (22223.13, 0.692, 2.0037, 0.159, -0.383, -0.297, -0.366),
}
COATING_SAVES = 0.1732  # mean of the torque in figure 2 of the paper
RANGES = {
    "diameter": (6.0, 12.0),
    "feed": (0.1, 0.3),
    "web_ratio": (0.12, 0.20),
    "point_angle": (100.0, 140.0),
    "chisel_angle": (100.0, 140.0),
    "helix_angle": (10.0, 40.0),
}


def _formula(v, ctx):
    names = ("feed", "diameter", "web_ratio", "point_angle", "chisel_angle", "helix_angle")
    out = {}
    for name, (factor, *powers) in LAWS.items():
        value = factor * math.prod(v[key] ** power for key, power in zip(names, powers, strict=True))
        out[name] = value / 1000.0 if "torque" in name else value
    out["torque"] = out["coated_torque"] / (1.0 - COATING_SAVES)
    out["thrust_change"] = 100.0 * (out["coated_thrust"] / out["thrust"] - 1.0)
    if v["cutting_speed"] is not None:
        out["power"] = out["torque"] * 2.0 * v["cutting_speed"] / 60.0 / v["diameter"]
    for name, (low, high) in RANGES.items():
        if not low * (1.0 - 1.0e-9) <= v[name] <= high * (1.0 + 1.0e-9):
            text = f"{name} lies outside {low:g} to {high:g}, the range behind the equations: the result is a guess."
            ctx.warn(f"outside_{name}", text)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thrust and torque of a drill from its point geometry",
        version="1.0.0",
        summary="Thrust and torque of plain and coated high speed steel twist drills in a hard wear plate steel, from diameter, feed, web, point angle, chisel edge angle and helix angle.",
        keywords=(
            "drilling",
            "thrust",
            "torque",
            "drill geometry",
            "coated drill",
            "web thickness",
            "钻削",
            "轴向力",
            "扭矩",
            "钻头几何",
            "涂层钻头",
        ),
        inputs=(
            Param("diameter", "Diameter of the drill.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param("feed", "Feed per turn.", unit="mm/rev", symbol="f", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "web_ratio",
                "Web thickness over the diameter.",
                symbol="r_w",
                required=False,
                default=0.16,
                default_reason="middle of the range of the source",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "point_angle",
                "Full angle of the point.",
                unit="deg",
                symbol="2P",
                required=False,
                default=118.0,
                default_reason="common point grinding",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=179.0,
            ),
            Param(
                "chisel_angle",
                "Angle of the chisel edge.",
                unit="deg",
                symbol="ψ",
                required=False,
                default=120.0,
                default_reason="middle of the range of the source",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=179.0,
            ),
            Param(
                "helix_angle",
                "Helix angle at the outer diameter.",
                unit="deg",
                symbol="δ_o",
                required=False,
                default=30.0,
                default_reason="common drill of type N",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=89.0,
            ),
            Param(
                "cutting_speed",
                "Cutting speed at the outer diameter.",
                unit="m/min",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("thrust", "Thrust of the uncoated drill.", "N", "F_t"),
            Output("torque", "Torque of the uncoated drill, from the mean saving of the coating.", "N*m", "M"),
            Output("coated_thrust", "Thrust with a coating of titanium nitride type.", "N", "F_tc"),
            Output("coated_torque", "Torque with that coating.", "N*m", "M_c"),
            Output(
                "thrust_change", "Thrust of the coated drill over that of the plain one, less one.", "percent", "Δ_F"
            ),
            Output("power", "Cutting power of the uncoated drill.", "kW", "P"),
        ),
        formulas=(
            "F_t = 101.892·f^0.67·D^0.967·r_w^0.379·(2P)^0.397·ψ^0.265·δ_o^−0.233",
            "F_tc = 56.625·f^0.519·D^0.971·r_w^0.461·(2P)^0.308·ψ^0.405·δ_o^−0.216",
            "M_c = 22.22313·f^0.692·D^2.0037·r_w^0.159·(2P)^−0.383·ψ^−0.297·δ_o^−0.366",
            "M = M_c/(1 − 0.1732)",
            "P = 2·M·v_c/D",
        ),
        assumptions=(
            "The steel is Bisalloy 360, a quenched and tempered wear plate of about 360 HB; the drill is of M35 high speed steel with a common point.",
            "The drill is sharp and the hole is drilled from the solid.",
        ),
        limitations=(
            "The torque of the plain drill is an estimate: equation 5 of the paper, as printed, gives less torque than the coated drill, against the text and figure 2 of the same paper, so it is not used.",
            "The equations hold for one steel only. For another material use Y-2201 or Y-2202, and take from here only the effect of the geometry.",
            "Fitted to 6 to 12 mm, 0.1 to 0.3 mm per turn, web ratio 0.12 to 0.20, point and chisel edge angles 100 to 140° and helix angles 10 to 40°.",
        ),
        sources=(AUDY_DRILL,),
        related=(
            "mechanical/Y-2201",
            "mechanical/Y-2202",
            "mechanical/Y-2204",
        ),
        formula=_formula,
    )
)
