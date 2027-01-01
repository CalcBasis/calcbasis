"""mechanical/G-7681 — bolted splice plates over a cracked flange, after FHWA-IF-13-020, chapter 6, Example 3."""

from __future__ import annotations

from math import ceil, pi

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7681"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    width, thick, rows = v["flange_width"], v["flange_thickness"], int(v["bolt_rows"])
    holes = rows * v["hole_diameter"] * thick
    flange = width * thick
    if holes >= flange:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bolt holes take the whole width of the flange. No result is returned.",
            hint="Check the hole diameter and the number of rows.",
        )
    needed = flange + holes
    outer = v["outer_width"] * v["outer_thickness"]
    inner = 2.0 * v["inner_width"] * v["inner_thickness"]
    planes = 2.0 if inner > 0.0 else 1.0
    if (v["inner_width"] > 0.0) != (v["inner_thickness"] > 0.0):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the inner plates need both a width and a thickness. No result is returned.",
            hint="Enter both, or leave both at 0 for one outer plate.",
        )
    force = flange * v["yield_strength"]
    each = planes * pi * v["bolt_diameter"] ** 2 / 4.0 * v["slip_stress"]
    exact = force / each
    count = rows * ceil(exact / rows - 1e-9)
    out = {
        "bolts_each_side": float(count),
        "bolts_exact": exact,
        "flange_force": force / 1000.0,
        "bolt_slip_force": each / 1000.0,
        "plate_area_needed": needed,
        "plate_area": outer + inner,
        "plate_use": needed / (outer + inner),
    }
    if needed > outer + inner:
        ctx.warn("plates_too_small", "The splice plates have less area than the flange and its bolt holes.")
    if inner > 0.0:
        out["inner_share"] = inner / (outer + inner)
        if not 0.4 <= out["inner_share"] <= 0.6:
            ctx.warn(
                "uneven_planes",
                "The inner and outer plates differ in area, so the two slip planes do not share the force evenly.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bolted splice plates over a cracked bridge flange",
        version="1.0.0",
        summary="Area of the splice plates and number of slip-critical bolts that carry the full force of a flange as if a fatigue crack had cut it.",
        keywords=(
            "cracked flange splice plate repair bolts",
            "doubler plates fatigue crack girder flange",
            "cover plate end crack bolted splice retrofit",
            "slip-critical bolts severed flange",
            "开裂翼缘 拼接板 加固 螺栓",
            "盖板端部 疲劳裂纹 栓接 修复",
            "钢梁翼缘 断裂 补强板",
        ),
        inputs=(
            Param("flange_width", "Width of the cracked flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Thickness of the cracked flange.", unit="mm", symbol="t_f", **_POS),
            Param(
                "yield_strength",
                "Yield stress of the flange. The plates must be at least as strong.",
                unit="MPa",
                symbol="F_y",
                **_POS,
            ),
            Param("outer_width", "Width of the outer plate.", unit="mm", symbol="b_o", **_POS),
            Param("outer_thickness", "Thickness of the outer plate.", unit="mm", symbol="t_o", **_POS),
            Param(
                "inner_width",
                "Width of each of the two inner plates beside the web.",
                unit="mm",
                symbol="b_i",
                default=0.0,
                default_reason="No inner plates.",
                hard_min=0.0,
            ),
            Param(
                "inner_thickness",
                "Thickness of the inner plates.",
                unit="mm",
                symbol="t_i",
                default=0.0,
                default_reason="No inner plates.",
                hard_min=0.0,
            ),
            Param("bolt_diameter", "Diameter of the bolts.", unit="mm", symbol="d_b", **_POS, metric_thread=True),
            Param("hole_diameter", "Diameter of the bolt holes.", unit="mm", symbol="d_h", **_POS),
            Param(
                "bolt_rows",
                "Bolts across the flange in one line.",
                unit="1",
                symbol="n_r",
                default=2,
                default_reason="One bolt on each side of the web.",
                whole=True,
                hard_max=12,
                **_POS,
            ),
            Param(
                "slip_stress",
                "Slip resistance of a bolt as a stress on its nominal area, for one plane.",
                unit="MPa",
                symbol="F_v",
                default=144.8,
                default_reason="21 ksi for A490 bolts, from the example of the manual.",
                **_POS,
            ),
        ),
        outputs=(
            Output("bolts_each_side", "Bolts on each side of the crack, in full lines.", "1", "n_b"),
            Output("plate_use", "Needed over provided plate area. At most 1.", "1", "η_A"),
            Output("plate_area_needed", "Needed area of the splice plates.", "mm^2", "A_req"),
            Output("plate_area", "Provided gross area of the splice plates.", "mm^2", "A_pl"),
            Output("bolts_exact", "Number of bolts before rounding.", "1", "n_0"),
            Output("flange_force", "Force of the whole flange.", "kN", "P_f"),
            Output("bolt_slip_force", "Slip resistance of one bolt.", "kN", "R_s", intermediate=True),
            Output("inner_share", "Share of the inner plates in the area.", "1", "k_i", intermediate=True),
        ),
        formulas=(
            "A_f = b_f·t_f; A_req = A_f + n_r·d_h·t_f",
            "A_pl = b_o·t_o + 2·b_i·t_i ≥ A_req",
            "P_f = A_f·F_y",
            "R_s = n_s·π·d_b²/4·F_v; n_s = 2 with inner plates, otherwise 1",
            "n_b = P_f/R_s, rounded up to full lines of n_r bolts",
        ),
        assumptions=(
            "The flange is taken as cut through. The plates carry its whole force.",
            "The bolts are fully tensioned and the faces are prepared for the slip resistance that is entered.",
        ),
        limitations=(
            "The example of the manual counts its plates as 13.0 in². The sizes that it prints add up to 16 in².",
            "Drill a stop hole of at least 25 mm in the web next to the flange, so that the crack cannot run into the web.",
            "Bearing, tear-out, net section, bolt spacing and the shear of the bolts at the strength limit state are not covered.",
            "The slip resistance depends on the bolt grade and on the faces. Take it from the rules of your project.",
            "The manual dates from 2013 and serves steel highway bridges in service. Check the rules that your project uses.",
        ),
        sources=(
            fhwa(
                "fatigue_repair",
                "Chapter 3, Adding Doubler/Splice Plates, and Chapter 6, Example 3",
                "Pages 34 and 109.",
            ),
        ),
        related=(
            "mechanical/G-7680",
            "mechanical/G-7181",
        ),
        formula=_formula,
    )
)
