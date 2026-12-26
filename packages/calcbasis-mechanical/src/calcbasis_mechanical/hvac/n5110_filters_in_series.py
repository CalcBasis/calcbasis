"""mechanical/N-5110 — air filters in series."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_440, missing, own

CALC_ID = "mechanical/N-5110"


def _formula(v, ctx):
    passed = 1.0
    for row in v["stages"]:
        passed *= 1.0 - row["efficiency"]
    out = {"efficiency": 1.0 - passed, "penetration": passed}
    outdoor, allowed = v["outdoor_concentration"], v["allowed_concentration"]
    flow, hours = v["air_flow"], v["service_time"]
    if outdoor is None:
        if allowed is not None or flow is not None or hours is not None:
            raise missing(CALC_ID, "the concentration before the filters is missing.", "Give outdoor_concentration.")
        return out
    clean = passed * outdoor
    out["clean_concentration"] = clean
    if allowed is not None:
        out["needed_efficiency"] = max(1.0 - allowed / outdoor, 0.0)
        out["missing_efficiency"] = max(1.0 - allowed / clean, 0.0) if clean > 0.0 else 0.0
        if clean > allowed * (1.0 + 1e-9):
            ctx.warn("not_clean_enough", "The filters let through more than is allowed.")
    if (flow is None) != (hours is None):
        raise missing(CALC_ID, "the dust needs the air flow and the service time.", "Give both or neither.")
    if flow is not None:
        out["dust"] = 1e-6 * (1.0 - passed) * outdoor * flow * hours
        out["first_stage_dust"] = 1e-6 * v["stages"][0]["efficiency"] * outdoor * flow * hours
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air filters in series: efficiency, clean air and dust load",
        version="1.0.0",
        summary=(
            "Combined efficiency and penetration of air filters one behind the other, the concentration behind "
            "them, the efficiency needed for a room and that of a missing stage, and the dust that the filters "
            "take up between two changes."
        ),
        keywords=(
            "air filter efficiency in series",
            "combined filter efficiency",
            "PM2.5 filter fresh air",
            "filter penetration",
            "dust holding capacity",
            "filter selection ventilation",
            "过滤器串联效率",
            "组合效率",
            "PM2.5净化效率",
            "穿透率",
            "容尘量",
        ),
        inputs=(
            Param(
                "stages",
                "Filters in the order of the air flow.",
                kind="table",
                min_rows=1,
                max_rows=10,
                fields=(
                    Param(
                        "efficiency",
                        "Efficiency of the stage for the particles in question. Between 0 and 1.",
                        symbol="E_j",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                ),
            ),
            Param(
                "outdoor_concentration",
                "Concentration of the particles in the air before the filters.",
                unit="ug/m**3",
                symbol="C_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "allowed_concentration",
                "Highest concentration wanted behind the filters.",
                unit="ug/m**3",
                symbol="C_in",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "air_flow",
                "Volume flow of the air.",
                unit="m**3/h",
                symbol="Q_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "service_time",
                "Hours of operation between two changes of the filters.",
                unit="h",
                symbol="t_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("efficiency", "Combined efficiency.", "1", "E"),
            Output("penetration", "Share of the particles that passes.", "1", "P"),
            Output("clean_concentration", "Concentration behind the filters.", "ug/m**3", "C_c"),
            Output("needed_efficiency", "Combined efficiency that is needed.", "1", "E_n"),
            Output("missing_efficiency", "Efficiency that one more stage must have.", "1", "E_x"),
            Output("dust", "Dust taken up by all filters in the service time.", "g", "D_f"),
            Output("first_stage_dust", "Dust taken up by the first filter.", "g", "D_1"),
        ),
        formulas=(
            "P = Π (1 − E_j), E = 1 − P",
            "C_c = P·C_o",
            "E_n = 1 − C_in/C_o",
            "E_x = 1 − C_in/C_c",
            "D_f = E·C_o·Q_d·t_f, D_1 = E_1·C_o·Q_d·t_f",
        ),
        assumptions=(
            "Each stage keeps its efficiency for the particles that the stages before it let through.",
            "No air passes beside the filters.",
        ),
        limitations=(
            (
                "Use efficiencies for the same size of particles in all rows: a coarse filter that stops much dust by "
                "weight stops little PM2.5."
            ),
            "After a first stage the rest is finer, so a second equal filter stops less than its rating.",
            "Particles set free in the room and air through cracks are not included.",
        ),
        sources=(
            JGJ_440,
            own("Filters in series", "The shares that pass are multiplied."),
        ),
        related=("mechanical/N-5211",),
        formula=_formula,
    )
)
