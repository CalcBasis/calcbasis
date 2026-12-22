"""mechanical/L-5102 — roof snow load s = μi Ce Ct sk, EN 1991-1-3 5.2 and 4.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_snow import EXPOSURE, en1991_1_3

CALC_ID = "mechanical/L-5102"


def _formula(v, ctx):
    ce = EXPOSURE[v["topography"]]
    sk, mu, ct = v["ground_snow_load"], v["shape_coefficient"], v["thermal_coefficient"]
    situation = v["situation"]
    out = {"exposure_coefficient": ce}
    if situation == "persistent":
        out["roof_snow_load"] = mu * ce * ct * sk
    elif situation == "exceptional_load":
        sad = v["c_esl"] * sk
        out["exceptional_ground_load"] = sad
        out["roof_snow_load"] = mu * ce * ct * sad
        ctx.warn("accidental", "Accidental design situation: exceptional snow load (5.2(3)P b, 4.3).")
    else:
        out["roof_snow_load"] = mu * sk
        ctx.warn("accidental", "Accidental design situation: exceptional drift with Annex B shape coefficients.")
    if ct < 1.0:
        ctx.warn("thermal", "Ct < 1.0 only for roofs with U > 1 W/m²K where the National Annex permits (5.2(8)).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Roof snow load (EN 1991-1-3)",
        version="1.0.0",
        summary=(
            "Snow load on the horizontal projection of a roof, s = μi Ce Ct sk for persistent and transient "
            "situations, with Ce from Table 5.1 (0.8, 1.0, 1.2) and Ct = 1.0 unless reduced; exceptional snow "
            "s = μi Ce Ct Cesl sk (Cesl = 2.0) and exceptional drift s = μi sk (EN 1991-1-3 5.2, 4.3)."
        ),
        keywords=(
            "EN 1991-1-3",
            "snow load",
            "exposure coefficient",
            "thermal coefficient",
            "exceptional snow",
            "欧标屋面雪载",
            "暴露系数",
            "热力系数",
            "异常雪荷载",
        ),  # fmt: skip
        inputs=(
            Param(
                "ground_snow_load", "Characteristic ground snow load.", unit="kN/m^2", symbol="s_k", hard_min=0.0
            ),  # fmt: skip
            Param(
                "shape_coefficient",
                "Snow load shape coefficient for the roof (L-5104 to L-5108).",
                unit="1",
                symbol="μ_i",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "topography",
                "windswept, normal or sheltered (Table 5.1).",
                kind="choice",
                choices=tuple(EXPOSURE),
                default="normal",
                default_reason="5.2(7): Ce = 1.0 unless specified for other topographies.",
            ),  # fmt: skip
            Param(
                "thermal_coefficient",
                "Thermal coefficient Ct.",
                unit="1",
                symbol="C_t",
                default=1.0,
                default_reason="5.2(8): Ct = 1.0 for all but high-transmittance roofs.",
                hard_min=0.0,
                hard_max=1.0,
            ),  # fmt: skip
            Param(
                "situation",
                "persistent, exceptional_load or exceptional_drift.",
                kind="choice",
                choices=("persistent", "exceptional_load", "exceptional_drift"),
                default="persistent",
                default_reason="Persistent / transient design situation.",
            ),  # fmt: skip
            Param(
                "c_esl",
                "Coefficient for exceptional snow loads.",
                unit="1",
                symbol="C_esl",
                default=2.0,
                default_reason="4.3(1) note: recommended Cesl = 2.0.",
                hard_min=0.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("roof_snow_load", "Snow load on the roof (horizontal projection).", "kN/m^2", "s"),
            Output("exposure_coefficient", "Exposure coefficient.", "1", "C_e", intermediate=True),
            Output(
                "exceptional_ground_load", "Design exceptional ground snow load.", "kN/m^2", "s_Ad", intermediate=True
            ),  # fmt: skip
        ),
        formulas=(
            "s = μ_i C_e C_t s_k (5.1); s = μ_i C_e C_t s_Ad (5.2), s_Ad = C_esl s_k (4.1); s = μ_i s_k (5.3)",
            "C_e = 0.8 windswept, 1.0 normal, 1.2 sheltered",
        ),  # fmt: skip
        assumptions=("Load acts vertically on the horizontal projection (5.2(4)).",),
        limitations=("sk comes from the National Annex map (Annex C); shape coefficients are separate.",),
        sources=(
            en1991_1_3(
                "5.2(3)P, (4), (7), (8), Table 5.1; 4.3(1)",
                "s = μi Ce Ct sk; s = μi Ce Ct sAd; s = μi sk; Ce 0.8 windswept, 1.0 normal, 1.2 sheltered; "
                "Ct = 1.0 except roofs with thermal transmittance > 1 W/m²K; sAd = Cesl sk, Cesl 2.0.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-5104", "mechanical/L-5202"),
        formula=_formula,
    )
)
