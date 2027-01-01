"""mechanical/G-7739 — stainless steel bolt in shear, tension and slip, AISC 370-25 section J3."""

from __future__ import annotations

from math import pi

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7739"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    lrfd, hard = v["design_method"] == "LRFD", v["bolt_steel"] == "precipitation_hardening"
    phi, omega = (0.67, 2.25) if hard else (0.75, 2.0)
    use = phi if lrfd else 1.0 / omega
    diameter, fu = v["bolt_diameter"], v["tensile_strength"]
    area = pi * diameter**2 / 4.0
    if v["threads"] == "in_shear_plane":
        share = 0.45 if fu <= 825.0 else 0.40
    else:
        share = 0.56 if fu <= 825.0 else 0.50
    pattern, filler = v["pattern_length"], v["filler_thickness"]
    if pattern is not None and pattern > 950.0:
        share *= 0.833
        ctx.warn("long_joint", "The bolt pattern is longer than 950 mm. The shear stress is reduced to 83.3 %.")
    packing = 1.0
    if filler is not None and filler > 6.0:
        packing = max(1.0 - 0.0154 * (filler - 6.0), 0.85)
    shear_stress, tension_stress = share * fu, 0.75 * fu
    planes = v["shear_planes"]
    shear_n = shear_stress * area * planes * packing / 1e3
    tension_n = tension_stress * area / 1e3
    out = {
        "shear_strength": use * shear_n,
        "tension_strength": use * tension_n,
        "nominal_shear": shear_n,
        "nominal_tension": tension_n,
        "shear_stress": shear_stress,
        "tension_stress": tension_stress,
        "body_area": area,
        "filler_factor": packing,
    }
    shear, tension = v["shear"], v["tension"]
    uses = []
    if shear > 0.0:
        out["shear_use"] = shear / out["shear_strength"]
        uses.append(out["shear_use"])
    if tension > 0.0:
        acting = shear * 1e3 / (area * planes * packing)
        limit = min(1.3 * tension_stress - tension_stress * acting / (use * shear_stress), tension_stress)
        out["reduced_tension_strength"] = use * max(limit, 0.0) * area / 1e3
        if limit <= 0.0:
            ctx.warn("no_tension_left", "The shear uses up the bolt. No strength is left for the tension.")
        else:
            out["tension_use"] = tension / out["reduced_tension_strength"]
            uses.append(out["tension_use"])
    if v["slip_class"] != "none":
        if hard:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: slip-critical joints are only for austenitic and duplex bolts. No result is returned.",
                hint="Choose austenitic_or_duplex, or slip_class none.",
            )
        if v["bolt_yield_strength"] is None or v["stress_area"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the yield strength or the tensile stress area of the bolt is missing. No result is returned.",
                hint="Enter bolt_yield_strength and stress_area.",
            )
        if not 550.0 <= v["bolt_yield_strength"] <= 900.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: bolts of slip-critical joints need a yield strength from 550 to 900 MPa. No result is returned.",
                hint="Use a stronger bolt, or design a bearing-type joint.",
            )
        if v["stress_area"] >= area:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the tensile stress area is not below the body area. No result is returned.",
                hint="Enter the area for one bolt in mm^2.",
            )
        pretension = 0.7 * v["bolt_yield_strength"] * v["stress_area"] / 1e3
        friction = {"SSB": 0.20, "SSC": 0.40, "SSD": 0.50}[v["slip_class"]]
        phi_s, omega_s = {
            "standard": (1.0, 1.5),
            "oversized_or_short_slot_parallel": (0.85, 1.76),
            "long_slot": (0.70, 2.14),
        }[v["hole_type"]]
        clamp = max(1.0 - (1.0 if lrfd else 1.5) * tension / pretension, 0.0)
        slip = friction * (0.85 if v["fillers"] == "two_or_more" else 1.0) * pretension * planes * clamp
        out |= {
            "pretension": pretension,
            "slip_resistance": slip * (phi_s if lrfd else 1.0 / omega_s),
            "clamping_factor": clamp,
        }
        if shear > 0.0 and slip > 0.0:
            out["slip_use"] = shear / out["slip_resistance"]
            uses.append(out["slip_use"])
        elif shear > 0.0:
            ctx.warn("no_clamping_left", "The tension takes away all of the clamping force. The joint slips.")
    if uses and max(uses) > 1.0:
        ctx.warn("strength_exceeded", "A force on the bolt is above its strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stainless steel bolt: shear, tension, combined forces and slip (AISC 370-25)",
        version="1.0.0",
        summary="Strength of one austenitic, duplex or precipitation hardening stainless steel bolt in shear and tension, both together, and the slip resistance of a pretensioned bolt, ANSI/AISC 370-25 section J3.",
        keywords=(
            "AISC 370",
            "stainless steel connection",
            "不锈钢连接 美标",
            "stainless bolt shear strength",
            "stainless bolt tension strength",
            "ASTM F593 bolt strength",
            "stainless slip critical bolt",
            "stainless bolt pretension",
            "combined tension and shear stainless bolt",
            "AISC 370 J3",
            "不锈钢螺栓 抗剪",
            "不锈钢螺栓 抗拉",
            "不锈钢 摩擦型 高强螺栓",
        ),
        inputs=(
            Param(
                "bolt_steel",
                "austenitic_or_duplex: normal stainless bolts. precipitation_hardening: high-strength bolts of this kind of steel.",
                kind="choice",
                choices=("austenitic_or_duplex", "precipitation_hardening"),
                default="austenitic_or_duplex",
                default_reason="Most stainless bolts.",
            ),
            Param("bolt_diameter", "Nominal diameter of the bolt.", unit="mm", symbol="d", **_POS, metric_thread=True),
            Param(
                "tensile_strength",
                "Specified minimum tensile strength of the bolt from its standard.",
                unit="MPa",
                symbol="F_u",
                **_POS,
            ),
            Param(
                "threads",
                "in_shear_plane: threads are not excluded from the shear planes. excluded: only the shank is in the shear planes.",
                kind="choice",
                choices=("in_shear_plane", "excluded"),
                default="in_shear_plane",
                default_reason="Safe. Many stainless bolts are threaded over their full length.",
            ),
            Param(
                "shear_planes",
                "Number of shear or slip planes.",
                unit="1",
                symbol="n_s",
                whole=True,
                default=1,
                default_reason="Single shear.",
                hard_max=4,
                **_POS,
            ),
            Param(
                "pattern_length",
                "End-loaded joint: length of the bolt pattern along the force.",
                unit="mm",
                symbol="L_j",
                required=False,
                **_POS,
            ),
            Param(
                "filler_thickness",
                "Total thickness of loose fillers that the bolt passes through.",
                unit="mm",
                symbol="t_fl",
                required=False,
                **_POS,
            ),
            Param(
                "design_method",
                "LRFD or ASD. The forces must be of this method.",
                kind="choice",
                choices=("LRFD", "ASD"),
                default="LRFD",
                default_reason="Common in new designs.",
            ),
            Param(
                "shear",
                "Required shear force of one bolt, for all planes.",
                unit="kN",
                symbol="V_r",
                hard_min=0.0,
                default=0.0,
                default_reason="Only the strengths are wanted.",
            ),
            Param(
                "tension",
                "Required tension of one bolt, with prying.",
                unit="kN",
                symbol="T_r",
                hard_min=0.0,
                default=0.0,
                default_reason="No tension.",
            ),
            Param(
                "slip_class",
                "Slip-critical joint: surface class SSB, SSC or SSD of the grit blasted surfaces. none: bearing-type joint.",
                kind="choice",
                choices=("none", "SSB", "SSC", "SSD"),
                default="none",
                default_reason="Bearing-type joint.",
            ),
            Param(
                "hole_type",
                "For slip. standard: standard holes and short slots across the force. oversized_or_short_slot_parallel. long_slot.",
                kind="choice",
                choices=("standard", "oversized_or_short_slot_parallel", "long_slot"),
                default="standard",
                default_reason="Most joints.",
            ),
            Param(
                "fillers",
                "For slip: number of fillers between the connected parts.",
                kind="choice",
                choices=("none_or_one", "two_or_more"),
                default="none_or_one",
                default_reason="Most joints.",
            ),
            Param(
                "bolt_yield_strength",
                "For slip: specified minimum yield strength of the bolt.",
                unit="MPa",
                symbol="F_yb",
                required=False,
                **_POS,
            ),
            Param(
                "stress_area",
                "For slip: net tensile area of the bolt.",
                unit="mm^2",
                symbol="A_s",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "shear_strength",
                "Available shear strength of the bolt for all planes, by the chosen method.",
                "kN",
                "V_c",
            ),
            Output("tension_strength", "Available tensile strength without shear.", "kN", "T_c"),
            Output(
                "reduced_tension_strength", "Available tensile strength together with the shear force.", "kN", "T_cr"
            ),
            Output("slip_resistance", "Available slip resistance.", "kN", "R_s"),
            Output("shear_use", "Shear over strength.", "1", "U_v"),
            Output("tension_use", "Tension over the strength with shear.", "1", "U_t"),
            Output("slip_use", "Shear over slip resistance.", "1", "U_s"),
            Output("nominal_shear", "Nominal shear strength.", "kN", "V_n"),
            Output("nominal_tension", "Nominal tensile strength.", "kN", "T_n"),
            Output("pretension", "Least pretension of the bolt.", "kN", "T_b"),
            Output("clamping_factor", "Part of the clamping force left under tension.", "1", "k_sc"),
            Output("shear_stress", "Nominal shear stress.", "MPa", "F_nv", intermediate=True),
            Output("tension_stress", "Nominal tensile stress.", "MPa", "F_nt", intermediate=True),
            Output("body_area", "Area of the unthreaded body.", "mm^2", "A_b", intermediate=True),
            Output("filler_factor", "Factor for loose fillers.", "1", "k_f", intermediate=True),
        ),
        formulas=(
            "A_b = π·d²/4, F_nt = 0.75·F_u",
            "F_nv = c·F_u; F_u ≤ 825 MPa: c = 0.45 (threads in the plane), 0.56 (excluded)",
            "F_u > 825 MPa: c = 0.40, 0.50; L_j > 950 mm: 83.3 % of c",
            "V_n = F_nv·A_b·n_s·k_f, T_n = F_nt·A_b",
            "k_f = 1 − 0.0154·(t_fl − 6) ≥ 0.85 for t_fl > 6 mm",
            "V_c = φ·V_n or V_n/Ω, T_c = φ·T_n or T_n/Ω, φ = 0.75, Ω = 2.00",
            "precipitation hardening: φ = 0.67, Ω = 2.25",
            "f_v = V_r/(A_b·n_s·k_f), F'_nt = 1.3·F_nt − F_nt·f_v/(φ·F_nv) ≤ F_nt",
            "T_cr = φ·F'_nt·A_b (ASD: 1/Ω for φ in both)",
            "T_b = 0.7·F_yb·A_s, k_sc = 1 − α·T_r/T_b ≥ 0, α = 1 (LRFD), 1.5 (ASD)",
            "R_s = φ_s·μ·h_f·T_b·n_s·k_sc, μ = 0.20, 0.40, 0.50 (SSB, SSC, SSD), h_f = 1 or 0.85",
            "φ_s, Ω_s = 1.00, 1.50 (standard); 0.85, 1.76 (oversized); 0.70, 2.14 (long slot)",
        ),
        assumptions=(
            "All bolts of the joint carry the same force.",
            "The factor for loose fillers is also used in the check with tension.",
        ),
        limitations=(
            "Check bearing and tearout of the plates with mechanical/G-7740.",
            "A slip-critical joint must also pass the checks as a bearing-type joint.",
            "Tightening must be qualified by tests. Stainless bolts can gall and seize.",
            "Carbon steel or galvanized bolts must not be used with stainless parts.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections J3.6 to J3.9 and J5.3, equations J3-1 to J3-6, Tables J3.4 and J3.5",
                note="Bolt strengths, interaction, slip and fillers. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7740",
            "mechanical/G-7742",
            "mechanical/G-7741",
        ),
        formula=_formula,
    )
)
