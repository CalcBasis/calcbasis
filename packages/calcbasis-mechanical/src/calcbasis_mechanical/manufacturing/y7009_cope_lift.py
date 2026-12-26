"""mechanical/Y-7009 — lifting force on the cope and weights needed."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, HYDROSTATIC

CALC_ID = "mechanical/Y-7009"


def _formula(v, ctx):
    pressure = v["metal_density"] * GRAVITY * v["head"] / 1e6
    lift = v["impact_factor"] * pressure * v["projected_area"] / 1e4 + v["core_buoyancy"]
    holding = v["safety"] * lift
    missing = max(0.0, holding - v["cope_mass"] * GRAVITY / 1000.0)
    if missing == 0.0:
        ctx.warn("cope_is_enough", "The cope alone is heavy enough.")
    return {
        "lift": lift,
        "holding_force": holding,
        "weight_mass": 1000.0 * missing / GRAVITY,
        "closing_force": missing,
        "clamp_force": missing / v["clamps"] if v["clamps"] else 0.0,
        "pressure": pressure,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Lifting force on the cope and weights needed",
        version="1.0.0",
        summary="Upward force of the liquid metal on the cope with the buoyancy of cores, and the weights or the clamping force that keep the mould closed.",
        keywords=(
            "cope lift",
            "mould weights",
            "mold clamping",
            "metallostatic force",
            "抬箱力",
            "压铁",
            "抬型力",
            "箱卡",
        ),
        inputs=(
            Param(
                "projected_area",
                "Area of the casting and the runners seen from above.",
                unit="cm**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head",
                "Mean height from that surface to the metal level in the basin.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "metal_density",
                "Density of the liquid metal.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "core_buoyancy",
                "Lift of cores that is passed to the cope.",
                unit="kN",
                symbol="F_k",
                required=False,
                default=0.0,
                default_reason="no cores",
                hard_min=0.0,
            ),
            Param(
                "impact_factor", "Factor for the blow when the mould is full.", symbol="k_d", hard_max=5.0, hard_min=1.0
            ),
            Param("cope_mass", "Mass of cope and flask.", unit="kg", symbol="m_k", hard_min=0.0),
            Param("safety", "Factor on the holding force.", symbol="S", hard_max=10.0, hard_min=1.0),
            Param("clamps", "Number of clamps.", symbol="n", required=False, hard_min=1.0, whole=True),
        ),
        outputs=(
            Output("lift", "Lifting force.", "kN", "F"),
            Output("holding_force", "Force that must hold the cope down.", "kN", "F_h"),
            Output("weight_mass", "Mass to put on the cope.", "kg", "m_w"),
            Output("closing_force", "Force missing after the weight of the cope.", "kN", "F_c"),
            Output("clamp_force", "Force of one clamp; zero without a number of clamps.", "kN", "F_1"),
            Output("pressure", "Mean pressure of the metal.", "kPa", "p"),
        ),
        formulas=(
            "p = ρ·g·h, F = k_d·p·A + F_k",
            "m_w = max(0, S·F/g − m_k)",
        ),
        assumptions=(
            "The metal is at rest and full pressure acts on the whole projected area.",
            "The weights rest on the flask, so the force does not crush the sand.",
        ),
        limitations=(
            "Surfaces at different heights need their own head: use the mean weighted by area.",
            "The factor for the blow at the end of filling is a matter of experience.",
            "The flask and its bars must carry the force between the clamps.",
        ),
        sources=(HYDROSTATIC,),
        related=(
            "mechanical/Y-7010",
            "mechanical/Y-7007",
        ),
        formula=_formula,
    )
)
