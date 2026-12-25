"""mechanical/H-2306 — hot water store with layers."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, own, positive, scope_error, temperature

CALC_ID = "mechanical/H-2306"


RHO, HEAT, WATER_K = 990.0, 4180.0, 0.63
STANDING = own(
    "Two layers of water with a boundary that spreads by conduction",
    "Derived from the balance of heat of each layer and the equation of conduction for two bodies in contact.",
)


def _formula(v, ctx):
    d, height = v["diameter"] / 1000.0, v["height"] / 1000.0
    hot, cold, useful, around = (v[f"{n}_temperature"] for n in ("hot", "cold", "least", "ambient"))
    if min(hot, cold, useful) < 0.0 or max(hot, cold) > 200.0:
        raise scope_error(CALC_ID, "the water has to lie between 0 °C and 200 °C.", "Check the temperatures.")
    if not cold < useful < hot:
        raise scope_error(CALC_ID, "the useful temperature has to lie between cold and hot.", "Check the temperatures.")
    if v["hot_share"] <= 0.0:
        raise scope_error(CALC_ID, "no hot water in the tank.", "Give a hot share above 0.")
    deep, time = v["hot_share"] * height, v["standing_time"] * 3600.0
    loss = v["loss_coefficient"] * time / (RHO * HEAT)
    hot_end = around + (hot - around) * math.exp(-loss * (4.0 / d + 1.0 / deep))
    cold_end = around + (cold - around) * math.exp(-loss * 4.0 / d)
    carry = WATER_K + 4.0 * v["wall_thickness"] / 1000.0 * v["wall_conductivity"] / d
    sigma = 2.0 * math.sqrt(v["mixing_factor"] * carry / (RHO * HEAT) * time)
    level, full = height - deep, v["hot_share"] >= 1.0
    out = {
        "hot_end_temperature": hot_end,
        "cold_end_temperature": hot_end if full else cold_end,
        "boundary_thickness": 0.0 if full else 1.812388 * sigma * 1000.0,
    }
    if hot_end <= max(useful, cold_end):
        ctx.warn("all_cold", "No water above the useful temperature is left.")
        return {**out, "usable_volume": 0.0, "usable_heat": 0.0, "mean_temperature": hot_end, "store_efficiency": 0.0}

    def share(z: float) -> float:
        if full:
            return 1.0
        return (1.0 + math.erf((z - level) / sigma)) / 2.0 if sigma > 0.0 else float(z >= level)

    low, high = 0.0, height
    if cold_end + (hot_end - cold_end) * share(0.0) >= useful:
        high = 0.0
    elif cold_end + (hot_end - cold_end) * share(height) < useful:
        ctx.warn("all_cold", "No water above the useful temperature is left.")
        return {**out, "usable_volume": 0.0, "usable_heat": 0.0, "mean_temperature": hot_end, "store_efficiency": 0.0}
    for _ in range(100):
        middle = (low + high) / 2.0
        low, high = (middle, high) if cold_end + (hot_end - cold_end) * share(middle) < useful else (low, middle)
    depth = height - high

    def integral(z: float) -> float:
        """Integral of the share from the boundary to z."""
        if full:
            return z
        if sigma == 0.0:
            return max(z - level, 0.0)
        x = (z - level) / sigma
        return sigma / 2.0 * (x + x * math.erf(x) + math.exp(-x * x) / math.sqrt(math.pi))

    mean = cold_end + (hot_end - cold_end) * (integral(height) - integral(high)) / depth
    if not full and min(level, deep) < 0.906194 * sigma:
        ctx.warn(
            "boundary_at_end", "The boundary reaches the top or bottom of the tank: the layers hardly exist any more."
        )
    area = math.pi / 4.0 * d**2
    heat = RHO * HEAT * area * depth * (mean - cold)
    return {
        **out,
        "usable_volume": area * depth,
        "usable_heat": heat / 3.6e6,
        "mean_temperature": mean,
        "store_efficiency": heat / (RHO * HEAT * area * deep * (hot - cold)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stratified hot water tank: usable volume and heat after standing",
        version="1.0.0",
        summary=(
            "Hot water left in a tank with hot water above cold after it stands for some time: temperature of the "
            "hot layer, spread of the boundary, volume above the lowest useful temperature and its heat."
        ),
        keywords=(
            "stratified storage tank",
            "thermocline thickness",
            "usable hot water volume",
            "hot water tank standing loss",
            "thermal store stratification",
            "domestic hot water cylinder",
            "分层蓄热水箱",
            "斜温层厚度",
            "热水罐有效容积",
            "水箱温度分层",
            "蓄热罐散热",
            "生活热水储罐",
        ),
        inputs=(
            positive("diameter", "Inner diameter of the upright tank.", "mm", "D"),
            positive("height", "Height of the water.", "mm", "H"),
            fraction("hot_share", "Share of the volume that is hot at the start.", "f"),
            temperature("hot_temperature", "Temperature of the hot water at the start.", "t_h"),
            temperature("cold_temperature", "Temperature of the cold water at the start.", "t_c"),
            temperature("least_temperature", "Lowest useful temperature.", "t_u"),
            temperature("ambient_temperature", "Temperature around the tank.", "t_a"),
            Param("standing_time", "Time the tank stands.", unit="h", symbol="τ", hard_min=0.0),
            Param(
                "loss_coefficient",
                "Heat transfer coefficient of the insulated wall and top, from mechanical/H-5101.",
                unit="W/(m**2*K)",
                symbol="U",
                hard_min=0.0,
            ),
            Param(
                "wall_thickness",
                "Thickness of the metal wall, which carries heat downwards.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                default=0.0,
                default_reason="wall left out",
            ),
            Param(
                "wall_conductivity",
                "Conductivity of the wall.",
                unit="W/(m*K)",
                symbol="k_w",
                hard_min=0.0,
                default=0.0,
                default_reason="wall left out",
            ),
            positive(
                "mixing_factor",
                "Spread of the boundary by mixing over that by conduction in still water.",
                "1",
                "m",
                default=1.0,
                default_reason="still water",
            ),
        ),
        outputs=(
            Output("usable_volume", "Volume of water above the lowest useful temperature.", "m**3", "V_u"),
            Output("usable_heat", "Heat of that volume above the cold water.", "kWh", "Q_u"),
            Output("mean_temperature", "Mean temperature of that volume.", "degC", "t_m"),
            Output("hot_end_temperature", "Temperature of the hot layer after standing.", "degC", "t_h2"),
            Output("cold_end_temperature", "Temperature of the cold layer after standing.", "degC", "t_c2"),
            Output("boundary_thickness", "Height over which 80 % of the change of temperature lies.", "mm", "δ"),
            Output("store_efficiency", "Usable heat over the heat stored at the start.", "1", "η"),
        ),
        formulas=(
            "V = π·D²/4·H, H_h = f·H",
            "t_h2 = t_a + (t_h − t_a)·exp[−U·(4/D + 1/H_h)·τ/(ρ·c)]",
            "t_c2 = t_a + (t_c − t_a)·exp[−4·U·τ/(D·ρ·c)]",
            "a_e = m·(k + 4·s·k_w/D)/(ρ·c), σ = 2·(a_e·τ)^0.5",
            "t(z) = t_c2 + (t_h2 − t_c2)·[1 + erf((z − z_0)/σ)]/2, z_0 = H − H_h",
            "δ = 1.812·σ",
            "V_u = π·D²/4·(H − z_u), t(z_u) = t_u",
            "Q_u = ρ·c·V_u·(t_m − t_c), η = Q_u/[ρ·c·f·V·(t_h − t_c)]",
        ),
        assumptions=(
            "Hot water lies above cold water; the hot layer mixes itself as its top cools.",
            "Water: ρ = 990 kg/m³, c = 4180 J/(kg·K), k = 0.63 W/(m·K), as at 45 °C.",
            "The side loses heat evenly; the loss of the bottom is left out.",
        ),
        limitations=(
            ("Filling and drawing with fast jets destroys the layers: the mixing factor for this needs a measurement."),
            "No heating and no draw while the tank stands.",
            "For warm water in use keep the rules against legionella on the lowest temperature.",
        ),
        sources=(STANDING,),
        related=(
            "mechanical/H-2305",
            "mechanical/H-5113",
            "mechanical/H-5101",
            "mechanical/S-7002",
        ),
        formula=_formula,
    )
)
