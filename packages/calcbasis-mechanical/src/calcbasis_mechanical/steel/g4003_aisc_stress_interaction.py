"""mechanical/G-4003 — stress interaction for unsymmetric and other members, AISC 360 section H2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4003"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_H2 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter H, section H2 (unsymmetric and "
    "other members under flexure and axial force)",
    publisher="AISC",
    license_status="method_cited",
    note="|f_ra/F_ca + f_rbw/F_cbw + f_rbz/F_cbz| ≤ 1.0, evaluated at a point of the cross-section with the "
    "principal bending axes w (major) and z (minor), and with the signs of the stresses at that point. Method "
    "cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def _formula(v, ctx):
    minor, minor_available = v["required_minor_stress"], v["available_minor_stress"]
    if minor != 0.0 and minor_available is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs available_minor_stress when required_minor_stress is not zero. No result is returned.",
            hint="Give the available flexural stress about the minor principal axis.",
        )
    axial = v["required_axial_stress"] / v["available_axial_stress"]
    major = v["required_major_stress"] / v["available_major_stress"]
    minor_term = 0.0 if minor == 0.0 else minor / minor_available
    value = abs(axial + major + minor_term)
    out = {"interaction": value, "axial_term": axial, "major_term": major, "minor_term": minor_term}
    if value > 1.0:
        ctx.warn("interaction_exceeded", f"The interaction value is {value:.2f}, above 1.0.")
    return out


def _stress(name, description, symbol, **extra):
    return Param(name, description, unit="MPa", symbol=symbol, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Stress interaction for unsymmetric members under flexure and axial force (AISC 360 H2)",
        version="1.0.0",
        summary=(
            "Interaction check by stresses for members that sections H1 do not cover, such as unequal-leg "
            "angles and other unsymmetric shapes, by AISC 360 section H2: |f_ra/F_ca + f_rbw/F_cbw + "
            "f_rbz/F_cbz| ≤ 1.0. It is evaluated at a specific point of the cross-section, about the principal "
            "axes, taking the sign of each stress at that point, so that stresses of opposite sense offset "
            "each other."
        ),
        keywords=(
            "AISC 360",
            "H2",
            "H2-1",
            "unsymmetric section",
            "stress interaction",
            "principal axes",
            "single angle combined",
            "LRFD",
            "ASD",
            "美标",
            "不对称截面",
            "应力相关式",
            "主轴",
            "单角钢压弯",
        ),
        inputs=(
            _stress(
                "required_axial_stress",
                "Required axial stress at the point checked. Signed: tension positive, compression negative.",
                "f_ra",
            ),
            _stress(
                "available_axial_stress",
                "Available axial stress for that sense: compression from chapter E, or tension from section D2.",
                "F_ca",
                **_POS,
            ),
            _stress(
                "required_major_stress",
                "Required flexural stress at the point from bending about the major principal axis, with the "
                "same sign convention.",
                "f_rbw",
            ),
            _stress(
                "available_major_stress",
                "Available flexural stress about the major principal axis (chapter F).",
                "F_cbw",
                **_POS,
            ),
            _stress(
                "required_minor_stress",
                "Required flexural stress at the point from bending about the minor principal axis, same sign "
                "convention.",
                "f_rbz",
                default=0.0,
                default_reason="no bending about the minor principal axis",
            ),
            _stress(
                "available_minor_stress",
                "Available flexural stress about the minor principal axis. Needed when the minor-axis stress "
                "is not zero.",
                "F_cbz",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("interaction", "Absolute value of the sum of the three terms; 1.0 or less passes.", "1"),
            Output("axial_term", "f_ra/F_ca, signed.", "1", intermediate=True),
            Output("major_term", "f_rbw/F_cbw, signed.", "1", intermediate=True),
            Output("minor_term", "f_rbz/F_cbz, signed.", "1", intermediate=True),
        ),
        formulas=("|f_ra/F_ca + f_rbw/F_cbw + f_rbz/F_cbz| ≤ 1.0",),
        assumptions=(
            "Required stresses include second-order effects and are on the same LRFD or ASD basis as the "
            "available stresses.",
            "The check is repeated at each critical point of the cross-section (the toes and the heel of an "
            "angle); the largest value governs.",
        ),
        limitations=(
            "One point per run. The available stresses are inputs.",
            "For doubly and singly symmetric members the provisions of section H1 (G-4001) may be used instead.",
        ),
        sources=(AISC_H2,),
        related=("mechanical/G-4001", "mechanical/G-4002", "mechanical/G-2103"),
        formula=_formula,
    )
)
