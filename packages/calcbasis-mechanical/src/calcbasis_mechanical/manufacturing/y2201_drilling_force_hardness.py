"""mechanical/Y-2201 — drilling torque and thrust in steel from the hardness."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, NPTEL_DRILL, scope_error, spindle_speed

CALC_ID = "mechanical/Y-2201"


def _formula(v, ctx):
    d, feed = v["diameter"], v["feed"]
    if feed > d / 2.0:
        raise scope_error(CALC_ID, "the feed per turn is more than the radius of the drill.", "Check the feed.")
    unit = GRAVITY * v["force_factor"] * v["hardness"]
    torque = unit * 0.087 * feed**0.8 * d**1.8 / 1000.0
    edge, chisel = 0.195 * feed**0.8 * d**0.8, 0.0022 * d**2
    out = {"torque": torque, "thrust": unit * (edge + chisel), "chisel_share": chisel / (edge + chisel)}
    if v["cutting_speed"] is not None:
        out["spindle_speed"] = spindle_speed(v["cutting_speed"], d)
        out["power"] = 2.0 * math.pi * out["spindle_speed"] * torque / 60000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Drilling torque and thrust in steel from the hardness",
        version="1.0.0",
        summary="Torque and thrust of a twist drill in steel up to 250 HB from hardness, feed and diameter after Shaw and Oxford, with the share of the chisel edge and the power.",
        keywords=(
            "drilling torque",
            "drilling thrust",
            "twist drill",
            "chisel edge",
            "钻削扭矩",
            "钻削轴向力",
            "麻花钻",
            "横刃",
        ),
        inputs=(
            Param(
                "hardness",
                "Brinell hardness of the steel, at most 250.",
                symbol="HB",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=250.0,
            ),
            Param("diameter", "Diameter of the drill.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            Param("feed", "Feed per turn.", unit="mm", symbol="f", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "cutting_speed",
                "Cutting speed at the outer diameter, for the power.",
                unit="m/min",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "force_factor",
                "Factor for a worn drill or other conditions.",
                symbol="K",
                required=False,
                default=1.0,
                default_reason="sharp drill",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("torque", "Torque of the drill.", "N*m", "M"),
            Output("thrust", "Force along the axis.", "N", "F_f"),
            Output(
                "chisel_share",
                "Share of the thrust that does not depend on the feed; it comes from the chisel edge.",
                "1",
                "s_c",
            ),
            Output("spindle_speed", "Spindle speed.", "rpm", "n"),
            Output("power", "Cutting power.", "kW", "P"),
        ),
        formulas=(
            "M = K·g·0.087·HB·f^0.8·d^1.8/1000",
            "F_f = K·g·HB·(0.195·f^0.8·d^0.8 + 0.0022·d²)",
            "P = 2·π·n·M/60000",
        ),
        assumptions=(
            "The chisel edge is 0.18 of the diameter, as on a usual twist drill.",
            "The drill is sharp and works in the solid.",
        ),
        limitations=(
            "The constants hold for steel up to 250 HB only.",
            "Thinned webs lower the thrust a good deal, a worn drill raises both values.",
            "Chips that jam in deep holes add torque that is not included.",
        ),
        sources=(NPTEL_DRILL,),
        related=(
            "mechanical/Y-2202",
            "mechanical/Y-2204",
            "mechanical/Y-2205",
        ),
        formula=_formula,
    )
)
