"""mechanical/N-8501 — cooling equipment and compressor load of cold rooms."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50072_OLD, scope_error

CALC_ID = "mechanical/N-8501"


NAMES = ("envelope", "goods", "ventilation", "motors", "operation")


def _formula(v, ctx):
    rooms = v["rooms"]
    each = [sum(r[n] for n in NAMES) + (r["goods_factor"] - 1.0) * r["goods"] for r in rooms]
    if sum(each) <= 0.0:
        raise scope_error(CALC_ID, "all heat flows are zero.", "Give the heat flows of the rooms.")
    sums = [sum(r[n] for r in rooms) for n in NAMES]
    factors = [v[n] for n in ("envelope_factor", "goods_share", "ventilation_share", "motor_share", "operation_share")]
    loss = 1.07 if v["system"] == "direct" else 1.12
    return {
        "compressor_load": loss * sum(n * q for n, q in zip(factors, sums, strict=True)),
        "equipment_load": sum(each),
        "largest_room": max(each),
        "loss_factor": loss,
        "envelope_sum": sums[0],
        "goods_sum": sums[1],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cold store: load of the cooling equipment and of the compressors (GB 50072-2010)",
        version="1.0.0",
        summary=(
            "Load of the air coolers of cold rooms and the load of the compressors for one evaporating "
            "temperature, from the five heat flows of each room with the factors of GB 50072-2010, an old "
            "edition."
        ),
        keywords=(
            "cold store load",
            "cold room refrigeration load",
            "evaporator load",
            "compressor load",
            "cooling equipment load",
            "freezing room",
            "冷库",
            "冷间冷却设备负荷",
            "机械负荷",
            "冷库冷负荷",
            "冷藏间",
            "冻结间",
        ),
        inputs=(
            Param(
                "rooms",
                "Cold rooms that work at this evaporating temperature.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param("envelope", "Heat through walls, floor and roof.", unit="kW", symbol="Q_1", hard_min=0.0),
                    Param("goods", "Heat of the goods.", unit="kW", symbol="Q_2", hard_min=0.0),
                    Param("ventilation", "Heat of the ventilation air.", unit="kW", symbol="Q_3", hard_min=0.0),
                    Param("motors", "Heat of motors in the room.", unit="kW", symbol="Q_4", hard_min=0.0),
                    Param(
                        "operation",
                        "Heat of persons, light and open doors; 0 for cooling and freezing rooms.",
                        unit="kW",
                        symbol="Q_5",
                        hard_min=0.0,
                    ),
                    Param(
                        "goods_factor",
                        "1.3 for cooling and freezing rooms and for warm goods put directly into a store room, else 1.",
                        symbol="p",
                        hard_min=1.0,
                        hard_max=1.3,
                    ),
                ),
            ),
            Param(
                "envelope_factor",
                "Correction of the heat through the envelope for the season, table 6.1.2 of the code.",
                symbol="n_1",
                hard_min=0.3,
                hard_max=1.0,
            ),
            Param(
                "goods_share",
                "Goods that are handled at the same time: 0.3 to 0.6 for cooled stores, 0.5 to 0.8 for frozen stores, 1 for processing.",
                symbol="n_2",
                hard_min=0.3,
                hard_max=1.0,
            ),
            Param(
                "ventilation_share",
                "Ventilation at the same time: 0.5 to 1.",
                symbol="n_3",
                hard_min=0.5,
                hard_max=1.0,
                default=1.0,
                default_reason="all rooms are ventilated at the same time",
            ),
            Param(
                "motor_share",
                "Motors that run at the same time, table 6.1.4 of the code.",
                symbol="n_4",
                hard_min=0.3,
                hard_max=1.0,
                default=1.0,
                default_reason="all motors run at the same time",
            ),
            Param(
                "operation_share",
                "Rooms that are open at the same time, table 6.1.4 of the code.",
                symbol="n_5",
                hard_min=0.3,
                hard_max=1.0,
                default=1.0,
                default_reason="all rooms are open at the same time",
            ),
            Param(
                "system",
                "direct: refrigerant in the air coolers. indirect: brine or another coolant.",
                kind="choice",
                choices=("direct", "indirect"),
                default="direct",
                default_reason="refrigerant in the coolers",
            ),
        ),
        outputs=(
            Output("compressor_load", "Load of the compressors.", "kW", "Q_j"),
            Output("equipment_load", "Load of the cooling equipment of all rooms.", "kW", "Q_S"),
            Output("largest_room", "Load of the cooling equipment of the largest room.", "kW", "Q_Sm"),
            Output("loss_factor", "Factor for the cold lost in pipes and equipment.", "1", "R"),
            Output("envelope_sum", "Heat through the envelopes, all rooms.", "kW", "S_1"),
            Output("goods_sum", "Heat of the goods, all rooms.", "kW", "S_2"),
        ),
        formulas=(
            "Q_S = Σ (Q_1 + p·Q_2 + Q_3 + Q_4 + Q_5)",
            "Q_Sm = max (Q_1 + p·Q_2 + Q_3 + Q_4 + Q_5)",
            "S_1 = Σ Q_1, S_2 = Σ Q_2, S_3 = Σ Q_3, S_4 = Σ Q_4, S_5 = Σ Q_5",
            "Q_j = (n_1·S_1 + n_2·S_2 + n_3·S_3 + n_4·S_4 + n_5·S_5)·R",
            "R = 1.07 (direct), 1.12 (indirect)",
        ),
        assumptions=("All rooms have the same evaporating temperature. Do the calculation once for each temperature.",),
        limitations=(
            (
                "This follows the edition of 2010, which was replaced in 2021. The new edition was not read. Use the "
                "result for reference only."
            ),
            (
                "For small stores the old edition uses the load of the day with 12 to 16 running hours. That way is "
                "not included."
            ),
            "The tables for n_1, n_4 and n_5 are not given here. The defaults of 1 are on the safe side.",
            "Find the heat of goods with mechanical/N-8504 and that of air with mechanical/N-8505.",
        ),
        sources=(GB_50072_OLD,),
        related=(
            "mechanical/N-8504",
            "mechanical/N-8505",
            "mechanical/N-8001",
        ),
        formula=_formula,
    )
)
