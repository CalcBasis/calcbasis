"""mechanical/N-4112 — smoke below a hot layer of air."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NISTIR_5516, scope_error
from ._smoke import AMBIENT, CONVECTIVE, FIRE

CALC_ID = "mechanical/N-4112"


def _formula(v, ctx):
    convective, ambient, heat = (
        v["convective_fraction"] * v["heat_release"],
        v["ambient_temperature"],
        v["specific_heat"],
    )
    excess, edge = v["layer_temperature"] - ambient, v["layer_height"]
    if excess <= 0.0:
        raise scope_error(
            CALC_ID,
            "the air under the roof is not warmer than the air below.",
            "Without a hot layer the smoke reaches the ceiling.",
        )
    share = 1.0 / (heat * excess) - 0.0018  # of the convective heat, kg/s per kW
    equal = (share * convective ** (2 / 3) / 0.071) ** 0.6
    mass = 0.071 * convective ** (1 / 3) * edge ** (5 / 3) + 0.0018 * convective
    if equal < edge * (1.0 - 1e-9):
        ctx.warn(
            "smoke_stops",
            "The plume is cooler than the hot air: the smoke spreads below it and does not reach "
            "detectors at the ceiling.",
        )
    if edge <= 0.166 * convective**0.4:
        ctx.warn("flames_in_layer", "The flames reach the hot air, where the plume equation does not hold.")
    out = {
        "equal_height": equal,
        "plume_temperature": ambient + convective / (mass * heat),
        "fire_to_break_through": (0.071 * edge ** (5 / 3) / share) ** 1.5 / v["convective_fraction"],
    }
    if v["beam_height"] is not None:
        out["beam_spacing"] = v["beam_height"] / 4.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Smoke that stops below a hot layer of air under an atrium roof (NISTIR 5516)",
        version="1.0.0",
        summary=(
            "Height at which the plume of a fire has cooled to the temperature of the hot air under a sunlit "
            "atrium roof. Where it is lower than that air, smoke and detectors at the ceiling do not meet; with "
            "the fire that would break through and the distance of beam detectors."
        ),
        keywords=(
            "smoke stratification",
            "pre-stratification",
            "hot air layer atrium roof",
            "beam smoke detector spacing",
            "ceiling smoke detector atrium",
            "maximum plume rise",
            "烟气分层",
            "中庭热障效应",
            "热空气层",
            "线型光束感烟探测器间距",
            "烟气上升最大高度",
        ),
        inputs=(
            FIRE,
            Param(
                "layer_temperature",
                "Temperature of the hot air under the roof; often above 50 °C in the sun.",
                unit="degC",
                symbol="t_h",
                hard_min=-20.0,
                hard_max=150.0,
            ),
            Param(
                "layer_height",
                "Height of the lower edge of the hot air above the fuel.",
                unit="m",
                symbol="z_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            CONVECTIVE,
            AMBIENT,
            Param(
                "specific_heat",
                "Specific heat of the smoke.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.9,
                hard_max=1.3,
                default=1.0,
                default_reason="value of the report",
            ),
            Param(
                "beam_height",
                "Height of the light beams of the smoke detectors above the floor.",
                unit="m",
                symbol="H_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("equal_height", "Height at which the plume is as warm as the hot air.", "m", "z_e"),
            Output("plume_temperature", "Mean temperature of the plume at the edge of the hot air.", "degC", "t_p"),
            Output(
                "fire_to_break_through",
                "Heat release rate at which the plume reaches the edge as warm as the hot air.",
                "kW",
                "Q_b",
            ),
            Output("beam_spacing", "Distance between the light beams.", "m", "x_b"),
        ),
        formulas=(
            "Q_c = χ_c·Q",
            "t_p = t_0 + Q_c/(M_h·c_p), M_h = 0.071·Q_c^(1/3)·z_h^(5/3) + 0.0018·Q_c",
            "z_e = [(1/(c_p·(t_h − t_0)) − 0.0018)·Q_c^(2/3)/0.071]^(3/5)",
            "Q_b = {0.071·z_h^(5/3)/[1/(c_p·(t_h − t_0)) − 0.0018]}^(3/2)/χ_c",
            "x_b = H_b/4",
        ),
        assumptions=(
            "The air below the hot layer has one temperature; the hot layer begins at a sharp edge.",
            "The plume rises freely above the flames. Its mean temperature decides, as in the report.",
        ),
        limitations=(
            "The momentum of the plume, which carries some smoke further up, is left out.",
            (
                "For air that grows warmer evenly with height the report points to another equation of NFPA 92B, "
                "which it does not print."
            ),
            "The light beams must stay well below the hot air.",
            (
                "The report gives the equations of NFPA 92B of 1991. The current NFPA 92 has to be bought and was not "
                "compared."
            ),
        ),
        sources=(NISTIR_5516,),
        related=(
            "mechanical/N-4007",
            "mechanical/N-4111",
            "mechanical/N-4110",
        ),
        formula=_formula,
    )
)
