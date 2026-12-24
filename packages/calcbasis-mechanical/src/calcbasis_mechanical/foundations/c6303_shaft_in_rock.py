"""mechanical/C-6303 — Drilled shaft socketed into rock (FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, gec5, positive
from ._ground import _between as between
from ._piles import FACTOR, FS, LOAD, usable

CALC_ID = "mechanical/C-6303"

_AIR = 101.5  # kPa, 1.06 tsf as printed
SCOPE = "Follows a manual of the FHWA. The AASHTO specifications decide for a bridge in the United States."


def _formula(v, ctx):
    size, length, rock = v["socket_diameter"], v["socket_length"], v["rock_strength"]
    if (v["joint_factor"] is None) == (v["rqd"] is None):
        raise CalcError(
            "missing_input" if v["rqd"] is None else "invalid_value",
            f"{CALC_ID}: give joint_factor or rqd, one of the two.",
            hint="joint_factor is the modulus of the rock mass over that of intact rock.",
        )
    factor = v["joint_factor"]
    if factor is None:
        if v["rqd"] < 20.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the table ends at an RQD of 20 %.",
                hint="Give joint_factor from tests, or treat the rock as soil.",
            )
        ratios = (0.05, 0.10, 0.10, 0.60) if v["joints"] == "open" else (0.05, 0.15, 0.70, 1.00)
        factor = between(v["rqd"], (20.0, 50.0, 70.0, 100.0), ratios)
    by_rock = 0.65 * factor * math.sqrt(_AIR * 1000.0 * rock)
    by_concrete = 0.65 * math.sqrt(_AIR * 1000.0 * v["concrete_strength"])
    unit = min(by_rock, by_concrete)
    side = math.pi * size * length * unit
    result = {
        "side_resistance": side,
        "unit_side": unit,
        "joint_factor_used": factor,
        "governed_by": 1.0 if by_rock <= by_concrete else 2.0,
    }
    total = side
    if v["count"] != "side":
        if v["rock_below"] != "sound":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the tip formula needs sound or tightly jointed rock for one diameter below the tip.",
                hint="Count the side only, or find the tip resistance of the jointed rock with mechanical/C-2103.",
            )
        if length <= 1.5 * size:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the tip formula needs a socket longer than 1.5 diameters.",
                hint=f"Make the socket longer than {1.5 * size:.4g} m, or count the side only.",
            )
        tip = 2500.0 * rock * math.pi * size**2 / 4.0
        result |= {"tip_resistance": tip, "unit_tip": 2500.0 * rock}
        total = tip if v["count"] == "tip" else side + tip
        if v["count"] == "both":
            ctx.warn(
                "side_and_tip",
                "The side slips at a movement of about 10 mm, and only then the tip takes load. Prove by tests that both act together.",
            )
    return {"nominal_resistance": total, **usable(v, total, ctx, CALC_ID), **result}


register(
    Calculation(
        id=CALC_ID,
        name="Drilled shaft socketed into rock (FHWA)",
        version="1.0.0",
        summary="Side and tip resistance of a drilled shaft socket in rock from the strength of the rock and the concrete, with the reduction for jointed rock.",
        keywords=(
            "rock socket",
            "drilled shaft",
            "side resistance",
            "tip resistance",
            "RQD",
            "jointed rock",
            "Horvath Kenney",
            "嵌岩桩",
            "岩石侧阻力",
            "岩石端阻力",
            "钻孔桩",
            "岩体质量指标",
            "美国桩基",
        ),
        inputs=(
            positive("socket_diameter", "Diameter of the socket.", "m", "D_r"),
            positive("socket_length", "Length of the socket in sound rock.", "m", "L_r"),
            positive("rock_strength", "Unconfined compressive strength of the intact rock.", "MPa", "q_u"),
            positive("concrete_strength", "Cylinder strength of the concrete at 28 days.", "MPa", "f_c"),
            Param(
                "joint_factor",
                "Modulus of the rock mass over the modulus of intact rock. Use this or rqd.",
                unit="1",
                symbol="α_E",
                required=False,
                hard_min=0.01,
                hard_max=1.0,
            ),
            Param(
                "rqd",
                "Rock quality designation. Use this or joint_factor.",
                unit="percent",
                symbol="RQD",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "joints",
                "With rqd: are the joints of the rock open or closed?",
                kind="choice",
                choices=("open", "closed"),
                default="open",
                default_reason="the lower factors",
            ),
            Param(
                "count",
                "Resistance that counts.",
                kind="choice",
                choices=("side", "tip", "both"),
                default="side",
                default_reason="up to a movement of about 10 mm the side carries nearly the whole load",
            ),
            Param(
                "rock_below",
                "For the tip: the rock for one diameter below it is sound or tightly jointed, or has open or filled joints.",
                kind="choice",
                choices=("sound", "jointed"),
                default="jointed",
                default_reason="then the tip is not counted",
            ),
            FACTOR,
            FS,
            LOAD,
        ),
        outputs=(
            Output("nominal_resistance", "Nominal resistance of the socket.", "kN", "Q_u"),
            Output(
                "usable_resistance",
                "Resistance that may be used, with the resistance factor or the safety factor.",
                "kN",
                "R_a",
            ),
            Output("utilization", "Load over the usable resistance.", "percent", "η"),
            Output("side_resistance", "Side resistance.", "kN", "Q_sr"),
            Output("tip_resistance", "Tip resistance.", "kN", "Q_tr"),
            Output("unit_side", "Unit side resistance.", "kPa", "q_sr"),
            Output("unit_tip", "Unit tip resistance.", "kPa", "q_tr"),
            Output("joint_factor_used", "Reduction for joints that was used.", "1", "α_1"),
            Output("governed_by", "Unit side resistance limited by: 1 the rock, 2 the concrete.", "1", "g"),
        ),
        formulas=(
            "Q_sr = π·D_r·L_r·q_sr",
            "q_sr = 0.65·α_1·p_a·√(q_u/p_a) ≤ 0.65·p_a·√(f_c/p_a)",
            "Q_tr = 2.5·q_u·π·D_r²/4",
            "Q_u = Q_sr, Q_tr or Q_sr + Q_tr",
            "α_1 = α_E, or E_M/E_R by RQD",
            "R_a = φ·Q_u or Q_u/F_S",
            "η = N/R_a",
        ),
        assumptions=(
            "p_a is 101.5 kPa (1.06 tsf), as the manual prints.",
            "The socket is smooth and clean. Grooves would raise the side resistance.",
            "Between the RQD values of 20, 50, 70 and 100 % the factor follows straight lines.",
        ),
        limitations=(
            SCOPE,
            "The rock must not weaken when it meets air or water.",
            "Soil above the rock, the weight of the shaft and the strength of the shaft itself are not included.",
            "The table for E_M/E_R comes from GEC 5, because the manual only names its own Table 5-23 in another volume.",
        ),
        sources=(
            fhwa_soils("9.12.7, equations 9-46 to 9-49", "Side and tip resistance in rock."),
            gec5("6.4.2.2, Table 42", "Modulus of the rock mass from RQD."),
        ),
        related=(
            "mechanical/C-2103",
            "mechanical/C-6105",
            "mechanical/C-6301",
            "mechanical/C-6401",
        ),
        formula=_formula,
    )
)
