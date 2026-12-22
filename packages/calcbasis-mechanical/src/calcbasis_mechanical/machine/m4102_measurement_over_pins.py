"""mechanical/M-4102 — dimension over pins or balls."""

from __future__ import annotations

import math
from dataclasses import replace

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._gear import HELIX, INVOLUTE, IS_7504, MODULE, PRESSURE, TEETH, gear, inverse_involute, involute, shift

CALC_ID = "mechanical/M-4102"


def _formula(v, ctx):
    g = gear(CALC_ID, v)
    internal = v["gear_type"] == "internal"
    side = -1.0 if internal else 1.0
    pin = v["pin_diameter"] or (1.44 if internal else 1.728) * g.m_n
    if g.z < 3:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: a gear with {g.z} teeth cannot be measured this way.", hint="Give 3 or more."
        )
    odd = math.cos(math.pi / (2.0 * g.z)) if g.z % 2 else 1.0
    # Angle on the base circle from the middle of the space to the start of the involute on either side.
    rest = involute(g.alpha_t) + side * (
        2.0 * g.x * math.tan(g.alpha_n) / g.z * side + pin / (g.z * g.m_n * math.cos(g.alpha_n)) - math.pi / (2.0 * g.z)
    )
    if rest <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a pin of {pin:.6g} mm does not touch the flanks on the involute.",
            hint="Take a " + ("smaller" if internal else "larger") + " pin.",
        )
    angle = inverse_involute(rest)
    centre = g.d_b / math.cos(angle)
    contact = math.tan(angle) - side * pin * math.cos(g.beta_b) / g.d_b
    if contact <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a pin of {pin:.6g} mm touches below the base circle.",
            hint="Take a larger pin.",
        )
    touch = g.d_b * math.sqrt(1.0 + contact**2)
    size = centre * odd + side * pin
    top = g.d + side * 2.0 * g.m_n * (1.0 + side * g.x)
    if not internal and centre + pin <= top:
        ctx.warn("pin_below_tip", f"The pin does not stand out over the tip circle ({top:.6g} mm); take a larger pin.")
    if (touch - top) * side >= 0.0:
        ctx.warn("contact_off_flank", f"The pin touches at {touch:.6g} mm, beyond the tip circle; take a smaller pin.")
    slope = math.cos(g.alpha_t) / (math.cos(g.beta) * math.sin(angle)) * odd
    result = {
        "dimension": size,
        "pin_diameter_result": pin,
        "pin_centre_diameter": centre,
        "contact_diameter": touch,
        "thickness_factor": slope,
        "pressure_angle_pin": math.degrees(angle),
    }
    if v["measured_dimension"] is not None:
        middle = (v["measured_dimension"] - side * pin) / odd
        if middle <= g.d_b:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the measured dimension puts the pin inside the base circle.",
                hint="Check the measured dimension and the pin diameter.",
            )
        off = involute(math.acos(g.d_b / middle)) - rest
        result["shift_from_measurement"] = g.x + off * g.z / (2.0 * math.tan(g.alpha_n))
        result["thickness_deviation"] = side * off * g.z * g.m_n
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Measurement over pins or balls",
        version="1.0.0",
        summary=(
            "Dimension over (external gear) or between (internal gear) two pins or balls, the diameter on which they touch, "
            "and from a measured value the tooth thickness deviation and the profile shift."
        ),
        keywords=(
            "measurement over pins",
            "dimension over balls",
            "measurement over wires gear",
            "MdK",
            "between pins internal gear",
            "ball diameter for gear measurement",
            "跨棒距",
            "跨球距",
            "量棒测量距",
            "量棒直径",
            "内齿轮测量",
        ),
        inputs=(
            MODULE,
            TEETH,
            HELIX,
            PRESSURE,
            shift(),
            Param(
                "gear_type",
                "External gear or internal gear (ring).",
                kind="choice",
                choices=("external", "internal"),
                default="external",
                default_reason="usual case",
            ),
            positive(
                "pin_diameter",
                "Diameter of the pins or balls. Leave out for 1.728·m_n (external) or 1.44·m_n (internal).",
                "mm",
                "D_M",
                required=False,
            ),
            positive("measured_dimension", "Dimension measured on the gear.", "mm", "M_m", required=False),
        ),
        outputs=(
            Output("dimension", "Dimension over or between the pins, without backlash allowance.", "mm", "M_R"),
            Output("pin_diameter_result", "Pin or ball diameter used.", "mm", "D_M"),
            Output("pin_centre_diameter", "Diameter on which the pin centres lie.", "mm", "d_K"),
            Output("contact_diameter", "Diameter on which the pins touch the flanks.", "mm", "d_M"),
            Output(
                "thickness_factor",
                "Change of the dimension over the change of the normal tooth thickness; the dimension of an internal gear gets smaller as the teeth get thicker.",
                "1",
                "A_M",
            ),
            Output("shift_from_measurement", "Profile shift coefficient that fits the measured value.", "1", "x_m"),
            Output("thickness_deviation", "Deviation of the normal tooth thickness.", "mm", "E_s"),
            Output("pressure_angle_pin", "Pressure angle at the pin centre.", "deg", "α_Rt", intermediate=True),
        ),
        formulas=(
            "external: inv α_Rt = inv α_t + D_M/(z·m_n·cos α_n) − π/(2·z) + 2·x·tan α_n/z",
            "internal: inv α_Rt = inv α_t − D_M/(z·m_n·cos α_n) + π/(2·z) + 2·x·tan α_n/z",
            "d_K = d_b/cos α_Rt",
            "M_R = d_K ± D_M for even z, + external, − internal",
            "M_R = d_K·cos(90°/z) ± D_M for odd z",
            "A_M = cos α_t/(cos β·sin α_Rt), times cos(90°/z) for odd z",
        ),
        assumptions=(
            "Two pins or balls in opposite spaces, or as near to opposite as an odd number of teeth allows.",
            "A positive profile shift moves the profile away from the axis, for an internal gear as well.",
        ),
        limitations=(
            "Helical gears with an odd number of teeth are to be measured with balls in one transverse plane, and "
            "internal helical gears with balls only.",
            "Where M_R of an internal gear is larger than its tip diameter, the gauge needs anvils that reach into the "
            "space.",
            "Tooth thickness allowances for backlash have to be taken from the drawing and added.",
            "Contact is checked against a tip 1·m_n from the shifted datum line, not against the root fillet.",
        ),
        sources=(
            replace(
                IS_7504,
                section="6.4.4, tables 11 and 12",
                note="Table 12 prints α_R or d_R for the pin diameter D_M in the formulas for inv α_R, and mixed signs for "
                "internal helical gears; both were derived again.",
            ),
            INVOLUTE,
        ),
        related=("mechanical/M-4101", "mechanical/M-4103", "mechanical/M-4003"),
        formula=_formula,
    )
)
