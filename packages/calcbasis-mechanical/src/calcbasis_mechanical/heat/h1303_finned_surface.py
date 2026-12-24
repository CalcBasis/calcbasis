"""mechanical/H-1303 — overall efficiency and resistance of a finned surface."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import AHTT_FIN_ARRAY, coefficient, fraction, positive, scope_error, temperature

CALC_ID = "mechanical/H-1303"


def _formula(v, ctx):
    h = v["coefficient"]
    shape = [v[n] for n in ("fin_thickness", "fin_height", "fin_conductivity")]
    if v["fin_efficiency"] is not None:
        if any(x is not None for x in shape):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: give either fin_efficiency or the measures of a flat fin.",
                hint="The measures fix the efficiency.",
            )
        efficiency = v["fin_efficiency"]
    elif all(x is not None for x in shape):
        d, height, k = shape[0] / 1000.0, shape[1] / 1000.0, shape[2]
        n = math.sqrt(2.0 * h / (k * d)) * (height + d / 2.0)
        efficiency = math.tanh(n) / n
    else:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give fin_efficiency, or fin_thickness, fin_height and fin_conductivity.",
            hint="mechanical/V-9402 gives the efficiency of pins and annular fins.",
        )
    bare = v["bare_coefficient"] if v["bare_coefficient"] is not None else h
    by_wall, by_fins = bare * v["bare_area"], efficiency * h * v["fin_area"]
    if by_wall + by_fins <= 0.0:
        raise scope_error(CALC_ID, "neither the fins nor the wall between them give off heat.", "Check the areas.")
    outer = 1.0 / (by_wall + by_fins)
    total = v["inner_resistance"] + outer
    drop = v["inner_temperature"] - v["outer_temperature"]
    flow = drop / total
    out = {
        "fin_efficiency_result": efficiency,
        "surface_efficiency": (by_wall + by_fins) / (by_wall + h * v["fin_area"]),
        "outer_resistance": outer,
        "total_resistance": total,
        "heat_flow": flow,
        "root_temperature": v["outer_temperature"] + flow * outer,
        "fin_share": by_fins * outer,
    }
    if v["plain_area"] is not None:
        plain = v["plain_coefficient"] if v["plain_coefficient"] is not None else bare
        without = v["inner_resistance"] + 1.0 / (plain * v["plain_area"])
        out["plain_heat_flow"] = drop / without
        out["gain"] = without / total
        if out["gain"] < 1.0:
            ctx.warn("no_gain", "The surface gives off less heat with fins than without.")
    if v["inner_resistance"] > outer:
        ctx.warn("inner_side", "Most of the resistance lies inside: more fins outside help little.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Finned surface: overall efficiency, resistance and heat flow",
        version="1.0.0",
        summary=(
            "Heat flow from a wall with fins and bare parts between them, with the resistance of the wall, a "
            "contact and the inner fluid in series, and the gain over the wall without fins."
        ),
        keywords=(
            "overall surface efficiency",
            "finned surface resistance",
            "fin array heat transfer",
            "finned wall overall resistance",
            "extended surface efficiency",
            "肋化表面总效率",
            "肋壁总热阻",
            "肋片组散热",
            "肋面效率",
        ),
        inputs=(
            positive("fin_area", "Surface of all fins.", "m**2", "A_f"),
            Param("bare_area", "Surface between the fins.", unit="m**2", symbol="A_b", hard_min=0.0),
            coefficient("coefficient", "Surface coefficient on the fins.", "h_f"),
            coefficient(
                "bare_coefficient",
                "Surface coefficient between the fins, as on the fins when left out.",
                "h_b",
                required=False,
            ),
            fraction(
                "fin_efficiency",
                "Efficiency of one fin. Or give thickness, height and conductivity of a flat fin.",
                "η_f",
                required=False,
            ),
            positive("fin_thickness", "Thickness of a flat fin.", "mm", "d", required=False),
            positive("fin_height", "Height of a flat fin.", "mm", "L", required=False),
            positive("fin_conductivity", "Conductivity of the fin.", "W/(m*K)", "k", required=False),
            temperature(
                "inner_temperature",
                "Temperature of the inner fluid, or of the wall at the fin root when no inner resistance is given.",
                "t_i",
            ),
            temperature("outer_temperature", "Temperature of the fluid at the fins.", "t_o"),
            Param(
                "inner_resistance",
                "Resistance of wall, contact and inner film for the whole surface.",
                unit="K/W",
                symbol="R_i",
                required=False,
                default=0.0,
                default_reason="the root temperature is known",
                hard_min=0.0,
            ),
            positive(
                "plain_area",
                "Outer surface of the same wall without fins, for the gain.",
                "m**2",
                "A_0",
                required=False,
            ),
            coefficient(
                "plain_coefficient",
                "Surface coefficient without fins, as between the fins when left out.",
                "h_0",
                required=False,
            ),
        ),
        outputs=(
            Output("fin_efficiency_result", "Efficiency of one fin.", "1", "η_e"),
            Output("surface_efficiency", "Overall efficiency of the surface.", "1", "η_o"),
            Output("outer_resistance", "Resistance of the finned side.", "K/W", "R_o"),
            Output("total_resistance", "Resistance between the two temperatures.", "K/W", "R_t"),
            Output("heat_flow", "Heat flow.", "W", "Q"),
            Output("root_temperature", "Temperature of the wall at the fin roots.", "degC", "t_r"),
            Output("fin_share", "Share of the heat that leaves through the fins.", "1", "x_f"),
            Output("plain_heat_flow", "Heat flow without fins.", "W", "Q_0"),
            Output("gain", "Heat flow with fins over that without.", "1", "g"),
        ),
        formulas=(
            "η_e = η_f, or tanh(m·L_c)/(m·L_c) with m = √(2·h_f/(k·d)), L_c = L + d/2",
            "η_o = (h_b·A_b + η_e·h_f·A_f)/(h_b·A_b + h_f·A_f)",
            "R_o = 1/(h_b·A_b + η_e·h_f·A_f), R_t = R_i + R_o",
            "Q = (t_i − t_o)/R_t, t_r = t_o + Q·R_o, x_f = η_e·h_f·A_f·R_o",
            "Q_0 = (t_i − t_o)/(R_i + 1/(h_0·A_0)), g = Q/Q_0",
        ),
        assumptions=("Fin roots and the wall between them have one temperature.",),
        limitations=(
            "Efficiencies of annular and pin fins come from mechanical/V-9402.",
            "Coefficients must belong to the finned surface; fins that stand close together lower them.",
        ),
        sources=(AHTT_FIN_ARRAY,),
        related=(
            "mechanical/H-1301",
            "mechanical/H-1302",
            "mechanical/V-9402",
            "mechanical/V-9505",
        ),
        formula=_formula,
    )
)
