"""mechanical/T-4208 — automatic bleeder vents of a floating roof (API 650, C.3.9)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import DIAMETER, GRAVITY, OTHER_EDITIONS, api650, plan_area, positive

CALC_ID = "mechanical/T-4208"


def _formula(v, ctx):
    area = plan_area(v["diameter"])
    lift = v["deck_mass"] * GRAVITY / 1000.0  # kPa
    over = v["pressure_limit"] if v["pressure_limit"] is not None else lift
    under = v["vacuum_limit"]
    cd = v["discharge_coefficient"]

    def speed(limit, density):
        return cd * math.sqrt(2.0 * limit * 1000.0 / density)

    out = v["filling_rate"] / 3600.0
    into = v["emptying_rate"] / 3600.0
    need_out = out / speed(over, v["gas_density"])
    need_in = into / speed(under, v["air_density"])
    need = max(need_out, need_in)
    count = max(1, math.ceil(need / v["vent_area"] - 1e-9))
    used = v["vents"] if v["vents"] is not None else count
    open_area = used * v["vent_area"]
    pressure = v["gas_density"] / 2.0 * (out / (cd * open_area)) ** 2 / 1000.0
    vacuum = v["air_density"] / 2.0 * (into / (cd * open_area)) ** 2 / 1000.0
    if used < count:
        ctx.warn("too_few_vents", f"The roof needs {count} vents of this size.")
    if over > lift * (1.0 + 1e-9):
        ctx.warn(
            "roof_lifts", "The allowed pressure is higher than the weight of the deck, so the roof lifts off its legs."
        )
    return {
        "vents_needed": float(count),
        "needed_area": need,
        "area_for_filling": need_out,
        "area_for_emptying": need_in,
        "pressure": pressure,
        "vacuum": vacuum,
        "lifting_pressure": lift,
        "utilization": 100.0 * need / open_area,
        "vacuum_force": vacuum * area,
        "gas_speed": max(out, into) / open_area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Automatic bleeder vents of a floating roof",
        version="1.0.0",
        summary="Number and area of the automatic bleeder vents that let air and vapour through a floating roof while it stands on its legs, from the filling and emptying rates.",
        keywords=(
            "automatic bleeder vent floating roof",
            "vacuum breaker floating roof",
            "API 650 C.3.9 vents",
            "floating roof landed on legs venting",
            "自动通气阀",
            "浮顶自动通气阀口径",
            "浮盘落底通气",
        ),
        inputs=(
            DIAMETER,
            positive("deck_mass", "Mass of the roof for each square metre.", "kg/m**2", "m_d"),
            positive("filling_rate", "Largest filling rate.", "m**3/hour", "Q_in"),
            positive("emptying_rate", "Largest emptying rate.", "m**3/hour", "Q_out"),
            positive("vent_area", "Free area of one open vent, at its narrowest place.", "m**2", "A_1"),
            positive("vacuum_limit", "Largest vacuum below the deck that roof and seal can take.", "kPa", "p_u"),
            positive(
                "pressure_limit",
                "Largest pressure below the deck. Without it, the pressure that lifts the roof.",
                "kPa",
                "p_o",
                required=False,
            ),
            positive(
                "vents",
                "Number of vents that exist or are planned.",
                None,
                "n",
                required=False,
                whole=True,
                hard_max=1000.0,
            ),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the open vent.",
                symbol="C_d",
                default=0.6,
                default_reason="usual value for a sharp-edged opening; use the value of the maker",
                hard_min=0.1,
                hard_max=1.0,
            ),
            positive(
                "gas_density",
                "Density of the air and vapour below the roof.",
                "kg/m**3",
                "ρ_g",
                required=False,
                default=2.0,
                default_reason="air with some petrol vapour, heavier than plain air",
                hard_max=20.0,
            ),
            positive(
                "air_density",
                "Density of the outside air.",
                "kg/m**3",
                "ρ_a",
                required=False,
                default=1.3,
                default_reason="air at 0 °C",
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("vents_needed", "Vents needed.", "1", "n_req"),
            Output("needed_area", "Free area needed.", "m**2", "A_req"),
            Output("utilization", "Needed over open area.", "percent", "η"),
            Output("area_for_filling", "Free area needed for filling.", "m**2", "A_in"),
            Output("area_for_emptying", "Free area needed for emptying.", "m**2", "A_out"),
            Output("pressure", "Pressure below the deck while filling.", "kPa", "Δp_1"),
            Output("vacuum", "Vacuum below the deck while emptying.", "kPa", "Δp_2"),
            Output("lifting_pressure", "Pressure that lifts the roof off its legs.", "kPa", "p_l"),
            Output("vacuum_force", "Extra load on the legs from this vacuum.", "kN", "F_v"),
            Output("gas_speed", "Speed in the open vents.", "m/s", "w"),
        ),
        formulas=(
            "p_l = m_d·g, p_o = p_l where no limit is given",
            "A_in = Q_in/(C_d·√(2·p_o/ρ_g)), A_out = Q_out/(C_d·√(2·p_u/ρ_a)), A_req = max(A_in, A_out)",
            "n_req = A_req/A_1 rounded up, η = A_req/(n·A_1)",
            "Δp_1 = ρ_g/2·(Q_in/(C_d·n·A_1))², Δp_2 = ρ_a/2·(Q_out/(C_d·n·A_1))²",
            "F_v = Δp_2·π/4·D², w = max(Q_in, Q_out)/(n·A_1)",
        ),
        assumptions=(
            "The roof stands on its legs and the vents are open. All gas goes through the vents, none past the seal.",
            "The gas flows slowly enough to keep its density.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "API 650 leaves number and size to the maker and gives only the rates as the basis. The flow formula is ours.",
            "Changes of the weather and vapour from fresh filling are not included. Add them to the rates if they matter.",
            "The vents must open before the legs touch the bottom and close when the roof floats.",
        ),
        sources=(
            api650("Appendix C, C.3.9", "Bleeder vents sized from the largest filling and emptying rates."),
            Source(
                title="Flow through an opening by Bernoulli's equation",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="Standard fluid mechanics with a discharge coefficient.",
            ),
        ),
        related=("mechanical/T-4207", "mechanical/T-4211", "mechanical/P-916"),
        formula=_formula,
    )
)
