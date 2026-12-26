"""mechanical/N-8002 — Carnot coefficient of performance."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_COMPRESSOR, ZERO, own, scope_error

CALC_ID = "mechanical/N-8002"


def _carnot(low: float, high: float, mode: str) -> float:
    return ((low if mode == "cooling" else high) + ZERO) / (high - low)


def _formula(v, ctx):
    low, high, mode = v["low_temperature"], v["high_temperature"], v["mode"]
    if high <= low:
        raise scope_error(CALC_ID, "heat would flow by itself.", "high_temperature must exceed low_temperature.")
    ideal = _carnot(low, high, mode)
    out = {"carnot_cop": ideal, "lift": high - low, "least_power_share": 1.0 / ideal}
    if v["cop"] is not None:
        if v["cop"] > ideal * (1.0 + 1e-9):
            raise scope_error(
                CALC_ID,
                f"no machine reaches more than {ideal:.3g} between these temperatures.",
                "Use the temperatures of the refrigerant or of the fluids for which the coefficient was measured.",
            )
        out["second_law_efficiency"] = v["cop"] / ideal
    new = v["new_low_temperature"], v["new_high_temperature"]
    if new != (None, None):
        cold, warm = low if new[0] is None else new[0], high if new[1] is None else new[1]
        if warm <= cold:
            raise scope_error(CALC_ID, "the other point has no lift.", "Check the temperatures of the other point.")
        out["new_carnot_cop"] = _carnot(cold, warm, mode)
        if v["cop"] is not None:
            out["new_cop"] = out["second_law_efficiency"] * out["new_carnot_cop"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name=("Carnot coefficient of performance and second-law efficiency of refrigeration machines and heat pumps"),
        version="1.0.0",
        summary=(
            "Highest coefficient of performance between two temperatures, the share of it that a real "
            "refrigeration machine or heat pump reaches, and an estimate for other temperatures with the same "
            "share."
        ),
        keywords=(
            "Carnot COP",
            "second law efficiency",
            "exergetic efficiency",
            "reversed Carnot cycle",
            "heat pump COP temperature",
            "ideal coefficient of performance",
            "卡诺性能系数",
            "逆卡诺循环",
            "热力完善度",
            "卡诺效率",
            "理论最大COP",
        ),
        inputs=(
            Param(
                "mode",
                "cooling: the useful heat is taken up at the low temperature. heating: it is given off at the high temperature.",
                kind="choice",
                choices=("cooling", "heating"),
                default="cooling",
                default_reason="refrigeration machine",
            ),
            Param(
                "low_temperature",
                "Temperature at which the machine takes up heat.",
                unit="degC",
                symbol="t_L",
                hard_min=-200.0,
                hard_max=150.0,
            ),
            Param(
                "high_temperature",
                "Temperature at which it gives off heat.",
                unit="degC",
                symbol="t_H",
                hard_min=-150.0,
                hard_max=300.0,
            ),
            Param(
                "cop",
                "Coefficient of performance of the real machine in this mode.",
                symbol="COP",
                hard_min=0.1,
                hard_max=30.0,
                required=False,
            ),
            Param(
                "new_low_temperature",
                "Low temperature of another point.",
                unit="degC",
                symbol="t_L2",
                hard_min=-200.0,
                hard_max=150.0,
                required=False,
            ),
            Param(
                "new_high_temperature",
                "High temperature of another point.",
                unit="degC",
                symbol="t_H2",
                hard_min=-150.0,
                hard_max=300.0,
                required=False,
            ),
        ),
        outputs=(
            Output("carnot_cop", "Carnot coefficient of performance in this mode.", "1", "COP_C"),
            Output("lift", "Temperature lift.", "delta_degC", "Δt_L"),
            Output("second_law_efficiency", "Share of the Carnot value that the machine reaches.", "1", "η_II"),
            Output("least_power_share", "Least power per useful heat.", "1", "w_min"),
            Output("new_carnot_cop", "Carnot coefficient of performance at the other point.", "1", "COP_C2"),
            Output("new_cop", "Estimated coefficient of performance at the other point.", "1", "COP_2"),
        ),
        formulas=(
            "Δt_L = t_H − t_L, T = t + 273.15",
            "COP_C = T_L/Δt_L (cooling), T_H/Δt_L (heating)",
            "η_II = COP/COP_C",
            "w_min = 1/COP_C",
            "COP_C2 = T_L2/(t_H2 − t_L2) (cooling), T_H2/(t_H2 − t_L2) (heating)",
            "COP_2 = η_II·COP_C2",
        ),
        assumptions=(
            "The two heat flows are at constant temperatures.",
            "For the estimate the share η_II stays the same.",
        ),
        limitations=(
            (
                "With evaporating and condensing temperatures the value is for the refrigerant cycle. With room and "
                "outdoor air temperatures it is higher or lower and cannot be compared."
            ),
            "The share changes with the lift and the load. The estimate is good for small changes only.",
        ),
        sources=(
            NPTEL_COMPRESSOR,
            own("Carnot cycle", "Energy balance and equal entropy flows at both temperatures: Q_H/T_H = Q_L/T_L."),
        ),
        related=(
            "mechanical/N-8001",
            "mechanical/N-8205",
        ),
        formula=_formula,
    )
)
