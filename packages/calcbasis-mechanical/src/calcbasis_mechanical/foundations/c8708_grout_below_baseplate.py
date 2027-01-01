"""mechanical/C-8708 — Grout below base plates: volume and bearing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, gb50010
from ._gb import gb50040, positive, zero

CALC_ID = "mechanical/C-8708"
SCOPE = "Follows GB 50040-2020 for the layer and GB/T 50010-2010 for the pressure on the concrete. The data sheet of the grout comes first."


def _formula(v, ctx):
    count, layer, more = round(v["plate_count"]), v["grout_thickness"], v["grout_margin"]
    length, width = v["plate_length"], v["plate_width"]
    area = length * width
    bed = count * (length + 2.0 * more) * (width + 2.0 * more) * layer / 1e9
    given = [v[n] is not None for n in ("pocket_count", "pocket_size", "pocket_depth", "bolt_diameter")]
    if any(given) and not all(given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: pockets need pocket_count, pocket_size, pocket_depth and bolt_diameter.",
            hint="Leave out all four when there are no pockets.",
        )
    pockets = 0.0
    if all(given):
        d, a = v["bolt_diameter"], v["pocket_size"]
        if a <= d:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the pocket is not wider than the bolt.",
                hint="pocket_size is the side or the diameter of the pocket.",
            )
        hollow = a**2 if v["pocket_shape"] == "square" else math.pi * a**2 / 4.0
        pockets = v["pocket_count"] * (hollow - math.pi * d**2 / 4.0) * v["pocket_depth"] / 1e9
    net = bed + pockets
    result = {
        "layer_volume": bed,
        "pocket_volume": pockets,
        "net_volume": net,
        "order_volume": net * (1.0 + v["loss"] / 100.0),
    }
    if v["grout_density"] is not None:
        result["order_mass"] = result["order_volume"] * v["grout_density"]
    if layer < 50.0 * (1.0 - 1e-9):
        ctx.warn("grout_too_thin", "GB 50040, 3.2.4 asks for a grout layer of at least 50 mm.")
    free = v["edge_distance"]
    if free is not None and free < 100.0 * (1.0 - 1e-9):
        ctx.warn(
            "plate_near_the_edge",
            "GB 50040, 3.2.4 asks for at least 100 mm from the base of the machine to the edge of the foundation.",
        )
    if (v["plate_load"] is None) != (v["concrete"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the bearing check needs plate_load and concrete.",
            hint="Leave out both for the volume alone.",
        )
    if v["plate_load"] is not None:
        reach = min(free or 0.0, length, width)
        spread = math.sqrt((length + 2.0 * reach) * (width + 2.0 * reach) / area)
        even = 1.0 if v["pressure"] == "even" else 0.75
        strength = even * spread * 0.85 * CONCRETE[v["concrete"]][0] * area / 1000.0
        result["bearing_pressure"] = 1000.0 * v["plate_load"] / area
        result["bearing_resistance"] = strength
        result["bearing_utilization"] = 100.0 * v["plate_load"] / strength
        if v["plate_load"] > strength * (1.0 + 1e-9):
            ctx.warn(
                "concrete_overloaded",
                "The concrete below the grout is overloaded. Use a larger plate or a higher grade.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Grout below base plates: volume and bearing",
        version="1.0.0",
        summary="Volume of the grout below machine base plates and in anchor bolt pockets, its least thickness and distance to the edge to GB 50040-2020, and the pressure on the concrete below it to GB/T 50010, Appendix D.",
        keywords=(
            "grout volume",
            "base plate grout",
            "machine grouting",
            "non-shrink grout",
            "secondary grouting",
            "bolt pocket grout",
            "local bearing",
            "二次灌浆",
            "灌浆料用量",
            "灌浆层厚度",
            "无收缩灌浆",
            "底板灌浆",
            "预留孔灌浆",
            "局部承压",
            "GB 50040",
        ),
        inputs=(
            Param(
                "plate_count",
                "Number of equal base plates.",
                unit="1",
                symbol="n_p",
                whole=True,
                hard_min=1.0,
                default=1.0,
                default_reason="one",
            ),
            positive("plate_length", "Length of one plate.", "mm", "L"),
            positive("plate_width", "Width of one plate.", "mm", "B"),
            positive("grout_thickness", "Thickness of the grout layer.", "mm", "t_g"),
            zero(
                "grout_margin",
                "Width of the grout beyond the plate on each side.",
                "mm",
                "m_g",
                "grout below the plate only",
            ),
            Param(
                "pocket_count",
                "Number of anchor bolt pockets, all plates together.",
                unit="1",
                symbol="n_k",
                whole=True,
                hard_min=1.0,
                required=False,
            ),
            Param(
                "pocket_shape",
                "Section of the pockets.",
                kind="choice",
                choices=("square", "round"),
                default="square",
                default_reason="the larger volume",
            ),
            positive("pocket_size", "Side or diameter of a pocket.", "mm", "a_p", False),
            positive("pocket_depth", "Depth of a pocket below the grout layer.", "mm", "h_p", False),
            positive("bolt_diameter", "Diameter of the bolts in the pockets.", "mm", "d", False, metric_thread=True),
            Param(
                "loss",
                "Extra grout for waste, formwork and rough concrete.",
                unit="percent",
                symbol="w",
                default=0.0,
                default_reason="the net volume; add what your site needs",
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive(
                "grout_density", "Dry grout needed for one cubic metre, from the data sheet.", "t/m**3", "ρ_g", False
            ),
            positive("edge_distance", "Distance from the plate to the edge of the foundation.", "mm", "c", False),
            positive("plate_load", "Design load on one plate, to check the concrete below it.", "kN", "F_l", False),
            Param(
                "concrete",
                "Grade of the foundation.",
                kind="choice",
                choices=tuple(CONCRETE),
                symbol="C",
                required=False,
            ),
            Param(
                "pressure",
                "Pressure below the plate.",
                kind="choice",
                choices=("even", "uneven"),
                default="uneven",
                default_reason="the lower resistance",
            ),
        ),
        outputs=(
            Output("layer_volume", "Grout below the plates.", "m**3", "V_l"),
            Output("pocket_volume", "Grout in the pockets.", "m**3", "V_p"),
            Output("net_volume", "Both together.", "m**3", "V_n"),
            Output("order_volume", "Volume with the extra.", "m**3", "V_o"),
            Output("order_mass", "Dry grout to order.", "t", "m_g"),
            Output("bearing_pressure", "Pressure below the plate.", "MPa", "p_l"),
            Output("bearing_resistance", "Load that the concrete below one plate can carry.", "kN", "F_R"),
            Output("bearing_utilization", "Load over this resistance.", "percent", "η"),
        ),
        formulas=(
            "V_l = n_p·(L + 2·m_g)·(B + 2·m_g)·t_g",
            "V_p = n_k·(a_p² − π·d²/4)·h_p, round: π·a_p²/4 for a_p²",
            "V_n = V_l + V_p, V_o = V_n·(1 + w)",
            "F_R = ω·β_l·0.85·f_c·L·B, ω = 1 even, 0.75 uneven",
            "β_l = √((L + 2·b_r)·(B + 2·b_r)/(L·B)), b_r = min(c, L, B)",
        ),
        assumptions=(
            "The concrete is counted as plain concrete. Steel against splitting gives more (C-1408).",
            "The grout is one grade stronger than the foundation, as 3.2.4 asks, so the concrete below it governs.",
            "Without edge_distance no spread of the load is counted.",
        ),
        limitations=(
            SCOPE,
            "The strength of the plate, of leveling screws and of the grout itself is not checked.",
            "Holes in the plate and shear keys below it change the volume.",
        ),
        sources=(
            gb50040("3.2.4, 3.2.5", "Grout layer of at least 50 mm, distance to the edge, pockets."),
            gb50010("6.6.2, D.5.1", "Area of the spread load, local bearing of plain concrete."),
        ),
        related=(
            "mechanical/C-8701",
            "mechanical/C-1408",
            "mechanical/C-4508",
        ),
        formula=_formula,
    )
)
