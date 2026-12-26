"""mechanical/X-1108 — diffusion in a gas mixture."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-1108"


STEFAN = own(
    "Equation of Stefan and Maxwell for one component",
    "Set equal to the equation for a pair, with the flux of each gas.",
)
WILKE = Source(
    title="Diffusional properties of multicomponent gases",
    publisher="C. R. Wilke, Chemical Engineering Progress 46, 95-104",
    year=1950,
    license_status="method_cited",
    note="Case with all other gases at rest; it follows from the derivation and was not read in the original.",
)


def _formula(v, ctx):
    y, rows = v["fraction"], v["others"]
    whole = y + sum(row["fraction"] for row in rows)
    if abs(whole - 1.0) > 0.005:
        raise value_error(
            CALC_ID,
            f"the mole fractions add up to {whole:.4g}, not to 1.",
            "The component and the others make up the whole gas.",
        )
    y /= whole
    shares = [row["fraction"] / whole for row in rows]
    at_rest = [share / row["diffusivity"] for share, row in zip(shares, rows, strict=True)]
    drift = y * (1.0 + sum(row["flux_ratio"] for row in rows))
    moving = sum((share - y * row["flux_ratio"]) / row["diffusivity"] for share, row in zip(shares, rows, strict=True))
    top = 1.0 - drift
    if abs(top) < 1e-9 or abs(moving) * min(row["diffusivity"] for row in rows) < 1e-9 or top / moving <= 0.0:
        raise scope_error(
            CALC_ID,
            "with these fluxes no positive coefficient describes the diffusion.",
            "The other gases drive the component; solve the equations of all components together.",
        )
    if not 0.5 < moving / sum(at_rest) * (1.0 - y) / top < 2.0:
        ctx.warn("strong_coupling", "The fluxes of the other gases change the coefficient by more than a factor of 2.")
    return {
        "effective_diffusivity": top / moving,
        "stagnant_diffusivity": (1.0 - y) / sum(at_rest),
        "drift": drift,
        "largest_resistance": float(at_rest.index(max(at_rest)) + 1),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective diffusion coefficient of a component in a gas mixture",
        version="1.0.0",
        summary=(
            "Diffusion coefficient with which one component of a gas mixture can be treated like in a pair, from "
            "its coefficients in each other gas and the fluxes of these gases."
        ),
        keywords=(
            "effective diffusivity in a mixture",
            "Wilke equation multicomponent diffusion",
            "Blanc law",
            "Stefan-Maxwell diffusion",
            "diffusion through stagnant gas mixture",
            "有效扩散系数",
            "多组分扩散系数",
            "Wilke 公式 扩散",
            "Stefan-Maxwell 方程",
        ),
        inputs=(
            Param("fraction", "Mole fraction of the diffusing component.", symbol="y_A", hard_min=0.0, hard_max=0.999),
            Param(
                "others",
                "The other gases of the mixture.",
                kind="table",
                min_rows=1,
                max_rows=10,
                fields=(
                    fraction("fraction", "Mole fraction of the gas.", "y_i"),
                    positive("diffusivity", "Diffusion coefficient of the component in this gas.", "m**2/s", "D_Ai"),
                    Param(
                        "flux_ratio",
                        "Molar flux of this gas over that of the component; negative when it moves the other way.",
                        symbol="r_i",
                        default=0.0,
                        default_reason="gas at rest",
                        hard_min=-100.0,
                        hard_max=100.0,
                    ),
                ),
            ),
        ),
        outputs=(
            Output("effective_diffusivity", "Effective diffusion coefficient.", "m**2/s", "D_m"),
            Output("stagnant_diffusivity", "Value when all other gases are at rest.", "m**2/s", "D_s"),
            Output("drift", "Share of the component in the total flux it is carried by.", "1", "f_A"),
            Output("largest_resistance", "Row number of the gas that hinders most.", "1", "i_m"),
        ),
        formulas=(
            "Stefan-Maxwell: −c·dy_A/dz = Σ (y_i·N_A − y_A·N_i)/D_Ai",
            "r_i = N_i/N_A",
            "f_A = y_A·(1 + Σ r_i)",
            "D_m = (1 − f_A)/Σ [(y_i − y_A·r_i)/D_Ai]",
            "D_s = (1 − y_A)/Σ (y_i/D_Ai)",
            "i_m: largest y_i/D_Ai",
        ),
        assumptions=(
            "Ideal gas at constant temperature and pressure.",
            "D_m goes with the equation for a pair: N_A = −c·D_m·dy_A/dz + y_A·ΣN.",
        ),
        limitations=(
            ("The value holds at one composition. Along a film the composition changes; take the mean of both sides."),
            "In liquids the coefficients depend on the composition themselves, so the rule is only for gases.",
        ),
        sources=(
            STEFAN,
            WILKE,
        ),
        related=(
            "mechanical/X-1105",
            "mechanical/X-1106",
            "mechanical/X-5106",
            "mechanical/X-5101",
        ),
        formula=_formula,
    )
)
