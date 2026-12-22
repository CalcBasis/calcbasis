"""mechanical/S-3105 — weirs and interface of a three-phase separator."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import MECHANICS, NPTEL_TRAY, positive

CALC_ID = "mechanical/S-3105"


def crest(flow: float, length: float) -> float:
    """Height (mm) of the liquid over a straight weir; flow in m³/h, length in mm."""
    return 750.0 * (flow / 3600.0 / (length / 1000.0)) ** (2.0 / 3.0)


def _formula(v, ctx):
    ratio = v["oil_density"] / v["water_density"]
    if ratio >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the oil must be lighter than the water. No result is returned.",
            hint="Check whether the two densities were swapped.",
        )
    oil_crest = crest(v["oil_flow"], v["oil_weir_length"])
    water_crest = crest(v["water_flow"], v["water_weir_length"])
    top = v["oil_weir_height"] + oil_crest
    if (v["water_weir_height"] is None) == (v["interface_height"] is None):
        raise CalcError(
            "missing_input" if v["water_weir_height"] is None else "invalid_value",
            f"{CALC_ID}: give exactly one of water_weir_height and interface_height.",
            hint="Give the water weir to get the interface, or the interface to get the water weir.",
        )
    if v["interface_height"] is not None:
        interface = v["interface_height"]
        if interface >= v["oil_weir_height"]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the interface would be above the oil weir. No result is returned.",
                hint="Lower interface_height or raise the oil weir.",
            )
        weir = interface + ratio * (top - interface) - water_crest
        if weir <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: no water weir can hold this interface. No result is returned.",
                hint="Make the water weir longer, so that the crest is smaller.",
            )
    else:
        weir = v["water_weir_height"]
        interface = (weir + water_crest - ratio * top) / (1.0 - ratio)
        if interface >= v["oil_weir_height"]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: water would run over the oil weir. No result is returned.",
                hint="Lower the water weir or make it longer.",
            )
        if interface <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: oil would leave with the water. No result is returned.",
                hint="Raise the water weir.",
            )
    return {
        "interface": interface,
        "water_weir": weir,
        "weir_difference": v["oil_weir_height"] - weir,
        "oil_layer": top - interface,
        "oil_crest": oil_crest,
        "water_crest": water_crest,
        "oil_level": top,
        "sensitivity": 1.0 / (1.0 - ratio),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Three-phase separator: weir heights and oil-water interface",
        version="1.0.0",
        summary=(
            "Height of the oil-water interface that settles between an oil weir and a water weir, from the "
            "balance of static heads and the crest over each weir. Or the height of the water weir for the "
            "interface you want."
        ),
        keywords=(
            "oil weir water weir",
            "three phase separator interface",
            "oil bucket and water weir",
            "weir height difference",
            "oil pad thickness",
            "interface control weir",
            "油堰 水堰",
            "三相分离器界面",
            "油水界面高度",
            "堰板高度",
            "油层厚度",
            "堰上液头",
        ),
        inputs=(
            positive("oil_flow", "Flow of the oil.", "m**3/h", "Q_o"),
            positive("water_flow", "Flow of the water.", "m**3/h", "Q_w"),
            positive("oil_density", "Density of the oil.", "kg/m**3", "ρ_o"),
            positive("water_density", "Density of the water.", "kg/m**3", "ρ_w"),
            positive("oil_weir_height", "Height of the oil weir above the bottom.", "mm", "H_o"),
            positive("oil_weir_length", "Length of the edge of the oil weir.", "mm", "b_o"),
            positive("water_weir_length", "Length of the edge of the water weir.", "mm", "b_w"),
            positive(
                "water_weir_height",
                "Height of the water weir above the same bottom. Give this or interface_height.",
                "mm",
                "H_w",
                required=False,
            ),
            positive(
                "interface_height",
                "Height of the interface wanted. Give this or water_weir_height.",
                "mm",
                "H_g",
                required=False,
            ),
        ),
        outputs=(
            Output("interface", "Height of the interface above the bottom.", "mm", "H_i"),
            Output("water_weir", "Height of the water weir.", "mm", "H_wu"),
            Output("weir_difference", "Oil weir above water weir.", "mm", "ΔH"),
            Output("oil_layer", "Thickness of the oil layer.", "mm", "s_o"),
            Output("oil_crest", "Oil above the edge of its weir.", "mm", "c_o"),
            Output("water_crest", "Water above the edge of its weir.", "mm", "c_w"),
            Output("oil_level", "Height of the oil surface.", "mm", "H_t"),
            Output("sensitivity", "Rise of the interface for each millimetre at the water weir.", "1", "k_s"),
        ),
        formulas=(
            "c_o = 750·(Q_o/b_o)^(2/3), c_w = 750·(Q_w/b_w)^(2/3), in mm with m³/s and m",
            "H_t = H_o + c_o",
            "H_i = [ρ_w·(H_wu + c_w) − ρ_o·H_t]/(ρ_w − ρ_o)",
            "H_wu = H_i + ρ_o/ρ_w·(H_t − H_i) − c_w, if H_i = H_g is given",
            "s_o = H_t − H_i, ΔH = H_o − H_wu",
            "k_s = ρ_w/(ρ_w − ρ_o)",
        ),
        assumptions=(
            ("The gas space above both weirs has the same pressure."),
            ("The channel under the oil bucket or baffle is wide, so its loss is left out."),
            ("Straight sharp weirs without side contraction."),
        ),
        limitations=(
            (
                "With close densities the interface reacts strongly: a crest that changes by 1 mm moves it by k_s "
                "millimetres. Use adjustable weirs."
            ),
            ("Emulsion between the layers is not counted."),
            ("Check the settling of droplets and the residence times separately (mechanical/S-3106)."),
        ),
        sources=(
            MECHANICS,
            NPTEL_TRAY,
        ),
        related=(
            "mechanical/S-3004",
            "mechanical/S-3106",
            "mechanical/S-3002",
        ),
        formula=_formula,
    )
)
