"""mechanical/M-1210 — influence of the surface roughness on the fatigue strength."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._notch_factors import FAMILY, FKM, LECTURE, RULE, din_roughness, fkm_roughness
from ._strength import optional

CALC_ID = "mechanical/M-1210"
ROUGHNESS = {"hard_min": 0.0, "hard_max": 1000.0}


def _formula(v, ctx):
    fkm, strength, rz = v["rule"] == "fkm", v["tensile_strength"], v["roughness"]
    if fkm and strength > 800.0 and v["material"].endswith("aluminium"):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: aluminium with {strength:g} MPa is not in use.",
            hint="Check the material and the unit of tensile_strength.",
        )

    def at(depth: float, shear: bool = False) -> float:
        return fkm_roughness(depth, strength, v["material"], shear) if fkm else din_roughness(depth, strength, shear)

    out = {"normal_factor": at(rz), "shear_factor": at(rz, True)}
    if out["normal_factor"] < 0.3:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the formula gives only {out['normal_factor']:.2g}; it is not meant for this strength and roughness.",
            hint="Take a smoother surface or test the part.",
        )
    if v["test_roughness"] is not None:
        out["corrected_normal"] = min(out["normal_factor"] / at(v["test_roughness"]), 1.0)
        out["corrected_shear"] = min(out["shear_factor"] / at(v["test_roughness"], True), 1.0)
    wanted = v["wanted_factor"]
    if wanted is not None:
        slope = 1.0 - at(10.0)
        # below 1 µm roughness no longer counts
        most = 10.0 ** min((1.0 - wanted) / slope, 3.0) if slope > 0.0 else 1000.0
        out["greatest_roughness"] = most
        if out["normal_factor"] < wanted * (1.0 - 1e-9):
            ctx.warn("too_rough", f"The surface has to be smoother: Rz at most {out['greatest_roughness']:.3g} µm.")
    if v["fatigue_limit"] is not None:
        out["reduced_limit"] = out["normal_factor"] * v["fatigue_limit"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Roughness factor of the fatigue strength",
        version="1.0.0",
        summary="Loss of fatigue strength from the roughness Rz of the surface, for normal and shear stress, by DIN 743 for steel "
        "shafts or by the FKM guideline for steel, cast iron and aluminium. Also gives the greatest roughness for a wanted factor.",
        keywords=(
            "surface finish factor",
            "roughness factor",
            "surface factor fatigue",
            "K_F sigma",
            "Rz fatigue strength",
            "FKM roughness factor",
            "DIN 743 roughness",
            "machined surface fatigue",
            "表面粗糙度系数",
            "表面系数",
            "粗糙度对疲劳强度的影响",
            "表面质量系数",
        ),
        inputs=(
            Param(
                "roughness",
                "Mean roughness depth Rz: about 1 polished, 6 ground or fine turned, 25 turned, 200 rolled or forged skin.",
                unit="um",
                symbol="Rz",
                **ROUGHNESS,
            ),
            Param(
                "tensile_strength",
                "Tensile strength of the part.",
                unit="MPa",
                symbol="R_m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2500.0,
            ),
            RULE,
            FAMILY,
            Param(
                "test_roughness",
                "Roughness of the bars on which a fatigue notch factor was measured, such as 20 µm for keyways.",
                unit="um",
                symbol="Rz_B",
                required=False,
                **ROUGHNESS,
            ),
            Param(
                "wanted_factor",
                "Factor for normal stress that the surface must reach.",
                symbol="K_req",
                required=False,
                hard_min=0.5,
                hard_max=1.0,
            ),
            optional("fatigue_limit", "Fatigue limit of the polished bar.", "MPa", "σ_W"),
        ),
        outputs=(
            Output("normal_factor", "Factor for tension and bending.", "1", "K_Fσ"),
            Output("shear_factor", "Factor for torsion.", "1", "K_Fτ"),
            Output("corrected_normal", "Factor against the test bars, tension and bending.", "1", "K_σB"),
            Output("corrected_shear", "Factor against the test bars, torsion.", "1", "K_τB"),
            Output("greatest_roughness", "Greatest Rz for the wanted factor.", "um", "Rz_max"),
            Output("reduced_limit", "Fatigue limit with this surface.", "MPa", "σ_WR"),
        ),
        formulas=(
            "DIN 743: K_Fσ = 1 − 0.22·lg Rz·(lg(R_m/20) − 1), K_Fτ = 0.575·K_Fσ + 0.425",
            "FKM: K_Fσ = 1 − a_R·lg Rz·lg(2·R_m/R_min), K_Fτ = 1 − f_τ·a_R·lg Rz·lg(2·R_m/R_min)",
            "K_σB = K_Fσ(Rz)/K_Fσ(Rz_B), K_τB = K_Fτ(Rz)/K_Fτ(Rz_B), at most 1",
            "Rz_max = 10^[(1 − K_req)/(1 − K_Fσ(10 µm))], at most 1000 µm",
            "σ_WR = K_Fσ·σ_W",
        ),
        assumptions=(
            "Rz in µm and R_m in MPa; the constants hold for these units. Rz below 1 µm counts as 1 µm.",
            "The roughness runs across the stress, as turning marks do in a bent shaft.",
        ),
        limitations=(
            "Multiply with the fatigue limit of smooth parts. At a notch DIN 743 and the FKM guideline add the loss: K = K_f + 1/K_Fσ − 1.",
            "Hardened, rolled or peened surfaces gain strength; see the hosted calculation mechanical/M-1316.",
            "Corrosion is not covered.",
        ),
        sources=(LECTURE, FKM),
        related=("mechanical/M-1301", "mechanical/M-1109", "mechanical/M-1101"),
        formula=_formula,
    )
)
