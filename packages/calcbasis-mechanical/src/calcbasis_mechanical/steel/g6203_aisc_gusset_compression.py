"""mechanical/G-6203 — compressive strength of a gusset plate on its Whitmore section, AISC 360 J4.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2101_aisc_flexural_buckling import AISC_E3, critical_stress
from .g5201_aisc_flange_local_bending import BASIS, available

CALC_ID = "mechanical/G-6203"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J4_4 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, section J4.4 and commentary J4.1, J4.4",
    publisher="AISC",
    license_status="method_cited",
    section="J4.4, equation J4-6; commentary J4.1 and J4.4",
    note="Connecting elements in compression: for L_c/r ≤ 25, P_n = F_y·A_g (J4-6), φ = 0.90, Ω = 1.67; for "
    "L_c/r > 25 chapter E applies, with L_c = K·L. The user note says K for connecting elements depends "
    "on the end restraint and need not be unity. The commentary names the Whitmore section for the "
    "stress spread, says L and K of a corner gusset are hard to establish (Dowswell 2006, not read) and "
    "that L_c/r of a compact gusset can be taken as 25 or less. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on "
    "2026-12-25.",
)
SPREAD = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准), commentary to 12.2.2",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="Commentary 12.2.2 (stress spread angle of the effective width method)",
    note="The effective width spreads the member force at an angle θ from the connection; θ = 27° fitted tests "
    "best and θ = 30° (ratio 106.8 %) is adopted because most other countries use 30°. Used here for the "
    "Whitmore width l_w = w + 2·L_conn·tan 30°. Checked against a public online copy of the text of "
    "GB 50017-2017 on 2026-12-20.",
)


def whitmore_width(group_width: float, connection_length: float, angle_deg: float = 30.0) -> float:
    """l_w = w + 2·L·tan θ."""
    return group_width + 2.0 * connection_length * math.tan(math.radians(angle_deg))


def _formula(v, ctx):
    t, fy, e = v["thickness"], v["yield_strength"], v["elastic_modulus"]
    lw = v["whitmore_width"]
    if lw is None:
        missing = [n for n in ("group_width", "connection_length") if v[n] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs whitmore_width, or group_width and connection_length to find it.",
                hint="Enter " + ", ".join(missing) + ", or the Whitmore width directly.",
            )
        lw = whitmore_width(v["group_width"], v["connection_length"])
    if v["available_width"] is not None and v["available_width"] < lw:
        lw = v["available_width"]
        ctx.warn("whitmore_width_limited", "The Whitmore width runs past the gusset edge; the plate width is used.")
    area = lw * t
    r = t / math.sqrt(12.0)
    lc = v["effective_length_factor"] * v["unbraced_length"]
    slenderness = lc / r
    if slenderness <= 25.0:
        fcr, rule = fy, 1.0
    else:
        fe, fcr, _ = critical_stress(fy, e, slenderness)
        rule = 2.0
        if slenderness > 200.0:
            ctx.warn("very_slender", f"L_c/r = {slenderness:.0f} > 200; the plate is very slender.")
    pn = fcr * area / 1000.0
    out = {
        "nominal_strength": pn,
        "available_strength": available(pn, v["design_basis"], 0.90, 1.67),
        "whitmore_width_used": lw,
        "area": area,
        "radius_of_gyration": r,
        "slenderness": slenderness,
        "critical_stress": fcr,
        "rule": rule,
    }
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / out["available_strength"]
        if out["utilization"] > 1.0 + 1e-12:
            ctx.warn("strength_exceeded", f"P_r is {out['utilization']:.2f} times the available strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gusset plate in compression on the Whitmore section (AISC 360 J4.4)",
        version="1.1.0",
        summary=(
            "Compressive strength of a gusset or other connecting plate by AISC 360 section J4.4: the area is "
            "the Whitmore width (the connection width spread at 30° over the connection length, or entered) "
            "times the thickness, r = t/√12 and L_c = K·L. P_n = F_y·A_g when L_c/r ≤ 25, otherwise chapter E "
            "(E3). φ = 0.90, Ω = 1.67. K and L come from the user, since the code leaves them to judgement."
        ),
        keywords=(
            "AISC 360 J4.4",
            "gusset plate compression",
            "gusset buckling",
            "Whitmore section",
            "Whitmore width",
            "connecting element compression",
            "bracing connection",
            "LRFD",
            "ASD",
            "美标",
            "节点板受压",
            "节点板稳定",
            "Whitmore 有效宽度",
        ),
        inputs=(
            Param(
                "yield_strength",
                "Specified minimum yield stress F_y of the plate.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural plate steels lie in this range.",
                **_POS,
            ),
            Param("thickness", "Gusset thickness t.", unit="mm", symbol="t", **_POS),
            Param(
                "whitmore_width",
                "Whitmore width l_w, if already known (optional).",
                unit="mm",
                symbol="l_w",
                required=False,
                **_POS,
            ),
            Param(
                "group_width",
                "Width w of the bolt group or weld across the force (gauge between outer bolt "
                "lines, or the member width for welds).",
                unit="mm",
                symbol="w",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "connection_length",
                "Length L_conn of the connection along the force, first to last bolt row or weld length.",
                unit="mm",
                symbol="L_conn",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "available_width",
                "Width of the gusset on the Whitmore line, to cap l_w (optional).",
                unit="mm",
                symbol="b_g",
                required=False,
                **_POS,
            ),
            Param(
                "unbraced_length",
                "Buckling length L of the plate, e.g. from the end of the connection to the "
                "nearest weld or bolt line along the force.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
            ),
            Param(
                "effective_length_factor",
                "Effective length factor K.",
                symbol="K",
                default=1.0,
                default_reason="no end restraint assumed; the J4.4 user note says K need not be unity",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=2.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity E.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="AISC 360 value for steel",
                **_POS,
            ),
            BASIS,
            Param(
                "required_strength",
                "Required compressive strength P_r on the same basis (optional).",
                unit="kN",
                symbol="P_r",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("available_strength", "φ·P_n (LRFD) or P_n/Ω (ASD).", "kN", "P_c"),
            Output("nominal_strength", "P_n = F_cr·l_w·t.", "kN", "P_n"),
            Output("utilization", "P_r/P_c, when P_r is given.", "1"),
            Output("whitmore_width_used", "l_w after the cap by the gusset width.", "mm", "l_w", intermediate=True),
            Output("area", "A_g = l_w·t.", "mm**2", "A_g", intermediate=True),
            Output("radius_of_gyration", "r = t/√12.", "mm", "r", intermediate=True),
            Output("slenderness", "L_c/r = K·L/r.", "1", "L_c/r", intermediate=True),
            Output("critical_stress", "F_y (J4-6) or F_cr from E3.", "MPa", "F_cr", intermediate=True),
            Output("rule", "1 = J4-6 (L_c/r ≤ 25), 2 = chapter E.", "1", intermediate=True),
        ),
        formulas=(
            "l_w = w + 2·L_conn·tan 30°   (Whitmore width)",
            "A_g = l_w·t; r = t/√12; L_c = K·L",
            "L_c/r ≤ 25: P_n = F_y·A_g   (J4-6)",
            "L_c/r > 25: F_e = π²E/(L_c/r)²; F_cr = 0.658^(F_y/F_e)·F_y (F_y/F_e ≤ 2.25) or 0.877F_e",
            "P_n = F_cr·A_g; P_c = 0.90·P_n (LRFD) or P_n/1.67 (ASD)",
        ),
        assumptions=(
            "The Whitmore section is taken as a rectangular plate strip of width l_w buckling about its weak axis.",
        ),
        limitations=(
            "K and L for corner gussets (Dowswell 2006, AISC Design Guide 29) are left to the user; neither "
            "was read; the 2022 Commentary points to appendix C of the guide.",
            "Net-section effects at bolt holes, block shear and the gusset edge buckling are separate checks.",
        ),
        sources=(AISC_J4_4, AISC_E3, SPREAD),
        related=("mechanical/G-2101", "mechanical/G-6205", "mechanical/G-6206"),
        formula=_formula,
    )
)
