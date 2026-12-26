"""mechanical/U-5004 — several steady states of a stirred tank."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import LECTURE_STEADY_STATES, ZERO, missing, nonnegative, positive, scope_error, temperature
from ._thermal import HOT_KINETICS, CooledTank, HotRate

CALC_ID = "mechanical/U-5004"


def _formula(v, ctx):
    rate = HotRate(CALC_ID, v)
    if (v["area"] > 0.0) != (v["heat_transfer"] > 0.0) or (v["area"] > 0.0 and v["coolant_temperature"] is None):
        raise missing(
            CALC_ID, "cooling needs three inputs.", "Give heat_transfer, area and coolant_temperature, or none of them."
        )
    t0 = v["feed_temperature"] + ZERO
    ratio = 3.6 * v["heat_transfer"] * v["area"] / (v["flow"] * v["density"] * v["specific_heat"])
    coolant = t0 if ratio == 0.0 else v["coolant_temperature"] + ZERO
    tank = CooledTank(rate, 60.0 * v["volume"] / v["flow"], ratio, coolant)
    states = tank.states(t0)
    if not 1 <= len(states) <= 3:
        raise scope_error(CALC_ID, "the steady states could not be separated.", "Check the data.")
    out = {"steady_states": len(states), "cooling_ratio": ratio}
    for i, (x, t, stable) in enumerate(states, 1):
        out[f"temperature_{i}"] = t - ZERO
        out[f"conversion_{i}"] = x
        out[f"stable_{i}"] = 1.0 if stable else 0.0
    turns = tank.turning_points()
    if turns is not None:
        out["ignition_feed"], out["extinction_feed"] = turns[0] - ZERO, turns[1] - ZERO
    if len(states) > 1:
        ctx.warn("several_steady_states", "The start-up decides whether the tank runs cold or hot.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Multiple steady states, ignition and extinction of a stirred tank reactor",
        version="1.0.0",
        summary=(
            "All steady states of a cooled or adiabatic stirred tank with their conversion, temperature and "
            "stability, and the feed temperatures at which the reaction ignites and goes out."
        ),
        keywords=(
            "multiple steady states",
            "ignition temperature CSTR",
            "extinction temperature",
            "heat generation curve",
            "heat removal line",
            "reactor stability",
            "多重定态",
            "多稳态",
            "着火温度",
            "熄火温度",
            "热稳定性",
            "放热曲线与移热线",
        ),
        inputs=(
            *HOT_KINETICS,
            positive("flow", "Volume flow of the feed.", "m**3/h", "q"),
            temperature("feed_temperature", "Temperature of the feed.", "t_0"),
            positive("volume", "Volume of the mixture.", "m**3", "V"),
            nonnegative(
                "heat_transfer",
                "Overall heat transfer coefficient.",
                "W/(m**2*K)",
                "U",
                required=False,
                default=0.0,
                default_reason="adiabatic",
            ),
            nonnegative(
                "area", "Heat transfer area.", "m**2", "A_h", required=False, default=0.0, default_reason="adiabatic"
            ),
            temperature(
                "coolant_temperature", "Temperature of the coolant; needed with an area.", "t_c", required=False
            ),
        ),
        outputs=(
            Output("steady_states", "Number of steady states.", "1", "N_s"),
            Output("temperature_1", "Temperature of the coldest steady state.", "degC", "t_1"),
            Output("conversion_1", "Conversion in the coldest steady state.", "1", "X_1"),
            Output(
                "stable_1", "1 if the coldest steady state meets the slope condition, 0 if it is unstable.", "1", "b_1"
            ),
            Output("temperature_2", "Temperature of the second steady state.", "degC", "t_2"),
            Output("conversion_2", "Conversion in the second steady state.", "1", "X_2"),
            Output(
                "stable_2", "1 if the second steady state meets the slope condition, 0 if it is unstable.", "1", "b_2"
            ),
            Output("temperature_3", "Temperature of the third steady state.", "degC", "t_3"),
            Output("conversion_3", "Conversion in the third steady state.", "1", "X_3"),
            Output(
                "stable_3", "1 if the third steady state meets the slope condition, 0 if it is unstable.", "1", "b_3"
            ),
            Output("ignition_feed", "Feed temperature above which only the hot state is left.", "degC", "t_z"),
            Output("extinction_feed", "Feed temperature below which only the cold state is left.", "degC", "t_x"),
            Output("cooling_ratio", "Heat transfer per kelvin over the heat capacity flow of the feed.", "1", "κ"),
        ),
        formulas=(
            "s = s_R·exp[(E_a/R)·(1/T_R − 1/T)], s_R = k·C_A0^(n−1) = r_0/C_A0",
            "g = (1 − X)^n, Δt_ad = 1000·(−ΔH)·C_A0/(ρ·c_p)",
            "X = s(T)·τ·g(X), τ = 60·V/q",
            "Δt_ad·X = (t − t_0) + κ·(t − t_c), κ = 3.6·U·A_h/(q·ρ·c_p)",
            "t_z = local maximum, t_x = local minimum of t_0(X)",
        ),
        assumptions=(
            (
                "One reaction of A with a power law, constant density and specific heat capacity, heat of reaction "
                "independent of the temperature."
            ),
            "The coolant has one temperature, as with a large flow or with boiling.",
            "Heat of stirring and losses are left out; mechanical/U-5001 has them.",
        ),
        limitations=(
            "The slope condition does not exclude swings of temperature and conversion.",
            (
                "The ignition and extinction temperatures hold if only the feed temperature changes. Flow, "
                "concentration and coolant have their own limits."
            ),
        ),
        sources=(LECTURE_STEADY_STATES,),
        related=(
            "mechanical/U-5002",
            "mechanical/U-5003",
            "mechanical/U-5001",
            "mechanical/U-5006",
        ),
        formula=_formula,
    )
)
