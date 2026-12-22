"""mechanical/M-4101 — span measurement over several teeth."""

from __future__ import annotations

import math
from dataclasses import replace

from calcbasis import CalcError, Calculation, Output, register

from ._drive import positive, whole
from ._gear import HELIX, INVOLUTE, IS_7504, MODULE, PRESSURE, TEETH, gear, involute, shift

CALC_ID = "mechanical/M-4101"


def _formula(v, ctx):
    g = gear(CALC_ID, v)
    z = g.z
    if v["teeth_spanned"] is None:
        ratio = z / (z + 2.0 * g.x * math.cos(g.beta))
        angle = math.acos(min(1.0, math.cos(g.alpha_t) * ratio)) if ratio > 0.0 else g.alpha_t
        exact = (
            z
            / math.pi
            * (math.tan(angle) / math.cos(g.beta_b) ** 2 - 2.0 * g.x / z * math.tan(g.alpha_n) - involute(g.alpha_t))
            + 0.5
        )
        k = min(max(2, math.floor(exact + 0.5)), max(z - 1, 1))
    else:
        k = whole(CALC_ID, v["teeth_spanned"], "the number of teeth spanned", 1)
    nominal = g.m_n * math.cos(g.alpha_n) * ((k - 0.5) * math.pi + z * involute(g.alpha_t))
    span = nominal + 2.0 * g.x * g.m_n * math.sin(g.alpha_n)
    contact = math.sqrt(g.d_b**2 + (span * math.cos(g.beta_b)) ** 2)
    tip = g.d + 2.0 * g.m_n * (1.0 + g.x)
    if k >= z or span <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a span over {k} teeth of a gear with {z} teeth cannot be measured.",
            hint="Leave out teeth_spanned to get a suitable number.",
        )
    low = g.d - 2.0 * g.m_n * (1.0 - g.x)
    if not max(g.d_b, low) < contact < tip:
        ctx.warn(
            "contact_off_flank",
            f"With {k} teeth the jaws touch at {contact:.6g} mm, outside the usable flank between about "
            f"{max(g.d_b, low):.6g} and {tip:.6g} mm. Choose another number of teeth.",
        )
    result = {
        "span": span,
        "teeth_spanned_result": float(k),
        "contact_diameter": contact,
        "least_face_width": span * math.sin(g.beta_b),
    }
    if v["measured_span"] is not None:
        off = v["measured_span"] - span
        result["span_deviation"] = off
        result["thickness_deviation"] = off / math.cos(g.alpha_n)
        result["shift_from_measurement"] = (v["measured_span"] - nominal) / (2.0 * g.m_n * math.sin(g.alpha_n))
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Span measurement over teeth (base tangent length)",
        version="1.0.0",
        summary=(
            "Base tangent length of a spur or helical gear and the number of teeth to span, and from a measured span the "
            "deviation of the tooth thickness and the profile shift."
        ),
        keywords=(
            "span measurement",
            "base tangent length",
            "Wildhaber measurement",
            "teeth spanned",
            "gear tooth micrometer",
            "measure profile shift",
            "公法线长度",
            "公法线",
            "跨齿数",
            "齿厚测量",
        ),
        inputs=(
            MODULE,
            TEETH,
            HELIX,
            PRESSURE,
            shift(),
            positive(
                "teeth_spanned",
                "Number of teeth between the jaws. Leave out for the number after IS 7504.",
                None,
                "k",
                required=False,
            ),
            positive("measured_span", "Span measured on the gear.", "mm", "W_m", required=False),
        ),
        outputs=(
            Output("span", "Nominal span over k teeth, without backlash allowance.", "mm", "W_k"),
            Output("teeth_spanned_result", "Number of teeth between the jaws.", "1", "k"),
            Output("contact_diameter", "Diameter on which the jaws touch the flanks.", "mm", "d_M"),
            Output(
                "least_face_width",
                "Face width that a helical gear must exceed for this measurement.",
                "mm",
                "b_min",
            ),
            Output("span_deviation", "Measured span less nominal span.", "mm", "E_W"),
            Output("thickness_deviation", "Deviation of the normal tooth thickness.", "mm", "E_s"),
            Output("shift_from_measurement", "Profile shift coefficient that fits the measured span.", "1", "x_m"),
        ),
        formulas=(
            "W_k = m_n·cos α_n·[(k − 0.5)·π + z·inv α_t] + 2·x·m_n·sin α_n",
            "k = (z/π)·[tan α_v/cos²β_b − 2·x·tan α_n/z − inv α_t] + 0.5",
            "cos α_v = cos α_t·z/(z + 2·x·cos β), k rounded",
            "d_M = √[d_b² + (W_k·cos β_b)²]",
            "b_min = W_k·sin β_b",
            "E_s = E_W/cos α_n, x_m from W_k = W_m",
        ),
        assumptions=(
            "Flat, parallel jaws that touch a right and a left flank on the involute.",
            "The flank is taken as usable from 1·m_n below the datum line of the rack to the tip.",
        ),
        limitations=(
            "The measuring faces need some width on the flank: IS 7504 adds b_M·cos β_b to the least face width.",
            "Tooth thickness allowances for backlash have to be taken from the drawing and added.",
            "External gears.",
        ),
        sources=(
            replace(
                IS_7504,
                section="6.4.2",
                note="Formulas 1 to 5 and 20 read; the tables for module 1 serve as check. For few teeth the number is "
                "raised to 2.",
            ),
            INVOLUTE,
        ),
        related=("mechanical/M-4102", "mechanical/M-4103", "mechanical/M-4003"),
        formula=_formula,
    )
)
