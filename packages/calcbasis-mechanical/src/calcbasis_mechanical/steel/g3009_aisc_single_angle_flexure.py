"""mechanical/G-3009 — flexural strength of single angles, AISC 360 section F10."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3009"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_F10 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter F, section F10 (single angles)",
    publisher="AISC",
    license_status="method_cited",
    note="Yielding M_n = 1.5·M_y. Lateral-torsional buckling: M_n = (1.92 − 1.17·√(M_y/M_cr))·M_y ≤ 1.5·M_y "
    "when M_y/M_cr ≤ 1.0, and (0.92 − 0.17·M_cr/M_y)·M_cr otherwise. M_cr about the major principal "
    "axis: 9·E·A_g·r_z·t·C_b/(8·L_b)·[√(1 + (4.4·β_w·r_z/(L_b·t))²) + 4.4·β_w·r_z/(L_b·t)]. Equal-leg "
    "angle bent about a geometric axis without restraint: M_cr = 0.58·E·b⁴·t·C_b/L_b²·[√(1 + "
    "0.88·(L_b·t/b²)²) ∓ 1] (minus with the toe in compression) and M_y taken as 0.80 of the "
    "geometric-axis yield moment. Leg local buckling with the toe in compression: compact to "
    "0.54·√(E/F_y), M_n = F_y·S_c·(2.43 − 1.72·(b/t)·√(F_y/E)) to 0.91·√(E/F_y), then F_cr = "
    "0.71·E/(b/t)². C_b not above 1.5. φ_b = 0.90, Ω_b = 1.67. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on "
    "2026-12-25.",
)

AXES = ("geometric_restrained", "geometric_unrestrained", "principal_major", "principal_minor")


def ltb_strength(my: float, mcr: float) -> float:
    """Nominal moment for lateral-torsional buckling from the yield moment and the elastic critical moment."""
    if my / mcr <= 1.0:
        return min((1.92 - 1.17 * math.sqrt(my / mcr)) * my, 1.5 * my)
    return (0.92 - 0.17 * mcr / my) * mcr


def geometric_critical_moment(e, b, t, lb, cb, toe_in_compression: bool) -> float:
    """M_cr of an equal-leg angle bent about a geometric axis with no lateral-torsional restraint (N·mm)."""
    root = math.sqrt(1.0 + 0.88 * (lb * t / b**2) ** 2)
    return 0.58 * e * b**4 * t * cb / lb**2 * (root - 1.0 if toe_in_compression else root + 1.0)


def principal_critical_moment(e, area, rz, t, lb, cb, beta_w) -> float:
    """M_cr about the major principal axis (N·mm)."""
    term = 4.4 * beta_w * rz / (lb * t)
    return 9.0 * e * area * rz * t * cb / (8.0 * lb) * (math.sqrt(1.0 + term**2) + term)


def local_buckling_stress_factor(ratio: float, e: float, fy: float) -> tuple[float, str]:
    """M_n/(F_y·S_c) for leg local buckling and the class of the leg."""
    root = math.sqrt(e / fy)
    if ratio <= 0.54 * root:
        return 1.5, "compact"
    if ratio <= 0.91 * root:
        return 2.43 - 1.72 * ratio / root, "noncompact"
    return 0.71 * e / ratio**2 / fy, "slender"


def _need(v, name, axis):
    if v[name] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs {name} for axis = {axis}. No result is returned.",
            hint=f"Give {name} with its unit.",
        )
    return v[name]


def _formula(v, ctx):
    axis, fy, e = v["axis"], v["yield_strength"], v["elastic_modulus"]
    b, t, s = v["leg_width"], v["thickness"], v["section_modulus"]
    toe_c = v["toe_stress"] == "compression"
    reduction = 0.8 if axis == "geometric_unrestrained" else 1.0
    my = reduction * fy * s
    out = {"yield_moment": my / 1.0e6}
    nominal, governing = 1.5 * my, 1.0
    if axis in ("geometric_unrestrained", "principal_major"):
        lb = _need(v, "unbraced_length", axis) * 1000.0
        if axis == "geometric_unrestrained":
            mcr = geometric_critical_moment(e, b, t, lb, v["cb"], toe_c)
        else:
            mcr = principal_critical_moment(
                e, _need(v, "area", axis), _need(v, "rz", axis), t, lb, v["cb"], v["beta_w"]
            )
        out["critical_moment"] = mcr / 1.0e6
        ltb = ltb_strength(my, mcr)
        out["ltb_strength"] = ltb / 1.0e6
        if ltb < nominal:
            nominal, governing = ltb, 2.0
    if toe_c:
        factor, leg_class = local_buckling_stress_factor(b / t, e, fy)
        if leg_class != "compact":
            local = factor * fy * reduction * s
            out["local_buckling_strength"] = local / 1.0e6
            if local < nominal:
                nominal, governing = local, 3.0
            ctx.warn(
                "leg_not_compact",
                f"b/t = {b / t:.1f}: the leg is {leg_class}, so leg local buckling is checked.",
            )
    available = 0.90 * nominal if v["design_basis"] == "LRFD" else nominal / 1.67
    out.update(
        {
            "available_strength": available / 1.0e6,
            "nominal_strength": nominal / 1.0e6,
            "governing_limit_state": governing,
            "leg_slenderness": b / t,
        }
    )
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / out["available_strength"]
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The required moment is {out['utilization']:.2f} times the available flexural strength.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flexural strength of single angles (AISC 360 F10)",
        version="1.1.0",
        summary=(
            "Flexural strength of a single angle by AISC 360 section F10, as the lowest of yielding "
            "(M_n = 1.5·M_y), lateral-torsional buckling and leg local buckling. Covers bending about a "
            "geometric axis with continuous lateral-torsional restraint, bending of an equal-leg angle about a "
            "geometric axis with no restraint (M_y taken as 0.80 of the geometric yield moment), and bending "
            "about the major or minor principal axis. φ_b = 0.90, Ω_b = 1.67."
        ),
        keywords=(
            "AISC 360",
            "F10",
            "single angle flexure",
            "angle bending",
            "geometric axis",
            "principal axis",
            "leg local buckling",
            "lateral-torsional buckling angle",
            "LRFD",
            "ASD",
            "美标",
            "单角钢受弯",
            "几何轴",
            "主轴",
            "受弯承载力",
        ),
        inputs=(
            Param(
                "axis",
                "geometric_restrained: bent about a geometric axis with continuous lateral-torsional restraint. "
                "geometric_unrestrained: equal-leg angle bent about a geometric axis with no lateral-torsional "
                "restraint. principal_major, principal_minor: bent about a principal axis.",
                kind="choice",
                choices=AXES,
            ),
            Param(
                "toe_stress",
                "Whether the toe of the outstanding leg is in compression or in tension under the moment. Leg "
                "local buckling applies only with the toe in compression.",
                kind="choice",
                choices=("compression", "tension"),
            ),
            Param(
                "section_modulus",
                "Elastic section modulus about the axis of bending (geometric or principal, as chosen), to the "
                "extreme fibre.",
                unit="mm**3",
                symbol="S",
                **_POS,
            ),
            Param(
                "leg_width",
                "Full width of the leg in compression (the longer leg if unsure).",
                unit="mm",
                symbol="b",
                **_POS,
            ),
            Param("thickness", "Leg thickness.", unit="mm", symbol="t", **_POS),
            Param(
                "yield_strength",
                "Specified minimum yield stress, for example 36 ksi (250 MPa) for ASTM A36. No default: it "
                "depends on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "design_basis",
                "LRFD: φ_b·M_n, to compare with factored loads. ASD: M_n/Ω_b, to compare with service loads. No "
                "default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "unbraced_length",
                "Laterally unbraced length. Needed for geometric_unrestrained and principal_major.",
                unit="m",
                symbol="L_b",
                required=False,
                **_POS,
            ),
            Param(
                "cb",
                "Lateral-torsional buckling modification factor; not above 1.5 for single angles.",
                symbol="C_b",
                default=1.0,
                default_reason="uniform moment, the conservative case",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "area",
                "Cross-sectional area. Needed for principal_major.",
                unit="mm**2",
                symbol="A",
                required=False,
                **_POS,
            ),
            Param(
                "rz",
                "Radius of gyration about the minor principal axis. Needed for principal_major.",
                unit="mm",
                symbol="r_z",
                required=False,
                **_POS,
            ),
            Param(
                "beta_w",
                "Section property β_w of unequal-leg angles: positive with the short leg in compression, "
                "negative with the long leg in compression.",
                unit="mm",
                symbol="β_w",
                default=0.0,
                default_reason="equal-leg angle",
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                **_POS,
            ),
            Param(
                "required_strength",
                "Required flexural strength on the same basis (M_u for LRFD, M_a for ASD). Optional.",
                unit="kN*m",
                symbol="M_r",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("available_strength", "φ_b·M_n (LRFD) or M_n/Ω_b (ASD).", "kN*m", "M_c"),
            Output("nominal_strength", "Nominal flexural strength.", "kN*m", "M_n"),
            Output("utilization", "M_r/M_c, when the required strength is given.", "1"),
            Output(
                "governing_limit_state",
                "1 = yielding, 2 = lateral-torsional buckling, 3 = leg local buckling.",
                "1",
            ),
            Output(
                "yield_moment",
                "M_y used in the checks (0.80·F_y·S for geometric_unrestrained).",
                "kN*m",
                "M_y",
                intermediate=True,
            ),
            Output("critical_moment", "Elastic lateral-torsional buckling moment.", "kN*m", "M_cr", intermediate=True),
            Output("ltb_strength", "Nominal strength for lateral-torsional buckling.", "kN*m", intermediate=True),
            Output("local_buckling_strength", "Nominal strength for leg local buckling.", "kN*m", intermediate=True),
            Output("leg_slenderness", "b/t.", "1", "b/t", intermediate=True),
        ),
        formulas=(
            "yielding: M_n = 1.5·M_y",
            "M_y/M_cr ≤ 1.0: M_n = (1.92 − 1.17·√(M_y/M_cr))·M_y ≤ 1.5·M_y",
            "M_y/M_cr > 1.0: M_n = (0.92 − 0.17·M_cr/M_y)·M_cr",
            "major principal axis: M_cr = 9·E·A_g·r_z·t·C_b/(8·L_b)·[√(1 + (4.4·β_w·r_z/(L_b·t))²) + "
            "4.4·β_w·r_z/(L_b·t)]",
            "geometric axis, equal legs, no restraint: M_cr = 0.58·E·b⁴·t·C_b/L_b²·[√(1 + 0.88·(L_b·t/b²)²) ∓ 1]",
            "leg local buckling, noncompact: M_n = F_y·S_c·(2.43 − 1.72·(b/t)·√(F_y/E))",
            "leg local buckling, slender: M_n = 0.71·E/(b/t)²·S_c",
        ),
        assumptions=(
            "For geometric_unrestrained the angle has equal legs and the moment is about one geometric axis; "
            "M_y and S_c are taken as 0.80 of the geometric-axis values.",
            "In the geometric-axis M_cr the sign is minus with the toe in compression and plus with the toe in tension.",
        ),
        limitations=(
            "Unequal-leg angles without lateral-torsional restraint bent about a geometric axis have to be "
            "resolved into principal-axis moments and combined with G-4003.",
            "Lateral-torsional restraint only at the point of maximum moment (M_cr times 1.25) is not covered.",
            "Section properties are inputs.",
        ),
        sources=(AISC_F10,),
        related=("mechanical/G-2103", "mechanical/G-3403", "mechanical/G-4003"),
        formula=_formula,
    )
)
