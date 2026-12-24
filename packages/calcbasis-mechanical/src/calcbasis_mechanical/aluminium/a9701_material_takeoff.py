"""mechanical/A-9701 — weight of aluminium members (statics)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en1999 import load, positive
from ._gb50429 import gb50429
from ._sheet_shell import mechanics

CALC_ID = "mechanical/A-9701"


def _formula(v, ctx):
    volume = surface = length = 0.0
    for row in v["members"]:
        run = row["length"] * row["count"]
        length += run
        volume += row["area"] * run
        surface += row["perimeter"] * run
    mass = volume * 1.0e-9 * v["density"]
    out = {
        "net_mass": mass,
        "mass": mass * (1.0 + v["allowance"] / 100.0),
        "total_length": length / 1.0e3,
        "volume": volume * 1.0e-9,
    }
    out["weight"] = out["mass"] * 9.80665e-3
    if surface:
        out["surface"] = surface * 1.0e-6
    if v["covered_area"] is not None:
        out["mass_per_area"] = out["mass"] / v["covered_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Weight of aluminium members",
        version="1.0.0",
        summary=(
            "Mass, weight, length and coating surface of a list of aluminium profiles and plates from their "
            "area, length and number."
        ),
        keywords=(
            "aluminium weight calculator",
            "aluminum profile mass per metre",
            "aluminium material takeoff",
            "铝合金 重量 计算",
            "铝型材 用量 表面积",
            "铝构件 含铝量",
        ),
        inputs=(
            Param(
                "members",
                "Profiles and plates; for a plate the area is width times thickness.",
                kind="table",
                symbol="i",
                min_rows=1,
                max_rows=40,
                fields=(
                    positive("area", "Area of the cross-section.", "mm**2", "A"),
                    positive("length", "Length of one piece.", "mm", "l"),
                    positive("count", "Number of pieces.", "1", "n", whole=True),
                    load("perimeter", "Coated perimeter of the section; 0 if not wanted.", "mm", "p"),
                ),
            ),
            positive(
                "density",
                "Density of the alloy.",
                "kg/m**3",
                "ρ",
                default=2700.0,
                default_reason="GB 50429 table 4.3.7 and EN 1999-1-1 3.2.5.",
            ),
            Param(
                "allowance",
                "Allowance for fasteners, welds and waste.",
                unit="percent",
                symbol="z",
                hard_min=0.0,
                hard_max=100.0,
                default=0.0,
                default_reason="Net weight.",
            ),
            positive(
                "covered_area", "Area of roof, wall or floor, for the mass per area.", "m**2", "A_0", required=False
            ),
        ),
        outputs=(
            Output("mass", "Mass with the allowance.", "kg", "m"),
            Output("net_mass", "Mass without the allowance.", "kg", "m_0"),
            Output("weight", "Weight with the allowance.", "kN", "G"),
            Output("total_length", "Length of all pieces.", "m", "L"),
            Output("surface", "Surface to be coated.", "m**2", "S"),
            Output("mass_per_area", "Mass for each square metre covered.", "kg/m**2", "m_A"),
            Output("volume", "Volume of metal.", "m**3", "V", intermediate=True),
        ),
        formulas=(
            "m_0 = ρ·Σ(n·A·l)",
            "m = m_0·(1 + z)",
            "G = m·g, g = 9.80665 m/s²",
            "S = Σ(n·p·l), m_A = m/A_0",
        ),
        assumptions=("Each piece has the same section over its length.",),
        limitations=(
            ("Densities of alloys run from about 2650 to 2800 kg/m³. Use the value of the alloy for orders."),
        ),
        sources=(
            gb50429("Table 4.3.7", "Density of aluminium alloys."),
            mechanics("Mass from geometry", "Volume times density."),
        ),
        related=(
            "mechanical/A-1301",
            "mechanical/A-9706",
            "mechanical/A-1501",
        ),
        formula=_formula,
    )
)
