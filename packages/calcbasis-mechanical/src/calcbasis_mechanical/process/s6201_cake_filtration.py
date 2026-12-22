"""mechanical/S-6201 — cake filtration at constant pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HOLDICH_FILTRATION, MECHANICS, positive

CALC_ID = "mechanical/S-6201"


def _formula(v, ctx):
    if (v["filtrate_volume"] is None) == (v["filtration_time"] is None):
        raise CalcError(
            "missing_input" if v["filtrate_volume"] is None else "invalid_value",
            f"{CALC_ID}: give exactly one of filtrate_volume and filtration_time.",
            hint="With the volume you get the time, with the time the volume.",
        )
    area, mu, dp = v["filter_area"], v["viscosity"] / 1000.0, v["pressure_drop"] * 1e5
    alpha = v["cake_resistance"]
    if v["compressibility"] > 0.0:
        if v["test_pressure"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: compressibility needs test_pressure.",
                hint="Give the pressure drop at which the cake resistance was measured.",
            )
        alpha *= (v["pressure_drop"] / v["test_pressure"]) ** v["compressibility"]
    # t = k·V² + b·V
    k = mu * alpha * v["solids_per_filtrate"] / (2.0 * area**2 * dp)
    b = mu * v["medium_resistance"] / (area * dp)
    if v["filtrate_volume"] is not None:
        volume = v["filtrate_volume"]
        time = k * volume**2 + b * volume
    else:
        time = v["filtration_time"] * 60.0
        volume = 2.0 * time / (b + math.sqrt(b * b + 4.0 * k * time))
    rate = 1.0 / (2.0 * k * volume + b)
    wash = v["wash_volume"] / rate
    solids = v["solids_per_filtrate"] * volume
    return {
        "time": time / 60.0,
        "volume": volume,
        "final_rate": rate * 3600.0,
        "mean_flux": volume / area / time * 3600.0,
        "cake_solids": solids,
        "cake_load": solids / area,
        "wash_time": wash / 60.0,
        "cake_share": 2.0 * k * volume * rate,
        "resistance_used": alpha,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cake filtration at constant pressure: time or filtrate volume",
        version="1.0.0",
        summary=(
            "Time that a filter press, leaf filter or vacuum filter needs for a volume of filtrate, or the volume "
            "in a given time. From the resistances of cake and cloth, also for cakes that pack tighter under "
            "pressure, with the washing time."
        ),
        keywords=(
            "cake filtration",
            "filter press time",
            "specific cake resistance",
            "constant pressure filtration",
            "filter medium resistance",
            "filtration area",
            "cake washing time",
            "滤饼过滤",
            "恒压过滤",
            "过滤时间",
            "滤饼比阻",
            "板框压滤机",
            "过滤面积",
            "滤饼洗涤时间",
        ),
        inputs=(
            positive("filter_area", "Area of the filter cloth.", "m**2", "A"),
            positive("pressure_drop", "Pressure drop over cake and cloth.", "bar", "Δp"),
            positive("viscosity", "Dynamic viscosity of the filtrate (water at 20 °C: 1 mPa·s).", "mPa*s", "μ"),
            positive("solids_per_filtrate", "Dry cake solids per volume of filtrate.", "kg/m**3", "c"),
            positive("cake_resistance", "Specific resistance of the cake, from a test.", "m/kg", "α"),
            Param(
                "medium_resistance",
                "Resistance of the filter cloth, from the same test.",
                unit="1/m",
                symbol="R_m",
                required=False,
                default=0.0,
                default_reason="a clean cloth is small against the cake",
                hard_min=0.0,
            ),
            positive("filtrate_volume", "Filtrate wanted.", "m**3", "V_g", required=False),
            positive("filtration_time", "Time available.", "min", "t_g", required=False),
            Param(
                "compressibility",
                "Exponent of the cake resistance with pressure: 0 for a firm cake, about 0.2 for calcite, 0.6 for "
                "kaolin.",
                symbol="n",
                required=False,
                default=0.0,
                default_reason="the resistance was measured at this pressure",
                hard_min=0.0,
                hard_max=1.5,
            ),
            positive(
                "test_pressure", "Pressure drop of the test that gave the resistance.", "bar", "Δp_t", required=False
            ),
            Param(
                "wash_volume",
                "Wash liquid sent through the finished cake along the same path.",
                unit="m**3",
                symbol="V_w",
                required=False,
                default=0.0,
                default_reason="no washing",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("time", "Filtration time.", "min", "t"),
            Output("volume", "Filtrate volume.", "m**3", "V"),
            Output("final_rate", "Flow of filtrate at the end.", "m**3/h", "Q_e"),
            Output("mean_flux", "Mean flow per area.", "m/h", "q"),
            Output("cake_solids", "Dry solids in the cake.", "kg", "m_s"),
            Output("cake_load", "Dry solids per area.", "kg/m**2", "w_s"),
            Output("wash_time", "Time for the wash liquid.", "min", "t_w"),
            Output("cake_share", "Share of the cake in the resistance at the end.", "1", "x_c"),
            Output("resistance_used", "Specific cake resistance at this pressure.", "m/kg", "α_u"),
        ),
        formulas=(
            "α_u = α·(Δp/Δp_t)^n",
            "t = μ·α_u·c·V²/(2·A²·Δp) + μ·R_m·V/(A·Δp)",
            "V from the same equation if t is given",
            "Q_e = A²·Δp/[μ·(α_u·c·V + R_m·A)], q = V/(A·t)",
            "m_s = c·V, w_s = m_s/A",
            "t_w = V_w/Q_e, x_c = α_u·c·V/(α_u·c·V + R_m·A)",
        ),
        assumptions=(
            ("Constant pressure from the start, an even cake, and a slurry of constant concentration."),
            ("Wash liquid as thin as the filtrate and at the same pressure drop."),
        ),
        limitations=(
            ("The resistance must come from a test on the same slurry; it varies by powers of ten."),
            (
                "In plate and frame presses the wash liquid passes the whole cake and only half the area: count a "
                "quarter of the flow."
            ),
            ("The frames may be full before the wanted volume is reached; check the cake volume."),
        ),
        sources=(
            HOLDICH_FILTRATION,
            MECHANICS,
        ),
        related=(
            "mechanical/S-6301",
            "mechanical/S-6101",
            "mechanical/F-1306",
        ),
        formula=_formula,
    )
)
