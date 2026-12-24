"""mechanical/C-2414 — Stability of a foundation against frost heave (JGJ 118)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, jgj118, not_negative, positive, zero

CALC_ID = "mechanical/C-2414"

STRESSES = {
    "pile": {"weak": 60.0, "medium": 80.0, "strong": 120.0, "very_strong": 150.0},
    "strip": {"weak": 30.0, "medium": 40.0, "strong": 60.0, "very_strong": 70.0},
}


def _formula(v, ctx):
    heave, frost = v["heave_stress"], v["frost_depth"]
    kind = v["foundation"]
    if heave is None:
        if v["frost_class"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give heave_stress, or frost_class for the upper value of Table C.1.1.",
                hint="Measured values come first.",
            )
        heave = STRESSES[kind][v["frost_class"]]
    heat, corner = v["heating_factor"], v["corner_factor"]
    dead = 0.9 * v["permanent_load"]
    bare = heave * v["surface_factor"] * v["perimeter"] * frost
    force = (heat + 1.0) / 2.0 * corner * bare
    anchor = (
        0.5 * v["friction"] * v["anchor_perimeter_area"]
        + v["freezing_strength"] * v["frozen_area"]
        + v["enlarged_area"] * v["soil_reaction"]
    )
    if anchor > 0.0 and kind == "strip":
        ctx.warn(
            "no_anchor_for_masonry",
            "The standard counts no anchorage for foundations of plain concrete or masonry. Only count it for a reinforced one.",
        )
    hold = dead + anchor
    result = {
        "side_utilization": 100.0 * force / hold if hold > 0.0 else 0.0,
        "side_force": force,
        "side_resistance": hold,
        "used_heave_stress": heave * v["surface_factor"],
        "anchor_force": anchor,
    }
    if hold <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: nothing holds the foundation down.",
            hint="Give the permanent load or an anchorage below the frost.",
        )
    if force > hold * (1.0 + 1e-9):
        ctx.warn(
            "side_heave",
            "The frost along the sides lifts the foundation. Put clean sand beside it, make the sides smooth or sloping, or anchor it deeper.",
        )
    if v["base_heave_stress"] is not None or v["stress_factor"] is not None:
        lost = [n for n in ("base_heave_stress", "stress_factor", "base_area", "foundation_depth") if v[n] is None]
        if lost:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the check below the base also needs {', '.join(lost)}.",
                hint="Read the heave stress from Figure C.1.2-1 and the stress factor from Figures C.1.2-2 to C.1.2-4.",
            )
        depth = v["foundation_depth"]
        if depth >= frost:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the base lies below the frost, so nothing pushes on it.",
                hint="Leave base_heave_stress and stress_factor out.",
            )
        thin = max(((heat + 1.0) / 2.0 * frost - depth) / (frost - depth), 0.0)
        push = thin * corner * v["base_heave_stress"] / v["stress_factor"]
        load = dead / v["base_area"]
        result.update(
            base_heave_pressure=push,
            base_load_pressure=load,
            base_utilization=100.0 * push / load if load > 0.0 else 0.0,
            thickness_factor=thin,
        )
        if push > load * (1.0 + 1e-9):
            ctx.warn(
                "base_heave",
                "The frost below the base lifts the foundation. Go deeper, or change the soil below the base.",
            )
        if force > 0.0:
            ctx.warn(
                "both_heaves",
                "Both checks are done one by one. If the sides also freeze to the soil, check the two together by C.1.3 and C.2.3 of the standard.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stability of a foundation against frost heave (JGJ 118)",
        version="1.0.0",
        summary="Checks that a foundation in soil that freezes in winter is not lifted by the frost along its sides or below its base, to JGJ 118-2011, Appendix C.",
        keywords=(
            "frost heave",
            "adfreeze",
            "tangential frost heave force",
            "seasonal frost",
            "frozen ground foundation",
            "frost jacking",
            "切向冻胀力",
            "法向冻胀力",
            "冻胀稳定性",
            "冻拔",
            "季节性冻土",
            "冻土地基",
            "JGJ 118",
        ),
        inputs=(
            Param("foundation", "pile: pile or pier. strip: strip footing.", kind="choice", choices=("pile", "strip")),
            not_negative(
                "permanent_load",
                "Characteristic permanent load on the foundation, with its own weight; below water less the buoyancy.",
                "kN",
                "G_k",
            ),
            positive(
                "perimeter",
                "Perimeter of the sides that freeze to the soil; for a strip both faces of the length looked at.",
                "m",
                "U",
            ),
            positive(
                "frost_depth",
                "Design frost depth. For a strip it counts in full, even when the base is higher.",
                "m",
                "z_d",
            ),
            positive(
                "heave_stress",
                "Characteristic stress of the frost heave along the sides, from tests.",
                "kPa",
                "τ_d",
                False,
            ),
            Param(
                "frost_class",
                "Frost class of the soil, for the upper value of Table C.1.1 when there are no tests.",
                kind="choice",
                choices=("weak", "medium", "strong", "very_strong"),
                required=False,
            ),
            Param(
                "surface_factor",
                "Factor for the roughness of the sides: 1.0 for precast concrete, 1.1 to 1.3 for rough sides.",
                unit="1",
                symbol="ψ_r",
                default=1.3,
                default_reason="rough sides, on the safe side",
                hard_min=1.0,
                hard_max=1.3,
            ),
            Param(
                "heating_factor",
                "Factor of a heated building on the frost depth (Table C.2.1-1).",
                unit="1",
                symbol="ψ_t",
                default=1.0,
                default_reason="no heating, on the safe side; unheated buildings need 1.1",
                hard_min=0.5,
                hard_max=1.1,
            ),
            Param(
                "corner_factor",
                "Factor for the place in a heated building (Table C.2.1-2).",
                unit="1",
                symbol="ψ_h",
                default=1.0,
                default_reason="no reduction, on the safe side",
                hard_min=0.1,
                hard_max=1.5,
            ),
            zero(
                "friction",
                "Characteristic skin friction of the soil below the frost, as for a pile in compression. Half of it counts.",
                "kPa",
                "q_sa",
                "no pile below the frost",
            ),
            zero(
                "anchor_perimeter_area",
                "Side area of the pile in unfrozen soil below the frost.",
                "m**2",
                "A_q",
                "no pile below the frost",
            ),
            zero(
                "freezing_strength",
                "Freezing strength between permafrost and foundation.",
                "kPa",
                "f_ca",
                "no permafrost",
            ),
            zero("frozen_area", "Side area in permafrost that stays frozen.", "m**2", "A_f", "no permafrost"),
            zero("enlarged_area", "Upper face of an enlarged base below the frost.", "m**2", "A_e", "no enlarged base"),
            zero(
                "soil_reaction",
                "Bearing pressure of the soil above the enlarged base; for backfill 0.6 to 0.8 of it.",
                "kPa",
                "R_e",
                "no enlarged base",
            ),
            positive(
                "base_heave_stress",
                "Frost heave stress at the lower edge of the frozen soil (Figure C.1.2-1), for the check below the base.",
                "kPa",
                "σ_fh",
                False,
            ),
            Param(
                "stress_factor",
                "Stress factor of the two-layer ground (Figures C.1.2-2 to C.1.2-4) for the size of the base and the frozen soil below it.",
                unit="1",
                symbol="α_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("base_area", "Area of the base.", "m**2", "A", False),
            not_negative("foundation_depth", "Depth of the base below the ground outside.", "m", "d", False),
        ),
        outputs=(
            Output("side_utilization", "Heave force along the sides over what holds the foundation.", "percent", "η_s"),
            Output("side_force", "Heave force along the sides.", "kN", "P_h"),
            Output("side_resistance", "Permanent load times 0.9 and anchorage.", "kN", "R_h"),
            Output("used_heave_stress", "Heave stress with the roughness.", "kPa", "τ_u"),
            Output("anchor_force", "Anchorage below the frost.", "kN", "R_ta"),
            Output(
                "base_utilization", "Heave pressure below the base over the pressure from the load.", "percent", "η_b"
            ),
            Output("base_heave_pressure", "Heave pressure at the base.", "kPa", "p_h"),
            Output("base_load_pressure", "Pressure from 0.9 of the permanent load.", "kPa", "p_0"),
            Output("thickness_factor", "Factor for the thinner frozen soil below a heated building.", "1", "ψ_v"),
        ),
        formulas=(
            "η_s = P_h/R_h, R_h = 0.9·G_k + R_ta",
            "P_h = (ψ_t + 1)/2·ψ_h·τ_u·U·z_d, τ_u = ψ_r·τ_d",
            "R_ta = 0.5·q_sa·A_q + f_ca·A_f + A_e·R_e",
            "η_b = p_h/p_0, p_h = ψ_v·ψ_h·σ_fh/α_d, p_0 = 0.9·G_k/A",
            "ψ_v = ((ψ_t + 1)/2·z_d − d)/(z_d − d)",
        ),
        assumptions=(
            "The heave stress is the same over the whole frost depth.",
            "Table C.1.1, upper values: piles 60, 80, 120, 150 kPa, strips 30, 40, 60, 70 kPa for weak to very strong frost heave.",
        ),
        limitations=(
            SCOPE,
            "The curves of Appendix C are not copied; read σ_fh and α_d there.",
            "The table of ψ_h is not readable in the public copy, so the value must come from your own copy of the standard.",
            "Wetter soil of the same class takes the larger stress, and rough or tapered sides change it.",
            "The pile or pier must also carry the pull of the frost inside it.",
        ),
        sources=(
            jgj118(
                "Appendix C, C.1.1, C.1.2, C.2.1, C.2.2 and C.3.1", "Heave forces, resistances and heating factors."
            ),
        ),
        related=(
            "mechanical/C-1008",
            "mechanical/C-1007",
            "mechanical/C-2407",
            "mechanical/C-6503",
        ),
        formula=_formula,
    )
)
