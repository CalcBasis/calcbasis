"""mechanical/D-5206 — area and depths of a settler."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SETTLER_RULE, SETTLER_SIZE, positive, scope_error

CALC_ID = "mechanical/D-5206"


def _formula(v, ctx):
    light, heavy = v["light_flow"], v["heavy_flow"]
    total = light + heavy + v["recycle_flow"]
    area = total / v["specific_flow"]
    width = (area / v["length_ratio"]) ** 0.5
    top, bottom, band = v["light_depth"], v["heavy_depth"], v["band_depth"]
    if band >= top + bottom:
        raise scope_error(CALC_ID, "the dispersion band fills the settler.", "Make the layers deeper.")
    out = {
        "settler_area": area,
        "width": width * 1000.0,
        "length": area / width * 1000.0,
        "total_flow": total,
        "light_velocity": light / (width * top / 1000.0) / 60.0,
        "heavy_velocity": (total - light) / (width * bottom / 1000.0) / 60.0,
        "light_time": area * top / 1000.0 / light * 60.0,
        "light_held": area * top / 1000.0,
        "band_share": band / (top + bottom),
        "flow_per_width": total / width,
    }
    if v["solvent_price"] is not None:
        out["solvent_value"] = out["light_held"] * v["solvent_price"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Settler area of a mixer-settler",
        version="1.0.0",
        summary=(
            "Area, width and length of the settler of an extraction stage from the specific flow that the "
            "dispersion allows, with the speed and the hold-up of the light layer."
        ),
        keywords=(
            "mixer-settler settler sizing",
            "specific settler flow",
            "dispersion band",
            "solvent extraction settler",
            "organic velocity",
            "澄清槽面积",
            "混合澄清槽",
            "比澄清流量",
            "分散带",
            "有机相流速",
        ),
        inputs=(
            positive("light_flow", "Flow of the light liquid, often the organic one.", "m**3/h", "Q_L"),
            positive("heavy_flow", "Flow of the heavy liquid, often the aqueous one.", "m**3/h", "Q_H"),
            Param(
                "recycle_flow",
                "Heavy liquid that is pumped back from the settler to the mixer.",
                unit="m**3/h",
                symbol="Q_R",
                required=False,
                default=0.0,
                default_reason="no recycle",
                hard_min=0.0,
            ),
            positive(
                "specific_flow",
                "Flow of both liquids per area of the settler, from a test.",
                "m**3/(m**2*hour)",
                "v_s",
                required=False,
                default=5.867,
                default_reason="2.4 US gallons per minute and square foot, a value for copper plants",
            ),
            positive(
                "length_ratio",
                "Length of the settler over its width.",
                "1",
                "R_L",
                required=False,
                default=3.0,
                default_reason="first choice",
                hard_max=100.0,
            ),
            positive("light_depth", "Depth of the light layer.", "mm", "h_L"),
            positive("heavy_depth", "Depth of the heavy layer.", "mm", "h_H"),
            Param(
                "band_depth",
                "Depth of the band of drops between the layers in the test.",
                unit="mm",
                symbol="h_b",
                required=False,
                default=0.0,
                default_reason="not given",
                hard_min=0.0,
            ),
            positive("solvent_price", "Price of the light liquid per volume.", "1/m**3", "c_L", required=False),
        ),
        outputs=(
            Output("settler_area", "Area of the settler.", "m**2", "A"),
            Output("width", "Width.", "mm", "B"),
            Output("length", "Length.", "mm", "L"),
            Output("total_flow", "Flow of both liquids into the settler.", "m**3/h", "Q"),
            Output("light_velocity", "Speed of the light layer along the settler.", "m/min", "u_L"),
            Output("heavy_velocity", "Speed of the heavy layer along the settler.", "m/min", "u_H"),
            Output("light_time", "Time of the light liquid in the settler.", "min", "t_L"),
            Output("light_held", "Light liquid held in the settler.", "m**3", "V_L"),
            Output("band_share", "Depth of the band over that of both layers.", "1", "y_b"),
            Output("flow_per_width", "Flow per width.", "m**3/(m*hour)", "q_B"),
            Output("solvent_value", "Value of the light liquid held, in the currency of the price.", "1", "C_L"),
        ),
        formulas=(
            "Q = Q_L + Q_H + Q_R, A = Q/v_s",
            "B = (A/R_L)^(1/2), L = A/B, q_B = Q/B",
            "u_L = Q_L/(60·B·h_L/1000), u_H = (Q_H + Q_R)/(60·B·h_H/1000)",
            "V_L = A·h_L/1000, t_L = 60·V_L/Q_L",
            "y_b = h_b/(h_L + h_H)",
            "C_L = V_L·c_L",
        ),
        assumptions=(
            ("The liquids spread evenly over the width."),
            ("The area grows in proportion to the flow at the same depth of the band."),
        ),
        limitations=(
            (
                "The specific flow depends on the solvent, the temperature, the phase that is continuous and the "
                "mixing; measure it with the real liquids. The default is a value for copper extraction."
            ),
            ("For drops that settle by themselves use mechanical/S-3002, for the weirs mechanical/S-3004."),
        ),
        sources=(
            SETTLER_RULE,
            SETTLER_SIZE,
        ),
        related=(
            "mechanical/D-5201",
            "mechanical/S-3002",
            "mechanical/S-3004",
            "mechanical/D-5110",
        ),
        formula=_formula,
    )
)
