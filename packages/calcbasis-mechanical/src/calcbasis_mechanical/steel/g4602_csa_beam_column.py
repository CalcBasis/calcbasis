"""mechanical/G-4602 — CSA S16: I-section in compression and bending, with lateral torsional buckling."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4602"
E, PHI = 2.0e5, 0.9
G = E / 2.6
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

CSA_S16 = Source(
    title="CSA S16, Design of steel structures",
    publisher="CSA Group",
    license_status="method_cited",
    section="13.3.1, 13.5, 13.6(a) and (b), 13.8.3, 13.8.4, 13.8.5",
    note="The standard itself was not read. The rules come from the publications listed below, which quote its clauses.",
)
CSI = Source(
    title="Steel Frame Design Manual CSA S16-14 for ETABS",
    publisher="Computers and Structures, Inc.",
    url="https://docs.csiamerica.com/manuals/etabs/Steel%20Frame%20Design/SFD-CSA-S16-14.pdf",
    license_status="method_cited",
    note="Read as extracted text on 2026-12-22 for C_r with n, M_r of classes 1 to 3, U_1, ω_1 and the interaction of 13.8.3. "
    "The extracted form of 13.8.2 for class 1 and 2 I-shapes was not readable, so it is not used.",
)
SSRC = Source(
    title="Lateral-torsional buckling response of welded wide-flange girders",
    publisher="Structural Stability Research Council, Proceedings of the Annual Stability Conference 2018",
    url="https://files.ssrcweb.org/proceedings/2018/lateraltorsional-buckling-response-of-welded-wide-flange-girders.pdf",
    license_status="method_cited",
    note="Equations 1 to 4: M_r with 1.15 and 0.28, M_u and ω_2.",
)


def compression_factor(slenderness: float, n: float) -> float:
    """C_r over φ·A·F_y, 13.3.1."""
    return (1.0 + slenderness ** (2.0 * n)) ** (-1.0 / n)


def lateral_moment(section_moment: float, elastic_moment: float) -> float:
    """M_r over φ, 13.6."""
    if elastic_moment > 0.67 * section_moment:
        return min(section_moment, 1.15 * section_moment * (1.0 - 0.28 * section_moment / elastic_moment))
    return elastic_moment


def _formula(v, ctx):
    fy, area = v["yield_strength"], v["area"]
    n = 2.24 if v["column_curve"] == "n_2_24" else 1.34
    cf, mx, my = v["axial_compression"] * 1e3, v["major_moment"] * 1e6, v["minor_moment"] * 1e6
    if my > 0.0 and v["minor_modulus"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a moment about the minor axis needs minor_modulus.",
            hint="Give Z_y for class 1 and 2, or S_y for class 3.",
        )
    r = (v["major_gyration_radius"], v["minor_gyration_radius"])
    slender = (v["major_effective_length"] / r[0], v["minor_effective_length"] / r[1])
    euler = [math.pi**2 * E * area / s**2 for s in slender]
    squash = area * fy
    lam = [math.sqrt(squash / e) for e in euler]
    cr = [PHI * squash * compression_factor(x, n) for x in lam]
    iy = area * r[1] ** 2
    length = v["unbraced_length"]
    mu = (
        v["moment_gradient_factor"]
        * math.pi
        / length
        * math.sqrt(E * iy * G * v["torsion_constant"] + (math.pi * E / length) ** 2 * iy * v["warping_constant"])
    )
    mp = v["major_modulus"] * fy
    mrx, mrl = PHI * mp, PHI * lateral_moment(mp, mu)
    mry = PHI * v["minor_modulus"] * fy if v["minor_modulus"] is not None else None
    if cf >= min(euler):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is above the elastic buckling load {min(euler) / 1e3:.0f} kN.",
            hint="Use a stiffer section or a shorter effective length.",
        )
    omega = [v["major_moment_factor"], v["minor_moment_factor"]]
    u = [w / (1.0 - cf / e) for w, e in zip(omega, euler, strict=True)]
    ux, uy = (max(1.0, x) for x in u)
    minor = my / mry if my > 0.0 else 0.0
    section = cf / (PHI * squash) + ux * mx / mrx + uy * minor
    member = cf / min(cr) + u[0] * mx / mrx + u[1] * minor
    lateral = cf / min(cr) + ux * mx / mrl + uy * minor
    use = max(section, member, lateral)
    if use > 1.0:
        ctx.warn("strength_exceeded", f"The largest utilisation is {use:.2f}. The member is not strong enough.")
    if max(slender) > 200.0:
        ctx.warn("slender_member", "The slenderness is above 200. Check that the standard allows it.")
    out = {
        "utilisation": use,
        "section_utilisation": section,
        "member_utilisation": member,
        "lateral_utilisation": lateral,
        "compression_resistance_x": cr[0] / 1e3,
        "compression_resistance_y": cr[1] / 1e3,
        "moment_resistance_x": mrx / 1e6,
        "lateral_moment_resistance": mrl / 1e6,
        "slenderness_x": lam[0],
        "slenderness_y": lam[1],
        "elastic_moment": mu / 1e6,
        "amplification_x": u[0],
        "amplification_y": u[1],
    }
    if mry is not None:
        out["moment_resistance_y"] = mry / 1e6
    return out


def _mm(name, text, symbol):
    return Param(name, text, unit="mm", symbol=symbol, **_POS)


def _omega(name, text, symbol):
    return Param(
        name,
        text + " End moments only: 0.6 − 0.4·κ ≥ 0.4, κ positive in double curvature.",
        symbol=symbol,
        default=1.0,
        default_reason="Uniform moment or distributed load, on the safe side.",
        hard_min=0.4,
        hard_max=1.0,
    )


ZERO = {"default": 0.0, "default_reason": "No such action.", "hard_min": 0.0}

register(
    Calculation(
        id=CALC_ID,
        name="Steel I-section beam-column to the Canadian standard (CSA S16)",
        version="1.0.0",
        summary=(
            "Compression and moment resistance of a doubly symmetric I-section by CSA S16, with lateral torsional buckling, "
            "and the check under compression with bending in a braced frame."
        ),
        keywords=(
            "CSA S16",
            "Canadian steel design",
            "CSA S16 compressive resistance Cr n 1.34",
            "CSA S16 laterally unsupported beam Mr Mu",
            "factored moment resistance W shape Canada",
            "CSA S16 beam-column",
            "omega 2 moment gradient CSA",
            "加拿大规范 钢结构",
            "CSA S16 压弯构件",
            "加拿大 钢梁 整体稳定 承载力",
        ),
        inputs=(
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="F_y", hard_min=200.0, hard_max=700.0),
            Param("area", "Gross area.", unit="mm^2", symbol="A", **_POS),
            Param(
                "major_modulus",
                "Modulus about the major axis: Z_x for class 1 and 2, S_x for class 3.",
                unit="mm^3",
                symbol="Z_x",
                **_POS,
            ),
            Param(
                "minor_modulus",
                "Modulus about the minor axis, needed with a minor moment: Z_y for class 1 and 2, S_y for class 3.",
                unit="mm^3",
                symbol="Z_y",
                required=False,
                **_POS,
            ),
            _mm("major_gyration_radius", "Radius of gyration, major axis.", "r_x"),
            _mm("minor_gyration_radius", "Radius of gyration, minor axis.", "r_y"),
            Param("torsion_constant", "Torsion constant.", unit="mm^4", symbol="J", **_POS),
            Param("warping_constant", "Warping constant.", unit="mm^6", symbol="C_w", hard_min=0.0),
            _mm("major_effective_length", "Effective length for buckling about x.", "KL_x"),
            _mm("minor_effective_length", "Effective length for buckling about y.", "KL_y"),
            _mm("unbraced_length", "Length between lateral supports of the beam.", "L"),
            Param(
                "column_curve",
                "Exponent of the column curve. n_1_34: rolled W-shapes. n_2_24: welded wide-flange (WWF) shapes.",
                kind="choice",
                choices=("n_1_34", "n_2_24"),
                default="n_1_34",
                default_reason="Rolled sections, the lower curve.",
            ),
            Param(
                "moment_gradient_factor",
                "Factor for the moment diagram, 4·M_max/√(M_max² + 4·M_a² + 7·M_b² + 4·M_c²) ≤ 2.5 with the quarter-point moments.",
                symbol="ω_2",
                default=1.0,
                default_reason="Uniform moment, on the safe side.",
                hard_min=1.0,
                hard_max=2.5,
            ),
            Param("axial_compression", "Factored axial compression.", unit="kN", symbol="C_f", **ZERO),
            Param("major_moment", "Largest factored first-order moment about x.", unit="kN*m", symbol="M_fx", **ZERO),
            Param("minor_moment", "Largest factored first-order moment about y.", unit="kN*m", symbol="M_fy", **ZERO),
            _omega("major_moment_factor", "Equivalent uniform moment factor about x.", "ω_1x"),
            _omega("minor_moment_factor", "Equivalent uniform moment factor about y.", "ω_1y"),
        ),
        outputs=(
            Output("utilisation", "Largest utilisation.", "1", "U"),
            Output("section_utilisation", "Cross-sectional strength.", "1", "U_a"),
            Output("member_utilisation", "Overall member strength.", "1", "U_b"),
            Output("lateral_utilisation", "Lateral torsional buckling strength.", "1", "U_c"),
            Output("compression_resistance_x", "Compressive resistance, buckling about x.", "kN", "C_rx"),
            Output("compression_resistance_y", "Compressive resistance, buckling about y.", "kN", "C_ry"),
            Output("moment_resistance_x", "Moment resistance about x, laterally supported.", "kN*m", "M_rx"),
            Output("lateral_moment_resistance", "Moment resistance with lateral buckling.", "kN*m", "M_rL"),
            Output("moment_resistance_y", "Moment resistance about y.", "kN*m", "M_ry"),
            Output("slenderness_x", "Slenderness parameter about x.", "1", "λ_x", intermediate=True),
            Output("slenderness_y", "Slenderness parameter about y.", "1", "λ_y", intermediate=True),
            Output("elastic_moment", "Critical elastic moment.", "kN*m", "M_u", intermediate=True),
            Output("amplification_x", "Amplification about x.", "1", "U_1x", intermediate=True),
            Output("amplification_y", "Amplification about y.", "1", "U_1y", intermediate=True),
        ),
        formulas=(
            "C_r = φ·A·F_y·(1 + λ^(2·n))^(−1/n), λ = (KL/r)·√[F_y/(π²·E)]",
            "M_p = Z·F_y, M_rx = φ·M_p",
            "M_u > 0.67·M_p: M_rL = 1.15·φ·M_p·(1 − 0.28·M_p/M_u) ≤ φ·M_p",
            "M_u ≤ 0.67·M_p: M_rL = φ·M_u",
            "M_u = (ω_2·π/L)·√[E·I_y·G·J + (π·E/L)²·I_y·C_w]",
            "U_1 = ω_1/(1 − C_f/C_e), C_e = π²·E·I/(KL)²",
            "C_f/C_r + U_1x·M_fx/M_rx + U_1y·M_fy/M_ry ≤ 1",
        ),
        assumptions=(
            "φ = 0.9, E = 200 000 MPa, G = E/2.6.",
            "The member is part of a braced frame. In the section and lateral checks U_1 is at least 1.",
            "The interaction of 13.8.3 is used for all classes. CSA S16 allows lower moment terms for class 1 and 2 I-shapes in "
            "13.8.2, so the result here is on the safe side for them.",
            "The member and lateral checks use the smaller of C_rx and C_ry.",
        ),
        limitations=(
            "The class of the section is an input through the modulus. Class 4 is not covered.",
            "Rolled sections thicker than 25.4 mm that are not W-shapes have other curves.",
            "Tension, shear, holes and frames with sway are not covered.",
        ),
        sources=(CSA_S16, CSI, SSRC),
        related=("mechanical/G-4005", "mechanical/G-4603", "mechanical/G-4605", "mechanical/G-3104"),
        formula=_formula,
    )
)
