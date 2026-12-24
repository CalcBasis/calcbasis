"""mechanical/R-2510 — Smallest steel and bar size against wide cracks (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1992,
    en_mean_tension,
)

CALC_ID = "mechanical/R-2510"
# Tables 7.2N and 7.3N: steel stress, then the values for crack widths of 0.4, 0.3 and 0.2 mm. 0 stands for no value.
DIAMETERS = (
    (160.0, 40.0, 32.0, 25.0),
    (200.0, 32.0, 25.0, 16.0),
    (240.0, 20.0, 16.0, 12.0),
    (280.0, 16.0, 12.0, 8.0),
    (320.0, 12.0, 10.0, 6.0),
    (360.0, 10.0, 8.0, 5.0),
    (400.0, 8.0, 6.0, 4.0),
    (450.0, 6.0, 5.0, 0.0),
)
SPACINGS = (
    (160.0, 300.0, 300.0, 200.0),
    (200.0, 300.0, 250.0, 150.0),
    (240.0, 250.0, 200.0, 100.0),
    (280.0, 200.0, 150.0, 50.0),
    (320.0, 150.0, 100.0, 0.0),
    (360.0, 100.0, 50.0, 0.0),
)
COLUMN = {"0.4": 1, "0.3": 2, "0.2": 3}


def _read_table(table, stress, width):
    """Value of the first row whose stress is not below the given one."""
    for row in table:
        if stress <= row[0] * (1.0 + 1e-9):
            return row[COLUMN[width]]
    return 0.0


def _formula(v, ctx):
    f, b, h, stress = v["concrete_strength"], v["width"], v["height"], v["steel_stress"]
    check_range("en1992", f, None, CALC_ID)
    edge = v["bar_distance"]
    if edge >= h / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bar_distance must be below half of height.",
            hint="It is measured from the face in tension to the centre of the outer layer of bars.",
        )
    tension = v["tension_strength"] if v["tension_strength"] is not None else en_mean_tension(f)
    mean = v["axial_stress"] if v["loading"] == "bending" else 0.0
    if v["loading"] == "tension" and v["axial_stress"] != 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: axial_stress is only for bending.",
            hint="Pure tension needs no stress. Leave it at 0.",
        )
    side = b if v["part"] == "flange" else h
    even = min(max(1.0 - 0.35 * (side - 300.0) / 500.0, 0.65), 1.0)
    if v["loading"] == "tension":
        depth, form = h, 1.0
    elif v["part"] == "flange":
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a flange beside the web is in pure tension here.",
            hint="Use loading = tension with the size of the flange. This is on the safe side of Expression (7.3).",
        )
    else:
        if mean <= -tension:
            raise CalcError(
                "out_of_scope", f"{CALC_ID}: the axial tension alone cracks the section.", hint="Use loading = tension."
            )
        depth = min(h * tension / (2.0 * (tension + mean)), h)
        star = min(h, 1000.0)
        k1 = 1.5 if mean > 0.0 else 2.0 * star / (3.0 * h)
        form = min(max(0.4 * (1.0 - mean / (k1 * h / star * tension)), 0.0), 1.0)
    area = b * depth
    result = {
        "minimum_steel": form * even * tension * area / stress,
        "tension_area": area,
        "tension_depth": depth,
        "stress_factor": form,
        "size_factor": even,
    }
    if form == 0.0:
        ctx.warn("pressed_section", "The axial compression is so large that no steel is needed against cracks.")
    base = _read_table(DIAMETERS, stress, v["crack_width"])
    if base == 0.0:
        ctx.warn(
            "no_table_value",
            "The tables end below this steel stress. Lower the stress with more steel, or calculate the crack width.",
        )
        return result
    if v["loading"] == "tension" or depth >= h:
        size = base * tension / 2.9 * depth / (8.0 * edge)
    else:
        size = base * tension / 2.9 * form * depth / (2.0 * edge)
    result.update({"table_diameter": base, "largest_diameter": size})
    spacing = _read_table(SPACINGS, stress, v["crack_width"])
    if spacing > 0.0:
        result["largest_spacing"] = spacing
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Smallest steel and bar size against wide cracks (EN 1992-1-1)",
        version="1.0.0",
        summary="Smallest steel in the tension zone and largest bar diameter and spacing that keep the cracks fine without a calculation of their width, to EN 1992-1-1, 7.3.2 and 7.3.3.",
        keywords=(
            "crack control",
            "minimum reinforcement for cracking",
            "maximum bar diameter",
            "maximum bar spacing",
            "restraint",
            "EN 1992",
            "Eurocode 2",
            "裂缝控制",
            "最小配筋",
            "最大钢筋直径",
            "免算裂缝",
        ),
        inputs=(
            Param(
                "loading",
                "bending: the section cracks from one side, as a web or slab in bending. tension: all of it is pulled, as a wall that cannot shorten.",
                kind="choice",
                choices=("bending", "tension"),
            ),
            Param(
                "part",
                "web: a rectangle or the web of a beam. flange: the part of a flange beside the web, in tension.",
                kind="choice",
                choices=("web", "flange"),
                default="web",
                default_reason="a rectangle",
            ),
            positive("width", "Width of the part.", "mm", "b"),
            positive("height", "Height of the part. For a flange, its thickness.", "mm", "h"),
            positive(
                "bar_distance",
                "Distance from the face in tension to the centre of the outer layer of bars.",
                "mm",
                "a_s",
            ),
            Param(
                "steel_stress",
                "Stress of the bars right after the crack for the smallest steel, or under the service load for the bar size. At most the yield strength.",
                unit="MPa",
                symbol="σ_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=600.0,
            ),
            Param(
                "crack_width",
                "Crack width to keep, in mm.",
                kind="choice",
                choices=("0.4", "0.3", "0.2"),
                default="0.3",
                default_reason="reinforced concrete outside dry rooms",
            ),
            CYLINDER,
            positive(
                "tension_strength",
                "Mean tensile strength of the concrete when it cracks, lower at an early age. Without it, f_ctm at 28 days.",
                "MPa",
                "f_ct",
                False,
            ),
            Param(
                "axial_stress",
                "Mean axial stress with bending, compression positive, tension negative.",
                unit="MPa",
                symbol="σ_c",
                default=0.0,
                default_reason="bending alone",
            ),
        ),
        outputs=(
            Output("minimum_steel", "Smallest steel in the tension zone.", "mm**2", "A_min"),
            Output("largest_diameter", "Largest bar diameter for this section.", "mm", "φ_max"),
            Output(
                "largest_spacing",
                "Largest bar spacing. For cracks from loads, it is enough to keep the diameter or the spacing. For cracks from restraint only the diameter counts.",
                "mm",
                "s_max",
            ),
            Output("table_diameter", "Bar diameter of Table 7.2N.", "mm", "φ_t"),
            Output("tension_area", "Area of the concrete in tension just before the first crack.", "mm**2", "A_ct"),
            Output("tension_depth", "Depth of this tension zone.", "mm", "h_cr"),
            Output("stress_factor", "Factor for the shape of the stresses.", "1", "k_c"),
            Output("size_factor", "Factor for stresses that balance inside a thick part.", "1", "k"),
        ),
        formulas=(
            "A_min = k_c·k·f_ct·A_ct/σ_s, A_ct = b·h_cr",
            "k = 1.0 up to 300 mm, 0.65 from 800 mm, straight between: of h for a web, of b for a flange",
            "tension: k_c = 1.0, h_cr = h",
            "bending: k_c = 0.4·[1 − σ_c/(k_1·(h/h*)·f_ct)], 0 ≤ k_c ≤ 1, h* = min(h, 1000 mm)",
            "k_1 = 1.5 for compression, 2·h*/(3·h) for tension",
            "bending: h_cr = h·f_ct/[2·(f_ct + σ_c)], not above h",
            "bending: φ_max = φ_t·(f_ct/2.9)·k_c·h_cr/(2·a_s)",
            "tension: φ_max = φ_t·(f_ct/2.9)·h_cr/(8·a_s)",
            "φ_t and s_max from Tables 7.2N and 7.3N for σ_s and the crack width",
        ),
        assumptions=(
            "Just before it cracks the section is elastic, and the stress at the edge is the tensile strength.",
        ),
        limitations=(
            SCOPE_EN,
            "Between two rows of the tables, the row with the higher stress counts.",
            "The tables are for a cover of 25 mm. With much more cover, calculate the crack width with mechanical/R-2509.",
            "Slabs up to 200 mm thick in buildings need no such check in bending if they follow the rules for detailing.",
            "The smallest steel against a sudden break is another one, see mechanical/R-2506.",
        ),
        sources=(
            en1992("7.3.2", "Smallest steel for crack control."),
            en1992("7.3.3", "Tables of bar diameters and spacings."),
        ),
        related=(
            "mechanical/R-2509",
            "mechanical/R-2506",
            "mechanical/C-1415",
        ),
        formula=_formula,
    )
)
