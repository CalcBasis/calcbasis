"""mechanical/D-4301 — trays, load and output of a tray dryer."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, one_of, positive, share

CALC_ID = "mechanical/D-4301"


def _formula(v, ctx):
    x1, x2 = v["initial_moisture"], v["final_moisture"]
    if x2 >= x1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the final moisture must be lower than the initial one.",
            hint="Both are on wet basis: water over the wet mass.",
        )
    plate = v["tray_length"] * v["tray_width"] / 1e6
    load = plate * v["layer_thickness"] / 1000.0 * v["bulk_density"]
    yield_ = (1.0 - x1) / (1.0 - x2)
    cycle = v["drying_time"] + v["handling_time"]
    if one_of(CALC_ID, v, ("tray_count", "product_rate")) == "tray_count":
        trays = v["tray_count"]
    else:
        trays = math.ceil(v["product_rate"] * cycle / (load * yield_) - 1e-9)
    batch = trays * load
    return {
        "trays": trays,
        "load_per_tray": load,
        "tray_area": trays * plate,
        "batch_mass": batch,
        "product_per_batch": batch * yield_,
        "water_per_batch": batch * (1.0 - yield_),
        "mean_product_rate": batch * yield_ / cycle,
        "mean_evaporation": batch * (1.0 - yield_) / v["drying_time"],
        "solid_per_area": load * (1.0 - x1) / plate,
        "drying_share": v["drying_time"] / cycle,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tray dryer: load, trays and output",
        version="1.0.0",
        summary=(
            "Wet load, product and water of a tray dryer from the trays and the layer, with the mean output over "
            "the cycle of drying and handling, or the number of trays for a wanted output."
        ),
        keywords=(
            "tray dryer",
            "cabinet dryer",
            "number of trays",
            "batch dryer capacity",
            "tray loading",
            "厢式干燥器",
            "烘箱",
            "烘盘数量",
            "装料量",
            "干燥面积",
            "批次产量",
        ),
        inputs=(
            positive("tray_length", "Inner length of a tray.", "mm", "l"),
            positive("tray_width", "Inner width of a tray.", "mm", "w"),
            positive("layer_thickness", "Thickness of the wet layer.", "mm", "z"),
            positive("bulk_density", "Bulk density of the wet material.", "kg/m**3", "ρ_b"),
            Param(
                "initial_moisture",
                "Moisture at the start, on wet basis. Between 0 and 0.9999, or in percent with the unit %.",
                unit="1",
                symbol="x_1",
                hard_min=0.0,
                hard_max=0.9999,
            ),
            share("final_moisture", "Moisture at the end, on wet basis.", "x_2"),
            positive("drying_time", "Drying time, for example from mechanical/D-4004.", "hour", "t_d"),
            Param(
                "handling_time",
                "Time for loading, unloading and heating up per batch.",
                unit="hour",
                symbol="t_h",
                required=False,
                default=0.0,
                default_reason="output counted during drying only",
                hard_min=0.0,
            ),
            positive("tray_count", "Number of trays. Give this or the output.", "1", "n", required=False, whole=True),
            positive(
                "product_rate", "Wanted mean output of dry product over the whole cycle.", "kg/h", "P", required=False
            ),
        ),
        outputs=(
            Output("trays", "Number of trays.", "1", "n_t"),
            Output("batch_mass", "Wet material per batch.", "kg", "m_1"),
            Output("product_per_batch", "Dry product per batch.", "kg", "m_2"),
            Output("water_per_batch", "Water removed per batch.", "kg", "m_v"),
            Output("mean_product_rate", "Mean output of product over the cycle.", "kg/h", "P_m"),
            Output("mean_evaporation", "Mean evaporation during drying.", "kg/h", "R_v"),
            Output("tray_area", "Area of all trays.", "m**2", "A"),
            Output("load_per_tray", "Wet material per tray.", "kg", "m_t"),
            Output("solid_per_area", "Dry solid per area, for the drying time.", "kg/m**2", "q_s"),
            Output("drying_share", "Share of the cycle used for drying.", "1", "y_t"),
        ),
        formulas=(
            "m_t = l·w·10⁻⁶·z/1000·ρ_b",
            "y = (1 − x_1)/(1 − x_2)",
            "n_t = P·(t_d + t_h)/(m_t·y), rounded up",
            "m_1 = n_t·m_t, m_2 = y·m_1, m_v = m_1 − m_2",
            "P_m = m_2/(t_d + t_h), R_v = m_v/t_d",
            "A = n_t·l·w·10⁻⁶, q_s = m_t·(1 − x_1)/(l·w·10⁻⁶), y_t = t_d/(t_d + t_h)",
        ),
        assumptions=(("All trays carry the same layer and dry in the same time."),),
        limitations=(
            ("Trays near the air inlet dry faster: the slowest tray sets the time."),
            ("The drying time belongs to one layer thickness; a thicker layer needs more than its share."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-4004",
            "mechanical/D-4001",
            "mechanical/D-4303",
        ),
        formula=_formula,
    )
)
