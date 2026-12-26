"""mechanical/J-4014 — limits for houses of adobe, rammed earth and lime earth (GB/T 50011)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SEISMIC_SCOPE, gb50011, missing

CALC_ID = "mechanical/J-4014"


def _formula(v, ctx):
    vault, storeys = v["kind"] == "vault", v["storeys"]
    most = 2.0 if v["kind"] == "lime_earth" else 1.0
    tall = 6.0 if v["kind"] == "lime_earth" and storeys > 1 else 2.5
    needed = "vault_span" if vault else "wall_spacing"
    if v[needed] is None:
        raise missing(CALC_ID, f"this kind of house needs {needed}.", f"Give {needed}.")
    uses = {"storeys": storeys / most}
    out = {"storey_limit": most}
    if vault:
        uses["span"], out["span_limit"] = v["vault_span"] / 2.5, 2.5
    else:
        uses["height"], out["height_limit"] = v["eaves_height"] / tall, tall
        if storeys == 1:
            uses["spacing"], out["spacing_limit"] = v["wall_spacing"] / 3.2, 3.2
    if v["intensity"] != "8":
        uses["opening"], out["opening_limit"] = v["opening_width"] / 1.5, 1.5
    elif v["opening_width"] > 1.5:
        ctx.warn(
            "wide_opening", "The code limits openings only for intensity 6 and 7. At 8 keep them well below 1.5 m."
        )
    for name, use in uses.items():
        if use > 1.0 + 1e-9:
            ctx.warn(f"{name}_above_limit", f"The {name} of the house is above its limit.")
    if v["kind"] == "lime_earth" and storeys == 2 and v["intensity"] == "8":
        ctx.warn("two_storeys", "The commentary has two storeys of lime earth in mind up to intensity 7.")
    out["largest_use"] = max(uses.values())
    out["rules_met"] = float(out["largest_use"] <= 1.0 + 1e-9)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Limits for houses of adobe, rammed earth and lime earth (GB/T 50011)",
        version="1.0.0",
        summary="Check of the storeys, height, wall spacing, openings and vault span of an earthen house against the seismic rules of the Chinese code.",
        keywords=(
            "adobe",
            "rammed earth",
            "earthen house",
            "lime earth wall",
            "cave dwelling",
            "seismic limits",
            "生土房屋",
            "土坯房",
            "土坯房抗震",
            "层高限值",
            "横墙间距限值",
            "土坯墙",
            "灰土墙",
            "夯土墙",
            "土拱窑洞",
            "抗震构造",
            "masonry",
            "砌体结构",
            "GB/T 50011",
        ),
        inputs=(
            Param(
                "kind",
                "earth: adobe or rammed earth. lime_earth: earth with lime. vault: earthen vault or cave dwelling.",
                kind="choice",
                choices=("earth", "lime_earth", "vault"),
            ),
            Param("intensity", "Seismic fortification intensity.", kind="choice", choices=("6", "7", "8")),
            Param("storeys", "Number of storeys.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "eaves_height",
                "Height of the eaves above the ground; for two storeys the total height.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_spacing",
                "Largest spacing of the load-bearing cross walls. Not for vault.",
                unit="m",
                symbol="s_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_width",
                "Widest door or window in a load-bearing wall.",
                unit="m",
                symbol="b_o",
                required=False,
                default=0.0,
                default_reason="no openings in these walls",
                hard_min=0.0,
            ),
            Param(
                "vault_span",
                "Clear span of the vault. For vault.",
                unit="m",
                symbol="l_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("rules_met", "1: all limits are met. 0: at least one is not.", "1", "ok"),
            Output("largest_use", "Largest value over its limit.", "1", "u"),
            Output("storey_limit", "Most storeys.", "1", "n_max"),
            Output("height_limit", "Largest height.", "m", "H_max"),
            Output("spacing_limit", "Largest spacing of the cross walls.", "m", "s_max"),
            Output("span_limit", "Largest span of the vault.", "m", "l_max"),
            Output("opening_limit", "Largest opening at intensity 6 and 7.", "m", "b_max"),
        ),
        formulas=(
            "one storey: H ≤ 2.5 m, s_w ≤ 3.2 m; lime earth: n ≤ 2, H ≤ 6 m",
            "vault: l_n ≤ 2.5 m; openings at intensity 6 and 7: b_o ≤ 1.5 m",
        ),
        assumptions=(
            "Walls are tied at corners and junctions every 0.5 m of height, with a light roof, as 11.2.3 and 11.2.4 ask.",
            "Lime earth walls get a ring beam in each storey (11.2.7).",
        ),
        limitations=(
            SEISMIC_SCOPE,
            "These are rules of construction, not a calculation of strength. They do not make an earthen house safe at intensity 8 or above; regional rules can be stricter.",
            "The code gives no limit of the wall spacing for houses of two storeys.",
        ),
        sources=(
            gb50011("11.2.2, 11.2.4, 11.2.7", "Limits of storeys, height, wall spacing, vault span and openings."),
        ),
        related=(
            "mechanical/J-4001",
            "mechanical/J-4205",
        ),
        formula=_formula,
    )
)
