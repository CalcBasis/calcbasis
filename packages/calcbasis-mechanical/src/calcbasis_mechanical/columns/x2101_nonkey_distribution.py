"""mechanical/X-2101 — distribution of all components between distillate and bottoms."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, value_error

CALC_ID = "mechanical/X-2101"


SPLIT = own(
    "Total reflux relation of Fenske applied to every component",
    "At total reflux the ratio of any two components changes by their relative volatility on each stage; the logarithm "
    "of the split then is a straight line over the logarithm of the volatility (Hengstebeck and Geddes).",
)


def _formula(v, ctx):
    rows, light, heavy = v["components"], round(v["light_key"]) - 1, round(v["heavy_key"]) - 1
    if max(light, heavy) >= len(rows) or light == heavy:
        raise value_error(CALC_ID, "the keys must be two rows of the table.", "Rows are counted from 1.")
    high, low = rows[light]["volatility"], rows[heavy]["volatility"]
    if high <= low * (1.0 + 1e-6):
        raise value_error(CALC_ID, "the light key must be the more volatile one.", "Check the rows of the keys.")
    up = math.log(v["light_recovery"] / (1.0 - v["light_recovery"]))
    down = math.log((1.0 - v["heavy_recovery"]) / v["heavy_recovery"])
    if up <= down:
        raise value_error(CALC_ID, "the recoveries separate nothing.", "Both recoveries usually lie above 0.9.")
    stages = (up - down) / math.log(high / low)
    top, rest = [], []
    for row in rows:
        log = max(min(down + stages * math.log(row["volatility"] / low), 700.0), -700.0)
        top.append(row["feed"] / (1.0 + math.exp(-log)))
        rest.append(row["feed"] / (1.0 + math.exp(log)))
        if low < row["volatility"] < high:
            ctx.warn("between_keys", "A component lies between the keys: its split is the least certain.")
    d, b = sum(top), sum(rest)
    out = {
        "minimum_stages": stages,
        "distillate": d,
        "bottoms": b,
        "light_key_top": top[light] / d,
        "heavy_key_top": top[heavy] / d,
        "light_key_bottom": rest[light] / b,
        "heavy_key_bottom": rest[heavy] / b,
    }
    for i, (one, other) in enumerate(zip(top, rest, strict=True), 1):
        out[f"distillate_{i}"], out[f"bottoms_{i}"] = one, other
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Split of a multicomponent feed from the recoveries of two key components",
        version="1.0.0",
        summary=(
            "Flows of all components of a feed in distillate and bottoms when the recoveries of the light and the "
            "heavy key are given, with the least number of stages at total reflux."
        ),
        keywords=(
            "Hengstebeck-Geddes method",
            "distribution of nonkey components",
            "Fenske equation multicomponent",
            "key components distillation",
            "component split distillate bottoms",
            "shortcut material balance column",
            "非关键组分分配",
            "关键组分",
            "亨斯特贝克法",
            "清晰分割与非清晰分割",
            "多组分精馏物料衡算",
            "芬斯克方程",
        ),
        inputs=(
            Param(
                "components",
                "The components, from the most to the least volatile.",
                kind="table",
                min_rows=2,
                max_rows=10,
                fields=(
                    positive("feed", "Molar flow in the feed.", "kmol/h", "f_i"),
                    positive("volatility", "Volatility relative to any one reference component.", "1", "α_i"),
                ),
            ),
            positive("light_key", "Row of the light key component.", "1", "i_L", whole=True, hard_max=10.0),
            positive("heavy_key", "Row of the heavy key component.", "1", "i_H", whole=True, hard_max=10.0),
            inner_fraction("light_recovery", "Share of the light key that goes to the distillate.", "φ_L"),
            inner_fraction("heavy_recovery", "Share of the heavy key that goes to the bottoms.", "φ_H"),
        ),
        outputs=(
            Output("minimum_stages", "Least number of ideal stages, at total reflux, reboiler included.", "1", "N_min"),
            Output("distillate", "Flow of the distillate.", "kmol/h", "D"),
            Output("bottoms", "Flow of the bottoms.", "kmol/h", "B_t"),
            Output("light_key_top", "Mole fraction of the light key in the distillate.", "1", "x_DL"),
            Output("heavy_key_top", "Mole fraction of the heavy key in the distillate.", "1", "x_DH"),
            Output("light_key_bottom", "Mole fraction of the light key in the bottoms.", "1", "x_BL"),
            Output("heavy_key_bottom", "Mole fraction of the heavy key in the bottoms.", "1", "x_BH"),
            *(
                Output(f"distillate_{i}", f"Flow of component {i} in the distillate.", "kmol/h", f"d_{i}")
                for i in range(1, 11)
            ),
            *(
                Output(f"bottoms_{i}", f"Flow of component {i} in the bottoms.", "kmol/h", f"b_{i}")
                for i in range(1, 11)
            ),
        ),
        formulas=(
            "r_L = φ_L/(1 − φ_L), r_H = (1 − φ_H)/φ_H",
            "N_min = ln(r_L/r_H)/ln(α_L/α_H)",
            "d_i/b_i = r_H·(α_i/α_H)^N_min",
            "d_i = f_i·(d_i/b_i)/(1 + d_i/b_i), b_i = f_i − d_i",
            "D = Σ d_i, B_t = Σ b_i",
            "x_DL = d_L/D, x_DH = d_H/D, x_BL = b_L/B_t, x_BH = b_H/B_t",
        ),
        assumptions=(
            ("The split at a real reflux is taken as that at total reflux, which is close for usual reflux ratios."),
            "Constant relative volatilities, best as geometric mean of top and bottom.",
        ),
        limitations=(
            "Components between the two keys are split the least reliably.",
            (
                "At reflux ratios close to the minimum the lightest and the heaviest components split more sharply "
                "than shown."
            ),
            "Azeotropes are outside the method.",
        ),
        sources=(SPLIT,),
        related=(
            "mechanical/S-4011",
            "mechanical/X-7301",
            "mechanical/X-1401",
        ),
        formula=_formula,
    )
)
