"""mechanical/F-9510 — vacuum reservoir."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import exactly_one
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-9510"

MIXING = Source(
    title="CalcBasis derivation: air that flows from the gripper into a reservoir",
    license_status="own_derivation",
    note="The amount of air stays the same and its temperature settles to that of the room.",
)


def _vacuum(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(
        name,
        description + " In bar below the atmosphere, as a positive number.",
        unit="bar",
        symbol=symbol,
        hard_min=0.0,
        hard_max=1.1,
        **kwargs,
    )


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, ("reservoir_volume", "wanted_vacuum"), "Reservoir, or the vacuum it should give.")
    patm, start, gripper = v["atmospheric_pressure"], v["reservoir_vacuum"], v["gripper_volume"]
    if start <= 0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: there is no vacuum in the reservoir. No result is returned.",
            hint="Give the vacuum in bar below the atmosphere, more than zero.",
        )
    if start > patm:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the vacuum cannot be larger than the atmospheric pressure. No result is returned.",
            hint="Give the vacuum in bar below the atmosphere.",
        )
    if given == "wanted_vacuum":
        after = v["wanted_vacuum"]
        if not 0.0 < after < start:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: after opening, the vacuum is always lower than the {start:.4g} bar of the reservoir. No "
                "result is returned.",
                hint="Raise the vacuum of the reservoir or accept less at the gripper.",
            )
        volume = gripper * after / (start - after)
    else:
        volume = v["reservoir_volume"]
        after = start * volume / (volume + gripper)
    out = {
        "vacuum_after_opening": after,
        "needed_reservoir": volume,
        "vacuum_share": after / start,
        "air_taken_in": gripper * after / patm,
    }
    if v["leakage"] is not None:
        if v["lowest_vacuum"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the holding time needs lowest_vacuum.",
                hint="Give the vacuum at which the part is still held safely.",
            )
        if v["lowest_vacuum"] >= after:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the vacuum after opening ({after:.4g} bar) is already below the lowest one. No result is "
                "returned.",
                hint="Take a larger reservoir.",
            )
        air = (volume + gripper) * (after - v["lowest_vacuum"]) / patm
        out["holding_time"] = 60.0 * air / v["leakage"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vacuum reservoir: volume, vacuum after opening and holding time",
        version="1.0.0",
        summary=(
            "Vacuum left when an empty gripper is opened to a vacuum reservoir, the reservoir volume a wanted "
            "vacuum needs, and how long the reservoir holds a part when the pump fails and air leaks in."
        ),
        keywords=(
            "vacuum reservoir",
            "vacuum tank size",
            "vacuum storage gripper",
            "power failure vacuum holding time",
            "vacuum buffer tank",
            "真空罐容积",
            "真空储气罐",
            "真空缓冲罐",
            "断电保持时间 真空",
            "真空罐大小",
        ),
        inputs=(
            positive(
                "gripper_volume",
                "Volume of cups, hoses and channels that is at atmospheric pressure before.",
                "L",
                "V_G",
            ),
            _vacuum("reservoir_vacuum", "Vacuum in the reservoir before opening.", "p_R"),
            positive("reservoir_volume", "Volume of the reservoir.", "L", "V_R", required=False),
            _vacuum("wanted_vacuum", "Vacuum wanted after opening, to get the volume.", "p_w", required=False),
            positive(
                "leakage",
                "Leakage as free air, to get the holding time without a pump.",
                "L/min",
                "Q_L",
                required=False,
            ),
            _vacuum("lowest_vacuum", "Vacuum at which the part is still held.", "p_m", required=False),
            ATMOSPHERE,
        ),
        outputs=(
            Output("vacuum_after_opening", "Vacuum in reservoir and gripper after opening.", "bar", "p_V"),
            Output("needed_reservoir", "Volume of the reservoir.", "L", "V_n"),
            Output("vacuum_share", "Vacuum after opening over that before.", "1", "x_p"),
            Output("holding_time", "Time until the vacuum has fallen to the lowest one.", "s", "t_H"),
            Output("air_taken_in", "Free air that came from the gripper: the pump has to remove it.", "L", "V_L"),
        ),
        formulas=(
            "p_V = p_R·V_n/(V_n + V_G)",
            "V_n = V_G·p_w/(p_R − p_w) or V_n = V_R",
            "x_p = p_V/p_R, V_L = V_G·p_V/p_atm",
            "t_H = (V_n + V_G)·(p_V − p_m)/(p_atm·Q_L)",
        ),
        assumptions=(
            ("The pump delivers nothing while the valve opens, and the temperature evens out."),
            ("The leakage stays the same while the vacuum falls, which is on the safe side."),
        ),
        limitations=(
            ("A check valve must keep the reservoir from emptying through the pump."),
            ("For parts above people, follow the rules for lifting gear, which ask for a warning and a reserve."),
        ),
        sources=(MIXING,),
        related=(
            "mechanical/F-9504",
            "mechanical/F-9505",
            "mechanical/F-9501",
            "mechanical/F-9502",
        ),
        formula=_formula,
    )
)
