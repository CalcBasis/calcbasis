"""mechanical/S-4102 — pressure drop and flooding of a packed column after Stichlmair."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import EPA_ABSORBER, STICHLMAIR, G, liquid_heavier, positive

CALC_ID = "mechanical/S-4102"


def dry_gradient(ug: float, v, c1: float, c2: float, c3: float) -> tuple[float, float]:
    """Pressure gradient of the dry bed (Pa/m) and the exponent c of the friction law."""
    eps, area = v["void_fraction"], v["packing_area"]
    dp = 6.0 * (1.0 - eps) / area
    re = ug * v["gas_density"] * dp / (v["gas_viscosity"] / 1000.0)
    f0 = c1 / re + c2 / math.sqrt(re) + c3
    grad = 0.75 * f0 * (1.0 - eps) / eps**4.65 * v["gas_density"] / dp * ug**2
    return grad, (-c1 / re - c2 / (2.0 * math.sqrt(re))) / f0


def _formula(v, ctx):
    rl, eps = v["liquid_density"], v["void_fraction"]
    liquid_heavier(CALC_ID, rl, v["gas_density"])
    c1, c2, c3 = v["constant_1"], v["constant_2"], v["constant_3"]
    area = math.pi / 4.0 * v["column_diameter"] ** 2
    ug, ul = v["gas_flow"] / 3600.0 / area, v["liquid_flow"] / 3600.0 / area
    h0 = 0.555 * (ul**2 * v["packing_area"] / (G * eps**4.65)) ** (1.0 / 3.0)
    if h0 >= eps:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the liquid alone fills the voids of the packing. No result is returned.",
            hint="Raise the diameter or lower the liquid flow.",
        )

    def holdup(grad: float) -> float:
        return h0 * (1.0 + 20.0 * (grad / (rl * G)) ** 2)

    def dry_for(grad: float, c: float) -> float:
        """Dry gradient that belongs to a gradient of the wet bed."""
        h = holdup(grad)
        return grad / (((1.0 - eps + h) / (1.0 - eps)) ** ((2.0 + c) / 3.0) * (eps / (eps - h)) ** 4.65)

    full = rl * G * math.sqrt((eps / h0 - 1.0) / 20.0)  # gradient at which the voids are full of liquid

    def peak(c: float) -> tuple[float, float]:
        """Wet gradient at which the dry gradient is largest, and that largest value."""
        low, high = 0.0, full
        for _ in range(200):
            a, b = low + (high - low) / 3.0, high - (high - low) / 3.0
            if dry_for(a, c) < dry_for(b, c):
                low = a
            else:
                high = b
        grad = 0.5 * (low + high)
        return grad, dry_for(grad, c)

    def spare(speed: float) -> float:
        grad, c = dry_gradient(speed, v, c1, c2, c3)
        return peak(c)[1] - grad

    low, high = 1e-6, 1.0
    while spare(high) > 0.0:
        high *= 2.0
    for _ in range(100):
        mid = 0.5 * (low + high)
        if spare(mid) > 0.0:
            low = mid
        else:
            high = mid
    flood = 0.5 * (low + high)
    if ug >= flood:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the column floods; the gas may reach {flood:.4g} m/s but has {ug:.4g} m/s. "
            "No result is returned.",
            hint=f"Raise the diameter above {v['column_diameter'] * math.sqrt(ug / flood):.4g} m, and leave a margin.",
        )
    dry, c = dry_gradient(ug, v, c1, c2, c3)
    low, high = 0.0, peak(c)[0]
    for _ in range(200):
        mid = 0.5 * (low + high)
        if dry_for(mid, c) < dry:
            low = mid
        else:
            high = mid
    wet = 0.5 * (low + high)
    if ug > 0.8 * flood:
        ctx.warn("near_flooding", "Above 80 % of flooding the pressure drop climbs steeply; 60 to 75 % is usual.")
    return {
        "pressure_drop": wet * v["packed_height"],
        "pressure_gradient": wet,
        "dry_gradient": dry,
        "flooding_velocity": flood,
        "gas_velocity": ug,
        "flooding_approach": ug / flood,
        "liquid_holdup": holdup(wet),
        "liquid_load": ul * 3600.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Packed column: pressure drop and flooding after Stichlmair",
        version="1.0.0",
        summary=(
            "Pressure loss of the gas in a packed column with liquid running down, and the gas velocity at which "
            "the column floods. For random and structured packings with the three constants of the packing."
        ),
        keywords=(
            "packed column flooding",
            "packed column pressure drop",
            "Stichlmair",
            "packing capacity",
            "flooding velocity packing",
            "liquid holdup packing",
            "scrubber pressure drop",
            "填料塔液泛",
            "填料塔压降",
            "泛点气速",
            "填料塔塔径",
            "持液量",
        ),
        inputs=(
            positive("gas_flow", "Gas flow at the pressure and temperature in the column.", "m**3/h", "Q_g"),
            positive("liquid_flow", "Liquid flow.", "m**3/h", "Q_l"),
            positive("column_diameter", "Inside diameter of the column.", "m", "D"),
            positive("gas_density", "Density of the gas in the column.", "kg/m**3", "ρ_g"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l"),
            positive("gas_viscosity", "Dynamic viscosity of the gas (air at 20 °C: 0.018 mPa·s).", "mPa*s", "μ_g"),
            positive("void_fraction", "Void fraction of the packing.", "1", "ε", hard_max=0.999),
            positive("packing_area", "Surface of the packing per volume.", "m**2/m**3", "a"),
            Param("constant_1", "First constant of the packing.", symbol="C_1", hard_min=0.0),
            Param("constant_2", "Second constant of the packing.", symbol="C_2", hard_min=0.0),
            positive("constant_3", "Third constant of the packing.", "1", "C_3"),
            positive(
                "packed_height",
                "Height of the packing.",
                "m",
                "H",
                required=False,
                default=1.0,
                default_reason="loss per metre",
            ),
        ),
        outputs=(
            Output("pressure_drop", "Pressure loss over the height of the packing.", "Pa", "Δp"),
            Output("pressure_gradient", "Pressure loss per metre with liquid.", "Pa/m", "G_w"),
            Output("dry_gradient", "Pressure loss per metre without liquid.", "Pa/m", "G_d"),
            Output("flooding_velocity", "Gas velocity in the empty column at flooding.", "m/s", "u_f"),
            Output("gas_velocity", "Gas velocity in the empty column.", "m/s", "u_g"),
            Output("flooding_approach", "Gas velocity over the flooding velocity.", "1", "x_f"),
            Output("liquid_holdup", "Share of the volume taken by the liquid.", "1", "h_T"),
            Output("liquid_load", "Liquid flow per cross-section.", "m/h", "B"),
        ),
        formulas=(
            "u_g = 4·Q_g/(π·D²), B = 4·Q_l/(π·D²)",
            "d_p = 6·(1 − ε)/a, Re = u_g·ρ_g·d_p/μ_g, f_0 = C_1/Re + C_2/√Re + C_3",
            "G_d = 0.75·f_0·(1 − ε)/ε^4.65·ρ_g·u_g²/d_p",
            "h_0 = 0.555·[B²·a/(g·ε^4.65)]^(1/3), h_T = h_0·{1 + 20·[G_w/(ρ_l·g)]²}",
            "G_w = G_d·[(1 − ε + h_T)/(1 − ε)]^((2 + c)/3)·[ε/(ε − h_T)]^4.65, c = −(C_1/Re + 0.5·C_2/√Re)/f_0",
            "u_f: highest u_g for which G_w has a solution, x_f = u_g/u_f",
            "Δp = G_w·H",
        ),
        assumptions=(("Counter-current flow, evenly spread liquid, no foam."),),
        limitations=(
            ("The three constants, the void fraction and the surface must belong to the same packing."),
            ("The source gives no limits of validity; compare with a chart from the maker of the packing."),
            ("Design to 60 to 75 % of flooding."),
        ),
        sources=(
            STICHLMAIR,
            EPA_ABSORBER,
        ),
        related=(
            "mechanical/S-4103",
            "mechanical/S-4106",
            "mechanical/S-4107",
            "mechanical/S-6301",
        ),
        formula=_formula,
    )
)
