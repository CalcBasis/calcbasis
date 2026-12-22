"""mechanical/S-6102 — thickener area from settling tests."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, THICKENER, positive, share

CALC_ID = "mechanical/S-6102"


def _formula(v, ctx):
    feed, under = v["feed_solids"], v["underflow_solids"]
    if under <= feed:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the underflow must hold more solids than the feed.",
            hint="Check whether the two contents were swapped.",
        )
    load = v["feed_flow"] * feed
    worst, governing = 0.0, 0.0
    for row in v["tests"]:
        if row["solids"] >= under:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: each test must hold less solids than the underflow.",
                hint="Leave out tests that are as thick as the underflow.",
            )
        unit = (1.0 / row["solids"] - 1.0 / under) / row["settling_velocity"]
        if unit > worst:
            worst, governing = unit, row["solids"]
    area = load * worst / v["area_share"]
    under_flow = load / under
    over_flow = v["feed_flow"] - under_flow
    covered = [row["solids"] for row in v["tests"]]
    if len(covered) < 3 or governing == max(covered) > feed:
        ctx.warn("test_range", "The governing test lies at the edge of the tests; test thicker slurries as well.")
    return {
        "area": area,
        "diameter": math.sqrt(4.0 * area / math.pi) * 1000.0,
        "governing_solids": governing,
        "limiting_flux": 1.0 / worst,
        "unit_area": worst * 1000.0 / 24.0 / v["area_share"],
        "solids_flow": load,
        "underflow": under_flow,
        "overflow": over_flow,
        "rise_velocity": over_flow / area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Thickener area from settling tests (Coe-Clevenger)",
        version="1.0.0",
        summary=(
            "Area and diameter of a thickener that concentrates a slurry, from settling velocities measured at "
            "several solids contents between feed and underflow. The layer with the smallest solids flux sets the "
            "area."
        ),
        keywords=(
            "thickener area",
            "Coe Clevenger",
            "sludge thickener sizing",
            "unit area thickener",
            "solids flux settling test",
            "tailings thickener",
            "gravity thickener",
            "浓密机面积",
            "浓缩池面积",
            "沉降试验",
            "固体通量",
            "尾矿浓密",
            "污泥浓缩池",
        ),
        inputs=(
            positive("feed_flow", "Flow of slurry fed to the thickener.", "m**3/h", "Q_f"),
            positive("feed_solids", "Dry solids in the feed per volume of slurry.", "kg/m**3", "C_f"),
            positive("underflow_solids", "Dry solids in the thickened slurry per volume.", "kg/m**3", "C_u"),
            Param(
                "tests",
                "Settling tests at contents from the feed up to nearly the underflow.",
                kind="table",
                fields=(
                    positive("solids", "Dry solids per volume of slurry in the test.", "kg/m**3", "C_i"),
                    positive("settling_velocity", "Velocity of the clear interface at the start.", "m/h", "v_i"),
                ),
                max_rows=50,
            ),
            share(
                "area_share",
                "Part of the calculated flux used in design.",
                "x_a",
                required=False,
                default=1.0,
                default_reason="no allowance; add one for scale-up",
            ),
        ),
        outputs=(
            Output("area", "Area of the thickener.", "m**2", "A"),
            Output("diameter", "Inside diameter.", "mm", "D"),
            Output("governing_solids", "Content of the test that sets the area.", "kg/m**3", "C_g"),
            Output("limiting_flux", "Largest solids flux of that layer.", "kg/(m**2*h)", "G_L"),
            Output("unit_area", "Area for each tonne of dry solids per day.", "m**2*d/t", "a_u"),
            Output("solids_flow", "Dry solids fed.", "kg/h", "M_s"),
            Output("underflow", "Flow of thickened slurry.", "m**3/h", "Q_u"),
            Output("overflow", "Flow of clear liquid.", "m**3/h", "Q_o"),
            Output("rise_velocity", "Clear liquid over the area.", "m/h", "u_o"),
        ),
        formulas=(
            "G_i = v_i/(1/C_i − 1/C_u), G_L = min G_i",
            "M_s = Q_f·C_f",
            "A = M_s/(x_a·G_L), D = √(4·A/π)",
            "a_u = A/M_s",
            "Q_u = M_s/C_u, Q_o = Q_f − Q_u, u_o = Q_o/A",
        ),
        assumptions=(
            ("Steady operation with clear overflow; the settling velocity depends only on the local content."),
            ("No solids leave with the overflow."),
        ),
        limitations=(
            (
                "The method leaves out the pressure of the settled layer; for flocculated sludge the depth and "
                "the time also count."
            ),
            ("Do the tests with the flocculant and temperature of the plant, in tall cylinders with slow stirring."),
            ("The rise velocity must stay below the settling velocity of the finest particles you want to catch."),
        ),
        sources=(
            THICKENER,
            MECHANICS,
        ),
        related=(
            "mechanical/S-1007",
            "mechanical/S-6101",
            "mechanical/S-6201",
        ),
        formula=_formula,
    )
)
