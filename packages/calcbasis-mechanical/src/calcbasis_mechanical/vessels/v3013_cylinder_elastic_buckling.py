"""mechanical/V-3013 — elastic buckling pressure of short and long cylinders under external pressure, with
the critical length."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p220_external_pressure_buckling import LONG_TUBE, VON_MISES, long_tube, von_mises
from ..piping.p231_fill_pressurizing_volume import ELASTIC_MODULUS

CALC_ID = "mechanical/V-3013"

WINDENBURG = Source(
    title="Windenburg and Trilling, Collapse by instability of thin cylindrical shells under external "
    "pressure, Transactions of the ASME 56 (1934); U.S. Experimental Model Basin report 385",
    license_status="method_cited",
    note="Approximation to the von Mises buckling pressure that does not need the number of lobes: p = "
    "2.42·E·(t/D)^2.5/[(1 − ν²)^0.75·(L/D − 0.45·(t/D)^0.5)]. For ν = 0.3 this is the 2.6·E·(t/D)^2.5/(L/D − "
    "0.45·(t/D)^0.5) on which the short-cylinder rules of pressure vessel codes rest. First written from "
    "memory; checked on 2026-12-22 against equation (19) of Bates and others, Simplified formulas for external "
    "pressure design, ASME PVP2022-78354 (OSTI 1897867), which gives the coefficient 4.5·π/10.5^(3/4) = 2.424 "
    "and the length term π·√(t/D)/(4·[10.5·(1 − ν²)]^(1/4)), equal to 0.447·√(t/D) at ν = 0.3; the rounded "
    "2.42 and 0.45 used here change the pressure by well under 1 %. The formula was also found, with the same "
    "2.42, 0.45 and 2.60, as equations 9 and 10 of the 1934 report (U.S. Experimental Model Basin 385, MIT "
    "copy), whose exponents were not legible in the text of the copy. Against the von Mises pressure it lies "
    "within about 5 % for most proportions and up to 15 % above it where the mode changes between two and "
    "three lobes (unit tests); the lower of the two is reported. Setting it equal, without the small 0.45 "
    "term, to the long-cylinder pressure 2·E·(t/D)³/(1 − ν²) gives the critical length L_c = 1.21·(1 − "
    "ν²)^(1/4)·D·(D/t)^0.5, about 1.18·D·(D/t)^0.5 for steel; codes and texts quote coefficients from 1.11 to "
    "1.17, depending on the short-cylinder formula they start from.",
)


def windenburg_trilling(e_mod: float, nu: float, t: float, d: float, length: float) -> float:
    return 2.42 * e_mod * (t / d) ** 2.5 / ((1.0 - nu**2) ** 0.75 * (length / d - 0.45 * math.sqrt(t / d)))


def critical_length(nu: float, t: float, d: float) -> float:
    return 1.21 * (1.0 - nu**2) ** 0.25 * d * math.sqrt(d / t)


def _formula(v, ctx):
    d_out, t, length = v["outside_diameter"], v["thickness"], v["unsupported_length"] * 1e3
    if d_out / t < 10.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: D_o/t = {d_out / t:.3g} is below 10; a wall this thick yields before it buckles elastically.",
            hint="Use the thick-cylinder stresses (mechanical/V-2004) with the yield strength.",
        )
    e_mod, nu = v["elastic_modulus"] * 1e3, v["poisson_ratio"]
    d = d_out - t  # mean diameter
    p_long = long_tube(e_mod, nu, t, d / 2.0)
    l_c = critical_length(nu, t, d)
    p_vm, lobes = von_mises(e_mod, nu, t, d / 2.0, length)
    out = {
        "long_cylinder_pressure": p_long,
        "critical_length": l_c / 1e3,
        "von_mises_pressure": p_vm,
        "buckling_lobes": lobes,
        "length_ratio": length / l_c,
    }
    if length < l_c:
        p_wt = windenburg_trilling(e_mod, nu, t, d, length)
        if length / d <= 0.45 * math.sqrt(t / d) or length < 1.5 * math.sqrt(d / 2.0 * t):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a length of {length:g} mm is so short that the edge supports carry the pressure "
                "directly; the buckling formulas do not apply.",
                hint="Lengths above about 1.5·√(R·t) are covered.",
            )
        out["short_cylinder_pressure"] = p_wt
        critical = min(p_vm, p_wt)
    else:
        critical = p_long
        ctx.warn(
            "long_cylinder",
            f"The length exceeds the critical length {l_c / 1e3:.4g} m: the cylinder buckles in two lobes at the "
            "long-cylinder pressure, and the end supports no longer help. Stiffening rings spaced below the "
            "critical length raise the buckling pressure.",
        )
    out["critical_pressure"] = critical
    sigma = critical * d / (2.0 * t)
    out["hoop_stress_at_buckling"] = sigma
    yield_strength = v["yield_strength"]
    if yield_strength is not None and sigma > 0.5 * yield_strength:
        ctx.warn(
            "inelastic_buckling",
            f"The hoop stress at the elastic buckling pressure, {sigma:.4g} MPa, is more than half the yield "
            f"strength {yield_strength:g} MPa: the real collapse pressure is lower than the elastic value "
            "(plasticity and out-of-roundness).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Elastic buckling of short and long cylinders under external pressure",
        version="1.0.0",
        summary=(
            "Theoretical elastic buckling pressure of a cylindrical shell under external pressure or vacuum: "
            "long-cylinder (Bresse-Bryan) pressure, short-cylinder pressure by Windenburg-Trilling and by "
            "von Mises with the number of lobes, and the critical length that separates the two regimes."
        ),
        keywords=(
            "external pressure",
            "elastic buckling",
            "critical length",
            "Windenburg Trilling",
            "short cylinder",
            "long cylinder",
            "vacuum collapse",
            "外压",
            "弹性失稳",
            "临界长度",
            "短圆筒",
            "长圆筒",
            "临界压力",
        ),
        inputs=(
            Param(
                "outside_diameter", "Outside diameter.", unit="mm", symbol="D_o", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("thickness", "Wall thickness.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "unsupported_length",
                "Length between lines of support (stiffening rings, or head tangent lines plus one third of each "
                "head depth).",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ELASTIC_MODULUS,
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.49,
            ),
            Param(
                "yield_strength",
                "Yield strength at temperature. Optional: used only to warn when the buckling is not elastic.",
                unit="MPa",
                symbol="σ_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "critical_pressure",
                "Elastic buckling pressure: the long-cylinder value above the critical length, otherwise the "
                "lower of the Windenburg-Trilling and von Mises values. No safety factor.",
                "MPa",
                "p_cr",
            ),
            Output("critical_length", "Length above which the supports no longer help.", "m", "L_c"),
            Output("long_cylinder_pressure", "Buckling pressure of an infinitely long cylinder.", "MPa", "p_long"),
            Output(
                "short_cylinder_pressure", "Windenburg-Trilling pressure (below the critical length).", "MPa", "p_WT"
            ),
            Output("von_mises_pressure", "von Mises pressure, lowest over the number of lobes.", "MPa", "p_vM"),
            Output("buckling_lobes", "Number of circumferential lobes of the von Mises mode.", "", "n"),
            Output("hoop_stress_at_buckling", "Membrane hoop stress at the critical pressure.", "MPa", "σ_cr"),
            Output("length_ratio", "Length over critical length.", "", "L/L_c", intermediate=True),
        ),
        formulas=(
            "p_long = 2·E·(t/D)³/(1 − ν²)",
            "p_WT = 2.42·E·(t/D)^2.5/[(1 − ν²)^0.75·(L/D − 0.45·(t/D)^0.5)]",
            "L_c = 1.21·(1 − ν²)^(1/4)·D·(D/t)^0.5",
            "p_vM = min over n of (E·t/R)/(n² − 1 + Z²/2)·{1/(n²/Z² + 1)² + t²·(n² − 1 + Z²)²/(12·R²·(1 − ν²))}, "
            "Z = π·R/L",
            "σ_cr = p_cr·D/(2·t), D = D_o − t",
        ),
        assumptions=(
            "Perfectly round, elastic cylinder of uniform thickness, held circular at both ends of the length, "
            "under uniform external pressure on the sides and ends.",
            "D is the mean diameter.",
        ),
        limitations=(
            "Theoretical pressures without any margin. Real shells collapse lower because of out-of-roundness "
            "and plasticity; codes apply a factor of about 3 and their own charts (ASME UG-28, GB/T 150.3, "
            "EN 13445-3 clause 8). This is not a code calculation.",
            "D_o/t below 10 is refused.",
            "The Windenburg-Trilling formula was checked against a 2022 restatement (PVP2022-78354), not the 1934 "
            "report; the von Mises formula is written from memory. They agree with each other within about 5 % "
            "for most proportions.",
        ),
        sources=(LONG_TUBE, WINDENBURG, VON_MISES),
        related=("mechanical/P-220", "mechanical/V-3201", "mechanical/V-2001"),
        formula=_formula,
    )
)
