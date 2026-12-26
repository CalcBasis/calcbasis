"""mechanical/Y-1003 — material removal rate in turning, milling and drilling."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ISCAR, SHAPE, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-1003"


MILL = ("width_of_cut", "feed_rate")
TURN = ("feed_per_turn", "cutting_speed", "diameter")


def _formula(v, ctx):
    process = v["process"]
    if process == "milling":
        need(CALC_ID, v, ("depth_of_cut", *MILL), process)
        reject_unused(CALC_ID, v, (*TURN, "pilot_diameter"), process)
        rate = v["depth_of_cut"] * v["width_of_cut"] * v["feed_rate"] / 1000.0
    else:
        need(CALC_ID, v, TURN, process)
        reject_unused(CALC_ID, v, MILL, process)
        sweep, d = v["cutting_speed"] * v["feed_per_turn"], v["diameter"]
        if process == "drilling":
            reject_unused(CALC_ID, v, ("depth_of_cut",), process)
            pilot = v["pilot_diameter"] or 0.0
            if pilot >= d:
                raise scope_error(CALC_ID, "the hole is already as wide as the drill.", "Check the two diameters.")
            rate = sweep * (d - pilot) * (d + pilot) / (4.0 * d)
        else:
            need(CALC_ID, v, ("depth_of_cut",), process)
            reject_unused(CALC_ID, v, ("pilot_diameter",), process)
            depth = v["depth_of_cut"]
            if depth > d / 2.0:
                raise scope_error(
                    CALC_ID, "the depth of cut is more than the radius.", "The depth is measured on the radius."
                )
            rate = sweep * depth * (1.0 - depth / d)
    out = {"removal_rate": rate}
    if v["volume"] is not None:
        out["time"] = v["volume"] / rate
    if v["density"] is not None:
        out["chip_mass_rate"] = v["density"] * rate * 60.0e-6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Material removal rate in turning, milling and drilling",
        version="1.0.0",
        summary="Volume of metal removed per minute in turning, boring, milling and drilling, with the time for a given volume and the mass of chips per hour.",
        keywords=(
            "material removal rate",
            "metal removal rate",
            "MRR",
            "chip volume",
            "材料去除率",
            "金属切除率",
            "切屑量",
            "去除率",
        ),
        inputs=(
            Param("process", "Kind of cut.", kind="choice", choices=("turning", "boring", "milling", "drilling")),
            Param(
                "depth_of_cut",
                "Depth of cut in turning and boring (on the radius), axial depth in milling.",
                unit="mm",
                symbol="a_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "feed_per_turn",
                "Feed per turn in turning, boring and drilling.",
                unit="mm",
                symbol="f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cutting_speed",
                "Cutting speed at the diameter given, in turning, boring and drilling.",
                unit="m/min",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter",
                "Diameter before a turning cut, bore after a boring cut, or diameter of the drill.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width_of_cut",
                "Radial width of cut in milling.",
                unit="mm",
                symbol="a_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "feed_rate",
                "Feed rate in milling.",
                unit="mm/min",
                symbol="v_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pilot_diameter",
                "Diameter of a hole that is there before drilling.",
                unit="mm",
                symbol="d_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume",
                "Volume to remove, for the time.",
                unit="cm**3",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the material, for the mass of chips.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("removal_rate", "Volume removed per minute.", "cm**3/min", "Q"),
            Output("time", "Cutting time for the volume.", "min", "t"),
            Output("chip_mass_rate", "Mass of chips per hour of cutting.", "kg/hour", "m_c"),
        ),
        formulas=(
            "Q = v_c·a_p·f·(1 − a_p/D) (turning, boring)",
            "Q = a_p·a_e·v_f/1000 (milling)",
            "Q = v_c·f·(D² − d_0²)/(4·D) (drilling)",
            "t = V/Q, m_c = ρ·Q",
        ),
        assumptions=(
            "The tool is fully in the cut.",
            "In turning and boring the exact ring is counted; the usual product v_c·a_p·f is larger by the factor 1/(1 − a_p/D).",
        ),
        limitations=("Loose chips take many times the volume of the solid metal.",),
        sources=(
            SHAPE,
            ISCAR,
        ),
        related=(
            "mechanical/Y-1205",
            "mechanical/Y-1002",
            "mechanical/Y-2002",
        ),
        formula=_formula,
    )
)
