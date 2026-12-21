"""mechanical/G-6008 — seismic panel zone of a steel frame joint, GB 50011 8.2.5 and GB 50017 17.2.10."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g6004_gb_panel_zone_shear import VOLUME, strength_factor

CALC_ID = "mechanical/G-6008"
PSI = {"grade_1": 0.7, "grade_2": 0.7, "grade_3": 0.6, "grade_4": 0.6}
SHEAR_YIELD = 0.58
GAMMA_RE = 0.75
THICKNESS_DIVISOR = 90.0
ALPHA_P = {"edge": 0.95, "interior": 0.85}
DUCTILITY = ("I", "II", "III", "IV", "V")

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50011 = Source(
    title="GB/T 50011-2010 (2024 edition), Standard for seismic design of buildings (建筑抗震设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.2.5 items 2 and 3, expressions (8.2.5-3) to (8.2.5-8), with the commentary",
    note="Yield of the panel zone: ψ(M_pb1 + M_pb2)/V_p ≤ (4/3)·f_yv, f_yv = 0.58·f_y, ψ = 0.7 for grades 1 and 2 "
    "and 0.6 for grades 3 and 4; V_p = h_b1·h_c1·t_w (I section), 1.8·h_b1·h_c1·t_w (box), (π/2)·h_b1·h_c1·t_w "
    "(circular tube), with h_b1 and h_c1 between flange mid-thicknesses. For I and box columns also "
    "t_w ≥ (h_b + h_c)/90 and (M_b1 + M_b2)/V_p ≤ (4/3)·f_v/γ_RE with γ_RE = 0.75. The commentary says the panel "
    "dimensions are taken between flange centre lines, so h_b and h_c are taken as h_b1 and h_c1 here. Method cited; "
    "text not reproduced. Checked against a public online copy of GB/T 50011-2010 (2024 edition) on 2026-12-21.",
)

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="17.2.10 item 1, expressions (17.2.10-1) and (17.2.10-2); 12.3.3",
    note="Frame joints with rigid beam-to-column connections, H and box columns, transverse stiffeners level with "
    "the beam flanges at least as thick as the flanges. Member ductility class I or II: α_p(M_pb1 + M_pb2)/V_p ≤ "
    "(4/3)·f_yv, with α_p = 0.95 for edge columns and 0.85 for interior columns. Class III, IV or V: (M_b1 + M_b2)/"
    "V_p ≤ f_ps, M_b from the design earthquake performance combination (17.2.3-1). V_p and f_ps by 12.3.3. f_yv is "
    "taken as 0.58·f_y, the value 17.2.8 gives. Method cited; text not reproduced. Checked against a public online "
    "copy of GB 50017-2017 on 2026-12-21.",
)


def _gb50017(v, ctx):
    kind = v["column_type"]
    if kind == "circular_tube":
        raise CalcError(
            "out_of_scope",
            "GB 50017 clause 17.2.10 covers H and box columns only.",
            hint="Use column_type h_section or box, or code gb50011 for a circular tube column.",
        )
    if v["ductility_class"] is None:
        raise CalcError(
            "missing_input",
            "GB 50017 needs the member ductility class, I to V.",
            hint="Enter ductility_class.",
        )
    volume = VOLUME[kind] * v["beam_depth"] * v["column_depth"] * v["thickness"]
    out = {"panel_volume": volume}
    if v["ductility_class"] in ("I", "II"):
        alpha = ALPHA_P[v["joint_position"]]
        fyv = SHEAR_YIELD * v["yield_strength"]
        stress = alpha * (v["plastic_moment_1"] + v["plastic_moment_2"]) * 1e6 / volume
        out.update(
            yield_ratio=stress / (4.0 / 3.0 * fyv),
            yield_stress=stress,
            shear_yield_strength=fyv,
            moment_factor=alpha,
        )
        worst = out["yield_ratio"]
    else:
        missing = [n for n in ("moment_1", "shear_strength", "panel_slenderness") if v[n] is None]
        if missing:
            raise CalcError(
                "missing_input",
                "Ductility classes III to V check the panel under the performance moments against f_ps.",
                hint="Enter " + ", ".join(missing) + ".",
            )
        lam = v["panel_slenderness"]
        if lam > 1.2:
            raise CalcError(
                "out_of_scope",
                f"λ_n,s = {lam:g} is above 1.2, the end of the range for which 12.3.3 gives f_ps.",
                hint="Thicken the panel zone or add a doubler plate.",
            )
        n = v["axial_ratio"]
        correction = 1.0
        if n > 0.4:
            if lam > 0.8:
                raise CalcError(
                    "out_of_scope",
                    "12.3.3 gives the axial force correction only for λ_n,s up to 0.8.",
                    hint="Reduce λ_n,s to 0.8 or less by thickening the panel zone.",
                )
            correction = math.sqrt(1.0 - n**2)
        fps = strength_factor(lam) * correction * v["shear_strength"]
        m2 = v["moment_2"] if v["moment_2"] is not None else 0.0
        stress = (v["moment_1"] + m2) * 1e6 / volume
        out.update(strength_ratio=stress / fps, design_stress=stress, panel_strength=fps)
        worst = out["strength_ratio"]
    if worst > 1.0:
        ctx.warn(
            "check_fails",
            f"The panel zone is overstressed ({worst:.2f}): thicken the web or add a doubler plate (17.2.10 item 2).",
        )
    return out


def _formula(v, ctx):
    if v["code"] == "gb50017":
        return _gb50017(v, ctx)
    if v["seismic_grade"] is None:
        raise CalcError("missing_input", "GB 50011 needs the seismic grade of the frame.", hint="Enter seismic_grade.")
    kind = v["column_type"]
    volume = VOLUME[kind] * v["beam_depth"] * v["column_depth"] * v["thickness"]
    psi = PSI[v["seismic_grade"]]
    fyv = SHEAR_YIELD * v["yield_strength"]
    yield_stress = psi * (v["plastic_moment_1"] + v["plastic_moment_2"]) * 1e6 / volume
    out = {
        "yield_ratio": yield_stress / (4.0 / 3.0 * fyv),
        "yield_stress": yield_stress,
        "shear_yield_strength": fyv,
        "reduction_factor": psi,
        "panel_volume": volume,
    }
    if kind != "circular_tube":
        t_min = (v["beam_depth"] + v["column_depth"]) / THICKNESS_DIVISOR
        out["minimum_thickness"] = t_min
        out["thickness_ratio"] = t_min / v["thickness"]
        if v["moment_1"] is not None:
            if v["shear_strength"] is None:
                raise CalcError(
                    "missing_input",
                    "The strength check with design moments needs the design shear strength f_v.",
                    hint="Enter shear_strength, or leave out the design moments.",
                )
            m2 = v["moment_2"] if v["moment_2"] is not None else 0.0
            stress = (v["moment_1"] + m2) * 1e6 / volume
            out["strength_ratio"] = stress / (4.0 / 3.0 * v["shear_strength"] / GAMMA_RE)
            out["design_stress"] = stress
        if out["thickness_ratio"] > 1.0:
            ctx.warn(
                "panel_too_thin",
                f"t_w = {v['thickness']:g} mm is below (h_b + h_c)/90 = {t_min:.1f} mm: thicken the web or add a doubler plate (8.3.5).",
            )
    worst = max(out["yield_ratio"], out.get("strength_ratio", 0.0))
    if worst > 1.0:
        ctx.warn("check_fails", f"The panel zone is overstressed ({worst:.2f}): thicken it or add a doubler plate.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic panel zone of a steel frame joint: yield, thickness and strength (GB 50011, GB 50017)",
        version="1.1.0",
        summary=(
            "Checks the column panel zone of a seismic steel moment frame joint by GB 50011 clause 8.2.5: yield "
            "under the beams' full plastic moments with the reduction factor ψ, the minimum web thickness "
            "(h_b + h_c)/90 and the strength under design moments with γ_RE = 0.75, for I, box and circular tube "
            "columns. Option gb50017 applies GB 50017 clause 17.2.10 instead: α_p(M_pb1 + M_pb2)/V_p ≤ (4/3)·f_yv "
            "for member ductility classes I and II, and (M_b1 + M_b2)/V_p ≤ f_ps for classes III to V."
        ),
        keywords=(
            "seismic panel zone",
            "panel zone thickness h/90",
            "GB 50011 panel zone",
            "节点域 抗震",
            "节点域 屈服承载力",
            "节点域 稳定 90",
            "节点域 腹板厚度",
            "GB 50017 17.2.10",
            "节点域 延性等级",
        ),
        inputs=(
            Param(
                "code",
                "Standard: GB 50011 clause 8.2.5, or GB 50017 clause 17.2.10 (performance-based seismic design).",
                kind="choice",
                choices=("gb50011", "gb50017"),
                default="gb50011",
                default_reason="the check of version 1.0.0",
            ),
            Param(
                "seismic_grade",
                "Seismic grade (抗震等级) of the frame; GB 50011 only.",
                kind="choice",
                choices=tuple(PSI),
                required=False,
            ),
            Param(
                "ductility_class",
                "Member ductility class (构件延性等级) I to V; GB 50017 only.",
                kind="choice",
                choices=DUCTILITY,
                required=False,
            ),
            Param(
                "joint_position",
                "Edge or interior column, for α_p of GB 50017.",
                kind="choice",
                choices=tuple(ALPHA_P),
                default="interior",
                default_reason="the more common joint",
            ),
            Param("column_type", "Section of the column.", kind="choice", choices=tuple(VOLUME)),
            Param(
                "beam_depth",
                "Distance between the mid-thicknesses of the beam flanges.",
                unit="mm",
                symbol="h_b1",
                **_POS,
            ),
            Param(
                "column_depth",
                "Distance between the mid-thicknesses of the column flanges, or of the tube wall on a diameter.",
                unit="mm",
                symbol="h_c1",
                **_POS,
            ),
            Param("thickness", "Web thickness of the column in the panel zone.", unit="mm", symbol="t_w", **_POS),
            Param("yield_strength", "Yield strength of the panel steel.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "plastic_moment_1",
                "Full plastic moment of the beam on one side of the panel.",
                unit="kN*m",
                symbol="M_pb1",
                hard_min=0.0,
            ),
            Param(
                "plastic_moment_2",
                "Full plastic moment of the beam on the other side.",
                unit="kN*m",
                symbol="M_pb2",
                default=0.0,
                default_reason="a joint with a beam on one side only",
                hard_min=0.0,
            ),
            Param(
                "moment_1",
                "Design moment of the beam on one side, from the seismic combination.",
                unit="kN*m",
                symbol="M_b1",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "moment_2",
                "Design moment of the beam on the other side, acting in the same sense on the panel.",
                unit="kN*m",
                symbol="M_b2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shear_strength",
                "Design shear strength of the panel steel.",
                unit="MPa",
                symbol="f_v",
                required=False,
                default=None,
                default_reason="needed only for the strength check with design moments",
                **_POS,
            ),
            Param(
                "panel_slenderness",
                "Normalised slenderness λ_n,s of the panel zone by 12.3.3; GB 50017 classes III to V.",
                symbol="λ_n,s",
                required=False,
                **_POS,
            ),
            Param(
                "axial_ratio",
                "Axial force ratio N/(A·f) of the column, for the f_ps correction above 0.4; GB 50017 classes III to V.",
                symbol="n",
                default=0.0,
                default_reason="no correction",
                hard_min=0.0,
                hard_max=0.99,
            ),
        ),  # fmt: skip
        outputs=(
            Output("yield_ratio", "ψ(M_pb1 + M_pb2)/V_p over (4/3)·f_yv.", "1"),
            Output("thickness_ratio", "(h_b + h_c)/90 over t_w (I and box columns).", "1"),
            Output(
                "strength_ratio",
                "(M_b1 + M_b2)/V_p over (4/3)·f_v/γ_RE (I and box columns); for GB 50017 over f_ps.",
                "1",
            ),
            Output("minimum_thickness", "(h_b + h_c)/90.", "mm", "t_w,min"),
            Output(
                "yield_stress", "ψ(M_pb1 + M_pb2)/V_p; α_p(M_pb1 + M_pb2)/V_p for GB 50017.", "MPa", intermediate=True
            ),
            Output("panel_strength", "f_ps by 12.3.3 (GB 50017).", "MPa", "f_ps", intermediate=True),
            Output("moment_factor", "α_p (GB 50017).", "1", "α_p", intermediate=True),
            Output("design_stress", "(M_b1 + M_b2)/V_p.", "MPa", intermediate=True),
            Output("shear_yield_strength", "f_yv = 0.58·f_y.", "MPa", "f_yv", intermediate=True),
            Output("reduction_factor", "ψ for the seismic grade.", "1", "ψ", intermediate=True),
            Output("panel_volume", "V_p.", "mm**3", "V_p", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "ψ·(M_pb1 + M_pb2)/V_p ≤ (4/3)·f_yv,   f_yv = 0.58·f_y",
            "V_p = h_b1·h_c1·t_w (I),  1.8·h_b1·h_c1·t_w (box),  (π/2)·h_b1·h_c1·t_w (tube)",
            "t_w ≥ (h_b + h_c)/90",
            "(M_b1 + M_b2)/V_p ≤ (4/3)·f_v/γ_RE,   γ_RE = 0.75",
            "ψ = 0.7 (grades 1, 2),  0.6 (grades 3, 4)",
            "GB 50017, classes I, II:  α_p·(M_pb1 + M_pb2)/V_p ≤ (4/3)·f_yv",
            "α_p = 0.95 (edge column),  0.85 (interior column)",
            "GB 50017, classes III to V:  (M_b1 + M_b2)/V_p ≤ f_ps",
        ),
        assumptions=(
            "h_b and h_c in the thickness rule are taken between flange centre lines, as the commentary describes.",
            "Moments are entered as magnitudes acting in the same sense on the panel.",
            "For GB 50017, f_yv = 0.58·f_y as defined in 17.2.8, and the transverse stiffeners level with the beam "
            "flanges are at least as thick as the flanges, as 17.2.10 item 1 requires.",
        ),
        limitations=(
            "The thickness and design strength checks apply to I and box columns only, as in item 3 of the clause.",
            "Beams of unequal depth on the two sides are not covered.",
            "The non-seismic panel zone check of GB 50017 is in G-6004.",
        ),
        sources=(GB_50011, GB_50017),
        related=("mechanical/G-6004", "mechanical/G-8502", "mechanical/G-8510"),
        formula=_formula,
    )
)
