"""mechanical/J-4006 — seismic shear resistance of a hollow block wall with core columns (GB/T 50011)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SEISMIC_FACTOR, SEISMIC_SCOPE, SEISMIC_SHEAR, WALL_DUTY, gb50003, gb50011, gb55002

CALC_ID = "mechanical/J-4006"


def _formula(v, ctx):
    area, share, factor = v["length"] * v["thickness"], v["filled_share"], SEISMIC_FACTOR[v["duty"]]
    step = share + 1e-9
    core_factor = 0.0 if step < 0.15 else 1.0 if step < 0.25 else 1.10 if step < 0.5 else 1.15
    cores = 0.3 * (v["core_tensile_strength"] * v["core_area"] + v["column_tensile_strength"] * v["column_area"])
    cores += 0.05 * (v["core_bar_strength"] * v["core_bars"] + v["column_bar_strength"] * v["column_bars"])
    if cores > 0.0 and core_factor == 0.0:
        ctx.warn("few_cores", "Less than 15 % of the cores are filled: the core columns are not counted.")
    masonry = v["seismic_strength"] * area / factor / 1000.0
    core = cores * core_factor / factor / 1000.0
    resistance = masonry + core
    if v["force"] > resistance * (1.0 + 1e-9):
        ctx.warn("overloaded", "The shear is larger than the resistance of the wall.")
    return {
        "utilization": v["force"] / resistance,
        "resistance": resistance,
        "masonry_resistance": masonry,
        "core_resistance": core,
        "core_factor": core_factor,
        "seismic_factor": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic shear resistance of a hollow block wall with core columns (GB/T 50011)",
        version="1.0.0",
        summary="Seismic shear resistance of a wall of small hollow concrete blocks with grouted core columns and tie columns.",
        keywords=(
            "hollow block wall",
            "core column",
            "grouted cores",
            "shear resistance",
            "tie column",
            "小砌块墙",
            "芯柱",
            "填孔率",
            "灌孔率",
            "抗震受剪承载力",
            "masonry",
            "seismic",
            "earthquake",
            "砌体",
            "抗震",
            "地震",
        ),
        inputs=(
            Param(
                "force",
                "Design shear in the wall from the earthquake combination, from mechanical/J-4003.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            SEISMIC_SHEAR,
            Param("length", "Length of the wall.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "thickness",
                "Thickness of the wall.",
                unit="mm",
                symbol="t",
                required=False,
                default=190.0,
                default_reason="usual block",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            WALL_DUTY,
            Param(
                "filled_share",
                "Cores that are filled, with those that tie columns replace, over all cores of the wall.",
                symbol="ρ",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "core_area",
                "Area of all core columns.",
                unit="mm**2",
                symbol="A_c1",
                required=False,
                default=0.0,
                default_reason="no core columns",
                hard_min=0.0,
            ),
            Param(
                "core_tensile_strength",
                "Design tensile strength of the grout: 1.10 MPa for Cb20.",
                unit="MPa",
                symbol="f_t1",
                required=False,
                default=1.1,
                default_reason="grout Cb20",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "core_bars",
                "Area of all bars in the core columns.",
                unit="mm**2",
                symbol="A_s1",
                required=False,
                default=0.0,
                default_reason="no bars",
                hard_min=0.0,
            ),
            Param(
                "core_bar_strength",
                "Design strength of these bars.",
                unit="MPa",
                symbol="f_y1",
                required=False,
                default=270.0,
                default_reason="bars HPB300",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "column_area",
                "Area of all tie columns in the middle part.",
                unit="mm**2",
                symbol="A_c2",
                required=False,
                default=0.0,
                default_reason="no tie columns",
                hard_min=0.0,
            ),
            Param(
                "column_tensile_strength",
                "Design tensile strength of their concrete.",
                unit="MPa",
                symbol="f_t2",
                required=False,
                default=1.1,
                default_reason="concrete C20",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "column_bars",
                "Area of all bars in these tie columns.",
                unit="mm**2",
                symbol="A_s2",
                required=False,
                default=0.0,
                default_reason="no bars",
                hard_min=0.0,
            ),
            Param(
                "column_bar_strength",
                "Design strength of these bars.",
                unit="MPa",
                symbol="f_y2",
                required=False,
                default=270.0,
                default_reason="bars HPB300",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("resistance", "Shear resistance of the wall.", "kN", "V_R"),
            Output("masonry_resistance", "Part of the masonry.", "kN", "V_m"),
            Output("core_resistance", "Part of the core columns and tie columns.", "kN", "V_k"),
            Output("core_factor", "Factor for the core columns, Table 7.2.8.", "1", "ζ_c"),
            Output("seismic_factor", "Seismic adjustment factor.", "1", "γ_RE"),
        ),
        formulas=(
            "V_R = (f_vE·A + (0.3·f_t1·A_c1 + 0.3·f_t2·A_c2 + 0.05·f_y1·A_s1 + 0.05·f_y2·A_s2)·ζ_c)/γ_RE",
            "ζ_c = 0 for ρ < 0.15, 1.0 below 0.25, 1.10 below 0.5, 1.15 from 0.5",
            "U = V/V_R",
        ),
        assumptions=("The whole section of the wall counts, cavities included.",),
        limitations=(
            SEISMIC_SCOPE,
            "For walls with core columns as construction needs them. Reinforced block walls that are designed as such have rules of their own.",
            "Check compression as well: resistance without an earthquake over the seismic factor.",
        ),
        sources=(
            gb50011("7.2.8", "Equation 7.2.8 and Table 7.2.8."),
            gb50003("10.3.2", "The same equation, with separate terms for core columns and tie columns."),
            gb55002("4.3.1", "Seismic adjustment factors of masonry walls, Table 4.3.1."),
        ),
        related=(
            "mechanical/J-4003",
            "mechanical/J-4004",
            "mechanical/J-4005",
            "mechanical/J-1003",
        ),
        formula=_formula,
    )
)
