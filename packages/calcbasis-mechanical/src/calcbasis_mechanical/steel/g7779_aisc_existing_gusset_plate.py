"""mechanical/G-7779 — gusset plate of an existing braced frame, AISC 342-22 section C7."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7779"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    wide, thick, free = v["effective_width"], v["plate_thickness"], v["free_length"]
    expected, lower, trust = v["expected_yield_strength"], v["lower_yield_strength"], v["knowledge_factor"]
    if lower > expected:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the lower-bound yield stress is above the expected one. No result is returned.",
            hint="Exchange the two values.",
        )
    area = wide * thick
    out = {
        "rotational_stiffness": 200000.0 * area * thick**2 / (3.0 * free) / 1e6,
        "bending_strength": expected * area * thick / 6.0 / 1e6,
    }
    part = 1.0 if v["interface_weld"] == "conforming" else 0.75
    slender = (0.65 if v["position"] == "corner" else 1.2) * free * sqrt(12.0) / thick
    elastic = pi**2 * 200000.0 / slender**2
    ratio = lower / elastic
    critical = 0.658**ratio * lower if ratio <= 2.25 else 0.877 * elastic
    out |= {
        "tension_strength": part * lower * area / 1e3,
        "compression_strength": part * critical * area / 1e3,
        "slenderness": slender,
        "critical_stress": critical,
    }
    if v["web_thickness"] is not None:
        out["thickness_over_web"] = thick / v["web_thickness"]
        if out["thickness_over_web"] >= 0.75:
            ctx.warn(
                "rigid_beam_joint",
                "The gusset is at least 0.75 times as thick as the web. Model the joint of beam and column as rigid, with rigid ends over the full gusset length in the column and 75 % of it in the beam.",
            )
    clear = v["clearance"]
    if v["interface_weld"] == "conforming":
        ctx.warn(
            "rotation_not_limited",
            "With welds that meet sections F2.6c.4 and A3.4a of AISC 341 the rotation of the gusset needs no check.",
        )
    elif clear is None or (v["position"] == "midspan" and clear < 2.0 * thick):
        ctx.warn(
            "rotation_restrained",
            "The clearance is not known, or too small at midspan. Treat the joint as one that does not rotate, and all its forces as force-controlled.",
        )
    else:
        strength = expected * thick
        if v["interface_weld"] == "fillet_without_toughness":
            if v["weld_strength"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: fillet welds need the tensile strength of the weld group. No result is returned.",
                    hint="Enter weld_strength per metre of gusset edge.",
                )
            demand = max(strength / v["weld_strength"], 0.75)
        else:
            demand = 0.75
        turn = 0.11 * min(clear / thick, 8.0) ** 0.33 * demand**-0.57
        out |= {"rotation_capacity": turn, "weld_ratio": demand}
        if v["brace_length"] is not None and v["brace_shortening"] is not None:
            out["robustness_factor"] = max(v["brace_length"] * 1e3 * turn**2 / (2.0 * v["brace_shortening"]), 1.0)
    uses = []
    if v["tension"] is not None:
        out["tension_use"] = v["tension"] / (trust * out["tension_strength"])
        uses.append(
            out["tension_use"] / (1.2 if "rotation_capacity" in out or v["interface_weld"] == "conforming" else 1.0)
        )
    if v["compression"] is not None:
        out["compression_use"] = v["compression"] / (trust * out["compression_strength"])
        uses.append(out["compression_use"])
    if uses and max(uses) > 1.0:
        ctx.warn(
            "strength_exceeded",
            "The gusset is too weak for the entered force. The limit is 1.2 for yielding in tension of a gusset that lets the brace rotate, and 1.0 otherwise.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gusset plate of an existing braced frame: stiffness, strength and rotation (AISC 342-22)",
        version="1.0.0",
        summary="Bending stiffness and strength of an existing gusset plate, its tension and buckling strength, how far it can rotate when the brace buckles, and the factor that limits the ductility of the brace.",
        keywords=(
            "AISC 342",
            "existing building seismic evaluation",
            "既有结构 抗震评估 AISC 342",
            "existing gusset plate evaluation",
            "gusset plate rotation capacity",
            "gusset rotational stiffness brace buckling",
            "gusset plate buckling K 0.65 1.2",
            "elliptical clearance gusset rotation",
            "connection robustness factor np",
            "节点板 转动能力",
            "既有支撑框架 节点板",
            "节点板 屈曲 评估",
            "支撑节点板 刚度",
        ),
        inputs=(
            Param(
                "position",
                "corner: at a joint of beam and column. midspan: in the middle of a beam.",
                kind="choice",
                choices=("corner", "midspan"),
            ),
            Param(
                "interface_weld",
                "Welds between the gusset and the frame. conforming: they meet sections F2.6c.4 and A3.4a of AISC 341. cjp_without_toughness: full-penetration welds without specified toughness. fillet_without_toughness: fillet welds without specified toughness.",
                kind="choice",
                choices=("conforming", "cjp_without_toughness", "fillet_without_toughness"),
            ),
            Param(
                "effective_width",
                "Effective width of the gusset. A spread of 37 degrees from the start of the joint is on the safe side.",
                unit="mm",
                symbol="B_w",
                **_POS,
            ),
            Param("plate_thickness", "Thickness of the gusset.", unit="mm", symbol="t_p", **_POS),
            Param("free_length", "Mean free length of the gusset beyond the brace.", unit="mm", symbol="L_avg", **_POS),
            Param("expected_yield_strength", "Expected yield stress of the gusset.", unit="MPa", symbol="F_ye", **_POS),
            Param("lower_yield_strength", "Lower-bound yield stress of the gusset.", unit="MPa", symbol="F_yL", **_POS),
            Param(
                "clearance",
                "Clearance of the brace end. Corner: from the ellipse that touches the frame edges. Midspan: vertical distance to the beam flange.",
                unit="mm",
                symbol="L_ell",
                required=False,
                **_POS,
            ),
            Param(
                "weld_strength",
                "Tensile strength of the fillet weld group per length of gusset edge.",
                unit="N/mm",
                symbol="f_tCE",
                required=False,
                **_POS,
            ),
            Param(
                "web_thickness",
                "Larger web thickness of beam and column.",
                unit="mm",
                symbol="t_w",
                required=False,
                **_POS,
            ),
            Param("brace_length", "Effective length of the brace.", unit="m", symbol="L_c", required=False, **_POS),
            Param(
                "brace_shortening",
                "Axial deformation of the brace at its expected buckling strength.",
                unit="mm",
                symbol="Δ_C",
                required=False,
                **_POS,
            ),
            Param("tension", "Tension as a force-controlled action.", unit="kN", symbol="T_UF", required=False, **_POS),
            Param(
                "compression",
                "Compression as a force-controlled action.",
                unit="kN",
                symbol="P_UF",
                required=False,
                **_POS,
            ),
            Param(
                "knowledge_factor",
                "Knowledge factor from section 6.2.4 of ASCE/SEI 41. It is 0.75 for cast and wrought iron.",
                unit="1",
                symbol="κ",
                default=1.0,
                default_reason="Comprehensive data on the building.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("tension_strength", "Lower-bound strength for yielding of the gross section.", "kN", "T_CL"),
            Output("compression_strength", "Lower-bound buckling strength.", "kN", "P_CL"),
            Output("tension_use", "Tension over strength.", "1", "U_t"),
            Output("compression_use", "Compression over strength.", "1", "U_c"),
            Output("rotation_capacity", "Rotation capacity of the gusset.", "rad", "θ_gp"),
            Output("robustness_factor", "Upper limit of the factor n of the brace.", "1", "n_p"),
            Output("rotational_stiffness", "Elastic stiffness for bending out of plane.", "kN*m/rad", "K_θ"),
            Output("bending_strength", "Expected bending strength out of plane.", "kN*m", "M_CE"),
            Output(
                "weld_ratio",
                "Yield strength of the gusset over strength of the welds, at least 0.75.",
                "1",
                "r_w",
                intermediate=True,
            ),
            Output("slenderness", "Slenderness of the free length.", "1", "λ", intermediate=True),
            Output("critical_stress", "Critical stress.", "MPa", "F_cr", intermediate=True),
            Output("thickness_over_web", "Gusset thickness over web thickness.", "1", "t_p/t_w", intermediate=True),
        ),
        formulas=(
            "K_θ = E·B_w·t_p³/(3·L_avg), E = 200000 MPa",
            "M_CE = F_ye·B_w·t_p²/6",
            "λ = K·L_avg·√12/t_p, K = 0.65 (corner), 1.2 (midspan)",
            "F_e = π²·E/λ², F_cr = 0.658^(F_yL/F_e)·F_yL for F_yL/F_e ≤ 2.25, else 0.877·F_e",
            "T_CL = q·F_yL·B_w·t_p, P_CL = q·F_cr·B_w·t_p, q = 1, or 0.75 without weld toughness",
            "r_w = max(F_ye·t_p/f_tCE, 0.75), 0.75 for full-penetration welds",
            "θ_gp = 0.11·min(L_ell/t_p, 8)^0.33·r_w^(−0.57)",
            "n_p = L_c·θ_gp²/(2·Δ_C) ≥ 1",
            "U_t = T_UF/(κ·T_CL) ≤ 1.2 (1.0 without rotation), U_c = P_UF/(κ·P_CL) ≤ 1",
        ),
        assumptions=(
            "The gusset has a constant thickness and buckles over its mean free length.",
            "The factor 0.75 for welds without toughness is applied to the whole gusset.",
        ),
        limitations=(
            "AISC 342 works together with ASCE/SEI 41, which sets the seismic hazard, the analysis and the demands. These are inputs.",
            "Net section rupture, block shear, bolts, bearing and the welds need their own checks.",
            "The limit of 1.2 for tension only holds for gussets that let the brace rotate.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 342-22, Seismic Provisions for Evaluation and Retrofit of Existing Structural Steel Buildings, August 1, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section C7, equations C7-1 to C7-5 and Table C7.1",
                note="Stiffness, strength, clearance, rotation capacity and robustness factor of gusset plates. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="ANSI/AISC 360-22, Specification for Structural Steel Buildings (August 1, 2022, as revised in January 2025)",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section E3, equations E3-2 to E3-4",
                note="Critical stress. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7773",
            "mechanical/G-7780",
            "mechanical/G-6203",
        ),
        formula=_formula,
    )
)
