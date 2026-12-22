"""mechanical/M-5504 — wire form spring from straight pieces and bends, clamped at one end."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._spring import bending_factor
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-5504"
ENERGY = Source(
    title="Bent wire in one plane as a beam with bending and torsion",
    license_status="own_derivation",
    note="The moment at every point follows from the force at the free end. The displacement of the end is the integral of the moments times those of unit loads over the stiffness "
    "(Castigliano). At the inside of a bend the stress of the curved beam with a round section is used.",
)
# 8-point Gauss-Legendre rule on (0, 1)
GAUSS = tuple(
    (0.5 + side * x / 2.0, w / 2.0)
    for x, w in (
        (0.1834346424956498, 0.3626837833783620),
        (0.5255324099163290, 0.3137066458778873),
        (0.7966664774136267, 0.2223810344533745),
        (0.9602898564975363, 0.1012285362903763),
    )
    for side in (-1.0, 1.0)
)
SAMPLES = 180


def _pieces(v):
    """(length, point(u), heading(u), radius) for each row, u from 0 to 1 along the piece"""
    x = y = turn = 0.0
    pieces = []
    for row in v["pieces"]:
        length, radius, angle = row["length"], row["radius"], math.radians(row["angle"])
        if radius > 0.0:
            if angle == 0.0 or length > 0.0:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: a bend needs radius and angle, and no length.",
                    hint="Write straight pieces with length only, and bends with radius and angle only.",
                )
            side = math.copysign(1.0, angle)
            cx, cy = x - side * radius * math.sin(turn), y + side * radius * math.cos(turn)

            def point(u, cx=cx, cy=cy, side=side, radius=radius, turn=turn, angle=angle):
                now = turn + u * angle
                return cx + side * radius * math.sin(now), cy - side * radius * math.cos(now)

            size = radius * abs(angle)
        else:
            if length <= 0.0 or angle != 0.0:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: a straight piece needs a length, and no angle.",
                    hint="Write a corner as a bend with its inside radius plus half of the wire diameter.",
                )

            def point(u, x=x, y=y, turn=turn, length=length):
                return x + u * length * math.cos(turn), y + u * length * math.sin(turn)

            size = length
        pieces.append((size, point, lambda u, turn=turn, angle=angle: turn + u * angle, radius))
        x, y = point(1.0)
        turn += angle
    return pieces, x, y, turn


def _formula(v, ctx):
    d = v["wire_diameter"]
    fx, fy, fz = v["force_x"], v["force_y"], v["force_z"]
    size = math.sqrt(fx**2 + fy**2 + fz**2)
    if size == 0.0:
        raise CalcError("missing_input", f"{CALC_ID}: there is no force.", hint="Give force_x, force_y or force_z.")
    pieces, ex, ey, turn = _pieces(v)
    tightest = min((p[3] for p in pieces if p[3] > 0.0), default=None)
    if tightest is not None and tightest <= d / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a bend has a mean radius of {tightest:g} mm, less than half of the wire.",
            hint="radius is measured to the middle of the wire.",
        )
    inertia, section = math.pi * d**4 / 64.0, math.pi * d**3 / 32.0
    e = v["elastic_modulus"]
    g = e / (2.0 * (1.0 + v["poisson_ratio"]))
    ux = uy = uz = rotation = total = 0.0
    worst, where, bend_at, twist_at = -1.0, 0.0, 0.0, 0.0
    for length, point, heading, radius in pieces:

        def moments(u, point=point, heading=heading):
            x, y = point(u)
            ax, ay = ex - x, ey - y
            c, s = math.cos(heading(u)), math.sin(heading(u))
            # out of plane: moment vector (ay·Fz, −ax·Fz), along the wire and across it
            return ax, ay, ax * fy - ay * fx, fz * (ay * c - ax * s), fz * (-ay * s - ax * c), c, s

        parts = 1 if radius == 0.0 else max(1, math.ceil(abs(heading(1.0) - heading(0.0)) / (math.pi / 2.0)))
        for part in range(parts):
            for u, w in GAUSS:
                ax, ay, inside, twist, across, c, s = moments((part + u) / parts)
                step = w * length / parts
                ux += step * inside * -ay / (e * inertia)
                uy += step * inside * ax / (e * inertia)
                rotation += step * inside / (e * inertia)
                uz += step * (
                    twist * (ay * c - ax * s) / (2.0 * g * inertia) + across * (-ay * s - ax * c) / (e * inertia)
                )
        factor = 1.0 if radius == 0.0 else bending_factor(radius, d)
        for k in range(SAMPLES + 1):
            _, _, inside, twist, across, _, _ = moments(k / SAMPLES)
            bend = math.hypot(factor * inside, across) / section
            shear = twist / (2.0 * section)
            both = math.sqrt(bend**2 + 3.0 * shear**2)
            if both > worst * (1.0 + 1e-12):
                worst, where, bend_at, twist_at = both, total + k / SAMPLES * length, bend, abs(shear)
        total += length
    along = (ux * fx + uy * fy + uz * fz) / size
    out = {
        "rate": size / along,
        "travel": along,
        "displacement_x": ux,
        "displacement_y": uy,
        "displacement_z": uz,
        "end_rotation": math.degrees(rotation),
        "equivalent_stress": worst,
        "stress_position": where,
        "bending_stress": bend_at,
        "torsion_stress": twist_at,
        "wire_length": total,
        "end_x": ex,
        "end_y": ey,
        "end_direction": math.degrees(turn),
        "energy": size * along / 2e3,
    }
    if v["allowable_stress"] is not None:
        out["allowable_force"] = size * v["allowable_stress"] / worst
        out["allowable_travel"] = along * v["allowable_stress"] / worst
        if worst > v["allowable_stress"] * (1.0 + 1e-9):
            ctx.warn("overstressed", "The stress in the wire is above the allowable one.")
    if math.sqrt(ux**2 + uy**2 + uz**2) > 0.1 * total:
        ctx.warn(
            "large_travel",
            "The end moves by more than a tenth of the wire length. The shape changes so much that the result is only a guide.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wire form spring",
        version="1.0.0",
        summary="Travel, rate and largest stress of a wire form or spring clip that is made of straight pieces and bends in one plane and clamped at one end.",
        keywords=(
            "wire form",
            "wire spring",
            "spring clip",
            "bent wire stiffness",
            "wire bail",
            "hairpin spring",
            "线成形弹簧",
            "钢丝成形弹簧",
            "线簧",
            "卡簧刚度",
            "弯曲钢丝",
        ),
        inputs=(
            positive("wire_diameter", "Diameter of the wire.", "mm", "d"),
            Param(
                "pieces",
                "Shape of the wire from the clamp to the free end. It starts in the direction x. Each row is a straight piece (length) or a bend (radius and angle).",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param(
                        "length",
                        "Length of a straight piece.",
                        unit="mm",
                        symbol="l_j",
                        default=0.0,
                        default_reason="bend",
                        hard_min=0.0,
                    ),
                    Param(
                        "radius",
                        "Radius of a bend to the middle of the wire.",
                        unit="mm",
                        symbol="r_j",
                        default=0.0,
                        default_reason="straight piece",
                        hard_min=0.0,
                    ),
                    Param(
                        "angle",
                        "Angle of a bend, to the left positive.",
                        unit="deg",
                        symbol="α_j",
                        default=0.0,
                        default_reason="straight piece",
                        hard_min=-720.0,
                        hard_max=720.0,
                    ),
                ),
            ),
            Param(
                "force_x", "Force at the free end along x.", unit="N", symbol="F_x", default=0.0, default_reason="none"
            ),
            Param(
                "force_y",
                "Force at the free end along y, in the plane of the wire.",
                unit="N",
                symbol="F_y",
                default=0.0,
                default_reason="none",
            ),
            Param(
                "force_z",
                "Force at the free end across the plane.",
                unit="N",
                symbol="F_z",
                default=0.0,
                default_reason="none",
            ),
            MODULUS,
            Param(
                "poisson_ratio",
                "Poisson's ratio of the wire.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            optional("allowable_stress", "Allowable stress in the wire.", "MPa", "σ_zul"),
        ),
        outputs=(
            Output("rate", "Force over travel in the direction of the force.", "N/mm", "R"),
            Output("travel", "Travel of the end in the direction of the force.", "mm", "s"),
            Output("displacement_x", "Displacement of the end along x.", "mm", "u_x"),
            Output("displacement_y", "Displacement of the end along y.", "mm", "u_y"),
            Output("displacement_z", "Displacement of the end across the plane.", "mm", "u_z"),
            Output("end_rotation", "Turn of the end in the plane.", "deg", "θ"),
            Output("equivalent_stress", "Largest stress in the wire.", "MPa", "σ_v"),
            Output("stress_position", "Where it occurs, along the wire from the clamp.", "mm", "l_m"),
            Output("bending_stress", "Bending stress there, with the effect of the bend.", "MPa", "σ_b"),
            Output("torsion_stress", "Torsional stress there.", "MPa", "τ"),
            Output("allowable_force", "Force at the allowable stress.", "N", "F_zul"),
            Output("allowable_travel", "Travel at the allowable stress.", "mm", "s_zul"),
            Output("wire_length", "Length of the wire.", "mm", "l"),
            Output("end_x", "Position of the free end along x.", "mm", "x_e"),
            Output("end_y", "Position of the free end along y.", "mm", "y_e"),
            Output("end_direction", "Direction of the wire at the free end.", "deg", "γ"),
            Output("energy", "Energy stored.", "J", "W"),
        ),
        formulas=(
            "a_x = x_e − x, a_y = y_e − y, M_z = a_x·F_y − a_y·F_x",
            "T = F_z·(a_y·cos γ − a_x·sin γ), M_q = −F_z·(a_y·sin γ + a_x·cos γ)",
            "I = π·d⁴/64, u_x = −∫M_z·a_y/(E·I) dl, u_y = ∫M_z·a_x/(E·I) dl, θ = ∫M_z/(E·I) dl",
            "u_z = 1/F_z·∫[T²/(2·G·I) + M_q²/(E·I)] dl, G = E/[2·(1 + ν)]",
            "F = √(F_x² + F_y² + F_z²), s = (u_x·F_x + u_y·F_y + u_z·F_z)/F, R = F/s",
            "σ_b = 32·√[(k_b·M_z)² + M_q²]/(π·d³), τ = 16·T/(π·d³), σ_v = √(σ_b² + 3·τ²)",
        ),
        assumptions=(
            "The wire lies in one plane, is clamped at the start and free at the end.",
            "The displacements are small, and the wire stays elastic.",
            "Stretching of the wire is left out.",
        ),
        limitations=(
            "Contact of the wire with itself or with other parts is not modelled.",
            "The largest stress is searched at 181 points of each piece.",
            "Residual stresses from bending the wire lower the strength if it is loaded against the bending direction.",
        ),
        sources=(ENERGY,),
        related=("mechanical/M-5009", "mechanical/M-5301", "mechanical/M-5202"),
        formula=_formula,
    )
)
