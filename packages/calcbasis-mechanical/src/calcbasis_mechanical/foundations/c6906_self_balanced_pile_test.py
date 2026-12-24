"""mechanical/C-6906 — Bidirectional (self-balanced) pile test: capacity and head settlement (JGJ/T 403)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj403, not_negative, positive, zero

CALC_ID = "mechanical/C-6906"
SCOPE = "Follows JGJ/T 403-2017, 5.0.4 to 5.0.6 and E.0.1."


def _formula(v, ctx):
    upper, weight = v["upper_ultimate"], v["upper_weight"]
    if upper <= weight:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the upper part was lifted by less than its own weight of {weight:g} kN.",
            hint="upper_ultimate is the load of the cell, weight not taken off.",
        )
    if v["use"] == "tension":
        factor = v["tension_factor"]
        if factor is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: tension_factor is missing.",
                hint="1.0 for a pile that is pushed up from its foot, 1.1 or more for a pile that is pulled at its head.",
            )
        ultimate = upper / factor
        return {"ultimate_capacity": ultimate, "characteristic_capacity": ultimate / 2.0, "side_part": ultimate}
    if v["lower_ultimate"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: lower_ultimate is missing.",
            hint="A pile in compression needs the load of the lower part too.",
        )
    factor = v["compression_factor"]
    side = (upper - weight) / factor
    ultimate = side + v["middle_ultimate"] + v["lower_ultimate"]
    result = {"ultimate_capacity": ultimate, "characteristic_capacity": ultimate / 2.0, "side_part": side}
    up, down, move = v["upper_load"], v["lower_load"], v["cell_movement"]
    if up is not None or down is not None or move is not None:
        if None in (up, down, move, v["upper_length"], v["pile_modulus"], v["pile_area"]):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a point of the curve needs upper_load, lower_load, cell_movement, upper_length, pile_modulus and pile_area.",
                hint="Read both loads where the upward and the downward movement are the same.",
            )
        if up <= weight:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: at this point the upper part is not yet lifted.",
                hint="Take a point with a larger movement.",
            )
        part = (up - weight) / factor
        shorter = (part + 2.0 * down) * v["upper_length"] / (2.0 * v["pile_modulus"] * v["pile_area"])
        result |= {"head_load": part + down, "head_settlement": move + shorter, "shaft_shortening": shorter}
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bidirectional (self-balanced) pile test: capacity and head settlement (JGJ/T 403)",
        version="1.0.0",
        summary="Ultimate capacity of a pile from a test with a load cell in the shaft, in compression or in tension, and one point of the equivalent curve at the pile head, to JGJ/T 403-2017.",
        keywords=(
            "荷载箱放在桩里",
            "荷载箱 承载力",
            "test a pile with a jack inside it",
            "bidirectional load test",
            "self-balanced test",
            "Osterberg cell",
            "O-cell",
            "load cell in pile",
            "pile load test",
            "equivalent top load",
            "uplift capacity",
            "自平衡法",
            "自平衡静载试验",
            "荷载箱",
            "桩基检测",
            "等效转换",
            "单桩极限承载力",
            "抗拔桩",
            "JGJ/T 403",
        ),
        inputs=(
            Param("use", "Load of the pile in the building.", kind="choice", choices=("compression", "tension")),
            positive("upper_ultimate", "Ultimate load of the cell for the upper part of the pile.", "kN", "Q_uu"),
            positive(
                "lower_ultimate",
                "Ultimate load of the cell for the lower part. Needed in compression.",
                "kN",
                "Q_ud",
                False,
            ),
            zero(
                "middle_ultimate",
                "Ultimate load of the middle part, for a test with two cells.",
                "kN",
                "Q_um",
                "one load cell",
            ),
            not_negative(
                "upper_weight",
                "Weight of the pile above the cell and of the fill or slurry on it, buoyant below the water table.",
                "kN",
                "W",
            ),
            Param(
                "compression_factor",
                "Factor from upward to downward side resistance: 1.0 for clay and for long piles, 0.8 for sand and for short piles.",
                unit="1",
                symbol="γ_1",
                hard_min=0.8,
                hard_max=1.0,
                default=1.0,
                default_reason="upper end of the range, on the safe side",
            ),
            Param(
                "tension_factor",
                "Factor for tension: 1.0 for a pile that is pushed up from its foot, 1.1 or more for a pile that is pulled at its head.",
                unit="1",
                symbol="γ_2",
                hard_min=1.0,
                hard_max=3.0,
                required=False,
            ),
            positive(
                "upper_load", "Load of the cell at the same upward movement as cell_movement.", "kN", "Q_u,s", False
            ),
            positive("lower_load", "Load of the cell at this downward movement.", "kN", "Q_d,s", False),
            positive("cell_movement", "Movement for the point of the curve.", "mm", "s_d", False),
            positive("upper_length", "Length of the pile above the cell.", "m", "L_u", False),
            positive("pile_modulus", "Elastic modulus of the pile.", "MPa", "E_p", False),
            positive("pile_area", "Section area of the pile.", "m**2", "A_p", False),
        ),
        outputs=(
            Output("ultimate_capacity", "Ultimate capacity of the pile.", "kN", "Q_u"),
            Output("characteristic_capacity", "Characteristic value of the capacity, half of it.", "kN", "R_a"),
            Output("side_part", "Part of the upper length.", "kN", "Q_s"),
            Output("head_load", "Equivalent load on the pile head for the point.", "kN", "Q"),
            Output("head_settlement", "Equivalent settlement of the head.", "mm", "s"),
            Output("shaft_shortening", "Shortening of the upper length in it.", "mm", "Δs"),
        ),
        formulas=(
            "compression: Q_u = (Q_uu − W)/γ_1 + Q_um + Q_ud",
            "tension: Q_u = Q_uu/γ_2",
            "R_a = Q_u/2",
            "Q = (Q_u,s − W)/γ_1 + Q_d,s",
            "Δs = ((Q_u,s − W)/γ_1 + 2·Q_d,s)·L_u/(2·E_p·A_p), s = s_d + Δs",
        ),
        assumptions=(
            "The tests of the upper and of the lower part are read with the rules of the standard: last load with a stable movement, or the load at 40 mm.",
            "The tested pile stands for the other piles.",
        ),
        limitations=(
            SCOPE,
            "The ultimate values of several piles still need the rules for the mean and the scatter.",
            "The strength of the pile itself is not tested, because the load of the cell is only half of the load on the head.",
            "For tension the weight of the pile is part of the result, as the standard has it.",
            "For piles with strain gauges use E.0.2 of the standard, which follows the load along the shaft.",
        ),
        sources=(
            jgj403("5.0.4 to 5.0.6 and E.0.1", "Capacity in compression and tension, equivalent curve at the head."),
        ),
        related=(
            "mechanical/C-6901",
            "mechanical/C-6902",
            "mechanical/C-6903",
        ),
        formula=_formula,
    )
)
