"""mechanical/M-3306 — working temperature of a journal bearing: cooling by air or by the oil flow."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._film import BORE, CLEARANCE, REYNOLDS, SPEED, WIDTH, JournalFilm, rp1255, taylor_check
from ._strength import need, optional
from ._viscosity import WALTHER, WaltherLine, grade

CALC_ID = "mechanical/M-3306"
BALANCE = Source(
    title="Heat balance of a journal bearing",
    license_status="own_derivation",
    note="Air cooling: friction power = k·A·(t_f − t_a). Oil cooling: the oil enters with t_in, leaves with t_out and takes "
    "ρ·c_p·Q·(t_out − t_in) along; the film has the mean of both temperatures. The viscosity follows the film temperature, "
    "so the eccentricity at which friction heat and cooling agree is searched for.",
)
LOWEST, HIGHEST = 0.02, 0.98


def _formula(v, ctx):
    radius, width, gap = v["diameter"] / 2e3, v["width"] / 1e3, v["radial_clearance"] / 1e6
    turn, load = v["speed"] * math.pi / 30.0, v["load"] * 1e3
    ratio = v["width"] / v["diameter"]
    if not 0.1 <= ratio <= 4.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: width over diameter is {ratio:.3g}.",
            hint="The film solution covers B/D from 0.1 to 4. Common bearings have 0.3 to 1.",
        )
    line = WaltherLine(CALC_ID, (40.0, v["viscosity_40"]), (100.0, v["viscosity_100"]))
    air = v["cooling"] == "air"
    names = ("cooling_area", "air_temperature") if air else ("supply_temperature",)
    need(CALC_ID, v, f"cooling by {v['cooling']}", *names)
    capacity = v["density"] * v["specific_heat"]
    scale = turn * radius * width * (radius / gap) ** 2

    def state(eccentricity: float) -> dict:
        """Everything at one eccentricity; the load fixes the viscosity, and that the film temperature."""
        film = JournalFilm(eccentricity, ratio)
        eta = load / (scale * film.force)
        nu = eta / v["density"] * 1e6
        if nu > 1e5 or nu < 0.5:
            return {"excess": -1.0 if nu > 1e5 else 1.0}
        temperature = line.temperature(nu)
        power = film.torque * eta * turn**2 * radius**3 * width / gap
        flow = film.side_flow * radius * gap * turn * width + v["extra_flow"] / 6e4
        if air:
            removed = v["heat_transfer"] * v["cooling_area"] * (temperature - v["air_temperature"])
        else:
            removed = 2.0 * capacity * flow * (temperature - v["supply_temperature"])
        return {
            "excess": removed - power,
            "film": film,
            "eta": eta,
            "nu": nu,
            "temperature": temperature,
            "power": power,
            "flow": flow,
        }

    low, high = LOWEST, HIGHEST
    if state(low)["excess"] > 0.0 or state(high)["excess"] < 0.0:
        thick = state(low)["excess"] > 0.0
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no working point with an eccentricity ratio between {LOWEST} and {HIGHEST}.",
            hint="The shaft runs almost centred in thick oil; take a thinner oil or a narrower bearing."
            if thick
            else "The bearing gets so hot that the film breaks down. Cool it better, or take a thicker oil or a larger bearing.",
        )
    for _ in range(50):
        middle = 1.0 - math.sqrt((1.0 - low) * (1.0 - high))
        if state(middle)["excess"] < 0.0:
            low = middle
        else:
            high = middle
        if high - low < 1e-11:
            break
    eccentricity = (low + high) / 2.0
    s = state(eccentricity)
    if "temperature" not in s:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at the working point the oil would need a viscosity outside 0.5 to 100000 mm²/s.",
            hint="Check the speed, the load and the clearance; the heat balance has no solution with a real oil.",
        )
    out = {
        "film_temperature": s["temperature"],
        "viscosity_result": s["eta"] * 1e3,
        "kinematic_viscosity": s["nu"],
        "eccentricity_ratio": eccentricity,
        "film_thickness": (1.0 - eccentricity) * v["radial_clearance"],
        "power_loss": s["power"],
        "friction_coefficient": s["power"] / (load * radius * turn),
        "oil_flow": s["flow"] * 6e4,
    }
    top = s["temperature"]
    if not air:
        top = 2.0 * s["temperature"] - v["supply_temperature"]
        out["outlet_temperature"] = top
    if v["allowed_temperature"] is not None:
        out["temperature_reserve"] = v["allowed_temperature"] - top
        if out["temperature_reserve"] < 0.0:
            ctx.warn("too_hot", "The oil gets hotter than allowed. Cool it better or feed more oil.")
    if v["allowed_film_thickness"] is not None:
        out["film_utilization"] = v["allowed_film_thickness"] / out["film_thickness"]
        if out["film_utilization"] > 1.0 + 1e-9:
            ctx.warn("film_too_thin", "The smallest film is thinner than allowed; the surfaces can touch.")
    if s["nu"] < 2.0:
        ctx.warn("thin_liquid", "The oil is thinner than 2 mm²/s, where the viscosity line becomes inexact.")
    taylor_check(ctx, v["density"], turn * radius, gap, s["eta"], radius)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Working temperature of a journal bearing",
        version="1.0.1",
        summary="Film temperature, viscosity, oil film and friction power of a plain journal bearing when friction heat and cooling by "
        "air or by the oil flow agree.",
        keywords=(
            "journal bearing temperature",
            "heat balance plain bearing",
            "bearing oil temperature",
            "self-cooled bearing",
            "oil cooled journal bearing",
            "effective film temperature",
            "滑动轴承热平衡",
            "滑动轴承温度",
            "滑动轴承油温",
            "自然散热轴承",
            "压力供油冷却",
        ),
        inputs=(
            Param(
                "cooling",
                "air: the heat leaves through the housing, the oil stays inside (ring or bath). oil: fresh oil takes the heat along.",
                kind="choice",
                choices=("air", "oil"),
            ),
            positive("load", "Steady radial load on the bearing.", "kN", "F"),
            BORE,
            WIDTH,
            CLEARANCE,
            SPEED,
            *(
                positive(p.name, p.description, "mm**2/s", p.symbol)
                for p in (grade("viscosity_40", 40, "ν_40"), grade("viscosity_100", 100, "ν_100"))
            ),
            Param(
                "density",
                "Density of the oil.",
                unit="kg/m**3",
                symbol="ρ",
                default=870.0,
                default_reason="mineral oil",
                hard_min=500.0,
                hard_max=1500.0,
            ),
            Param(
                "specific_heat",
                "Specific heat of the oil.",
                unit="J/(kg*K)",
                symbol="c_p",
                default=2000.0,
                default_reason="mineral oil",
                hard_min=1000.0,
                hard_max=5000.0,
            ),
            optional("cooling_area", "Surface of the housing that gives heat to the air.", "m**2", "A"),
            Param(
                "heat_transfer",
                "Heat transfer coefficient from housing to air; about 15 to 20 in still air.",
                unit="W/(m**2*K)",
                symbol="k",
                default=15.0,
                default_reason="still air",
                hard_min=1.0,
                hard_max=500.0,
            ),
            Param(
                "air_temperature",
                "Temperature of the air.",
                unit="degC",
                symbol="t_a",
                required=False,
                hard_min=-60.0,
                hard_max=100.0,
            ),
            Param(
                "supply_temperature",
                "Temperature of the oil that enters.",
                unit="degC",
                symbol="t_in",
                required=False,
                hard_min=-20.0,
                hard_max=120.0,
            ),
            Param(
                "extra_flow",
                "Oil that the feed pressure pushes through besides the flow that the shaft draws.",
                unit="L/min",
                symbol="Q_p",
                default=0.0,
                default_reason="only the flow drawn by the shaft",
                hard_min=0.0,
            ),
            Param(
                "allowed_temperature",
                "Highest allowed oil temperature.",
                unit="degC",
                symbol="t_zul",
                required=False,
                hard_min=0.0,
                hard_max=250.0,
            ),
            optional("allowed_film_thickness", "Smallest film that is allowed.", "um", "h_zul"),
        ),
        outputs=(
            Output("film_temperature", "Mean temperature of the oil film.", "degC", "t_f"),
            Output("outlet_temperature", "Temperature of the oil that leaves (oil cooling).", "degC", "t_out"),
            Output("viscosity_result", "Dynamic viscosity in the film.", "mPa*s", "μ"),
            Output("kinematic_viscosity", "Kinematic viscosity in the film.", "mm**2/s", "ν_f"),
            Output("eccentricity_ratio", "Offset of the shaft over the radial clearance.", "1", "ε"),
            Output("film_thickness", "Smallest thickness of the oil film.", "um", "h_min"),
            Output("power_loss", "Friction power.", "W", "P_f"),
            Output("friction_coefficient", "Friction force over load.", "1", "f"),
            Output("oil_flow", "Oil that leaves at both ends.", "L/min", "Q"),
            Output("temperature_reserve", "Allowed temperature minus highest oil temperature.", "delta_degC", "Δt"),
            Output("film_utilization", "Allowed over smallest film thickness.", "1", "u_h"),
        ),
        formulas=(
            "air: P_f = k·A·(t_f − t_a)",
            "oil: P_f = ρ·c_p·Q·(t_out − t_in), t_f = (t_in + t_out)/2",
            "Q = flow of the film at the sides + Q_p",
            "μ = ρ·ν(t_f), log log(ν + 0.7) = A_ν − B_ν·log T",
            "F = μ·ω·(D/2)·B·(D/(2·c))²·F*(ε, B/D), P_f = f·F·ω·D/2",
            "h_min = c·(1 − ε)",
        ),
        assumptions=(
            "Steady state. The clearance is that of the warm bearing.",
            "One viscosity in the whole film, that at the mean oil temperature.",
            "With air cooling all heat goes through the housing, with oil cooling all of it into the oil.",
            "Full round bearing; the oil enters at the widest gap.",
        ),
        limitations=(
            "The heat transfer coefficient and the area are estimates; the result is as good as they are.",
            "Hot oil that is dragged round again raises the entry temperature; add some degrees to the supply temperature.",
            "Heat from the machine along the shaft is not contained.",
        ),
        sources=(
            BALANCE,
            REYNOLDS,
            WALTHER,
            rp1255("chapters 10 and 11", "Read for the Reynolds equation of the finite bearing."),
        ),
        related=("mechanical/M-3301", "mechanical/M-3307", "mechanical/F-1103"),
        formula=_formula,
    )
)
