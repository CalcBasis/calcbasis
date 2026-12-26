"""mechanical/N-3109 — air that dilutes the vapour of a solvent."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_3103

CALC_ID = "mechanical/N-3109"


def _formula(v, ctx):
    molar, tlv = v["molar_mass"], v["threshold_value"]
    bare = 24.0e6 / (molar * tlv)
    per_kg = bare * v["safety_factor"]
    out = {"air_per_kg": per_kg, "air_per_kg_without_factor": bare}
    rate = v["evaporation_rate"]
    if rate is not None:
        flow = per_kg * rate
        out["air_flow"] = flow
        out["undiluted_vapour"] = 24.0 * rate / molar
        if v["volume"] is not None:
            out["air_changes"] = flow / v["volume"]
        if v["available_flow"] is not None:
            reached = 24.0e6 * rate / (molar * v["available_flow"])
            out["reached_concentration"] = reached
            out["concentration_ratio"] = reached / tlv
            if reached > tlv:
                ctx.warn("above_limit", "The air that is there leaves the vapour above its threshold limit value.")
    elif v["available_flow"] is not None:
        ctx.warn("no_rate", "Without the rate of evaporation the concentration cannot be worked out.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Dilution air for the vapour of a solvent, down to its threshold limit value (IS 3103)",
        version="1.0.0",
        summary=(
            "Air that dilutes the vapour of an evaporating solvent down to its threshold limit value after clause "
            "4.5.2.2 of IS 3103: the air for every kg that evaporates, the flow for a given rate of evaporation, "
            "and the concentration that is reached with a flow that is given."
        ),
        keywords=(
            "dilution ventilation",
            "solvent evaporation",
            "threshold limit value",
            "dilution air per kg",
            "safety factor of dilution",
            "稀释通风",
            "溶剂蒸发",
            "阈限值",
            "稀释风量",
            "安全系数",
        ),
        inputs=(
            Param(
                "molar_mass",
                "Molar mass of the solvent.",
                unit="g/mol",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            Param(
                "threshold_value",
                "Threshold limit value of the solvent, by volume in parts per million.",
                unit="1",
                symbol="TLV",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100000.0,
            ),
            Param(
                "safety_factor",
                "Constant k of the clause, which stands for how well the air mixes, where the exhaust is and how far it is from the vapour. The clause gives 3 to 10.",
                unit="1",
                symbol="k",
                hard_min=1.0,
                hard_max=20.0,
                default=5.0,
                default_reason="the middle of the 3 to 10 of the clause",
            ),
            Param(
                "evaporation_rate",
                "Solvent that evaporates in an hour. Leave it out to report the air for one kg alone.",
                unit="kg/h",
                symbol="G",
                hard_min=0.0,
                hard_max=1000.0,
                required=False,
            ),
            Param(
                "available_flow",
                "Air the room already has, to report the concentration it reaches. Leave it out where the flow is what is looked for.",
                unit="m**3/h",
                symbol="Q_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "volume",
                "Volume of the room, for the air changes.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("air_per_kg", "Air for every kg of solvent that evaporates.", "m**3/kg", "q"),
            Output("air_flow", "Air the room needs.", "m**3/h", "Q"),
            Output("undiluted_vapour", "Vapour the solvent makes, as a volume of gas.", "m**3/h", "V_g"),
            Output("air_changes", "Air changes an hour with that flow.", "1/h", "n"),
            Output("reached_concentration", "Concentration that the air the room already has leads to.", "1", "C"),
            Output("concentration_ratio", "That concentration over the threshold limit value.", "1", "r"),
            Output(
                "air_per_kg_without_factor",
                "Air for every kg with the constant k left at 1, which is the bare dilution.",
                "m**3/kg",
                "q_0",
            ),
        ),
        formulas=(
            "q = 24·10⁶·k/(M·TLV), in m³ for every kg",
            "Q = q·G",
            "C = 24·10⁶·G/(M·Q), in parts per million",
        ),
        assumptions=(
            (
                "The 24·10⁶ of the clause holds the volume of one kmol of gas, about 24 m³, so the air is at about 20 "
                "°C and at the pressure of the place."
            ),
            "The vapour mixes with the whole of the air of the room, which is what dilution ventilation assumes.",
            "The threshold limit value is by volume, in parts per million.",
        ),
        limitations=(
            (
                "Dilution is only for a vapour that is not very harmful and that comes off slowly and evenly. A "
                "harmful vapour, a dust or a sudden release needs local exhaust or an enclosure, as the code itself "
                "says."
            ),
            (
                "The constant k of the clause is a wide band. Where the air mixes badly or the exhaust is far from "
                "the vapour, the top of the band is the honest choice."
            ),
            (
                "The threshold limit value is not in the code. It has to be taken from the list that applies where "
                "the work is done, and that list changes over the years."
            ),
            (
                "The flow that keeps a vapour below its lower flammable limit is another calculation; use "
                "mechanical/N-3110 for it."
            ),
        ),
        sources=(IS_3103,),
        related=(
            "mechanical/N-3110",
            "mechanical/N-3010",
            "mechanical/N-3101",
            "mechanical/N-1204",
        ),
        formula=_formula,
    )
)
