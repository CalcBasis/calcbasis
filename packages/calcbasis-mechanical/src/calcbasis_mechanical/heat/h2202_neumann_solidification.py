"""mechanical/H-2202 — freezing or melting of a thick body, exact."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import own, positive, scope_error, temperature
from ._transient import erfcx

CALC_ID = "mechanical/H-2202"


NEUMANN = own(
    "Similarity solution of freezing with two phases",
    "Derived from the error function solutions of both phases, equal temperatures at the front and the balance of "
    "latent heat there; the solution is named after F. Neumann.",
)


def _formula(v, ctx):
    if v["thickness"] is None and v["time"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: give thickness or time.", hint="Both may be given together.")
    surface, front = v["surface_temperature"], v["melting_temperature"]
    before = v["initial_temperature"] if v["initial_temperature"] is not None else front
    if surface == front or (before - front) * (front - surface) < 0.0:
        raise scope_error(
            CALC_ID,
            "nothing changes its phase.",
            "The melting temperature must lie between the surface and the first temperature of the body.",
        )
    k1, c1 = v["conductivity_new"], v["specific_heat_new"]
    alpha = k1 / (v["density"] * c1)
    stefan = c1 * abs(front - surface) / (v["latent_heat"] * 1000.0)
    ratio = heat = 0.0
    if before != front:
        k2, c2 = v["conductivity_old"], v["specific_heat_old"]
        if k2 is None or c2 is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a body that is not at its melting temperature needs conductivity_old and "
                "specific_heat_old.",
                hint="They belong to the phase that disappears.",
            )
        ratio = math.sqrt(k1 * c2 / (c1 * k2))
        heat = k2 / k1 * ratio * (before - front) / (front - surface)

    def balance(z):  # multiplied by erf(z)·exp(z²)·erfc(ν·z)·exp(ν²·z²) > 0
        other = erfcx(ratio * z)
        grown = math.erf(z) * math.exp(z * z)
        return other - heat * grown - z * math.sqrt(math.pi) / stefan * grown * other

    low, high = 0.0, 1.0
    while balance(high) > 0.0 and high < 20.0:
        high *= 2.0
    if balance(min(high, 20.0)) > 0.0:
        raise scope_error(CALC_ID, "the Stefan number is too great.", "Check latent heat and temperatures.")
    for _ in range(100):
        middle = (low + high) / 2.0
        if balance(middle) > 0.0:
            low = middle
        else:
            high = middle
    growth = (low + high) / 2.0
    if growth <= 0.0:
        raise scope_error(CALC_ID, "the front does not move.", "Check latent heat and temperatures.")
    out = {
        "growth_constant": growth,
        "stefan_number": stefan,
        "quasi_steady_ratio": math.sqrt(stefan / 2.0) / growth,
        "growth_rate": 2000.0 * growth * math.sqrt(alpha * 3600.0),
    }
    if v["thickness"] is not None:
        out["time_to_thickness"] = (v["thickness"] / out["growth_rate"]) ** 2
    if v["time"] is not None:
        out["thickness_reached"] = out["growth_rate"] * math.sqrt(v["time"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Freezing or melting of a thick body: exact solution (Neumann)",
        version="1.0.0",
        summary=(
            "Position of the front, time and temperatures when the surface of a thick liquid or solid body is "
            "suddenly held below or above its melting temperature, with the heat stored in both phases: ground "
            "freezing, casting, thermal storage."
        ),
        keywords=(
            "Neumann solution phase change",
            "two phase Stefan problem exact",
            "solidification with superheat",
            "melting front similarity solution",
            "freezing of wet ground exact",
            "诺伊曼解",
            "两相斯蒂芬问题",
            "凝固精确解",
            "过热液体凝固",
            "冻结锋面",
        ),
        inputs=(
            temperature("surface_temperature", "Temperature at which the surface is held.", "t_0"),
            temperature("melting_temperature", "Temperature of freezing or melting.", "t_p"),
            temperature(
                "initial_temperature",
                "Temperature of the body before; the melting temperature when left out.",
                "t_i",
                required=False,
            ),
            positive("density", "Density, taken the same for both phases.", "kg/m**3", "ρ"),
            positive("latent_heat", "Latent heat per mass of the material.", "kJ/kg", "L_h"),
            positive("conductivity_new", "Conductivity of the phase that grows from the surface.", "W/(m*K)", "k_1"),
            positive("specific_heat_new", "Its specific heat.", "J/(kg*K)", "c_1"),
            positive(
                "conductivity_old", "Conductivity of the phase that disappears.", "W/(m*K)", "k_2", required=False
            ),
            positive("specific_heat_old", "Its specific heat.", "J/(kg*K)", "c_2", required=False),
            positive("thickness", "Thickness whose time is wanted.", "mm", "x_t", required=False),
            positive("time", "Time after which the thickness is wanted.", "hour", "τ", required=False),
        ),
        outputs=(
            Output("growth_constant", "Constant of the growth of the front.", "1", "λ"),
            Output("time_to_thickness", "Time to the thickness.", "hour", "τ_t"),
            Output("thickness_reached", "Thickness after the time.", "mm", "x_τ"),
            Output("stefan_number", "Stefan number of the new phase.", "1", "Ste"),
            Output(
                "quasi_steady_ratio",
                "Thickness of the simple Stefan formula over this one, at the same time.",
                "1",
                "x_q",
            ),
            Output("growth_rate", "Thickness after one hour; it grows with the root of the time.", "mm/hour**0.5", "b"),
        ),
        formulas=(
            "Ste = c_1·|t_p − t_0|/L_h, α_1 = k_1/(ρ·c_1), α_2 = k_2/(ρ·c_2), ν = √(α_1/α_2)",
            ("exp(−λ²)/erf λ − (k_2/k_1)·ν·((t_i − t_p)/(t_p − t_0))·exp(−ν²·λ²)/erfc(ν·λ) = λ·√π/Ste, solved for λ"),
            "x_τ = 2·λ·√(α_1·τ), τ_t = x_t²/(4·λ²·α_1)",
            "x_q = √(Ste/2)/λ",
            "b = 2·λ·√α_1",
        ),
        assumptions=(
            "The body is thick, has one temperature at the start and freezes at one temperature.",
            "Density and properties of each phase are constant.",
        ),
        limitations=(
            "A film or a wall at the surface is not covered: see mechanical/H-2201.",
            "Convection in the liquid and mushy zones of alloys are not covered.",
        ),
        sources=(NEUMANN,),
        related=(
            "mechanical/H-2201",
            "mechanical/H-2101",
        ),
        formula=_formula,
    )
)
