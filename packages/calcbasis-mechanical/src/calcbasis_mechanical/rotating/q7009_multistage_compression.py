"""mechanical/Q-7009 — stages and interstage pressures of an intercooled compressor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import HEAT_RATIO, IDEAL_GAS, KELVIN, R_GAS, isentropic_exponent, one_of, ordered, scope_error

CALC_ID = "mechanical/Q-7009"


def _split(v, stages: int, exponent: float):
    """Discharge temperature in K and the pressure ratios of the first and the later stages at least work."""
    t1, tc = v["suction_temperature"] + KELVIN, v["intercooled_temperature"] + KELVIN
    total = v["discharge_pressure"] / v["suction_pressure"] / (1.0 - v["cooler_loss"]) ** (stages - 1)
    t2 = (total**exponent * t1 * tc ** (stages - 1)) ** (1.0 / stages)
    return t2, (t2 / t1) ** (1.0 / exponent), (t2 / tc) ** (1.0 / exponent)


def _formula(v, ctx):
    ordered(CALC_ID, v["suction_pressure"], v["discharge_pressure"])
    kappa = isentropic_exponent(v["heat_capacity_ratio"])
    exponent = kappa / v["polytropic_efficiency"]
    if exponent < 1e-6:
        raise scope_error(CALC_ID, "heat_capacity_ratio is too close to 1.", "Gases have about 1.05 to 1.67.")
    if one_of(CALC_ID, v, ("stages", "temperature_limit")) == "stages":
        n = int(v["stages"])
    else:
        limit = v["temperature_limit"] + KELVIN
        n = next((i for i in range(1, 13) if _split(v, i, exponent)[0] <= limit), None)
        if n is None:
            raise scope_error(
                CALC_ID, "not even 12 stages keep this temperature.", "Raise the limit or cool the gas further."
            )
    t2, first, later = _split(v, n, exponent)
    if first <= 1.0 or (n > 1 and later <= 1.0):
        raise scope_error(
            CALC_ID,
            "at least work one of the stages would not compress at all.",
            "The temperatures before the stages differ too much for this pressure ratio; use fewer stages.",
        )
    t1, tc = v["suction_temperature"] + KELVIN, v["intercooled_temperature"] + KELVIN
    heat = R_GAS / v["molar_mass"] / kappa
    work = heat * (t2 - t1 + (n - 1) * (t2 - tc))
    single = heat * t1 * ((v["discharge_pressure"] / v["suction_pressure"]) ** exponent - 1.0)
    out = {
        "stage_count": float(n),
        "first_stage_ratio": first,
        "discharge_temperature": t2 - KELVIN,
        "work": work,
        "single_stage_work": single,
        "saving": 1.0 - work / single,
        "cooler_heat": (n - 1) * heat * (t2 - tc),
    }
    if n > 1:
        out.update(later_stage_ratio=later, first_interstage_pressure=v["suction_pressure"] * first)
    if work > single * (1.0 + 1e-9):
        ctx.warn("no_saving", "With these cooler losses several stages need more work than one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stages and interstage pressures of an intercooled compressor",
        version="1.0.1",
        summary="Pressure ratio of each stage for the least total work with intercooling back to a given temperature, also when that differs from the suction temperature and the coolers lose pressure, the stages needed for a discharge temperature limit, and the work saved.",
        keywords=(
            "multistage compression",
            "interstage pressure",
            "intercooling",
            "optimum pressure ratio per stage",
            "number of compressor stages",
            "多级压缩",
            "级间压力",
            "中间冷却",
            "最佳压比",
            "压缩级数",
        ),
        inputs=(
            Param(
                "suction_pressure",
                "Suction pressure, absolute.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Discharge pressure, absolute.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_temperature",
                "Temperature at the suction.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "intercooled_temperature",
                "Temperature of the gas after each intercooler.",
                unit="degC",
                symbol="t_c",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "molar_mass",
                "Molar mass of the gas (28.96 for air).",
                unit="g/mol",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            HEAT_RATIO,
            Param(
                "polytropic_efficiency",
                "Polytropic efficiency of the stages.",
                symbol="η_p",
                required=False,
                default=1.0,
                default_reason="ideal stages; give the real value for temperature and work",
                hard_min=0.1,
                hard_max=1.0,
            ),
            Param(
                "stages",
                "Number of stages. Give this or the temperature limit.",
                symbol="n",
                required=False,
                hard_min=1.0,
                whole=True,
                hard_max=12.0,
            ),
            Param(
                "temperature_limit",
                "Highest discharge temperature allowed.",
                unit="degC",
                symbol="t_max",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "cooler_loss",
                "Pressure lost in each intercooler with its pipes, as a share of the pressure before it.",
                symbol="y_c",
                required=False,
                default=0.0,
                default_reason="no loss",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("stage_count", "Number of stages.", "1", "n_s"),
            Output("first_stage_ratio", "Pressure ratio of the first stage.", "1", "r_1"),
            Output("later_stage_ratio", "Pressure ratio of each later stage.", "1", "r_i"),
            Output("first_interstage_pressure", "Pressure after the first stage, absolute.", "kPa", "p_i"),
            Output("discharge_temperature", "Discharge temperature of every stage.", "degC", "t_2"),
            Output("work", "Work of all stages.", "kJ/kg", "w"),
            Output("single_stage_work", "Work in one stage without cooling.", "kJ/kg", "w_1"),
            Output("saving", "Share of the work saved.", "1", "y_w"),
            Output("cooler_heat", "Heat taken out by all intercoolers.", "kJ/kg", "q_c"),
        ),
        formulas=(
            "m = (k − 1)/(k·η_p), r_1·r_i^(n − 1) = (p_2/p_1)/(1 − y_c)^(n − 1)",
            "least work: T_1·r_1^m = T_c·r_i^m = T_2",
            "w = [k/(k − 1)]·R·[T_2 − T_1 + (n − 1)·(T_2 − T_c)]",
            "w_1 = [k/(k − 1)]·R·T_1·[(p_2/p_1)^m − 1], y_w = 1 − w/w_1",
            "q_c = (n − 1)·[k/(k − 1)]·R·(T_2 − T_c), p_i = p_1·r_1",
        ),
        assumptions=(
            "All stages have the same efficiency, and the gas is ideal.",
            "No gas is lost and no water condenses between the stages.",
        ),
        limitations=(
            "Real machines depart from the least work split to balance rod loads or impeller diameters. The minimum is flat, so that costs little.",
            "The water that condenses in the coolers of humid gas is not taken off the mass.",
        ),
        sources=(IDEAL_GAS,),
        related=(
            "mechanical/Q-7001",
            "mechanical/F-9304",
            "mechanical/Q-8002",
        ),
        formula=_formula,
    )
)
