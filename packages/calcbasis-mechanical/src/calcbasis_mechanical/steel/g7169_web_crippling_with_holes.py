"""mechanical/G-7169 — web crippling of cold-formed C-sections with web holes, AISI S100-16 G6."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import s100

CALC_ID = "mechanical/G-7169"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _refuse(text, hint):
    return CalcError("out_of_scope", f"{CALC_ID}: {text} No result is returned.", hint=hint)


def _formula(v, ctx):
    h, t, dh, end = v["web_height"], v["thickness"], v["hole_depth"], v["reaction"] == "end"
    if h / t > 200.0:
        raise _refuse(f"h/t = {h / t:.0f} is above 200.", "Use a thicker web.")
    if dh / h > 0.7:
        raise _refuse(f"d_h/h = {dh / h:.2f} is above 0.7.", "Use a smaller hole.")
    circular = v["hole_shape"] == "circular"
    if dh > (152.0 if circular else 63.5):
        raise _refuse(
            f"a {v['hole_shape']} hole may be {152 if circular else 63.5} mm deep at most.", "Use a smaller hole."
        )
    if not circular:
        if v["hole_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: hole_length is needed for a noncircular hole. No result is returned.",
                hint="Enter the length of the hole along the member.",
            )
        if v["hole_length"] > 114.3:
            raise _refuse("the hole may be 114 mm long at most.", "Use a shorter hole.")
    least = 25.4 if end else 76.2
    if v["bearing_length"] < least * (1 - 1e-3):
        raise _refuse(f"the bearing length must be at least {least} mm here.", "Use a longer bearing.")
    x = v["hole_distance"] / h
    a, b, c = (1.01, 0.325, 0.083) if end else (0.90, 0.047, 0.053)
    factor = min(1.0, a - b * dh / h + c * x)
    out = {
        "reduction_factor": factor,
        "reduced_strength": factor * v["web_strength"],
        "full_strength_distance": max(0.0, (1.0 - a + b * dh / h) / c * h),
    }
    if v["load"] is not None:
        out["utilisation"] = v["load"] / out["reduced_strength"]
        if out["utilisation"] > 1.0:
            ctx.warn(
                "overstressed", "The load is above the strength of the web with the hole. Consider a bearing stiffener."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Web crippling of a cold-formed C-section with web holes: reduction factor (AISI S100)",
        version="1.0.0",
        summary=(
            "Reduction of the web crippling strength of a cold-formed stud or joist by a hole in the web near a support or "
            "a concentrated load, and the distance at which the hole has no effect."
        ),
        keywords=(
            "web crippling with holes",
            "punched stud joist web crippling reduction",
            "AISI S100 G6 web hole factor Rc",
            "C-section web opening near support",
            "冷弯 C 型钢 腹板开孔 压屈 折减",
            "轻钢龙骨 腹板孔 支座 局部承压",
            "开孔腹板 折减系数 Rc AISI S100",
        ),
        inputs=(
            Param(
                "reaction",
                "One-flange load at the end of the member (end) or inside the span (interior).",
                kind="choice",
                choices=("end", "interior"),
            ),
            Param(
                "web_strength",
                "Web crippling strength without the hole, nominal or available, AISI S100 G5.",
                unit="kN",
                symbol="P_0",
                **_POS,
            ),
            Param("web_height", "Flat depth of the web.", unit="mm", symbol="h", **_POS),
            Param("thickness", "Thickness of the web.", unit="mm", symbol="t", **_POS),
            Param("hole_shape", "Shape of the hole.", kind="choice", choices=("circular", "noncircular")),
            Param(
                "hole_depth",
                "Depth of the hole across the web.",
                unit="mm",
                symbol="d_h",
                hard_min=14.3,
                hard_min_exclusive=True,
            ),
            Param(
                "hole_length",
                "Length of a noncircular hole along the member.",
                unit="mm",
                symbol="L_h",
                required=False,
                **_POS,
            ),
            Param(
                "hole_distance",
                "Clear distance along the member from the edge of the bearing to the hole.",
                unit="mm",
                symbol="x",
                hard_min=0.0,
            ),
            Param("bearing_length", "Length of the bearing.", unit="mm", symbol="N", **_POS),
            Param(
                "load", "Load or reaction, for the utilisation.", unit="kN", symbol="P", required=False, hard_min=0.0
            ),
        ),
        outputs=(
            Output("reduced_strength", "Strength of the web with the hole.", "kN", "P_h"),
            Output("reduction_factor", "Reduction factor for the hole.", "1", "R_c"),
            Output("full_strength_distance", "Distance from which the hole has no effect.", "mm", "x_0"),
            Output("utilisation", "Load over strength.", "1", "η"),
        ),
        formulas=(
            "P_h = R_c·P_0",
            "End: R_c = 1.01 − 0.325·d_h/h + 0.083·x/h ≤ 1, N ≥ 25.4 mm",
            "Interior: R_c = 0.90 − 0.047·d_h/h + 0.053·x/h ≤ 1, N ≥ 76.2 mm",
            "x_0 = distance x at which R_c = 1",
        ),
        assumptions=(
            "Hole at mid-depth of the web, with at least 457 mm clear between holes.",
            "From the end of the member to the hole there is at least the depth of the section.",
            "Corner radii of a noncircular hole are at least 2·t.",
        ),
        limitations=(
            "One-flange loading only. A hole inside the bearing length needs a bearing stiffener.",
            "Holes without stiffened edges.",
        ),
        sources=(s100("G5, G6"),),
        related=("mechanical/G-7111", "mechanical/G-7126", "mechanical/G-7115"),
        formula=_formula,
    )
)
