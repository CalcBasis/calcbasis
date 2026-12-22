"""mechanical/M-8305 — cantilever snap fit."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive, whole
from ._snap import MU, SLOPE, slide, slope
from ._strength import optional

CALC_ID = "mechanical/M-8305"
BEAM = Source(
    title="Tapered cantilever bent at its tip",
    license_status="own_derivation",
    note="Beam theory with the thickness and the width changing evenly from root to tip: deflection P·∫x²/(E·I)·dx and strain P·x·h/(2·E·I), added up "
    "along the beam. For a uniform beam this gives ε = 1.5·h·y/L².",
)


def _formula(v, ctx):
    length, root, broad = v["length"], v["root_thickness"], v["root_width"]
    tip = v["tip_thickness"] or root
    narrow = v["tip_width"] or broad
    steps = 2000
    total, strain = 0.0, 0.0
    where = 0.0
    for k in range(steps + 1):
        x = length * k / steps  # from the tip
        h = tip + (root - tip) * x / length
        inertia = (narrow + (broad - narrow) * x / length) * h**3 / 12.0
        weight = 1.0 if k in (0, steps) else (4.0 if k % 2 else 2.0)
        total += weight * x**2 / inertia
        bend = x * h / (2.0 * inertia)
        if bend > strain * (1.0 + 1e-12):
            strain, where = bend, x
    total *= length / steps / 3.0  # deflection times E per tip force
    shape = strain / total  # strain per deflection
    if exactly_one(CALC_ID, v, "undercut", "allowable_strain") == "undercut":
        travel = v["undercut"]
    else:
        travel = v["allowable_strain"] / 100.0 / shape
    side = travel * v["secant_modulus"] / total
    hooks = whole(CALC_ID, v["hook_count"], "the number of hooks", 1)
    out = {
        "deflection": travel,
        "strain": 100.0 * shape * travel,
        "deflection_force": side,
        "strain_place": length - where,
        "stiffness": v["secant_modulus"] / total,
    }
    into = slide(side, v["joining_angle"], v["friction"])
    if into is None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hook cannot be pushed in; its joining slope is too steep.",
            hint="Take a joining angle of 20 to 35 degrees.",
        )
    out["joining_force"] = hooks * into
    apart = slide(side, v["parting_angle"], v["friction"])
    out["locks"] = 1.0 if apart is None else 0.0
    if apart is not None:
        out["parting_force"] = hooks * apart
    if v["strain_limit"] is not None:
        out["utilization"] = 100.0 * out["strain"] / v["strain_limit"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("strain_too_high", "The hook is bent too far. Make it longer, thinner or its undercut smaller.")
    if length < 5.0 * root:
        ctx.warn(
            "short_hook",
            "The hook is shorter than five times its thickness. Its root gives too, so force and strain are lower.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cantilever snap fit: strain, joining and parting force",
        version="1.0.0",
        summary="Strain at the root of a snap hook when it passes its undercut, the undercut that an allowable strain permits, and the forces to push the "
        "part in and pull it off, for uniform and tapered hooks.",
        keywords=(
            "snap fit",
            "cantilever snap",
            "snap hook strain",
            "clip design plastic",
            "undercut snap",
            "assembly force snap fit",
            "塑料卡扣",
            "悬臂卡扣",
            "卡扣应变",
            "卡扣插入力",
            "卡扣拔出力",
            "倒扣量",
            "卡勾设计",
        ),
        inputs=(
            positive("length", "Length of the hook from its root to the snap edge.", "mm", "L"),
            positive("root_thickness", "Thickness at the root.", "mm", "h"),
            optional("tip_thickness", "Thickness at the snap edge. Left out: as the root.", "mm", "h_L"),
            positive("root_width", "Width at the root.", "mm", "b"),
            optional("tip_width", "Width at the snap edge. Left out: as the root.", "mm", "b_L"),
            optional("undercut", "Undercut: how far the hook has to bend.", "mm", "y"),
            optional("allowable_strain", "Allowable strain, to find the undercut for it.", "percent", "ε_g"),
            optional("strain_limit", "Allowable strain, to judge a given undercut.", "percent", "ε_zul"),
            positive("secant_modulus", "Secant modulus of the plastic at this strain.", "MPa", "E_s"),
            slope("joining_angle", "Angle of the slope that slides in, to the direction of joining.", "α_1"),
            slope("parting_angle", "Angle of the slope that holds; 90 degrees does not open.", "α_2"),
            MU,
            Param("hook_count", "Number of hooks.", symbol="z", default=1.0, default_reason="one hook", hard_min=1.0),
        ),
        outputs=(
            Output("strain", "Largest strain while the hook is bent.", "percent", "ε"),
            Output("deflection", "Deflection of the snap edge.", "mm", "f"),
            Output("joining_force", "Force to push all hooks in.", "N", "W_1"),
            Output("parting_force", "Force to pull all hooks off. Left out if they lock.", "N", "W_2"),
            Output("deflection_force", "Side force that bends one hook.", "N", "P"),
            Output("locks", "1: the hooks do not open by pulling. 0: they do.", "1", "r"),
            Output("strain_place", "Distance of the largest strain from the root.", "mm", "x_m"),
            Output("stiffness", "Side force per deflection of one hook.", "N/mm", "c"),
            Output("utilization", "Strain over allowable strain.", "percent", "U"),
        ),
        formulas=(
            "h(x) = h_L + (h − h_L)·x/L, b(x) = b_L + (b − b_L)·x/L, x from the snap edge",
            "I(x) = b(x)·h(x)³/12, J = ∫ x²/I(x)·dx, x = 0 … L",
            "c = E_s/J, P = c·f",
            "ε = f·max[x·h(x)/(2·I(x))]/J; uniform: ε = 1.5·h·f/L²",
            "W = z·P·(μ + tan α)/(1 − μ·tan α) with α_1 for W_1 and α_2 for W_2",
            "locks if μ·tan α_2 ≥ 1",
        ),
        assumptions=(
            "The part with the undercut and the wall behind the hook are stiff.",
            "The root is rounded, so that no notch raises the strain.",
        ),
        limitations=(
            "Allowable strains depend on the plastic, on moisture and on how often the hook is used; take them from the maker.",
            "A hook that locks fails by shear or by tearing at its root. This load is not calculated.",
        ),
        sources=(BEAM, SLOPE),
        related=("mechanical/M-8306", "mechanical/M-8309"),
        formula=_formula,
    )
)
