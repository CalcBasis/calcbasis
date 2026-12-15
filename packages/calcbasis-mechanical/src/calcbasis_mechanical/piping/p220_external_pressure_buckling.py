"""mechanical/P-220 — elastic buckling of a pipe under external pressure or vacuum, with ovality."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p231_fill_pressurizing_volume import ELASTIC_MODULUS, POISSON

CALC_ID = "mechanical/P-220"

LONG_TUBE = Source(
    title="Elastic collapse pressure of a long thin tube (Bresse, Bryan)",
    license_status="method_cited",
    note="p_cr = E/(4·(1 − ν²))·(t/R)³ = 2·E/(1 − ν²)·(t/D)³ with the mean radius and diameter. Given in "
    "Timoshenko and Gere, Theory of Elastic Stability, and in every pressure vessel text.",
)
VON_MISES = Source(
    title="von Mises formula for a cylinder of finite length under external pressure",
    license_status="method_cited",
    note="p = (E·t/R)/(n² − 1 + Z²/2)·{1/(n²/Z² + 1)² + t²/(12·R²·(1 − ν²))·(n² − 1 + Z²)²}, Z = π·R/L, minimised "
    "over the number of lobes n ≥ 2 (ends held circular). Written from memory of the form used in "
    "pressure vessel codes; not checked against the original paper or a code text. It reduces to the long-tube "
    "formula for large L and agrees within about 3 % with the Windenburg-Trilling approximation "
    "(U.S. Experimental Model Basin, 1934), 2.42·E·(t/D)^2.5/((1 − ν²)^0.75·(L/D − 0.45·(t/D)^0.5)).",
)
TIMOSHENKO = Source(
    title="Timoshenko's formula for a tube with initial ovality under external pressure",
    license_status="method_cited",
    note="The pressure at which the wall first yields is the smaller root of "
    "p² − (σ_y/m + (1 + 6·m·n_0)·p_cr)·p + σ_y·p_cr/m = 0, with m = R/t and n_0 = w_0/R, the initial radial "
    "deviation over the radius (half the ovality (D_max − D_min)/D). Timoshenko, Strength of Materials, Part II. "
    "Written from memory; not checked against the book.",
)


def long_tube(e_mod: float, nu: float, t: float, radius: float) -> float:
    return e_mod / (4.0 * (1.0 - nu**2)) * (t / radius) ** 3


def von_mises(e_mod: float, nu: float, t: float, radius: float, length: float) -> tuple[float, int]:
    """Lowest von Mises buckling pressure and its lobe number."""
    z = math.pi * radius / length
    best, lobes = math.inf, 2
    for n in range(2, 201):
        membrane = 1.0 / (n**2 / z**2 + 1.0) ** 2
        bending = t**2 / (12.0 * radius**2 * (1.0 - nu**2)) * (n**2 - 1.0 + z**2) ** 2
        p = e_mod * t / radius / (n**2 - 1.0 + z**2 / 2.0) * (membrane + bending)
        if p < best:
            best, lobes = p, n
    return best, lobes


def _formula(v, ctx):
    d_out, t = v["outside_diameter"], v["wall_thickness"]
    if 2.0 * t >= d_out:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall thickness ({t:g} mm) must be less than half the outside diameter ({d_out:g} mm).",
            hint="Check the two dimensions.",
        )
    radius = (d_out - t) / 2.0  # mean radius, mm
    e_mod, nu = v["elastic_modulus"] * 1e3, v["poisson_ratio"]  # MPa
    p_long = long_tube(e_mod, nu, t, radius)
    out = {"long_tube_critical_pressure": p_long * 1e3, "diameter_to_thickness": d_out / t}
    p_cr = p_long
    if v["unsupported_length"] is not None:
        p_cr, lobes = von_mises(e_mod, nu, t, radius, v["unsupported_length"] * 1e3)
        out["buckling_lobes"] = lobes
    out["critical_pressure"] = p_cr * 1e3
    if d_out / t < 10.0:
        ctx.warn(
            "thick_wall",
            f"D/t = {d_out / t:.1f} is below 10: a wall this thick yields before it buckles elastically, and "
            "thin-shell theory no longer applies. Use the thick-cylinder stresses (mechanical/P-209).",
        )
    governing = p_cr
    sigma_y, ovality = v["yield_strength"], v["ovality"]
    if sigma_y is not None:
        if ovality is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: with yield_strength the ovality is needed as well; real pipe is never perfectly "
                "round and the result is sensitive to it.",
                hint="Give ovality = (D_max − D_min)/D, for example 0.01 for 1 %, or 0 for the ideal round tube.",
            )
        m = radius / t
        yield_pressure = sigma_y / m
        b = yield_pressure + (1.0 + 6.0 * m * ovality / 2.0) * p_cr
        onset = (b - math.sqrt(b**2 - 4.0 * yield_pressure * p_cr)) / 2.0
        out["yield_pressure"] = yield_pressure * 1e3
        out["yield_onset_pressure"] = onset * 1e3
        governing = min(governing, onset)
        if p_cr * m > sigma_y:
            ctx.warn(
                "inelastic_buckling",
                f"The hoop stress at the elastic critical pressure ({p_cr * m:.0f} MPa) is above the yield "
                f"strength ({sigma_y:g} MPa): collapse is governed by yielding, and the elastic critical "
                "pressure is not reached.",
            )
    elif ovality is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the effect of ovality is expressed through first yield, so yield_strength is needed "
            "with ovality.",
            hint="Give yield_strength, or leave out ovality for the elastic critical pressure of the round tube.",
        )
    if v["safety_factor"] is not None:
        allowable = governing / v["safety_factor"]
        out["allowable_external_pressure"] = allowable * 1e3
        if allowable * 1e3 < 101.325:
            ctx.warn(
                "below_full_vacuum",
                f"The allowable external pressure ({allowable * 1e3:.1f} kPa) is below one atmosphere "
                "(101.3 kPa): the pipe is not suitable for full vacuum on this basis without stiffening rings "
                "or a thicker wall.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="External pressure and vacuum: elastic buckling of pipe",
        version="1.0.0",
        summary=(
            "Elastic critical (collapse) pressure of a pipe under external pressure or internal vacuum: the "
            "long-tube value p_cr = 2·E/(1 − ν²)·(t/D)³, or with an unsupported length between stiffeners the "
            "von Mises formula minimised over the lobe number. With a yield strength and ovality it adds "
            "Timoshenko's pressure of first yield for an out-of-round tube, and with a safety factor the "
            "allowable external pressure. This is a physical estimate, not a code design by ASME B31.3 304.1.3 "
            "or Section VIII UG-28."
        ),
        keywords=(
            "external pressure buckling",
            "vacuum collapse pipe",
            "critical collapse pressure",
            "von Mises buckling",
            "ovality collapse Timoshenko",
            "full vacuum rating",
            "外压失稳",
            "真空管道临界压力",
            "椭圆度",
        ),
        inputs=(
            Param(
                "outside_diameter",
                "Outside diameter of the pipe (mechanical/P-101).",
                unit="mm",
                symbol="D_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Wall thickness available to resist collapse: nominal less mill tolerance and corrosion allowance.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ELASTIC_MODULUS,
            POISSON,
            Param(
                "unsupported_length",
                "Length between stiffening rings, flanges or other sections held circular. Leave out for a long pipe.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength of the pipe material at temperature; give it with ovality to get the pressure of "
                "first yield.",
                unit="MPa",
                symbol="σ_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ovality",
                "Out-of-roundness (D_max − D_min)/D as a fraction, for example 0.01 for 1 %. No default: it "
                "depends on the product standard, bending and handling.",
                required=False,
                hard_min=0.0,
                hard_max=0.1,
            ),
            Param(
                "safety_factor",
                "Factor dividing the governing pressure to give the allowable external pressure. No default; "
                "values of about 3 on elastic buckling are common in pressure equipment practice.",
                required=False,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output(
                "critical_pressure",
                "Elastic critical external pressure of the round tube (for the unsupported length if given).",
                "kPa",
                "p_cr",
            ),
            Output("yield_onset_pressure", "External pressure at first yield of the out-of-round tube.", "kPa", "p_y"),
            Output(
                "allowable_external_pressure",
                "Lower of the critical and first-yield pressures divided by the safety factor.",
                "kPa",
            ),
            Output("long_tube_critical_pressure", "Critical pressure of an infinitely long tube.", "kPa"),
            Output(
                "buckling_lobes", "Number of circumferential lobes of the buckling mode.", "1", "n", intermediate=True
            ),
            Output(
                "yield_pressure",
                "External pressure giving a hoop stress equal to yield in the round tube, σ_y·t/R.",
                "kPa",
                intermediate=True,
            ),
            Output("diameter_to_thickness", "D_o/t.", "1", intermediate=True),
        ),
        formulas=(
            "p_cr = E/(4·(1 − ν²))·(t/R)³",
            "p = (E·t/R)/(n² − 1 + Z²/2)·(1/(n²/Z² + 1)² + t²/(12·R²·(1 − ν²))·(n² − 1 + Z²)²), Z = π·R/L",
            "p_y² − (σ_y·t/R + (1 + 3·(R/t)·O)·p_cr)·p_y + σ_y·(t/R)·p_cr = 0",
            "p_allow = min(p_cr, p_y)/SF",
        ),
        assumptions=(
            "Thin, linearly elastic cylinder under uniform external pressure on the wall; R is the mean radius.",
            "With an unsupported length the ends are held circular but free to rotate; the end thrust of the "
            "pressure is included.",
            "Ovality is a two-lobe initial shape; first yield is taken as the limit for the out-of-round tube.",
        ),
        limitations=(
            "Not a code calculation: ASME B31.3 refers external pressure design to Section VIII UG-28 charts, "
            "and EN 13480-3 clause 9 has its own rules; use those for design.",
            "Elastic theory only: for D/t below about 20 to 30 collapse is partly plastic, and the first-yield "
            "pressure, not p_cr, is the meaningful figure.",
            "No axial load, bending, external point loads, soil load or creep (plastics lose stiffness with time).",
        ),
        sources=(LONG_TUBE, VON_MISES, TIMOSHENKO),
        related=("mechanical/P-209", "mechanical/P-201", "mechanical/P-101", "mechanical/P-110"),
        formula=_formula,
    )
)
