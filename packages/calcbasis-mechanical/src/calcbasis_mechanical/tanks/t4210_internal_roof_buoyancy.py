"""mechanical/T-4210 — buoyancy of an internal floating roof (API 650, H.4.2.1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import GRAVITY, OTHER_EDITIONS, api650, optional_zero, positive
from ._floating import GRAVITY_INPUT, product_density

CALC_ID = "mechanical/T-4210"
TWO_MEN = 2.2  # kN


def _formula(v, ctx):
    density = product_density(v["specific_gravity"])
    volume, lost = v["flotation_volume"], v["flooded_volume"]
    if lost >= volume:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the flooded volume is not smaller than the whole flotation volume.",
            hint="flotation_volume counts all compartments, and the open centre deck where there is one.",
        )
    weight = v["roof_mass"] * GRAVITY / 1000.0
    lift = density * volume * GRAVITY / 1000.0
    left = density * (volume - lost) * GRAVITY / 1000.0
    required = 2.0 * weight + v["seal_friction"]
    uses = (100.0 * required / lift, 100.0 * weight / left)
    if uses[0] > 100.0 * (1.0 + 1e-9):
        ctx.warn("not_enough_buoyancy", "The roof has to float with twice its weight and the friction of the seals.")
    if uses[1] > 100.0 * (1.0 + 1e-9):
        ctx.warn("sinks_when_flooded", "The roof sinks when these compartments are flooded.")
    elif left - weight < TWO_MEN * (1.0 - 1e-9):
        ctx.warn(
            "no_reserve_for_men", "With the flooded compartments less than 2.2 kN is left for two men on the roof."
        )
    return {
        "buoyancy": lift,
        "required_buoyancy": required,
        "required_volume": required * 1000.0 / GRAVITY / density,
        "flooded_buoyancy": left,
        "reserve_load": left - weight,
        "roof_weight": weight,
        "utilization": max(uses),
        "governing": 1.0 if uses[0] >= uses[1] else 2.0,
        "liquid_density": density,
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 Appendix H internal floating roof buoyancy",
        version="1.0.0",
        summary="Buoyancy of an internal floating roof by API 650, H.4.2.1: at least twice its weight plus the friction of the seals, and still afloat with the two largest compartments and the open centre deck flooded.",
        keywords=(
            "internal floating roof buoyancy",
            "API 650 Appendix H flotation",
            "internal floating roof twice dead weight",
            "pontoon volume internal floating roof",
            "内浮顶浮力",
            "内浮盘浮力要求",
            "内浮顶浮筒体积",
        ),
        inputs=(
            positive(
                "roof_mass",
                "Mass of the whole internal floating roof with flotation, seal and all parts on it.",
                "kg",
                "m_r",
            ),
            positive(
                "flotation_volume", "Volume of liquid that the roof can push away before it goes under.", "m**3", "V"
            ),
            optional_zero(
                "flooded_volume",
                "Volume lost when two compartments, and the open centre deck where there is one, are flooded.",
                "m**3",
                "V_f",
                "a roof with a single compartment, or not checked",
            ),
            optional_zero(
                "seal_friction",
                "Friction of the seals at the shell and at columns while the tank is filled.",
                "kN",
                "F_s",
                "not known; ask the seal maker",
            ),
            GRAVITY_INPUT,
        ),
        outputs=(
            Output("utilization", "Worst ratio of needed to available buoyancy.", "percent", "η"),
            Output("governing", "1 = twice the weight, 2 = flooded compartments.", "1", "i"),
            Output("required_buoyancy", "Buoyancy that is needed.", "kN", "B_r"),
            Output("buoyancy", "Buoyancy of the whole roof.", "kN", "B"),
            Output("required_volume", "Flotation volume that is needed.", "m**3", "V_r"),
            Output("flooded_buoyancy", "Buoyancy with flooded compartments.", "kN", "B_f"),
            Output("reserve_load", "Load the flooded roof can still carry.", "kN", "R"),
            Output("roof_weight", "Weight of the roof.", "kN", "W_r"),
            Output("liquid_density", "Density used for the buoyancy.", "kg/m**3", "ρ"),
        ),
        formulas=(
            "ρ = min(G, 0.7)·1000 kg/m³, W_r = m_r·g",
            "B = ρ·g·V, B_r = 2·W_r + F_s, V_r = B_r/(ρ·g)",
            "B_f = ρ·g·(V − V_f), R = B_f − W_r",
            "η = max(B_r/B, W_r/B_f)",
        ),
        assumptions=(
            "The roof stays level. Flooded compartments lie close together, so a real roof tilts and goes under a little earlier.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Tilt and strength of the roof are not checked. For a ring of pontoons see mechanical/T-4201.",
            "The point load of two men anywhere on the roof is only compared with the total reserve.",
        ),
        sources=(
            api650(
                "H.4.2.1",
                "Density limit of 0.7, twice the dead weight plus seal friction, two flooded compartments and the open centre deck, and the load of two men.",
            ),
        ),
        related=("mechanical/T-4201", "mechanical/T-4207", "mechanical/T-4211"),
        formula=_formula,
    )
)
