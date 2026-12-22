"""mechanical/M-5501 — leaf spring: stiffness, deflection and stress."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive

CALC_ID = "mechanical/M-5501"

STRIP = Source(
    title="Bending of a flat strip with a linearly tapered width",
    license_status="own_derivation",
    note="Beam theory with the width growing in a straight line from the loaded end to the clamped end. The deflection is the "
    "integral of F·x²/(E·I(x)). A stack of leaves without friction bends like the strips laid side by side. Checked by "
    "numerical integration.",
)


def shape_factor(ratio: float) -> float:
    """Deflection over that of a strip with constant width; ``ratio`` is end width over root width."""
    taper = 1.0 - ratio
    if taper < 0.02:  # series of ∫ 3·u²/(1 − taper·(1 − u)) du, exact to rounding for a small taper
        return 3.0 * sum(taper**k * 2.0 / ((k + 1) * (k + 2) * (k + 3)) for k in range(12))
    log = ratio**2 * math.log(1.0 / ratio) if ratio > 0.0 else 0.0
    return 3.0 / taper**3 * (0.5 - 2.0 * ratio + 1.5 * ratio**2 + log)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "force", "deflection")
    leaves, full = v["leaves"], v["full_leaves"]
    width, thick, modulus = v["width"], v["thickness"], v["elastic_modulus"]
    if leaves > 1:
        if v["end_width"] is not None:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: end_width is given for a stack of leaves.",
                hint="For a stack give full_leaves, the number of leaves that reach to the end, and leave end_width out.",
            )
        full = 1 if full is None else full
        if full > leaves:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {full} full leaves in a stack of {leaves}.",
                hint="full_leaves cannot be larger than leaves.",
            )
        ratio = full / leaves
    else:
        end = width if v["end_width"] is None else v["end_width"]
        if end > width * (1.0 + 1e-12):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the loaded end is wider than the root.",
                hint="width is the width at the clamped end, end_width the smaller width at the loaded end.",
            )
        ratio = end / width
    centre = v["support"] == "centre"
    arm = v["length"] / 2.0 if centre else v["length"]
    root = leaves * width
    factor = shape_factor(ratio)
    each_rate = modulus * root * thick**3 / (4.0 * factor * arm**3)  # force at the end of one arm over deflection
    rate = 2.0 * each_rate if centre else each_rate
    force = v["force"] if given == "force" else rate * v["deflection"]
    sink = force / rate
    load = force / 2.0 if centre else force
    stress = 6.0 * load * arm / (root * thick**2)
    out = {
        "spring_rate": rate,
        "force_reached": force,
        "deflection_reached": sink,
        "bending_stress": stress,
        "shape_factor": factor,
        "energy": force * sink / 2000.0,
    }
    if v["allowable_stress"] is not None:
        out["utilization"] = stress / v["allowable_stress"]
        out["maximum_force"] = force / out["utilization"]
        out["maximum_deflection"] = sink / out["utilization"]
        out["required_thickness"] = math.sqrt(6.0 * load * arm / (root * v["allowable_stress"]))
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("overstressed", "The bending stress is above the allowable stress.")
    if sink > 0.1 * arm * (1.0 + 1e-9):
        ctx.warn(
            "large_deflection",
            "The deflection is more than a tenth of the free length. Beam theory for small deflections becomes inexact.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Leaf spring: stiffness, deflection and stress",
        version="1.0.0",
        summary="Spring rate, deflection and bending stress of a leaf spring with rectangular, trapezoidal or triangular shape, or "
        "of a stack of leaves, clamped at one end or loaded in the middle.",
        keywords=(
            "leaf spring",
            "flat spring",
            "cantilever spring",
            "triangular spring",
            "laminated spring",
            "板簧",
            "片弹簧",
            "钢板弹簧",
            "三角形板簧",
            "叠板弹簧",
        ),
        inputs=(
            Param(
                "support",
                "How the spring is held: clamped at one end with the force at the other, or resting on both ends with the force "
                "in the middle.",
                kind="choice",
                choices=("cantilever", "centre"),
                default="cantilever",
                default_reason="the usual flat spring",
            ),
            positive("length", "Free length: from clamp to force, or between the two ends.", "mm", "L"),
            positive("width", "Width of a leaf at the clamp or in the middle.", "mm", "b"),
            positive("thickness", "Thickness of a leaf.", "mm", "t"),
            Param(
                "end_width",
                "Width at the loaded end of a single leaf: 0 for a triangle. Left out, the width is constant.",
                unit="mm",
                symbol="b_1",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "leaves",
                "Number of leaves with the same thickness.",
                symbol="n",
                whole=True,
                default=1,
                default_reason="a single leaf",
                hard_min=1,
            ),
            Param(
                "full_leaves",
                "Leaves of a stack that reach to the end. Left out, it is one.",
                symbol="n_1",
                whole=True,
                required=False,
                hard_min=1,
            ),
            positive("force", "Force on the spring. Give either force or deflection.", "N", "F", required=False),
            positive("deflection", "Wanted deflection.", "mm", "s", required=False),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="spring steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("allowable_stress", "Allowable bending stress.", "MPa", "σ_zul", required=False),
        ),
        outputs=(
            Output("spring_rate", "Spring rate.", "N/mm", "R"),
            Output("deflection_reached", "Deflection.", "mm", "s_F"),
            Output("force_reached", "Force at this deflection.", "N", "F_s"),
            Output("bending_stress", "Bending stress at the clamp or in the middle.", "MPa", "σ_b"),
            Output("shape_factor", "Deflection over that of a leaf with constant width.", "1", "K"),
            Output("energy", "Energy stored.", "J", "W"),
            Output("utilization", "Stress over allowable stress.", "1", "u"),
            Output("maximum_force", "Force at the allowable stress.", "N", "F_max"),
            Output("maximum_deflection", "Deflection at the allowable stress.", "mm", "s_max"),
            Output("required_thickness", "Thickness of each leaf for the allowable stress.", "mm", "t_req"),
        ),
        formulas=(
            "clamped: l = L, F_1 = F; loaded in the middle: l = L/2, F_1 = F/2",
            "one leaf: k = b_1/b; stack: k = n_1/n",
            "K = 3·(1/2 − 2·k + 3·k²/2 − k²·ln k)/(1 − k)³, K = 1 at k = 1, 1.5 at k = 0",
            "s_F = 4·K·F_1·l³/(E·n·b·t³), R = F/s_F",
            "σ_b = 6·F_1·l/(n·b·t²)",
            "W = F·s_F/2, F_max = F·σ_zul/σ_b, t_req = √(6·F_1·l/(n·b·σ_zul))",
        ),
        assumptions=(
            "The deflection is small and the clamp is stiff.",
            "The leaves of a stack touch, have the same thickness and slide on each other without friction.",
        ),
        limitations=(
            "Friction between the leaves makes a real stack stiffer when it is loaded and softer when it is released.",
            "The tip of a triangle needs some width to carry the force. A strip much wider than thick is up to 10 % stiffer than "
            "a narrow one.",
        ),
        sources=(STRIP,),
        related=("mechanical/M-5009", "mechanical/M-5101", "mechanical/M-5604"),
        formula=_formula,
    )
)
