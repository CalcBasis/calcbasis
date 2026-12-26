"""mechanical/Y-8203 — anodising thickness and time."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import FARADAY, FARADAY_CONSTANT, one_of

CALC_ID = "mechanical/Y-8203"


OXIDE_MASS = 101.96
METAL_MASS = 26.98


def _formula(v, ctx):
    # A/dm² over F to mol/(cm²·min), then cm to µm
    moles = 0.01 * v["current_density"] * 60.0 / FARADAY_CONSTANT
    rate = 1e4 * OXIDE_MASS * moles * v["oxide_share"] / 100.0 / (6.0 * v["coating_density"])
    loss = 1e4 * METAL_MASS * moles / (3.0 * v["metal_density"])
    if one_of(CALC_ID, v, ("thickness", "time")) == "thickness":
        layer = v["thickness"]
        time = layer / rate
    else:
        time = v["time"]
        layer = rate * time
    if loss > rate:
        ctx.warn("part_shrinks", "More metal is lost than oxide grows: the part gets smaller.")
    return {
        "layer_thickness": layer,
        "anodizing_time": time,
        "metal_loss": loss * time,
        "surface_growth": layer - loss * time,
        "inward_share": 100.0 * loss / rate,
        "growth_rate": rate,
        "rate_constant": v["current_density"] / rate,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Anodising thickness and time",
        version="1.0.0",
        summary="Oxide thickness on aluminium after a time or the time for a thickness, the metal consumed and the change of the size of the part.",
        keywords=(
            "anodizing",
            "anodising",
            "hard anodizing",
            "oxide thickness",
            "dimensional change",
            "阳极氧化",
            "氧化膜厚",
            "硬质阳极氧化",
            "尺寸变化",
        ),
        inputs=(
            Param(
                "current_density", "Current density.", unit="A/dm**2", symbol="j", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "coating_density",
                "Density of the oxide layer with its pores.",
                unit="g/cm**3",
                symbol="ρ_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "oxide_share",
                "Share of the charge that ends as oxide in the layer.",
                unit="percent",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "thickness",
                "Thickness wanted.",
                unit="um",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "time",
                "Time, to get the thickness.",
                unit="min",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "metal_density",
                "Density of the aluminium alloy.",
                unit="g/cm**3",
                symbol="ρ_m",
                required=False,
                default=2.7,
                default_reason="aluminium",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("layer_thickness", "Thickness of the layer.", "um", "s_o"),
            Output("anodizing_time", "Time.", "min", "t_a"),
            Output("metal_loss", "Thickness of the metal used up.", "um", "s_l"),
            Output("surface_growth", "Outward growth of each surface.", "um", "s_g"),
            Output("inward_share", "Metal loss over layer thickness.", "percent", "p_i"),
            Output("growth_rate", "Growth of the layer.", "um/min", "r"),
            Output("rate_constant", "Current density times time per thickness.", "A*min/(dm**2*um)", "k_a"),
        ),
        formulas=(
            "s_o = M_o·j·η·t/(6·F·ρ_o), M_o = 101.96 g/mol (Al₂O₃)",
            "s_l = M_m·j·t/(3·F·ρ_m), M_m = 26.98 g/mol",
            "s_g = s_o − s_l",
        ),
        assumptions=(
            "The whole current oxidises aluminium: 2 Al + 3 H₂O → Al₂O₃ + 6 H⁺ + 6 e⁻.",
            "Oxide that the bath dissolves is counted through oxide_share.",
        ),
        limitations=(
            "Density and share depend on alloy, acid and temperature; find them once from a weighed panel.",
            "Thick layers in a warm bath stop growing; the law then no longer holds.",
            "Holes and threads change by the growth on each side.",
        ),
        sources=(FARADAY,),
        related=(
            "mechanical/Y-8202",
            "mechanical/A-8303",
        ),
        formula=_formula,
    )
)
