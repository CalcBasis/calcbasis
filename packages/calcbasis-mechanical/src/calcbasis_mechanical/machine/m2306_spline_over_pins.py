"""mechanical/M-2306 — measurement of involute splines over or between two pins."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import exactly_one, positive, whole
from ._gear import INVOLUTE, inverse_involute, involute
from ._strength import optional

CALC_ID = "mechanical/M-2306"


def _formula(v, ctx):
    teeth = whole(CALC_ID, v["teeth"], "the number of teeth", 4)
    alpha, pin = math.radians(v["pressure_angle"]), v["pin_diameter"]
    d = v["module"] * teeth
    base = d * math.cos(alpha)
    outer = v["part"] == "shaft"
    sign = 1.0 if outer else -1.0
    odd = math.cos(math.pi / (2.0 * teeth)) if teeth % 2 else 1.0
    pitch = math.pi / teeth

    def over(width: float) -> tuple[float, float]:
        """(measurement, pressure angle at the centre of the pin) for a tooth thickness or space width."""
        value = involute(alpha) + width / d + (pin / base - pitch if outer else -pin / base)
        if value <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a pin of {pin:g} mm does not rest on the involute flanks.",
                hint="Take a larger pin." if outer else "Take a smaller pin.",
            )
        angle = inverse_involute(value)
        return base / math.cos(angle) * odd + sign * pin, angle

    given = exactly_one(CALC_ID, v, "width", "measurement")
    if given == "width":
        width = v["width"]
        if width >= math.pi * v["module"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the width is not smaller than the pitch of {math.pi * v['module']:.4g} mm.",
                hint="It is usually about half of the pitch.",
            )
        size, angle = over(width)
    else:
        size = v["measurement"]
        cosine = base * odd / (size - sign * pin) if size > sign * pin else 2.0
        if cosine >= 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: at this measurement the pins would sit inside the base circle of {base:.5g} mm.",
                hint="Check the measurement, the pin diameter and whether the part is a shaft or a hub.",
            )
        angle = math.acos(cosine)
        width = d * (involute(angle) - involute(alpha) - (pin / base - pitch if outer else -pin / base))
        if width <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: this measurement leaves no {'tooth' if outer else 'space'} at the pitch circle.",
                hint="Check the measurement and the pin diameter.",
            )
    along = base * math.tan(angle) / 2.0 - sign * pin / 2.0
    if along <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a pin of {pin:g} mm touches below the base circle.",
            hint="Take a smaller pin.",
        )
    touch = 2.0 * math.hypot(base / 2.0, along)
    out = {
        "measurement_result": size,
        "width_result": width,
        "pin_circle": base / math.cos(angle),
        "contact_diameter": touch,
        "pitch_diameter": d,
        "base_diameter": base,
        "sensitivity": odd / math.sin(angle) * math.cos(alpha),
    }
    edge = v["end_diameter"]
    if edge is None and abs(touch - d) > 2.0 * v["module"]:
        ctx.warn(
            "far_from_pitch_circle",
            f"The pin touches at a diameter of {touch:.4g} mm, far from the pitch circle of {d:.4g} mm. Give end_diameter to "
            "see whether the flank reaches that far.",
        )
    if edge is not None:
        # the pin has to stand out over the teeth of a shaft, or inside the teeth of a hub
        reach = base / math.cos(angle) + sign * pin
        out["pin_overhang"] = sign * (reach - edge) / 2.0
        if out["pin_overhang"] <= 0.0:
            ctx.warn(
                "pin_hidden", "The pin does not stand out beyond the teeth and cannot be measured with flat anvils."
            )
        if sign * (edge - touch) <= 0.0:
            ctx.warn("off_flank", "The pin touches beyond the end of the flank. Take a smaller pin.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Involute spline measurement over pins",
        version="1.0.1",
        summary="Size over two pins of a splined shaft or between two pins of a splined hub, from the tooth thickness or space width and back.",
        keywords=(
            "spline over pins",
            "measurement between pins",
            "spline tooth thickness",
            "spline space width",
            "involute spline inspection",
            "pin measurement spline",
            "花键跨棒距",
            "花键测量",
            "花键量棒",
            "花键齿厚",
            "花键齿槽宽",
        ),
        inputs=(
            Param(
                "part",
                "shaft: size over the pins of outside teeth; hub: size between the pins of inside teeth.",
                kind="choice",
                choices=("shaft", "hub"),
                default="shaft",
                default_reason="shaft is measured most often",
            ),
            positive("module", "Module of the spline.", "mm", "m"),
            positive("teeth", "Number of teeth.", None, "z"),
            Param(
                "pressure_angle",
                "Pressure angle at the pitch circle, usually 30°, 37.5° or 45°.",
                unit="deg",
                symbol="α",
                default=30.0,
                default_reason="most common spline",
                hard_min=10.0,
                hard_max=50.0,
            ),
            positive("pin_diameter", "Diameter of the pins.", "mm", "D_p"),
            optional(
                "width", "Arc at the pitch circle: tooth thickness of a shaft or space width of a hub.", "mm", "s"
            ),
            optional("measurement", "Measured size over or between the pins.", "mm", "M"),
            optional("end_diameter", "Tip diameter of the teeth of this part, to check the pins.", "mm", "D_a"),
        ),
        outputs=(
            Output("measurement_result", "Size over or between the pins.", "mm", "M_p"),
            Output("width_result", "Tooth thickness of the shaft or space width of the hub.", "mm", "s_p"),
            Output("contact_diameter", "Diameter on which the pins touch the flanks.", "mm", "d_c"),
            Output("pin_circle", "Diameter of the circle through the pin centres.", "mm", "d_K"),
            Output("pitch_diameter", "Pitch diameter.", "mm", "d"),
            Output("base_diameter", "Base diameter.", "mm", "d_b"),
            Output("sensitivity", "Change of the measurement per change of the width.", "1", "K_m"),
            Output("pin_overhang", "How far the pin stands out beyond the teeth.", "mm", "h_p"),
        ),
        formulas=(
            "d = m·z, d_b = d·cos α, inv α = tan α − α",
            "shaft: inv α_K = inv α + s/d + D_p/d_b − π/z, M = d_K·k_z + D_p",
            "hub: inv α_K = inv α + s/d − D_p/d_b, M = d_K·k_z − D_p",
            "d_K = d_b/cos α_K, k_z = 1 for even z, cos(90°/z) for odd z",
            "d_c = √(d_b² + (d_b·tan α_K ∓ D_p)²)",
            "K_m = k_z·cos α/sin α_K, h_p = ±(d_K ± D_p − D_a)/2",
        ),
        assumptions=(
            "Straight spline with exact involute flanks; both pins have the same diameter.",
            "The upper sign is for the shaft, the lower one for the hub.",
        ),
        limitations=(
            "ISO 4156 was not read: its pin sizes, tolerances and the difference between actual and effective width are not given.",
            "The measurement gives the thickness at two places only; errors of pitch and profile stay hidden.",
        ),
        sources=(INVOLUTE,),
        related=("mechanical/M-2307", "mechanical/M-4102", "mechanical/M-4101"),
        formula=_formula,
    )
)
