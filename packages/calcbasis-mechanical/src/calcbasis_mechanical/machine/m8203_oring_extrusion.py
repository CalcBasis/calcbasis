"""mechanical/M-8203 — clearance gap, extrusion pressure and back-up rings of an O-ring."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._oring import eriks
from ._strength import need, optional

CALC_ID = "mechanical/M-8203"
ERIKS = eriks(
    "Pages 137, 147 and 148: figure 1-21, table 3.B-1a, use of back-up rings",
    "Read on 2026-12-23. The two curves of figure 1-21 (NBR, 3.53 mm section, up to 70 °C) are taken from the lines of the "
    "drawing, between its pressure marks.",
)
# diametral clearance in thousandths of an inch: pressure in bar
CURVES = {
    "70": {0: 205.0, 1: 173.0, 2: 140.0, 3: 114.0, 4: 99.0, 6: 81.0, 8: 66.0, 10: 54.0, 12: 44.0, 14: 36.0, 16: 28.0, 18: 19.0,
           20: 13.0, 21: 10.0},
    "90": {0: 680.0, 1: 614.0, 2: 428.0, 3: 295.0, 4: 235.0, 6: 171.0, 8: 135.0, 10: 105.0, 12: 82.0, 14: 68.0, 16: 55.0,
           18: 44.0, 20: 36.0, 22: 30.0, 24: 21.0, 26: 15.0, 27.8: 10.0},
}  # fmt: skip
STEP = 0.0254
# largest clearance for 70 Shore A at about 80 bar: up to this section, clearance in mm
SECTIONS = ((2.0, 0.10), (3.0, 0.13), (4.0, 0.15), (6.0, 0.18), (float("inf"), 0.25))


def _pressure(curve: dict, gap: float) -> float:
    keys = list(curve)
    x = gap / STEP
    for low, high in zip(keys, keys[1:], strict=False):
        if x <= high:
            return curve[low] + (x - low) / (high - low) * (curve[high] - curve[low])
    return 0.0


def _gap(curve: dict, pressure: float) -> float:
    keys = list(curve)
    if pressure >= curve[0]:
        return 0.0
    for low, high in zip(keys, keys[1:], strict=False):
        if pressure >= curve[high]:
            return STEP * (low + (curve[low] - pressure) / (curve[low] - curve[high]) * (high - low))
    return STEP * keys[-1]


def _formula(v, ctx):
    pressure, gap, section = v["pressure"], v["diametral_clearance"], v["cord_diameter"]
    if section < 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the clearance table starts at a cord of 1 mm.",
            hint="Ask the maker of the seal for thinner rings.",
        )
    if pressure > 2000.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the guide ends at 2000 bar, which already needs a special construction.",
            hint="Use a metal seal or ask the maker of the seal.",
        )
    if v["temperature"] > 70.0:
        ctx.warn(
            "hot", "The curves come from tests up to 70 °C. Hotter rubber is softer and extrudes at a lower pressure."
        )
    curve = CURVES[v["hardness"]]
    half = 0.5 if v["silicone"] == "yes" else 1.0
    limit = _pressure(curve, gap / half)
    largest = half * _gap(curve, pressure)
    table = half * next(value for top, value in SECTIONS if section <= top)
    moving = v["motion"] == "reciprocating"
    plain = 50.0 if moving else 70.0
    rings = 0.0
    if pressure > min(plain, limit) * (1.0 + 1e-12):
        rings = 2.0 if v["pressure_sides"] == "both" else 1.0
    out = {
        "extrusion_pressure": limit,
        "largest_clearance": largest,
        "recommended_clearance": table,
        "back_up_rings": rings,
        "pressure_utilisation": pressure / limit if limit > 0.0 else None,
        "clearance_utilisation": gap / table,
        "pressure_without_rings": min(plain, limit),
    }
    if limit <= 0.0:
        out.pop("pressure_utilisation")
        ctx.warn("gap_too_wide", "The gap is wider than the diagram. The ring extrudes even at 10 bar.")
    if v["groove_width"] is not None or v["ring_thickness"] is not None:
        need(CALC_ID, v, "the wider groove", "groove_width", "ring_thickness")
        out["groove_width_result"] = v["groove_width"] + rings * v["ring_thickness"]
    if rings:
        ctx.warn("back_up_ring_needed", f"Use {rings:g} back-up ring(s), a harder ring or a smaller gap.")
    if gap > table * (1.0 + 1e-12):
        ctx.warn("clearance_large", f"The gap is above {table:g} mm, the usual largest value for this cord.")
    if not moving and pressure > 400.0 * (1.0 + 1e-12):
        ctx.warn(
            "special_construction", "Above 400 bar even a back-up ring is not enough without a special construction."
        )
    if abs(section - 3.53) > 0.5:
        ctx.warn(
            "other_section", "The curves were measured with a cord of 3.53 mm. For other cords they are only a guide."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="O-ring extrusion gap and back-up rings",
        version="1.0.0",
        summary="Pressure at which an O-ring is pushed into the clearance gap, the largest gap for a pressure, and the number of back-up "
        "rings, for 70 and 90 Shore A.",
        keywords=(
            "O-ring extrusion",
            "O-ring clearance gap",
            "back-up ring",
            "backup ring",
            "extrusion gap",
            "O-ring maximum pressure",
            "diametral clearance O-ring",
            "O形圈挤出间隙",
            "O型圈挤出",
            "挡圈",
            "O形圈挡圈",
            "O形圈最高压力",
            "密封间隙",
        ),
        inputs=(
            positive("pressure", "Pressure on the seal.", "bar", "p"),
            Param(
                "diametral_clearance",
                "Total gap across the diameter: bore minus piston, or bore minus rod, at its widest.",
                unit="mm",
                symbol="S",
                hard_min=0.0,
            ),
            positive("cord_diameter", "Cord diameter of the O-ring.", "mm", "d_2"),
            Param(
                "hardness",
                "Hardness of the rubber in Shore A.",
                kind="choice",
                choices=("70", "90"),
                default="70",
                default_reason="the usual hardness",
            ),
            Param(
                "silicone",
                "Is the ring made of silicone or fluorosilicone rubber?",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="NBR, EPDM or FKM",
            ),
            Param(
                "motion",
                "Motion of the seal.",
                kind="choice",
                choices=("static", "reciprocating"),
                default="static",
                default_reason="parts at rest",
            ),
            Param(
                "pressure_sides",
                "Does the pressure come from one side or from both sides in turn?",
                kind="choice",
                choices=("one", "both"),
                default="one",
                default_reason="the usual case",
            ),
            Param(
                "temperature",
                "Highest temperature of the ring.",
                unit="degC",
                symbol="t",
                default=20.0,
                default_reason="room temperature",
            ),
            optional("groove_width", "Groove width without back-up rings.", "mm", "b"),
            optional("ring_thickness", "Thickness of one back-up ring.", "mm", "s"),
        ),
        outputs=(
            Output("extrusion_pressure", "Pressure at which the ring starts to extrude into this gap.", "bar", "p_e"),
            Output("largest_clearance", "Largest gap for this pressure from the curves.", "mm", "S_p"),
            Output("recommended_clearance", "Usual largest gap for this cord (70 Shore A, about 80 bar).", "mm", "S_t"),
            Output("back_up_rings", "Number of back-up rings.", "1", "n"),
            Output("pressure_utilisation", "Pressure over the extrusion pressure.", "1", "p/p_e"),
            Output("groove_width_result", "Groove width with the back-up rings.", "mm", "b_1"),
            Output("clearance_utilisation", "Gap over the usual largest gap.", "1", "S/S_t", True),
            Output("pressure_without_rings", "Highest pressure without a back-up ring.", "bar", "p_0", True),
        ),
        formulas=(
            "p_e(S) from the curve: 70 Shore A 99, 54, 28, 13 bar and 90 Shore A 235, 105, 55, 36 bar at S = 0.10, 0.25, 0.41, 0.51 mm",
            "Silicone: only half of each gap, p_e(2·S) and S_p/2",
            "S_t = 0.10, 0.13, 0.15, 0.18, 0.25 mm for d_2 up to 2, 3, 4, 6 mm and above",
            "n = 0 if p ≤ min(p_e, 70 bar static or 50 bar reciprocating), else 1, or 2 for pressure from both sides",
            "b_1 = b + n·s",
        ),
        assumptions=(
            "The gap is measured across the diameter. If one part lies against the other, the whole gap is on the other side.",
            "The gap stays the same under pressure. If the cylinder widens, add that to the gap.",
        ),
        limitations=(
            "The curves are a guide for NBR rings with a cord of 3.53 mm at up to 70 °C, without back-up rings.",
            "Pulsating pressure, heat and swelling lower the pressure that the ring can take.",
            "Compare with ISO 3601-4 for the sizes of back-up rings. That standard was not read.",
        ),
        sources=(ERIKS,),
        related=("mechanical/M-8204", "mechanical/M-8205"),
        formula=_formula,
    )
)
