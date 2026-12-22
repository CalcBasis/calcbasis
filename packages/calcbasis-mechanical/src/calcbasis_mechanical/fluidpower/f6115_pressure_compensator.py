"""mechanical/F-6115 — size of a pressure compensator."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS
from ._oil import ATMOSPHERE, oil_modulus, positive

CALC_ID = "mechanical/F-6115"


def _formula(v, ctx):
    low, fill, high = (v[k] for k in ("lowest_temperature", "filling_temperature", "highest_temperature"))
    if not low <= fill <= high:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the filling temperature must lie between the lowest and the highest one. No result is returned.",
            hint="Check the order of the three temperatures.",
        )
    net = v["oil_expansion"] - 3.0 * v["housing_expansion"]
    if net <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the housing expands more than the oil. No result is returned.",
            hint="Check the two expansion coefficients; that of the housing is the one per length.",
        )
    oil, depth, patm = v["oil_volume"], v["ambient_pressure"], v["atmospheric_pressure"]
    warm, cold = oil * net * (high - fill), oil * net * (fill - low)
    squeezed = oil * depth / (10.0 * v["bulk_modulus"])
    air = v["trapped_air"] * depth / (depth + patm)
    total = (warm + cold + squeezed + air + v["moving_volume"] + v["leakage_reserve"]) * (1.0 + v["margin"])
    if total <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: nothing changes the oil volume. No result is returned.",
            hint="Give the temperatures, the pressure outside or the volume of the moving parts.",
        )
    return {
        "compensator_volume": total,
        "warm_expansion": warm,
        "cold_contraction": cold,
        "compression_volume": squeezed,
        "air_volume_loss": air,
        "share_of_oil": total / oil,
        "filling_level": 1.0 - warm * (1.0 + v["margin"]) / total,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure compensator size for subsea and sealed hydraulic systems",
        version="1.0.0",
        summary=(
            "Volume a bladder, bellows or piston compensator must take up so that an oil-filled housing under "
            "water or a sealed reservoir keeps the pressure of its surroundings: thermal expansion, compression "
            "of the oil and of trapped air, cylinder rods and leakage."
        ),
        keywords=(
            "pressure compensator volume",
            "subsea compensator sizing",
            "oil filled housing compensation",
            "sealed reservoir bladder",
            "depth compensation oil volume",
            "压力补偿器容积",
            "水下液压补偿器",
            "深海压力补偿",
            "闭式油箱 皮囊",
            "充油补偿 容积",
        ),
        inputs=(
            positive("oil_volume", "Volume of the oil in the housing, the lines and the compensator.", "L", "V"),
            Param(
                "lowest_temperature",
                "Lowest temperature of the oil.",
                unit="degC",
                symbol="t_1",
                hard_min=-80.0,
                hard_max=300.0,
            ),
            Param(
                "filling_temperature",
                "Temperature at which the system is filled.",
                unit="degC",
                symbol="t_0",
                hard_min=-80.0,
                hard_max=300.0,
            ),
            Param(
                "highest_temperature",
                "Highest temperature of the oil, also in storage in the sun.",
                unit="degC",
                symbol="t_2",
                hard_min=-80.0,
                hard_max=300.0,
            ),
            Param(
                "ambient_pressure",
                "Pressure of the water outside, as gauge pressure (about 1 bar for every 10 m).",
                unit="bar",
                symbol="p_u",
                required=False,
                default=0.0,
                default_reason="at the surface",
                hard_min=0.0,
                hard_max=2000.0,
            ),
            oil_modulus("Bulk modulus of the oil."),
            Param(
                "trapped_air",
                "Air left in the system after filling, at atmospheric pressure.",
                unit="L",
                symbol="V_a",
                required=False,
                default=0.0,
                default_reason="well bled",
                hard_min=0.0,
            ),
            Param(
                "moving_volume",
                "Change of the oil volume by cylinder rods and accumulators.",
                unit="L",
                symbol="V_z",
                required=False,
                default=0.0,
                default_reason="none given",
                hard_min=0.0,
            ),
            Param(
                "leakage_reserve",
                "Oil that may leak out until the next service.",
                unit="L",
                symbol="V_l",
                required=False,
                default=0.0,
                default_reason="none given",
                hard_min=0.0,
            ),
            Param(
                "margin",
                "Extra volume as a share.",
                symbol="x_r",
                required=False,
                default=0.0,
                default_reason="no margin asked for",
                hard_min=0.0,
                hard_max=5.0,
            ),
            positive(
                "oil_expansion",
                "Volume expansion coefficient of the oil.",
                "1/K",
                "β",
                required=False,
                default=0.0007,
                default_reason="hydraulic oil, the value HAWE gives",
            ),
            Param(
                "housing_expansion",
                "Linear expansion coefficient of the housing.",
                unit="1/K",
                symbol="α_G",
                required=False,
                default=0.0,
                default_reason="left out, on the safe side",
                hard_min=0.0,
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("compensator_volume", "Volume the compensator must be able to take up and give back.", "L", "V_K"),
            Output("warm_expansion", "Growth of the oil from filling to the highest temperature.", "L", "V_w"),
            Output("cold_contraction", "Shrinking from filling to the lowest temperature.", "L", "V_k"),
            Output("compression_volume", "Compression of the oil by the pressure outside.", "L", "V_p"),
            Output("air_volume_loss", "Compression of the trapped air.", "L", "V_x"),
            Output("share_of_oil", "Compensator volume over the oil volume.", "1", "x_V"),
            Output("filling_level", "How full the compensator should be after filling.", "1", "x_0"),
        ),
        formulas=(
            "β_n = β − 3·α_G",
            "V_w = V·β_n·(t_2 − t_0), V_k = V·β_n·(t_0 − t_1)",
            "V_p = V·p_u/K",
            "V_x = V_a·p_u/(p_u + p_atm)",
            "V_K = (V_w + V_k + V_p + V_x + V_z + V_l)·(1 + x_r)",
            "x_V = V_K/V, x_0 = 1 − V_w·(1 + x_r)/V_K",
        ),
        assumptions=(
            ("The worst cases can follow each other: hot at the surface, cold at depth."),
            ("The pressure inside equals that outside; the small spring pressure of the compensator is left out."),
            ("Trapped air is compressed slowly at one temperature and does not dissolve."),
        ),
        limitations=(
            ("With the cylinders moving the filling level holds for the rods drawn in; check the other end position."),
            ("The bulk modulus rises with the pressure; a value at low pressure is on the safe side."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/F-6107",
            "mechanical/F-7008",
            "mechanical/F-1203",
        ),
        formula=_formula,
    )
)
