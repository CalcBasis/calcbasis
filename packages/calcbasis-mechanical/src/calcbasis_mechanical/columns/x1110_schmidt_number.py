"""mechanical/X-1110 — Schmidt number and time of diffusion."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ZERO, own, positive, temperature

CALC_ID = "mechanical/X-1110"


SCALING = own(
    "Diffusion coefficient at another state",
    "Ratio of two values of the Fuller equation for a gas and of the Stokes-Einstein equation for a liquid; the time "
    "follows from the series for diffusion into a flat layer.",
)


def _formula(v, ctx):
    warm = (v["temperature"] + ZERO) / (v["known_temperature"] + ZERO)
    if v["phase"] == "gas":
        ratio = warm**1.75 * v["known_pressure"] / v["pressure"]
    else:
        if v["known_viscosity"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: a liquid needs known_viscosity.", hint="Give both viscosities."
            )
        ratio = warm * v["known_viscosity"] / v["viscosity"]
    wanted = ratio * v["diffusivity"]
    return {
        "diffusivity_wanted": wanted,
        "ratio": ratio,
        "schmidt_number": v["viscosity"] / 1000.0 / (v["density"] * wanted),
        "diffusion_time": (v["layer"] / 1000.0) ** 2 / wanted,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Schmidt number, diffusivity at another temperature and time of diffusion",
        version="1.0.0",
        summary=(
            "Carries a diffusion coefficient from the state where it was measured to another temperature and "
            "pressure and gives the Schmidt number and the time in which a layer evens out."
        ),
        keywords=(
            "Schmidt number",
            "diffusivity temperature correction",
            "diffusion time",
            "diffusion coefficient pressure correction",
            "施密特数",
            "扩散系数 温度换算",
            "扩散时间",
            "扩散系数 压力换算",
        ),
        inputs=(
            Param("phase", "Phase in which the substance diffuses.", kind="choice", choices=("gas", "liquid")),
            positive("diffusivity", "Diffusion coefficient at the known state.", "m**2/s", "D_1", hard_max=1.0),
            temperature("known_temperature", "Temperature of the known value.", "t_1"),
            temperature("temperature", "Temperature wanted.", "t_2"),
            positive(
                "known_pressure",
                "Absolute pressure of the known value, for a gas.",
                "kPa",
                "P_1",
                default=101.325,
                default_reason="one atmosphere",
            ),
            positive(
                "pressure",
                "Absolute pressure wanted, for a gas.",
                "kPa",
                "P_2",
                default=101.325,
                default_reason="one atmosphere",
            ),
            positive(
                "known_viscosity",
                "Dynamic viscosity at the temperature of the known value, for a liquid.",
                "mPa*s",
                "μ_1",
                required=False,
            ),
            positive("viscosity", "Dynamic viscosity at the temperature wanted.", "mPa*s", "μ_2"),
            positive("density", "Density at the state wanted.", "kg/m**3", "ρ"),
            positive(
                "layer",
                "Thickness of a layer that is open on one side.",
                "mm",
                "L",
                default=1.0,
                default_reason="results for 1 mm",
            ),
        ),
        outputs=(
            Output("diffusivity_wanted", "Diffusion coefficient at the state wanted.", "m**2/s", "D_2"),
            Output("ratio", "Coefficient over the known one.", "1", "r_D"),
            Output("schmidt_number", "Schmidt number.", "1", "Sc"),
            Output("diffusion_time", "Time after which 93 % of the way to the final mean content is done.", "s", "τ_D"),
        ),
        formulas=(
            "gas: D_2 = D_1·(T_2/T_1)^1.75·P_1/P_2",
            "liquid: D_2 = D_1·(T_2/T_1)·μ_1/μ_2",
            "r_D = D_2/D_1",
            "Sc = μ_2/(ρ·D_2)",
            "τ_D = L²/D_2",
        ),
        assumptions=(
            "T is the absolute temperature.",
            (
                "A gas follows the exponent 1.75 of Fuller; in a liquid D·μ/T stays constant, as in the equation of "
                "Stokes and Einstein."
            ),
        ),
        limitations=(
            "Far from the known state measure or estimate again with mechanical/X-1105 or mechanical/X-1107.",
            "For a gas the pressure should stay below about 10 bar.",
        ),
        sources=(SCALING,),
        related=(
            "mechanical/X-1105",
            "mechanical/X-1107",
            "mechanical/X-5102",
            "mechanical/X-5108",
        ),
        formula=_formula,
    )
)
