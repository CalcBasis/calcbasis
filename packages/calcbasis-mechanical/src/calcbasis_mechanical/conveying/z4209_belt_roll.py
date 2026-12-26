"""mechanical/Z-4209 — diameter, length and mass of a belt roll."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import COIL, one_of

CALC_ID = "mechanical/Z-4209"


def _formula(v, ctx):
    thick, core = v["thickness"], v["core_diameter"]
    one_of(CALC_ID, v, ("length", "outer_diameter"))
    if v["length"] is not None:
        length = 1000.0 * v["length"]
        outer = math.sqrt(core**2 + 4.0 * thick * length / math.pi)
        turns = 2.0 * length / (math.pi * (outer + core))
    else:
        outer = v["outer_diameter"]
        if outer <= core:
            raise CalcError("invalid_value", f"{CALC_ID}: the roll is not larger than its core.", hint="Check both.")
        length = math.pi * (outer - core) * (outer + core) / (4.0 * thick)
        turns = (outer - core) / (2.0 * thick)
    out = {"roll_diameter": outer, "belt_length": length / 1000.0, "turns": turns}
    if v["belt_line_mass"] is not None:
        out["roll_mass"] = v["belt_line_mass"] * length / 1000.0
    if v["diameter_limit"] is not None:
        limit = v["diameter_limit"]
        out["longest_length"] = max(0.0, math.pi * (limit - core) * (limit + core) / (4.0 * thick) / 1000.0)
        if outer > limit * (1.0 + 1e-12):
            ctx.warn("does_not_fit", "The roll is larger than the limit: split the belt or wind it as a double roll.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Diameter, length and mass of a belt roll",
        version="1.0.0",
        summary="Outer diameter of a belt roll from its length, or the length from the measured diameter, with the number of turns and the mass of the roll.",
        keywords=(
            "belt roll diameter",
            "roll length",
            "length on roll",
            "coil diameter",
            "reel",
            "带卷直径",
            "卷带长度",
            "带卷",
            "卷径",
            "盘卷",
        ),
        inputs=(
            Param("thickness", "Thickness of the belt.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "core_diameter", "Diameter of the core.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "length",
                "Length of belt on the roll.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outer_diameter",
                "Outer diameter of the roll.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_line_mass",
                "Mass of the belt per length.",
                unit="kg/m",
                symbol="m_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter_limit",
                "Largest roll that fits, for transport.",
                unit="mm",
                symbol="D_lim",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("roll_diameter", "Outer diameter.", "mm", "D_r"),
            Output("belt_length", "Length on the roll.", "m", "L_r"),
            Output("turns", "Number of turns.", "1", "N"),
            Output("roll_mass", "Mass of the belt on the roll.", "kg", "M"),
            Output("longest_length", "Length that fits within the limit.", "m", "L_max"),
        ),
        formulas=(
            "D = √(d² + 4·t·L/π)",
            "L = π·(D² − d²)/(4·t)",
            "N = (D − d)/(2·t)",
        ),
        assumptions=("The roll is wound round and without gaps.",),
        limitations=(
            "Loose winding makes a roll larger; cleats and corrugated edges are not covered.",
            "This is one roll on one core, not an oval or double roll.",
        ),
        sources=(COIL,),
        related=(
            "mechanical/Z-4210",
            "mechanical/Z-4203",
        ),
        formula=_formula,
    )
)
