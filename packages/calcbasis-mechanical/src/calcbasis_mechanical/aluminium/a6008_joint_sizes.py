"""mechanical/A-6008 — least plate thickness and fillet weld sizes in aluminium (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb50429 import EPS, GB_NOTE, bad, choice, gb50429, positive

CALC_ID = "mechanical/A-6008"


def _formula(v, ctx):
    plate, leg, length = v["thin_thickness"], v["leg"], v["weld_length"]
    least = max(0.7 * plate, 3.0)
    out = {"least_leg": least, "largest_fastener": 4.0 * plate}
    if v["fastener_diameter"] is not None:
        out["least_thickness"] = v["fastener_diameter"] / 4.0
        if plate < v["fastener_diameter"] / 4.0 * (1.0 - EPS):
            ctx.warn("plate_too_thin", "The plate is thinner than a quarter of the fastener diameter.")
    if leg is None:
        if length is not None:
            raise bad("weld_length needs the leg of the weld.", "Enter leg.")
        return out
    if leg < least * (1.0 - EPS):
        ctx.warn("leg_too_small", f"The leg is below {least:.1f} mm.")
    out["least_length"] = 8.0 * leg
    uneven = v["force_distribution"] == "uneven"
    if uneven:
        out["largest_length"] = 70.0 * leg
    if length is not None:
        if length < 8.0 * leg * (1.0 - EPS):
            ctx.warn("weld_too_short", "The weld is shorter than 8 legs: it does not count with its full length.")
        elif uneven and length > 70.0 * leg * (1.0 + EPS):
            ctx.warn("weld_too_long", "The weld is longer than 70 legs: its middle carries little.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least plate thickness and weld sizes in aluminium joints (GB 50429)",
        version="1.0.0",
        summary=(
            "Least plate thickness for a bolt or rivet, least leg of a fillet weld and the weld lengths that count in "
            "full in aluminium joints, by the detailing rules of GB 50429-2007."
        ),
        keywords=(
            "minimum fillet weld size aluminium",
            "minimum plate thickness bolt aluminum",
            "fillet weld length limits aluminium",
            "铝合金 角焊缝 最小焊脚尺寸",
            "铝板 最小厚度 螺栓直径",
            "铝合金 焊缝长度 构造要求",
        ),
        inputs=(
            positive("thin_thickness", "Thickness of the thinner part.", "mm", "t_min"),
            positive(
                "fastener_diameter", "Diameter of the bolt or rivet.", "mm", "d", required=False, metric_thread=True
            ),
            positive("leg", "Leg of the fillet weld.", "mm", "h_f", required=False),
            positive("weld_length", "Length of the weld that counts, without its ends.", "mm", "l_w", required=False),
            choice(
                "force_distribution",
                "Force along the weld: even, or uneven as in the side welds of a bar on a gusset.",
                "even",
                "uneven",
                default="uneven",
                default_reason="Also checks the largest length.",
            ),
        ),
        outputs=(
            Output("least_leg", "Least leg of a fillet weld.", "mm", "h_fmin"),
            Output("largest_fastener", "Largest bolt or rivet for this plate.", "mm", "d_max"),
            Output("least_thickness", "Least plate thickness for the fastener.", "mm", "t_d"),
            Output("least_length", "Least length of the weld.", "mm", "l_wmin"),
            Output("largest_length", "Largest length that counts in full.", "mm", "l_wmax"),
        ),
        formulas=(
            "h_fmin = max(0.7·t_min, 3 mm)",
            "t_d = d/4, d_max = 4·t_min",
            "l_wmin = 8·h_f; uneven force: l_wmax = 70·h_f",
        ),
        assumptions=("Fillet welds between flat plates; the length counts without the ends of the weld.",),
        limitations=(
            GB_NOTE,
            "These are rules for the detail, not for the strength: see A-6001 and A-6402.",
            "If the joined parts differ much in stiffness, the weld counts with less than its length (10.3.5).",
        ),
        sources=(gb50429("10.2.2 and 10.3.4, with commentary", "Least thickness, leg and lengths."),),
        related=("mechanical/A-6402", "mechanical/A-6007"),
        formula=_formula,
    )
)
