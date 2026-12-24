"""mechanical/C-8404 — Foundation of a machine tool: thickness of the concrete (GB 50040)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive, zero

CALC_ID = "mechanical/C-8404"
SCOPE = "Follows GB 50040-2020, 10.0. Such foundations need no dynamic calculation (10.0.4)."
# Table 10.0.3: thickness in m = a + b·(length or height in m)
LINES = {
    "horizontal_lathe": (0.3, 0.070, "machine_length"),
    "vertical_lathe": (0.5, 0.150, "machine_height"),
    "milling_machine": (0.2, 0.150, "machine_length"),
    "gantry_mill": (0.3, 0.075, "machine_length"),
    "slotting_machine": (0.3, 0.150, "machine_height"),
    "gantry_planer": (0.3, 0.070, "machine_length"),
    "internal_centerless_surface_grinder": (0.3, 0.080, "machine_length"),
    "guideway_grinder": (0.4, 0.080, "machine_length"),
    "thread_gear_precision_grinder": (0.4, 0.100, "machine_length"),
    "radial_drill": (0.2, 0.130, "machine_height"),
    "deep_hole_drill": (0.3, 0.050, "machine_length"),
    "jig_borer": (0.5, 0.150, "machine_length"),
    "horizontal_floor_borer": (0.3, 0.120, "machine_length"),
    "horizontal_broaching_machine": (0.3, 0.050, "machine_length"),
    "gear_cutting_machine": (0.3, 0.150, "machine_length"),
}
FIXED = {"column_drill": (0.3, 0.6), "shaper": (0.6, 1.0)}


def _formula(v, ctx):
    kind = v["machine"]
    result = {}
    if kind in FIXED:
        low, high = FIXED[kind]
        result = {"thickness": high, "least_thickness": low}
    else:
        a, b, name = LINES[kind]
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this machine needs {name}.",
                hint="Take the outer size of the machine from its drawing.",
            )
        result = {"thickness": a + b * v[name], "least_thickness": a + b * v[name]}
    length, width = v["base_length"], v["base_width"]
    if length is not None:
        if v["machine_length"] is not None and length < v["machine_length"] * (1.0 - 1e-9):
            ctx.warn(
                "short_block",
                "The block is shorter than the machine. It must not be smaller than the outline of the supports.",
            )
        if length >= 11.0 * (1.0 - 1e-9):
            ctx.warn(
                "design_as_beam",
                "For 11 m and more the standard asks for bars from a calculation as a beam or slab on elastic ground.",
            )
        elif length > 6.0 * (1.0 + 1e-9):
            ctx.warn(
                "mesh_needed",
                "Between 6 and 11 m the standard asks for a steel mesh of 8 to 14 mm bars at 150 to 250 mm in the top and in the bottom.",
            )
        if width is not None:
            volume = length * width * result["thickness"]
            result |= {"volume": volume, "block_weight": 25.0 * volume}
    weight = v["machine_weight"]
    if weight is not None:
        heavy = weight > 300.0 * (1.0 + 1e-9)
        load = 2.0 * (weight + v["workpiece_weight"])
        if v["precise_on_soft_ground"] == "yes" and heavy:
            result["preload"] = load
            ctx.warn(
                "preload",
                f"Precise machines above 300 kN on soft ground: preload the ground in steps up to {load:.4g} kN, spread like the later load.",
            )
        if "volume" in result:
            result["base_pressure"] = (weight + v["workpiece_weight"] + result["block_weight"]) / (length * width)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Foundation of a machine tool: thickness of the concrete (GB 50040)",
        version="1.0.0",
        summary="Thickness of the concrete block below a lathe, mill, planer, grinder, drill or other machine tool from its length or height, with the bars and the preload that the standard asks for, to GB 50040-2020, 10.0.",
        keywords=(
            "车床下面的混凝土",
            "机床下的混凝土厚度",
            "concrete below a lathe",
            "machine tool foundation",
            "lathe foundation",
            "milling machine",
            "planer",
            "grinding machine",
            "boring machine",
            "foundation thickness",
            "CNC machine",
            "machine foundation",
            "机床基础",
            "车床基础",
            "铣床",
            "刨床",
            "磨床",
            "镗床",
            "基础厚度",
            "金属切削机床",
            "预压",
            "GB 50040",
        ),
        inputs=(
            Param(
                "machine",
                "Kind of machine. machine_height counts for vertical_lathe, slotting_machine and radial_drill, machine_length for the others. column_drill and shaper have a fixed range.",
                kind="choice",
                choices=(
                    "horizontal_lathe",
                    "vertical_lathe",
                    "milling_machine",
                    "gantry_mill",
                    "slotting_machine",
                    "gantry_planer",
                    "internal_centerless_surface_grinder",
                    "guideway_grinder",
                    "thread_gear_precision_grinder",
                    "radial_drill",
                    "deep_hole_drill",
                    "jig_borer",
                    "horizontal_floor_borer",
                    "horizontal_broaching_machine",
                    "gear_cutting_machine",
                    "column_drill",
                    "shaper",
                ),
            ),
            positive("machine_length", "Outer length of the machine.", "m", "L", False),
            positive("machine_height", "Outer height of the machine.", "m", "h", False),
            positive("base_length", "Length of the concrete block.", "m", "l_b", False),
            positive("base_width", "Width of the concrete block.", "m", "b_b", False),
            positive("machine_weight", "Weight of the machine.", "kN", "G_m", False),
            zero("workpiece_weight", "Weight of the heaviest workpiece.", "kN", "G_w", "no workpiece"),
            Param(
                "precise_on_soft_ground",
                "yes for a machine of high precision on soft ground.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most machines need no preload",
            ),
        ),
        outputs=(
            Output("thickness", "Thickness of the concrete.", "m", "t"),
            Output("least_thickness", "Lower end of the range, column_drill and shaper.", "m", "t_min"),
            Output("volume", "Volume of the block.", "m**3", "V"),
            Output("block_weight", "Weight of the block at 25 kN/m³.", "kN", "G_b"),
            Output("base_pressure", "Mean pressure on the ground.", "kPa", "p"),
            Output("preload", "Load for the preload of soft ground.", "kN", "P_v"),
        ),
        formulas=(
            "lathes, m: horizontal 0.3 + 0.070·L, vertical 0.5 + 0.150·h",
            "mills and slotters: 0.2 + 0.150·L, gantry mill 0.3 + 0.075·L, slotting machine 0.3 + 0.150·h",
            "planers: gantry planer 0.3 + 0.070·L, shaper 0.6 to 1.0",
            "grinders: internal, centerless, surface 0.3 + 0.080·L, guideway 0.4 + 0.080·L, thread, gear, precision external 0.4 + 0.100·L",
            "drills: radial 0.2 + 0.130·h, deep hole 0.3 + 0.050·L, column 0.3 to 0.6",
            "borers: jig 0.5 + 0.150·L, horizontal and floor type 0.3 + 0.120·L",
            "broaching machine, horizontal: 0.3 + 0.050·L; gear cutting: 0.3 + 0.150·L",
            "G_b = 25·l_b·b_b·t, p = (G_m + G_w + G_b)/(l_b·b_b), P_v = 2·(G_m + G_w)",
        ),
        assumptions=(
            "The machine stands on its own block.",
            "For column_drill and shaper the block takes the upper value of the range.",
        ),
        limitations=(
            SCOPE,
            "The thickness is a value from practice, not from a calculation of the deflection. Makers of precise machines often ask for more.",
            "The table counts below the machine; pits and channels need the same thickness below them only if the maker says so.",
            "Keep the blocks of large and precise machines apart from the columns of the building (10.0.7).",
            "For vibration from the floor see C-8405.",
        ),
        sources=(gb50040("10.0.3 to 10.0.7 and Table 10.0.3", "Thickness, bars and preload."),),
        related=(
            "mechanical/C-8405",
            "mechanical/C-5002",
        ),
        formula=_formula,
    )
)
