"""mechanical/G-7785 — combined forces in a steel-plate composite wall, ANSI/AISC N690-24 section N9.3.6."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7785"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _panel(sx, sy, sxy, tension, compression, shear):
    centre, radius = (sx + sy) / 2.0, sqrt(((sx - sy) / 2.0) ** 2 + sxy**2)
    high, low = centre + radius, centre - radius
    alpha, beta = shear / tension, shear / compression
    if high + low >= 0.0:
        return alpha * (high + low) / (2.0 * shear) + (high - low) / (2.0 * shear), high, low
    if high > 0.0:
        return high / shear - beta * (high + low) / shear, high, low
    return -beta * low / shear, high, low


def _formula(v, ctx):
    wall, asd = v["wall_thickness"], v["design_method"] == "ASD"
    squash = v["compression_nominal"]
    tension = v["tension_nominal"] / 2.0 * (1.0 / 1.50 if asd else 1.00)
    compression = squash / 2.0 * (1.0 / 1.88 if asd else 0.80)
    shear = v["inplane_shear_nominal"] / 2.0 * (1.0 / 1.58 if asd else 0.95)

    def arm(force):
        return (0.9 if force > -0.6 * squash else 0.67) * wall / 1e3

    parts = [
        v["moment_x"] / arm(v["force_x"]),
        v["moment_y"] / arm(v["force_y"]),
        v["twisting_moment"] / (0.67 * wall / 1e3),
    ]
    out, uses = {}, []
    for name, sign in (("first", 1.0), ("second", -1.0)):
        half = [v[n] / 2.0 + sign * p for n, p in zip(("force_x", "force_y", "inplane_shear"), parts, strict=True)]
        value, high, low = _panel(*half, tension, compression, shear)
        out[f"{name}_half_use"], out[f"{name}_half_high"], out[f"{name}_half_low"] = value, high, low
        uses.append(value)
    out["membrane_use"] = max(uses)
    vx, vy = abs(v["cross_shear_x"]), abs(v["cross_shear_y"])
    if vx or vy:
        names = ("cross_strength_x", "cross_strength_y", "concrete_shear")
        if any(v[n] is None for n in names):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: out-of-plane shear needs {', '.join(names)}. No result is returned.",
                hint="Take the nominal values from G-7784.",
            )
        reduce = 0.5 if asd else 0.75
        cx, cy, alone = reduce * v["cross_strength_x"], reduce * v["cross_strength_y"], reduce * v["concrete_shear"]
        close = v["ties_close"] == "yes"
        if not close:
            alone = 0.0 if v["ties_govern"] == "yes" else alone
        single = max(vx / cx, vy / cy)
        out["cross_shear_use"] = single
        if min(vx, vy) > alone and (close or alone == 0.0):
            if min(cx, cy) <= alone:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the out-of-plane strength is not above the part of the concrete. No result is returned.",
                    hint="Check the values from G-7784.",
                )
            if v["connector_strength"] is None or v["connector_spacing"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: shear in both directions needs connector_strength and connector_spacing. No result is returned.",
                    hint="Enter the values of the studs and ties.",
                )
            power = 2.0 if v["tie_type"] == "yielding" else 5.0 / 3.0
            part = (vx - alone) / (cx - alone) + (vy - alone) / (cy - alone)
            slip = sqrt(vx**2 + vy**2) / (0.9 * wall)
            hold = (
                (1.0 if v["connector_type"] == "yielding" else 0.5)
                * 1e6
                * v["connector_strength"]
                / v["connector_spacing"] ** 2
                / 1e3
            )
            out |= {
                "tie_part": part,
                "connector_part": slip / hold,
                "cross_interaction": part**power + (slip / hold) ** power,
            }
    out["use"] = max(out[n] for n in ("membrane_use", "cross_shear_use", "cross_interaction") if n in out)
    if out["use"] > 1.0:
        ctx.warn("strength_exceeded", "The wall is too weak for these forces.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel-plate composite wall: combined membrane forces, moments and shear (AISC N690-24)",
        version="1.0.0",
        summary="Checks a panel of a steel-plate composite (SC) wall for forces that act together: three membrane forces and three moments on each half of the wall, and out-of-plane shear in two directions with the studs and ties.",
        keywords=(
            "AISC N690",
            "nuclear facility steel structure",
            "核设施 钢结构 AISC N690",
            "steel-plate composite wall",
            "SC wall",
            "钢板混凝土 SC 墙",
            "SC wall interaction check",
            "membrane force and moment SC wall",
            "notional half SC panel",
            "out-of-plane shear interaction ties studs",
            "design of SC panel section",
            "SC 墙 组合受力",
            "钢板混凝土墙 面内力 弯矩",
            "SC 墙 面外剪力 相互作用",
            "核电 模块墙 验算",
        ),
        inputs=(
            Param(
                "wall_thickness", "Total thickness of the wall, with both faceplates.", unit="mm", symbol="t_sc", **_POS
            ),
            Param(
                "force_x", "Membrane force in direction x per metre. Tension is positive.", unit="kN/m", symbol="S_rx"
            ),
            Param(
                "force_y", "Membrane force in direction y per metre. Tension is positive.", unit="kN/m", symbol="S_ry"
            ),
            Param("inplane_shear", "In-plane shear per metre.", unit="kN/m", symbol="S_rxy"),
            Param(
                "moment_x",
                "Moment per metre that stresses the faceplates in direction x.",
                unit="kN*m/m",
                symbol="M_rx",
                default=0.0,
                default_reason="Membrane forces only.",
            ),
            Param(
                "moment_y",
                "The same in direction y.",
                unit="kN*m/m",
                symbol="M_ry",
                default=0.0,
                default_reason="Membrane forces only.",
            ),
            Param(
                "twisting_moment",
                "Twisting moment per metre.",
                unit="kN*m/m",
                symbol="M_rxy",
                default=0.0,
                default_reason="Membrane forces only.",
            ),
            Param(
                "tension_nominal",
                "Nominal tensile strength per metre, from G-7784.",
                unit="kN/m",
                symbol="T_ni",
                **_POS,
            ),
            Param(
                "compression_nominal",
                "Nominal compressive strength per metre without buckling, from G-7784.",
                unit="kN/m",
                symbol="P_no",
                **_POS,
            ),
            Param(
                "inplane_shear_nominal",
                "Nominal in-plane shear strength per metre, from G-7784.",
                unit="kN/m",
                symbol="V_ni",
                **_POS,
            ),
            Param(
                "cross_shear_x",
                "Out-of-plane shear per metre in direction x.",
                unit="kN/m",
                symbol="V_rx",
                default=0.0,
                default_reason="No out-of-plane shear.",
            ),
            Param(
                "cross_shear_y",
                "Out-of-plane shear per metre in direction y.",
                unit="kN/m",
                symbol="V_ry",
                default=0.0,
                default_reason="No out-of-plane shear.",
            ),
            Param(
                "cross_strength_x",
                "Nominal out-of-plane shear strength per metre in direction x, from G-7784.",
                unit="kN/m",
                symbol="V_nx",
                required=False,
                **_POS,
            ),
            Param("cross_strength_y", "The same in direction y.", unit="kN/m", symbol="V_ny", required=False, **_POS),
            Param(
                "concrete_shear",
                "Part of the concrete in these strengths, from G-7784.",
                unit="kN/m",
                symbol="V_conc",
                required=False,
                **_POS,
            ),
            Param(
                "tie_type",
                "yielding or nonyielding, from G-7782.",
                kind="choice",
                choices=("yielding", "nonyielding"),
                default="nonyielding",
                default_reason="Safe side.",
            ),
            Param(
                "ties_close",
                "yes when the ties are at most half a wall thickness apart in both directions.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="Normal detailing.",
            ),
            Param(
                "ties_govern",
                "Only for ties further apart: yes when the ties alone give the out-of-plane strength.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="Safe side.",
            ),
            Param(
                "connector_type",
                "yielding: headed studs. nonyielding: other connectors, or a mix of both.",
                kind="choice",
                choices=("yielding", "nonyielding"),
                default="yielding",
                default_reason="Headed studs.",
            ),
            Param(
                "connector_strength",
                "Weighted mean of the available shear strength of studs and ties.",
                unit="kN",
                symbol="Q_cv",
                required=False,
                **_POS,
            ),
            Param("connector_spacing", "Spacing of the connectors.", unit="mm", symbol="s", required=False, **_POS),
            Param(
                "design_method",
                "LRFD or ASD. The forces must be of this method.",
                kind="choice",
                choices=("LRFD", "ASD"),
                default="LRFD",
                default_reason="Common in new designs.",
            ),
        ),
        outputs=(
            Output("use", "Largest of all checks.", "1", "U"),
            Output("membrane_use", "Check of membrane forces and moments, the worse half of the wall.", "1", "U_m"),
            Output("first_half_use", "Half with the moments added.", "1", "U_1"),
            Output("second_half_use", "Half with the moments taken off.", "1", "U_2"),
            Output("cross_shear_use", "Out-of-plane shear in the worse direction alone.", "1", "U_v"),
            Output("cross_interaction", "Out-of-plane shear in both directions with the connectors.", "1", "U_vs"),
            Output("first_half_high", "Larger principal force of the first half.", "kN/m", "S_max1", intermediate=True),
            Output("first_half_low", "Smaller principal force of the first half.", "kN/m", "S_min1", intermediate=True),
            Output(
                "second_half_high", "Larger principal force of the second half.", "kN/m", "S_max2", intermediate=True
            ),
            Output(
                "second_half_low", "Smaller principal force of the second half.", "kN/m", "S_min2", intermediate=True
            ),
            Output("tie_part", "Part of the ties in the interaction.", "1", "r_t", intermediate=True),
            Output("connector_part", "Part of the connectors in the interaction.", "1", "r_s", intermediate=True),
        ),
        formulas=(
            "S'_x = S_rx/2 ± M_rx/(j_x·t_sc), S'_y = S_ry/2 ± M_ry/(j_y·t_sc)",
            "S'_xy = S_rxy/2 ± M_rxy/(0.67·t_sc)",
            "j = 0.9, or 0.67 for a membrane force ≤ −0.6·P_no",
            "S_max, S_min = (S'_x + S'_y)/2 ± √(((S'_x − S'_y)/2)² + S'_xy²)",
            "T_ci = 1.00·T_ni/2, P_ci = 0.80·P_no/2, V_ci = 0.95·V_ni/2",
            "ASD: T_ci = T_ni/3.00, P_ci = P_no/3.76, V_ci = V_ni/3.16",
            "S_max + S_min ≥ 0: U_h = (S_max + S_min)/(2·T_ci) + (S_max − S_min)/(2·V_ci)",
            "S_max > 0 and S_max + S_min < 0: U_h = S_max/V_ci − (S_max + S_min)/P_ci",
            "S_max ≤ 0: U_h = −S_min/P_ci",
            "V_cx = 0.75·V_nx, V_cc = 0.75·V_conc (ASD: /2.00), U_v = max(V_rx/V_cx, V_ry/V_cy)",
            "r_t = (V_rx − V_cc)/(V_cx − V_cc) + (V_ry − V_cc)/(V_cy − V_cc)",
            "r_s = √(V_rx² + V_ry²)·s²/(0.9·t_sc·Ψ·Q_cv), Ψ = 1.0 (yielding connectors), 0.5",
            "U_vs = r_t^n + r_s^n, n = 2 (yielding ties), 5/3 (nonyielding), if V_rx and V_ry > V_cc",
            "U_m = max(U_h of both halves), U = max(U_m, U_v, U_vs)",
        ),
        assumptions=(
            "Each half of the wall is one faceplate and half of the concrete.",
            "All forces are mean values over a panel of at most two wall thicknesses, one at joints and openings.",
            "The interaction of the out-of-plane shears is checked with the factor 0.75, or 2.00 for ASD, for both kinds of ties.",
        ),
        limitations=(
            "Appendix N9 covers walls with two faceplates in safety-related nuclear structures. Other composite walls have other rules, see mechanical/G-7763.",
            "Buckling of the wall is not in this check. Check the compression alone with G-7784.",
            "Thermal forces belong in the entered forces.",
            "Joints need their own check with larger forces.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC N690-24, Specification for Safety-Related Steel Structures for Nuclear Facilities, October 4, 2024",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section N9.3.6, equations A-N9-26 to A-N9-33",
                note="Interaction of out-of-plane shears and of membrane forces with moments on each notional half. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7784",
            "mechanical/G-7783",
            "mechanical/G-7782",
        ),
        formula=_formula,
    )
)
