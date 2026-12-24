"""mechanical/H-7302 — vapour resistance and vapour pressure in each interface to GB 50176."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MAX_LAYERS, fraction, gb50176, layer_table, positive, temperature, vapor_profile

CALC_ID = "mechanical/H-7302"


GB_VAPOR = gb50176(
    "Clauses 3.3.1, 3.4.14, 3.4.15 and 7.1.3, table B.8",
    "Read for the vapour resistances and the vapour pressure at the interfaces.",
)


def _formula(v, ctx):
    profile = vapor_profile(CALC_ID, v)
    inside, outside = profile["inside"], profile["outside"]
    out = {
        "vapor_resistance": profile["total"],
        "indoor_pressure": inside,
        "outdoor_pressure": outside,
        "vapor_flow": (inside - outside) / profile["total"],
    }
    worst, place = 0.0, 0
    for i, (t, p, s) in enumerate(profile["interfaces"][:-1], 1):
        out[f"temperature_{i}"], out[f"pressure_{i}"], out[f"saturation_{i}"] = t, p, s
        if p / s > worst:
            worst, place = p / s, i
    if place:
        out["worst_interface"], out["worst_ratio"] = place, worst
        if worst > 1.0:
            ctx.warn("condensation", f"Water can condense behind layer {place}: check it with mechanical/H-7303.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vapour resistance and vapour pressure through a wall (GB 50176)",
        version="1.0.0",
        summary=(
            "Water vapour resistance of a wall or roof and, for every interface between its layers, the "
            "temperature, the vapour pressure and the saturation pressure: where the first exceeds the second, "
            "water can condense."
        ),
        keywords=(
            "GB 50176 vapour resistance",
            "water vapour diffusion wall",
            "vapour pressure profile",
            "interstitial condensation",
            "Glaser method single step",
            "蒸汽渗透阻",
            "水蒸气分压",
            "内部冷凝判断",
            "饱和水蒸气分压",
            "墙体防潮",
        ),
        inputs=(
            layer_table(
                "Layers from the inside to the outside. A membrane enters with a permeability of thickness over its resistance, a closed air layer with an equivalent conductivity and a very great permeability.",
                positive(
                    "permeability", "Water vapour permeability μ of the layer, table B.1.", "g/(m*hour*Pa)", "μ_i"
                ),
            ),
            temperature("outdoor_temperature", "Mean outdoor temperature of the heating period, table A.0.1.", "t_e"),
            fraction("outdoor_humidity", "Mean relative humidity outdoors in the heating period, table A.0.1.", "φ_e"),
            temperature(
                "indoor_temperature",
                "Indoor air temperature.",
                "t_i",
                required=False,
                default=18.0,
                default_reason="GB 50176-2016 clause 3.3.1: heated rooms in winter",
            ),
            fraction(
                "indoor_humidity",
                "Relative humidity indoors.",
                "φ_i",
                required=False,
                default=0.6,
                default_reason="GB 50176-2016 clause 3.3.1: upper end of the usual 30 to 60 %",
            ),
            Param(
                "inner_film",
                "Resistance of the inner surface R_i, table B.4.1-1.",
                unit="m**2*K/W",
                symbol="R_i",
                required=False,
                default=0.11,
                default_reason="GB 50176-2016 table B.4.1-1: walls, floors and flat ceilings",
                hard_min=0.0,
            ),
            Param(
                "outer_film",
                "Resistance of the outer surface R_e, table B.4.1-2.",
                unit="m**2*K/W",
                symbol="R_e",
                required=False,
                default=0.04,
                default_reason="GB 50176-2016 table B.4.1-2: outer walls and roofs in winter",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("vapor_resistance", "Total vapour resistance H_0.", "m**2*hour*Pa/g", "H_0"),
            Output("indoor_pressure", "Vapour pressure indoors.", "Pa", "P_i"),
            Output("outdoor_pressure", "Vapour pressure outdoors.", "Pa", "P_e"),
            Output("vapor_flow", "Vapour flow without condensation.", "g/(m**2*hour)", "g_v"),
            Output(
                "worst_interface",
                (
                    "Interface with the greatest ratio of vapour to saturation pressure, counted behind the layer of that "
                    "number."
                ),
                "1",
                "m_w",
            ),
            Output(
                "worst_ratio", "Vapour pressure over saturation pressure there; above 1 water condenses.", "1", "x_w"
            ),
            *(
                Output(f"{name}_{i}", f"{text} behind layer {i}, where another layer follows.", unit, f"{symbol}{i}")
                for name, text, unit, symbol in (
                    ("temperature", "Temperature", "degC", "θ_"),
                    ("pressure", "Vapour pressure", "Pa", "P_"),
                    ("saturation", "Saturation pressure", "Pa", "P_s"),
                )
                for i in range(1, MAX_LAYERS)
            ),
        ),
        formulas=(
            "H_i = d_i/μ_i (3.4.14), H_0 = Σ H_i (3.4.15)",
            "P_i = φ_i·p_s(t_i), P_e = φ_e·p_s(t_e), g_v = (P_i − P_e)/H_0",
            "P_m = P_i − (P_i − P_e)·Σ_{j≤m} H_j/H_0 behind layer m (7.1.3)",
            "θ_m = t_i − (t_i − t_e)·(R_i + Σ_{j≤m} R_j)/R_0, P_sm = p_s(θ_m)",
            "x_w = max(P_m/P_sm)",
        ),
        assumptions=("Steady flow of heat and vapour by diffusion. Vapour resistances of the surfaces are neglected.",),
        limitations=(
            (
                "Moisture carried by air through leaks, driving rain and the moisture of new buildings are not "
                "included and often weigh more."
            ),
            "Condensation inside a thick layer, away from its faces, is not seen; split such a layer.",
        ),
        sources=(GB_VAPOR,),
        related=(
            "mechanical/H-7303",
            "mechanical/H-7301",
            "mechanical/H-7001",
        ),
        formula=_formula,
    )
)
