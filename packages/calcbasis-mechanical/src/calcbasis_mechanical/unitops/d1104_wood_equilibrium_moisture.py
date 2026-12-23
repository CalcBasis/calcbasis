"""mechanical/D-1104 — moisture that wood takes on in air."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import WOOD_MOISTURE, bisect, scope_error, share

CALC_ID = "mechanical/D-1104"


def moisture(t: float, h: float) -> float:
    """Moisture in % of the dry mass at t in °C and relative humidity h."""
    w = 349.0 + 1.29 * t + 0.0135 * t**2
    k = 0.805 + 0.000736 * t - 0.00000273 * t**2
    k1 = 6.27 - 0.00938 * t - 0.000303 * t**2
    k2 = 1.91 + 0.0407 * t - 0.000293 * t**2
    kh = k * h
    second = k1 * k2 * kh**2
    return 1800.0 / w * (kh / (1.0 - kh) + (k1 * kh + 2.0 * second) / (1.0 + k1 * kh + second))


def _formula(v, ctx):
    t, h = v["air_temperature"], v["relative_humidity"]
    out = {"equilibrium_moisture": moisture(t, h) / 100.0}
    out["water_share"] = out["equilibrium_moisture"] / (1.0 + out["equilibrium_moisture"])
    if h > 0.95:
        ctx.warn("wet_air", "Above 95 % relative humidity wood takes up much more water than the relation gives.")
    wanted = v["wanted_moisture"]
    if wanted is not None:
        if wanted > moisture(t, 1.0) / 100.0:
            raise scope_error(
                CALC_ID,
                f"even saturated air of {t:.4g} °C gives less than a moisture of {wanted:.4g}.",
                "The relation ends near the fibre saturation; give a smaller moisture.",
            )
        out["needed_humidity"] = bisect(lambda x: moisture(t, x) / 100.0 - wanted, 0.0, 1.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equilibrium moisture content of wood",
        version="1.0.0",
        summary=(
            "Moisture that wood reaches in air of a given temperature and relative humidity, and the relative "
            "humidity that holds it at a wanted moisture."
        ),
        keywords=(
            "wood moisture content",
            "EMC",
            "timber drying",
            "lumber kiln schedule",
            "relative humidity for wood storage",
            "木材平衡含水率",
            "木材含水率",
            "木材干燥",
            "空气湿度",
        ),
        inputs=(
            Param(
                "air_temperature",
                "Temperature of the air and the wood.",
                unit="degC",
                symbol="t",
                hard_min=0.0,
                hard_max=115.0,
            ),
            share("relative_humidity", "Relative humidity of the air.", "φ"),
            share(
                "wanted_moisture",
                "Moisture wanted, kg of water per kg of dry wood, to find the humidity that holds it.",
                "X_w",
                required=False,
            ),
        ),
        outputs=(
            Output(
                "equilibrium_moisture", "Moisture in balance with the air, kg of water per kg of dry wood.", "1", "X_e"
            ),
            Output("water_share", "Water over the mass of the moist wood.", "1", "x_e"),
            Output("needed_humidity", "Relative humidity that holds the wanted moisture.", "1", "φ_w"),
        ),
        formulas=(
            "A = 349 + 1.29·t + 0.0135·t², K = 0.805 + 0.000736·t − 0.00000273·t²",
            "K_1 = 6.27 − 0.00938·t − 0.000303·t², K_2 = 1.91 + 0.0407·t − 0.000293·t²",
            "X_e = (18/A)·{K·φ/(1 − K·φ) + [K_1·K·φ + 2·K_1·K_2·(K·φ)²]/[1 + K_1·K·φ + K_1·K_2·(K·φ)²]}",
            "X_e(t, φ_w) = X_w",
            "x_e = X_e/(1 + X_e)",
        ),
        assumptions=(
            ("Solid wood, mean of many species, that has come to balance."),
            ("The relation follows a sorption theory with constants fitted to measured values."),
        ),
        limitations=(
            (
                "Wood that dries stays somewhat moister than wood that takes up water. Extractives, heat treated "
                "wood and boards with glue give other values."
            ),
            ("Thick wood needs weeks or months to reach the balance."),
        ),
        sources=(WOOD_MOISTURE,),
        related=(
            "mechanical/D-1101",
            "mechanical/D-1105",
            "mechanical/D-4006",
            "mechanical/D-1001",
        ),
        formula=_formula,
    )
)
