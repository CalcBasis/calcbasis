"""mechanical/V-2011 — longitudinal stress in a cylinder under pressure, axial force and bending moment."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2011"

MECHANICS = Source(
    title="Thin-walled cylinder under pressure, axial force and bending (strength of materials); the "
    "longitudinal check of ASME Section VIII Division 1, UG-27(c)(2) and UG-23",
    license_status="public_domain",
    note="Pressure gives the longitudinal membrane stress P·D_m/(4·t); an axial force W gives W/(π·D_m·t); a "
    "bending moment M gives ±4·M/(π·D_m²·t) on a thin ring of mean diameter D_m. The sums on the tension and "
    "compression sides are compared with the allowable tensile stress times the circumferential joint "
    "efficiency and with the allowable compressive stress, which are inputs. The code paragraphs are named "
    "for orientation only; their text was not read, and the code formula with its 0.4·P term is not used.",
)


def _formula(v, ctx):
    t = v["thickness"]
    d_m = v["inside_diameter"] + t
    if t > 0.1 * v["inside_diameter"]:
        ctx.warn(
            "thick_wall",
            f"t/D = {t / v['inside_diameter']:.3f} is above 0.1; the thin-wall expressions lose accuracy.",
        )
    pressure = v["pressure"] * d_m / (4.0 * t)
    axial = v["axial_force"] * 1e3 / (math.pi * d_m * t)
    bending = 4.0 * abs(v["bending_moment"]) * 1e6 / (math.pi * d_m * d_m * t)
    tension_side = pressure + axial + bending
    compression_side = pressure + axial - bending
    out = {
        "tension_side_stress": tension_side,
        "compression_side_stress": compression_side,
        "pressure_stress": pressure,
        "axial_stress": axial,
        "bending_stress": bending,
    }
    efficiency = 1.0 if v["joint_efficiency"] is None else v["joint_efficiency"]
    if v["allowable_tensile_stress"] is not None:
        out["tension_utilisation"] = max(tension_side, 0.0) / (v["allowable_tensile_stress"] * efficiency)
        if out["tension_utilisation"] > 1.0:
            ctx.warn("tension_exceeds_allowable", "The longitudinal tensile stress exceeds the allowable stress.")
    if v["allowable_compressive_stress"] is not None:
        out["compression_utilisation"] = max(-compression_side, 0.0) / v["allowable_compressive_stress"]
        if out["compression_utilisation"] > 1.0:
            ctx.warn(
                "compression_exceeds_allowable", "The longitudinal compressive stress exceeds the allowable stress."
            )
    elif compression_side < 0.0:
        ctx.warn(
            "compression_not_checked",
            f"One side is in compression ({compression_side:.1f} MPa); give allowable_compressive_stress to check "
            "it against buckling.",
        )
    if v["pressure"] < 0.0 and v["allowable_compressive_stress"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: with external pressure the allowable compressive stress is needed.",
            hint="Give allowable_compressive_stress (from the code's buckling rules or mechanical/V-3305).",
        )
    return out


def _stress(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="MPa", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Cylinder longitudinal stress under pressure, axial force and bending",
        version="1.0.0",
        summary=(
            "Longitudinal stress on the tension and compression sides of a cylindrical shell from internal "
            "pressure, weight or other axial force, and a bending moment from wind, earthquake or supports, "
            "with the utilisation against allowable tensile and compressive stresses."
        ),
        keywords=(
            "longitudinal stress",
            "combined loading",
            "axial stress",
            "bending moment on shell",
            "wind moment",
            "tower shell stress",
            "纵向应力",
            "轴向应力",
            "塔壳组合应力",
            "内压加弯矩",
            "风弯矩应力",
        ),
        inputs=(
            Param(
                "pressure",
                "Internal gauge pressure for the load case (0 for empty or shut-down cases; negative for vacuum).",
                unit="MPa",
                symbol="P",
                hard_min=-0.11,
            ),
            Param("inside_diameter", "Inside diameter.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "thickness",
                "Wall thickness available for the load case (corroded for operating cases).",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_force",
                "Axial force at the section, tension positive: weight below a support is negative "
                "(compression), weight hanging below the section positive.",
                unit="kN",
                symbol="W",
                hard_min=-1e7,
                hard_max=1e7,
            ),
            Param(
                "bending_moment", "Bending moment at the section.", unit="kN*m", symbol="M", hard_min=-1e8, hard_max=1e8
            ),
            _stress("allowable_tensile_stress", "Allowable tensile stress for the load case (optional).", "S"),
            Param(
                "joint_efficiency",
                "Efficiency of the circumferential joints (optional; 1 without it).",
                unit="1",
                symbol="E",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            _stress(
                "allowable_compressive_stress",
                "Allowable longitudinal compressive stress (optional; from the code's buckling rules).",
                "S_c",
            ),
        ),
        outputs=(
            Output("tension_side_stress", "Longitudinal stress on the side stretched by bending.", "MPa", "σ_t"),
            Output("compression_side_stress", "Longitudinal stress on the side compressed by bending.", "MPa", "σ_c"),
            Output("tension_utilisation", "σ_t/(S·E) (with the allowable).", "1", "σ_t/(S·E)"),
            Output("compression_utilisation", "−σ_c/S_c (with the allowable).", "1", "|σ_c|/S_c"),
            Output("pressure_stress", "Stress from pressure.", "MPa", "σ_P", intermediate=True),
            Output("axial_stress", "Stress from the axial force.", "MPa", "σ_W", intermediate=True),
            Output("bending_stress", "Stress from the bending moment.", "MPa", "σ_M", intermediate=True),
        ),
        formulas=(
            "σ_P = P·D_m/(4·t), σ_W = W/(π·D_m·t), σ_M = 4·M/(π·D_m²·t), D_m = D + t",
            "σ_t = σ_P + σ_W + σ_M, σ_c = σ_P + σ_W − σ_M",
        ),
        assumptions=(
            "Thin shell; stresses on the mean diameter; the section is away from supports, cones and other "
            "discontinuities.",
        ),
        limitations=(
            "Longitudinal direction only: the circumferential stress from pressure is checked by the shell "
            "thickness calculation (mechanical/V-2002).",
            "The allowable stresses, any increase for wind or earthquake cases and the load combinations come "
            "from the design code and are inputs.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/V-2002", "mechanical/V-3305", "mechanical/V-6304", "mechanical/V-6101"),
        formula=_formula,
    )
)
