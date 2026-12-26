"""mechanical/Y-9002 — production programme and type of production."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import TSINGHUA_PROGRAMME

CALC_ID = "mechanical/Y-9002"


# lower limit of the mass in kg, largest yearly number of types 1 to 4
LIMITS = (
    (30.0, (5, 100, 300, 1000)),
    (4.0, (10, 150, 500, 5000)),
    (0.0, (100, 500, 5000, 50000)),
)


def _formula(v, ctx):
    number = v["products"] * v["parts_per_product"] * (1.0 + (v["spare_share"] + v["reject_share"]) / 100.0)
    mass = v["part_mass"]
    limits = LIMITS[0][1] if mass > 30.0 else LIMITS[1][1] if mass >= 4.0 else LIMITS[2][1]
    kind = 1 + sum(number > limit * (1.0 + 1e-12) for limit in limits)
    return {
        "programme": number,
        "parts_per_day": number / v["work_days"],
        "production_type": kind,
        "next_limit": limits[kind - 1] if kind < 5 else 0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Production programme and type of production",
        version="1.0.0",
        summary="Number of parts to make per year from the product output with spares and rejects, and the type of production from this number and the mass of the part.",
        keywords=(
            "production programme",
            "production type",
            "mass production",
            "batch production",
            "annual output",
            "生产纲领",
            "生产类型",
            "大批大量",
            "单件小批",
            "年产量",
        ),
        inputs=(
            Param("products", "Products made per year.", symbol="Q_y", hard_min=1.0, whole=True),
            Param(
                "parts_per_product",
                "Parts of this kind in one product.",
                symbol="n",
                required=False,
                default=1,
                default_reason="one part",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "spare_share",
                "Spare parts on top.",
                unit="percent",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="no spares",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "reject_share",
                "Rejects on top.",
                unit="percent",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="no rejects",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "part_mass",
                "Mass of the part, for the type of production.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "work_days",
                "Working days per year.",
                symbol="d_a",
                required=False,
                default=250.0,
                default_reason="five days a week without holidays",
                hard_max=366.0,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("programme", "Parts to make per year.", "1", "N"),
            Output("parts_per_day", "Parts per working day.", "1", "N_d"),
            Output(
                "production_type",
                "1 single, 2 small batch, 3 medium batch, 4 large batch, 5 mass production.",
                "1",
                "k_P",
            ),
            Output(
                "next_limit", "Yearly number above which the next type starts; zero for mass production.", "1", "N_x"
            ),
        ),
        formulas=(
            "N = Q_y·n·(1 + α + β)",
            "k_P from N and the class of mass: above 30 kg, 4 to 30 kg, below 4 kg",
        ),
        assumptions=("Spares and rejects are both counted on the parts in the products, as in the cited equation.",),
        limitations=(
            "The limits are a teaching guide for machining; plants set their own.",
            "Part size and difficulty matter as well as the number.",
        ),
        sources=(TSINGHUA_PROGRAMME,),
        related=(
            "mechanical/Y-9003",
            "mechanical/Y-9005",
            "mechanical/Y-9102",
        ),
        formula=_formula,
    )
)
