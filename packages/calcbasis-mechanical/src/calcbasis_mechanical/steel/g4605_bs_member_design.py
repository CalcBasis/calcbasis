"""mechanical/G-4605 — BS 5950-1:2000 (withdrawn): rolled I and H section in compression and bending."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4605"
E = 205000.0
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
# Robertson constants about x and y, flange up to 40 mm and above
ROBERTSON = {"universal_beam": ((2.0, 3.5), (3.5, 5.5)), "universal_column": ((3.5, 5.5), (5.5, 8.0))}
ALPHA_LT = 7.0

BS_5950 = Source(
    title="BS 5950-1:2000, Structural use of steelwork in building (withdrawn, replaced by Eurocode 3)",
    publisher="British Standards Institution",
    license_status="method_cited",
    section="4.2.5, 4.3.6, 4.7, 4.8.3.2, 4.8.3.3.1, Annex B.2, Annex C",
    note="The standard itself was not read. The rules come from the publications listed below, which quote its clauses.",
)
BLUE_BOOK = Source(
    title="Steel for Life Blue Book, explanatory notes to BS 5950: compression, bending, axial load and bending",
    publisher="Steel for Life and Steel Construction Institute",
    url="https://www.steelforlifebluebook.co.uk/explanatory-notes/bs5950/compression-tables/",
    license_status="method_cited",
    note="Read on 2026-12-22 for the Robertson constants, M_c with its limits of 1.2 and 1.5 p_y·Z, and M_b.",
)
CAPRANI = Source(
    title="Structural Mechanics: Column Behaviour, lecture notes",
    publisher="C. Caprani",
    url="http://www.colincaprani.com/files/notes/Column%20Notes.pdf",
    license_status="method_cited",
    note="Perry formula, λ_0 and η, with three worked columns.",
)
SCIA = Source(
    title="BS 5950-1:2000 steel code check, theoretical background",
    publisher="SCIA",
    url="https://help.scia.net/19.1/en/cads/attachments/bs5950-1-2000_steel_code_check_theory_enu.pdf",
    license_status="method_cited",
    note="λ_LT, v, u = 0.9 and the simplified checks of 4.8.3.2 and 4.8.3.3.1.",
)
HK = Source(
    title="Code of Practice for the Structural Use of Steel 2011",
    publisher="Buildings Department, Hong Kong",
    license_status="method_cited",
    section="Appendix 8.1, (A8.1) to (A8.11)",
    note="Uses the same bending strength formula, with α_LT = 7.0 and λ_L0. It gives the p_b values printed for BS 5950 "
    "in a public set of design notes: 226 at λ_LT = 55, 213 at 60 and 215.6 at 59 (p_y = 275), 138.24 at 91.38 (p_y = 265).",
)


def perry(py: float, slenderness: float, alpha: float, plateau: float) -> tuple[float, float]:
    """Strength and Perry factor for a slenderness; plateau is 0.2 for struts and 0.4 for bending."""
    limit = plateau * math.pi * math.sqrt(E / py)
    if slenderness <= limit:
        return py, 0.0
    eta = alpha * (slenderness - limit) / 1000.0
    pe = math.pi**2 * E / slenderness**2
    phi = (py + (eta + 1.0) * pe) / 2.0
    return pe * py / (phi + math.sqrt(phi**2 - pe * py)), eta


def strut_strength(py: float, slenderness: float, kind: str, axis: int, flange: float) -> float:
    """p_c; between 40 and 50 mm of flange the mean of both curves."""
    thin, thick = (perry(py, slenderness, ROBERTSON[kind][i][axis], 0.2)[0] for i in (0, 1))
    if flange <= 40.0:
        return thin
    return thick if flange > 50.0 else 0.5 * (thin + thick)


def _formula(v, ctx):
    py, area = v["design_strength"], v["area"]
    zx, zy, sx, sy = (
        v[k] for k in ("elastic_modulus_x", "elastic_modulus_y", "plastic_modulus_x", "plastic_modulus_y")
    )
    if sx < zx or sy < zy:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a plastic modulus is smaller than the elastic modulus of the same axis.",
            hint="Check S_x against Z_x and S_y against Z_y.",
        )
    fc, mx, my = v["axial_compression"] * 1e3, v["major_moment"] * 1e6, v["minor_moment"] * 1e6
    lam_x = v["major_effective_length"] / v["major_gyration_radius"]
    lam_y = v["minor_effective_length"] / v["minor_gyration_radius"]
    lam = v["lateral_effective_length"] / v["minor_gyration_radius"]
    pcx = strut_strength(py, lam_x, v["section_type"], 0, v["flange_thickness"])
    pcy = strut_strength(py, lam_y, v["section_type"], 1, v["flange_thickness"])
    semi = v["section_class"] == "semi_compact"
    modulus_x, modulus_y = (zx, zy) if semi else (sx, sy)
    cap = 1.2 if v["support"] == "simple" else 1.5
    mcx, mcy = py * min(modulus_x, cap * zx), py * min(modulus_y, cap * zy)
    beta = modulus_x / sx
    factor = (1.0 + 0.05 * (lam / v["torsional_index"]) ** 2) ** -0.25
    lam_lt = v["buckling_parameter"] * factor * lam * math.sqrt(beta)
    pb, eta = perry(py, lam_lt, ALPHA_LT, 0.4)
    mb = min(pb * modulus_x, mcx)

    pc = min(pcx, pcy)
    section = fc / (area * py) + mx / mcx + my / mcy
    minor = v["minor_factor"] * my / (py * zy)
    in_plane = fc / (area * pc) + v["major_factor"] * mx / (py * zx) + minor
    lateral = fc / (area * pcy) + v["lateral_factor"] * mx / mb + minor
    checks = [section, lateral] + ([in_plane] if fc > 0.0 else [])
    use = max(checks)
    if use > 1.0:
        ctx.warn("strength_exceeded", f"The largest utilisation is {use:.2f}. The member is not strong enough.")
    if max(lam_x, lam_y) > 180.0 and fc > 0.0:
        ctx.warn(
            "slender_member", "The slenderness is above 180. Such a member is unusual under permanent compression."
        )
    return {
        "utilisation": use,
        "section_utilisation": section,
        "in_plane_utilisation": in_plane,
        "lateral_utilisation": lateral,
        "compression_resistance_x": area * pcx / 1e3,
        "compression_resistance_y": area * pcy / 1e3,
        "moment_capacity_x": mcx / 1e6,
        "moment_capacity_y": mcy / 1e6,
        "buckling_resistance_moment": mb / 1e6,
        "compressive_strength_x": pcx,
        "compressive_strength_y": pcy,
        "bending_strength": pb,
        "slenderness_x": lam_x,
        "slenderness_y": lam_y,
        "equivalent_slenderness": lam_lt,
        "slenderness_factor": factor,
        "perry_factor": eta,
    }


def _mm(name, text, symbol):
    return Param(name, text, unit="mm", symbol=symbol, **_POS)


def _modulus(name, text, symbol):
    return Param(name, text, unit="mm^3", symbol=symbol, **_POS)


def _factor(name, text, symbol):
    return Param(
        name,
        text,
        symbol=symbol,
        default=1.0,
        default_reason="Uniform moment, on the safe side.",
        hard_min=0.4,
        hard_max=1.0,
    )


ZERO = {"default": 0.0, "default_reason": "No such action.", "hard_min": 0.0}

register(
    Calculation(
        id=CALC_ID,
        name="Steel UB or UC member in compression and bending to BS 5950-1:2000",
        version="1.0.0",
        summary=(
            "Compression resistance, moment capacity and lateral torsional buckling resistance of a rolled I or H section "
            "by the withdrawn British standard BS 5950-1:2000, with the simplified checks for combined compression and bending."
        ),
        keywords=(
            "BS 5950",
            "BS 5950-1:2000 member design",
            "old British steel code",
            "equivalent slenderness lambda LT u v",
            "bending strength pb BS 5950",
            "compressive strength pc Robertson constant strut curve",
            "BS 5950 beam column check",
            "英国旧规范 钢结构",
            "BS 5950 等效长细比 λLT",
            "英标 压弯构件 Perry 曲线",
        ),
        inputs=(
            Param(
                "section_type",
                "Rolled section. It sets the strut curves.",
                kind="choice",
                choices=tuple(ROBERTSON),
            ),
            Param("design_strength", "Design strength.", unit="MPa", symbol="p_y", hard_min=200.0, hard_max=700.0),
            _mm("flange_thickness", "Flange thickness.", "T"),
            Param("area", "Gross area.", unit="mm^2", symbol="A_g", **_POS),
            _modulus("elastic_modulus_x", "Elastic modulus, major axis.", "Z_x"),
            _modulus("elastic_modulus_y", "Elastic modulus, minor axis.", "Z_y"),
            _modulus("plastic_modulus_x", "Plastic modulus, major axis.", "S_x"),
            _modulus("plastic_modulus_y", "Plastic modulus, minor axis.", "S_y"),
            _mm("major_gyration_radius", "Radius of gyration, major axis.", "r_x"),
            _mm("minor_gyration_radius", "Radius of gyration, minor axis.", "r_y"),
            Param(
                "torsional_index", "Torsional index from the section table.", symbol="x", hard_min=3.0, hard_max=100.0
            ),
            Param(
                "buckling_parameter",
                "Buckling parameter from the section table.",
                symbol="u",
                default=0.9,
                default_reason="Safe value for rolled I and H sections.",
                hard_min=0.5,
                hard_max=1.0,
            ),
            _mm("major_effective_length", "Effective length for buckling about x.", "L_Ex"),
            _mm("minor_effective_length", "Effective length for buckling about y.", "L_Ey"),
            _mm("lateral_effective_length", "Effective length for lateral torsional buckling.", "L_E"),
            Param(
                "section_class",
                "Class of the section under the actions. semi_compact uses elastic moduli.",
                kind="choice",
                choices=("plastic_or_compact", "semi_compact"),
            ),
            Param(
                "support",
                "simple: simply supported beam or cantilever, M_c ≤ 1.2·p_y·Z. other: M_c ≤ 1.5·p_y·Z.",
                kind="choice",
                choices=("simple", "other"),
                default="simple",
                default_reason="The smaller limit.",
            ),
            Param("axial_compression", "Factored axial compression.", unit="kN", symbol="F_c", **ZERO),
            Param("major_moment", "Largest factored moment about x.", unit="kN*m", symbol="M_x", **ZERO),
            Param("minor_moment", "Largest factored moment about y.", unit="kN*m", symbol="M_y", **ZERO),
            _factor("major_factor", "Equivalent uniform moment factor for M_x in the in-plane check.", "m_x"),
            _factor("minor_factor", "Equivalent uniform moment factor for M_y.", "m_y"),
            _factor("lateral_factor", "Equivalent uniform moment factor for lateral torsional buckling.", "m_LT"),
        ),
        outputs=(
            Output("utilisation", "Largest utilisation.", "1", "U"),
            Output("section_utilisation", "Cross-section check, 4.8.3.2.", "1", "U_s"),
            Output("in_plane_utilisation", "First buckling check, 4.8.3.3.1.", "1", "U_1"),
            Output("lateral_utilisation", "Second buckling check, with M_b.", "1", "U_2"),
            Output("compression_resistance_x", "Compression resistance, buckling about x.", "kN", "P_cx"),
            Output("compression_resistance_y", "Compression resistance, buckling about y.", "kN", "P_cy"),
            Output("moment_capacity_x", "Moment capacity about x.", "kN*m", "M_cx"),
            Output("moment_capacity_y", "Moment capacity about y.", "kN*m", "M_cy"),
            Output("buckling_resistance_moment", "Buckling resistance moment.", "kN*m", "M_b"),
            Output("compressive_strength_x", "Compressive strength about x.", "MPa", "p_cx", intermediate=True),
            Output("compressive_strength_y", "Compressive strength about y.", "MPa", "p_cy", intermediate=True),
            Output("bending_strength", "Bending strength.", "MPa", "p_b", intermediate=True),
            Output("slenderness_x", "Slenderness about x.", "1", "λ_x", intermediate=True),
            Output("slenderness_y", "Slenderness about y.", "1", "λ_y", intermediate=True),
            Output("equivalent_slenderness", "Equivalent slenderness.", "1", "λ_LT", intermediate=True),
            Output("slenderness_factor", "Slenderness factor.", "1", "v", intermediate=True),
            Output("perry_factor", "Perry factor in bending.", "1", "η_LT", intermediate=True),
        ),
        formulas=(
            "p = p_E·p_y/[φ + √(φ² − p_E·p_y)]",
            "φ = [p_y + (η + 1)·p_E]/2, p_E = π²·E/λ²",
            "p_c: η = a·(λ − λ_0)/1000 ≥ 0, λ_0 = 0.2·√(π²·E/p_y)",
            "p_b: η_LT = 7·(λ_LT − λ_L0)/1000 ≥ 0, λ_L0 = 0.4·√(π²·E/p_y)",
            "λ_LT = u·v·λ·√β_W, v = [1 + 0.05·(λ/x)²]^(−0.25), λ = L_E/r_y",
            "P_c = A_g·p_c, M_b = p_b·S_x ≤ M_cx",
            "M_c = p_y·S ≤ 1.2·p_y·Z (simple) or 1.5·p_y·Z",
            "F_c/(A_g·p_y) + M_x/M_cx + M_y/M_cy ≤ 1",
            "F_c/P_c + m_x·M_x/(p_y·Z_x) + m_y·M_y/(p_y·Z_y) ≤ 1",
            "F_c/P_cy + m_LT·M_x/M_b + m_y·M_y/(p_y·Z_y) ≤ 1",
        ),
        assumptions=(
            "E = 205 000 MPa.",
            "Strut curves for x and y: a and b for universal beams, b and c for universal columns, one curve lower for flanges "
            "above 50 mm. Between 40 and 50 mm the mean of both is used.",
            "A semi-compact section uses β_W = Z_x/S_x and Z in place of S, without the effective plastic modulus.",
            "Without axial force only the section check and the lateral buckling check count.",
        ),
        limitations=(
            "The standard is withdrawn. Use it to check existing structures, not for new design in the UK.",
            "The class of the section is an input. Slender sections are not covered.",
            "The shear force must not be above 60 % of the shear capacity.",
            "Tension, web bearing and the more exact interaction method are not covered.",
        ),
        sources=(BS_5950, BLUE_BOOK, CAPRANI, SCIA, HK),
        related=("mechanical/G-4609", "mechanical/G-4606", "mechanical/G-4603"),
        formula=_formula,
    )
)
