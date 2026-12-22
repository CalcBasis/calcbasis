"""mechanical/G-7407 — aluminium alloy member in compression and bending, GB 50429-2007 chapters 5, 7 and 8 and
appendix C."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7407"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
_YOUNG, _SHEAR = 70000.0, 27000.0  # table 4.3.7
COLUMN = {"weak": (0.20, 0.15), "strong": (0.35, 0.10)}  # α, λ̄_0 behind appendix B
BEAM = {"weak": (0.20, 0.36), "strong": (0.25, 0.30)}  # appendix C
ETA_1 = {"weak": 0.75, "strong": 0.90}  # 8.2.1
# Largest ratios of fully effective plates (table 5.2.1-1) and tubes (table 5.2.1-2): not welded, welded.
INTERNAL = {"weak": (21.5, 17.0), "strong": (17.0, 15.0)}
OUTSTAND = {"weak": (6.0, 5.0), "strong": (5.0, 4.0)}
TUBE = {"weak": (50.0, 35.0), "strong": (35.0, 25.0)}

GB_50429 = Source(
    title="GB 50429-2007, Code for design of aluminium structures (铝合金结构设计规范)",
    publisher="Ministry of Construction of the PRC",
    license_status="method_cited",
    section="4.3.7; tables 5.2.1-1 and 5.2.1-2; table 6.1.1; 7.2.1, 7.2.2 and commentary; 8.1.1, 8.2.1, 8.2.2; "
    "appendices B and C",
    note="Column stability factor from the Perry expression in the commentary to 7.2.2, which gives the values of tables "
    "B-1 and B-2; weld factor of table 7.2.2; beam stability factor and critical moment of appendix C; interaction "
    "checks 8.1.1, 8.2.2-1 and 8.2.2-2. Method cited; text not reproduced. Read from a public online copy with the "
    "formula images on 2026-12-22.",
)
NOTE = Source(
    title="Reading of φ_by for I-sections",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Bending about the weak axis does not cause lateral-torsional buckling of a doubly symmetric I-section, so "
    "φ_by = 1.0 is used.",
)


def perry(relative: float, alpha: float, start: float) -> float:
    if relative <= start:
        return 1.0
    s = 1.0 + alpha * (relative - start) + relative**2
    return min(1.0, (s - sqrt(s**2 - 4.0 * relative**2)) / (2.0 * relative**2))


def weld_factor(relative: float, kind: str, hardening: str, softening: float, share: float) -> float:
    """η_haz of table 7.2.2; share is A_haz/A."""
    if kind == "none":
        return 1.0
    if kind == "transverse":
        return softening
    if hardening == "weak":
        rest = 1.0 - share * (1.0 - softening)  # A_1/A
        return 1.0 - (1.0 - rest) * 10.0**-relative - (0.05 + 0.1 * rest) * relative ** (1.3 * (1.0 - relative))
    if relative <= 0.2:
        return 1.0
    value = 1.0 + 0.04 * (4.0 * relative) ** (0.5 - relative) - 0.22 * relative ** (1.4 * (1.0 - relative))
    return min(1.0, value)


def _need(v, name, why):
    if v[name] is None:
        raise CalcError("missing_input", f"{why} needs {name}.", hint=f"Enter {name}.")
    return v[name]


def _plates(v):
    """True if a plate is wider than the fully effective limit."""
    welded = 0 if v["welding"] == "none" else 1
    ratio, hardening = 240.0 / v["proof_strength"], v["hardening"]
    if v["section"] == "tube":
        limit = TUBE[hardening][welded] * ratio
        if _need(v, "internal_ratio", "A tube") > limit:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: D/t is above the limit {limit:.1f} of table 5.2.1-2. No result is returned.",
                hint="Use a thicker tube.",
            )
        return False
    wide = _need(v, "internal_ratio", "An I or box section") > INTERNAL[hardening][welded] * sqrt(ratio)
    if v["section"] == "i_section":
        wide |= _need(v, "outstand_ratio", "An I-section") > OUTSTAND[hardening][welded] * sqrt(ratio)
    return wide


def _beam_factor(v, out):
    """φ_b of appendix C for bending of a doubly symmetric I-section about the strong axis."""
    if v["section"] != "i_section" or v["moment_x"] == 0.0:
        return 1.0
    warping, torsion = (_need(v, n, "The beam stability factor") for n in ("warping_constant", "torsion_constant"))
    lateral = _need(v, "lateral_length", "The beam stability factor") * 1.0e3
    twist = (v["torsion_length"] or v["lateral_length"]) * 1.0e3
    shift = 0.0
    if v["load_height"] != 0.0:
        shift = _need(v, "load_height_factor", "A load away from the shear centre") * v["load_height"]
    minor = v["inertia_y"]
    under = shift**2 + warping / minor + _SHEAR * torsion * twist**2 / (pi**2 * _YOUNG * minor)
    critical = v["moment_factor"] * pi**2 * _YOUNG * minor / lateral**2 * (shift + sqrt(under))
    relative = sqrt(v["modulus_x"] * v["design_strength"] / critical)
    out |= {"critical_moment": critical / 1.0e6, "beam_slenderness": relative}
    return perry(relative, *BEAM[v["hardening"]])


def _formula(v, ctx):
    area, f, hardening = v["area"], v["design_strength"], v["hardening"]
    force = v["axial_force"] * 1.0e3
    m_x, m_y = v["moment_x"] * 1.0e6, v["moment_y"] * 1.0e6
    if f > v["proof_strength"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the design strength is above the 0.2 % proof strength.",
            hint="The design strength is the proof strength divided by 1.2.",
        )
    if _plates(v) and v["effective_area"] is None:
        raise CalcError(
            "missing_input",
            "A plate is wider than the fully effective limit of table 5.2.1-1, so effective_area is needed.",
            hint="Work out the effective area for local buckling by 5.2.3 and enter it, with effective section moduli.",
        )
    effective = v["effective_area"] or area
    if effective > area or (v["net_area"] or 0.0) > area:
        raise CalcError("invalid_value", "An effective or net area is above the gross area.", hint="Check the areas.")
    reduction = effective / area  # η_e
    softening, share = 1.0, 0.0
    if v["welding"] != "none":
        softening = _need(v, "haz_factor", "A welded member")
        _need(v, "net_area", "The strength of a welded member")
        if v["welding"] == "longitudinal" and hardening == "weak":
            share = _need(v, "haz_area", "A lengthwise weld") / area
            if share > 1.0:
                raise CalcError("invalid_value", "haz_area is above the gross area.", hint="Check haz_area.")

    out = {}
    factors, elastic = {}, {}
    for axis in ("x", "y"):
        slenderness = v[f"effective_length_{axis}"] * 1.0e3 / sqrt(v[f"inertia_{axis}"] / area)
        relative = slenderness / pi * sqrt(v["proof_strength"] / _YOUNG)
        weld = weld_factor(relative * sqrt(reduction), v["welding"], hardening, softening, share)
        factors[axis] = reduction * weld * perry(relative, *COLUMN[hardening])
        elastic[axis] = pi**2 * _YOUNG * area / (1.2 * slenderness**2)
        out |= {f"slenderness_{axis}": slenderness, f"column_factor_{axis}": factors[axis]}
        if slenderness * sqrt(v["proof_strength"] / 240.0) > 150.0:
            ctx.warn(
                f"beyond_table_{axis}", f"The slenderness about {axis} is beyond the end of the tables of appendix B."
            )
    out["compression_resistance"] = min(factors.values()) * area * f / 1.0e3

    beam = _beam_factor(v, out)
    out["beam_factor"] = beam
    open_section = v["section"] == "i_section"
    gamma_y = 1.05 if open_section and hardening == "weak" else 1.0
    side = 1.0 if open_section else 0.7  # η of 8.2.1
    growth = {}
    for axis in ("x", "y"):
        growth[axis] = 1.0 - ETA_1[hardening] * force / elastic[axis]
        if growth[axis] <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the axial force is above the elastic buckling limit about {axis}. No result is returned.",
                hint="Use a stiffer section or a shorter buckling length.",
            )
    s_x, s_y = m_x / v["modulus_x"], m_y / v["modulus_y"]
    out["strength_utilization"] = (force / (v["net_area"] or effective) + s_x + s_y / gamma_y) / f
    out["stability_utilization_x"] = (
        force / (factors["x"] * area) + v["equivalent_moment_x"] * s_x / growth["x"] + side * s_y
    ) / f
    out["stability_utilization_y"] = (
        force / (factors["y"] * area) + side * s_x / beam + v["equivalent_moment_y"] * s_y / (gamma_y * growth["y"])
    ) / f
    out["utilization"] = max(value for name, value in out.items() if "utilization" in name)
    if out["utilization"] > 1.0:
        ctx.warn("limit_exceeded", f"The member does not pass: utilization {out['utilization']:.2f}.")
    return out


def _q(name, description, unit, symbol, **extra):
    return Param(name, description, unit=unit, symbol=symbol, **{**_POS, **extra})


def _load(name, description, unit, symbol):
    return Param(name, description, unit=unit, symbol=symbol, hard_min=0.0)


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium member in compression and bending (GB 50429)",
        version="1.0.0",
        summary=(
            "Strength and stability of a doubly symmetric aluminium alloy member, I-section, box or tube, under axial "
            "compression and bending about both axes, with welds and local buckling, by the Chinese code GB 50429-2007."
        ),
        keywords=(
            "aluminium column buckling",
            "aluminum beam-column",
            "aluminium alloy member 6061-T6 compression",
            "heat affected zone aluminium member",
            "GB 50429 aluminium structures",
            "铝合金构件稳定",
            "铝合金压弯构件",
            "铝合金轴心受压 稳定系数",
            "铝合金结构设计规范",
        ),
        inputs=(
            Param("section", "Kind of section.", kind="choice", choices=("i_section", "box", "tube")),
            Param(
                "hardening",
                "Weak hardening for alloys in temper T6, strong for the others.",
                kind="choice",
                choices=("weak", "strong"),
            ),
            Param(
                "welding",
                "Welds on the member: none, along its length, or across it.",
                kind="choice",
                choices=("none", "longitudinal", "transverse"),
            ),
            _q("proof_strength", "0.2 % proof strength, characteristic value.", "MPa", "f_02"),
            _q("design_strength", "Design strength for compression and bending.", "MPa", "f"),
            _load("axial_force", "Design axial compression.", "kN", "N"),
            _load("moment_x", "Largest design moment about the strong axis.", "kN*m", "M_x"),
            _load("moment_y", "Largest design moment about the weak axis.", "kN*m", "M_y"),
            _q("area", "Gross area.", "mm**2", "A"),
            _q("inertia_x", "Gross second moment of area about the strong axis.", "mm**4", "I_x"),
            _q("inertia_y", "Gross second moment of area about the weak axis.", "mm**4", "I_y"),
            _q("modulus_x", "Effective section modulus about the strong axis.", "mm**3", "W_ex"),
            _q("modulus_y", "Effective section modulus about the weak axis.", "mm**3", "W_ey"),
            _q("effective_length_x", "Buckling length about the strong axis.", "m", "l_0x"),
            _q("effective_length_y", "Buckling length about the weak axis.", "m", "l_0y"),
            _q(
                "internal_ratio",
                "Width-to-thickness ratio of the widest plate held on both edges; D/t for a tube.",
                "1",
                "b/t",
                required=False,
            ),
            _q("outstand_ratio", "Width-to-thickness ratio of the flange outstand.", "1", "b_1/t", required=False),
            _q(
                "effective_area",
                "Effective area for local buckling; the gross area if all plates are fully effective.",
                "mm**2",
                "A_e",
                required=False,
            ),
            _q(
                "net_area",
                "Effective net area for the strength check, with holes and weld zones; A_e if left out, needed with welds.",
                "mm**2",
                "A_en",
                required=False,
            ),
            _q("haz_factor", "Strength factor of the heat-affected zone.", "1", "ρ_haz", hard_max=1.0, required=False),
            _q("haz_area", "Area of the heat-affected zones in the section.", "mm**2", "A_haz", required=False),
            _q(
                "equivalent_moment_x",
                "Equivalent moment factor for M_x.",
                "1",
                "β_mx",
                hard_max=1.0,
                default=1.0,
                default_reason="Largest value of 8.2.1, on the safe side.",
            ),
            _q(
                "equivalent_moment_y",
                "Equivalent moment factor for M_y.",
                "1",
                "β_my",
                hard_max=1.0,
                default=1.0,
                default_reason="Largest value of 8.2.1, on the safe side.",
            ),
            _q("warping_constant", "Warping constant of an I-section.", "mm**6", "I_ω", required=False),
            _q("torsion_constant", "Torsion constant of an I-section.", "mm**4", "I_t", required=False),
            _q("lateral_length", "Lateral buckling length of the beam.", "m", "l_y", required=False),
            _q("torsion_length", "Torsional buckling length; l_y if left out.", "m", "l_ω", required=False),
            _q(
                "moment_factor",
                "Factor for the shape of the moment diagram, table C-2.",
                "1",
                "β_1",
                default=1.0,
                default_reason="Uniform moment.",
            ),
            _q("load_height_factor", "Factor for the height of the load, table C-2.", "1", "β_2", required=False),
            Param(
                "load_height",
                "Distance from shear centre to load: negative if the load points at the shear centre.",
                unit="mm",
                symbol="e_a",
                default=0.0,
                default_reason="Load at the shear centre or end moments only.",
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("strength_utilization", "Strength of the section.", "1", "U_s"),
            Output("stability_utilization_x", "Stability, buckling about the strong axis.", "1", "U_x"),
            Output("stability_utilization_y", "Stability, buckling about the weak axis.", "1", "U_y"),
            Output("compression_resistance", "Resistance to compression alone.", "kN", "N_u"),
            Output(
                "column_factor_x", "Column factor about the strong axis, all reductions.", "1", "φ_x", intermediate=True
            ),
            Output(
                "column_factor_y", "Column factor about the weak axis, all reductions.", "1", "φ_y", intermediate=True
            ),
            Output("slenderness_x", "Slenderness about the strong axis.", "1", "λ_x", intermediate=True),
            Output("slenderness_y", "Slenderness about the weak axis.", "1", "λ_y", intermediate=True),
            Output("beam_factor", "Beam stability factor.", "1", "φ_b", intermediate=True),
            Output("critical_moment", "Elastic critical moment.", "kN*m", "M_cr", intermediate=True),
            Output("beam_slenderness", "Relative slenderness of the beam.", "1", "λ_b", intermediate=True),
        ),
        formulas=(
            "s = 1 + α·(λ_r − λ_r0) + λ_r²,  λ_r = (λ/π)·√(f_02/E)",
            "φ = η_e·η_haz·(s − √(s² − 4·λ_r²))/(2·λ_r²)",
            "N/(φ_x·A) + β_mx·M_x/(W_ex·(1 − η_1·N/N_Ex)) + η·M_y/W_ey ≤ f",
            "N/(φ_y·A) + η·M_x/(φ_b·W_ex) + β_my·M_y/(γ_y·W_ey·(1 − η_1·N/N_Ey)) ≤ f",
            "N_E = π²·E·A/(1.2·λ²)",
            "M_cr = β_1·π²·E·I_y/l_y²·(β_2·e_a + √(R))",
            "R = (β_2·e_a)² + I_ω/I_y + G·I_t·l_ω²/(π²·E·I_y)",
        ),
        assumptions=(
            "Doubly symmetric section; E = 70000 MPa and G = 27000 MPa.",
            "The effective section moduli already include local buckling, heat-affected zones and holes.",
            "The column factor uses the slenderness without η_e, as the tables of appendix B are entered.",
            "φ_b = 1.0 for box sections, tubes and bending about the weak axis.",
        ),
        limitations=(
            "Members welded at their ends count as pinned there unless the temper is O, F or T4.",
            "Tees, channels and angles, shear, connections, fatigue and fire are not covered.",
            "Temperatures up to 100 °C.",
        ),
        sources=(GB_50429, NOTE),
        related=("mechanical/G-4205",),
        formula=_formula,
    )
)
