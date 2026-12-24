"""mechanical/A-4203 — combined axial force, bending and shear (Aluminum Design Manual 2020)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._adm2020 import ADM_NOTE, example
from ._en1999 import load, need, passes, positive

CALC_ID = "mechanical/A-4203"
ACTIONS = (
    ("axial", "axial_strength", "An axial force"),
    ("moment_z", "moment_strength_z", "A moment about the strong axis"),
    ("moment_y", "moment_strength_y", "A moment about the weak axis"),
    ("shear_y", "shear_strength_y", "A shear force along the web"),
    ("shear_z", "shear_strength_z", "A shear force along the flanges"),
)


def _formula(v, ctx):
    share = {}
    for action, strength, why in ACTIONS:
        share[action] = v[action] / need(v, strength, why) if v[action] > 0.0 else 0.0
    axial = share["axial"]
    members = {
        "axial_and_bending": axial + share["moment_z"] + share["moment_y"],
        "strong_axis_with_shear": axial + share["moment_z"] ** 2 + share["shear_y"] ** 2,
        "weak_axis_with_shear": axial + share["moment_y"] ** 2 + share["shear_z"] ** 2,
    }
    worst = max(members, key=members.get)
    out = {
        "utilization": members[worst],
        **members,
        "governing": 1 + tuple(members).index(worst),
        "axial_share": axial,
    }
    passes(ctx, out["utilization"], "The member")
    return out


def _action(name, description, unit, symbol):
    return load(name, description, unit, symbol, default=0.0, default_reason="Not present.")


def _strength(name, description, unit, symbol):
    return positive(name, description, unit, symbol, required=False)


register(
    Calculation(
        id=CALC_ID,
        name="Combined axial force, bending and shear in aluminium members (US manual 2020)",
        version="1.0.0",
        summary=(
            "Interaction of axial force, bending about two axes and shear in an aluminium member by chapter H of the "
            "Aluminum Design Manual 2020."
        ),
        keywords=(
            "aluminum combined axial and bending interaction ADM H.1",
            "aluminum beam-column utilization P/Pc + M/Mc",
            "combined shear compression flexure aluminum H.3",
            "铝合金 组合受力 美标 2020",
            "铝合金 压弯构件 相关公式 美标",
        ),
        inputs=(
            _action("axial", "Axial force, tension or compression, without sign.", "kN", "P_r"),
            _strength(
                "axial_strength", "Available strength for this axial force (A-2302 in compression).", "kN", "P_c"
            ),
            _action("moment_z", "Moment about the strong axis, without sign.", "kN*m", "M_rz"),
            _strength("moment_strength_z", "Available moment about the strong axis (A-3205, A-3206).", "kN*m", "M_cz"),
            _action("moment_y", "Moment about the weak axis, without sign.", "kN*m", "M_ry"),
            _strength("moment_strength_y", "Available moment about the weak axis.", "kN*m", "M_cy"),
            _action("shear_y", "Shear force along the web, without sign.", "kN", "V_ry"),
            _strength("shear_strength_y", "Available shear force along the web (A-3405).", "kN", "V_cy"),
            _action("shear_z", "Shear force along the flanges, without sign.", "kN", "V_rz"),
            _strength("shear_strength_z", "Available shear force along the flanges (A-3405).", "kN", "V_cz"),
        ),
        outputs=(
            Output("utilization", "Largest of the three sums, at most 1.", "1", "U"),
            Output("axial_and_bending", "Axial force with bending about both axes.", "1", "U_1"),
            Output("strong_axis_with_shear", "Axial force, strong-axis bending and shear.", "1", "U_2"),
            Output("weak_axis_with_shear", "Axial force, weak-axis bending and shear.", "1", "U_3"),
            Output("governing", "Which sum governs: 1, 2 or 3.", "1", "n"),
            Output("axial_share", "Axial force over its strength.", "1", "p", intermediate=True),
        ),
        formulas=(
            "p = P_r/P_c",
            "U_1 = p + M_rz/M_cz + M_ry/M_cy",
            "U_2 = p + (M_rz/M_cz)² + (V_ry/V_cy)²",
            "U_3 = p + (M_ry/M_cy)² + (V_rz/V_cz)²",
            "U = max(U_1, U_2, U_3) ≤ 1",
        ),
        assumptions=(
            ADM_NOTE,
            "Forces and strengths are of the same design method: service loads with asd strengths, or factored loads with lrfd "
            "strengths.",
        ),
        limitations=(
            "The moments must already hold the second-order effect of the axial force.",
            "Members with torsion are not covered. For round tubes the manual has a rule of its own.",
            "Take the forces at the same place and from the same load combination.",
        ),
        sources=(example("H.1, H.3", "Interaction formulas with a worked example."),),
        related=("mechanical/A-2302", "mechanical/A-3205", "mechanical/A-3206", "mechanical/A-3405"),
        formula=_formula,
    )
)
