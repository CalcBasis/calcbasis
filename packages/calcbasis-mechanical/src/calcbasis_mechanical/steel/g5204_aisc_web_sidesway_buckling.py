"""mechanical/G-5204 — web sidesway buckling under a compressive concentrated force, AISC 360 section J10.4."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import BASIS, REQUIRED, finish

CALC_ID = "mechanical/G-5204"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J10_4 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter J, section J10.4 "
    "(web sidesway buckling)",
    publisher="AISC",
    license_status="method_cited",
    section="J10.4, equations J10-6 and J10-7",
    note="With ρ = (h/t_w)/(L_b/b_f). Compression flange restrained against rotation and ρ ≤ 2.3: "
    "R_n = C_r·t_w³·t_f/h²·(1 + 0.4ρ³). Not restrained and ρ ≤ 1.7: R_n = C_r·t_w³·t_f/h²·(0.4ρ³). Above "
    "those values of ρ the limit state does not apply. C_r = 6.6×10⁶ MPa (960,000 ksi) when the required "
    "moment at the force is below the yield moment (M_u < M_y, or 1.5·M_a < M_y), and 3.3×10⁶ MPa "
    "(480,000 ksi) otherwise. φ = 0.85, Ω = 1.76. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-19; the 2022 "
    "edition was not read.",
)

CR = {"below_yield": 6.6e6, "at_or_above_yield": 3.3e6}
LIMITS = {"restrained": 2.3, "unrestrained": 1.7}


def sidesway(tw, tf, h, lb, bf, restraint, moment):
    """(ρ, limit on ρ, R_n in N or None when the limit state does not apply)."""
    rho = (h / tw) / (lb / bf)
    limit = LIMITS[restraint]
    if rho > limit:
        return rho, limit, None
    bracket = (1.0 if restraint == "restrained" else 0.0) + 0.4 * rho**3
    return rho, limit, CR[moment] * tw**3 * tf / h**2 * bracket


def _formula(v, ctx):
    rho, limit, rn = sidesway(
        v["web_thickness"],
        v["flange_thickness"],
        v["web_clear_depth"],
        v["unbraced_length"],
        v["flange_width"],
        v["flange_restraint"],
        v["moment_level"],
    )
    out = {"slenderness_ratio": rho, "ratio_limit": limit, "applies": 0.0 if rn is None else 1.0}
    out["cr_factor"] = CR[v["moment_level"]]
    if rn is None:
        ctx.warn(
            "limit_state_not_applicable",
            f"(h/t_w)/(L_b/b_f) = {rho:.2f} exceeds {limit}: web sidesway buckling does not apply.",
        )
        return out
    out["nominal_strength"] = rn / 1000.0
    return finish(out, v, ctx, 0.85, 1.76)


register(
    Calculation(
        id=CALC_ID,
        name="Web sidesway buckling under a compressive concentrated force (AISC 360 J10.4)",
        version="1.0.0",
        summary=(
            "Strength of a web against sidesway buckling by AISC 360 section J10.4, for a compressive "
            "concentrated force where the loaded compression flange and the tension flange are not held "
            "against moving sideways relative to each other at the force. The result depends on "
            "(h/t_w)/(L_b/b_f) and on whether the compression flange is restrained against rotation; above "
            "2.3 (restrained) or 1.7 (not restrained) the limit state does not apply. φ = 0.85 and Ω = 1.76."
        ),
        keywords=(
            "AISC 360 J10.4",
            "web sidesway buckling",
            "tension flange lateral movement under point load",
            "concentrated load unbraced tension flange",
            "Cr 960000 ksi",
            "LRFD",
            "ASD",
            "美标",
            "腹板侧移屈曲",
            "集中压力",
            "受拉翼缘侧移",
        ),
        inputs=(
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param("flange_thickness", "Thickness of the flange.", unit="mm", symbol="t_f", **_POS),
            Param(
                "web_clear_depth",
                "Clear distance between flanges less the fillets for a rolled shape; for a built-up shape the "
                "clear distance between flanges (welded) or between lines of fasteners.",
                unit="mm",
                symbol="h",
                **_POS,
            ),
            Param(
                "unbraced_length",
                "Largest laterally unbraced length along either flange at the point of load.",
                unit="mm",
                symbol="L_b",
                **_POS,
            ),
            Param("flange_width", "Width of the flange.", unit="mm", symbol="b_f", **_POS),
            Param(
                "flange_restraint",
                "restrained: the loaded compression flange is restrained against rotation. unrestrained: it is not.",
                kind="choice",
                choices=("restrained", "unrestrained"),
            ),
            Param(
                "moment_level",
                "below_yield: the required moment at the force is below the yield moment (M_u < M_y for LRFD, "
                "1.5·M_a < M_y for ASD). at_or_above_yield: otherwise.",
                kind="choice",
                choices=("below_yield", "at_or_above_yield"),
            ),
            BASIS,
            REQUIRED,
        ),
        outputs=(
            Output("available_strength", "φ·R_n (LRFD) or R_n/Ω (ASD), when the limit state applies.", "kN", "R_c"),
            Output("nominal_strength", "Nominal strength, when the limit state applies.", "kN", "R_n"),
            Output("utilization", "R_r/R_c, when the required strength is given.", "1"),
            Output("applies", "1 when the limit state applies, 0 when it does not.", "1"),
            Output("slenderness_ratio", "(h/t_w)/(L_b/b_f).", "1", "ρ", intermediate=True),
            Output("ratio_limit", "2.3 (restrained) or 1.7 (not restrained).", "1", intermediate=True),
            Output("cr_factor", "C_r.", "MPa", "C_r", intermediate=True),
        ),
        formulas=(
            "ρ = (h/t_w)/(L_b/b_f)",
            "Restrained flange, ρ ≤ 2.3: R_n = C_r·t_w³·t_f/h²·(1 + 0.4·ρ³)",
            "Unrestrained flange, ρ ≤ 1.7: R_n = C_r·t_w³·t_f/h²·(0.4·ρ³)",
            "C_r = 6.6×10⁶ MPa below the yield moment, 3.3×10⁶ MPa otherwise",
            "R_c = 0.85·R_n (LRFD) or R_n/1.76 (ASD)",
        ),
        assumptions=(
            "A single compressive concentrated force; the two flanges are free to move sideways relative to "
            "each other at the force. Where that movement is prevented this limit state does not arise.",
        ),
        limitations=(
            "When the strength is exceeded, AISC 360 calls for lateral bracing at the tension flange or "
            "stiffeners or a doubler (restrained flange), or lateral bracing at both flanges (unrestrained "
            "flange); their design is not covered.",
            "Whether the flange is adequately restrained is for the user to judge (AISC 360 Appendix 6).",
        ),
        sources=(AISC_J10_4,),
        related=("mechanical/G-5202", "mechanical/G-5203", "mechanical/G-5205"),
        formula=_formula,
    )
)
