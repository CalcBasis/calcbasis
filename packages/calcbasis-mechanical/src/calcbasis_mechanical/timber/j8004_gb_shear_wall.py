"""mechanical/J-8004 — shear capacity of a light timber frame wall (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    FRAME_WOOD,
    GB_SCOPE,
    NAIL_RATIO,
    PANEL_DAMP,
    SHORT_LOAD,
    WALL_HEIGHT,
    gb50005,
    missing,
    on_line,
    panel_strength,
    scope_error,
)

CALC_ID = "mechanical/J-8004"


_STUDS = (300.0, 400.0, 500.0, 600.0)
_UNBLOCKED = {"150": (1.0, 0.8, 0.6, 0.5), "300": (0.8, 0.6, 0.5, 0.4)}  # Table 9.3.4


def _formula(v, ctx):
    loose = 1.0
    if v["unblocked"] == "yes":
        if v["stud_spacing"] is None:
            raise missing(CALC_ID, "unblocked panels need stud_spacing.", "Give the spacing of the studs.")
        if v["height"] > 2.44 + 1e-9:
            raise scope_error(
                CALC_ID, "unblocked panels are for walls up to 2.44 m.", "Put blocking behind the joints."
            )
        loose = on_line(v["stud_spacing"], _STUDS, _UNBLOCKED[v["inner_nails"]])
    length = 0.0
    for pier in v["piers"]:
        if v["height"] > 3.5 * pier["length"] * (1.0 + 1e-9):
            ctx.warn("slender_pier", "A pier more than 3.5 times as high as long does not count.")
        else:
            length += pier["count"] * pier["length"]
    if length == 0.0:
        raise scope_error(CALC_ID, "no pier is long enough.", "Piers may be at most 3.5 times as high as long.")
    factor = panel_strength(v)
    strength = (v["shear_strength"] + v["second_strength"]) * factor * loose
    capacity = strength * length
    if v["force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The wall is not strong enough in shear.")
    return {
        "shear_capacity": capacity,
        "utilization": v["force"] / capacity,
        "adjusted_strength": strength,
        "counted_length": length,
        "blocking_factor": loose,
        "strength_factor": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear capacity of a light timber frame wall (GB 50005)",
        version="1.0.0",
        summary="Design shear capacity of a wall of several piers with wood-based panels from the strength of Annex N, with sheathing on one or both sides.",
        keywords=(
            "shear wall",
            "wall",
            "sheathing",
            "racking",
            "剪力墙",
            "受剪承载力",
            "墙肢",
            "面板",
            "GB 50005",
            "timber",
            "light timber frame",
            "木结构",
            "轻型木结构",
        ),
        inputs=(
            Param(
                "piers",
                "Piers of the wall between openings, one row per length.",
                kind="table",
                fields=(
                    Param("length", "Length of the pier.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "count",
                        "Number of such piers.",
                        symbol="n",
                        required=False,
                        default=1.0,
                        default_reason="one pier",
                        hard_min=1.0,
                        whole=True,
                    ),
                ),
                min_rows=1,
                max_rows=50,
            ),
            WALL_HEIGHT,
            Param(
                "shear_strength",
                "Shear strength of the wall with panels on one side, from Table N.0.2.",
                unit="kN/m",
                symbol="f_vd",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_strength",
                "The same for the panels on the other side, if there are any.",
                unit="kN/m",
                symbol="f_v2",
                required=False,
                default=0.0,
                default_reason="panels on one side",
                hard_min=0.0,
            ),
            FRAME_WOOD,
            PANEL_DAMP,
            SHORT_LOAD,
            NAIL_RATIO,
            Param(
                "unblocked",
                "yes: horizontal panels whose joints have no blocking behind them.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="vertical panels, or blocked joints",
            ),
            Param(
                "stud_spacing",
                "Spacing of the studs, for unblocked panels.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=300.0,
                hard_max=600.0,
            ),
            Param(
                "inner_nails",
                "Spacing of the nails on the inner studs of unblocked panels, in mm.",
                kind="choice",
                choices=("150", "300"),
                required=False,
                default="300",
                default_reason="the usual spacing",
            ),
            Param(
                "force",
                "Design horizontal force. Brings the utilization.",
                unit="kN",
                symbol="V_E",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("shear_capacity", "Design shear capacity.", "kN", "V_d"),
            Output("utilization", "Utilization, 0 without a force.", "1", "U"),
            Output("adjusted_strength", "Strength per length with all factors, both sides together.", "kN/m", "f_v"),
            Output("counted_length", "Length of all piers that count.", "m", "L"),
            Output("blocking_factor", "Factor for unblocked panels.", "1", "k_3"),
            Output("strength_factor", "Product of the other factors.", "1", "k"),
        ),
        formulas=(
            "V_d = Σ(f_vd·k·k_3·l), k = k_1·k_2·r_d²·1.25",
            "two sides: add the strengths of both",
            "only piers with h/l ≤ 3.5",
            "k_3 = 1.0 to 0.4 for unblocked panels, else 1 (Table 9.3.4)",
        ),
        assumptions=(
            "The parts above and below openings carry nothing.",
            "Between the stud spacings of Table 9.3.4 the factor runs on a straight line.",
        ),
        limitations=(
            GB_SCOPE,
            "The strength of Annex N is an input, because it depends on the panel, the nails and their spacing.",
            "The ends of each pier need members and anchors: see mechanical/J-8005.",
            "With a seismic load combination divide the capacity by the factor of mechanical/J-9102.",
        ),
        sources=(gb50005("9.3.4, Table 9.3.4, Annex N", "Equation 9.3.4 and the notes of Table N.0.2."),),
        related=(
            "mechanical/J-8005",
            "mechanical/J-8006",
            "mechanical/J-8007",
            "mechanical/J-8202",
        ),
        formula=_formula,
    )
)
