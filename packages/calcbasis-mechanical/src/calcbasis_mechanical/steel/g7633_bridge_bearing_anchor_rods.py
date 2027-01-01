"""mechanical/G-7633 — anchor rods of a bridge bearing, AASHTO LRFD 3.10.9 and 14.8.3 after the FHWA superstructure manual."""

from __future__ import annotations

from math import pi

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7633"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    if v["seismic_coefficient"] == 0.0 and v["horizontal_load"] == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: there is no horizontal load. No result is returned.",
            hint="Enter horizontal_load or a seismic coefficient.",
        )
    count, diameter = v["rods"], v["rod_diameter"]
    seismic = v["seismic_coefficient"] * v["permanent_load"]
    load = max(seismic, v["horizontal_load"])
    factor = 0.38 if v["threads"] == "in_plane" else 0.48
    shear = v["shear_factor"] * factor * count * pi * diameter**2 / 4.0 * v["tensile_strength"] / 1000.0
    bearing = v["bearing_factor"] * 0.85 * v["concrete_strength"] * v["confinement_factor"]
    area = load / count * 1000.0 / (0.5 * bearing)
    out = {
        "shear_ratio": load / shear,
        "embedment": area / diameter,
        "horizontal_force": load,
        "shear_resistance": shear,
        "bearing_stress": bearing,
        "bearing_area": area,
    }
    if out["shear_ratio"] > 1.0:
        ctx.warn("shear", "The rods are too weak in shear: use more or larger rods.")
    if v["embedment_length"] is not None:
        out["embedment_ratio"] = out["embedment"] / v["embedment_length"]
        if out["embedment_ratio"] > 1.0:
            ctx.warn("embedment", "The rods are not embedded deep enough for the horizontal load.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Anchor rods of a bridge bearing: shear and embedment for horizontal load (AASHTO LRFD)",
        version="1.0.0",
        summary="Shear resistance of the anchor rods of a bridge bearing and the embedment that they need in the concrete, for a horizontal load or for the least seismic connection force.",
        keywords=(
            "bridge bearing anchor bolts horizontal load",
            "anchor rod embedment length bearing on concrete AASHTO C14.8.3.1",
            "minimum seismic connection force 0.15 dead load",
            "masonry plate anchor rod shear",
            "桥梁支座 锚栓 抗剪 埋深",
            "支座锚固螺栓 水平力 AASHTO",
            "桥梁 地脚螺栓 最小地震连接力",
        ),
        inputs=(
            Param(
                "permanent_load",
                "Vertical reaction of the bearing from permanent load.",
                unit="kN",
                symbol="P_D",
                **_POS,
            ),
            Param(
                "seismic_coefficient",
                "Share of the permanent reaction that is taken as horizontal connection force.",
                unit="1",
                symbol="k_EQ",
                default=0.15,
                default_reason="Seismic zone 1 in the example. Enter 0 to leave it out.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "horizontal_load",
                "Other factored horizontal load on the bearing.",
                unit="kN",
                symbol="H_u",
                default=0.0,
                default_reason="None.",
                hard_min=0.0,
            ),
            Param("rods", "Number of rods.", unit="1", symbol="n", whole=True, hard_max=40, **_POS),
            Param("rod_diameter", "Nominal diameter of a rod.", unit="mm", symbol="d", **_POS, metric_thread=True),
            Param("tensile_strength", "Tensile strength of the rods.", unit="MPa", symbol="F_ub", **_POS),
            Param(
                "threads",
                "Threads in the shear plane or not.",
                kind="choice",
                choices=("in_plane", "not_in_plane"),
                default="in_plane",
                default_reason="Safe side.",
            ),
            Param("concrete_strength", "Compressive strength of the concrete.", unit="MPa", symbol="f'_c", **_POS),
            Param(
                "confinement_factor",
                "Factor m for concrete around the loaded area.",
                unit="1",
                symbol="m",
                default=1.0,
                default_reason="Safe side, as in the example.",
                hard_max=2.0,
                **_POS,
            ),
            Param(
                "embedment_length",
                "Embedment of the rods, to be checked.",
                unit="mm",
                symbol="L_emb",
                required=False,
                **_POS,
            ),
            Param(
                "shear_factor",
                "Resistance factor for the rods in shear.",
                unit="1",
                symbol="φ_s",
                default=0.75,
                default_reason="Value of the example, A307 rods.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "bearing_factor",
                "Resistance factor for bearing on concrete.",
                unit="1",
                symbol="φ_b",
                default=0.7,
                default_reason="Value of the example.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("shear_ratio", "Horizontal force over the shear resistance.", "1", "η_v"),
            Output("embedment", "Embedment that is needed.", "mm", "L_req"),
            Output("embedment_ratio", "Needed over present embedment.", "1", "η_L"),
            Output("horizontal_force", "Horizontal design force of the bearing.", "kN", "H", intermediate=True),
            Output("shear_resistance", "Factored shear resistance of all rods.", "kN", "R_r", intermediate=True),
            Output("bearing_stress", "Largest bearing stress on the concrete.", "MPa", "f_b", intermediate=True),
            Output("bearing_area", "Diameter times embedment that one rod needs.", "mm^2", "A_1", intermediate=True),
        ),
        formulas=(
            "H = max(k_EQ·P_D, H_u)",
            "R_r = φ_s·k_t·n·(π·d²/4)·F_ub",
            "k_t = 0.48, or 0.38 with threads in the shear plane",
            "f_b = φ_b·0.85·f'_c·m",
            "A_1 = 2·H/(n·f_b), L_req = A_1/d",
        ),
        assumptions=(
            "The bearing stress along the rod falls in a straight line from f_b at the top to zero at the end.",
            "All rods share the load.",
        ),
        limitations=(
            "Uplift, bending of the rods in a grout layer, edge distance and breakout of the concrete are not checked.",
            "The coefficient 0.15 is for seismic zone 1. Other zones need a seismic analysis.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "8.2.6.3 (pages 8.46 to 8.47) and 6.6.4.2.5.2",
                "The example prints 11.8 kip, 26.0 kip, 2.38 ksi, 5.0 in² and 5.7 in.",
            ),
        ),
        related=(
            "mechanical/G-7632",
            "mechanical/G-7628",
        ),
        formula=_formula,
    )
)
