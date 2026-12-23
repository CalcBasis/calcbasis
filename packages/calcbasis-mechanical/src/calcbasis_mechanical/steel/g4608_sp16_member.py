"""mechanical/G-4608 — SP 16.13330 (Russia): rolled I-section in tension, compression or bending."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4608"
E = 2.06e5
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
# α, β, slenderness below which φ = 1, slenderness above which φ ≤ 7.6/λ² (7.1.3, table 7)
CURVES = {"a": (0.03, 0.06, 0.4, 3.8), "b": (0.04, 0.09, 0.4, 4.4), "c": (0.04, 0.14, 0.4, 5.8)}
# ψ = p + q·α up to α = 40, r + s·α − t·α² above (table Zh.1)
FREE = {
    "point_compression_flange": ((1.75, 0.09), (3.3, 0.053, 4.5e-5)),
    "point_tension_flange": ((5.05, 0.09), (6.6, 0.053, 4.5e-5)),
    "uniform_compression_flange": ((1.60, 0.08), (3.15, 0.04, 2.7e-5)),
    "uniform_tension_flange": ((3.80, 0.08), (5.35, 0.04, 2.7e-5)),
}
SUPPORTED = ((2.25, 0.07), (3.6, 0.04, 3.5e-5))
ONE_MIDDLE = {
    "mid_point_at_middle": 1.75,
    "mid_point_at_quarter_compression_flange": 1.14,
    "mid_point_at_quarter_tension_flange": 1.60,
    "mid_uniform_compression_flange": 1.14,
    "mid_uniform_tension_flange": 1.30,
}
LOADS = (*FREE, *ONE_MIDDLE, "two_or_more_supports")

SP16 = Source(
    title="СП 16.13330.2016, Стальные конструкции (Steel structures, updated edition of SNiP II-23-81*)",
    publisher="Ministry of Construction of the Russian Federation, copy of irtechnologies.ru",
    url="https://www.irtechnologies.ru/assets/sp-16.13330.2016.pdf",
    license_status="method_cited",
    section="7.1.1, 7.1.3 with table 7, 8.4.1, 9.1.1 (106)",
    note="Read as extracted text on 2026-12-22. Annex Zh was not in the readable part.",
)
SNIP = Source(
    title="СНиП II-23-81*, Appendix 7, tables 77 and 78",
    publisher="copy of npmaap.ru",
    url="https://www.npmaap.ru/catfile/svactsn/sp1613330-2.html",
    license_status="method_cited",
    note="ψ for every load case and the step from φ_1 to φ_b. The same rules are in annex Zh of SP 16.13330.",
)
INNOQUEST = Source(
    title="Калькулятор балки на изгиб, section on formulas and codes",
    publisher="innoquest.ru",
    url="https://innoquest.ru/kalkulyator-balki-na-izgib",
    license_status="method_cited",
    note="φ_1 and α written out as text, by annex Zh of SP 16.13330.",
)
HUB = Source(
    title="Калькулятор стальной колонны по СП 16.13330",
    publisher="hubproekt.ru",
    url="https://hubproekt.ru/tools/steel-column",
    license_status="method_cited",
    note="Formulas (8) and (9) and a worked column 30K1: φ_x = 0.885 and φ_y = 0.612.",
)


def buckling_factor(slenderness: float, curve: str) -> float:
    """φ of 7.1.3 for a conditional slenderness."""
    a, b, start, end = CURVES[curve]
    if slenderness < start:
        return 1.0
    square = slenderness**2
    delta = 9.87 * (1.0 - a + b * slenderness) + square
    phi = 0.5 * (delta - math.sqrt(delta**2 - 39.48 * square)) / square
    return min(1.0, phi, 7.6 / square) if slenderness > end else min(1.0, phi)


def shape_factor(load: str, alpha: float) -> float:
    """ψ of table Zh.1."""
    low, high = FREE.get(load, SUPPORTED)
    base = low[0] + low[1] * alpha if alpha <= 40.0 else high[0] + high[1] * alpha - high[2] * alpha**2
    return ONE_MIDDLE.get(load, 1.0) * base


def _formula(v, ctx):
    area, ix, iy, wx = v["area"], v["major_inertia"], v["minor_inertia"], v["major_modulus"]
    strength = v["design_resistance"] * v["service_factor"]
    n, m = v["axial_force"] * 1e3, v["major_moment"] * 1e6
    if n > 0.0 and m > 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: compression together with bending needs the tables of section 9.2, which are not included.",
            hint="Check the two actions with another code, or leave one of them out.",
        )
    net = v["net_area"] if v["net_area"] is not None else area
    if net > area:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the net area is larger than the gross area.", hint="Check both areas."
        )
    root = math.sqrt(v["design_resistance"] / E)
    lam_x = v["major_effective_length"] / math.sqrt(ix / area) * root
    lam_y = v["minor_effective_length"] / math.sqrt(iy / area) * root
    phi_x, phi_y = buckling_factor(lam_x, v["major_curve"]), buckling_factor(lam_y, v["minor_curve"])

    h, lef = v["flange_distance"], v["lateral_effective_length"]
    alpha = 1.54 * v["torsion_constant"] / iy * (lef / h) ** 2
    if not 0.1 <= alpha <= 400.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: α = {alpha:.3g} is outside 0.1 to 400, the range of the table for ψ.",
            hint="Check the length between lateral supports, I_t and I_y.",
        )
    psi = shape_factor(v["load_case"], alpha)
    phi_1 = psi * iy / ix * (h / lef) ** 2 * E / v["design_resistance"]
    phi_b = phi_1 if phi_1 <= 0.85 else min(1.0, 0.68 + 0.21 * phi_1)

    capacity = min(phi_x, phi_y) * area * strength
    bending = phi_b * wx * strength
    section = abs(n) / (net * strength) + m / (wx * strength)
    use = max(section, max(n, 0.0) / capacity, m / bending)
    if use > 1.0:
        ctx.warn("strength_exceeded", f"The largest utilisation is {use:.2f}. The member is not strong enough.")
    return {
        "utilisation": use,
        "section_utilisation": section,
        "compression_capacity": capacity / 1e3,
        "tension_capacity": net * strength / 1e3,
        "section_moment": wx * strength / 1e6,
        "lateral_moment": bending / 1e6,
        "buckling_factor_x": phi_x,
        "buckling_factor_y": phi_y,
        "lateral_factor": phi_b,
        "slenderness_x": lam_x,
        "slenderness_y": lam_y,
        "torsion_parameter": alpha,
        "load_factor": psi,
        "elastic_factor": phi_1,
    }


def _mm(name, text, symbol):
    return Param(name, text, unit="mm", symbol=symbol, **_POS)


def _curve(name, text, symbol, default):
    return Param(
        name,
        text,
        kind="choice",
        choices=tuple(CURVES),
        symbol=symbol,
        default=default,
        default_reason="As in the worked column of a rolled I-section in the source.",
    )


register(
    Calculation(
        id=CALC_ID,
        name="Steel I-section member to the Russian code (SP 16.13330)",
        version="1.0.0",
        summary=(
            "Tension, compression with buckling, and bending with lateral torsional buckling of a rolled I-section by the "
            "Russian code SP 16.13330, with the factors φ and φ_b."
        ),
        keywords=(
            "SP 16.13330",
            "SNiP II-23-81",
            "Russian steel code",
            "Russian code buckling factor phi",
            "phi b lateral torsional buckling SNiP",
            "СП 16.13330",
            "коэффициент устойчивости φ колонна",
            "общая устойчивость балки φb",
            "俄罗斯规范 钢结构",
            "SP 16 整体稳定系数 φb",
            "俄标 钢柱 稳定系数",
        ),
        inputs=(
            Param(
                "design_resistance",
                "Design resistance R_y of the steel, for example 240 MPa for C255 up to 20 mm.",
                unit="MPa",
                symbol="R_y",
                hard_min=150.0,
                hard_max=700.0,
            ),
            Param(
                "service_factor",
                "Service factor of table 1 of the code.",
                symbol="γ_c",
                default=1.0,
                default_reason="Members without a special value in table 1.",
                hard_min=0.5,
                hard_max=1.2,
            ),
            Param("area", "Gross area.", unit="mm^2", symbol="A", **_POS),
            Param("net_area", "Net area at holes.", unit="mm^2", symbol="A_n", required=False, **_POS),
            Param("major_inertia", "Second moment of area, major axis.", unit="mm^4", symbol="I_x", **_POS),
            Param("minor_inertia", "Second moment of area, minor axis.", unit="mm^4", symbol="I_y", **_POS),
            Param("torsion_constant", "Torsion constant.", unit="mm^4", symbol="I_t", **_POS),
            Param(
                "major_modulus",
                "Elastic modulus, major axis, at the weakest section.",
                unit="mm^3",
                symbol="W_x",
                **_POS,
            ),
            _mm("flange_distance", "Height of the section, for the lateral buckling formula.", "h"),
            _mm("major_effective_length", "Effective length for buckling about x.", "l_x"),
            _mm("minor_effective_length", "Effective length for buckling about y.", "l_y"),
            _mm("lateral_effective_length", "Distance between lateral supports of the compression flange.", "l_ef"),
            _curve("major_curve", "Section type of table 7 for buckling about x.", "curve_x", "b"),
            _curve("minor_curve", "Section type of table 7 for buckling about y.", "curve_y", "c"),
            Param(
                "load_case",
                "Load and lateral supports of a simply supported beam. point_… and uniform_…: no support inside the span, "
                "load on the flange named. mid_…: one support at midspan. two_or_more_supports: any load.",
                kind="choice",
                choices=LOADS,
                default="uniform_compression_flange",
                default_reason="The smallest ψ for short beams.",
            ),
            Param(
                "axial_force",
                "Design axial force, compression positive.",
                unit="kN",
                symbol="N",
                default=0.0,
                default_reason="No axial force.",
            ),
            Param(
                "major_moment",
                "Largest design moment about x.",
                unit="kN*m",
                symbol="M_x",
                default=0.0,
                default_reason="No moment.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilisation", "Largest utilisation.", "1", "U"),
            Output("section_utilisation", "Strength of the section, elastic.", "1", "U_s"),
            Output("compression_capacity", "Compression capacity with buckling.", "kN", "N_b"),
            Output("tension_capacity", "Tension capacity.", "kN", "N_t"),
            Output("section_moment", "Elastic moment capacity of the section.", "kN*m", "M_s"),
            Output("lateral_moment", "Moment capacity with lateral torsional buckling.", "kN*m", "M_b"),
            Output("buckling_factor_x", "Buckling factor about x.", "1", "φ_x"),
            Output("buckling_factor_y", "Buckling factor about y.", "1", "φ_y"),
            Output("lateral_factor", "Lateral buckling factor.", "1", "φ_b"),
            Output("slenderness_x", "Conditional slenderness about x.", "1", "λ_x", intermediate=True),
            Output("slenderness_y", "Conditional slenderness about y.", "1", "λ_y", intermediate=True),
            Output("torsion_parameter", "Torsion parameter of the beam.", "1", "α", intermediate=True),
            Output("load_factor", "Factor for the load and the supports.", "1", "ψ", intermediate=True),
            Output("elastic_factor", "Lateral buckling factor before the limit.", "1", "φ_1", intermediate=True),
        ),
        formulas=(
            "λ = (l/i)·√(R_y/E)",
            "φ = 0.5·[δ − √(δ² − 39.48·λ²)]/λ²",
            "δ = 9.87·(1 − a + b·λ) + λ²",
            "type a: a = 0.03, b = 0.06; b: 0.04, 0.09; c: 0.04, 0.14",
            "N_b = φ·A·R_y·γ_c, N_t = A_n·R_y·γ_c",
            "α = 1.54·(I_t/I_y)·(l_ef/h)²",
            "φ_1 = ψ·(I_y/I_x)·(h/l_ef)²·E/R_y",
            "φ_b = φ_1 for φ_1 ≤ 0.85, else 0.68 + 0.21·φ_1 ≤ 1",
            "M_b = φ_b·W_x·R_y·γ_c",
            "ψ = 1.60 + 0.08·α (uniform load, compression flange, α ≤ 40)",
        ),
        assumptions=(
            "E = 206 000 MPa.",
            "φ is 1 below a conditional slenderness of 0.4. One copy of the 2016 text gives 0.6 for types a and b; the lower "
            "limit is used because it is on the safe side by up to 1.5 %. φ is at most 7.6/λ² above "
            "3.8, 4.4 and 5.8 for types a, b and c.",
            "Bending strength is elastic, without the plastic reserve that the code allows for some beams.",
        ),
        limitations=(
            "Compression together with bending is refused. The tables for φ_e and c are not included.",
            "Doubly symmetric rolled I-sections in simply supported beams. Welded sections use another α, cantilevers another ψ.",
            "Shear, local buckling and torsional buckling of the column are not covered.",
        ),
        sources=(SP16, SNIP, INNOQUEST, HUB),
        related=("mechanical/G-4606", "mechanical/G-4607", "mechanical/G-3104"),
        formula=_formula,
    )
)
