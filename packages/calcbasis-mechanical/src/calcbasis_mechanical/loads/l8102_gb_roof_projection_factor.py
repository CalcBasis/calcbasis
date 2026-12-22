"""mechanical/L-8102 — seismic effects of small structures on the roof, GB/T 50011 5.2.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_seismic_sources import gb50011

CALC_ID = "mechanical/L-8102"
FACTOR = 3.0


def _formula(v, ctx):
    method = v["analysis_method"]
    if method == "skylight_frame":
        raise CalcError("out_of_scope", f"{CALC_ID}: skylight frames of single-storey factories follow chapter 9.",
                        hint="GB 50011 5.2.4 sends skylight frames of single-storey factories to chapter 9.")  # fmt: skip
    factor = FACTOR if method == "base_shear" else 1.0
    if method == "modal":
        ctx.warn("modal", "With the modal method the roof structure is one mass of the model; no factor applies.")
    else:
        ctx.warn("not_passed_down", "The increase stays in the roof structure and the members connected to it; "
                 "it is not passed down to the storeys below.")  # fmt: skip
    out = {"amplification_factor": factor}
    if v["seismic_effect"] is not None:
        out["amplified_effect"] = factor * v["seismic_effect"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Roof projection seismic factor 3 under the base shear method (GB 50011)",
        version="1.0.0",
        summary=(
            "Factor 3 on the seismic effects of penthouses, parapets, chimneys and other small structures on "
            "the roof when the base shear method is used (GB/T 50011-2010 (2024 edition) 5.2.4); not passed "
            "down, but included for the members connected to them."
        ),
        keywords=(
            "GB 50011",
            "roof projection",
            "penthouse",
            "parapet",
            "突出屋面",
            "屋顶间",
            "女儿墙",
            "增大系数3",
            "鞭梢效应",
            "抗震",
        ),  # fmt: skip
        inputs=(
            Param(
                "analysis_method",
                "base_shear, modal (roof structure as a mass) or skylight_frame.",
                kind="choice",
                choices=("base_shear", "modal", "skylight_frame"),
            ),  # fmt: skip
            Param(
                "seismic_effect",
                "Seismic effect of the roof structure from the base shear method (any unit).",
                unit="1",
                symbol="S_E",
                required=False,
            ),  # fmt: skip
        ),
        outputs=(
            Output("amplification_factor", "Factor on the roof structure's seismic effect.", "1", "η_r"),
            Output("amplified_effect", "Increased seismic effect.", "1", "η_r S_E"),
        ),
        formulas=("S_E,roof = 3 S_E (base shear method), not passed down",),
        assumptions=("The effect is of one kind (moment, shear, force) in any consistent unit.",),
        limitations=("Skylight frames of single-storey factories (chapter 9) are not covered.",),
        sources=(
            gb50011(
                "5.2.4",
                "With the base shear method the seismic effects of penthouses, parapets, chimneys on the roof "
                "should be multiplied by 3, not passed down but included for the members connected to them; "
                "with the modal method the roof part may be a mass; skylight frames follow chapter 9.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-8101",),
        formula=_formula,
    )
)
