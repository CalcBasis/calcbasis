"""mechanical/D-4009 — diffusivity of moisture and its activation energy."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ARRHENIUS, DIFFUSION, THIN_LAYER, positive

CALC_ID = "mechanical/D-4009"

# first root squared of the series: slab with its half thickness, long cylinder, sphere with the radius
ROOTS = {"slab": (math.pi / 2.0) ** 2, "cylinder": 2.404825557695773**2, "sphere": math.pi**2}
GAS = 8.314463


def _formula(v, ctx):
    path = v["diffusion_path"] / 1000.0
    factor = path**2 / ROOTS[v["shape"]] / 3600.0
    first = v["drying_constant"] * factor  # m²/s
    out = {"diffusivity": first}
    t1 = v["temperature"] + 273.15
    k2, second = v["second_drying_constant"], v["second_temperature"]
    if (k2 is None) != (second is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the second test needs its drying constant and its temperature.",
            hint="Give both or leave both out.",
        )
    energy = v["activation_energy"]
    if k2 is not None:
        if energy is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the second test and the activation energy say the same thing.",
                hint="Give one of them.",
            )
        t2 = second + 273.15
        if t1 == t2:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the two tests were made at the same temperature.",
                hint="Two different temperatures are needed.",
            )
        out["second_diffusivity"] = k2 * factor
        energy = GAS * math.log(k2 / v["drying_constant"]) / (1.0 / t1 - 1.0 / t2) / 1000.0
        if energy <= 0.0:
            ctx.warn("falls_with_temperature", "The diffusivity falls with the temperature; check the tests.")
        elif abs(t1 - t2) < 5.0:
            ctx.warn("close_temperatures", "The temperatures are close together; the energy is then uncertain.")
    if energy is not None:
        out["activation_energy_result"] = energy
        wanted = v["wanted_temperature"]
        if wanted is not None:
            change = math.exp(energy * 1000.0 / GAS * (1.0 / t1 - 1.0 / (wanted + 273.15)))
            out["wanted_diffusivity"] = first * change
            out["wanted_drying_constant"] = v["drying_constant"] * change
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective moisture diffusivity and activation energy",
        version="1.0.0",
        summary=(
            "Diffusivity of moisture in a product from the drying constant of a test, and the activation energy "
            "from tests at two temperatures, to find the diffusivity at a third one."
        ),
        keywords=(
            "effective diffusivity",
            "Fick's law drying",
            "Arrhenius drying",
            "activation energy of drying",
            "slope method diffusivity",
            "有效水分扩散系数",
            "干燥活化能",
            "菲克定律",
            "阿伦尼乌斯",
        ),
        inputs=(
            Param(
                "shape", "Shape of the pieces.", kind="choice", choices=("slab", "cylinder", "sphere"), required=True
            ),
            positive(
                "diffusion_path",
                "Half thickness of a slab that dries from both sides, the full thickness if it dries from one side, or the radius.",
                "mm",
                "L",
            ),
            positive(
                "drying_constant",
                "Slope of the logarithm of the moisture ratio over the time, for instance the k of the Henderson-Pabis model from mechanical/D-4008.",
                "1/hour",
                "k_1",
            ),
            Param("temperature", "Temperature of the test.", unit="degC", symbol="t_1", hard_min=-50.0, hard_max=300.0),
            positive(
                "second_drying_constant",
                "Slope in a second test with the same pieces.",
                "1/hour",
                "k_2",
                required=False,
            ),
            Param(
                "second_temperature",
                "Temperature of the second test.",
                unit="degC",
                symbol="t_2",
                hard_min=-50.0,
                hard_max=300.0,
                required=False,
            ),
            Param(
                "activation_energy",
                "Activation energy, if it is known instead.",
                unit="kJ/mol",
                symbol="E_a",
                required=False,
                hard_min=0.0,
                hard_max=500.0,
            ),
            Param(
                "wanted_temperature",
                "Temperature at which the diffusivity is wanted.",
                unit="degC",
                symbol="t_3",
                hard_min=-50.0,
                hard_max=300.0,
                required=False,
            ),
        ),
        outputs=(
            Output("diffusivity", "Effective diffusivity in the test.", "m**2/s", "D_1"),
            Output("second_diffusivity", "Effective diffusivity in the second test.", "m**2/s", "D_2"),
            Output("activation_energy_result", "Activation energy.", "kJ/mol", "E_r"),
            Output("wanted_diffusivity", "Diffusivity at the wanted temperature.", "m**2/s", "D_3"),
            Output("wanted_drying_constant", "Drying constant of the same pieces there.", "1/hour", "k_3"),
        ),
        formulas=(
            "D = k·(L/1000)²/(3600·β²), with β = π/2 for a slab, 2.404826 for a cylinder, π for a sphere",
            "E_r = R·ln(k_2/k_1)/(1/T_1 − 1/T_2)/1000",
            "D_3 = D_1·exp[1000·E_r/R·(1/T_1 − 1/T_3)]",
            "k_3 = k_1·D_3/D_1",
        ),
        assumptions=(
            ("The later part of the drying, where only the first term of the series of Fick's law counts."),
            ("The surface is at the equilibrium moisture and the pieces do not shrink."),
        ),
        limitations=(
            (
                "Take the slope from readings with a moisture ratio below about 0.6; the early readings give "
                "other values."
            ),
            ("Shrinkage and the resistance of the air film are hidden in the effective value."),
        ),
        sources=(
            DIFFUSION,
            ARRHENIUS,
            THIN_LAYER,
        ),
        related=(
            "mechanical/D-4006",
            "mechanical/D-4008",
            "mechanical/D-4007",
        ),
        formula=_formula,
    )
)
