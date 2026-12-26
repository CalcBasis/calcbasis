"""mechanical/J-4502 — seismic capacity index of an existing brick building (GB 50023)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import gb50023, missing, wrong

CALC_ID = "mechanical/J-4502"


_INTENSITY = {"6": 0.7, "7": 1.0, "7_15": 1.25, "8": 1.5, "8_30": 2.0, "9": 2.5}
_SHEAR = {  # f_vm and f_vk in MPa, notes to Appendix B
    "M0.4": (0.08, 0.05),
    "M1": (0.125, 0.08),
    "M2.5": (0.20, 0.13),
    "M5": (0.28, 0.19),
    "M10": (0.40, 0.27),
}
_WALLS = {  # factor λ_0 and compression per storey in MPa, last rows of Tables B.0.1
    "partition": (0.75, 0.06),
    "partition_window": (0.75, 0.09),
    "cross": (1.0, 0.10),
    "cross_door": (1.0, 0.12),
    "long_opening": (1.0, 0.16),
}


def _reference(v) -> float:
    """Reference area rate for 12 kPa. The tables give the lower storeys of a building one value, the largest."""
    n, i = v["storeys"], v["storey"]
    if n is None or i is None:
        raise missing(
            CALC_ID,
            "the reference area rate needs storeys and storey.",
            "Or give reference_rate_given from Appendix B.",
        )
    if i > n:
        raise wrong(CALC_ID, "the storey is above the building.", "storey is at most storeys.")
    mean, characteristic = _SHEAR[v["mortar"]]
    duty, stress = _WALLS[v["wall_type"]]
    lower = 1 if n < 3 else 2 if n < 5 else 3
    group = range(1, lower + 1) if i <= lower else (i,)
    return max(
        0.16
        * duty
        * 0.012
        / (characteristic * math.sqrt(1.0 + stress * (n - k + 1) / mean))
        * (n + k)
        * (n - k + 1)
        / (n + 1)
        for k in group
    )


def _formula(v, ctx):
    rate = v["reference_rate_given"] if v["reference_rate_given"] is not None else _reference(v)
    rate *= v["floor_load"] / 12.0
    intensity = _INTENSITY[v["intensity"]] * v["site_factor"]
    defects = v["system_factor"] * v["local_factor"]
    if v["wall_area"] >= v["floor_area"]:
        raise wrong(CALC_ID, "the walls are as large as the storey.", "Check wall_area and floor_area.")
    if v["reference_rate_given"] is None and v["storeys"] > 6:
        ctx.warn(
            "many_storeys",
            "The tables of Appendix B end at six storeys. The equation goes on, but check the limits of 5.2.1 and 5.2.16.",
        )
    mean = v["wall_area"] / (v["floor_area"] * rate * intensity)
    out = {
        "index": defects * mean,
        "mean_index": mean,
        "reference_rate": rate,
        "intensity_factor": intensity,
        "needed_area": v["floor_area"] * rate * intensity / defects,
    }
    lowest = out["index"]
    if v["pier_area"] is not None:
        stiff, near = v["stiffness_share"], v["tributary_area"]
        if stiff is None and v["floor"] != "flexible":
            raise missing(CALC_ID, "this floor shares the load by stiffness.", "Give stiffness_share.")
        if near is None and v["floor"] != "rigid":
            raise missing(CALC_ID, "this floor shares the load by the distance of the walls.", "Give tributary_area.")
        if v["floor"] == "rigid":
            served = stiff * v["floor_area"]
        elif v["floor"] == "flexible":
            served = near
        else:
            served = 0.5 * (stiff * v["floor_area"] + near)
        out["pier_floor_area"] = served
        out["pier_index"] = defects * v["pier_area"] / (served * rate * intensity)
        lowest = min(lowest, out["pier_index"])
    if lowest < 1.0 - 1e-9:
        ctx.warn("below_one", "An index is below 1.0: the building needs strengthening or another measure.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic capacity index of an existing brick building (GB 50023)",
        version="1.0.0",
        summary="Index of the seismic capacity of one storey of an existing multi-storey brick building, and of a single pier, from the area of its walls and the factors for defects of the building.",
        keywords=(
            "seismic appraisal",
            "existing brick building",
            "seismic capacity index",
            "wall area ratio",
            "抗震鉴定",
            "综合抗震能力指数",
            "平均抗震能力指数",
            "基准面积率",
            "体系影响系数",
            "局部影响系数",
            "masonry",
            "砌体结构",
            "GB 50023",
        ),
        inputs=(
            Param(
                "wall_area",
                "Net area of the walls of the storey in the direction checked, at mid-height, without piers higher than four times their length.",
                unit="m**2",
                symbol="A_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_area",
                "Plan area of the storey.",
                unit="m**2",
                symbol="A_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "intensity",
                "Seismic intensity of the site. 7_15: 0.15g. 8_30: 0.30g.",
                kind="choice",
                choices=("6", "7", "7_15", "8", "8_30", "9"),
            ),
            Param(
                "reference_rate_given",
                "Reference area rate from the tables of Appendix B. Leave it out to calculate it from the next inputs.",
                symbol="ξ_0g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_type",
                "Walls for the reference rate. partition: self-bearing. cross: load-bearing cross wall. long: load-bearing long wall. The second word tells the openings.",
                kind="choice",
                choices=("partition", "partition_window", "cross", "cross_door", "long_opening"),
                required=False,
                default="cross",
                default_reason="load-bearing cross walls without openings",
            ),
            Param(
                "mortar",
                "Strength of the mortar found in the building.",
                kind="choice",
                choices=("M0.4", "M1", "M2.5", "M5", "M10"),
                required=False,
                default="M2.5",
                default_reason="common in old buildings; test it (mechanical/J-4510)",
            ),
            Param("storeys", "Number of storeys.", symbol="n", required=False, hard_min=1.0, whole=True, hard_max=9),
            Param(
                "storey",
                "Storey that is checked, 1 at the ground.",
                symbol="i",
                required=False,
                hard_min=1.0,
                whole=True,
                hard_max=9,
            ),
            Param(
                "floor_load",
                "Gravity load of the storey for earthquakes per plan area.",
                unit="kPa",
                symbol="g_E",
                required=False,
                default=12.0,
                default_reason="value of the tables",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "site_factor",
                "Factor for ridges, steep slopes and other bad ground, 1.1 to 1.6.",
                symbol="k_g",
                required=False,
                default=1.0,
                default_reason="ordinary ground",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.6,
            ),
            Param(
                "system_factor",
                "Factor ψ_1 for defects of the whole building, Table 5.2.14-1: the product of all that apply.",
                symbol="ψ_1",
                required=False,
                default=1.0,
                default_reason="no defect",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "local_factor",
                "Factor ψ_2 for parts that could fall, Table 5.2.14-2: the lowest one.",
                symbol="ψ_2",
                required=False,
                default=1.0,
                default_reason="no defect",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pier_area",
                "Net area of one pier, to check it on its own.",
                unit="m**2",
                symbol="A_ij",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stiffness_share",
                "Stiffness of the pier over that of all piers of the storey.",
                symbol="r_K",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "tributary_area",
                "Plan area up to half the distance to the next walls.",
                unit="m**2",
                symbol="A_b0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor",
                "Floors for the load on the pier. rigid: cast concrete. medium: precast slabs. flexible: timber.",
                kind="choice",
                choices=("rigid", "medium", "flexible"),
                required=False,
                default="medium",
                default_reason="precast slabs",
            ),
        ),
        outputs=(
            Output("index", "Combined index β_c of the storey. The storey passes from 1.0.", "1", "β_c"),
            Output("mean_index", "Mean index β without the factors for defects.", "1", "β"),
            Output("reference_rate", "Reference area rate for the load of the floors.", "1", "ξ_0"),
            Output("intensity_factor", "Factor for the intensity, with the ground.", "1", "λ"),
            Output("needed_area", "Wall area for an index of 1.0.", "m**2", "A_req"),
            Output("pier_index", "Combined index of the pier.", "1", "β_cij"),
            Output("pier_floor_area", "Plan area that the pier serves.", "m**2", "A_bij"),
        ),
        formulas=(
            "β = A_i/(A_b·ξ_0·λ), β_c = ψ_1·ψ_2·β ≥ 1",
            "ξ_0 = 0.16·λ_0·g_E·(n + i)·(n - i + 1)/((n + 1)·f_vk·√(1 + σ_0/f_vm))",
            "β_cij = ψ_1·ψ_2·A_ij/(A_bij·ξ_0·λ)",
            "A_bij = r_K·A_b rigid, A_b0 flexible, mean of both for medium",
        ),
        assumptions=(
            "Class A buildings of the standard: 30 more years of use.",
            "The reference rate follows the equation in the notes to Appendix B. It meets the printed tables within about 4 percent; for a close result give the printed value.",
        ),
        limitations=(
            "GB 50023-2009 is in force, but GB 55021-2021 has replaced its mandatory clauses since April 2022 and goes first.",
            "Second level of the appraisal, for buildings that fail the first level (5.2.9). Check both directions and all storeys.",
            "Buildings with uneven mass or stiffness, or with more than 6, 5 or 3 storeys at intensity 7, 8 or 9, need the check of 5.3 (5.2.16).",
            "For M0.4 mortar put another 0.9 into the system factor (5.2.14).",
            "Twisting is not included (note to 5.2.15).",
            "For the storey below a frame-supported or inner-frame building see B.0.2 and B.0.3.",
        ),
        sources=(
            gb50023(
                "5.2.12 to 5.2.15, Appendix B with its notes",
                "Indices, factors for the intensity, reference area rate and the plan area of a pier.",
            ),
        ),
        related=(
            "mechanical/J-4002",
            "mechanical/J-4005",
            "mechanical/J-4503",
            "mechanical/J-4510",
        ),
        formula=_formula,
    )
)
