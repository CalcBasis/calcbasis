"""mechanical/G-8412 — AISC 360 appendix 4.2.4d simple method: tension, compression and flexure at elevated temperature."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g8405_steel_fire_retention_factors import factors

CALC_ID = "mechanical/G-8412"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
PHI = 0.90

AISC = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings",
    publisher="AISC",
    license_status="method_cited",
    section="Appendix 4.1.2, 4.2.3b, 4.2.4d(a), (b) and (e), equations (A-4-9) and (A-4-13) to (A-4-19M), "
    "table A-4.2.1",
    note="Design by analysis is LRFD (section B3.1). At or below 400°F (200°C) member strengths are found "
    "without temperature effects. Tension: chapter D with F_y(T). Compression: F_cr(T) = "
    "[0.42^√(F_y(T)/F_e(T))]·F_y(T), F_e(T) from (E3-4) with E(T). Flexure, doubly symmetric members, "
    "lateral-torsional buckling: L_b ≤ L_r(T): M_n(T) = C_b{M_r(T) + [M_p(T) − M_r(T)][1 − "
    "L_b/L_r(T)]^c_x} ≤ M_p(T); L_b > L_r(T): M_n(T) = F_cr(T)S_x ≤ M_p(T), F_cr(T) = "
    "C_bπ²E(T)/(L_b/r_ts)²·√(1 + 0.078(Jc/(S_xh_o))(L_b/r_ts)²); L_r(T) = "
    "1.95r_ts(E(T)/F_L(T))√(Jc/(S_xh_o) + √((Jc/(S_xh_o))² + 6.76(F_L(T)/E(T))²)); M_r(T) = F_L(T)S_x; "
    "F_L(T) = F_y(k_p − 0.3k_y); M_p(T) = F_y(T)Z_x; c_x = 0.6 + T/250 ≤ 3.0 (T in °C). Method cited; "
    "text not reproduced. The 2022 edition writes F_n(T) for F_cr(T) in compression. Checked against "
    "the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)


def _need(v, names, what):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {what} needs {', '.join(missing)}. No result is returned.",
            hint="See AISC 360-22 appendix 4.2.4d.",
        )


def _formula(v, ctx):
    t = v["temperature"]
    if t <= 200.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at {t:g} °C (≤ 200 °C) member strengths are found without temperature effects. "
            "No result is returned.",
            hint="Use the ambient-temperature calculations, e.g. G-2101 for compression or G-3001 for flexure.",
        )
    if t > 1200.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {t:g} °C is above 1200 °C, the end of table A-4.2.1. No result is returned.",
            hint="All factors are zero at 1200 °C.",
        )
    if v["yield_strength"] > 450.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: Appendix 4.2.3b covers steel with F_y up to 450 MPa. No result is returned.",
            hint="For stronger steel use properties from tests.",
        )
    ke, kp, ky = factors("aisc_360_22", t)
    if ky <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at {t:g} °C the steel has no strength left (k_y = 0). No result is returned.",
            hint="Table A-4.2.1 ends at zero.",
        )
    fy, e = v["yield_strength"], v["elastic_modulus"]
    fyt, et = ky * fy, ke * e
    out = {"yield_factor": ky, "modulus_factor": ke, "yield_at_temperature": fyt, "modulus_at_temperature": et}
    member = v["member"]
    if member == "tension":
        _need(v, ["gross_area"], "tension")
        pn = fyt * v["gross_area"] / 1000.0
        out["nominal_strength"] = pn
        out["design_strength"] = PHI * pn
    elif member == "compression":
        _need(v, ["gross_area", "effective_length", "radius_of_gyration"], "compression")
        slender = v["effective_length"] * 1000.0 / v["radius_of_gyration"]
        fe = math.pi**2 * et / slender**2
        fcr = 0.42 ** math.sqrt(fyt / fe) * fyt
        pn = fcr * v["gross_area"] / 1000.0
        out.update(
            {
                "slenderness": slender,
                "elastic_buckling_stress": fe,
                "critical_stress": fcr,
                "nominal_strength": pn,
                "design_strength": PHI * pn,
            }
        )
        if slender > 200.0:
            ctx.warn("slenderness_200", f"L_c/r = {slender:.0f} exceeds 200, the limit recommended in E2.")
    else:
        _need(
            v,
            [
                "plastic_modulus",
                "elastic_modulus_section",
                "unbraced_length",
                "rts",
                "torsion_constant",
                "flange_distance",
            ],
            "flexure",
        )
        sx, zx = v["elastic_modulus_section"], v["plastic_modulus"]
        lb = v["unbraced_length"] * 1000.0
        rts, j, ho, cb = v["rts"], v["torsion_constant"], v["flange_distance"], v["moment_gradient"]
        fl = fy * (kp - 0.3 * ky)
        if fl <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: F_L(T) = F_y(k_p − 0.3k_y) = {fl:.3g} MPa is not positive at {t:g} °C. No result is returned.",
                hint="Equation (A-4-17) gives no positive value here.",
            )
        jc = j / (sx * ho)
        lr = 1.95 * rts * et / fl * math.sqrt(jc + math.sqrt(jc**2 + 6.76 * (fl / et) ** 2))
        mp = fyt * zx / 1e6
        mr = fl * sx / 1e6
        cx = min(0.6 + t / 250.0, 3.0)
        if lb <= lr:
            mn = cb * (mr + (mp - mr) * (1.0 - lb / lr) ** cx)
        else:
            fcr = cb * math.pi**2 * et / (lb / rts) ** 2 * math.sqrt(1.0 + 0.078 * jc * (lb / rts) ** 2)
            mn = fcr * sx / 1e6
            out["critical_stress"] = fcr
        mn = min(mn, mp)
        out.update(
            {
                "plastic_moment": mp,
                "limiting_moment": mr,
                "limiting_length": lr / 1000.0,
                "exponent_cx": cx,
                "nominal_moment": mn,
                "design_moment": PHI * mn,
            }
        )
    if member == "flexure" and v["required_moment"] is not None:
        out["utilization"] = v["required_moment"] / out["design_moment"]
    elif member != "flexure" and v["required_force"] is not None:
        out["utilization"] = v["required_force"] / out["design_strength"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Member strength in fire by the AISC simple method: tension, compression, flexure (AISC 360 appendix 4.2.4d)",
        version="2.0.0",
        summary=(
            "Design strength at elevated temperature of a steel member by the simple method of AISC 360-22 "
            "appendix 4.2.4d, with table A-4.2.1 properties: tension yielding with F_y(T), flexural buckling "
            "with F_cr(T) = 0.42^√(F_y(T)/F_e(T))·F_y(T), and lateral-torsional buckling of doubly symmetric "
            "I shapes with equations (A-4-13) to (A-4-19M), φ = 0.90."
        ),
        keywords=(
            "AISC 360 appendix 4 simple method",
            "fire design steel column strength",
            "elevated temperature lateral-torsional buckling",
            "Fcr(T) 0.42",
            "member strength in fire",
            "美标",
            "火灾",
            "高温下构件承载",
            "简化分析法",
        ),
        inputs=(
            Param(
                "member",
                "tension, compression or flexure.",
                kind="choice",
                choices=("tension", "compression", "flexure"),
            ),
            Param(
                "temperature",
                "Maximum steel temperature (bottom flange for beams), above 200 °C.",
                unit="degC",
                symbol="T",
                hard_min=20.0,
            ),
            Param("yield_strength", "Ambient F_y.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "elastic_modulus",
                "Ambient modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                **_POS,
            ),
            Param(
                "gross_area",
                "Gross area A_g (tension, compression).",
                unit="mm**2",
                symbol="A_g",
                required=False,
                **_POS,
            ),
            Param("effective_length", "L_c = KL (compression).", unit="m", symbol="L_c", required=False, **_POS),
            Param(
                "radius_of_gyration",
                "r about the buckling axis (compression).",
                unit="mm",
                symbol="r",
                required=False,
                **_POS,
            ),
            Param("plastic_modulus", "Z_x (flexure).", unit="mm**3", symbol="Z_x", required=False, **_POS),
            Param("elastic_modulus_section", "S_x (flexure).", unit="mm**3", symbol="S_x", required=False, **_POS),
            Param("unbraced_length", "L_b (flexure).", unit="m", symbol="L_b", required=False, **_POS),
            Param(
                "rts", "Effective radius of gyration r_ts (flexure).", unit="mm", symbol="r_ts", required=False, **_POS
            ),
            Param(
                "torsion_constant", "Torsional constant J (flexure).", unit="mm**4", symbol="J", required=False, **_POS
            ),
            Param(
                "flange_distance",
                "h_o, distance between flange centroids (flexure).",
                unit="mm",
                symbol="h_o",
                required=False,
                **_POS,
            ),
            Param(
                "moment_gradient",
                "C_b (flexure).",
                symbol="C_b",
                default=1.0,
                default_reason="1.0, uniform moment (conservative)",
                hard_min=1.0,
                hard_max=3.0,
            ),
            Param(
                "required_force",
                "Required axial strength P_u from (A-4-1) (tension, compression).",
                unit="kN",
                symbol="P_u",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "required_moment",
                "Required flexural strength M_u from (A-4-1) (flexure).",
                unit="kN*m",
                symbol="M_u",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("design_strength", "φP_n(T), φ = 0.90 (tension, compression).", "kN", "φP_n(T)"),
            Output("nominal_strength", "P_n(T).", "kN", "P_n(T)"),
            Output("design_moment", "φM_n(T), φ = 0.90 (flexure).", "kN*m", "φM_n(T)"),
            Output("nominal_moment", "M_n(T).", "kN*m", "M_n(T)"),
            Output("utilization", "P_u/φP_n(T) or M_u/φM_n(T).", "1"),
            Output("yield_factor", "k_y from table A-4.2.1.", "1", "k_y", intermediate=True),
            Output("modulus_factor", "k_E from table A-4.2.1.", "1", "k_E", intermediate=True),
            Output("yield_at_temperature", "F_y(T).", "MPa", "F_y(T)", intermediate=True),
            Output("modulus_at_temperature", "E(T).", "MPa", "E(T)", intermediate=True),
            Output("slenderness", "L_c/r.", "1", "L_c/r", intermediate=True),
            Output("elastic_buckling_stress", "F_e(T) = π²E(T)/(L_c/r)².", "MPa", "F_e(T)", intermediate=True),
            Output("critical_stress", "F_cr(T).", "MPa", "F_cr(T)", intermediate=True),
            Output("plastic_moment", "M_p(T) = F_y(T)Z_x.", "kN*m", "M_p(T)", intermediate=True),
            Output("limiting_moment", "M_r(T) = F_L(T)S_x.", "kN*m", "M_r(T)", intermediate=True),
            Output("limiting_length", "L_r(T).", "m", "L_r(T)", intermediate=True),
            Output("exponent_cx", "c_x = 0.6 + T/250 ≤ 3.", "1", "c_x", intermediate=True),
        ),
        formulas=(
            "tension: P_n(T) = F_y(T)·A_g",
            "compression: F_cr(T) = [0.42^√(F_y(T)/F_e(T))]·F_y(T)",
            "F_e(T) = π²E(T)/(L_c/r)²",
            "L_b ≤ L_r(T): M_n(T) = C_b{M_r(T) + [M_p(T) − M_r(T)]·X} ≤ M_p(T)",
            "X = [1 − L_b/L_r(T)]^c_x",
            "L_b > L_r(T): M_n(T) = F_cr(T)S_x ≤ M_p(T)",
            "F_cr(T) = C_bπ²E(T)/(L_b/r_ts)²·√[1 + 0.078(Jc/(S_xh_o))(L_b/r_ts)²]",
            "L_r(T) = 1.95r_ts(E(T)/F_L(T))·√[j + √(j² + 6.76(F_L(T)/E(T))²)],   j = Jc/(S_xh_o)",
            "M_r(T) = F_L(T)S_x,   F_L(T) = F_y(k_p − 0.3k_y),   M_p(T) = F_y(T)Z_x",
            "c_x = 0.6 + T/250 ≤ 3.0 (T in °C),   φ = 0.90",
        ),
        assumptions=(
            "Uniform temperature over the cross section; for beams the bottom flange temperature over the full depth.",
            "Table A-4.2.1 is interpolated on its °F column (see G-8405). c = 1 (doubly symmetric I shape).",
            "φ = 0.90 for tension yielding, compression and flexure, the chapter D, E and F values used with B3.1.",
        ),
        limitations=(
            "Tension rupture, shear, torsion, combined forces, filled composite columns and walls, composite "
            "beams and the critical temperature method are not covered.",
            "Compression is flexural buckling of members without slender elements; flexure is "
            "lateral-torsional buckling of compact, doubly symmetric rolled wide-flange shapes. The help of "
            "cooler columns above and below a gravity column (A-4-10) is left out, on the safe side.",
            "The steel temperature is an input; heat transfer is not calculated. The required strength comes from "
            "load combination (A-4-1).",
        ),
        sources=(AISC,),
        related=("mechanical/G-8405", "mechanical/G-2101", "mechanical/G-3001"),
        formula=_formula,
    )
)
