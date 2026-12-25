"""mechanical/G-3011 — flexural strength of unsymmetrical shapes, AISC 360 section F12."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import BASIS, available

CALC_ID = "mechanical/G-3011"
YES_NO = ("no", "yes")
LIMIT_STATES = ("yielding", "lateral_torsional_buckling", "local_buckling")
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_F12 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter F, sections F1 and F12 "
    "(unsymmetrical shapes)",
    publisher="AISC",
    license_status="method_cited",
    section="F1(1) (φ_b = 0.90, Ω_b = 1.67); F12, equations F12-1 to F12-4 and the user notes",
    note="F12 applies to all unsymmetrical shapes except single angles. M_n = F_n·S_min (F12-1), S_min the "
    "minimum elastic section modulus about the axis of bending; yielding F_n = F_y (F12-2); "
    "lateral-torsional buckling F_n = F_cr ≤ F_y (F12-3) and local buckling F_n = F_cr ≤ F_y (F12-4), "
    "each F_cr determined by analysis. User note: for Z-shaped members F_cr may be taken as 0.5 F_cr of "
    "a channel with the same flange and web properties; Appendix 1.3 is offered as a less conservative "
    "alternative. Method cited; text not reproduced. Checked against the text of ANSI/AISC 360-22 "
    "(August 1, 2022, as revised in January 2025) on 2026-12-25.",
)


def _formula(v, ctx):
    fy, s_min = v["yield_strength"], v["min_section_modulus"]
    candidates = {"yielding": fy}
    ltb = v["ltb_critical_stress"]
    if ltb is not None:
        if v["z_shape"] == "yes":
            ltb *= 0.5
        candidates["lateral_torsional_buckling"] = min(ltb, fy)
    elif v["z_shape"] == "yes":
        ctx.warn("z_shape_ignored", "z_shape only scales the lateral-torsional buckling stress, which was not given.")
    if v["local_critical_stress"] is not None:
        candidates["local_buckling"] = min(v["local_critical_stress"], fy)
    if len(candidates) == 1:
        ctx.warn(
            "yielding_only",
            "No critical stresses were given: only yielding is checked, which is unconservative unless "
            "buckling is prevented.",
        )
    governing = min(candidates, key=lambda k: (candidates[k], LIMIT_STATES.index(k)))
    fn = candidates[governing]
    mn = fn * s_min / 1e6
    out = {
        "nominal_moment": mn,
        "nominal_stress": fn,
        "governing_limit_state": float(LIMIT_STATES.index(governing) + 1),
        "available_moment": available(mn, v["design_basis"], 0.90, 1.67),
    }
    if ltb is not None:
        out["ltb_stress_used"] = candidates["lateral_torsional_buckling"]
    if v["required_moment"] is not None:
        out["utilization"] = v["required_moment"] / out["available_moment"]
        if out["utilization"] > 1.0 + 1e-12:
            ctx.warn("strength_exceeded", f"M_r is {out['utilization']:.2f} times the available moment.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flexural strength of unsymmetrical shapes (AISC 360 F12)",
        version="1.1.0",
        summary=(
            "Nominal and available flexural strength of an unsymmetrical shape other than a single angle "
            "(Z sections, unequal-flange built-up sections, cranked plates) by AISC 360 section F12: "
            "M_n = F_n·S_min with F_n the least of F_y and the lateral-torsional and local buckling stresses "
            "found by analysis, each capped at F_y. For Z shapes the channel F_cr can be halved as the user "
            "note suggests. φ_b = 0.90, Ω_b = 1.67."
        ),
        keywords=(
            "AISC 360 F12",
            "unsymmetrical shape",
            "unsymmetric section",
            "Z section",
            "Z shape",
            "minimum section modulus",
            "Smin",
            "flexural strength",
            "LRFD",
            "ASD",
            "美标",
            "不对称截面",
            "Z 形截面",
            "受弯承载力",
        ),
        inputs=(
            Param(
                "yield_strength",
                "Specified minimum yield stress F_y.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "min_section_modulus",
                "Minimum elastic section modulus S_min about the axis of bending.",
                unit="mm**3",
                symbol="S_min",
                **_POS,
            ),
            Param(
                "ltb_critical_stress",
                "Lateral-torsional buckling stress F_cr from analysis (optional). For a Z shape, give the F_cr of "
                "a channel with the same flanges and web and set z_shape = yes.",
                unit="MPa",
                symbol="F_cr,LTB",
                required=False,
                **_POS,
            ),
            Param(
                "local_critical_stress",
                "Local buckling stress F_cr from analysis (optional).",
                unit="MPa",
                symbol="F_cr,LB",
                required=False,
                **_POS,
            ),
            Param(
                "z_shape",
                "yes: the member is Z-shaped and ltb_critical_stress is that of the matching channel, so it is "
                "halved (F12 user note).",
                kind="choice",
                choices=YES_NO,
                default="no",
                default_reason="the stress given is for the member itself",
            ),
            BASIS,
            Param(
                "required_moment",
                "Required flexural strength M_r on the same basis (optional).",
                unit="kN*m",
                symbol="M_r",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_moment", "φ_b·M_n (LRFD) or M_n/Ω_b (ASD).", "kN*m", "M_c"),
            Output("nominal_moment", "M_n = F_n·S_min.", "kN*m", "M_n"),
            Output("utilization", "M_r/M_c, when M_r is given.", "1"),
            Output("nominal_stress", "F_n, the least of the limit-state stresses.", "MPa", "F_n", intermediate=True),
            Output(
                "governing_limit_state",
                "1 = yielding, 2 = lateral-torsional buckling, 3 = local buckling.",
                "1",
                intermediate=True,
            ),
            Output("ltb_stress_used", "F_cr,LTB after the Z-shape factor and the F_y cap.", "MPa", intermediate=True),
        ),
        formulas=(
            "M_n = F_n·S_min   (F12-1)",
            "Yielding: F_n = F_y   (F12-2)",
            "Lateral-torsional buckling: F_n = F_cr ≤ F_y   (F12-3)",
            "Local buckling: F_n = F_cr ≤ F_y   (F12-4)",
            "Z shapes: F_cr,LTB = 0.5·F_cr of the matching channel (user note)",
            "M_c = 0.90·M_n (LRFD) or M_n/1.67 (ASD)",
        ),
        assumptions=("The buckling stresses come from an analysis by the user; the code gives no formula for them.",),
        limitations=(
            "Single angles are covered by section F10, not here.",
            "Appendix 1.3 (inelastic analysis) can give a higher strength and is not used.",
        ),
        sources=(AISC_F12,),
        related=("mechanical/G-3001", "mechanical/G-3013"),
        formula=_formula,
    )
)
