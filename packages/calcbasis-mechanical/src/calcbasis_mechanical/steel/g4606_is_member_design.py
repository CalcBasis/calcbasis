"""mechanical/G-4606 — I-section member in axial force, bending and shear, limit state method of IS 800:2007."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1201_i_section_properties import properties

CALC_ID = "mechanical/G-4606"
E, G = 2.0e5, 0.769e5  # MPa, 2.2.4.1
GAMMA_M0, GAMMA_M1 = 1.10, 1.25  # Table 5
IMPERFECTION = {"a": 0.21, "b": 0.34, "c": 0.49, "d": 0.76}  # Table 7
FLANGE = {"rolled": (9.4, 10.5, 15.7), "welded": (8.4, 9.4, 13.6)}  # Table 2, b/tf over ε
PSI = 0.8  # 9.3.2.1, axial tension and moment that can vary independently
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

IS_800 = Source(
    title="IS 800:2007, General construction in steel — Code of practice (third revision)",
    publisher="Bureau of Indian Standards",
    license_status="method_cited",
    section="3.7, 5.4.1, 6.2, 6.3.1, 7.1.2, 8.2, 8.4.1, 9.2, 9.3, Annex E; tables 2, 5, 7, 10, 17",
    note="Read from the page images of the copy on law.resource.org on 2026-12-22. Method cited; text not reproduced. "
    "Amendments were not read.",
)


def reduction(slenderness: float, alpha: float) -> float:
    """χ of 7.1.2.1 and 8.2.2."""
    phi = 0.5 * (1.0 + alpha * (slenderness - 0.2) + slenderness**2)
    return min(1.0, 1.0 / (phi + math.sqrt(phi**2 - slenderness**2)))


def buckling_classes(kind: str, h: float, b: float, tf: float) -> tuple[str, str]:
    """Buckling class about the major and the minor axis, Table 10."""
    if kind == "welded":
        return ("b", "c") if tf <= 40.0 else ("c", "d")
    if h / b > 1.2:
        if tf > 100.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: Table 10 has no class for a rolled section with h/b above 1.2 and a flange over 100 mm. "
                "No result is returned.",
                hint="Check the flange thickness.",
            )
        return ("a", "b") if tf <= 40.0 else ("b", "c")
    return ("b", "c") if tf <= 100.0 else ("d", "d")


def section_class(kind, fy, b, tf, tw, d, ratio, bending):
    """Class 1, 2 or 3 by Table 2; ratio is the mean compressive stress over the design yield stress."""
    eps = math.sqrt(250.0 / fy)
    outstand = (b / 2.0 if kind == "rolled" else (b - tw) / 2.0) / tf
    web = d / tw
    if ratio > 0.0 and not bending:
        limits = (42.0, 42.0, 42.0)
    else:
        r = max(0.0, ratio)
        limits = tuple(max(42.0, x) for x in (84.0 / (1.0 + r), 105.0 / (1.0 + 1.5 * r), 126.0 / (1.0 + 2.0 * r)))
    for number, (flange_limit, web_limit) in enumerate(zip(FLANGE[kind], limits, strict=True), 1):
        if outstand <= flange_limit * eps and web <= web_limit * eps:
            return number
    raise CalcError(
        "out_of_scope",
        f"{CALC_ID}: the section is slender (flange {outstand:.1f}, web {web:.1f} against the semi-compact limits of "
        "Table 2). No result is returned.",
        hint="Use thicker plates, or design the slender part with its effective width.",
    )


def _section(v):
    h, b, tf, tw = v["depth"], v["flange_width"], v["flange_thickness"], v["web_thickness"]
    if 2.0 * tf >= h or tw >= b:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the plates do not form an I-section. No result is returned.",
            hint="depth is the overall depth; check it, the flange width and the thicknesses.",
        )
    return properties(h, b, tf, tw)


def _formula(v, ctx):
    s = _section(v)
    kind, fy = v["section_type"], v["yield_strength"]
    h, b, tf, tw = v["depth"], v["flange_width"], v["flange_thickness"], v["web_thickness"]
    area, d = s["area"], s["web_clear_depth"]
    fd = fy / GAMMA_M0
    axial, mz, my = v["axial_force"] * 1e3, abs(v["major_moment"]) * 1e6, abs(v["minor_moment"]) * 1e6
    shear = abs(v["shear_force"]) * 1e3
    if d / tw > 67.0 * math.sqrt(250.0 / fy):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: d/t_w = {d / tw:.1f} is above 67ε, so the web needs the shear buckling check of 8.4.2. "
            "No result is returned.",
            hint="Use a thicker web.",
        )
    number = section_class(kind, fy, b, tf, tw, d, axial / (area * fd), mz + my > 0.0)

    # Tension, 6.2 and 6.3.1
    squash = area * fd
    tension = squash
    if v["net_area"] is not None:
        if v["ultimate_strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: net_area needs ultimate_strength for the rupture check. No result is returned.",
                hint="Enter the ultimate tensile strength of the steel.",
            )
        if v["net_area"] > area:
            raise CalcError(
                "invalid_input",
                f"{CALC_ID}: the net area is larger than the gross area {area:.0f} mm². No result is returned.",
                hint="Check the net area.",
            )
        tension = min(tension, 0.9 * v["net_area"] * v["ultimate_strength"] / GAMMA_M1)

    # Compression, 7.1.2
    class_z, class_y = buckling_classes(kind, h, b, tf)
    euler = math.pi * math.sqrt(E / fy)
    lam_z = v["major_effective_length"] / s["radius_of_gyration_x"] / euler
    lam_y = v["minor_effective_length"] / s["radius_of_gyration_y"] / euler
    stress_z = reduction(lam_z, IMPERFECTION[class_z]) * fd
    stress_y = reduction(lam_y, IMPERFECTION[class_y]) * fd
    pdz, pdy = area * stress_z, area * stress_y

    # Bending, 8.2.1.2 and 8.2.2
    cap = 1.5 if v["cantilever"] == "yes" else 1.2
    zez, zey, zpz, zpy = (
        s[k] for k in ("elastic_modulus_x", "elastic_modulus_y", "plastic_modulus_x", "plastic_modulus_y")
    )
    beta_zpz, beta_zpy = (zpz, zpy) if number < 3 else (zez, zey)
    mdz, mdy = min(beta_zpz, cap * zez) * fd, min(beta_zpy, cap * zey) * fd
    length = v["lateral_effective_length"]
    pe = math.pi**2 * E * s["moment_of_inertia_y"] / length**2
    critical = v["moment_factor"] * math.sqrt(
        pe * (G * s["torsion_constant"] + math.pi**2 * E * s["warping_constant"] / length**2)
    )
    lam_lt = math.sqrt(min(beta_zpz, 1.2 * zez) * fy / critical)
    chi_lt = 1.0 if lam_lt < 0.4 else reduction(lam_lt, 0.21 if kind == "rolled" else 0.49)
    md_lt = min(mdz, beta_zpz * chi_lt * fd)

    # Shear, 8.4.1, and its effect on the moment strength, 9.2.2
    shear_area = (h if kind == "rolled" else d) * tw
    vd = shear_area * fd / math.sqrt(3.0)
    md_section = mdz
    if shear > 0.6 * vd:
        if number < 3:
            beta = (2.0 * min(1.0, shear / vd) - 1.0) ** 2
            flanges = (zpz - shear_area**2 / (4.0 * tw)) * fd
            md_section = min(zpz * fd - beta * (zpz * fd - flanges), 1.2 * zez * fd, mdz)
        else:
            md_section = min(mdz, zez * fd)
        ctx.warn("high_shear", "The shear is above 0.6 V_d, so the bending strength was reduced by 9.2.2.")

    # Section strength, 9.3.1
    n = abs(axial) / (squash if axial >= 0.0 else tension)
    if number == 3:
        section = n + my / mdy + mz / md_section
    elif n >= 1.0:
        section = n
    else:
        if kind == "rolled":
            mndz = min(1.0, 1.11 * (1.0 - n)) * md_section
            mndy = mdy if n <= 0.2 else min(1.0, 1.56 * (1.0 - n) * (n + 0.6)) * mdy
        else:
            a = min(0.5, (area - 2.0 * b * tf) / area)
            mndz = min(1.0, (1.0 - n) / (1.0 - 0.5 * a)) * md_section
            mndy = mdy if n <= a else (1.0 - ((n - a) / (1.0 - a)) ** 2) * mdy
        section = max(n, (my / mndy) ** max(1.0, 5.0 * n) + (mz / mndz) ** 2)

    # Member strength, 9.3.2
    member_moment = min(md_lt, md_section)
    if axial > 0.0:
        ny, nz = axial / pdy, axial / pdz
        ky = min(1.0 + (lam_y - 0.2) * ny, 1.0 + 0.8 * ny)
        kz = min(1.0 + (lam_z - 0.2) * nz, 1.0 + 0.8 * nz)
        share = 0.1 * ny / (v["lateral_moment_factor"] - 0.25)
        klt = max(1.0 - lam_lt * share, 1.0 - share)
        y, z = v["minor_moment_factor"] * my / mdy, mz / member_moment
        member = max(ny + ky * y + klt * z, nz + 0.6 * ky * y + kz * v["major_moment_factor"] * z)
    else:
        relieved = max(0.0, mz - PSI * -axial * zez / area)
        member = max(relieved / member_moment, -axial / tension)
    use = max(section, member, shear / vd)
    if use > 1.0:
        ctx.warn("strength_exceeded", f"The largest utilization is {use:.2f}; the member is not strong enough.")
    return {
        "utilization": use,
        "section_utilization": section,
        "member_utilization": member,
        "shear_utilization": shear / vd,
        "tension_strength": tension / 1e3,
        "major_compression_strength": pdz / 1e3,
        "minor_compression_strength": pdy / 1e3,
        "major_bending_strength": mdz / 1e6,
        "lateral_buckling_strength": md_lt / 1e6,
        "minor_bending_strength": mdy / 1e6,
        "shear_strength": vd / 1e3,
        "section_class": number,
        "major_compressive_stress": stress_z,
        "minor_compressive_stress": stress_y,
        "critical_moment": critical / 1e6,
        "lateral_slenderness": lam_lt,
        "lateral_bending_stress": chi_lt * fd,
    }


def _mm(name, text, symbol, **extra):
    return Param(name, text, unit="mm", symbol=symbol, **{**_POS, **extra})


def _factor(name, text, symbol):
    return Param(
        name,
        text + " By Table 18, 0.6 + 0.4ψ for end moments M and ψM.",
        symbol=symbol,
        default=1.0,
        default_reason="Uniform moment, the least favourable.",
        hard_min=0.4,
        hard_max=1.0,
    )


ZERO = {"default": 0.0, "default_reason": "No such action."}

register(
    Calculation(
        id=CALC_ID,
        name="Steel I-section member design (IS 800)",
        version="1.0.0",
        summary=(
            "Tension, compression, bending, lateral buckling and shear strength of a doubly symmetric I-section and its "
            "utilization under combined actions, by the limit state method of the Indian standard IS 800:2007 with the "
            "partial factors 1.10 and 1.25."
        ),
        keywords=(
            "IS 800",
            "Indian standard steel design",
            "IS 800 column buckling class",
            "IS 800 laterally unsupported beam",
            "limit state method steel beam column India",
            "ISMB beam capacity",
            "design compressive stress fcd",
            "印度规范 钢结构",
            "IS 800 压弯构件",
            "IS 800 梁 柱 承载力",
        ),
        inputs=(
            Param(
                "section_type",
                "Rolled or welded I-section.",
                kind="choice",
                choices=("rolled", "welded"),
            ),
            _mm("depth", "Overall depth of the section.", "h"),
            _mm("flange_width", "Flange width.", "b_f"),
            _mm("flange_thickness", "Flange thickness.", "t_f"),
            _mm("web_thickness", "Web thickness.", "t_w"),
            Param(
                "yield_strength", "Yield stress of the steel.", unit="MPa", symbol="f_y", hard_min=200.0, hard_max=540.0
            ),
            Param(
                "ultimate_strength",
                "Ultimate tensile strength, needed with net_area.",
                unit="MPa",
                symbol="f_u",
                required=False,
                **_POS,
            ),
            Param(
                "net_area",
                "Net area at bolt holes, for rupture in tension.",
                unit="mm^2",
                symbol="A_n",
                required=False,
                **_POS,
            ),
            _mm("major_effective_length", "Effective length for buckling about the major axis z.", "KL_z"),
            _mm("minor_effective_length", "Effective length for buckling about the minor axis y.", "KL_y"),
            _mm("lateral_effective_length", "Effective length for lateral torsional buckling, 8.3.", "L_LT"),
            Param("axial_force", "Factored axial force, compression positive.", unit="kN", symbol="P", **ZERO),
            Param("major_moment", "Largest factored moment about the major axis.", unit="kN*m", symbol="M_z", **ZERO),
            Param("minor_moment", "Largest factored moment about the minor axis.", unit="kN*m", symbol="M_y", **ZERO),
            Param("shear_force", "Factored shear force in the web.", unit="kN", symbol="V", **ZERO),
            Param(
                "moment_factor",
                "Factor c_1 on the elastic critical moment for the shape of the moment diagram, Annex E.",
                symbol="c_1",
                default=1.0,
                default_reason="Uniform moment, the least favourable.",
                hard_min=1.0,
                hard_max=4.0,
            ),
            _factor("major_moment_factor", "Equivalent uniform moment factor for M_z.", "C_mz"),
            _factor("minor_moment_factor", "Equivalent uniform moment factor for M_y.", "C_my"),
            _factor("lateral_moment_factor", "Equivalent uniform moment factor for lateral buckling.", "C_mLT"),
            Param(
                "cantilever",
                "A cantilever may use 1.5 times the elastic moment, other beams 1.2 times.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="The smaller limit.",
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization of section, member and shear.", "1", "U"),
            Output("section_utilization", "Section strength under axial force and moments, 9.3.1.", "1", "U_s"),
            Output("member_utilization", "Member strength with buckling, 9.3.2.", "1", "U_m"),
            Output("shear_utilization", "Shear force over shear strength.", "1", "U_v"),
            Output("tension_strength", "Design strength in tension.", "kN", "T_d"),
            Output("major_compression_strength", "Compression strength, buckling about z.", "kN", "P_dz"),
            Output("minor_compression_strength", "Compression strength, buckling about y.", "kN", "P_dy"),
            Output("major_bending_strength", "Bending strength about z, laterally supported.", "kN*m", "M_dz"),
            Output("lateral_buckling_strength", "Bending strength with lateral buckling.", "kN*m", "M_d"),
            Output("minor_bending_strength", "Bending strength about y.", "kN*m", "M_dy"),
            Output("shear_strength", "Plastic shear strength of the web.", "kN", "V_d"),
            Output("section_class", "1 plastic, 2 compact, 3 semi-compact.", "1", "class", intermediate=True),
            Output("major_compressive_stress", "Design stress about z.", "MPa", "f_cdz", intermediate=True),
            Output("minor_compressive_stress", "Design stress about y.", "MPa", "f_cdy", intermediate=True),
            Output("critical_moment", "Elastic critical moment.", "kN*m", "M_cr", intermediate=True),
            Output("lateral_slenderness", "Slenderness for lateral buckling.", "1", "λ_LT", intermediate=True),
            Output("lateral_bending_stress", "Design bending stress.", "MPa", "f_bd", intermediate=True),
        ),
        formulas=(
            "T_d = min(A_g·f_y/γ_m0, 0.9·A_n·f_u/γ_m1)",
            "P_d = A·χ·f_y/γ_m0",
            "χ = 1/[φ + √(φ² − λ²)]",
            "φ = 0.5·[1 + α(λ − 0.2) + λ²]",
            "M_d = β_b·Z_p·χ_LT·f_y/γ_m0",
            "M_cr = c_1·√{(π²EI_y/L²)·[GI_t + π²EI_w/L²]}",
            "V_d = A_v·f_y/(√3·γ_m0)",
            "(M_y/M_ndy)^α_1 + (M_z/M_ndz)^2 ≤ 1",
            "P/P_dy + K_y·C_my·M_y/M_dy + K_LT·M_z/M_dz ≤ 1",
            "P/P_dz + 0.6K_y·C_my·M_y/M_dy + K_z·C_mz·M_z/M_dz ≤ 1",
        ),
        assumptions=(
            "The section is three plates; the root fillets of a rolled section are left out, which is on the safe side.",
            "The web limits of Table 2 with compression are taken as not less than 42ε. The printed sign says at most 42ε, "
            "but each of the three formulas falls to exactly 42ε in pure compression.",
            "Axial tension relieves the lateral buckling moment with ψ = 0.8 (9.3.2.1).",
            "The largest moments are used together at one section.",
        ),
        limitations=(
            "Slender sections and webs deeper than 67ε·t_w are refused.",
            "Block shear, web crippling, bolt holes in bending and torsional buckling are not covered.",
            "Transverse loads are taken at the shear centre.",
        ),
        sources=(IS_800,),
        related=("mechanical/G-1201", "mechanical/G-2101", "mechanical/G-3301"),
        formula=_formula,
    )
)
