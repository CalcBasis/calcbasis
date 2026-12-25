"""mechanical/R-8413 — Spalling of concrete in a fire (EN 1992-1-2)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    CYLINDER,
    check_range,
)
from ._fire_en import BAR_PROCESS, SCOPE_FIRE, en1992_fire, steel_in_fire

CALC_ID = "mechanical/R-8413"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("en1992", f, fy, CALC_ID)
    limit = v["moisture_limit"]
    wet = 100.0 * v["moisture"] / limit
    result = {"moisture_use": wet}
    if f > 80.0 * (1.0 + 1e-9) or (f >= 55.0 * (1.0 - 1e-9) and v["silica_fume"] >= 6.0 * (1.0 - 1e-9)):
        ctx.warn(
            "high_strength",
            "This concrete needs one of the methods A to D of 6.2: a mesh near the surface, a concrete that is proven not to spall, a protective layer, or more than 2 kg/m³ of polypropylene fibres.",
        )
    elif wet >= 100.0 * (1.0 - 1e-9):
        ctx.warn(
            "spalling",
            "The concrete is wet enough for explosive spalling. Look closer at it, or check the strength without the cover of one bar.",
        )
    if v["axis_distance"] >= 70.0 * (1.0 - 1e-9):
        result |= {"mesh_spacing": 100.0, "mesh_diameter": 4.0}
        ctx.warn("mesh", "The cover is thick. Unless tests show that it stays on, put a mesh into it.")
    given = [v[k] for k in ("width", "effective_depth", "bar_area", "bars", "bar_temperature", "bare_temperature")]
    if any(x is not None for x in given):
        if any(x is None for x in given):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the bending strength needs width, effective_depth, bar_area, bars, bar_temperature and bare_temperature.",
                hint="Give all six, or none.",
            )
        width, d, area, count, warm, hot = given
        if hot < warm:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: bare_temperature is below bar_temperature.",
                hint="The bar without cover is the hotter one.",
            )
        good, bad = steel_in_fire(v["bar_process"], warm)[0], steel_in_fire(v["bar_process"], hot)[0]

        def bend(pull):
            block_depth = pull / (width * f)
            if block_depth > 0.5 * d:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the bars are too strong for this section.",
                    hint="Check width, effective_depth and the bars.",
                )
            return pull * (d - block_depth / 2.0) / 1e6

        whole = bend(count * area * good * fy)
        less = bend(area * fy * ((count - 1.0) * good + bad))
        result |= {"whole_strength": whole, "spalled_strength": less, "strength_left": 100.0 * less / whole}
        if v["moment"] is not None:
            result["utilization"] = 100.0 * v["moment"] / less
            if v["moment"] > less * (1.0 + 1e-9):
                ctx.warn("overloaded", "The section does not carry the moment when one bar loses its cover.")
    elif v["moment"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: moment needs the section and its bars.",
            hint="Give width, effective_depth, bar_area, bars and both temperatures.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Spalling of concrete in a fire (EN 1992-1-2)",
        version="1.0.0",
        summary="Whether explosive spalling is to be expected in a fire, the mesh that holds a thick cover, and the bending strength of a beam or slab when one bar loses its cover, to EN 1992-1-2, 4.5 and 6.2.",
        keywords=(
            "fire",
            "spalling",
            "explosive spalling",
            "moisture",
            "surface mesh",
            "high strength concrete",
            "silica fume",
            "polypropylene fibres",
            "EN 1992-1-2",
            "Eurocode 2",
            "欧标",
            "抗火",
            "爆裂",
            "剥落",
            "高强混凝土",
        ),
        inputs=(
            CYLINDER,
            positive("moisture", "Moisture of the concrete, by weight.", "percent", "u"),
            Param(
                "moisture_limit",
                "Moisture below which explosive spalling is unlikely.",
                unit="percent",
                symbol="k_u",
                default=3.0,
                default_reason="recommended value (4.5.1)",
                hard_min=2.5,
                hard_max=3.0,
            ),
            positive("axis_distance", "Distance from the surface to the middle of the bars.", "mm", "a"),
            Param(
                "silica_fume",
                "Silica fume in the concrete, by weight of the cement.",
                unit="percent",
                symbol="p_s",
                default=0.0,
                default_reason="no silica fume",
                hard_min=0.0,
                hard_max=30.0,
            ),
            positive("width", "Width of the pressed concrete, inside the 500 °C line.", "mm", "b", False),
            positive("effective_depth", "Effective depth of the bars.", "mm", "d", False),
            positive("bar_area", "Area of one bar, or of one bundle.", "mm**2", "A_1", False),
            Param(
                "bars",
                "Number of bars or bundles in tension.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1.0,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "bar_temperature",
                "Mean temperature of the bars with their cover.",
                unit="degC",
                symbol="θ_s",
                hard_min=20.0,
                hard_max=1200.0,
                required=False,
            ),
            Param(
                "bare_temperature",
                "Temperature of the bar that has lost its cover.",
                unit="degC",
                symbol="θ_1",
                hard_min=20.0,
                hard_max=1200.0,
                required=False,
            ),
            BAR_PROCESS,
            Param(
                "yield_strength",
                "Characteristic yield strength of the bars.",
                unit="MPa",
                symbol="f_yk",
                default=500.0,
                default_reason="B500 bars",
                hard_min=250.0,
                hard_max=600.0,
            ),
            positive("moment", "Design moment in the fire.", "kN*m", "M_fi", False),
        ),
        outputs=(
            Output("moisture_use", "Moisture over its limit. From 100 % on look closer at spalling.", "percent", "η_u"),
            Output("mesh_spacing", "Largest spacing of a mesh in the cover, if it needs one.", "mm", "s_m"),
            Output("mesh_diameter", "Least diameter of its wires.", "mm", "φ_m"),
            Output("whole_strength", "Bending strength in the fire with all cover in place.", "kN*m", "M_0"),
            Output("spalled_strength", "Bending strength when one bar has lost its cover.", "kN*m", "M_1"),
            Output("strength_left", "The second over the first.", "percent", "r_M"),
            Output("utilization", "Moment over the strength without this cover.", "percent", "η"),
        ),
        formulas=(
            "η_u = u/k_u",
            "a ≥ 70 mm: s_m = 100 mm, φ_m = 4 mm",
            "M = F·[d − F/(2·b·f_ck)]",
            "M_0 with F = n·A_1·k_s(θ_s)·f_yk",
            "M_1 with F = A_1·f_yk·[(n − 1)·k_s(θ_s) + k_s(θ_1)]",
            "r_M = M_1/M_0, η = M_fi/M_1",
        ),
        assumptions=(
            "The other bars keep the temperature that they have in a section without spalling.",
            "The pressed concrete is cold and has an even stress of f_ck. The partial factors in a fire are 1.0.",
        ),
        limitations=(
            SCOPE_FIRE,
            "Dry concrete of exposure class X0 or XC1 may be taken as dry enough. Members that follow the tables with normal concrete need no more checks for explosive spalling.",
            "The check with one bar is for beams, slabs and members in tension. It is not needed where tests show the right behaviour, or for slabs with many even bars and beams wider than 400 mm with more than 8 bars.",
            "For concrete above C80/95, and for C55/67 to C80/95 with 6 % silica fume or more, use one of the methods A to D of 6.2.",
            "Whether the concrete spalls also depends on the load, the aggregate and how fast the fire grows.",
        ),
        sources=(
            en1992_fire("4.5.1, 4.5.2", "Moisture limit, loss of the cover of one bar, and the mesh."),
            en1992_fire("6.2", "High strength concrete."),
            en1992_fire("3.2.3, Table 3.2a", "Strength of hot steel."),
        ),
        related=(
            "mechanical/R-8409",
            "mechanical/R-8406",
            "mechanical/R-8401",
        ),
        formula=_formula,
    )
)
