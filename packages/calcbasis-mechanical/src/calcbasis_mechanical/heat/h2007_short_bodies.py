"""mechanical/H-2007 — short cylinder, bar or box heated or cooled on all sides."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive, scope_error
from ._transient import (
    AHTT_PRODUCT,
    AHTT_SERIES,
    SOLID,
    STATES,
    TIME,
    diffusivity,
    local_ratio,
    mean_ratio,
    need_difference,
    series,
)

CALC_ID = "mechanical/H-2007"


def _formula(v, ctx):
    need_difference(CALC_ID, v["initial_temperature"], v["fluid_temperature"])
    names = {"cylinder": ("diameter", "length"), "bar": ("width", "height"), "box": ("width", "height", "length")}
    sizes = names[v["shape"]]
    missing = [n for n in sizes if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input", f"{CALC_ID}: a {v['shape']} needs {' and '.join(sizes)}.", hint="Give all of them."
        )
    unused = [n for n in ("diameter", "width", "height", "length") if n not in sizes]
    if any(v[n] is not None or v["offset_" + n] > 0.0 for n in unused):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a {v['shape']} has no {' or '.join(unused)}.",
            hint="Leave them and their offsets out, or choose another shape.",
        )
    alpha, k = diffusivity(v), v["conductivity"]
    middle = corner = place = mean = 1.0
    out = {}
    for i, name in enumerate(sizes, 1):
        half, kind = v[name] / 2000.0, "cylinder" if name == "diameter" else "plate"
        offset = v["offset_" + name] / 1000.0 / half / (2.0 if name == "diameter" else 1.0)
        if offset > 1.0:
            raise scope_error(CALC_ID, f"offset_{name} lies outside the body.", "Count it from the middle.")
        fourier = alpha * v["time"] / half**2
        terms = series(
            CALC_ID, kind, v["coefficient"] * half / k if v["coefficient"] is not None else math.inf, fourier
        )
        out[f"ratio_{i}"] = local_ratio(kind, terms, fourier, 0.0)
        middle *= out[f"ratio_{i}"]
        corner *= local_ratio(kind, terms, fourier, 1.0)
        place *= local_ratio(kind, terms, fourier, offset)
        mean *= mean_ratio(terms, fourier)
    base, step = v["fluid_temperature"], v["initial_temperature"] - v["fluid_temperature"]
    return {
        **out,
        "middle_temperature": base + step * middle,
        "corner_temperature": base + step * corner,
        "place_temperature": base + step * place,
        "mean_temperature": base + step * mean,
        "progress": 1.0 - mean,
        "heat_per_mass": (1.0 - mean) * v["specific_heat"] * step / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Short cylinder, bar or box heated or cooled on all sides: temperature after a time",
        version="1.0.0",
        summary=(
            "Temperature in the middle, at the corner and at any place of a short cylinder, a long rectangular "
            "bar or a box some time after its surroundings change on all sides: blocks, billets, cans, bricks, "
            "castings."
        ),
        keywords=(
            "product solution transient conduction",
            "short cylinder transient temperature",
            "multidimensional transient conduction",
            "billet heating rectangular bar",
            "can sterilisation temperature",
            "短圆柱非稳态导热",
            "长方体加热冷却",
            "乘积解",
            "方坯加热",
            "罐头中心温度",
        ),
        inputs=(
            Param(
                "shape",
                "Short cylinder, long rectangular bar, or box.",
                kind="choice",
                choices=("cylinder", "bar", "box"),
            ),
            positive("diameter", "Diameter of the cylinder.", "mm", "D", required=False),
            positive("width", "Width of the bar or box.", "mm", "a", required=False),
            positive("height", "Height of the bar or box.", "mm", "b", required=False),
            positive("length", "Length of the cylinder or box.", "mm", "L", required=False),
            *SOLID,
            *STATES,
            TIME,
            Param(
                "offset_diameter",
                "Place asked for: twice its distance from the axis of the cylinder.",
                unit="mm",
                symbol="D_x",
                required=False,
                default=0.0,
                default_reason="on the axis",
                hard_min=0.0,
            ),
            Param(
                "offset_width",
                "Its distance from the middle along the width.",
                unit="mm",
                symbol="x_a",
                required=False,
                default=0.0,
                default_reason="in the middle",
                hard_min=0.0,
            ),
            Param(
                "offset_height",
                "Its distance from the middle along the height.",
                unit="mm",
                symbol="x_b",
                required=False,
                default=0.0,
                default_reason="in the middle",
                hard_min=0.0,
            ),
            Param(
                "offset_length",
                "Its distance from the middle along the length.",
                unit="mm",
                symbol="x_L",
                required=False,
                default=0.0,
                default_reason="in the middle",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("middle_temperature", "Temperature in the middle.", "degC", "t_m"),
            Output(
                "corner_temperature",
                "Temperature at the corner or the edge of the end, which changes fastest.",
                "degC",
                "t_c",
            ),
            Output("place_temperature", "Temperature at the place asked for.", "degC", "t_x"),
            Output("mean_temperature", "Mean temperature.", "degC", "t_a"),
            Output("progress", "Share of the greatest possible heat already exchanged.", "1", "Φ"),
            Output("heat_per_mass", "Heat given off per mass; negative when taken up.", "kJ/kg", "q_m"),
            Output("ratio_1", "Middle ratio of the round part or of the width alone.", "1", "Θ_1"),
            Output("ratio_2", "Middle ratio of the height alone, or of the length of the cylinder.", "1", "Θ_2"),
            Output("ratio_3", "Middle ratio of the length of the box alone.", "1", "Θ_3"),
        ),
        formulas=(
            "half sizes L_c: D/2 and L/2 (cylinder); a/2 and b/2 (bar); a/2, b/2 and L/2 (box)",
            "Bi_j = h·L_cj/k, Fo_j = k·τ/(ρ·c·L_cj²)",
            "(t_x − t_f)/(t_i − t_f) = Π Θ_j(x_j), each Θ_j from the series of mechanical/H-2004 or H-2005",
            "t_a = t_f + (t_i − t_f)·Π Θ_aj, Φ = 1 − Π Θ_aj",
            "q_m = Φ·c·(t_i − t_f)",
        ),
        assumptions=(
            "The body has one temperature at the start; its properties stay the same.",
            "The surroundings and the coefficient are the same on all sides.",
        ),
        limitations=(
            (
                "If a side is so long that its Fourier number falls below 1e-4, the calculation is refused: use the "
                "bar, or mechanical/H-2005."
            ),
        ),
        sources=(
            AHTT_PRODUCT,
            AHTT_SERIES,
        ),
        related=(
            "mechanical/H-2004",
            "mechanical/H-2005",
            "mechanical/H-2008",
        ),
        formula=_formula,
    )
)
