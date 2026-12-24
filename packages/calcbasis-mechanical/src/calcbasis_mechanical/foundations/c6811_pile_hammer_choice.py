"""mechanical/C-6811 — Choice of a diesel hammer for driven piles (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj94, positive

CALC_ID = "mechanical/C-6811"
SCOPE = "Follows JGJ 94-2008, with GB 55003-2021 where it replaces it. Regional codes may set other values."
# Table H.0.1: ram in t, total mass in t, impact force in kN (lower end), upper pile size in mm for concrete and
# steel, upper ultimate capacity in kN, usual set in mm for ten blows
HAMMERS = (
    (2.5, 6.5, 2000.0, 400.0, 400.0, 1600.0, 20.0, 30.0),
    (3.5, 7.2, 2500.0, 450.0, 400.0, 4000.0, 20.0, 30.0),
    (4.5, 9.6, 4000.0, 500.0, 600.0, 5000.0, 30.0, 50.0),
    (6.0, 15.0, 5000.0, 550.0, 900.0, 7000.0, 40.0, 80.0),
    (7.2, 18.0, 7000.0, 600.0, 1000.0, 10000.0, 40.0, 80.0),
    (8.0, 17.0, 10000.0, math.inf, math.inf, math.inf, 50.0, 100.0),
)


def _formula(v, ctx):
    concrete = v["pile"] == "precast_concrete"
    size, load, length = v["pile_size"], v["ultimate_capacity"], v["pile_length"]
    if size < (350.0 if concrete else 400.0) * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the table starts at 350 mm for concrete piles and 400 mm for steel pipe piles.",
            hint="For a small pile take a lighter hammer from local practice.",
        )
    column = 3 if concrete else 4
    by_load = next(i for i, h in enumerate(HAMMERS) if load <= h[5] * (1.0 + 1e-9))
    by_size = next(i for i, h in enumerate(HAMMERS) if size <= h[column] * (1.0 + 1e-9))
    pick = max(by_load, by_size)
    ram, total, impact, _, _, _, low, high = HAMMERS[pick]
    if abs(by_load - by_size) > 1:
        ctx.warn(
            "size_and_load_differ",
            f"The capacity asks for a ram of {HAMMERS[by_load][0]:g} t, the size of the pile for {HAMMERS[by_size][0]:g} t. Check the stresses from driving and the capacity.",
        )
    if pick == len(HAMMERS) - 1:
        ctx.warn(
            "largest_hammer",
            "The table gives the same range for rams of 8 t and 10 t. Choose between them with a wave equation analysis or a trial.",
        )
    if length is not None:
        short = 20.0 if concrete else 40.0
        if not short * (1.0 - 1e-9) <= length <= 60.0 * (1.0 + 1e-9):
            ctx.warn("pile_length", f"The table is meant for piles of {short:g} to 60 m.")
    return {
        "ram_mass": ram,
        "ram_mass_from_capacity": HAMMERS[by_load][0],
        "ram_mass_from_size": HAMMERS[by_size][0],
        "hammer_mass": total,
        "impact_force": impact,
        "set_low": low,
        "set_high": high,
        "set_per_blow": low / 10.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Choice of a diesel hammer for driven piles (JGJ 94)",
        version="1.0.0",
        summary="Size of the diesel hammer for a precast concrete pile or a steel pipe pile from the ultimate capacity and the size of the pile, with the usual set for the last blows, to JGJ 94-2008, Appendix H.",
        keywords=(
            "打桩要选多大的锤",
            "打桩选多大的锤",
            "选锤",
            "which hammer to drive piles",
            "diesel hammer",
            "pile hammer",
            "hammer size",
            "ram weight",
            "pile driving",
            "set per blow",
            "final set",
            "driven pile",
            "precast pile",
            "steel pipe pile",
            "桩锤选择",
            "柴油锤",
            "锤重",
            "锤击沉桩",
            "贯入度",
            "打桩",
            "预制桩",
            "钢管桩",
            "JGJ 94",
        ),
        inputs=(
            Param("pile", "Kind of pile.", kind="choice", choices=("precast_concrete", "steel_pipe")),
            positive("pile_size", "Side or diameter of the pile.", "mm", "d"),
            positive("ultimate_capacity", "Ultimate capacity of the pile that the design needs.", "kN", "Q_uk"),
            positive("pile_length", "Length of the pile.", "m", "L", False),
        ),
        outputs=(
            Output("ram_mass", "Mass of the ram: 2.5 t is a D25 hammer, 7.2 t a D72.", "t", "M_r"),
            Output("ram_mass_from_capacity", "Mass that the capacity asks for.", "t", "M_Q"),
            Output("ram_mass_from_size", "Mass that the size of the pile asks for.", "t", "M_d"),
            Output("hammer_mass", "Mass of the whole hammer.", "t", "M_h"),
            Output("impact_force", "Impact force, lower end of the range.", "kN", "F_i"),
            Output("set_low", "Usual set at the end of driving, ten blows, lower end.", "mm", "e_1"),
            Output("set_high", "The same, upper end.", "mm", "e_2"),
            Output("set_per_blow", "Lower end for one blow.", "mm", "e_b"),
        ),
        formulas=(
            "M_Q: smallest hammer whose range of capacity reaches Q_uk",
            "M_d: smallest hammer whose range of pile size reaches d",
            "M_r = max(M_Q, M_d)",
            "e_b = e_1/10",
        ),
        assumptions=(
            "Diesel hammers with a stroke of 1.8 to 2.3 m.",
            "The tip goes some metres into a hard bearing layer.",
            "Between two ranges of the table the heavier hammer is taken.",
        ),
        limitations=(
            SCOPE,
            "The table is only a help for a first choice. The soil, the spacing of the piles and the machines at hand count too.",
            "Check the stresses in the pile while it is driven with C-6810.",
            "A trial pile sets the final set; the values here are only the usual ones.",
            "Not for hydraulic or vibratory hammers.",
        ),
        sources=(jgj94("7.4.2, Appendix H and Table H.0.1", "Choice of the hammer."),),
        related=(
            "mechanical/C-6810",
            "mechanical/C-6211",
            "mechanical/C-6801",
        ),
        formula=_formula,
    )
)
