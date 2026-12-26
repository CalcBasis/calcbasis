"""mechanical/U-6301 — shrinking core with a gas."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GAS_CONSTANT, ZERO, bisect, missing, one_of, own, positive, temperature

CALC_ID = "mechanical/U-6301"


def _progress(s: int, x: float) -> tuple[float, float]:
    """Shares of the layer time and of the reaction time that have passed at conversion x."""
    rest = 1.0 - x
    if s == 1:
        return x * x, x
    if s == 2:
        return x + (rest * math.log(rest) if rest > 0.0 else 0.0), 1.0 - math.sqrt(rest)
    return 1.0 - 3.0 * rest ** (2.0 / 3.0) + 2.0 * rest, 1.0 - rest ** (1.0 / 3.0)


def _formula(v, ctx):
    gas = v["gas_concentration"]
    if one_of(CALC_ID, v, ("gas_concentration", "pressure")) == "pressure":
        if v["gas_share"] is None or v["temperature"] is None:
            raise missing(CALC_ID, "the pressure needs both others.", "Give gas_share and temperature.")
        gas = 1e5 * v["pressure"] * v["gas_share"] / (GAS_CONSTANT * (v["temperature"] + ZERO))
    s = {"plate": 1, "cylinder": 2, "sphere": 3}[v["shape"]]
    size = v["size"] / 1000.0
    load = v["solid_concentration"] * size / (v["solid_moles"] * gas) / 60.0
    film = 0.0 if v["film_coefficient"] is None else load / (s * v["film_coefficient"])
    layer = 0.0 if v["layer_diffusivity"] is None else load * size / (2.0 * s * v["layer_diffusivity"] / 1e4)
    surface = 0.0 if v["reaction_constant"] is None else load / v["reaction_constant"]
    total = film + layer + surface
    if total <= 0.0:
        raise missing(
            CALC_ID, "no resistance is given.", "Give film_coefficient, layer_diffusivity or reaction_constant."
        )

    def passed(x):
        a, b = _progress(s, x)
        return film * x + layer * a + surface * b

    if one_of(CALC_ID, v, ("conversion", "time")) == "conversion":
        x = v["conversion"]
        time = passed(x)
    else:
        time = v["time"]
        x = 1.0 if time >= total else bisect(lambda y: passed(y) - time, 0.0, 1.0)
        if time > total:
            ctx.warn("complete", "The solid has reacted completely before this time.")
    return {
        "time_result": time,
        "conversion_result": x,
        "complete_time": total,
        "film_time": film,
        "layer_time": layer,
        "reaction_time": surface,
        "core_share": (1.0 - x) ** (1.0 / s),
        "gas_used": gas,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gas-solid reaction by the shrinking core model: time and conversion",
        version="1.0.0",
        summary=(
            "Time for a plate, long cylinder or sphere to react with a gas to a wanted conversion, or the "
            "conversion after a time, with gas film, ash layer and surface reaction in series, and the share of "
            "each."
        ),
        keywords=(
            "shrinking core model",
            "gas-solid reaction time",
            "ash layer diffusion",
            "roasting time",
            "desulfurization sorbent",
            "unreacted core",
            "complete conversion time",
            "缩核模型",
            "气固反应",
            "灰层扩散",
            "焙烧时间",
            "完全转化时间",
            "脱硫剂",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the particle.",
                kind="choice",
                choices=("sphere", "cylinder", "plate"),
                default="sphere",
                default_reason="also fits grains",
            ),
            positive("size", "Radius of the sphere or long cylinder, half thickness of the plate.", "mm", "R"),
            positive("solid_concentration", "Moles of the reacting solid per volume of particle.", "mol/m**3", "C_B"),
            positive(
                "solid_moles",
                "Moles of solid that react with one mole of gas.",
                "1",
                "b",
                required=False,
                default=1.0,
                default_reason="one to one",
            ),
            positive(
                "gas_concentration",
                "Concentration of the reacting gas far from the particle. Give this, or pressure, gas_share and temperature.",
                "mol/m**3",
                "C_g",
                required=False,
            ),
            positive("pressure", "Absolute pressure of the gas.", "bar", "p", required=False),
            Param(
                "gas_share",
                "Mole fraction of the reacting gas.",
                unit="1",
                symbol="y_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            temperature("temperature", "Temperature of the gas.", "t", required=False),
            positive(
                "film_coefficient",
                "Mass transfer coefficient of the gas film (see U-6011).",
                "m/s",
                "k_g",
                required=False,
                default_reason="no resistance of the film",
            ),
            positive(
                "layer_diffusivity",
                "Effective diffusivity of the gas in the layer of product (see U-6001).",
                "cm**2/s",
                "D_e",
                required=False,
                default_reason="no resistance of the layer",
            ),
            positive(
                "reaction_constant",
                "First order rate constant per surface of the core.",
                "m/s",
                "k_s",
                required=False,
                default_reason="no resistance of the reaction",
            ),
            Param(
                "conversion",
                "Wanted conversion of the solid. Give this or the time.",
                unit="1",
                symbol="X_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            positive("time", "Time of reaction.", "min", "θ_g", required=False),
        ),
        outputs=(
            Output("time_result", "Time.", "min", "θ"),
            Output("conversion_result", "Conversion of the solid.", "1", "X"),
            Output("complete_time", "Time for complete conversion.", "min", "θ_1"),
            Output("film_time", "Part of the complete time due to the film.", "min", "θ_f"),
            Output("layer_time", "Part of the complete time due to the layer.", "min", "θ_a"),
            Output("reaction_time", "Part of the complete time due to the reaction.", "min", "θ_r"),
            Output("core_share", "Size of the core over size of the particle.", "1", "r_c"),
            Output("gas_used", "Concentration of the gas.", "mol/m**3", "C_u"),
        ),
        formulas=(
            "C_u = C_g, or 10⁵·p·y_g/(R_g·T)",
            (
                "θ_f = C_B·R/(s·b·k_g·C_u), θ_a = C_B·R²/(2·s·b·D_e·C_u), θ_r = C_B·R/(b·k_s·C_u), s = 1, 2, 3 for "
                "plate, cylinder, sphere"
            ),
            "θ = θ_f·X + θ_a·p(X) + θ_r·[1 − (1 − X)^(1/s)], r_c = (1 − X)^(1/s)",
            "p(X) = X² (plate), X + (1 − X)·ln(1 − X) (cylinder), 1 − 3·(1 − X)^(2/3) + 2·(1 − X) (sphere)",
        ),
        assumptions=(
            (
                "The size of the particle stays the same, the layer of product stays on it, and the reaction runs at "
                "a sharp front."
            ),
            (
                "First order in the gas, irreversible, constant temperature and gas concentration, quasi-steady "
                "diffusion."
            ),
        ),
        limitations=(
            "Porous solids that react through their whole volume need another model.",
            "For a mix of sizes work out each size and add up.",
            "Strong heat of reaction makes the core hotter than the gas.",
        ),
        sources=(
            own(
                "Shrinking core with three resistances in series",
                "Gas flow through film, layer and reacting surface set equal to the consumption of the solid, integrated in closed form for the three shapes.",
            ),
        ),
        related=(
            "mechanical/D-6006",
            "mechanical/U-6011",
            "mechanical/U-6001",
        ),
        formula=_formula,
    )
)
