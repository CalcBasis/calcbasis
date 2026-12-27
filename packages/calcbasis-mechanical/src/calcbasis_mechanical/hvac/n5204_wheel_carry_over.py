"""mechanical/N-5204 — air a heat recovery wheel carries over."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-5204"


def _formula(v, ctx):
    area = math.pi * v["diameter"] ** 2 / 4.0
    matrix = area * v["depth"] * v["porosity"]
    angle = v["purge_angle"]
    per_hour = 60.0 * matrix * v["speed"]
    carried = per_hour  # every pore passes from the exhaust to the supply once in each turn
    swept = v["purge_effectiveness"] if angle > 0.0 else 0.0
    purge = swept * carried
    transfer = (1.0 - swept) * carried + v["seal_leakage"]
    supply = v["supply_flow"]
    if transfer >= supply:
        raise CalcError(
            "out_of_scope",
            "The air that comes over from the exhaust is as large as the whole supply, so nothing fresh is left.",
            hint="Check the speed, the size of the wheel and the supply air; a wheel this small cannot carry that flow.",
        )
    fresh = supply - transfer
    out = {
        "carry_over": carried,
        "purge_flow": purge,
        "transfer": transfer,
        "transfer_ratio": transfer / supply,
        "correction_factor": (supply + purge) / fresh,
        "fresh_supply": fresh,
        "intake_flow": supply + purge,
        "matrix_volume": matrix,
        "face_velocity": supply / (3600.0 * area / 2.0),
    }
    if angle > 0.0:
        out["purge_velocity"] = 6.0 * v["speed"] * v["depth"] / angle
    if out["transfer_ratio"] > 0.05:
        ctx.warn(
            "large_transfer",
            "More than 5 % of the supply comes from the exhaust, which is more than a wheel is usually allowed "
            "where the exhaust is not clean room air.",
        )
    if angle == 0.0:
        ctx.warn("no_purge", "The wheel has no purge sector, so everything the pores hold goes to the supply.")
    if out["face_velocity"] > 4.0:
        ctx.warn("fast_face", "The air goes through the face faster than the 4 m/s a wheel is usually sized for.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air a heat recovery wheel carries over and the purge that clears it",
        version="1.0.1",
        summary=(
            "Air that a rotary heat recovery wheel carries from the exhaust side to the supply side: the air held "
            "in the pores of the matrix that the rotation carries round, the air that leaks across the seals "
            "under the pressure difference, and the purge sector that blows the pores clear before they reach the "
            "supply, with the share of the exhaust that still reaches the supply afterwards and the extra air the "
            "fan has to move."
        ),
        keywords=(
            "heat recovery wheel carry over",
            "purge sector",
            "exhaust air transfer ratio",
            "leakage of a rotary heat exchanger",
            "outdoor air correction factor",
            "转轮漏风",
            "清洗扇区",
            "排风传递率",
            "转轮热回收漏风量",
            "新风修正系数",
        ),
        inputs=(
            Param(
                "diameter",
                "Diameter of the wheel.",
                unit="m",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            Param(
                "depth",
                "Depth of the matrix in the direction of the air.",
                unit="m",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=0.2,
                default_reason="a usual wheel",
            ),
            Param(
                "porosity",
                "Share of the matrix that is open to the air.",
                unit="1",
                symbol="ε",
                hard_min=0.5,
                hard_max=0.99,
                default=0.9,
                default_reason="a usual aluminium matrix",
            ),
            Param(
                "speed",
                "How fast the wheel turns.",
                unit="1/min",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
                default=20.0,
                default_reason="the usual speed for full heat recovery",
            ),
            Param(
                "supply_flow",
                "Fresh air that leaves the wheel on the supply side.",
                unit="m**3/h",
                symbol="L_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "exhaust_flow",
                "Air that goes through the wheel on the exhaust side.",
                unit="m**3/h",
                symbol="L_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "purge_angle",
                "Angle of the purge sector. 0 where there is none; 2° to 10° is usual.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_max=30.0,
                default=5.0,
                default_reason="a usual purge sector",
            ),
            Param(
                "purge_effectiveness",
                "Share of the air carried round in the pores that the purge sector really blows back. 0 with no purge.",
                unit="1",
                symbol="η_p",
                hard_min=0.0,
                hard_max=1.0,
                default=0.9,
                default_reason="a purge sector that is set up and sealed",
            ),
            Param(
                "seal_leakage",
                "Air that leaks across the seals from the exhaust side to the supply side, where it has been measured. Leave it out to count the pores alone.",
                unit="m**3/h",
                symbol="L_l",
                hard_min=0.0,
                hard_max=1e5,
                default=0.0,
                default_reason="seals that have not been measured",
            ),
        ),
        outputs=(
            Output(
                "carry_over",
                "Air the pores of the matrix carry over from the exhaust side, before the purge.",
                "m**3/h",
                "L_c",
            ),
            Output("purge_flow", "Least air the purge sector takes to clear that share of the pores.", "m**3/h", "L_p"),
            Output("transfer", "Exhaust air that still reaches the supply after the purge.", "m**3/h", "L_t"),
            Output("transfer_ratio", "Share of the supply air that comes from the exhaust.", "1", "EATR"),
            Output(
                "correction_factor",
                "Fresh air the wheel has to take in for every m³ that reaches the rooms.",
                "1",
                "OACF",
            ),
            Output("fresh_supply", "Fresh air that really reaches the rooms.", "m**3/h", "L_f"),
            Output("intake_flow", "Air the fresh air fan has to move, with the purge added.", "m**3/h", "L_i"),
            Output(
                "purge_velocity",
                "Velocity in the pores at which the purge air just crosses the matrix while a pore is in the sector.",
                "m/s",
                "v_p",
            ),
            Output("matrix_volume", "Volume of the open pores of the matrix.", "m**3", "V_m"),
            Output(
                "face_velocity", "Velocity of the air through the face of the wheel on the supply side.", "m/s", "v"
            ),
        ),
        formulas=(
            "V_m = π·D²/4·d·ε",
            "L_c = 60·V_m·n",
            "L_p = η_p·L_c, η_p = 0 without a purge sector",
            "L_t = (1 − η_p)·L_c + L_l, EATR = L_t/L_s",
            "v_p = d·6·n/φ, with n in 1/min and φ in degrees",
        ),
        assumptions=(
            "The matrix carries the air in its pores round with it, so in each turn the whole pore volume passes once from the exhaust side to the supply side. Half the wheel faces each air stream.",
            "The purge sector is swept by fresh air that is then thrown away with the exhaust.",
            ("The seal leakage is whatever has been measured; it is not worked out from the pressure difference here."),
            (
                "The supply side is at a lower pressure than the exhaust side, which is how a wheel is meant to be "
                "laid out."
            ),
        ),
        limitations=(
            (
                "The pores are what this counts. The leakage across the seals depends on how the fans are placed and "
                "on the pressure difference across the wheel, and it is often the larger of the two. Measure it, or "
                "take it from the test of the unit."
            ),
            (
                "The purge air is the least amount: air that just pushes the old air out of the pores. A real sector "
                "takes more, as the pressure difference sets its flow."
            ),
            (
                "The purge works only where the fresh air fan is after the wheel and the exhaust fan before it, so "
                "that the purge air goes the right way. A wheel plumbed the other way round carries more over, not "
                "less."
            ),
            ("A wheel that also moves moisture carries pollutants over in the sorbent as well, which no purge clears."),
            (
                "Where the wheel is slowed down to control the heat it gives back, the air it carries over falls with "
                "the speed, which this follows."
            ),
        ),
        sources=(
            own(
                "Air a rotary heat exchanger carries over",
                "The pores of the matrix hold a volume of air that the rotation carries from one side to the other; the purge sector sweeps part of it back before it reaches the supply.",
            ),
        ),
        related=(
            "mechanical/N-5201",
            "mechanical/N-5202",
            "mechanical/N-5203",
            "mechanical/N-5213",
        ),
        formula=_formula,
    )
)
