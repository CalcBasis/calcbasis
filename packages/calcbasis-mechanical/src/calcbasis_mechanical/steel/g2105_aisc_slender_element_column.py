"""mechanical/G-2105 — compression members with slender elements, AISC 360 section E7."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2101_aisc_flexural_buckling import critical_stress
from .g5010_aisc_slender_effective_width import C1_VALUES, effective_width

CALC_ID = "mechanical/G-2105"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_E7 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter E, sections E3 and E7, table E7.1",
    publisher="AISC",
    license_status="method_cited",
    section="E3, equations E3-2 to E3-4; E7, equations E7-1 to E7-7; table E7.1",
    note="P_n = F_cr·A_e. F_cr from E3 (F_e = π²E/(L_c/r)², F_cr = 0.658^(F_y/F_e)·F_y when F_y/F_e ≤ 2.25, "
    "otherwise 0.877F_e) or given from E4. Plate elements: b_e = b when λ ≤ λ_r·√(F_y/F_cr), otherwise "
    "b·(1 − c_1·√(F_el/F_cr))·√(F_el/F_cr), F_el = (c_2·λ_r/λ)²·F_y, c_2 = (1 − √(1 − 4c_1))/(2c_1), "
    "c_1 = 0.18, 0.20 or 0.22 by table E7.1; A_e = A_g − Σ(b − b_e)·t. Round HSS: A_e = A_g for D/t ≤ "
    "0.11E/F_y, [0.038E/(F_y·D/t) + 2/3]·A_g below 0.45E/F_y (kept at most A_g). φ_c = 0.90, Ω_c = "
    "1.67. Method cited; text not reproduced. The 2022 edition writes the nominal stress as F_n; F_cr "
    "is kept here. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January "
    "2025) on 2026-12-25.",
)


def round_hss_area(ag: float, d_over_t: float, e: float, fy: float) -> float:
    """A_e of a round HSS by E7-6 and E7-7 (valid below D/t = 0.45E/F_y)."""
    if d_over_t <= 0.11 * e / fy:
        return ag
    return min((0.038 * e / (fy * d_over_t) + 2.0 / 3.0) * ag, ag)


def _fail(code, message, hint):
    raise CalcError(code, f"{CALC_ID}: {message} No result is returned.", hint=hint)


def _formula(v, ctx):
    fy, e, ag = v["yield_strength"], v["elastic_modulus"], v["gross_area"]
    if v["critical_stress"] is not None:
        fcr = v["critical_stress"]
        if fcr > fy * (1.0 + 1e-9):
            _fail("invalid_value", f"F_cr = {fcr:g} MPa is above F_y = {fy:g} MPa.", "Give F_cr from E3 or E4.")
        out = {}
    elif v["slenderness"] is not None:
        if v["slenderness"] > 200.0:
            ctx.warn("slenderness_above_200", "L_c/r is above 200, the preferred limit of the User Note to E2.")
        fe, fcr, _ = critical_stress(fy, e, v["slenderness"])
        out = {"elastic_buckling_stress": fe}
    else:
        _fail(
            "missing_input",
            "give either slenderness (L_c/r, for flexural buckling by E3) or critical_stress (F_cr from E3 or E4).",
            "Give slenderness or critical_stress.",
        )
    out["critical_stress"] = fcr

    if v["section"] == "round_hss":
        if v["diameter"] is None or v["wall_thickness"] is None:
            _fail("missing_input", "a round HSS needs diameter and wall_thickness.", "Give D and t.")
        dt = v["diameter"] / v["wall_thickness"]
        if dt >= 0.45 * e / fy:
            _fail(
                "out_of_scope",
                f"D/t = {dt:.1f} is not below 0.45·E/F_y = {0.45 * e / fy:.1f}, where E7.2 stops.",
                "Use a thicker wall or a smaller diameter.",
            )
        ae = round_hss_area(ag, dt, e, fy)
        out["slender_elements"] = 1.0 if ae < ag else 0.0
        out["width_to_thickness"] = dt
    else:
        rows = v["elements"] or []
        if not 1 <= len(rows) <= 20:
            _fail("out_of_scope", f"{len(rows)} element row(s) given; give 1 to 20.", "List the plate elements.")
        loss, slender = 0.0, 0
        for i, row in enumerate(rows, 1):
            if not any(abs(row["c1"] - c) < 1e-9 for c in C1_VALUES):
                _fail(
                    "invalid_value",
                    f"row {i}: c1 = {row['c1']:g} is not one of the table E7.1 values 0.18, 0.20, 0.22.",
                    "Use 0.18 for stiffened elements, 0.20 for rectangular HSS walls, 0.22 for others.",
                )
            b, t = row["width"], row["thickness"]
            lam_r = row["limit_coefficient"] * math.sqrt(e / fy)
            be, _, _ = effective_width(b, b / t, lam_r, fy, fcr, row["c1"])
            if be < b:
                slender += int(row["count"])
                loss += row["count"] * (b - be) * t
        if loss >= ag:
            _fail("invalid_value", "the area lost to local buckling is not less than A_g.", "Check A_g and the rows.")
        ae = ag - loss
        out["slender_elements"] = float(slender)
        out["area_reduction"] = loss
    if ae < ag:
        ctx.warn("local_buckling_reduction", f"Local buckling reduces the area to {ae / ag:.3f}·A_g.")
    pn = fcr * ae / 1000.0
    pc = 0.90 * pn if v["design_basis"] == "LRFD" else pn / 1.67
    out.update({"effective_area": ae, "area_ratio": ae / ag, "nominal_strength": pn, "available_strength": pc})
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / pc
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The required axial force is {out['utilization']:.2f} times the available compressive strength.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compression members with slender elements (AISC 360 E7)",
        version="1.1.0",
        summary=(
            "Compressive strength P_n = F_cr·A_e of a member whose plates are slender, by AISC 360 section E7. "
            "F_cr comes from flexural buckling by E3 (from L_c/r) or is given from E4. Each plate element listed "
            "is reduced to its effective width with the c_1 and c_2 factors of table E7.1; round HSS use E7-6 "
            "and E7-7. φ_c = 0.90, Ω_c = 1.67."
        ),
        keywords=(
            "AISC 360",
            "E7",
            "slender element column",
            "effective area",
            "local buckling compression",
            "thin-walled HSS column",
            "round HSS local buckling",
            "LRFD",
            "ASD",
            "美标",
            "薄柔板件受压构件",
            "有效面积",
            "局部屈曲",
            "轴心受压",
        ),
        inputs=(
            Param(
                "section",
                "plates: the section is described by its plate elements. round_hss: a round HSS, by D/t.",
                kind="choice",
                choices=("plates", "round_hss"),
            ),
            Param("gross_area", "Gross area of the section.", unit="mm**2", symbol="A_g", **_POS),
            Param(
                "yield_strength",
                "Specified minimum yield stress. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "design_basis",
                "LRFD: φ_c·P_n, to compare with factored loads. ASD: P_n/Ω_c, to compare with service loads. No "
                "default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "slenderness",
                "Effective slenderness L_c/r about the governing axis, for flexural buckling by E3. Give this or "
                "critical_stress.",
                symbol="L_c/r",
                required=False,
                **_POS,
            ),
            Param(
                "critical_stress",
                "Critical stress F_cr from E3 or E4 found with the gross section, if already known (for example "
                "torsional or flexural-torsional buckling by E4). Used instead of slenderness.",
                unit="MPa",
                symbol="F_cr",
                required=False,
                **_POS,
            ),
            Param(
                "elements",
                "For section = plates: one row per kind of plate element that may be slender. Elements that are "
                "certainly not slender can be left out.",
                kind="table",
                required=False,
                fields=(
                    Param("width", "Width b of the element as section B4.1 defines it.", unit="mm", **_POS),
                    Param("thickness", "Thickness t.", unit="mm", **_POS),
                    Param(
                        "limit_coefficient",
                        "Coefficient k of λ_r = k·√(E/F_y) from table B4.1a: 0.56 rolled flanges and double-"
                        "angle legs, 0.45 single-angle legs, 0.75 tee stems, 1.49 webs and other stiffened "
                        "elements, 1.40 rectangular HSS walls and cover plates; for built-up flanges 0.64·√k_c.",
                        unit="1",
                        **_POS,
                    ),
                    Param(
                        "c1",
                        "Imperfection factor c_1 of table E7.1: 0.18 stiffened elements, 0.20 rectangular HSS "
                        "walls, 0.22 all others.",
                        unit="1",
                        **_POS,
                    ),
                    Param(
                        "count",
                        "Number of identical elements in the section.",
                        unit="1",
                        whole=True,
                        hard_min=1,
                        default=1,
                        default_reason="A single element.",
                    ),
                ),
            ),
            Param("diameter", "Outside diameter D, for a round HSS.", unit="mm", symbol="D", required=False, **_POS),
            Param(
                "wall_thickness", "Wall thickness t, for a round HSS.", unit="mm", symbol="t", required=False, **_POS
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
                "Required axial force on the same basis (P_u for LRFD, P_a for ASD). Optional.",
                unit="kN",
                symbol="P_r",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("available_strength", "φ_c·P_n (LRFD) or P_n/Ω_c (ASD).", "kN", "P_c"),
            Output("nominal_strength", "P_n = F_cr·A_e.", "kN", "P_n"),
            Output("utilization", "P_r/P_c, when the required strength is given.", "1"),
            Output("effective_area", "Effective area A_e.", "mm**2", "A_e"),
            Output("area_ratio", "A_e/A_g.", "1", "A_e/A_g"),
            Output("critical_stress", "F_cr used.", "MPa", "F_cr", intermediate=True),
            Output("elastic_buckling_stress", "F_e = π²E/(L_c/r)².", "MPa", "F_e", intermediate=True),
            Output("area_reduction", "Σ(b − b_e)·t.", "mm**2", "ΔA", intermediate=True),
            Output(
                "slender_elements",
                "Number of elements whose width is reduced (round HSS: 1 or 0).",
                "1",
                intermediate=True,
            ),
            Output("width_to_thickness", "D/t of a round HSS.", "1", "D/t", intermediate=True),
        ),
        formulas=(
            "P_n = F_cr·A_e",
            "F_e = π²·E/(L_c/r)²",
            "F_y/F_e ≤ 2.25: F_cr = 0.658^(F_y/F_e)·F_y",
            "F_y/F_e > 2.25: F_cr = 0.877·F_e",
            "λ > λ_r·√(F_y/F_cr): b_e = b·(1 − c_1·√(F_el/F_cr))·√(F_el/F_cr)",
            "F_el = (c_2·λ_r/λ)²·F_y, c_2 = (1 − √(1 − 4·c_1))/(2·c_1)",
            "A_e = A_g − Σ(b − b_e)·t",
            "round HSS, D/t ≤ 0.11·E/F_y: A_e = A_g",
            "0.11·E/F_y < D/t < 0.45·E/F_y:",
            "A_e = (0.038·E/(F_y·D/t) + 2/3)·A_g ≤ A_g",
            "P_c = 0.90·P_n (LRFD) or P_n/1.67 (ASD)",
        ),
        assumptions=(
            "F_cr is found with the gross section, as section E7 requires; with slenderness given it is the "
            "flexural buckling stress of E3.",
            "F_el is from E7-5; an elastic local buckling analysis, which E7 also permits, is not made.",
            "Just above D/t = 0.11·E/F_y equation E7-7 gives slightly more than A_g (up to 1.012·A_g); A_e is "
            "kept at A_g there.",
        ),
        limitations=(
            "Torsional and flexural-torsional buckling (E4) are not computed here: give F_cr from G-2102 when "
            "they govern. For single angles E7 uses F_cr from E3 only.",
            "Built-up members (E6) need the modified slenderness of E6 first.",
            "The member is loaded through the centroid of the gross section; the shift of the centroid of "
            "the effective section is not included.",
        ),
        sources=(AISC_E7,),
        related=("mechanical/G-5010", "mechanical/G-1401", "mechanical/G-2101", "mechanical/G-2102"),
        formula=_formula,
    )
)
