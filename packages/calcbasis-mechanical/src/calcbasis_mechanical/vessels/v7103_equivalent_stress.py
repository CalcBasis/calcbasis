"""mechanical/V-7103 — equivalent stress (von Mises and Tresca) and principal stresses of a stress state."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-7103"

THEORY = Source(
    title="Principal stresses and equivalent stresses of a three-dimensional stress state (theory of "
    "elasticity and plasticity)",
    license_status="public_domain",
    note="The principal stresses are the eigenvalues of the symmetric stress tensor. The von Mises "
    "equivalent stress is σ_e = √{½[(σ_1 − σ_2)² + (σ_2 − σ_3)² + (σ_3 − σ_1)²]}, equally "
    "√[σ_x² + σ_y² + σ_z² − σ_xσ_y − σ_yσ_z − σ_zσ_x + 3(τ_xy² + τ_yz² + τ_zx²)]; the Tresca equivalent stress "
    "(stress intensity) is σ_1 − σ_3, twice the largest shear stress. In every text on strength of "
    "materials. ASME VIII-2 Part 5 and EN 13445-3 Annex C use the von Mises form, the older ASME rules and "
    "GB/T 4732 (earlier editions) the stress intensity; those documents were not read.",
)


def principal_stresses(sx, sy, sz, txy, tyz, tzx) -> tuple[float, float, float]:
    """Eigenvalues of the symmetric stress tensor in descending order (cyclic Jacobi rotations)."""
    a = [[sx, txy, tzx], [txy, sy, tyz], [tzx, tyz, sz]]
    scale = max(abs(x) for row in a for x in row)
    for _sweep in range(50):
        off = max(abs(a[0][1]), abs(a[0][2]), abs(a[1][2]))
        if off <= 1e-15 * scale:
            break
        for p, q in ((0, 1), (0, 2), (1, 2)):
            if a[p][q] == 0.0:
                continue
            theta = (a[q][q] - a[p][p]) / (2.0 * a[p][q])
            t = math.copysign(1.0, theta) / (abs(theta) + math.hypot(theta, 1.0))
            c = 1.0 / math.hypot(t, 1.0)
            s = t * c
            for k in range(3):  # columns p and q
                akp, akq = a[k][p], a[k][q]
                a[k][p], a[k][q] = c * akp - s * akq, s * akp + c * akq
            for k in range(3):  # rows p and q
                apk, aqk = a[p][k], a[q][k]
                a[p][k], a[q][k] = c * apk - s * aqk, s * apk + c * aqk
            a[p][q] = a[q][p] = 0.0
    values = sorted((a[0][0], a[1][1], a[2][2]), reverse=True)
    return values[0], values[1], values[2]


def _formula(v, ctx):
    sx, sy, sz = v["stress_x"], v["stress_y"], v["stress_z"]
    txy, tyz, tzx = (v[name] or 0.0 for name in ("shear_xy", "shear_yz", "shear_zx"))
    s1, s2, s3 = principal_stresses(sx, sy, sz, txy, tyz, tzx)
    mises = math.sqrt(
        max(0.0, sx * sx + sy * sy + sz * sz - sx * sy - sy * sz - sz * sx + 3.0 * (txy * txy + tyz * tyz + tzx * tzx))
    )
    return {
        "von_mises_stress": mises,
        "tresca_stress": s1 - s3,
        "principal_stress_1": s1,
        "principal_stress_2": s2,
        "principal_stress_3": s3,
        "maximum_shear_stress": 0.5 * (s1 - s3),
        "mean_stress": (s1 + s2 + s3) / 3.0,
    }


def _normal(axis: str) -> Param:
    return Param(
        f"stress_{axis}",
        f"Normal stress in the {axis} direction (tension positive). For a shell: x hoop, y axial, z radial.",
        unit="MPa",
        symbol=f"σ_{axis}",
    )


def _shear(plane: str) -> Param:
    return Param(
        f"shear_{plane}",
        f"Shear stress in the {plane} plane (optional; taken as zero when not given).",
        unit="MPa",
        symbol=f"τ_{plane}",
        required=False,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent stress (von Mises, Tresca) and principal stresses",
        version="1.0.0",
        summary=(
            "Von Mises equivalent stress, Tresca equivalent stress (stress intensity), the three principal "
            "stresses and the largest shear stress of a stress state given by its normal and shear "
            "components, as used in design by analysis of pressure vessels."
        ),
        keywords=(
            "von Mises stress",
            "equivalent stress",
            "Tresca",
            "stress intensity",
            "principal stresses",
            "maximum shear stress",
            "design by analysis",
            "当量应力",
            "等效应力",
            "应力强度",
            "主应力",
            "第三强度理论",
            "第四强度理论",
            "最大剪应力",
        ),
        inputs=(_normal("x"), _normal("y"), _normal("z"), _shear("xy"), _shear("yz"), _shear("zx")),
        outputs=(
            Output("von_mises_stress", "Von Mises equivalent stress.", "MPa", "σ_e"),
            Output("tresca_stress", "Tresca equivalent stress (stress intensity), σ_1 − σ_3.", "MPa", "S"),
            Output("principal_stress_1", "Largest principal stress.", "MPa", "σ_1"),
            Output("principal_stress_2", "Middle principal stress.", "MPa", "σ_2"),
            Output("principal_stress_3", "Smallest principal stress.", "MPa", "σ_3"),
            Output("maximum_shear_stress", "Largest shear stress, (σ_1 − σ_3)/2.", "MPa", "τ_max"),
            Output("mean_stress", "Mean (hydrostatic) stress.", "MPa", "σ_m", intermediate=True),
        ),
        formulas=(
            "σ_e = √[σ_x² + σ_y² + σ_z² − σ_x·σ_y − σ_y·σ_z − σ_z·σ_x + 3·(τ_xy² + τ_yz² + τ_zx²)]",
            "σ_1 ≥ σ_2 ≥ σ_3: eigenvalues of the stress tensor",
            "S = σ_1 − σ_3, τ_max = S/2",
        ),
        assumptions=(
            "The six components belong to one point and one load case, in one right-handed set of axes.",
            "For a thin shell under internal pressure the radial stress is about −P/2 on average (−P at the "
            "inside surface, 0 outside).",
        ),
        limitations=(
            "Which stresses to combine (membrane, bending, peak), over which section they are linearised "
            "and the limit each category is compared with are set by the design code and are not covered.",
            "The von Mises value is never larger than the Tresca value and at most 13.4 % below it.",
        ),
        sources=(THEORY,),
        related=("mechanical/V-2001", "mechanical/V-2004"),
        formula=_formula,
    )
)
