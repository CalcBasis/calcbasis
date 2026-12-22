"""mechanical/M-5502 — laminated leaf spring with full and graduated leaves, nip and friction."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._strength import MODULUS

CALC_ID = "mechanical/M-5502"
LEAVES = Source(
    title="Full leaves and graduated leaves as two springs side by side",
    license_status="own_derivation",
    note="The full leaves are cantilevers of constant width with the end deflection 4·P·l³/(n_f·E·b·t³). The graduated leaves together are a triangle of the same thickness "
    "with 6·P·l³/(n_g·E·b·t³). Both ends move alike. A gap before clamping, the nip, bends both groups against each other.",
)
RUBBING = Source(
    title="Friction work between the leaves",
    license_status="own_derivation",
    note="Each leaf presses with its end on the next one with the end force P, and the joint slides there by the thickness times the change of slope. With ends in equal steps and an "
    "evenly bent stack the sum gives the share μ·t·(n − 1)/l of the force.",
)


def _formula(v, ctx):
    b, t, full, grad = v["width"], v["thickness"], v["full_leaves"], v["graduated_leaves"]
    e = v["elastic_modulus"]
    half = (v["length"] - v["clamp_length"]) / 2.0
    if half <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the clamp is as long as the spring.",
            hint="clamp_length is the length between the U-bolts, which does not bend.",
        )
    soft = half**3 / (e * b * t**3)  # deflection per end force and leaf, without its shape factor
    stiff = full / (4.0 * soft) + grad / (6.0 * soft)  # end force per end deflection
    if exactly_one(CALC_ID, v, "force", "deflection") == "force":
        force = v["force"]
        s = force / 2.0 / stiff
    else:
        s = v["deflection"]
        force = 2.0 * stiff * s
    end = force / 2.0
    n = full + grad
    even = 2.0 * end * soft / n if grad else 0.0  # nip for equal stress in all leaves
    nip = even if v["nip"] is None and v["equal_stress"] == "yes" else (v["nip"] or 0.0)
    if nip > 0.0 and not grad:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: a nip needs graduated leaves below the full ones.",
            hint="Give graduated_leaves, or leave nip out.",
        )
    clamp = nip / (4.0 * soft / full + 6.0 * soft / grad) if grad else 0.0  # force at each end from clamping
    per_full = (s / (4.0 * soft) * full - clamp) / full
    section = b * t**2 / 6.0
    share = v["leaf_friction"] * t * (n - 1) / half
    if share >= 0.95:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the friction takes nearly the whole force; the leaves lock each other.",
            hint="Check leaf_friction, thickness and length.",
        )
    out = {
        "spring_rate": 2.0 * stiff,
        "force_result": force,
        "deflection_result": s,
        "full_stress": per_full * half / section,
        "plain_full_stress": s / (4.0 * soft) * half / section,
        "clamped_full_stress": -clamp / full * half / section,
        "end_moment": end * half / 1e3,
        "friction_share": 100.0 * share,
        "loading_force": force * (1.0 + share),
        "unloading_force": force * (1.0 - share),
        "lost_work": force * s * share / 1e3,
        "natural_length": half,
    }
    worst = max(abs(out["full_stress"]), abs(out["clamped_full_stress"]))
    if grad:
        per_grad = (s / (6.0 * soft) * grad + clamp) / grad
        out.update(
            graduated_stress=per_grad * half / section,
            plain_graduated_stress=s / (6.0 * soft) * half / section,
            clamped_graduated_stress=clamp / grad * half / section,
            equal_stress_nip=even,
            nip_used=nip,
            bolt_force=2.0 * clamp,
        )
        worst = max(worst, out["graduated_stress"])
    out["largest_stress"] = worst
    if v["allowable_stress"] is not None:
        out["utilization"] = worst / v["allowable_stress"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("overstressed", "The largest bending stress is above the allowable one.")
    if grad and per_full < 0.0:
        ctx.warn(
            "nip_too_large", "At this load the full leaves are still bent backwards by the nip. The nip is too large."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Laminated leaf spring with full and graduated leaves",
        version="1.0.0",
        summary="Rate, deflection and stresses of a semi-elliptic leaf spring with full and graduated leaves, the nip for equal stress, bolt force and leaf friction.",
        keywords=(
            "multi-leaf spring",
            "laminated leaf spring",
            "semi-elliptic spring",
            "graduated leaves",
            "leaf spring nip",
            "truck leaf spring",
            "多片板簧",
            "多片钢板弹簧",
            "半椭圆板簧",
            "主片副片",
            "板簧预应力",
        ),
        inputs=(
            positive("length", "Length between the two eyes, along the loaded spring.", "mm", "L"),
            Param(
                "clamp_length",
                "Length held by the U-bolts, which does not bend.",
                unit="mm",
                symbol="e",
                default=0.0,
                default_reason="held at a line",
                hard_min=0.0,
            ),
            positive("width", "Width of the leaves.", "mm", "b"),
            positive("thickness", "Thickness of each leaf.", "mm", "t"),
            Param(
                "full_leaves",
                "Leaves that reach to the eyes.",
                symbol="n_f",
                whole=True,
                required=True,
                hard_min=1,
                hard_max=50,
            ),
            Param(
                "graduated_leaves",
                "Leaves that get shorter step by step.",
                symbol="n_g",
                whole=True,
                required=True,
                hard_min=0,
                hard_max=50,
            ),
            positive(
                "force", "Force in the middle of the spring. Give either force or deflection.", "N", "F", required=False
            ),
            positive("deflection", "Deflection of the middle against the eyes.", "mm", "s", required=False),
            Param(
                "nip",
                "Gap between full and graduated leaves before clamping.",
                unit="mm",
                symbol="c",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "equal_stress",
                "yes: without nip the one that gives equal stress at this load is taken; no: the leaves lie flat on each other.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="all leaves with the same camber",
            ),
            Param(
                "leaf_friction",
                "Friction coefficient between the leaves.",
                symbol="μ",
                default=0.0,
                default_reason="friction left out",
                hard_min=0.0,
                hard_max=1.0,
            ),
            MODULUS,
            positive("allowable_stress", "Allowable bending stress.", "MPa", "σ_zul", required=False),
        ),
        outputs=(
            Output("spring_rate", "Spring rate.", "N/mm", "R"),
            Output("force_result", "Force in the middle.", "N", "F_s"),
            Output("deflection_result", "Deflection.", "mm", "s_F"),
            Output("full_stress", "Stress in the full leaves at the clamp.", "MPa", "σ_f"),
            Output("graduated_stress", "Stress in the graduated leaves.", "MPa", "σ_g"),
            Output("largest_stress", "Largest stress, loaded or just clamped.", "MPa", "σ_max"),
            Output("utilization", "Largest stress over allowable stress.", "1", "u"),
            Output("plain_full_stress", "Stress in the full leaves without nip.", "MPa", "σ_f0"),
            Output("plain_graduated_stress", "Stress in the graduated leaves without nip.", "MPa", "σ_g0"),
            Output("clamped_full_stress", "Stress in the full leaves from clamping alone.", "MPa", "σ_fc"),
            Output("clamped_graduated_stress", "Stress in the graduated leaves from clamping alone.", "MPa", "σ_gc"),
            Output("equal_stress_nip", "Nip that gives equal stress at this load.", "mm", "c_eq"),
            Output("nip_used", "Nip in this calculation.", "mm", "c_u"),
            Output("bolt_force", "Force of the centre bolt that closes the nip.", "N", "F_b"),
            Output("friction_share", "Friction over spring force.", "percent", "w"),
            Output("loading_force", "Force while the load grows.", "N", "F_1"),
            Output("unloading_force", "Force while the load falls.", "N", "F_2"),
            Output("lost_work", "Heat from friction in one cycle from zero to this load.", "J", "W_v"),
            Output("end_moment", "Bending moment at the clamp, all leaves.", "N*m", "M"),
            Output("natural_length", "Length of one bending arm.", "mm", "l"),
        ),
        formulas=(
            "l = (L − e)/2, P = F/2, n = n_f + n_g, C_l = l³/(E·b·t³)",
            "R = 2·[n_f/(4·C_l) + n_g/(6·C_l)] = E·b·t³·(3·n_f + 2·n_g)/(6·l³)",
            "σ_f0 = 18·P·l/[b·t²·(3·n_f + 2·n_g)], σ_g0 = 2/3·σ_f0",
            "c_eq = 2·P·C_l/n, P_c = c_u/[C_l·(4/n_f + 6/n_g)], F_b = 2·P_c",
            "σ_f = σ_f0 − 6·P_c·l/(n_f·b·t²), σ_g = σ_g0 + 6·P_c·l/(n_g·b·t²)",
            "w = μ·t·(n − 1)/l, F_1 = F·(1 + w), F_2 = F·(1 − w), W_v = w·F·s",
        ),
        assumptions=(
            "All leaves have the same width and thickness, and the spring is symmetric.",
            "The graduated leaves get shorter in equal steps with pointed ends, so that together they form a triangle.",
            "The deflection is small against the length.",
        ),
        limitations=(
            "The manuals of SAE were not read. Blunt leaf ends and wide clamps make the spring stiffer than calculated.",
            "Side forces, braking and twist add stresses, mostly in the main leaf.",
            "The friction share is an estimate: dirt, rust and grease change it by a multiple.",
        ),
        sources=(LEAVES, RUBBING),
        related=("mechanical/M-5501", "mechanical/M-5009", "mechanical/M-5604"),
        formula=_formula,
    )
)
