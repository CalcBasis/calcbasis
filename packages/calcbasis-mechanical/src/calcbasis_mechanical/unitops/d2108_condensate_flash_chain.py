"""mechanical/D-2108 — vapour from condensate that is flashed from effect to effect."""

from __future__ import annotations

from itertools import pairwise

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, IF97, WATER_HEAT, latent_heat, positive

CALC_ID = "mechanical/D-2108"


def _formula(v, ctx):
    levels = [v["condensate_temperature"], v["flash_temperature_1"]]
    for i in (2, 3, 4):
        t = v[f"flash_temperature_{i}"]
        if t is not None and v[f"flash_temperature_{i - 1}"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: flash_temperature_{i} is given without flash_temperature_{i - 1}.",
                hint="Fill the stages without a gap.",
            )
        if t is not None:
            levels.append(t)
    if any(b >= a for a, b in pairwise(levels)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: each flash temperature must be lower than the one before.",
            hint="Condensate only flashes when it reaches a lower pressure.",
        )
    flow, out = v["condensate_flow"], {}
    vapor = 0.0
    for i, (a, b) in enumerate(pairwise(levels), 1):
        made = flow * WATER_HEAT * (a - b) / latent_heat(b)
        vapor += made
        flow = flow - made + (v["added_condensate"] if i < len(levels) - 1 else 0.0)
        out[f"flash_vapor_{i}"] = made
    last = levels[-1]
    whole = v["condensate_flow"] + v["added_condensate"] * (len(levels) - 2)
    direct = v["condensate_flow"] * WATER_HEAT * (levels[0] - last) / latent_heat(last)
    direct += sum(v["added_condensate"] * WATER_HEAT * (t - last) / latent_heat(last) for t in levels[1:-1])
    return {
        **out,
        "total_vapor": vapor,
        "vapor_share": vapor / whole,
        "remaining_condensate": flow,
        "direct_flash_vapor": direct,
        "stages": len(levels) - 1,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flash vapour from condensate in several stages",
        version="1.0.0",
        summary=(
            "Vapour that condensate gives off when it is led from effect to effect of an evaporator, or through a "
            "chain of flash tanks, with the condensate that joins on the way and the vapour of a single flash for "
            "comparison."
        ),
        keywords=(
            "condensate flash",
            "flash steam recovery",
            "condensate cascade",
            "multiple effect evaporator condensate",
            "flash tank chain",
            "冷凝水闪蒸",
            "逐级闪蒸",
            "闪蒸汽回收",
            "多效蒸发 冷凝水",
            "热量回收",
        ),
        inputs=(
            positive("condensate_flow", "Condensate that enters the first flash tank.", "kg/h", "m_0"),
            Param(
                "condensate_temperature",
                "Its temperature, the condensing temperature of the steam.",
                unit="degC",
                symbol="t_0",
                hard_min=0.0,
                hard_max=250.0,
            ),
            Param(
                "flash_temperature_1",
                "Boiling temperature of water at the pressure of flash tank 1.",
                unit="degC",
                symbol="t_1",
                required=True,
                hard_min=0.0,
                hard_max=250.0,
            ),
            Param(
                "flash_temperature_2",
                "Boiling temperature of water at the pressure of flash tank 2.",
                unit="degC",
                symbol="t_2",
                required=False,
                hard_min=0.0,
                hard_max=250.0,
            ),
            Param(
                "flash_temperature_3",
                "Boiling temperature of water at the pressure of flash tank 3.",
                unit="degC",
                symbol="t_3",
                required=False,
                hard_min=0.0,
                hard_max=250.0,
            ),
            Param(
                "flash_temperature_4",
                "Boiling temperature of water at the pressure of flash tank 4.",
                unit="degC",
                symbol="t_4",
                required=False,
                hard_min=0.0,
                hard_max=250.0,
            ),
            Param(
                "added_condensate",
                "Condensate that joins behind each tank but the last, at the temperature of that tank.",
                unit="kg/h",
                symbol="m_a",
                required=False,
                default=0.0,
                default_reason="no other condensate joins",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("total_vapor", "Flash vapour of all stages.", "kg/h", "V_t"),
            Output("flash_vapor_1", "Flash vapour of stage 1.", "kg/h", "V_1"),
            Output("flash_vapor_2", "Flash vapour of stage 2.", "kg/h", "V_2"),
            Output("flash_vapor_3", "Flash vapour of stage 3.", "kg/h", "V_3"),
            Output("flash_vapor_4", "Flash vapour of stage 4.", "kg/h", "V_4"),
            Output("vapor_share", "Flash vapour over all condensate.", "1", "y_v"),
            Output("remaining_condensate", "Condensate that leaves the last tank.", "kg/h", "m_e"),
            Output(
                "direct_flash_vapor",
                "Vapour if all condensate were flashed to the last temperature at once.",
                "kg/h",
                "V_d",
            ),
            Output("stages", "Number of flash stages.", "1", "N"),
        ),
        formulas=(
            "V_i = m_{i−1}·4.186·(t_{i−1} − t_i)/r(t_i)",
            "m_i = m_{i−1} − V_i + m_a (without m_a in the last stage), m_e = m_N",
            "V_t = V_1 + … + V_N, y_v = V_t/[m_0 + (N − 1)·m_a]",
            "V_d = [m_0·(t_0 − t_N) + m_a·Σ(t_i − t_N)]·4.186/r(t_N), i = 1 … N − 1",
        ),
        assumptions=(
            ("The condensate is pure water and reaches equilibrium in each tank."),
            ("Liquid water carries 4.186 kJ/(kg·K). The change with the temperature is neglected."),
            ("No heat is lost to the surroundings."),
        ),
        limitations=(
            ("Above 150 °C the specific heat of water is noticeably greater, so the real vapour is a little more."),
            ("Vapour of the first tanks is worth more than that of the last: it is used in more effects."),
        ),
        sources=(
            BALANCE,
            IF97,
        ),
        related=(
            "mechanical/D-2201",
            "mechanical/D-2101",
            "mechanical/D-2106",
        ),
        formula=_formula,
    )
)
