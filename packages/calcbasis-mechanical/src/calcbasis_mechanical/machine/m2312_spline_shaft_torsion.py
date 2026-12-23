"""mechanical/M-2312 — torsion of a splined shaft: stiffness, highest stress and equivalent round diameters."""

from __future__ import annotations

import cmath
import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._spline_torsion import torsion
from ._strength import need, optional

CALC_ID = "mechanical/M-2312"
THEORY = Source(
    title="Saint-Venant torsion of a shaft with equal teeth",
    license_status="own_derivation",
    note="The torsion function is harmonic in the section and equals r²/2 on the edge. The map W = z^N lays all teeth on each other, so the "
    "edge of one half tooth is enough. Its stress is found with about 100 straight boundary elements in the plane W. The method gives the exact "
    "values of a circle, an ellipse and a square within 0.1 %, and those of separate finite element models of seven splines within 0.5 %.",
)


def _refuse(message: str, hint: str) -> CalcError:
    return CalcError("invalid_value", f"{CALC_ID}: {message}", hint=hint)


def _steps(length: float, first: float, reach: float) -> list[float]:
    """Shares of a length, from 0 to 1, with steps that grow from `first`. The largest step is a share of the length and of r/N = `reach`."""
    parts = max(14.0, 3.0 * length / reach)
    size, total, marks = min(first, length / parts), 0.0, [0.0]
    while total < length:
        total += size
        marks.append(total)
        size = min(1.25 * size, length / parts)
    return [m / total for m in marks]


def _arc(centre: complex, radius: float, start: float, end: float, shares: list[float]) -> list[complex]:
    return [centre + cmath.rect(radius, start + (end - start) * x) for x in shares]


def _root(centre: complex, touch: complex, root: float, fillet: float, half_pitch: float) -> list[complex]:
    """Fillet and root arc from the point where the fillet touches the flank."""
    where = cmath.phase(centre)
    if where > half_pitch * (1.0 + 1e-9):
        raise _refuse(
            f"the fillets of two teeth with a radius of {fillet:g} mm meet above the root diameter.",
            "Give a smaller fillet_radius, or the diameter at the bottom of a round space as minor_diameter with a radius that fits.",
        )
    start, end = cmath.phase(touch - centre), where - math.pi
    while end > start:
        end -= 2.0 * math.pi
    while start - end > 2.0 * math.pi:
        end += 2.0 * math.pi
    count = max(30, math.ceil(60.0 * (start - end) / math.pi))
    edge = _arc(centre, fillet, start, end, [i / count for i in range(1, count + 1)])
    rest = (half_pitch - where) * root
    if rest > 1e-3 * fillet:
        edge += _arc(
            0j, root, where, half_pitch, _steps(rest, fillet * (start - end) / count, root * half_pitch / math.pi)
        )[1:]
    else:
        edge[-1] = cmath.rect(root, half_pitch)
    return edge


def _straight(tip: float, root: float, width: float, fillet: float, half_pitch: float) -> list[complex]:
    half = width / 2.0
    if half >= root:
        raise _refuse("the tooth is wider than the root diameter.", "Check tooth_width and minor_diameter.")
    centre = complex(math.sqrt((root + fillet) ** 2 - (half + fillet) ** 2), half + fillet)
    corner = complex(math.sqrt(tip**2 - half**2), half)
    touch = complex(centre.real, half)
    if touch.real >= corner.real:
        raise _refuse(
            f"a fillet of {fillet:g} mm is larger than the flank of the tooth.", "Give a smaller fillet_radius."
        )
    edge = _arc(0j, tip, 0.0, cmath.phase(corner), [i / 16 for i in range(17)])
    down = _steps(corner.real - touch.real, fillet / 20.0, root * half_pitch / math.pi)[-2::-1]
    return edge + [touch + (corner - touch) * x for x in down] + _root(centre, touch, root, fillet, half_pitch)


def _involute(v, tip: float, root: float, fillet: float, half_pitch: float) -> list[complex]:
    alpha = math.radians(v["pressure_angle"])
    pitch = v["module"] * math.pi / half_pitch / 2.0
    base = pitch * math.cos(alpha)
    thick = math.pi * v["module"] / 2.0 if v["tooth_thickness"] is None else v["tooth_thickness"]
    middle = thick / (2.0 * pitch) + math.tan(alpha) - alpha

    def flank(length: float) -> complex:
        """Point of the flank with the given length of the tangent to the base circle."""
        roll = length / base
        return cmath.rect(math.hypot(base, length), middle - roll + math.atan(roll))

    if tip <= max(base, root + fillet):
        raise _refuse("the tooth is too short for its fillet.", "Check the diameters, the module and fillet_radius.")
    top = math.sqrt(tip**2 - base**2)
    corner = flank(top)
    if cmath.phase(corner) <= 0.0:
        raise _refuse("the tooth is pointed below the major diameter.", "Check major_diameter and tooth_thickness.")
    edge = _arc(0j, tip, 0.0, cmath.phase(corner), [i / 16 for i in range(17)])
    reach = (root + fillet) ** 2 - base**2
    low = math.sqrt(reach) - fillet if reach > 0.0 else -1.0
    if low >= 0.0:  # the fillet touches the involute
        if low >= top:
            raise _refuse(f"a fillet of {fillet:g} mm is larger than the flank.", "Give a smaller fillet_radius.")
        edge += [
            flank(low + (top - low) * x)
            for x in _steps(tip - math.hypot(base, low), fillet / 20.0, root * half_pitch / math.pi)[-2::-1]
        ]
        centre = cmath.rect(root + fillet, middle - low / base + math.atan((low + fillet) / base))
    else:  # a radial line leads from the base circle to the fillet
        end = math.sqrt((root + fillet) ** 2 - fillet**2)
        edge += [flank(top * (1.0 - i / 24)) for i in range(1, 25)]
        if base - end > 1e-9 * base:
            edge += [
                cmath.rect(end + (base - end) * x, middle)
                for x in _steps(base - end, fillet / 20.0, root * half_pitch / math.pi)[-2::-1]
            ]
        centre = cmath.rect(root + fillet, middle + math.asin(fillet / (root + fillet)))
    return edge + _root(centre, edge[-1], root, fillet, half_pitch)


def _formula(v, ctx):
    teeth = whole(CALC_ID, v["teeth"], "the number of teeth", 3)
    if teeth > 200:
        raise _refuse(f"{teeth} teeth are more than 200.", "Check the number of teeth.")
    tip, root, fillet = v["major_diameter"] / 2.0, v["minor_diameter"] / 2.0, v["fillet_radius"]
    bore = v["bore"] / 2.0
    if tip <= root:
        raise _refuse(
            "major_diameter is not above minor_diameter.", "Give both diameters of the shaft, not of the hub."
        )
    if tip > 1.5 * root:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the major diameter is more than 1.5 times the minor diameter.",
            hint="The method is checked for splines, whose teeth are short against the shaft.",
        )
    if bore > 0.9 * root:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bore is more than 0.9 times the minor diameter.",
            hint="Such a thin ring needs a finite element model.",
        )
    if fillet < 0.002 * root:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a fillet radius of {fillet:g} mm is below 0.1 % of the minor diameter.",
            hint="A sharp corner has no finite elastic stress. Give the real radius.",
        )
    half_pitch = math.pi / teeth
    width = v["tooth_width"] if v["profile"] == "straight_sided" else v["tooth_thickness"]
    if width is not None and tip - root > 1.5 * width:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the teeth are more than 1.5 times as high as they are thick.",
            hint="The method is checked for splines, whose teeth are not thin fins. Check the diameters and the thickness.",
        )
    if v["profile"] == "straight_sided":
        need(CALC_ID, v, "a straight-sided spline", "tooth_width")
        edge = _straight(tip, root, v["tooth_width"], fillet, half_pitch)
    else:
        need(CALC_ID, v, "an involute spline", "module")
        edge = _involute(v, tip, root, fillet, half_pitch)
    s = torsion(edge, teeth, bore)
    modulus = s.torsion_constant / s.peak
    plain = math.pi * (root**4 - bore**4) / 2.0
    out = {
        "torsion_constant": s.torsion_constant,
        "torsion_modulus": modulus,
        "stiffness_diameter": 2.0 * (2.0 * s.torsion_constant / math.pi + bore**4) ** 0.25,
        "strength_diameter": (16.0 * modulus / math.pi) ** (1.0 / 3.0),
        "stress_factor": s.peak / s.torsion_constant * plain / root,
        "area": s.area,
        "peak_diameter": 2.0 * s.peak_radius,
    }
    if v["allowable_stress"] is not None:
        out["torque_capacity"] = v["allowable_stress"] * modulus / 1e3
    if v["torque"] is not None:
        torque = v["torque"] * 1e3
        out["max_stress"] = torque / modulus
        out["twist_rate"] = math.degrees(torque / (v["shear_modulus"] * 1e3 * s.torsion_constant)) * 1e3
        if v["allowable_stress"] is not None and out["max_stress"] > v["allowable_stress"]:
            ctx.warn(
                "stress_high",
                f"The stress {out['max_stress']:.3g} MPa is above the allowable {v['allowable_stress']:.3g} MPa.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsion of a splined shaft and its equivalent diameter",
        version="1.0.0",
        summary=(
            "Torsional stiffness and highest shear stress of a straight-sided or involute splined shaft, solid or hollow, with the round "
            "diameters that are as stiff and as strong."
        ),
        keywords=(
            "spline shaft torsion",
            "equivalent diameter of spline",
            "torsion constant spline",
            "spline root stress",
            "splined shaft strength",
            "torsional stiffness of splined shaft",
            "花键轴 扭转强度",
            "花键 当量直径",
            "花键轴刚度",
            "花键齿根应力",
        ),
        inputs=(
            Param(
                "profile",
                "Form of the teeth: straight_sided or involute.",
                kind="choice",
                choices=("straight_sided", "involute"),
                symbol="form",
            ),
            Param("teeth", "Number of teeth, 3 or more.", symbol="N", hard_min=3.0),
            positive("major_diameter", "Diameter over the teeth of the shaft.", "mm", "D"),
            positive("minor_diameter", "Diameter at the root of the shaft.", "mm", "d"),
            positive(
                "fillet_radius",
                "Radius between tooth flank and root. The stress depends on it strongly.",
                "mm",
                "r",
            ),
            optional("tooth_width", "Straight-sided spline: width of a tooth.", "mm", "B"),
            optional("module", "Involute spline: module.", "mm", "m"),
            Param(
                "pressure_angle",
                "Involute spline: pressure angle at the pitch circle m·N.",
                unit="deg",
                symbol="α",
                default=30.0,
                default_reason="usual for splines",
                hard_min=14.0,
                hard_max=50.0,
            ),
            optional(
                "tooth_thickness",
                "Involute spline: arc thickness of the tooth at the pitch circle. Left out: half the pitch.",
                "mm",
                "s",
            ),
            Param(
                "bore",
                "Diameter of a central bore.",
                unit="mm",
                symbol="d_b",
                default=0.0,
                default_reason="solid shaft",
                hard_min=0.0,
            ),
            optional("torque", "Torque in the shaft.", "N*m", "T"),
            optional("allowable_stress", "Allowable shear stress at the root.", "MPa", "τ_allow"),
            positive(
                "shear_modulus",
                "Shear modulus.",
                "GPa",
                "G",
                required=False,
                default=80.0,
                default_reason="steel",
            ),
        ),
        outputs=(
            Output("strength_diameter", "Diameter of a solid round shaft with the same highest stress.", "mm", "d_τ"),
            Output(
                "stiffness_diameter",
                "Diameter of a round shaft, with the same bore, that twists the same.",
                "mm",
                "d_J",
            ),
            Output("max_stress", "Highest shear stress, in the root fillet.", "MPa", "τ_max"),
            Output("torque_capacity", "Torque at the allowable stress.", "N*m", "T_allow"),
            Output("twist_rate", "Twist for each metre of length.", "deg/m", "θ'"),
            Output("torsion_constant", "Torsion constant of the section.", "mm**4", "J_t"),
            Output("torsion_modulus", "Torque over highest stress.", "mm**3", "W_t"),
            Output(
                "stress_factor", "Highest stress over the stress of a round shaft with the minor diameter.", "1", "K_ts"
            ),
            Output("peak_diameter", "Diameter at which the highest stress acts.", "mm", "d_p", True),
            Output("area", "Area of the section.", "mm**2", "A", True),
        ),
        formulas=(
            "∇²ψ = 0 in the section, ψ = r²/2 on the edge",
            "J_t = ∫r² dA − ∮(r²/2)·(∂ψ/∂n) ds",
            "τ/(G·θ') = r·cos(n, r) − ∂ψ/∂n on the edge",
            "W_t = J_t/max(τ/(G·θ')), τ_max = T/W_t, θ' = T/(G·J_t)",
            "d_τ = (16·W_t/π)^(1/3), d_J = (32·J_t/π + d_b⁴)^(1/4)",
            "K_ts = π·(d⁴ − d_b⁴)/(16·d·W_t)",
        ),
        assumptions=(
            "The torque is constant along the splined length and the section can warp freely.",
            "The material is elastic. All teeth are equal, and the fillet is a circular arc that touches flank and root circle.",
        ),
        limitations=(
            "Only the shaft outside the hub. In the hub the pressure on the teeth adds bending and shear at the root, see mechanical/M-2307.",
            "The end of the spline, a shoulder or a groove raises the stress further.",
            "The error of the numerical solution is mostly below 0.5 %. In deep, narrow spaces between many teeth it can reach 2 %.",
            "For repeated torque use the stress with a fatigue check. The stress factor already holds the notch effect of the fillet.",
        ),
        sources=(THEORY,),
        related=("mechanical/M-2005", "mechanical/M-2301", "mechanical/M-2307", "mechanical/M-1502"),
        formula=_formula,
    )
)
