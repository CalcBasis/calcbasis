"""mechanical/P-208 — Barlow's formula: hoop stress, pressure and burst pressure of a thin-walled pipe."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-208"

BARLOW = Source(
    title="Barlow's formula for the hoop stress in a thin-walled cylinder under internal pressure, σ = P·D/(2·t)",
    license_status="public_domain",
    note="Static equilibrium of half the cylinder, with the outside diameter used conservatively. Peter Barlow, "
    "1836; in every strength of materials text.",
)


def _formula(v, ctx):
    od, t = v["outside_diameter"], v["wall_thickness"]
    p, stress = v["pressure"], v["stress"]
    if (p is None) == (stress is None):
        raise CalcError(
            "missing_input" if p is None else "invalid_value",
            f"{CALC_ID}: give either pressure (to get the hoop stress) or stress (to get the pressure), "
            + ("neither was given." if p is None else "not both."),
            hint="For a burst estimate give stress as the tensile strength; for yield, the yield strength.",
        )
    if 2.0 * t >= od:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: twice the wall ({2 * t:g} mm) is not smaller than the "
            f"outside diameter ({od:g} mm). No result is returned.",
            hint="Check the wall thickness and its unit.",
        )
    if od / t < 10.0:
        ctx.warn(
            "thick_wall",
            f"D/t = {od / t:.1f} is below 10. Barlow's thin-wall formula overestimates the mean hoop stress and "
            "misses the stress gradient; use mechanical/P-209 (Lamé).",
        )
    out = {"diameter_to_thickness": od / t}
    if p is not None:
        out["hoop_stress"] = p * od / (2.0 * t)
        out["pressure"] = p
    else:
        out["pressure"] = 2.0 * stress * t / od
        out["hoop_stress"] = stress
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Barlow's formula: hoop stress, pressure and burst estimate",
        version="1.0.0",
        summary=(
            "Barlow's thin-wall formula for a pipe under internal pressure, σ = P·D/(2·t). Give the pressure to "
            "get the hoop stress, or a stress to get the pressure that produces it: the yield strength gives "
            "the pressure at first yield, the tensile strength a burst estimate, an allowable stress a simple "
            "rating. No code factors are applied."
        ),
        keywords=(
            "Barlow formula",
            "hoop stress",
            "burst pressure",
            "pipe yield pressure",
            "thin wall cylinder",
            "巴洛公式",
            "环向应力",
            "爆破压力",
            "薄壁圆筒",
        ),
        inputs=(
            Param(
                "outside_diameter", "Outside diameter.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "wall_thickness",
                "Wall thickness to use: nominal, minimum or measured, as the purpose requires.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure",
                "Internal gauge pressure. Give this or stress.",
                unit="MPa",
                symbol="P",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "stress",
                "Hoop stress to solve the pressure for: tensile strength for burst, yield strength for yield, "
                "or an allowable stress.",
                unit="MPa",
                symbol="σ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("hoop_stress", "Hoop (circumferential) stress.", "MPa", "σ"),
            Output("pressure", "Internal pressure.", "MPa", "P"),
            Output("diameter_to_thickness", "D/t.", "1", intermediate=True),
        ),
        formulas=(
            "σ = P·D/(2·t)",
            "P = 2·σ·t/D",
        ),
        assumptions=(
            "Thin wall (D/t of 10 or more), uniform thickness, no bending or axial load.",
            "Outside diameter used, which is slightly conservative.",
        ),
        limitations=(
            "A burst pressure from the tensile strength is an estimate; real burst depends on strain hardening, "
            "defects and wall variation.",
            "Not a code calculation: no joint factor, temperature derating, allowances or design factor "
            "(mechanical/P-201, P-202).",
        ),
        sources=(BARLOW,),
        related=("mechanical/P-209", "mechanical/P-202", "mechanical/P-201"),
        formula=_formula,
    )
)
