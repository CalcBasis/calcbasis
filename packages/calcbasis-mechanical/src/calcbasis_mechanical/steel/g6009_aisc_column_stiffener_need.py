"""mechanical/G-6009 — does a column need stiffeners at a beam flange force? AISC 360 sections J10.1 to J10.5."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import available
from .g5202_aisc_web_local_yielding import yield_length
from .g5203_aisc_web_local_crippling import crippling

CALC_ID = "mechanical/G-6009"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J10 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter J, sections J10.1, J10.2, J10.3, "
    "J10.5 and J10.7",
    publisher="AISC",
    license_status="method_cited",
    section="J10, equations J10-1 to J10-5 and J10-8",
    note="Tensile force: flange local bending R_n = 6.25·F_yf·t_f² (halved within 10t_f of the member end; "
    "φ = 0.90, Ω = 1.67) and web local yielding. Compressive force: web local yielding R_n = F_yw·t_w·(5k + l_b), "
    "or (2.5k + l_b) within d of the end (φ = 1.00, Ω = 1.50); web local crippling R_n = 0.80·t_w²·[1 + "
    "3(l_b/d)(t_w/t_f)^1.5]·√(E·F_yw·t_f/t_w) at d/2 or more from the end, 0.40·t_w²·[...] closer, with "
    "(4l_b/d − 0.2) when l_b/d > 0.2 (φ = 0.75, Ω = 2.00); web compression buckling for a pair of forces "
    "R_n = 24·t_w³·√(E·F_yw)/h, halved within d/2 of the end (φ = 0.90, Ω = 1.67). Where the required strength "
    "exceeds the available strength, stiffeners or doublers are provided for the difference (J10.7, J10.8). "
    "Method cited; text not reproduced. Checked against the text of ANSI/AISC 360-16 (printing of July 7, "
    "2016) on 2026-12-19; the 2022 edition was not read.",
)

NAMES = {1.0: "flange local bending", 2.0: "web local yielding", 3.0: "web local crippling", 4.0: "web buckling"}


def _formula(v, ctx):
    tension = v["force_type"] == "tension"
    pair = v["forces_on_both_flanges"] == "yes"
    d, tw, tf, k, h = v["depth"], v["web_thickness"], v["flange_thickness"], v["k_distance"], v["web_clear_depth"]
    fy, e, lb, end = v["yield_strength"], v["elastic_modulus"], v["loading_length"], v["end_distance"]
    basis = v["design_basis"]
    checks: dict[float, float] = {}
    out: dict[str, float] = {}
    if tension:
        rn = (0.5 if end < 10.0 * tf else 1.0) * 6.25 * fy * tf**2 / 1000.0
        checks[1.0] = available(rn, basis, 0.90, 1.67)
        out["flange_bending_strength"] = checks[1.0]
    rn = fy * tw * yield_length(k, lb, end, d) / 1000.0
    checks[2.0] = available(rn, basis, 1.00, 1.50)
    out["web_yielding_strength"] = checks[2.0]
    if not tension:
        rn, _, _ = crippling(tw, tf, d, lb, fy, e, end)
        checks[3.0] = available(rn / 1000.0, basis, 0.75, 2.00)
        out["web_crippling_strength"] = checks[3.0]
        if pair:
            rn = (0.5 if end < d / 2.0 else 1.0) * 24.0 * tw**3 * math.sqrt(e * fy) / h / 1000.0
            checks[4.0] = available(rn, basis, 0.90, 1.67)
            out["web_buckling_strength"] = checks[4.0]
    elif pair:
        ctx.warn(
            "pair_ignored",
            "Web compression buckling (J10.5) applies only to compressive forces; it is not checked for tension.",
        )
    governing = min(checks, key=checks.get)
    strength = checks[governing]
    required = v["required_strength"]
    deficit = max(0.0, required - strength)
    out.update(
        {
            "available_strength": strength,
            "governing_limit_state": governing,
            "utilization": required / strength,
            "stiffener_force": deficit,
            "stiffeners_required": 1.0 if deficit > 0.0 else 0.0,
        }
    )
    if deficit > 0.0:
        ctx.warn(
            "stiffeners_required",
            f"{NAMES[governing].capitalize()} governs at {strength:.1f} kN, below the required {required:.1f} kN: "
            f"stiffeners or a doubler plate must carry the difference of {deficit:.1f} kN.",
        )
    if governing == 4.0 and deficit > 0.0:
        ctx.warn(
            "full_depth_stiffener",
            "Web compression buckling governs: stiffeners or doublers must extend the full depth of the web (J10.5).",
        )
    return out


def _p(name, description, unit, symbol, **k):
    return Param(name, description, unit=unit, symbol=symbol, **_POS, **k)


register(
    Calculation(
        id=CALC_ID,
        name="Column stiffener check at beam flange forces (AISC 360 J10)",
        version="1.0.0",
        summary=(
            "Checks a wide-flange column where a beam flange (or moment plate) delivers a concentrated force, by "
            "AISC 360 section J10: flange local bending and web local yielding for a tensile force, web local "
            "yielding, web local crippling and, for forces on both flanges, web compression buckling for a "
            "compressive force. Reports the governing strength and the force that stiffeners must carry."
        ),
        keywords=(
            "AISC 360",
            "J10",
            "column stiffeners",
            "continuity plates",
            "moment connection",
            "flange local bending",
            "web local yielding",
            "web crippling",
            "web compression buckling",
            "LRFD",
            "ASD",
            "美标",
            "柱加劲肋",
            "连续板",
            "刚接节点",
            "集中力",
        ),
        inputs=(
            Param(
                "force_type",
                "tension: the beam flange pulls on the column flange. compression: it pushes.",
                kind="choice",
                choices=("tension", "compression"),
            ),
            Param(
                "forces_on_both_flanges",
                "yes: equal compressive forces reach both column flanges at the same level (beams on both "
                "sides), so web compression buckling (J10.5) is checked. no: a single flange is loaded.",
                kind="choice",
                choices=("yes", "no"),
            ),
            _p(
                "required_strength",
                "Required concentrated force from the beam flange (P_uf for LRFD, P_af for ASD).",
                "kN",
                "R_r",
            ),
            _p("depth", "Column depth.", "mm", "d"),
            _p("web_thickness", "Column web thickness.", "mm", "t_w"),
            _p("flange_thickness", "Column flange thickness.", "mm", "t_f"),
            _p(
                "k_distance",
                "Distance k from the outer face of the column flange to the web toe of the fillet.",
                "mm",
                "k",
            ),
            _p("web_clear_depth", "Clear web depth h (between flanges less the fillets for rolled shapes).", "mm", "h"),
            _p(
                "loading_length",
                "Length of bearing l_b along the column: the beam flange or plate thickness plus its welds.",
                "mm",
                "l_b",
            ),
            Param(
                "end_distance",
                "Distance from the force to the nearer end of the column (a large value for a force away from "
                "the ends).",
                unit="mm",
                symbol="x",
                hard_min=0.0,
            ),
            _p(
                "yield_strength",
                "Specified minimum yield stress of the column. No default: it depends on the steel.",
                "MPa",
                "F_y",
            ),
            Param(
                "design_basis",
                "LRFD: φ·R_n, to compare with factored loads. ASD: R_n/Ω, to compare with service loads. No "
                "default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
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
        ),
        outputs=(
            Output("available_strength", "Smallest available strength of the limit states checked.", "kN", "R_c"),
            Output("utilization", "R_r/R_c.", "1"),
            Output(
                "stiffener_force",
                "Force that stiffeners or doublers must carry, R_r − R_c (zero if none).",
                "kN",
                "R_st",
            ),
            Output("stiffeners_required", "1 when the column needs stiffeners or doublers, otherwise 0.", "1"),
            Output(
                "governing_limit_state",
                "1 = flange local bending, 2 = web local yielding, 3 = web local crippling, 4 = web compression "
                "buckling.",
                "1",
            ),
            Output(
                "flange_bending_strength",
                "Available strength for flange local bending (tension).",
                "kN",
                intermediate=True,
            ),
            Output("web_yielding_strength", "Available strength for web local yielding.", "kN", intermediate=True),
            Output(
                "web_crippling_strength",
                "Available strength for web local crippling (compression).",
                "kN",
                intermediate=True,
            ),
            Output(
                "web_buckling_strength",
                "Available strength for web compression buckling (forces on both flanges).",
                "kN",
                intermediate=True,
            ),
        ),
        formulas=(
            "flange local bending: R_n = 6.25·F_yf·t_f²",
            "within 10·t_f of the end: R_n × 0.5",
            "web local yielding: R_n = F_yw·t_w·(5k + l_b)",
            "within d of the end: R_n = F_yw·t_w·(2.5k + l_b)",
            "web crippling, d/2 or more from the end:",
            "R_n = 0.80·t_w²·[1 + 3·(l_b/d)·(t_w/t_f)^1.5]·√(E·F_yw·t_f/t_w)",
            "within d/2 of the end: 0.40 in place of 0.80",
            "and, when l_b/d > 0.2, (4·l_b/d − 0.2) in place of 3·(l_b/d)",
            "web compression buckling: R_n = 24·t_w³·√(E·F_yw)/h",
            "within d/2 of the end: R_n × 0.5",
            "φ = 0.90, 1.00, 0.75, 0.90; Ω = 1.67, 1.50, 2.00, 1.67",
            "R_st = R_r − min(R_c) when positive",
        ),
        assumptions=(
            "The column is a wide-flange shape with flange and web of the same steel; Q_f = 1.0.",
            "Flange local bending is checked even when the loading length across the flange is under 0.15·b_f, "
            "where J10.1 would let it be skipped; use G-5201 for that case.",
        ),
        limitations=(
            "Web sidesway buckling (J10.4) concerns beams, not columns at moment connections; see G-5204.",
            "Panel-zone shear (J10.6) is a separate check; see G-6001.",
            "Stiffener sizing is in G-6006.",
            "AISC 360-22 was not read; check the edition your project uses.",
        ),
        sources=(AISC_J10,),
        related=(
            "mechanical/G-6006",
            "mechanical/G-5201",
            "mechanical/G-5202",
            "mechanical/G-5203",
            "mechanical/G-5205",
            "mechanical/G-6001",
        ),
        formula=_formula,
    )
)
