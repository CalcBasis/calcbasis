"""mechanical/D-4205 — material in a rotary dryer."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ROTARY_DRYER, one_of, positive, scope_error, share

CALC_ID = "mechanical/D-4205"


def _formula(v, ctx):
    shell = math.pi / 4.0 * v["diameter"] ** 2 * v["length"]
    volume_flow = v["dry_solid_flow"] / v["bulk_density"]
    if one_of(CALC_ID, v, ("residence_time", "wanted_filling")) == "residence_time":
        time = v["residence_time"]
        filling = volume_flow * time / 60.0 / shell
    else:
        filling = v["wanted_filling"]
        if filling <= 0.0:
            raise scope_error(CALC_ID, "an empty shell has no residence time.", "Usual fillings are 5 to 15 %.")
        time = 60.0 * filling * shell / volume_flow
    if filling >= 1.0:
        raise scope_error(CALC_ID, "the material does not fit into the shell.", "Shorten the time or widen the shell.")
    if not 0.05 <= filling <= 0.15:
        ctx.warn("filling", "Rotary dryers usually work with 5 to 15 % of their volume filled.")
    mass = filling * shell * v["bulk_density"]
    return {
        "filling": filling,
        "residence_time_result": time,
        "dry_holdup": mass,
        "live_load": mass * (1.0 + v["mean_moisture"]),
        "holdup_volume": filling * shell,
        "shell_volume": shell,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rotary dryer: holdup and filling",
        version="1.0.0",
        summary=(
            "Material in a rotary dryer and the share of the shell it fills, from the residence time, or the "
            "residence time that a wanted filling gives."
        ),
        keywords=(
            "rotary dryer holdup",
            "filling degree drum",
            "percentage filled with material",
            "percent loading rotary",
            "live load rotary dryer",
            "持料量",
            "填充率",
            "转筒填充系数",
            "筒内物料量",
        ),
        inputs=(
            positive("dry_solid_flow", "Flow of dry solid.", "kg/h", "L_s"),
            positive("bulk_density", "Dry solid per volume of the loose material.", "kg/m**3", "ρ_b"),
            positive("length", "Length of the shell.", "m", "L"),
            positive("diameter", "Inside diameter of the shell.", "m", "D"),
            positive("residence_time", "Mean time in the shell. Give this or the filling.", "min", "θ", required=False),
            share("wanted_filling", "Share of the shell to be filled.", "y_h", required=False),
            Param(
                "mean_moisture",
                "Mean moisture in the shell, kg of water per kg of dry solid, for the weight.",
                unit="1",
                symbol="X_m",
                required=False,
                default=0.0,
                default_reason="dry material",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("filling", "Share of the shell that the material fills.", "1", "y_f"),
            Output("residence_time_result", "Mean time in the shell.", "min", "θ_1"),
            Output("dry_holdup", "Dry solid in the shell.", "kg", "m_s"),
            Output("live_load", "Moist material in the shell.", "kg", "m_l"),
            Output("holdup_volume", "Volume of this material.", "m**3", "V_h"),
            Output("shell_volume", "Inside volume of the shell.", "m**3", "V_D"),
        ),
        formulas=(
            "V_D = (π/4)·D²·L",
            "V_h = L_s·θ_1/(60·ρ_b), y_f = V_h/V_D",
            "m_s = V_h·ρ_b, m_l = m_s·(1 + X_m)",
        ),
        assumptions=(("The dryer runs steadily, so the holdup is the flow times the mean time."),),
        limitations=(
            ("The filling is a mean over the length; behind a dam or where the material is wet it is higher."),
            ("The volume counts the loose material at rest, not the curtain in the air."),
        ),
        sources=(ROTARY_DRYER,),
        related=(
            "mechanical/D-4204",
            "mechanical/D-4206",
            "mechanical/D-4207",
            "mechanical/D-4203",
        ),
        formula=_formula,
    )
)
