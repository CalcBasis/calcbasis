"""mechanical/Y-7101 — die casting gate area from fill time and gate speed."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GATE_REPORT

CALC_ID = "mechanical/Y-7101"


def _formula(v, ctx):
    volume, speed = v["metal_volume"], v["gate_speed"]
    if (v["fill_time"] is None) == (v["gate_area"] is None):
        raise CalcError("invalid_value", f"{CALC_ID}: give fill_time or gate_area, one of them.", hint="Leave one out.")
    if v["fill_time"] is not None:
        time = v["fill_time"]
        area = 1e6 * volume / (speed * time) / 1000.0
    else:
        area = v["gate_area"]
        time = 1000.0 * volume / (speed * area)
    return {
        "area": area,
        "time": time,
        "flow": volume / time,
        "gate_length": area / v["gate_thickness"] if v["gate_thickness"] else 0.0,
        "metal_path": speed * time / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Die casting gate area from fill time and gate speed",
        version="1.0.0",
        summary="Gate area from the metal through the gate, the fill time and the gate speed, or the fill time of a given gate, with the flow, the length of a flat gate and the distance the metal runs.",
        keywords=(
            "die casting gate",
            "gate area",
            "fill time",
            "gate speed",
            "ingate",
            "内浇口面积",
            "充型时间",
            "内浇口速度",
            "压铸",
        ),
        inputs=(
            Param(
                "metal_volume",
                "Volume that passes the gate: casting and overflows.",
                unit="cm**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gate_speed", "Mean speed in the gate.", unit="m/s", symbol="v_g", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "fill_time",
                "Time to fill; leave out if the area is given.",
                unit="ms",
                symbol="t_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gate_area",
                "Area of the gate; leave out if the time is given.",
                unit="mm**2",
                symbol="A_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gate_thickness",
                "Thickness of the gate.",
                unit="mm",
                symbol="s_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("area", "Gate area.", "mm**2", "A"),
            Output("time", "Fill time.", "ms", "t"),
            Output("flow", "Flow of metal.", "L/s", "Q"),
            Output("gate_length", "Length of a gate with this thickness; zero without a thickness.", "mm", "b_g"),
            Output("metal_path", "Distance the metal runs in the fill time.", "m", "x"),
        ),
        formulas=(
            "A = V/(v_g·t)",
            "x = v_g·t, Q = V/t, b_g = A/s_g",
        ),
        assumptions=(
            "The flow is constant while the cavity fills.",
            "All the metal counted passes this gate.",
        ),
        limitations=(
            "Fill time and gate speed are inputs; they follow from wall thickness, alloy and the finish wanted.",
            "The metal path is not the flow length in the part, because the stream spreads.",
            "The machine must be able to give this flow; check it with Y-7105.",
        ),
        sources=(GATE_REPORT,),
        related=(
            "mechanical/Y-7105",
            "mechanical/Y-7104",
            "mechanical/Y-7103",
        ),
        formula=_formula,
    )
)
