"""mechanical/M-3313 — plane inclined pad of a thrust bearing."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import exactly_one, positive, whole
from ._film import DENSITY, HEAT_BALANCE, REYNOLDS, SPECIFIC_HEAT, PadFilm, oil_heat, rp1255, viscosity

CALC_ID = "mechanical/M-3313"
LEAST, MOST = 0.05, 10.0


def _taper_ratio(load: float, ratio: float) -> float:
    """Taper over film thickness m for load/(μ·u·L²·B/s_h²) = m²·W(m), which rises with m."""
    low, high = LEAST, MOST

    def carried(m: float) -> float:
        return m * m * PadFilm(m, ratio).load

    if not carried(low) <= load <= carried(high):
        heavy = load > carried(low)
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the film would be {'thinner than a tenth' if heavy else 'thicker than 20 times'} of the taper.",
            hint="Use a larger pad, more viscosity or speed, or less load."
            if heavy
            else "Use a smaller pad or a larger taper, or give film_thickness.",
        )
    for _ in range(60):
        middle = (low * high) ** 0.5
        if carried(middle) < load:
            low = middle
        else:
            high = middle
        if high / low < 1.0 + 1e-10:
            break
    return (low * high) ** 0.5


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "load", "film_thickness")
    count = whole(CALC_ID, v["pad_count"], "the number of pads", 1)
    long, wide, taper = v["pad_length"] / 1e3, v["pad_width"] / 1e3, v["taper"] / 1e6
    eta, speed = v["viscosity"] / 1e3, v["sliding_speed"]
    heat = oil_heat(CALC_ID, v)
    ratio = long / wide
    if not 0.2 <= ratio <= 5.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: pad length over width is {ratio:.3g}.",
            hint="The film solution covers L/B from 0.2 to 5. Common pads have 0.5 to 1.5.",
        )
    if given == "load":
        share = v["load"] * 1e3 / count
        m = _taper_ratio(share * taper**2 / (eta * speed * long**2 * wide), ratio)
    else:
        m = v["taper"] / v["film_thickness"]
        if not LEAST <= m <= MOST:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the taper is {m:.3g} times the smallest film.",
                hint="The film solution covers a taper of 0.05 to 10 times the smallest film.",
            )
    film, gap = PadFilm(m, ratio), taper / m
    one = film.load * eta * speed * long**2 * wide / gap**2
    drag = film.friction * eta * speed * long * wide / gap
    volume = speed * gap * wide
    out = {
        "film_thickness_result": gap * 1e6,
        "taper_ratio": m,
        "total_load": count * one / 1e3,
        "pad_load": one / 1e3,
        "mean_pressure": one / (long * wide) / 1e6,
        "peak_pressure": film.peak * eta * speed * long / gap**2 / 1e6,
        "pressure_centre": film.centre * v["pad_length"],
        "friction_force": count * drag,
        "friction_coefficient": drag / one,
        "power_loss": count * drag * speed,
        "inlet_flow": count * film.inflow * volume * 6e4,
        "side_flow": count * (film.inflow - film.outflow) * volume * 6e4,
    }
    if heat is not None:
        out["temperature_rise"] = drag * speed / (heat * (film.inflow + film.outflow) / 2.0 * volume)
    if v["allowed_film_thickness"] is not None:
        out["film_utilization"] = v["allowed_film_thickness"] / out["film_thickness_result"]
        if out["film_utilization"] > 1.0 + 1e-9:
            ctx.warn("film_too_thin", "The smallest film is thinner than allowed; the surfaces can touch.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thrust bearing with plane inclined pads",
        version="1.0.0",
        summary="Oil film, load, pressure, centre of pressure, friction, oil flow and temperature rise of a thrust bearing "
        "with fixed inclined pads of finite width.",
        keywords=(
            "tapered pad thrust bearing",
            "fixed inclined pad",
            "slider bearing",
            "hydrodynamic thrust bearing",
            "wedge film",
            "斜面瓦推力轴承",
            "推力滑动轴承",
            "油楔承载",
        ),
        inputs=(
            positive("load", "Axial load on all pads. Give either load or film_thickness.", "kN", "F", required=False),
            positive(
                "film_thickness", "Smallest film, at the outlet, in place of the load.", "um", "h_0", required=False
            ),
            positive("pad_length", "Length of a pad in the direction of motion, at mid width.", "mm", "L"),
            positive("pad_width", "Width of a pad across the motion.", "mm", "B"),
            positive("taper", "How much wider the gap is at the inlet than at the outlet.", "um", "s_h"),
            positive("sliding_speed", "Speed of the runner at mid width.", "m/s", "v"),
            viscosity(),
            Param(
                "pad_count",
                "Number of pads that share the load.",
                symbol="z",
                default=1,
                default_reason="one pad",
                hard_min=1,
            ),
            DENSITY,
            SPECIFIC_HEAT,
            positive(
                "allowed_film_thickness",
                "Smallest film that is allowed, from roughness and flatness.",
                "um",
                "h_zul",
                required=False,
            ),
        ),
        outputs=(
            Output("film_thickness_result", "Smallest film, at the outlet.", "um", "h_min"),
            Output("taper_ratio", "Taper over smallest film.", "1", "m"),
            Output("total_load", "Load that all pads carry.", "kN", "F_z"),
            Output("pad_load", "Load on one pad.", "kN", "F_1"),
            Output("mean_pressure", "Load over pad area.", "MPa", "p_m"),
            Output("peak_pressure", "Highest pressure in the film.", "MPa", "p_max"),
            Output("pressure_centre", "Distance of the resulting force from the inlet edge.", "mm", "x_c"),
            Output("friction_force", "Friction force on the runner, all pads.", "N", "F_f"),
            Output("friction_coefficient", "Friction force over load.", "1", "f"),
            Output("power_loss", "Friction power, all pads.", "W", "P_f"),
            Output("inlet_flow", "Oil drawn in at the inlet edges.", "L/min", "Q_1"),
            Output("side_flow", "Oil that leaves at the sides of the pads.", "L/min", "Q_s"),
            Output("temperature_rise", "Mean temperature rise of the oil from inlet to outlet.", "delta_degC", "ΔT"),
            Output("film_utilization", "Allowed over smallest film thickness.", "1", "u_h"),
        ),
        formulas=(
            "h = h_min + s_h·(1 − x/L), m = s_h/h_min",
            "∂/∂x(h³·∂p/∂x) + ∂/∂y(h³·∂p/∂y) = 6·μ·v·∂h/∂x, p = 0 at the edges",
            "F_1 = ∫∫ p dx dy, F_z = z·F_1, p_m = F_1/(L·B)",
            "x_c = ∫∫ p·x dx dy/F_1",
            "F_f = z·[μ·v·L·B·ln(1 + m)/(m·h_min) + F_1·s_h/(2·L)]",
            "f = F_f/F_z, P_f = F_f·v",
            "Q_s = Q_1 − Q_2, ΔT = P_f/(ρ·c_p·(Q_1 + Q_2)/2)",
        ),
        assumptions=(
            "Each pad is treated as a rectangle with straight motion at the speed of the mean diameter.",
            "Laminar flow, one viscosity in the whole film, rigid and flat pads.",
            "Fresh oil reaches each inlet edge; the oil that leaves at the sides carries half of the temperature rise.",
        ),
        limitations=(
            "Works in one direction of motion only. Pads with a flat land behind the taper and tilting pads are not covered.",
            "Oil carried over from one pad to the next is warmer than fresh oil; allow for it in the viscosity.",
        ),
        sources=(
            rp1255(
                "sections 8.4 and 9.2, equations 8-30, 8-34 and 8-36",
                "Fixed incline pad: closed solution for infinite width, used as a check, and the design steps after Raimondi "
                "and Boyd (1955). The values here come from an own solution for finite width.",
            ),
            REYNOLDS,
            HEAT_BALANCE,
        ),
        related=("mechanical/M-3301", "mechanical/M-3401", "mechanical/M-3404"),
        formula=_formula,
    )
)
