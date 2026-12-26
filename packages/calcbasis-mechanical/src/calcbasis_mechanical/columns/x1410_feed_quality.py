"""mechanical/X-1410 — thermal condition q of a column feed."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import fraction, own, positive, temperature, value_error

CALC_ID = "mechanical/X-1410"


QUALITY = own(
    "Heat balance of the feed stage",
    "q is by definition the heat that turns one mole of feed into saturated vapour, over the molar heat of vaporization.",
)


def _need(v, name):
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: this feed needs {name}.", hint="Give it, or vapor_share.")
    return v[name]


def _formula(v, ctx):
    latent = 1000.0 * v["heat_of_vaporization"]
    if v["vapor_share"] is not None:
        if v["feed_temperature"] is not None:
            raise value_error(CALC_ID, "vapor_share and feed_temperature exclude each other.", "Leave one out.")
        q = 1.0 - v["vapor_share"]
    else:
        t, bubble, dew = _need(v, "feed_temperature"), v["bubble_temperature"], v["dew_temperature"]
        if bubble is not None and dew is not None and dew < bubble:
            raise value_error(CALC_ID, "the dew point lies below the bubble point.", "Check the two temperatures.")
        if bubble is not None and t <= bubble:
            q = 1.0 if t == bubble else 1.0 + _need(v, "liquid_heat_capacity") * (bubble - t) / latent
        elif dew is not None and t >= dew:
            q = 0.0 if t == dew else -_need(v, "vapor_heat_capacity") * (t - dew) / latent
        else:
            _need(v, "bubble_temperature")
            _need(v, "dew_temperature")
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the feed is part liquid and part vapour.",
                hint="Give vapor_share instead of the temperatures.",
            )
    out = {"feed_quality": q}
    if abs(q - 1.0) > 1e-12:
        out["q_line_slope"] = q / (q - 1.0)
    if v["feed"] is not None:
        out["liquid_change"] = q * v["feed"]
        out["vapor_change"] = (1.0 - q) * v["feed"]
        out["heat_to_boiling"] = v["feed"] * (q - 1.0) * latent / 3600.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal condition of a column feed: q value, slope of the q line and flows below the feed",
        version="1.0.0",
        summary=(
            "Thermal condition q of the feed of a distillation column from its temperature, for cold liquid, "
            "boiling liquid, two phases, saturated and superheated vapour, with the slope of the q line and the "
            "change of the flows at the feed."
        ),
        keywords=(
            "q value of feed",
            "feed thermal condition",
            "q line slope",
            "subcooled feed distillation",
            "superheated vapour feed",
            "feed quality McCabe-Thiele",
            "liquid fraction of feed",
            "进料热状况",
            "q值计算",
            "q线斜率",
            "过冷液体进料",
            "进料热状态参数",
            "过热蒸汽进料",
        ),
        inputs=(
            positive("heat_of_vaporization", "Molar heat of vaporization of the feed.", "kJ/mol", "H_v"),
            temperature("feed_temperature", "Temperature of the feed at column pressure.", "t_F", required=False),
            temperature("bubble_temperature", "Bubble point of the feed at column pressure.", "t_b", required=False),
            temperature("dew_temperature", "Dew point of the feed at column pressure.", "t_d", required=False),
            positive(
                "liquid_heat_capacity",
                "Molar heat capacity of the liquid, for a feed below its bubble point.",
                "J/(mol*K)",
                "c_L",
                required=False,
            ),
            positive(
                "vapor_heat_capacity",
                "Molar heat capacity of the vapour, for a feed above its dew point.",
                "J/(mol*K)",
                "c_V",
                required=False,
            ),
            fraction(
                "vapor_share",
                "Share of vapour in a feed of two phases; replaces the temperatures.",
                "ψ",
                required=False,
            ),
            positive("feed", "Flow of the feed.", "kmol/h", "F", required=False),
        ),
        outputs=(
            Output(
                "feed_quality",
                (
                    "Thermal condition of the feed: heat that turns it into saturated vapour over the heat of "
                    "vaporization."
                ),
                "1",
                "q",
            ),
            Output(
                "q_line_slope",
                "Slope of the q line in the x-y diagram; left out for q = 1, where the line is vertical.",
                "1",
                "s_q",
            ),
            Output("liquid_change", "Liquid that the feed adds below the feed stage.", "kmol/h", "ΔL"),
            Output(
                "vapor_change",
                "Vapour that the feed adds above the feed stage; negative when it condenses vapour.",
                "kmol/h",
                "ΔV",
            ),
            Output("heat_to_boiling", "Heat that brings the feed to its bubble point; negative above it.", "kW", "Q_b"),
        ),
        formulas=(
            "cold liquid, t_F ≤ t_b: q = 1 + c_L·(t_b − t_F)/H_v",
            "two phases: q = 1 − ψ",
            "vapour, t_F ≥ t_d: q = −c_V·(t_F − t_d)/H_v",
            "s_q = q/(q − 1)",
            "ΔL = q·F, ΔV = (1 − q)·F",
            "Q_b = F·(q − 1)·H_v",
        ),
        assumptions=(
            "The heat of vaporization is the same for feed and column, as in the method of McCabe and Thiele.",
            "Heat capacities are constant over the range.",
        ),
        limitations=(
            (
                "Between bubble and dew point the temperature alone is not enough: give the share of vapour, for "
                "example from mechanical/X-1403."
            ),
            ("Take bubble and dew point at the pressure of the feed stage, not at the pressure ahead of the valve."),
        ),
        sources=(QUALITY,),
        related=(
            "mechanical/X-1401",
            "mechanical/X-1403",
            "mechanical/S-4012",
            "mechanical/X-2005",
        ),
        formula=_formula,
    )
)
