"""mechanical/H-2101 — thick body whose surface is suddenly heated or cooled."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, positive, scope_error, temperature
from ._transient import AHTT_SEMI, SOLID, TIME, diffusivity, erfcx

CALC_ID = "mechanical/H-2101"


def _formula(v, ctx):
    condition, k, start = v["condition"], v["conductivity"], v["initial_temperature"]
    needs = {
        "temperature": ("outer_temperature",),
        "convection": ("outer_temperature", "coefficient"),
        "flux": ("heat_flux",),
    }[condition]
    if any(v[n] is None for n in needs):
        raise CalcError(
            "missing_input", f"{CALC_ID}: condition {condition} needs {' and '.join(needs)}.", hint="Give all of them."
        )
    alpha, time, x = diffusivity(v), v["time"], v["depth"] / 1000.0
    effusivity = math.sqrt(k * v["density"] * v["specific_heat"])
    reach = math.sqrt(alpha * time)
    z = x / (2.0 * reach)
    if condition == "flux":
        flux = v["heat_flux"]
        surface = start + 2.0 * flux / k * reach / math.sqrt(math.pi)
        t = start + flux / k * (2.0 * reach / math.sqrt(math.pi) * math.exp(-min(z * z, 700.0)) - x * math.erfc(z))
        heat = flux * time
    else:
        outer = v["outer_temperature"]
        step = outer - start
        if condition == "temperature":
            surface, t = outer, outer - step * math.erf(z)
            flux = effusivity * step / math.sqrt(math.pi * time)
            heat = 2.0 * flux * time
        else:
            h = v["coefficient"]
            beta = h * reach / k
            surface = outer - step * erfcx(beta)
            t = outer - step * (math.erf(z) + math.exp(-min(z * z, 700.0)) * erfcx(z + beta))
            flux = h * (outer - surface)
            if beta < 0.3:  # power series, where the closed form would lose digits
                part = sum((-beta) ** n / math.gamma(n / 2.0 + 1.0) for n in range(2, 40))
            else:
                part = erfcx(beta) - 1.0 + 2.0 * beta / math.sqrt(math.pi)
            heat = step * effusivity**2 / h * part
    if min(surface, t) < -273.15:
        raise scope_error(CALC_ID, "the temperature falls below absolute zero.", "Check the heat flux and the time.")
    out = {
        "temperature": t,
        "surface_temperature": surface,
        "surface_flux": flux,
        "heat_per_surface": heat / 1000.0,
        "penetration_depth": 3640.0 * reach,
        "effusivity": effusivity,
    }
    if v["thickness"] is not None:
        if x > v["thickness"] / 1000.0:
            raise scope_error(CALC_ID, "the depth is greater than the thickness.", "Count it from the surface.")
        out["longest_time"] = (v["thickness"] / 3640.0) ** 2 / alpha
        if time > out["longest_time"]:
            ctx.warn("not_thick", "The change has reached the back: the body no longer counts as thick.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thick body suddenly heated or cooled: temperature below the surface",
        version="1.0.0",
        summary=(
            "Temperature at a depth, at the surface and heat taken up by a thick body a short time after its "
            "surface is held at a temperature, meets a fluid or receives a constant heat flux: ground, walls in a "
            "fire, skin, the first moments of a quench."
        ),
        keywords=(
            "semi-infinite solid",
            "transient conduction error function",
            "sudden surface temperature change depth",
            "constant heat flux surface temperature rise",
            "thermal penetration depth",
            "半无限大物体",
            "误差函数解",
            "表面温度突变",
            "恒热流加热表面温升",
            "热渗透深度",
        ),
        inputs=(
            Param(
                "condition",
                "Surface held at a temperature, in contact with a fluid, or given a constant heat flux.",
                kind="choice",
                choices=("temperature", "convection", "flux"),
            ),
            *SOLID,
            temperature("initial_temperature", "Even temperature of the body at the start.", "t_i"),
            temperature(
                "outer_temperature",
                "Temperature at which the surface is held, or that of the fluid.",
                "t_f",
                required=False,
            ),
            coefficient("coefficient", "Surface coefficient, for convection.", "h", required=False),
            Param(
                "heat_flux",
                "Constant heat flux into the surface; negative for cooling.",
                unit="W/m**2",
                symbol="q_c",
                required=False,
            ),
            TIME,
            Param("depth", "Depth below the surface.", unit="mm", symbol="x", hard_min=0.0),
            positive(
                "thickness", "Real thickness of the body, to check that it counts as thick.", "mm", "L", required=False
            ),
        ),
        outputs=(
            Output("temperature", "Temperature at the depth.", "degC", "t_x"),
            Output("surface_temperature", "Temperature of the surface.", "degC", "t_s"),
            Output("surface_flux", "Heat flux into the surface at that time.", "W/m**2", "q_A"),
            Output("heat_per_surface", "Heat taken up per surface until then.", "kJ/m**2", "q_s"),
            Output("penetration_depth", "Depth at which 1 % of a step of the surface temperature is felt.", "mm", "δ"),
            Output("effusivity", "Thermal effusivity of the body.", "J/(m**2*K*s**0.5)", "e"),
            Output("longest_time", "Time until which the thickness counts as endless.", "s", "τ_L"),
        ),
        formulas=(
            "α = k/(ρ·c), e = √(k·ρ·c), ζ = x/(2·√(α·τ)), β = h·√(α·τ)/k",
            ("temperature: t_x = t_f + (t_i − t_f)·erf ζ, q_A = e·(t_f − t_i)/√(π·τ), q_s = 2·e·(t_f − t_i)·√(τ/π)"),
            (
                "convection: t_x = t_f + (t_i − t_f)·[erf ζ + exp(h·x/k + β²)·erfc(ζ + β)], q_A = h·(t_f − t_s), q_s "
                "= (t_f − t_i)·(e²/h)·[exp(β²)·erfc β − 1 + 2·β/√π]"
            ),
            "flux: t_x = t_i + (q_c/k)·[2·√(α·τ/π)·exp(−ζ²) − x·erfc ζ], q_A = q_c, q_s = q_c·τ",
            "δ = 3.64·√(α·τ), τ_L = (L/3.64)²/α",
        ),
        assumptions=(
            "The body has one temperature at the start; heat flows straight inwards.",
            "Properties, coefficient and flux stay the same.",
        ),
        limitations=(
            (
                "A body of finite thickness L cooled on one side counts as thick until τ_L; one cooled on both sides "
                "until a quarter of it."
            ),
            "For longer times use mechanical/H-2004 to H-2006.",
        ),
        sources=(AHTT_SEMI,),
        related=(
            "mechanical/H-2004",
            "mechanical/H-2102",
            "mechanical/H-2103",
        ),
        formula=_formula,
    )
)
