"""mechanical/G-4603 — AS 4100: member in compression and bending, with α_m, α_s and α_c."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4603"
E, G, PHI = 2.0e5, 8.0e4, 0.9
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AS_4100 = Source(
    title="AS 4100, Steel structures",
    publisher="Standards Australia",
    license_status="method_cited",
    section="5.2, 5.6.1.1, 6.2, 6.3.3, 8.3.2 to 8.3.4, 8.4.2.2, 8.4.4.1, 8.4.5.1",
    note="The standard itself was not read. The rules come from the publications listed below, which quote its clauses.",
)
ASI = Source(
    title="Steel Structures: sample worked problems to AS 4100",
    publisher="Australian Steel Institute",
    url="https://www.steel.org.au/getattachment/a604184d-0d35-4055-9acd-612dcf0c80b5/Steel-Structures-Sample-Worked-problems-to-AS-4100.pdf",
    license_status="method_cited",
    note="Read as extracted text on 2026-12-22. Examples 2, 3, 4, 5 and 7 are used as verification cases.",
)
DCT = Source(
    title="Design capacity tables for structural steel, open sections, 8.3 Combined bending and axial compression",
    publisher="Australian Steel Institute",
    url="https://www.steel.org.au/getattachment/8dc0d59e-e065-4291-8d7b-399af62e173a/Combined-bending-and-axial-compression-open-sections_bk122.pdf",
    license_status="method_cited",
    note="Read as extracted text on 2026-12-22 for the section and member checks under compression and bending.",
)
TRAHAIR = Source(
    title="Steel cantilever strength by inelastic lateral buckling, Research Report R912",
    publisher="University of Sydney, 2010",
    url="https://www.steel.org.au/getattachment/dd221c79-582e-4228-ae08-73b1885748e7/Steel-cantilever-strength-by-inelastic-lateral-buckling_RR912.pdf",
    license_status="method_cited",
    note="Equations 13 and 14 for α_s. The extracted text is damaged, so the form was confirmed with the two values that the "
    "worked problems print, 0.523 and 0.210.",
)
SKYCIV = Source(
    title="Guide to AS 4100 Steel Design",
    publisher="SkyCiv",
    url="https://skyciv.com/docs/tech-notes/other/guide-to-as-4100-steel-design/",
    license_status="method_cited",
    note="Formulas for α_c, ξ, η and α_a. They give the printed 0.761 and 0.696 of the worked problems.",
)


def alpha_c(modified: float, alpha_b: float) -> float:
    """Member slenderness reduction factor, 6.3.3."""
    alpha_a = 2100.0 * (modified - 13.5) / (modified**2 - 15.3 * modified + 2050.0)
    lam = modified + alpha_a * alpha_b
    if lam <= 13.5:
        return 1.0
    eta, x = 0.00326 * (lam - 13.5), (lam / 90.0) ** 2
    xi = (x + 1.0 + eta) / (2.0 * x)
    return xi * (1.0 - math.sqrt(1.0 - (90.0 / (xi * lam)) ** 2))


def alpha_s(section_moment: float, buckling_moment: float) -> float:
    """Slenderness reduction factor, 5.6.1.1."""
    r = section_moment / buckling_moment
    return min(1.0, 0.6 * (math.sqrt(r * r + 3.0) - r))


def _biaxial(nx, ny, sx, bx, sy):
    """Load level at which (M_x/M_cx)^1.4 + (M_y/M_iy)^1.4 = 1, all actions growing together."""

    def value(u):
        cx = max((sx / u) / (1.0 - nx / u), (bx / u) / (1.0 - ny / u))
        return cx**1.4 + ((sy / u) / (1.0 - ny / u)) ** 1.4

    low, high = max(nx, ny), max(nx, ny) + sx + bx + sy
    for _ in range(200):
        mid = 0.5 * (low + high)
        if mid in (low, high):
            break
        low, high = (mid, high) if value(mid) > 1.0 else (low, mid)
    return high


def _formula(v, ctx):
    fy, area, kf = v["yield_strength"], v["area"], v["form_factor"]
    n_star, mx, my = v["axial_compression"] * 1e3, v["major_moment"] * 1e6, v["minor_moment"] * 1e6
    zey = v["minor_effective_modulus"]
    if my > 0.0 and zey is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a moment about the minor axis needs minor_effective_modulus.",
            hint="Give the effective section modulus Z_ey.",
        )
    ns = kf * area * fy
    root = math.sqrt(kf * fy / 250.0)
    slender_x = v["major_effective_length"] / v["major_gyration_radius"] * root
    slender_y = v["minor_effective_length"] / v["minor_gyration_radius"] * root
    ac_x, ac_y = (alpha_c(s, v["section_constant"]) for s in (slender_x, slender_y))
    ms = v["major_effective_modulus"] * fy
    le = v["lateral_effective_length"]
    iy = area * v["minor_gyration_radius"] ** 2
    euler = math.pi**2 * E * iy / le**2
    mo = math.sqrt(euler * (G * v["torsion_constant"] + math.pi**2 * E * v["warping_constant"] / le**2))
    a_s = alpha_s(ms, mo)
    mb = min(1.0, v["moment_modification"] * a_s) * ms

    n = n_star / (PHI * ns)
    nx, ny = n / ac_x, n / ac_y
    sx, bx = mx / (PHI * ms), mx / (PHI * mb)
    sy = my / (PHI * zey * fy) if my > 0.0 else 0.0
    compact = v["compact"] == "yes"
    if compact and kf < 1.0:
        ctx.warn("form_factor_below_one", "k_f is below 1, so the section is not treated as compact in 8.3.2.")
        compact = False
    major = max(sx, n + sx / 1.18) if compact else n + sx
    section = n + sx + sy if sy > 0.0 else max(n, major)
    if sx > 0.0 and sy > 0.0:
        member = _biaxial(nx, ny, sx, bx, sy)
    else:
        member = max(nx + sx, ny + bx, ny + sy)
    use = max(section, member)
    if use > 1.0:
        ctx.warn("strength_exceeded", f"The largest utilisation is {use:.2f}. The member is not strong enough.")
    left = max(0.0, 1.0 - n)
    out = {
        "utilisation": use,
        "section_utilisation": section,
        "member_utilisation": member,
        "section_compression": PHI * ns / 1e3,
        "member_compression_x": PHI * ac_x * ns / 1e3,
        "member_compression_y": PHI * ac_y * ns / 1e3,
        "section_moment_x": PHI * ms / 1e6,
        "member_moment_x": PHI * mb / 1e6,
        "reduced_section_moment_x": PHI * ms * (min(1.0, 1.18 * left) if compact else left) / 1e6,
        "in_plane_moment_x": PHI * ms * max(0.0, 1.0 - nx) / 1e6,
        "out_of_plane_moment_x": PHI * mb * max(0.0, 1.0 - ny) / 1e6,
        "slenderness_x": slender_x,
        "slenderness_y": slender_y,
        "reduction_x": ac_x,
        "reduction_y": ac_y,
        "buckling_moment": mo / 1e6,
        "reduction_bending": a_s,
    }
    if zey is not None:
        out["section_moment_y"] = PHI * zey * fy / 1e6
    return out


def _length(name, text, symbol):
    return Param(name, text, unit="mm", symbol=symbol, **_POS)


ZERO = {"default": 0.0, "default_reason": "No such action.", "hard_min": 0.0}

register(
    Calculation(
        id=CALC_ID,
        name="Steel member in compression and bending to the Australian standard (AS 4100)",
        version="1.0.0",
        summary=(
            "Section and member capacities of a doubly symmetric steel member by AS 4100, with the factors α_m, α_s and "
            "α_c, and the check under compression with bending about one or both axes."
        ),
        keywords=(
            "AS 4100",
            "Australian standard steel member",
            "AS 4100 alpha s alpha c alpha m",
            "slenderness reduction factor AS 4100",
            "member moment capacity Mb UB beam",
            "AS 4100 column capacity Nc",
            "AS 4100 combined actions",
            "澳洲规范 钢结构",
            "澳标 AS 4100 构件承载力",
            "AS 4100 压弯构件",
        ),
        inputs=(
            Param("yield_strength", "Yield stress.", unit="MPa", symbol="f_y", hard_min=200.0, hard_max=690.0),
            Param("area", "Area of the section, without holes.", unit="mm^2", symbol="A_n", **_POS),
            Param(
                "form_factor",
                "Form factor of the section in compression, from a section table.",
                symbol="k_f",
                default=1.0,
                default_reason="Fully effective section, as most hot-rolled UC sections.",
                hard_min=0.1,
                hard_max=1.0,
            ),
            Param(
                "major_effective_modulus",
                "Effective section modulus, major axis. A compact section takes the smaller of S_x and 1.5·Z_x.",
                unit="mm^3",
                symbol="Z_ex",
                **_POS,
            ),
            Param(
                "minor_effective_modulus",
                "Effective section modulus, minor axis, needed for a moment about y.",
                unit="mm^3",
                symbol="Z_ey",
                required=False,
                **_POS,
            ),
            _length("major_gyration_radius", "Radius of gyration, major axis.", "r_x"),
            _length("minor_gyration_radius", "Radius of gyration, minor axis.", "r_y"),
            Param("torsion_constant", "Torsion constant.", unit="mm^4", symbol="J", **_POS),
            Param("warping_constant", "Warping constant.", unit="mm^6", symbol="I_w", hard_min=0.0),
            _length("major_effective_length", "Effective length for buckling about x.", "l_ex"),
            _length("minor_effective_length", "Effective length for buckling about y.", "l_ey"),
            _length("lateral_effective_length", "Effective length for lateral buckling, k_t·k_l·k_r·l.", "l_e"),
            Param(
                "section_constant",
                "Member section constant for the residual stresses, −1 to 1. 0 for hot-rolled UB and UC with flanges up to 40 mm.",
                symbol="α_b",
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param(
                "moment_modification",
                "Moment modification factor for the shape of the moment diagram.",
                symbol="α_m",
                default=1.0,
                default_reason="Uniform moment, the least favourable.",
                hard_min=0.25,
                hard_max=3.5,
            ),
            Param(
                "compact",
                "Doubly symmetric compact I-section. This allows the higher section capacity under N* and M_x*.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="The general rule, on the safe side.",
            ),
            Param("axial_compression", "Design axial compression.", unit="kN", symbol="N*", **ZERO),
            Param("major_moment", "Largest design moment about x.", unit="kN*m", symbol="M_x*", **ZERO),
            Param("minor_moment", "Largest design moment about y.", unit="kN*m", symbol="M_y*", **ZERO),
        ),
        outputs=(
            Output("utilisation", "Largest utilisation of section and member.", "1", "U"),
            Output("section_utilisation", "Utilisation of the section.", "1", "U_s"),
            Output("member_utilisation", "Utilisation of the member, with buckling.", "1", "U_m"),
            Output("section_compression", "Design section capacity in compression.", "kN", "φN_s"),
            Output("member_compression_x", "Design member capacity, buckling about x.", "kN", "φN_cx"),
            Output("member_compression_y", "Design member capacity, buckling about y.", "kN", "φN_cy"),
            Output("section_moment_x", "Design section moment capacity about x.", "kN*m", "φM_sx"),
            Output("member_moment_x", "Design member moment capacity with lateral buckling.", "kN*m", "φM_bx"),
            Output("section_moment_y", "Design section moment capacity about y.", "kN*m", "φM_sy"),
            Output("reduced_section_moment_x", "Section moment capacity left beside N*.", "kN*m", "φM_rx"),
            Output("in_plane_moment_x", "In-plane member moment capacity beside N*.", "kN*m", "φM_ix"),
            Output("out_of_plane_moment_x", "Out-of-plane member moment capacity beside N*.", "kN*m", "φM_ox"),
            Output("slenderness_x", "Modified slenderness about x.", "1", "λ_nx", intermediate=True),
            Output("slenderness_y", "Modified slenderness about y.", "1", "λ_ny", intermediate=True),
            Output("reduction_x", "Slenderness reduction factor about x.", "1", "α_cx", intermediate=True),
            Output("reduction_y", "Slenderness reduction factor about y.", "1", "α_cy", intermediate=True),
            Output("buckling_moment", "Reference buckling moment.", "kN*m", "M_o", intermediate=True),
            Output("reduction_bending", "Slenderness reduction factor in bending.", "1", "α_s", intermediate=True),
        ),
        formulas=(
            "N_s = k_f·A_n·f_y, N_c = α_c·N_s",
            "λ_n = (l_e/r)·√(k_f·f_y/250), λ = λ_n + α_a·α_b",
            "α_a = 2100·(λ_n − 13.5)/(λ_n² − 15.3·λ_n + 2050)",
            "α_c = ξ·{1 − √[1 − (90/(ξ·λ))²]}",
            "ξ = [(λ/90)² + 1 + η]/[2·(λ/90)²], η = 0.00326·(λ − 13.5) ≥ 0",
            "M_s = Z_e·f_y, M_b = α_m·α_s·M_s ≤ M_s",
            "α_s = 0.6·{√[(M_s/M_o)² + 3] − M_s/M_o} ≤ 1",
            "M_o = √{(π²·E·I_y/l_e²)·[G·J + π²·E·I_w/l_e²]}",
            "M_rx = M_sx·(1 − N*/φN_s), compact: 1.18·M_sx·(1 − N*/φN_s) ≤ M_sx",
            "M_ix = M_sx·(1 − N*/φN_cx), M_ox = M_bx·(1 − N*/φN_cy)",
            "N*/φN_s + M_x*/φM_sx + M_y*/φM_sy ≤ 1",
            "(M_x*/φM_cx)^1.4 + (M_y*/φM_iy)^1.4 ≤ 1, M_cx = min(M_ix, M_ox)",
        ),
        assumptions=(
            "φ = 0.9, E = 200 000 MPa, G = 80 000 MPa.",
            "The moments are the second-order moments.",
            "A utilisation is the factor by which all actions may be divided until the check is just met.",
        ),
        limitations=(
            "Tension, shear, web bearing and holes are not covered.",
            "Doubly symmetric sections only. Angles, tees and channels follow other rules.",
            "The higher in-plane and out-of-plane capacities that depend on the end moment ratio are not used.",
            "k_f, Z_e and α_b are inputs. The slenderness limits behind them are not checked here.",
        ),
        sources=(AS_4100, ASI, DCT, TRAHAIR, SKYCIV),
        related=("mechanical/G-1317", "mechanical/G-4606", "mechanical/G-4609", "mechanical/G-2101"),
        formula=_formula,
    )
)
