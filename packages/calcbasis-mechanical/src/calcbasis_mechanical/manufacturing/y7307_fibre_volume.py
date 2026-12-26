"""mechanical/Y-7307 — fibre volume fraction, laminate thickness and resin."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import LAMINATE, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-7307"


def _formula(v, ctx):
    names = ("thickness", "fibre_volume", "fibre_mass")
    need(CALC_ID, v, (v["known"],), f"known = {v['known']}")
    reject_unused(CALC_ID, v, tuple(n for n in names if n != v["known"]), f"known = {v['known']}")
    fibre, resin, voids = v["fibre_density"], v["resin_density"], v["void_share"] / 100.0
    solid = v["layers"] * v["areal_weight"] / fibre / 1000.0  # mm of pure fibre
    if v["known"] == "thickness":
        share = solid / v["thickness"]
    elif v["known"] == "fibre_volume":
        share = v["fibre_volume"] / 100.0
    else:
        mass = v["fibre_mass"] / 100.0
        share = mass * (1.0 - voids) * resin / (fibre * (1.0 - mass) + mass * resin)
    left = 1.0 - share - voids
    if left < 0.0:
        raise scope_error(CALC_ID, "fibre and voids fill more than the laminate.", "Check thickness and layers.")
    if share > 0.7:
        ctx.warn("little_resin", "More than 70 % fibre can hardly be wetted and pressed in practice.")
    thick = solid / share
    density = share * fibre + left * resin
    return {
        "fibre_volume_share": 100.0 * share,
        "fibre_mass_share": 100.0 * share * fibre / density,
        "laminate_thickness": thick,
        "layer_thickness": thick / v["layers"],
        "laminate_density": density,
        "fibre_total": v["layers"] * v["areal_weight"] * v["area"] / 1000.0,
        "resin_total": (1.0 + v["resin_waste"] / 100.0) * v["area"] * thick * left * resin,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fibre volume fraction, laminate thickness and resin",
        version="1.0.0",
        summary="Fibre volume fraction, thickness and resin of a laminate from the layers of fabric and one known value: thickness, fibre volume fraction or fibre mass fraction.",
        keywords=(
            "fibre volume fraction",
            "fiber volume",
            "laminate thickness",
            "resin consumption",
            "composite",
            "纤维体积分数",
            "铺层厚度",
            "树脂用量",
            "复合材料",
            "层合板",
        ),
        inputs=(
            Param("layers", "Number of layers.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "areal_weight",
                "Mass of one layer of fabric per area.",
                unit="g/m**2",
                symbol="W_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fibre_density",
                "Density of the fibre.",
                unit="g/cm**3",
                symbol="ρ_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "resin_density",
                "Density of the cured resin.",
                unit="g/cm**3",
                symbol="ρ_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "void_share",
                "Share of voids in the volume.",
                unit="percent",
                symbol="v_v",
                required=False,
                default=0.0,
                default_reason="no voids",
                hard_min=0.0,
                hard_max=50.0,
            ),
            Param("known", "Which value is known.", kind="choice", choices=("thickness", "fibre_volume", "fibre_mass")),
            Param(
                "thickness",
                "Thickness of the laminate.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fibre_volume",
                "Fibre volume fraction.",
                unit="percent",
                symbol="V_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "fibre_mass",
                "Fibre mass fraction.",
                unit="percent",
                symbol="M_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=99.0,
            ),
            Param(
                "area",
                "Area of the laminate.",
                unit="m**2",
                symbol="A",
                required=False,
                default=1.0,
                default_reason="one square metre",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "resin_waste",
                "Resin left in cup, hoses and bleeder, over resin in the part.",
                unit="percent",
                symbol="w",
                required=False,
                default=0.0,
                default_reason="no waste",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("fibre_volume_share", "Fibre volume fraction.", "percent", "φ_f"),
            Output("fibre_mass_share", "Fibre mass fraction.", "percent", "ψ_f"),
            Output("laminate_thickness", "Thickness.", "mm", "t_l"),
            Output("layer_thickness", "Thickness of one layer.", "mm", "t_1"),
            Output("laminate_density", "Density.", "g/cm**3", "ρ_l"),
            Output("fibre_total", "Mass of fabric.", "kg", "m_f"),
            Output("resin_total", "Resin to mix, with waste.", "kg", "m_r"),
        ),
        formulas=(
            "φ_f = n·W_f/(ρ_f·t_l)",
            "ψ_f = φ_f·ρ_f/ρ_l, ρ_l = φ_f·ρ_f + (1 − φ_f − v_v)·ρ_r",
            "m_r = (1 + w)·A·t_l·(1 − φ_f − v_v)·ρ_r",
        ),
        assumptions=(
            "All layers are the same fabric; a mix is entered with its mean areal weight.",
            "The resin fills all space that is not fibre or void.",
        ),
        limitations=(
            "Cores, coatings and peel plies are not counted.",
            "Resin shrinks while it cures; use the cured density.",
            "The remark on 70 % is a rule of thumb.",
        ),
        sources=(LAMINATE,),
        related=("mechanical/Y-7308",),
        formula=_formula,
    )
)
