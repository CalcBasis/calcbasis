"""mechanical/V-6403 — horizontal design spectrum and seismic base shear (EN 1998-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6403"
GRAVITY = 9.80665  # m/s²
# Recommended spectrum parameters (S, T_B, T_C, T_D) of clause 3.2.2.2, ground types A to E.
SPECTRUM = {
    "type_1": {
        "A": (1.0, 0.15, 0.4, 2.0),
        "B": (1.2, 0.15, 0.5, 2.0),
        "C": (1.15, 0.20, 0.6, 2.0),
        "D": (1.35, 0.20, 0.8, 2.0),
        "E": (1.4, 0.15, 0.5, 2.0),
    },
    "type_2": {
        "A": (1.0, 0.05, 0.25, 1.2),
        "B": (1.35, 0.05, 0.25, 1.2),
        "C": (1.5, 0.10, 0.25, 1.2),
        "D": (1.8, 0.10, 0.30, 1.2),
        "E": (1.6, 0.05, 0.25, 1.2),
    },
}

EN1998_1 = Source(
    title="EN 1998-1:2004, Eurocode 8: Design of structures for earthquake resistance, Part 1: General rules, "
    "seismic actions and rules for buildings: clause 3.2.2.2 with tables 3.2 and 3.3, clause 3.2.2.5 "
    "(expressions 3.13 to 3.16) and clause 4.3.3.2 (expressions 4.4 and 4.5)",
    publisher="CEN",
    license_status="method_cited",
    note="Read from the standard (the December 2004 English text, without later corrigenda or amendment A1): "
    "the four branches of the horizontal design spectrum with the behaviour factor q and the lower bound "
    "β·a_g on the two long-period branches, the recommended soil factor and corner periods for ground types "
    "A to E and the two spectrum types, and the base shear F_b = S_d(T_1)·m·λ. The correction factor λ is "
    "an input: the standard gives 0.85 for a building of more than two storeys with T_1 < 2 T_C and 1.0 "
    "otherwise. A National Annex may change the spectrum parameters and β; none was read. EN 1998-4 (silos, "
    "tanks and pipelines) and EN 1998-6 (towers, masts and chimneys) were not read, so behaviour factors and "
    "other rules particular to vessels are not given here. No published worked example was found; the "
    "verification cases are separate arithmetic.",
)


def design_spectrum(period, ground_acceleration, soil, t_b, t_c, t_d, behaviour, lower_bound):
    """S_d(T) of expressions (3.13) to (3.16) and whether the lower bound governs."""
    plateau = ground_acceleration * soil * 2.5 / behaviour
    if period <= t_b:
        return ground_acceleration * soil * (2.0 / 3.0 + period / t_b * (2.5 / behaviour - 2.0 / 3.0)), False
    if period <= t_c:
        return plateau, False
    value = plateau * t_c / period if period <= t_d else plateau * t_c * t_d / period**2
    floor = lower_bound * ground_acceleration
    return (floor, True) if value < floor else (value, False)


def _formula(v, ctx):
    soil, t_b, t_c, t_d = SPECTRUM[v["spectrum_type"]][v["ground_type"]]
    period = v["fundamental_period"]
    spectral, floored = design_spectrum(
        period, v["ground_acceleration"], soil, t_b, t_c, t_d, v["behaviour_factor"], v["lower_bound_factor"]
    )
    limit = min(4.0 * t_c, 2.0)
    if period > limit * (1.0 + 1e-9):
        ctx.warn(
            "period_above_lateral_force_limit",
            f"The period {period:g} s is above min(4 T_C, 2.0 s) = {limit:g} s, the limit of expression (4.4) "
            "for the lateral force method; higher modes may matter and a modal analysis is expected.",
        )
    if floored:
        ctx.warn(
            "lower_bound_governs",
            "The design spectrum is at its lower bound β·a_g.",
        )
    return {
        "base_shear": spectral * v["mass"] * v["mass_correction_factor"],
        "design_spectral_acceleration": spectral,
        "seismic_coefficient": spectral / GRAVITY,
        "soil_factor": soil,
        "period_tb": t_b,
        "period_tc": t_c,
        "period_td": t_d,
        "lateral_force_period_limit": limit,
    }


def _check(v):
    if v["mass_correction_factor"] > 1.0 + 1e-12:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the correction factor λ = "
            f"{v['mass_correction_factor']:g} is above 1; the standard gives 0.85 or 1.0.",
            hint="Use 1.0 unless the 0.85 of clause 4.3.3.2.2 applies.",
        )


def _run(v, ctx):
    _check(v)
    return _formula(v, ctx)


register(
    Calculation(
        id=CALC_ID,
        name="Design response spectrum and seismic base shear (EN 1998-1)",
        version="1.0.0",
        summary=(
            "Ordinate of the horizontal design spectrum of Eurocode 8 for a ground type, spectrum type, "
            "behaviour factor and fundamental period, and the base shear of the lateral force method, to "
            "EN 1998-1 clauses 3.2.2.5 and 4.3.3.2."
        ),
        keywords=(
            "design spectrum",
            "response spectrum",
            "base shear",
            "seismic base shear",
            "Eurocode 8",
            "EN 1998-1",
            "behaviour factor",
            "lateral force method",
            "欧标地震",
            "欧洲规范抗震",
            "设计反应谱",
            "底部剪力",
            "地震载荷",
        ),
        inputs=(
            Param(
                "ground_acceleration",
                "Design ground acceleration on type A ground, the reference value times the importance factor.",
                unit="m/s**2",
                symbol="a_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ground_type",
                "Ground type of table 3.1 of the standard. Types S1 and S2 need a special study and are not offered.",
                kind="choice",
                choices=("A", "B", "C", "D", "E"),
            ),
            Param(
                "spectrum_type",
                "Recommended spectrum shape: type_1, or type_2 where the governing earthquakes have a "
                "surface-wave magnitude not above 5.5. The National Annex says which applies.",
                kind="choice",
                choices=("type_1", "type_2"),
            ),
            Param(
                "behaviour_factor",
                "Behaviour factor q for the structure and its ductility class. No default.",
                unit="1",
                symbol="q",
                hard_min=1.0,
            ),
            Param(
                "fundamental_period",
                "Fundamental period of vibration in the direction considered.",
                unit="s",
                symbol="T_1",
                hard_min=0.0,
            ),
            Param(
                "mass",
                "Total mass above the foundation in the seismic design situation.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mass_correction_factor",
                "Correction factor λ of clause 4.3.3.2.2: 0.85 for a building of more than two storeys with "
                "T_1 < 2 T_C, otherwise 1.0. No default.",
                unit="1",
                symbol="λ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lower_bound_factor",
                "Lower bound factor for the horizontal design spectrum; 0.2 is the recommended value.",
                unit="1",
                symbol="β",
                hard_min=0.0,
                default=0.2,
                default_reason="Recommended value of EN 1998-1 clause 3.2.2.5 (4).",
            ),
        ),
        outputs=(
            Output("base_shear", "Seismic base shear.", "N", "F_b"),
            Output("design_spectral_acceleration", "Design spectrum ordinate at the period.", "m/s**2", "S_d"),
            Output("seismic_coefficient", "Design spectrum ordinate over standard gravity.", "1", "S_d/g"),
            Output("soil_factor", "Soil factor.", "1", "S"),
            Output("period_tb", "Lower limit of the constant acceleration branch.", "s", "T_B", intermediate=True),
            Output("period_tc", "Upper limit of the constant acceleration branch.", "s", "T_C", intermediate=True),
            Output("period_td", "Start of the constant displacement range.", "s", "T_D", intermediate=True),
            Output(
                "lateral_force_period_limit",
                "Period limit of the lateral force method, min(4 T_C, 2.0 s).",
                "s",
                "T_lim",
                intermediate=True,
            ),
        ),
        formulas=(
            "0 ≤ T ≤ T_B:   S_d = a_g·S·[2/3 + (T/T_B)·(2.5/q − 2/3)]",
            "T_B ≤ T ≤ T_C:   S_d = a_g·S·2.5/q",
            "T_C ≤ T ≤ T_D:   S_d = max(a_g·S·(2.5/q)·T_C/T, β·a_g)",
            "T_D ≤ T:   S_d = max(a_g·S·(2.5/q)·T_C·T_D/T², β·a_g)",
            "F_b = S_d(T_1)·m·λ",
        ),
        assumptions=(
            "Horizontal component, with the recommended spectrum parameters of the standard for ground types A to E.",
            "The response is governed by the fundamental mode, as the lateral force method needs.",
        ),
        limitations=(
            "The vertical component, the distribution of the force over the height, torsion and the combination "
            "of directions are not covered.",
            "A National Annex may change the spectrum parameters and the lower bound; none is applied.",
            "The behaviour factor for a vessel, tank or chimney comes from the part of EN 1998 for that "
            "structure, which this calculation does not give.",
        ),
        sources=(EN1998_1,),
        related=("mechanical/V-6401", "mechanical/V-6305", "mechanical/V-6303"),
        formula=_run,
    )
)
