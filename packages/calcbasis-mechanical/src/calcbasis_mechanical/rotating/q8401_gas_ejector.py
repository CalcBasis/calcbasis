"""mechanical/Q-8401 — steam or gas ejector in one dimension."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import EJECTOR, KELVIN, R_GAS, bisect, scope_error

CALC_ID = "mechanical/Q-8401"


def _formula(v, ctx):
    if (v["discharge_pressure"] is None) == (v["entrainment"] is None):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: give either discharge_pressure or entrainment.", hint="Leave one of them out."
        )
    p1, p2 = v["motive_pressure"], v["suction_pressure"]
    pm = v["mixing_ratio"] * p2
    k1, k2 = v["motive_heat_ratio"], v["suction_heat_ratio"]
    r1, r2 = 1000.0 * R_GAS / v["motive_molar_mass"], 1000.0 * R_GAS / v["suction_molar_mass"]
    c1, c2 = r1 * k1 / (k1 - 1.0), r2 * k2 / (k2 - 1.0)
    t1, t2 = v["motive_temperature"] + KELVIN, v["suction_temperature"] + KELVIN
    if pm / p1 >= (2.0 / (k1 + 1.0)) ** (k1 / (k1 - 1.0)):
        raise scope_error(
            CALC_ID, "the jet is not supersonic.", "Use mechanical/Q-8404 for a blower jet or raise the pressure."
        )
    if v["mixing_ratio"] < (2.0 / (k2 + 1.0)) ** (k2 / (k2 - 1.0)):
        raise scope_error(CALC_ID, "the suction gas would pass the speed of sound.", "Raise mixing_ratio.")
    jet = math.sqrt(2.0 * v["nozzle_efficiency"] * c1 * t1 * (1.0 - (pm / p1) ** (1.0 - 1.0 / k1)))
    drawn = math.sqrt(2.0 * c2 * t2 * max(0.0, 1.0 - v["mixing_ratio"] ** (1.0 - 1.0 / k2)))
    cold = t1 - jet**2 / (2.0 * c1)

    def mixed(w: float) -> dict:
        """State after mixing, shock and diffuser for an entrainment ratio."""
        heat, gas = (c1 + w * c2) / (1.0 + w), (r1 + w * r2) / (1.0 + w)
        k = heat / (heat - gas)
        total = (c1 * t1 + w * c2 * t2) / (c1 + w * c2)
        speed = v["mixing_efficiency"] * (jet + w * drawn) / (1.0 + w)
        t3 = total - speed**2 / (2.0 * heat)
        square = speed**2 / (k * gas * t3)
        p4, after = pm, square
        if square > 1.0:
            p4 = pm * (1.0 + 2.0 * k / (k + 1.0) * (square - 1.0))
            after = (2.0 + (k - 1.0) * square) / (2.0 * k * square - (k - 1.0))
        end = p4 * (1.0 + v["diffuser_efficiency"] * (k - 1.0) / 2.0 * after) ** (k / (k - 1.0))
        return {
            "speed": speed,
            "mach": square,
            "p4": p4,
            "after": after,
            "end": end,
            "total": total,
            "volume": gas * t3,
        }

    w = v["entrainment"]
    if w is None:
        goal = v["discharge_pressure"]
        if goal <= p2:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the discharge pressure is not above the suction pressure.",
                hint="Check both.",
            )
        if not mixed(100.0)["end"] < goal < mixed(1e-6)["end"]:
            raise scope_error(
                CALC_ID,
                "no entrainment ratio from 0 to 100 gives this discharge pressure.",
                "Use more stages or motive pressure.",
            )
        w = bisect(lambda x: goal - mixed(x)["end"], 1e-6, 100.0)
    s = mixed(w)
    flow = v["motive_flow"] / 3600.0
    critical = math.sqrt(k1 / (r1 * t1)) * (2.0 / (k1 + 1.0)) ** ((k1 + 1.0) / (2.0 * (k1 - 1.0)))

    def bore(area: float) -> float:
        return 1000.0 * math.sqrt(4.0 * area / math.pi)

    if s["mach"] <= 1.0:
        ctx.warn(
            "subsonic_mixture",
            "The mixture is slower than sound: there is no shock, and the ejector reacts to its outlet.",
        )
    if s["end"] <= p2:
        ctx.warn("no_compression", "The mixture does not come back to the suction pressure.")
    return {
        "entrainment_ratio": w,
        "suction_flow": w * v["motive_flow"],
        "reached_pressure": s["end"],
        "compression_ratio": s["end"] / p2,
        "jet_velocity": jet,
        "jet_mach": jet / math.sqrt(k1 * r1 * cold),
        "mixed_velocity": s["speed"],
        "mixed_mach": math.sqrt(s["mach"]),
        "mach_after_shock": math.sqrt(s["after"]),
        "shock_pressure": s["p4"],
        "throat_diameter": bore(flow / (1000.0 * p1 * critical)),
        "nozzle_exit_diameter": bore(flow * r1 * cold / (1000.0 * pm * jet)),
        "mixing_diameter": bore(flow * (1.0 + w) * s["volume"] / (1000.0 * pm * s["speed"])),
        "discharge_temperature": s["total"] - KELVIN,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Steam or gas ejector in one dimension",
        version="1.0.0",
        summary="Suction flow that a supersonic jet of steam or gas draws against a discharge pressure, or the discharge pressure for a given suction flow, with the nozzle throat, the Mach numbers before and after the shock and the size of the mixing tube.",
        keywords=(
            "steam ejector",
            "gas ejector",
            "entrainment ratio",
            "vacuum ejector",
            "supersonic nozzle",
            "normal shock",
            "蒸汽喷射器",
            "气体喷射器",
            "引射系数",
            "喷射真空泵",
            "拉伐尔喷嘴",
            "正激波",
        ),
        inputs=(
            Param(
                "motive_flow",
                "Mass flow of the motive gas.",
                unit="kg/hour",
                symbol="m_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "motive_pressure",
                "Its pressure before the nozzle, absolute.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "motive_temperature",
                "Its temperature before the nozzle.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param("motive_heat_ratio", "Its ratio of specific heats.", symbol="k_1", hard_min=1.05, hard_max=1.7),
            Param("motive_molar_mass", "Its molar mass.", unit="g/mol", symbol="M_1", hard_min=2.0, hard_max=300.0),
            Param(
                "suction_pressure",
                "Pressure of the suction gas, absolute.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_temperature",
                "Temperature of the suction gas.",
                unit="degC",
                symbol="t_2",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param("suction_heat_ratio", "Its ratio of specific heats.", symbol="k_2", hard_min=1.05, hard_max=1.7),
            Param("suction_molar_mass", "Its molar mass.", unit="g/mol", symbol="M_2", hard_min=2.0, hard_max=300.0),
            Param(
                "discharge_pressure",
                "Pressure to reach, absolute. Give this or entrainment.",
                unit="kPa",
                symbol="p_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "entrainment",
                "Suction flow over motive flow. Give this or discharge_pressure.",
                symbol="ω",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "mixing_ratio",
                "Pressure of the mixing over the suction pressure.",
                symbol="r_m",
                required=False,
                default=1.0,
                default_reason="suction gas enters slowly",
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param(
                "nozzle_efficiency", "Isentropic efficiency of the nozzle.", symbol="η_n", hard_min=0.5, hard_max=1.0
            ),
            Param(
                "mixing_efficiency",
                "Velocity after the mixing over that without friction.",
                symbol="η_m",
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param(
                "diffuser_efficiency",
                "Isentropic efficiency of the diffuser.",
                symbol="η_d",
                hard_min=0.3,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("entrainment_ratio", "Suction flow over motive flow.", "1", "ω_o"),
            Output("suction_flow", "Suction flow.", "kg/hour", "m_2"),
            Output("reached_pressure", "Discharge pressure, absolute.", "kPa", "p_o"),
            Output("compression_ratio", "Discharge over suction pressure.", "1", "r_c"),
            Output("jet_velocity", "Velocity of the jet at the end of the nozzle.", "m/s", "v_1"),
            Output("jet_mach", "Mach number there.", "1", "Ma_1"),
            Output("mixed_velocity", "Velocity after the mixing.", "m/s", "v_3"),
            Output("mixed_mach", "Mach number after the mixing.", "1", "Ma_3"),
            Output("mach_after_shock", "Mach number after the shock.", "1", "Ma_4"),
            Output("shock_pressure", "Pressure after the shock, absolute.", "kPa", "p_4"),
            Output("throat_diameter", "Throat of the nozzle.", "mm", "d_t"),
            Output("nozzle_exit_diameter", "End of the nozzle.", "mm", "d_1"),
            Output("mixing_diameter", "Mixing tube.", "mm", "d_3"),
            Output("discharge_temperature", "Temperature of the mixture at rest.", "degC", "t_o"),
        ),
        formulas=(
            "v_1 = √{2·η_n·c_p1·T_1·[1 − (p_m/p_1)^((k_1−1)/k_1)]}, p_m = r_m·p_2",
            "v_3 = η_m·(v_1 + ω·v_2)/(1 + ω)",
            "T_o = (c_p1·T_1 + ω·c_p2·T_2)/(c_p1 + ω·c_p2), T_3 = T_o − v_3²/(2·c_p)",
            "p_4/p_m = 1 + 2·k/(k + 1)·(Ma_3² − 1), Ma_4² = [2 + (k − 1)·Ma_3²]/[2·k·Ma_3² − (k − 1)]",
            "p_o = p_4·[1 + η_d·(k − 1)/2·Ma_4²]^(k/(k−1))",
        ),
        assumptions=(
            "Both gases are ideal with constant specific heats.",
            "They mix at constant pressure and are fully mixed before the shock.",
            "The shock stands in the mixing tube and nothing is lost to the outside.",
        ),
        limitations=(
            "Steam that expands from saturation gets wet, which the ideal gas leaves out: use superheated steam or a chart of the maker for a purchase.",
            "The best nozzle position, the length of the mixing tube and the behaviour away from the design point are not covered.",
            "The three efficiencies decide the result and must come from tests of like ejectors.",
        ),
        sources=(EJECTOR,),
        related=(
            "mechanical/Q-8404",
            "mechanical/D-2303",
            "mechanical/F-9505",
        ),
        formula=_formula,
    )
)
