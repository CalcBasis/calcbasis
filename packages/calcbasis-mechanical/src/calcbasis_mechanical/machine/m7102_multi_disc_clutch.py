"""mechanical/M-7102 — multi-disc clutch with friction in the splines."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._brake import ALLOWABLE, FRICTION, PRESSURE_LAWS, STATE, mean_radius, peak_pressure, pressure_check, ring
from ._drive import exactly_one, positive

CALC_ID = "mechanical/M-7102"

SPLINES = Source(
    title="Force that a disc pack loses in its splines",
    license_status="own_derivation",
    note="A disc between two friction faces hands on the torque of both at its spline. The friction there works against the "
    "axial force, so F_j − F_j+1 = μ_s·(T_j + T_j+1)/r_s, which gives F_j+1 = F_j·(1 − q)/(1 + q) with q = μ_s·μ·r_m/r_s.",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "axial_force", "required_torque")
    outer, inner = ring(CALC_ID, v)
    faces, friction, state, rub = (
        v["friction_faces"],
        v["friction_coefficient"],
        v["lining_state"],
        v["spline_friction"],
    )
    arm = mean_radius(state, outer, inner)
    keep = []
    for name, first in (("outer_spline_diameter", True), ("inner_spline_diameter", False)):
        size = v[name]
        if size is None:
            size = 2.0 * (outer if first else inner)
        elif first and size < 2.0 * outer * (1.0 - 1e-9) or not first and size > 2.0 * inner * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {name} = {size:g} mm lies within the friction faces.",
                hint="The outer discs are held outside the lining and the inner discs inside it.",
            )
        q = rub * friction * arm / (size / 2.0)
        if q >= 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the splines hold back the whole axial force.",
                hint="Use a smaller spline friction coefficient or a larger spline diameter.",
            )
        keep.append((1.0 - q) / (1.0 + q))
    # the disc behind the first friction face belongs to the inner carrier when the pack starts with an outer disc
    order = keep[::-1] if v["first_disc"] == "outer" else keep
    share, shares = 1.0, []
    for j in range(int(faces)):
        shares.append(share)
        share *= order[j % 2]
    total = sum(shares)
    if given == "axial_force":
        force = v["axial_force"]
        torque = friction * arm * force * total
    else:
        torque = v["required_torque"] * 1000.0 * v["service_factor"]
        force = torque / (friction * arm * total)
    peak = peak_pressure(state, force, outer, inner)
    result = {
        "friction_torque": torque / 1000.0,
        "clamp_force": force,
        "last_face_force": force * shares[-1],
        "pack_efficiency": 100.0 * total / faces,
        "ideal_torque": friction * arm * force * faces / 1000.0,
        "largest_pressure": peak,
        "effective_radius": arm,
    }
    if given == "axial_force":
        result["usable_torque"] = torque / 1000.0 / v["service_factor"]
    if total / faces < 0.8:
        ctx.warn(
            "weak_last_faces",
            f"The splines take so much force that the pack reaches only {100.0 * total / faces:.3g} % of the ideal torque. "
            "More discs hardly help; use larger ones.",
        )
    pressure_check(ctx, peak, v["allowable_pressure"], result)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Multi-disc clutch torque",
        version="1.0.0",
        summary=(
            "Torque or axial force of a pack of clutch discs, with the part of the force that is lost by friction in the splines."
        ),
        keywords=(
            "multi-disc clutch",
            "multi-plate clutch",
            "wet clutch",
            "disc pack",
            "lamella clutch",
            "多片离合器",
            "湿式离合器",
            "摩擦片组",
        ),
        inputs=(
            positive("outer_diameter", "Outer diameter of the friction faces.", "mm", "D_o"),
            positive("inner_diameter", "Inner diameter of the friction faces.", "mm", "D_i"),
            Param(
                "friction_faces",
                "Number of friction faces, one less than the number of discs.",
                symbol="z",
                hard_min=1,
                hard_max=100,
                whole=True,
            ),
            FRICTION,
            Param(
                "spline_friction",
                "Friction coefficient between the discs and their splines. Zero gives the ideal pack.",
                symbol="μ_s",
                default=0.1,
                default_reason="own choice for oiled steel splines; measure where it matters",
                hard_min=0.0,
            ),
            positive(
                "outer_spline_diameter",
                "Mean diameter of the splines of the outer discs. Leave out to use D_o.",
                "mm",
                "D_so",
                required=False,
            ),
            positive(
                "inner_spline_diameter",
                "Mean diameter of the splines of the inner discs. Leave out to use D_i.",
                "mm",
                "D_si",
                required=False,
            ),
            Param(
                "first_disc",
                "Kind of the disc next to the piston.",
                kind="choice",
                choices=("outer", "inner"),
                default="outer",
                default_reason="steel disc next to the piston",
            ),
            positive("axial_force", "Force on the first disc. Give this or required_torque.", "N", "F", required=False),
            positive("required_torque", "Torque that the clutch has to carry.", "N*m", "T", required=False),
            positive(
                "service_factor",
                "Reserve between the friction torque and the torque in use.",
                None,
                "K",
                required=False,
                default=1.0,
                default_reason="no reserve; 1.2 to 2 is common",
            ),
            STATE,
            ALLOWABLE,
        ),
        outputs=(
            Output("friction_torque", "Torque at which the pack slips.", "N*m", "T_f"),
            Output("usable_torque", "Friction torque divided by the service factor.", "N*m", "T"),
            Output("clamp_force", "Force on the first disc.", "N", "F"),
            Output("last_face_force", "Force that is left on the last friction face.", "N", "F_z"),
            Output("pack_efficiency", "Friction torque over that of an ideal pack.", "percent", "e_z"),
            Output("ideal_torque", "Torque without friction in the splines.", "N*m", "T_0"),
            Output("largest_pressure", "Largest pressure, on the first face.", "MPa", "p_max"),
            Output("pressure_utilization", "Largest pressure over the allowable one.", "percent", "U"),
            Output("effective_radius", "Radius at which the friction force acts.", "mm", "r_m"),
        ),
        formulas=(
            "T_f = μ·r_m·Σ F_j, F_1 = F, T_0 = z·μ·r_m·F",
            "F_j+1 = F_j·(1 − q)/(1 + q), q = 2·μ_s·μ·r_m/D_s, D_s = D_so or D_si in turn",
            "e_z = T_f/T_0, T_f = K·T",
            "worn in: r_m = (D_o + D_i)/4; new: r_m = (D_o³ − D_i³)/(3·(D_o² − D_i²))",
        ),
        assumptions=(
            "The torque already acts while the pack is pressed together, so spline friction works against the piston.",
            "Flat stiff discs and the same friction coefficient on all faces.",
        ),
        limitations=(
            "If the pack is closed first and loaded afterwards, more force reaches the last disc.",
            "Drag torque of the open clutch and the return springs are not included.",
        ),
        sources=(PRESSURE_LAWS, SPLINES),
        related=("mechanical/M-7101", "mechanical/M-7104"),
        formula=_formula,
    )
)
