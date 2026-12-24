"""mechanical/C-2507 — Settlement of a building on sand or silt that liquefies (GB 50011)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50011, positive

CALC_ID = "mechanical/C-2507"
SCOPE = "Follows the commentary of GB 50011-2010 (2016), 4.3.6, and the text of 4.3.11."
SHAKING = {"7": 0.05, "8": 0.15, "9": 0.30}


def _formula(v, ctx):
    sand, silt = v["sand_layers"] or [], v["silt_layers"] or []
    clay = [v["water_content"], v["liquid_limit"], v["plastic_limit"]]
    if not sand and not silt and all(c is None for c in clay):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give sand_layers, silt_layers or the values of the soft clay.",
            hint="Only layers that liquefy belong in the tables.",
        )
    result = {}
    if sand or silt:
        if v["width"] is None or v["pressure"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the settlement needs width and pressure.",
                hint="Width of the footing, or of the whole building when the footings stand close together.",
            )
        load = (0.01 * v["pressure"]) ** 0.6
        total = 0.0
        for row, kind in [(r, "sand") for r in sand] + [(r, "silt") for r in silt]:
            top, bottom = row["top"], row["bottom"]
            if bottom <= top:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the bottom of a layer must be deeper than its top.",
                    hint="Both depths count from the ground.",
                )
            wide = max(v["width"], 0.44 * bottom)
            if kind == "sand":
                dense = math.sqrt(row["blow_count"] / (0.23 * row["effective_stress"] + 16.0))
                state = (max(1.0 - dense, 0.0) / 0.5) ** 1.5
            else:
                state = 0.30 - 0.22 * (min(max(row["bearing_value"], 80.0), 300.0) - 80.0) / 220.0
            total += 0.44 / wide * v["cover_factor"] * SHAKING[v["intensity"]] * (bottom**2 - top**2) * load * state
        result["settlement"] = 1000.0 * total
        if v["allowed_settlement"] is not None:
            use = 100.0 * result["settlement"] / v["allowed_settlement"]
            result["utilization"] = use
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn("settles_too_much", f"The settlement is {use:.4g} % of the allowed value.")
    if any(c is not None for c in clay):
        if any(c is None for c in clay):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the check of soft clay needs water_content, liquid_limit and plastic_limit.",
                hint="Give all three or none.",
            )
        water, liquid, plastic = clay
        if liquid <= plastic:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: liquid_limit must be larger than plastic_limit.",
                hint="Check the two values.",
            )
        index = (water - plastic) / (liquid - plastic)
        result |= {"liquidity_index": index, "water_ratio": water / liquid}
        if v["intensity"] == "7":
            ctx.warn(
                "clay_rule_not_for_7", "The rule for soft clay is for intensity 8 with 0.30 g and for intensity 9."
            )
        elif liquid - plastic < 15.0 and water >= 0.9 * liquid * (1.0 - 1e-12) and index >= 0.75 * (1.0 - 1e-12):
            ctx.warn("clay_settles", "The silty clay counts as soft soil that settles in an earthquake.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of a building on sand or silt that liquefies (GB 50011)",
        version="1.0.0",
        summary="Mean settlement of a footing or a building after an earthquake from the layers of sand and silt that turn to liquid, to the commentary of GB 50011, 4.3.6, and the check for soft silty clay that settles in an earthquake, 4.3.11.",
        keywords=(
            "砂土液化后 房子下沉",
            "液化后下沉多少",
            "building sinks when the sand turns liquid",
            "liquefaction settlement",
            "earthquake settlement",
            "settlement after an earthquake",
            "seismic subsidence",
            "liquefied sand",
            "liquefied silt",
            "soft clay",
            "液化震陷",
            "震陷量",
            "液化沉降",
            "地震沉降",
            "软土震陷",
            "震陷性软土",
            "相对密实度",
            "GB 50011",
        ),
        inputs=(
            Param(
                "intensity",
                "Seismic intensity of the site. The settlement holds for design group 1.",
                kind="choice",
                choices=("7", "8", "9"),
            ),
            positive(
                "width",
                "Width of the footing. For houses with footings close together the width of the building.",
                "m",
                "B",
                False,
            ),
            positive(
                "pressure", "Pressure below the footing with the earthquake, characteristic value.", "kPa", "p", False
            ),
            Param(
                "sand_layers",
                "Layers of sand that liquefy.",
                kind="table",
                min_rows=1,
                max_rows=20,
                required=False,
                fields=(
                    Param(
                        "top",
                        "Depth of the top of the layer below the ground. Use 0 when the footing stands on the layer.",
                        unit="m",
                        symbol="d_2",
                        hard_min=0.0,
                    ),
                    Param(
                        "bottom",
                        "Depth of the bottom of the layer that liquefies.",
                        unit="m",
                        symbol="d_1",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "blow_count",
                        "Blow count of the standard penetration test.",
                        unit="1",
                        symbol="N",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "effective_stress",
                        "Effective stress of the soil above at the depth of the test.",
                        unit="kPa",
                        symbol="σ'_v",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "silt_layers",
                "Layers of silt that liquefy.",
                kind="table",
                min_rows=1,
                max_rows=20,
                required=False,
                fields=(
                    Param(
                        "top",
                        "Depth of the top of the layer below the ground. Use 0 when the footing stands on the layer.",
                        unit="m",
                        symbol="d_2",
                        hard_min=0.0,
                    ),
                    Param(
                        "bottom",
                        "Depth of the bottom of the layer that liquefies.",
                        unit="m",
                        symbol="d_1",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "bearing_value",
                        "Characteristic bearing capacity of the silt.",
                        unit="kPa",
                        symbol="f_ak",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "cover_factor",
                "Factor for the dry layer right below the footing: 1 without such a layer, 0 when it is as thick as 4.3.3 asks, values between for less.",
                unit="1",
                symbol="ξ",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="no help from a dry layer, on the safe side",
            ),
            positive("allowed_settlement", "Allowed settlement.", "mm", "s_lim", False),
            Param(
                "water_content",
                "Water content of the silty clay, for the check of soft clay.",
                unit="percent",
                symbol="w_s",
                hard_min=0.0,
                hard_max=300.0,
                required=False,
            ),
            Param(
                "liquid_limit",
                "Liquid limit of the silty clay.",
                unit="percent",
                symbol="w_L",
                hard_min=0.0,
                hard_max=300.0,
                required=False,
            ),
            Param(
                "plastic_limit",
                "Plastic limit of the silty clay.",
                unit="percent",
                symbol="w_P",
                hard_min=0.0,
                hard_max=300.0,
                required=False,
            ),
        ),
        outputs=(
            Output("settlement", "Mean settlement from the layers that liquefy.", "mm", "S_E"),
            Output("utilization", "Settlement over the allowed settlement.", "percent", "η"),
            Output("liquidity_index", "Liquidity index of the clay.", "1", "I_L"),
            Output("water_ratio", "Water content over the liquid limit.", "1", "r_w"),
        ),
        formulas=(
            "S_E = Σ 0.44/B·ξ·S_0·(d_1² − d_2²)·(0.01·p)^0.6·((1 − D_r)/0.5)^1.5 (sand)",
            "S_E = Σ 0.44/B·ξ·k·S_0·(d_1² − d_2²)·(0.01·p)^0.6 (silt)",
            "D_r = √(N/(0.23·σ'_v + 16))",
            "w_s ≥ 0.9·w_L, I_L ≥ 0.75 and I_P < 15 (soft clay that settles)",
        ),
        assumptions=(
            "S_0 is 0.05, 0.15 and 0.30 for intensity 7, 8 and 9 in design group 1.",
            "The width counts as at least 0.44·d_1.",
            "k falls from 0.30 at 80 kPa to 0.08 at 300 kPa.",
        ),
        limitations=(
            SCOPE,
            "The commentary says that the method is an estimate. It fits data from Japan well and data from China less well.",
            "The result is a mean value. Uneven settlement does more harm and must be judged apart.",
            "The commentary gives no S_0 for design groups 2 and 3.",
        ),
        sources=(
            gb50011("4.3.6, commentary, formulas 3 and 4", "Settlement of sand and silt that liquefies."),
            gb50011("4.3.11", "Soft silty clay that settles in an earthquake."),
        ),
        related=(
            "mechanical/C-2501",
            "mechanical/C-2502",
            "mechanical/C-6108",
        ),
        formula=_formula,
    )
)
