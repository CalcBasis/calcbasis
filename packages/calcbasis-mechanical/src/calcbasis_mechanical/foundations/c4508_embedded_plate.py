"""mechanical/C-4508 — Embedded plate with straight anchor bars (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, STEEL, gb50010
from ._concrete import SCOPE_CONCRETE as SCOPE
from ._gb import positive, zero

CALC_ID = "mechanical/C-4508"

_LAYERS = {"two": 1.0, "three": 0.9, "four": 0.85}


def _formula(v, ctx):
    fc = CONCRETE[v["concrete"]][0]
    fy = min(STEEL[v["steel"]][1], 300.0)
    d, t = v["bar_diameter"], v["plate_thickness"]
    shear, pull, push, moment = v["shear"] * 1e3, v["tension"] * 1e3, v["compression"] * 1e3, v["moment"] * 1e6
    if pull > 0.0 and push > 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give tension or compression, not both.",
            hint="Run the calculation once for every load case.",
        )
    if shear + pull + push + moment <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: all loads are zero.", hint="Give at least one load.")
    z = v["bar_distance"]
    if z is None:
        if moment > 0.0 or push > 0.0:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a moment or a compression needs bar_distance.",
                hint="It is the distance between the outer layers of bars along the shear.",
            )
        z = 1.0
    layers = _LAYERS[v["layers"]]
    by_shear = min((4.0 - 0.08 * d) * math.sqrt(fc / fy), 0.7)
    plate = 1.0 if v["stiffened"] == "yes" else 0.6 + 0.25 * t / d
    if push > 0.0:
        rest = max(moment - 0.4 * push * z, 0.0)
        one = max(shear - 0.3 * push, 0.0) / (layers * by_shear * fy) + rest / (1.3 * layers * plate * fy * z)
        two = rest / (0.4 * layers * plate * fy * z)
    else:
        one = shear / (layers * by_shear * fy) + pull / (0.8 * plate * fy) + moment / (1.3 * layers * plate * fy * z)
        two = pull / (0.8 * plate * fy) + moment / (0.4 * layers * plate * fy * z)
    needed = max(one, two)
    result = {
        "needed_area": needed,
        "area_with_shear": one,
        "area_without_shear": two,
        "shear_factor": by_shear,
        "plate_factor": plate,
        "layer_factor": layers,
        "steel_strength": fy,
    }
    if push > 0.0 and v["plate_area"] is not None:
        result["pressure_utilization"] = use = 100.0 * push / (0.5 * fc * v["plate_area"])
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("plate_too_small", "The compression is above 0.5·f_c·A. Use a larger plate.")
    if v["bar_count"] is not None:
        given = v["bar_count"] * math.pi * d**2 / 4.0
        result.update(given_area=given, utilization=100.0 * needed / given)
        if pull + push + moment == 0.0:
            result["inclined_area"] = max(1.4 * shear / fy - 1.25 * by_shear * given, 0.0)
        if needed > given * (1.0 + 1e-9):
            ctx.warn("too_few_bars", f"The bars have {given:.4g} mm², less than {needed:.4g} mm².")
    if not 8.0 <= d <= 25.0:
        ctx.warn("bar_size", "The anchor bars should be 8 to 25 mm thick.")
    if t < 0.6 * d * (1.0 - 1e-9):
        ctx.warn("thin_plate", "The plate should be at least 0.6 bar diameters thick.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Embedded plate with straight anchor bars (GB/T 50010)",
        version="1.0.0",
        summary="Area of the straight anchor bars of a plate that is cast into concrete, for shear, tension or compression and bending, and of extra inclined bars, to GB/T 50010, 9.7.2 and 9.7.3.",
        keywords=(
            "embedded plate",
            "anchor bars",
            "cast-in plate",
            "embedded part",
            "预埋件",
            "锚筋",
            "锚板",
            "直锚筋",
            "弯折锚筋",
            "GB 50010",
        ),
        inputs=(
            zero("shear", "Design shear along the plate.", "kN", "V", "no shear acts"),
            zero("tension", "Design tension away from the concrete.", "kN", "N", "no tension acts"),
            zero("compression", "Design compression against the concrete.", "kN", "N_c", "no compression acts"),
            zero("moment", "Design moment, in the plane of the shear.", "kN*m", "M", "no moment acts"),
            positive(
                "bar_diameter",
                "Diameter of the anchor bars.",
                "mm",
                "d",
                hard_max=40.0,
                range_reason="the factor for shear loses its meaning for thicker bars",
            ),
            positive("plate_thickness", "Thickness of the plate.", "mm", "t"),
            positive("bar_distance", "Distance between the outer layers of bars, along the shear.", "mm", "z", False),
            Param(
                "layers",
                "Number of layers of bars along the shear, at equal distances.",
                kind="choice",
                choices=("two", "three", "four"),
                default="two",
                default_reason="the usual plate has four bars in two layers",
            ),
            Param("concrete", "Strength grade of the concrete.", kind="choice", choices=tuple(CONCRETE)),
            Param(
                "steel",
                "Grade of the anchor bars. HRB400 counts with 300 MPa.",
                kind="choice",
                choices=("HPB300", "HRB400"),
                default="HRB400",
                default_reason="the usual grade",
            ),
            Param(
                "stiffened",
                "Is the plate kept from bending, for example by ribs?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a plain plate bends",
            ),
            positive("bar_count", "Number of anchor bars.", "1", "n", False),
            positive("plate_area", "Area of the plate, to check the compression.", "mm**2", "A", False),
        ),
        outputs=(
            Output("needed_area", "Area of all anchor bars.", "mm**2", "A_s"),
            Output("area_with_shear", "Area from the first equation, with shear.", "mm**2", "A_1"),
            Output("area_without_shear", "Area from the second equation.", "mm**2", "A_2"),
            Output("shear_factor", "Factor for shear, at most 0.7.", "1", "α_v"),
            Output("plate_factor", "Factor for the bending of the plate.", "1", "α_b"),
            Output("layer_factor", "Factor for the number of layers.", "1", "α_r"),
            Output("steel_strength", "Strength of the bars that counts, at most 300 MPa.", "MPa", "f_y"),
            Output("given_area", "Area of the given bars.", "mm**2", "A_n"),
            Output("utilization", "Needed over given area.", "percent", "η"),
            Output(
                "inclined_area",
                "Extra bars at 15° to 45° to the plate that carry the shear with the given bars, for shear alone.",
                "mm**2",
                "A_sb",
            ),
            Output("pressure_utilization", "Compression over 0.5·f_c·A.", "percent", "η_c"),
        ),
        formulas=(
            "tension: A_1 = V/(α_r·α_v·f_y) + N/(0.8·α_b·f_y) + M/(1.3·α_r·α_b·f_y·z)",
            "tension: A_2 = N/(0.8·α_b·f_y) + M/(0.4·α_r·α_b·f_y·z)",
            "compression: M_r = max(M − 0.4·N_c·z, 0), V_r = V − 0.3·N_c ≥ 0",
            "compression: A_1 = V_r/(α_r·α_v·f_y) + M_r/(1.3·α_r·α_b·f_y·z)",
            "compression: A_2 = M_r/(0.4·α_r·α_b·f_y·z)",
            "A_s = max(A_1, A_2), η = A_s/A_n",
            "α_v = (4.0 − 0.08·d)·√(f_c/f_y) ≤ 0.7, α_b = 0.6 + 0.25·t/d, 1.0 if stiffened",
            "α_r = 1.0, 0.9, 0.85 for 2, 3, 4 layers",
            "A_sb = 1.4·V/f_y − 1.25·α_v·A_n",
        ),
        assumptions=(
            "The bars are welded square to the plate and lie evenly about its middle.",
            "The bars are anchored in full, and the concrete does not break out.",
        ),
        limitations=(
            SCOPE,
            "Bars in tension need the anchorage length of mechanical/C-1411, bars in shear or compression 15·d.",
            "Distances between the bars and to the edges follow 9.7.4: in tension at least 3·d and 45 mm, in shear at least 6·d and 70 mm towards the edge.",
            "The welds and the plate itself are separate checks.",
            "For earthquakes 11.1.9 asks for 25 % more bars.",
        ),
        sources=(gb50010("9.7.1 to 9.7.4", "Embedded parts."),),
        related=(
            "mechanical/C-1411",
            "mechanical/C-1408",
            "mechanical/C-1401",
            "mechanical/C-4204",
        ),
        formula=_formula,
    )
)
