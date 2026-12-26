"""mechanical/Y-7014 — carbon equivalent and saturation of cast iron."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IRON_CE

CALC_ID = "mechanical/Y-7014"


def _formula(v, ctx):
    carbon, silicon = v["carbon"], v["silicon"]
    usual = carbon + silicon / 3.0
    freezing = carbon + 0.23 * silicon - 0.03 * v["manganese"] + 0.32 * v["phosphorus"]
    freezing += 0.64 * v["sulphur"] + 0.02 * v["nickel"] + 0.06 * v["chromium"]
    eutectic = 4.23 - (silicon + v["phosphorus"]) / 3.2
    out = {
        "carbon_equivalent": usual,
        "liquidus_equivalent": freezing,
        "saturation": carbon / eutectic,
        "eutectic_carbon": eutectic,
    }
    if v["wanted_equivalent"] is not None:
        out["carbon_change"] = v["wanted_equivalent"] - usual
    if carbon < 2.0:
        ctx.warn(
            "not_cast_iron", "With less than about 2 % carbon this is steel; use an equation for its transformation."
        )
    elif out["saturation"] > 1.0 + 1e-9:
        ctx.warn("above_eutectic", "The iron is hypereutectic: coarse graphite forms first and may float.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Carbon equivalent and saturation of cast iron",
        version="1.0.0",
        summary="Carbon equivalent of a cast iron from the usual rule and from the start of freezing, the degree of saturation, and whether the iron lies below or above the eutectic.",
        keywords=(
            "carbon equivalent",
            "cast iron",
            "degree of saturation",
            "eutectic",
            "grey iron",
            "碳当量",
            "共晶度",
            "铸铁",
            "亚共晶",
            "过共晶",
        ),
        inputs=(
            Param("carbon", "Carbon.", unit="percent", symbol="C", hard_min=0.0, hard_min_exclusive=True, hard_max=6.0),
            Param("silicon", "Silicon.", unit="percent", symbol="Si", hard_min=0.0, hard_max=6.0),
            Param(
                "manganese",
                "Manganese.",
                unit="percent",
                symbol="Mn",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=3.0,
            ),
            Param(
                "phosphorus",
                "Phosphorus.",
                unit="percent",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "sulphur",
                "Sulphur.",
                unit="percent",
                symbol="S",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "nickel",
                "Nickel.",
                unit="percent",
                symbol="Ni",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=5.0,
            ),
            Param(
                "chromium",
                "Chromium.",
                unit="percent",
                symbol="Cr",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=3.0,
            ),
            Param(
                "wanted_equivalent",
                "Carbon equivalent wanted, for the carbon to add.",
                unit="percent",
                symbol="CE_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=8.0,
            ),
        ),
        outputs=(
            Output("carbon_equivalent", "Carbon equivalent, C + Si/3.", "percent", "CE"),
            Output("liquidus_equivalent", "Carbon equivalent from the start of freezing.", "percent", "CE_L"),
            Output("saturation", "Degree of saturation.", "1", "S_c"),
            Output("eutectic_carbon", "Carbon of an eutectic iron with this silicon and phosphorus.", "percent", "C_e"),
            Output(
                "carbon_change", "Carbon to add for the wanted equivalent; below zero, to take out.", "percent", "ΔC"
            ),
        ),
        formulas=(
            "CE = C + Si/3",
            "CE_L = C + 0.23·Si − 0.03·Mn + 0.32·P + 0.64·S + 0.02·Ni + 0.06·Cr",
            "C_e = 4.23 − (Si + P)/3.2, S_c = C/C_e",
        ),
        assumptions=("The composition is that of the melt when it is poured.",),
        limitations=(
            "The equation from the start of freezing holds from below the eutectic up to it, not above.",
            "The carbon equivalent for the welding of steel is a different one.",
        ),
        sources=(IRON_CE,),
        related=(
            "mechanical/Y-7001",
            "mechanical/Y-7006",
            "mechanical/Y-7013",
        ),
        formula=_formula,
    )
)
