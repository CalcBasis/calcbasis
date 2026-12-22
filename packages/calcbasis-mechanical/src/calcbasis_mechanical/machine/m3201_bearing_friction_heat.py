"""mechanical/M-3201 — friction torque, power loss and temperature of a rolling bearing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._contact import rp1105
from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-3201"
FRICTION = {
    "self_aligning_ball": 0.0010,
    "cylindrical_roller": 0.0011,
    "thrust_ball": 0.0013,
    "deep_groove_ball": 0.0015,
    "tapered_roller": 0.0018,
    "spherical_roller": 0.0018,
    "needle_roller": 0.0045,
}


def _formula(v, ctx):
    if (v["bearing_kind"] is None) == (v["friction_coefficient"] is None):
        raise CalcError(
            "missing_input" if v["bearing_kind"] is None else "conflicting_inputs",
            f"{CALC_ID}: give either bearing_kind or friction_coefficient.",
            hint="bearing_kind takes a guide value; friction_coefficient takes the value of the bearing maker.",
        )
    mu = v["friction_coefficient"] or FRICTION[v["bearing_kind"]]
    load, bore = v["load"] * 1e3, v["bore"]
    torque = mu * load * bore / 2.0  # N·mm
    seals = v["seal_torque"]
    total = torque + seals * 1e3
    power = total / 1e3 * v["speed"] * math.pi / 30.0
    out = {
        "friction_torque": total / 1e3,
        "load_torque": torque / 1e3,
        "power_loss": power,
        "coefficient_used": mu,
    }
    cooling = [v["cooling_area"] is not None, v["heat_transfer"] is not None]
    if any(cooling):
        if not all(cooling):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the temperature needs both the area and the heat transfer.",
                hint="Give cooling_area and heat_transfer together, or none of them.",
            )
        conductance = v["cooling_area"] * v["heat_transfer"]
        out["temperature_rise"] = (power + v["other_heat"]) / conductance
        out["bearing_temperature"] = v["ambient_temperature"] + out["temperature_rise"]
        limit = v["temperature_limit"]
        if limit is not None:
            room = limit - v["ambient_temperature"]
            if room <= 0.0:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the surroundings are hotter than the limit.",
                    hint="temperature_limit has to be above ambient_temperature.",
                )
            out["allowed_power"] = conductance * room - v["other_heat"]
            if out["temperature_rise"] > room * (1.0 + 1e-9):
                ctx.warn("too_hot", "The bearing gets hotter than the limit. Cool it with oil or a fan.")
    if v["friction_coefficient"] is None:
        ctx.warn(
            "guide_value",
            "The friction coefficient is a guide value for a normal load and little oil. A bearing flooded with oil can lose several times as much.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rolling bearing friction torque, power loss and temperature",
        version="1.0.0",
        summary="Friction torque and power loss of a rolling bearing with a friction coefficient, and the temperature at which its housing gives off "
        "this heat.",
        keywords=(
            "bearing friction torque",
            "bearing power loss",
            "bearing temperature",
            "bearing heat",
            "rolling bearing friction coefficient",
            "轴承摩擦力矩",
            "轴承功耗",
            "轴承发热",
            "轴承温升",
            "轴承摩擦系数",
            "滚动轴承摩擦",
        ),
        inputs=(
            Param(
                "bearing_kind",
                "Kind of bearing, for a guide value of the friction coefficient.",
                kind="choice",
                symbol="kind",
                choices=tuple(FRICTION),
                required=False,
            ),
            optional(
                "friction_coefficient",
                "Friction coefficient at the bore, from the maker, instead of bearing_kind.",
                None,
                "μ_g",
            ),
            positive("load", "Load of the bearing.", "kN", "P"),
            positive("bore", "Bore of the bearing.", "mm", "d"),
            positive("speed", "Speed.", "rpm", "n"),
            Param(
                "seal_torque",
                "Friction torque of rubbing seals, from the maker.",
                unit="N*m",
                symbol="M_s",
                default=0.0,
                default_reason="shields or open bearing",
                hard_min=0.0,
            ),
            optional("cooling_area", "Outside area of the housing that gives off heat.", "m**2", "A"),
            optional("heat_transfer", "Heat transfer coefficient of this area to the air.", "W/(m**2*K)", "k"),
            Param(
                "other_heat",
                "Heat that comes in from outside, such as from a motor.",
                unit="W",
                symbol="P_o",
                default=0.0,
                default_reason="no other heat source",
                hard_min=0.0,
            ),
            Param(
                "ambient_temperature",
                "Temperature around the housing.",
                unit="degC",
                symbol="t_a",
                default=20.0,
                default_reason="room temperature",
            ),
            Param(
                "temperature_limit",
                "Highest temperature for bearing, seals and grease.",
                unit="degC",
                symbol="t_lim",
                required=False,
            ),
        ),
        outputs=(
            Output("friction_torque", "Friction torque with seals.", "N*m", "M"),
            Output("power_loss", "Power that turns into heat.", "W", "P_V"),
            Output("bearing_temperature", "Steady temperature of the housing.", "degC", "t"),
            Output("temperature_rise", "Temperature above the surroundings.", "delta_degC", "Δ t"),
            Output("allowed_power", "Friction heat at the temperature limit.", "W", "P_lim"),
            Output("load_torque", "Friction torque from the load.", "N*m", "M_l"),
            Output("coefficient_used", "Friction coefficient used.", "1", "μ"),
        ),
        formulas=(
            "M_l = μ·P·d/2, M = M_l + M_s",
            "P_V = M·2·π·n",
            "Δt = (P_V + P_o)/(k·A), t = t_a + Δt",
            "P_lim = k·A·(t_lim − t_a) − P_o",
        ),
        assumptions=(
            "The friction coefficient belongs to the bore radius and a load that gives a life of 10⁹ turns.",
            "The housing has one even temperature and gives off all the heat.",
        ),
        limitations=(
            "The report names a factor of five between little oil and flooded bearings. High speed and thick oil are not in the coefficient.",
            "The inner ring and the shaft are hotter than the housing.",
        ),
        sources=(
            rp1105(
                "9.2, page 27",
                "Friction coefficients of Palmgren (1959) for six kinds of bearings, referred to the bore.",
            ),
        ),
        related=("mechanical/M-3101", "mechanical/M-1421", "mechanical/M-3302"),
        formula=_formula,
    )
)
