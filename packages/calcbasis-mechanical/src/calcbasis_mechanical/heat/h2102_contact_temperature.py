"""mechanical/H-2102 — two thick bodies brought into contact."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature
from ._transient import AHTT_SEMI

CALC_ID = "mechanical/H-2102"


CONTACT_SOURCE = own(
    "Two semi-infinite bodies in perfect contact",
    "Derived from the error function solution of both bodies with equal temperature and equal heat flux at the "
    "common surface.",
)


def _formula(v, ctx):
    e1, e2 = (math.sqrt(v[f"conductivity_{i}"] * v[f"density_{i}"] * v[f"specific_heat_{i}"]) for i in (1, 2))
    t1, t2 = v["temperature_1"], v["temperature_2"]
    contact = (e1 * t1 + e2 * t2) / (e1 + e2)
    out = {"contact_temperature": contact, "effusivity_1": e1, "effusivity_2": e2}
    if v["time"] is not None:
        flux = e1 * (contact - t1) / math.sqrt(math.pi * v["time"])
        out["heat_flux"], out["heat_per_surface"] = flux, 2.0 * flux * v["time"] / 1000.0
    if v["depth"] is not None:
        if v["time"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: depth needs time.", hint="Give the time since the contact.")
        alpha = v["conductivity_1"] / (v["density_1"] * v["specific_heat_1"])
        z = v["depth"] / 1000.0 / (2.0 * math.sqrt(alpha * v["time"]))
        out["depth_temperature"] = contact + (t1 - contact) * math.erf(z)
    if v["contact_limit"] is not None:
        limit = v["contact_limit"]
        out["limit_temperature_2"] = limit + (limit - t1) * e1 / e2
        if out["limit_temperature_2"] < -273.15:
            raise scope_error(CALC_ID, "no body 2 can cool the contact that far.", "Check the limit.")
        if (contact - limit) * (limit - t1) > 0.0:
            ctx.warn("limit_passed", "The contact passes the limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Contact temperature of two bodies that touch suddenly",
        version="1.0.0",
        summary=(
            "Temperature that the common surface takes at once when two thick bodies of different temperature "
            "touch, with the heat that passes: a hand on hot metal or wood, melt on a mould, food on a plate; "
            "also how hot a surface may be to touch."
        ),
        keywords=(
            "contact temperature two bodies",
            "thermal effusivity touch",
            "semi-infinite bodies in contact",
            "touching a hot surface temperature",
            "interface temperature mould casting",
            "接触温度",
            "两物体突然接触",
            "蓄热系数 接触",
            "触摸热表面温度",
            "界面温度",
        ),
        inputs=(
            temperature("temperature_1", "Temperature of body 1 before the contact.", "t_1"),
            positive("conductivity_1", "Thermal conductivity of body 1.", "W/(m*K)", "k_1"),
            positive("density_1", "Density of body 1.", "kg/m**3", "ρ_1"),
            positive("specific_heat_1", "Specific heat of body 1.", "J/(kg*K)", "c_1"),
            temperature("temperature_2", "Temperature of body 2 before the contact.", "t_2"),
            positive("conductivity_2", "Thermal conductivity of body 2.", "W/(m*K)", "k_2"),
            positive("density_2", "Density of body 2.", "kg/m**3", "ρ_2"),
            positive("specific_heat_2", "Specific heat of body 2.", "J/(kg*K)", "c_2"),
            positive("time", "Time since the contact, for the heat that passes.", "s", "τ", required=False),
            Param(
                "depth",
                "Depth in body 1 at which the temperature is wanted after that time.",
                unit="mm",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
            temperature(
                "contact_limit", "Highest or lowest contact temperature that body 1 may see.", "t_l", required=False
            ),
        ),
        outputs=(
            Output("contact_temperature", "Temperature of the common surface.", "degC", "t_c"),
            Output("effusivity_1", "Thermal effusivity of body 1.", "J/(m**2*K*s**0.5)", "e_1"),
            Output("effusivity_2", "Thermal effusivity of body 2.", "J/(m**2*K*s**0.5)", "e_2"),
            Output("heat_flux", "Heat flux from body 2 into body 1 at the time.", "W/m**2", "q_A"),
            Output("heat_per_surface", "Heat passed until then.", "kJ/m**2", "q_s"),
            Output("depth_temperature", "Temperature in body 1 at the depth and time.", "degC", "t_x"),
            Output(
                "limit_temperature_2",
                "Temperature of body 2 at which the contact just meets the limit.",
                "degC",
                "t_2l",
            ),
        ),
        formulas=(
            "e = √(k·ρ·c)",
            "t_c = (e_1·t_1 + e_2·t_2)/(e_1 + e_2)",
            "q_A = e_1·(t_c − t_1)/√(π·τ), q_s = 2·q_A·τ",
            "t_x = t_c + (t_1 − t_c)·erf(x/(2·√(α_1·τ))), α_1 = k_1/(ρ_1·c_1)",
            "t_2l = t_l + (t_l − t_1)·e_1/e_2",
        ),
        assumptions=(
            "Both bodies are thick and have one temperature before the contact.",
            "The contact is perfect: no gap, no film, no change of phase.",
        ),
        limitations=(
            (
                "Rough or dry contact passes less heat, so the real surface of body 1 stays nearer to its own "
                "temperature."
            ),
            "A thin coating or a thin sheet is not a thick body.",
        ),
        sources=(
            CONTACT_SOURCE,
            AHTT_SEMI,
        ),
        related=("mechanical/H-2101",),
        formula=_formula,
    )
)
