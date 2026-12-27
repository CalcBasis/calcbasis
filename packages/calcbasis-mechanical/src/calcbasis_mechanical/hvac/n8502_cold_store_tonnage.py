"""mechanical/N-8502 — capacity a cold store counts as."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50072_TONNAGE

CALC_ID = "mechanical/N-8502"


def _formula(v, ctx):
    volume = v["nominal_volume"]
    bands = ((1000.0, 0.40), (2000.0, 0.50), (10000.0, 0.55), (15000.0, 0.60))
    table = 0.62
    for limit, value in bands:
        if volume <= limit:
            table = value
            break
    if volume < 500.0:
        ctx.warn(
            "below_table",
            "Table 1 of the explanation starts at 500 m³, so its first line was used for a room smaller than that.",
        )
    factor = v["factor"]
    if factor is None:
        factor = table * (0.8 if v["goods"] == "fruit_vegetable" else 1.0)
    goods_volume = volume * factor
    return {
        "tonnage": goods_volume * v["goods_density"] / 1000.0,
        "factor_used": factor,
        "table_factor": table,
        "goods_volume": goods_volume,
        "tonnage_per_volume": goods_volume * v["goods_density"] / 1000.0 / volume,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Capacity a cold store counts as, from the nominal volume of its rooms (GB 50072-2021 clause 3.0.2)",
        version="1.0.1",
        summary=(
            "Capacity a cold store counts as, after clause 3.0.2 of GB 50072-2021: the nominal volume of each "
            "cold room is multiplied by the share of that volume the goods really take and by the density of the "
            "goods, and the rooms are added up, so that stores of different shapes can be compared and charged by "
            "one figure."
        ),
        keywords=(
            "cold store capacity",
            "nominal volume of a cold store",
            "volume utilisation factor",
            "cold store tonnage",
            "frozen goods density",
            "冷库计算容量",
            "公称容积",
            "容积利用系数",
            "冷库吨位",
            "冷藏容量",
        ),
        inputs=(
            Param(
                "nominal_volume",
                "Nominal volume of the room, which clause 3.0.1 works out as the inner area of the room times its clear height.",
                unit="m**3",
                symbol="V_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000000.0,
            ),
            Param(
                "goods_density",
                "Density the goods are stacked at. Clause 3.0.5 wants the real density and never less than table 3.0.5 of the standard gives.",
                unit="kg/m**3",
                symbol="ρ_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2000.0,
                default=250.0,
                default_reason="frozen meat in cartons",
            ),
            Param(
                "goods",
                "Kind of goods the room holds. The explanation of clause 3.0.3 multiplies the factor of its table by 0.8 for a store of fruit and vegetables.",
                kind="choice",
                choices=["general", "fruit_vegetable"],
                default="general",
                default_reason="goods other than fruit and vegetables",
            ),
            Param(
                "factor",
                "Volume utilisation factor of clause 3.0.3, the volume the goods take divided by the nominal volume. Leave it out to fall back on table 1 of the explanation.",
                unit="1",
                symbol="η",
                hard_min=0.05,
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("tonnage", "Capacity the room counts as.", "t", "G"),
            Output("factor_used", "Volume utilisation factor the calculation worked with.", "1", "η_u"),
            Output(
                "table_factor",
                (
                    "Factor table 1 of the explanation gives for a room of that size, before the fruit and vegetable "
                    "correction."
                ),
                "1",
                "η_t",
            ),
            Output("goods_volume", "Volume the goods themselves take.", "m**3", "V_g"),
            Output("tonnage_per_volume", "Capacity for each m³ of nominal volume.", "t/m**3", "g_v"),
        ),
        formulas=(
            "G = Σ(V_i·η_i·ρ_i)/1000, here for one room",
            "η = 0.40 for 500 to 1000 m³, 0.50 to 2000 m³, 0.55 to 10000 m³",
            "η = 0.60 to 15000 m³ and 0.62 above that",
            "η is multiplied by 0.8 for a store of fruit and vegetables",
        ),
        assumptions=(
            (
                "The nominal volume is the one of clause 3.0.1, the inner area of the room times its clear height, "
                "with the columns and the plant inside it not taken out."
            ),
            ("The goods are stacked the ordinary way for their kind, which is what the factor of table 1 stands for."),
            ("Clause 3.0.2 adds the rooms of a store up, so each room is worked out on its own and the results added."),
        ),
        limitations=(
            (
                "Clause 3.0.3 wants the factor worked out by taking the aisles, the equipment, the columns, the gaps "
                "around the goods and the pallets out of the volume. Table 1 of the explanation is only what to fall "
                "back on where that cannot be worked out."
            ),
            "Table 1 of the explanation starts at 500 m³. For a smaller room the page uses the first line of the table and warns; the real share is often lower, so give the factor.",
            (
                "The capacity is a figure for comparing and charging. It is not how much the room can really hold on "
                "a given day, which depends on the packing and the pallets."
            ),
            (
                "A store that keeps its goods on racks is counted by the largest load of each pallet position "
                "instead, which clause 3.0.4 asks for."
            ),
        ),
        sources=(GB_50072_TONNAGE,),
        related=(
            "mechanical/N-8503",
            "mechanical/N-8501",
            "mechanical/N-8506",
            "mechanical/N-8504",
        ),
        formula=_formula,
    )
)
