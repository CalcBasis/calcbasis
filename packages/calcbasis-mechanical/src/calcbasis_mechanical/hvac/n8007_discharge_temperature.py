"""mechanical/N-8007 — discharge temperature of a compressor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_COMPRESSOR_L19, ZERO, missing, scope_error

CALC_ID = "mechanical/N-8007"


def _formula(v, ctx):
    ratio, low, high = v["pressure_ratio"], v["evaporator_pressure"], v["condenser_pressure"]
    if (low is None) != (high is None):
        raise missing(CALC_ID, "only one pressure is given.", "Give both pressures, or the pressure ratio.")
    if low is not None:
        if high <= low:
            raise scope_error(CALC_ID, "the compressor would not raise the pressure.", "Check the two pressures.")
        if ratio is not None:
            raise scope_error(CALC_ID, "the pressures and the ratio are both given.", "Give only one of them.")
        ratio = high / low
    elif ratio is None:
        raise missing(CALC_ID, "the pressure ratio is not known.", "Give pressure_ratio, or both pressures.")
    if ratio <= 1.0:
        raise scope_error(CALC_ID, "the pressure ratio is not above 1.", "The compressor has to raise the pressure.")
    exponent = (v["specific_heat_ratio"] - 1.0) / v["specific_heat_ratio"]
    inlet = v["suction_temperature"] + ZERO
    ideal = inlet * ratio**exponent
    actual = inlet + (ideal - inlet) / v["isentropic_efficiency"]
    out = {
        "isentropic_discharge": ideal - ZERO,
        "discharge_temperature": actual - ZERO,
        "temperature_rise": actual - inlet,
        "pressure_ratio": ratio,
        "exponent": exponent,
    }
    if v["limit_temperature"] is not None:
        out["margin"] = v["limit_temperature"] - out["discharge_temperature"]
        if out["margin"] < 0.0:
            ctx.warn("over_limit", "The discharge passes the limit. Cool the compressor or split the compression.")
    if ratio > 10.0:
        ctx.warn("ratio_high", "Above a pressure ratio of about 10 a single stage runs hot. Consider two stages.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compressor discharge temperature from the pressure ratio",
        version="1.0.0",
        summary=(
            "Temperature of the vapour that leaves a compressor, from the temperature at its inlet, the pressure "
            "ratio and the ratio of specific heats, with the isentropic efficiency that raises it, and the check "
            "against the limit of the oil."
        ),
        keywords=(
            "compressor discharge temperature",
            "isentropic compression temperature",
            "pressure ratio temperature rise",
            "oil breakdown temperature",
            "hot gas temperature",
            "ammonia discharge temperature",
            "排气温度",
            "压缩机排气",
            "压缩比",
            "等熵压缩升温",
            "冷冻油高温",
            "热气温度",
        ),
        inputs=(
            Param(
                "suction_temperature",
                "Temperature of the vapour at the inlet of the compressor.",
                unit="degC",
                symbol="t_e",
                hard_min=-80.0,
                hard_max=80.0,
            ),
            Param(
                "evaporator_pressure",
                "Absolute pressure at the inlet.",
                unit="kPa",
                symbol="p_e",
                hard_min=1.0,
                hard_max=20000.0,
                required=False,
            ),
            Param(
                "condenser_pressure",
                "Absolute pressure at the outlet.",
                unit="kPa",
                symbol="p_c",
                hard_min=1.0,
                hard_max=20000.0,
                required=False,
            ),
            Param(
                "pressure_ratio",
                "Pressure ratio, if the two pressures are not given.",
                symbol="r_p",
                hard_min=1.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "specific_heat_ratio",
                "Ratio of the specific heats of the vapour, c_p/c_v.",
                symbol="γ",
                hard_min=1.01,
                hard_max=1.8,
                default=1.3,
                default_reason="usual value of a refrigerant vapour; ammonia is near 1.31, R 22 near 1.16",
            ),
            Param(
                "isentropic_efficiency",
                "Isentropic efficiency of the compressor.",
                symbol="η_s",
                hard_min=0.1,
                hard_max=1.0,
                default=1.0,
                default_reason="ideal compression",
            ),
            Param(
                "limit_temperature",
                "Temperature that the discharge must not pass, from the maker of the compressor or of the oil.",
                unit="degC",
                symbol="t_lim",
                hard_min=40.0,
                hard_max=250.0,
                required=False,
            ),
        ),
        outputs=(
            Output("isentropic_discharge", "Discharge temperature of an ideal compression.", "degC", "t_ds"),
            Output("discharge_temperature", "Discharge temperature with the isentropic efficiency.", "degC", "t_d"),
            Output("temperature_rise", "Rise over the inlet.", "delta_degC", "Δt_d"),
            Output("pressure_ratio", "Pressure ratio.", "1", "r_p"),
            Output("exponent", "Exponent (γ − 1)/γ.", "1", "n_e"),
            Output("margin", "Room left to the limit.", "delta_degC", "Δt_m"),
        ),
        formulas=(
            "r_p = p_c/p_e",
            "n_e = (γ − 1)/γ",
            "T_ds = T_e·r_p^n_e, with T in kelvin",
            "T_d = T_e + (T_ds − T_e)/η_s",
            "Δt_d = t_d − t_e",
            "Δt_m = t_lim − t_d",
        ),
        assumptions=(
            "The vapour behaves as a perfect gas with a constant ratio of specific heats.",
            "The ideal compression keeps the entropy.",
            (
                "With the isentropic efficiency the whole lost work stays in the vapour, so the compressor gives off "
                "no heat."
            ),
        ),
        limitations=(
            (
                "A refrigerant vapour is not a perfect gas. The result shows the trend and is a few kelvin off; read "
                "the discharge state from the property program when it matters."
            ),
            (
                "The ratio of specific heats changes with temperature and pressure and decides the result. Ammonia "
                "has the highest of the usual refrigerants and the hottest discharge."
            ),
            "A compressor that is cooled outside, by water or by injected liquid, discharges cooler than this.",
            "The limit is not in the calculation: give limit_temperature to be warned.",
            "For the work and the capacity use mechanical/N-8001.",
        ),
        sources=(NPTEL_COMPRESSOR_L19,),
        related=(
            "mechanical/N-8001",
            "mechanical/N-8004",
            "mechanical/N-8006",
        ),
        formula=_formula,
    )
)
