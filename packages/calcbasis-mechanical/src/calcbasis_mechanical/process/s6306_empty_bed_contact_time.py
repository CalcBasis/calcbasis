"""mechanical/S-6306 — carbon filter or ion exchange column by contact time."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EBCT, MECHANICS, positive, share, upright_diameter

CALC_ID = "mechanical/S-6306"


def _formula(v, ctx):
    flow = v["water_flow"] / v["columns"]
    volume = flow * v["contact_time"] / 60.0
    if v["column_diameter"] is None:
        d = upright_diameter(flow, v["surface_flow"])
    else:
        d = v["column_diameter"] / 1000.0
    area = math.pi * d**2 / 4.0
    height = volume / area
    free = v["bed_expansion"] * height
    out = {
        "bed_volume": volume,
        "diameter": d * 1000.0,
        "bed_height": height * 1000.0,
        "surface_flow_used": flow / area,
        "bed_volumes_per_hour": 60.0 / v["contact_time"],
        "shell_height": (height + free) * 1000.0,
    }
    if v["capacity"] is not None and v["ion_content"] is not None:
        treated = v["capacity"] * v["used_share"] / v["ion_content"]
        out["bed_volumes_treated"] = treated * 1000.0
        out["run_time"] = treated * 1000.0 * v["contact_time"] / 60.0
        out["treated_volume"] = treated * 1000.0 * volume
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Carbon filter or ion exchange column by empty bed contact time",
        version="1.0.0",
        summary=(
            "Bed volume, diameter and height of an activated carbon filter or an ion exchange column from the "
            "empty bed contact time and the flow per area. For ion exchange also the run length until the resin "
            "is exhausted."
        ),
        keywords=(
            "empty bed contact time",
            "EBCT",
            "activated carbon filter sizing",
            "GAC filter",
            "ion exchange column sizing",
            "water softener resin volume",
            "bed volumes per hour",
            "空床接触时间",
            "活性炭滤罐",
            "活性炭过滤器尺寸",
            "离子交换柱",
            "软化器树脂量",
            "床体积",
        ),
        inputs=(
            positive("water_flow", "Total water flow.", "m**3/h", "Q"),
            positive(
                "contact_time",
                "Empty bed contact time: bed volume over flow. From 30 s to remove chlorine to 25 min and more for organic traces.",
                "min",
                "t_e",
            ),
            positive(
                "surface_flow",
                "Flow per area of the bed. Not used if the diameter is given.",
                "m/h",
                "u_g",
                required=False,
                default=10.0,
                default_reason="4 US gal/(min·ft²), the lower end of the usual range",
            ),
            positive(
                "columns",
                "Columns in parallel.",
                "1",
                "z",
                whole=True,
                required=False,
                default=1,
                default_reason="single column",
            ),
            positive(
                "column_diameter",
                "Inside diameter of a column. Replaces the flow per area.",
                "mm",
                "D_g",
                required=False,
            ),
            Param(
                "bed_expansion",
                "Free height for backwashing as a share of the bed height.",
                unit="1",
                symbol="x_f",
                required=False,
                default=0.5,
                default_reason="example value; see the data sheet of the medium",
                hard_min=0.0,
                hard_max=2.0,
            ),
            positive(
                "capacity",
                "Total capacity of the resin per volume of bed, in equivalents.",
                "mol/L",
                "q_t",
                required=False,
            ),
            positive(
                "ion_content",
                "Ions to remove per volume of water, in equivalents (1 mmol/L of calcium counts as 2).",
                "mmol/L",
                "c_i",
                required=False,
            ),
            share(
                "used_share",
                "Share of the capacity used in each run.",
                "x_q",
                required=False,
                default=0.6,
                default_reason="example value; it depends on the regeneration",
            ),
        ),
        outputs=(
            Output("bed_volume", "Volume of each bed.", "m**3", "V_b"),
            Output("diameter", "Inside diameter of each column.", "mm", "D"),
            Output("bed_height", "Height of the bed.", "mm", "H"),
            Output("shell_height", "Bed and free height for backwashing.", "mm", "H_s"),
            Output("surface_flow_used", "Flow per area.", "m/h", "u"),
            Output("bed_volumes_per_hour", "Flow in bed volumes per hour.", "1/h", "b_h"),
            Output("bed_volumes_treated", "Bed volumes of water in each run.", "1", "n_b"),
            Output("run_time", "Time of a run.", "h", "t_r"),
            Output("treated_volume", "Water from each column in a run.", "m**3", "V_t"),
        ),
        formulas=(
            "V_b = Q·t_e/z",
            "D = √[4·Q/(π·z·u_g)], or D = D_g, u = 4·Q/(π·z·D²)",
            "H = 4·V_b/(π·D²), H_s = H·(1 + x_f)",
            "b_h = 1/t_e",
            "n_b = q_t·x_q/c_i, t_r = n_b·t_e, V_t = n_b·V_b",
        ),
        assumptions=(
            (
                "The contact time counts the whole volume of the bed; the water itself is in the pores for less "
                "than half of it."
            ),
            ("Each column gets the same share of the flow."),
        ),
        limitations=(
            ("The contact time for a substance comes from tests or from the rules of the authority."),
            (
                "The run length of a carbon filter follows from its capacity, see mechanical/S-6304, or better "
                "from a pilot column."
            ),
            ("Other ions in the water shorten the run of a resin."),
        ),
        sources=(
            EBCT,
            MECHANICS,
        ),
        related=(
            "mechanical/S-6304",
            "mechanical/S-6301",
        ),
        formula=_formula,
    )
)
