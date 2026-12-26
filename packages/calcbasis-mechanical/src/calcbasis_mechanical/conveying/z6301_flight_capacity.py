"""mechanical/Z-6301 — capacity and lump size of a flight conveyor."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FLIGHT_CODE, FLOW, one_of, scope_error

CALC_ID = "mechanical/Z-6301"


# largest lump in mm on one and on two strands of chain, by length and width of the flights
LUMPS = {
    "300x100": (75.0, 90.0),
    "300x150": (90.0, 100.0),
    "375x150": (115.0, 125.0),
    "450x150": (125.0, 150.0),
    "375x200": (115.0, 200.0),
    "450x200": (None, 200.0),
    "600x200": (None, 250.0),
    "600x250": (None, 300.0),
    "750x250": (None, 350.0),
}


def _formula(v, ctx):
    one_of(CALC_ID, v, ("speed", "flow"))
    section = v["filling"] * v["trough_width"] * v["layer_depth"] / 1e6
    load = v["bulk_density"] * section
    speed = v["speed"] if v["flow"] is None else v["flow"] / (3.6 * load)
    out = {
        "capacity": 3.6 * load * speed,
        "volume_flow": 3600.0 * section * speed,
        "chain_speed": speed,
        "line_load": load,
        "section": section,
    }
    if v["flight_size"] is not None:
        largest = LUMPS[v["flight_size"]][v["strands"] == "two"]
        if largest is None:
            raise scope_error(CALC_ID, "the code uses these flights on two strands only.", "Set strands to two.")
        out["largest_lump"] = largest
        if v["lump_size"] is not None and v["lump_size"] > largest:
            ctx.warn("lumps_too_large", "The lumps are larger than the code allows for these flights.")
    elif v["lump_size"] is not None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: a check of the lumps needs flight_size.", hint="Give the flights."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Capacity and lump size of a flight conveyor",
        version="1.0.0",
        summary="Flow of a scraper conveyor from the filled section and the chain speed, the speed for a given flow, and the largest lump for the size of the flights.",
        keywords=(
            "scraper conveyor capacity",
            "flight conveyor",
            "drag conveyor",
            "chain speed",
            "lump size",
            "刮板输送机输送量",
            "埋刮板",
            "刮板尺寸",
            "块度",
            "链速",
        ),
        inputs=(
            Param("trough_width", "Width of the trough.", unit="mm", symbol="B", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "layer_depth",
                "Depth of the material in the trough.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "filling",
                "Mean share of this depth that is filled, for heaps in front of the flights and for a slope.",
                symbol="φ",
                required=False,
                default=1.0,
                default_reason="even layer on a level conveyor",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "speed",
                "Speed of the chain. Give the speed or the flow.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow",
                "Flow wanted, for the speed.",
                unit="t/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flight_size",
                "Length and width of the flights, for the lump size. For flights that carry both ways the width of the table is half of theirs.",
                kind="choice",
                required=False,
                choices=(
                    "300x100",
                    "300x150",
                    "375x150",
                    "450x150",
                    "375x200",
                    "450x200",
                    "600x200",
                    "600x250",
                    "750x250",
                ),
            ),
            Param(
                "strands",
                "Strands of chain, for the lump size.",
                kind="choice",
                choices=("one", "two"),
                required=False,
                default="one",
                default_reason="the smaller lumps of the table",
            ),
            Param(
                "lump_size",
                "Largest lump, for a check.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("capacity", "Mass flow.", "t/h", "Q_m"),
            Output("volume_flow", "Volume flow.", "m**3/h", "Q_V"),
            Output("chain_speed", "Speed of the chain.", "m/s", "v_c"),
            Output("line_load", "Material per metre.", "kg/m", "m_G"),
            Output("section", "Section filled with material.", "m**2", "A"),
            Output("largest_lump", "Largest lump for these flights.", "mm", "a_max"),
        ),
        formulas=(
            "A = φ·B·h, m_G = ρ·A",
            "Q_V = 3600·A·v_c, Q_m = ρ·Q_V",
        ),
        assumptions=("The material moves as fast as the chain.",),
        limitations=(
            "The code asks for a lower capacity on a slope but gives no factor; put it into the filling.",
            "In a conveyor with low flights the layer can be several times deeper than the flights; use the real depth.",
            "Material that slides back over the flights lowers the flow.",
        ),
        sources=(
            FLIGHT_CODE,
            FLOW,
        ),
        related=(
            "mechanical/Z-1101",
            "mechanical/Z-6401",
            "mechanical/Z-6404",
            "mechanical/M-6313",
        ),
        formula=_formula,
    )
)
