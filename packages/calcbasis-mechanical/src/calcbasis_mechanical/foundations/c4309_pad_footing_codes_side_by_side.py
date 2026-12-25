"""mechanical/C-4309 — Pad footing under the same column load by five codes side by side."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import SCOPE_CODES, aci318, bending_steel, en1992, hk_concrete, is456, slab_minimum_steel
from ._concrete import CONCRETE
from ._gb import gb50007, not_negative, positive
from ._pad import Pad
from .c4101_punching import _formula as gb_punching
from .c4102_column_shear import _formula as gb_shear
from .c4103_footing_moments import _formula as gb_moments
from .c4202_pad_shear_aci import _formula as aci_shear
from .c4301_pad_punching_en import _formula as en_shear
from .c4306_pad_footing_hk import _formula as hk_footing
from .c4307_pad_footing_is import _formula as is_footing

CALC_ID = "mechanical/C-4309"
SCOPE = "Each value comes from the calculation of that code (C-4101 to C-4103, C-4301, C-4202, C-4307, C-4306)."
# factors for dead load and for imposed load
FACTORS = {"gb": (1.3, 1.5), "en": (1.35, 1.5), "aci": (1.4, 1.7), "is": (1.5, 1.5), "hk": (1.4, 1.6)}


class _Quiet:
    """The notes of the single codes are not repeated here."""

    def warn(self, *_):
        return None


def _check(code: str, v: dict, height: float) -> tuple[float, float, float]:
    """Largest use in shear and the bars along the length and along the width for one height in mm."""
    quiet, d = _Quiet(), height - v["steel_cover"]
    dead, live = FACTORS[code]
    load = dead * v["dead_load"] + live * v["imposed_load"]
    cube, fy = float(v["concrete"][1:]), float(v["steel"])
    data = {
        "load": load, "moment": 0.0, "width": v["width"], "length": v["length"], "column_length": v["column_length"],
        "column_width": v["column_width"], "height": height, "steel_cover": v["steel_cover"], "concrete_strength": cube, "yield_strength": fy,
    }  # fmt: skip
    if code == "gb":
        net, steel = load / (v["width"] * v["length"]), {400.0: 360.0, 500.0: 435.0}[fy]
        uses, bars = [], []
        for b, side, bt, at in (
            (v["length"], v["width"], v["column_length"], v["column_width"]),
            (v["width"], v["length"], v["column_width"], v["column_length"]),
        ):
            one = {
                "width": b, "length": side, "column_width": bt / 1e3, "column_length": at / 1e3, "height": height, "effective_depth": d,
                "net_pressure": net, "tensile_strength": CONCRETE[v["concrete"]][1], "top_width": None, "upper_depth": None, "edge_height": None, "section": "rectangle",
                "maximum_pressure": net, "minimum_pressure": None, "footing_weight": 0.0,
            }  # fmt: skip
            check = gb_punching if at + 2.0 * d < side * 1e3 else gb_shear
            uses.append(check(one, quiet)["utilization"])
            moment = gb_moments(one, quiet)["moment_1"]
            bars.append(max(moment * 1e6 / (0.9 * steel * d), 0.0015 * side * 1e3 * height))
        return max(uses), bars[0], bars[1]
    if code == "hk":
        found = hk_footing(data, quiet)
    elif code == "is":
        found = is_footing(data | {"column_concrete": None}, quiet)
    else:
        name, round_strength = {"en": "en1992", "aci": "aci318_95"}[code], 0.8 * cube
        data["concrete_strength"] = round_strength
        pad = Pad(load * 1e3, 0.0, v["width"] * 1e3, v["length"] * 1e3, v["column_length"], v["column_width"], d)
        bars = [
            max(
                bending_steel(name, round_strength, fy, m, b, d, CALC_ID),
                slab_minimum_steel(name, round_strength, fy, b, d, height),
            )
            for m, b in ((pad.moment_l(), pad.width), (pad.moment_b(), pad.length))
        ]
        if code == "en":
            share = 100.0 * math.sqrt(bars[0] / (pad.width * d) * bars[1] / (pad.length * d))
            found = en_shear(data | {"steel_ratio": share}, quiet)
        else:
            found = aci_shear(data, quiet)
        return found["utilization"], bars[0], bars[1]
    return found["utilization"], found["steel_l"], found["steel_b"]


def _needed(code: str, v: dict) -> float | None:
    """Smallest height in mm that passes the checks of the code."""

    def passes(height):
        try:
            return _check(code, v, height)[0] <= 100.0
        except CalcError:
            return False

    low = v["steel_cover"] + 60.0
    high = next((h for h in (low * 1.15**i for i in range(40)) if passes(h)), None)
    if high is None:
        return None
    if high == low:
        return low
    low = high / 1.15
    while high - low > 0.01:
        middle = (low + high) / 2.0
        low, high = (low, middle) if passes(middle) else (middle, high)
    return high


def _formula(v, ctx):
    if (
        v["column_length"] >= 1e3 * v["length"]
        or v["column_width"] >= 1e3 * v["width"]
        or v["steel_cover"] >= v["height"]
    ):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column must be smaller than the footing, and steel_cover below height.",
            hint="width and length are in m, the other sizes in mm.",
        )
    result, uses, needs = {}, {}, {}
    for code, (dead, live) in FACTORS.items():
        result[f"load_{code}"] = dead * v["dead_load"] + live * v["imposed_load"]
        try:
            use, along, across = _check(code, v, v["height"])
        except CalcError as problem:
            ctx.warn(
                f"no_result_{code}", f"This code gives no result for this footing: {problem.message.split(': ', 1)[-1]}"
            )
        else:
            uses[code] = use
            result |= {f"utilization_{code}": use, f"steel_l_{code}": along, f"steel_b_{code}": across}
        need = _needed(code, v)
        if need is not None:
            needs[code] = need
            result[f"height_{code}"] = need
    if not uses:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no code gives a result for this footing.",
            hint="The footing is far too thin or too thick for its size.",
        )
    high = [code for code, use in uses.items() if use > 100.0 * (1.0 + 1e-9)]
    if high:
        ctx.warn("shear_too_high", "The footing is too thin for shear by: " + ", ".join(high) + ".")
    return {
        "highest_utilization": max(uses.values()),
        "lowest_utilization": min(uses.values()),
        "largest_height": max(needs.values()),
        "smallest_height": min(needs.values()),
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pad footing under the same column load by five codes side by side",
        version="1.0.1",
        summary="Shear check, bars and needed height of one square or rectangular pad footing under a centred column load by GB 50007, Eurocode 2, ACI 318-95, IS 456 and the Hong Kong code, each with its own load factors.",
        keywords=(
            "同一个独立基础 哪国规范",
            "which code needs the thickest footing",
            "pad footing",
            "spread footing",
            "comparison",
            "code comparison",
            "punching",
            "reinforcement",
            "GB 50007",
            "Eurocode 2",
            "ACI 318",
            "IS 456",
            "Hong Kong",
            "独立基础",
            "多规范对比",
            "规范对比",
            "冲切",
            "基础配筋",
            "基础高度",
            "欧标",
            "美标",
            "印度规范",
        ),
        inputs=(
            not_negative(
                "dead_load",
                "Characteristic dead load of the column, without the footing and the soil on it.",
                "kN",
                "G_k",
            ),
            positive("imposed_load", "Characteristic imposed load of the column.", "kN", "Q_k"),
            positive("width", "Width of the footing.", "m", "B"),
            positive("length", "Length of the footing.", "m", "L"),
            positive("column_length", "Side of the column along the length.", "mm", "c_1"),
            positive("column_width", "Side of the column along the width.", "mm", "c_2"),
            positive("height", "Height of the footing.", "mm", "h"),
            positive(
                "steel_cover", "Distance from the bottom to the middle between the two layers of bars.", "mm", "a_s"
            ),
            Param(
                "concrete",
                "Grade of the concrete by its cube strength in MPa.",
                kind="choice",
                choices=("C20", "C25", "C30", "C35", "C40", "C45", "C50"),
            ),
            Param(
                "steel",
                "Yield strength of the bars in MPa.",
                kind="choice",
                choices=("400", "500"),
                default="500",
                default_reason="the only common grade that the Hong Kong code lists",
            ),
        ),
        outputs=(
            Output("highest_utilization", "Highest use in shear of all codes.", "percent", "η_max"),
            Output("lowest_utilization", "Lowest use in shear of all codes.", "percent", "η_min"),
            Output("largest_height", "Largest needed height.", "mm", "h_max"),
            Output("smallest_height", "Smallest needed height.", "mm", "h_min"),
            Output("load_gb", "Design load by GB 50007.", "kN", "N_1"),
            Output("utilization_gb", "Use in shear by GB 50007.", "percent", "η_1"),
            Output("steel_l_gb", "Bars along the length by GB 50007.", "mm**2", "A_L1"),
            Output("steel_b_gb", "Bars along the width by GB 50007.", "mm**2", "A_B1"),
            Output("height_gb", "Needed height by GB 50007.", "mm", "h_1"),
            Output("load_en", "Design load by Eurocode 2.", "kN", "N_2"),
            Output("utilization_en", "Use in shear by Eurocode 2.", "percent", "η_2"),
            Output("steel_l_en", "Bars along the length by Eurocode 2.", "mm**2", "A_L2"),
            Output("steel_b_en", "Bars along the width by Eurocode 2.", "mm**2", "A_B2"),
            Output("height_en", "Needed height by Eurocode 2.", "mm", "h_2"),
            Output("load_aci", "Design load by ACI 318-95.", "kN", "N_3"),
            Output("utilization_aci", "Use in shear by ACI 318-95.", "percent", "η_3"),
            Output("steel_l_aci", "Bars along the length by ACI 318-95.", "mm**2", "A_L3"),
            Output("steel_b_aci", "Bars along the width by ACI 318-95.", "mm**2", "A_B3"),
            Output("height_aci", "Needed height by ACI 318-95.", "mm", "h_3"),
            Output("load_is", "Design load by IS 456.", "kN", "N_4"),
            Output("utilization_is", "Use in shear by IS 456.", "percent", "η_4"),
            Output("steel_l_is", "Bars along the length by IS 456.", "mm**2", "A_L4"),
            Output("steel_b_is", "Bars along the width by IS 456.", "mm**2", "A_B4"),
            Output("height_is", "Needed height by IS 456.", "mm", "h_4"),
            Output("load_hk", "Design load by the Hong Kong code.", "kN", "N_5"),
            Output("utilization_hk", "Use in shear by the Hong Kong code.", "percent", "η_5"),
            Output("steel_l_hk", "Bars along the length by the Hong Kong code.", "mm**2", "A_L5"),
            Output("steel_b_hk", "Bars along the width by the Hong Kong code.", "mm**2", "A_B5"),
            Output("height_hk", "Needed height by the Hong Kong code.", "mm", "h_5"),
        ),
        formulas=(
            "N = γ_G·G_k + γ_Q·Q_k",
            "γ_G and γ_Q: GB 1.3 and 1.5, Eurocode 1.35 and 1.5, ACI 318-95 1.4 and 1.7, IS 456 1.5 and 1.5, Hong Kong 1.4 and 1.6",
            "η: larger use of punching and one-way shear by each code",
            "h_i: smallest height that passes the shear and size rules of the code",
        ),
        assumptions=(
            "The load is centred and the soil pressure even.",
            "Eurocode 2 and ACI use 0.8 times the cube strength as cylinder strength.",
            "For Eurocode 2 the bars that bending needs count for the shear strength.",
            "GB 50007 takes f_y of 360 and 435 MPa and f_t of GB/T 50010 for the grade.",
        ),
        limitations=(
            SCOPE,
            SCOPE_CODES,
            "The size of the footing is the same for all codes. The soil check has its own rules in each country.",
            "The needed height for GB 50007 includes the rule that the overhang is at most 2.5 times the height.",
            "The Hong Kong code lists bars of 250 and 500 MPa; with 400 MPa its formulas are used beyond that list.",
            "Anchorage, cracks, details and fire are not compared.",
        ),
        sources=(
            gb50007("8.2.7 to 8.2.12", "Punching, shear, moments and bars."),
            en1992("6.2.2, 6.4 and 9.8.2", "Shear, punching and bars."),
            aci318("9.2.1, 11.12 and 15.4", "Load factors, shear and bars."),
            is456("34.2 to 34.5, 36.4 and Table 18", "Footings and load factors."),
            hk_concrete("Table 2.1, 6.1.5.7 and 6.7.2", "Load factors, punching and footings."),
        ),
        related=(
            "mechanical/C-4101",
            "mechanical/C-4301",
            "mechanical/C-4202",
            "mechanical/C-4307",
            "mechanical/C-4306",
        ),
        formula=_formula,
    )
)
