"""mechanical/H-7408 — steady heat load of a room or hall."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, own, positive, scope_error, temperature

CALC_ID = "mechanical/H-7408"


ROOM = own(
    "Balance of heat of a room in steady state",
    "Derived from the balance of heat; coefficients, factors and additions are inputs. Air is a perfect gas.",
)


def _formula(v, ctx):
    inside, outside = v["indoor_temperature"], v["outdoor_temperature"]
    if inside <= outside:
        raise scope_error(CALC_ID, "it is not colder outside than inside.", "This is a heating load.")
    if not -80.0 <= outside <= 60.0:
        raise scope_error(CALC_ID, "the outdoor temperature lies outside -80 °C to 60 °C.", "Check it.")
    parts = [r["temperature_factor"] * r["transmittance"] * r["area"] for r in v["elements"]]
    wall = (1.0 + v["addition"]) * sum(parts)
    air = 101325.0 / (287.05 * (outside + 273.15)) * 1005.0 * v["air_changes"] * v["volume"] / 3600.0
    air *= 1.0 - v["heat_recovery"]
    total, rise = wall + air, inside - outside
    if total <= 0.0:
        raise scope_error(CALC_ID, "the room loses no heat.", "Give a transmittance or an air change above 0.")
    gains = v["gains"] * 1000.0
    load = max(total * rise - gains, 0.0)
    if load == 0.0:
        ctx.warn("no_heating", "The gains cover the losses: no heating is needed.")
    out = {
        "heat_load": load / 1000.0,
        "envelope_loss": wall * rise / 1000.0,
        "ventilation_loss": air * rise / 1000.0,
        "loss_coefficient": total,
        "largest_share": max(parts) / sum(parts) if sum(parts) > 0.0 else 0.0,
        "free_temperature": outside + gains / total,
    }
    if v["floor_area"] is not None:
        out["load_per_area"] = load / v["floor_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Room or hall: steady heat load by walls and air change",
        version="1.0.0",
        summary=(
            "Heating power that a room, hall or container needs on a cold day to hold its temperature: losses "
            "through walls, windows, roof and floor, by ventilation and leaks, less steady gains inside."
        ),
        keywords=(
            "building heat load",
            "heat loss of a room",
            "heating power workshop",
            "warehouse heating load",
            "ventilation heat loss",
            "envelope heat loss",
            "房间热负荷",
            "厂房采暖热负荷",
            "围护结构耗热量",
            "冷风渗透耗热量",
            "供暖功率计算",
            "车间供热",
        ),
        inputs=(
            temperature("indoor_temperature", "Temperature of the air inside.", "t_i"),
            temperature("outdoor_temperature", "Design temperature outside.", "t_e"),
            Param(
                "elements",
                "Parts of the envelope.",
                kind="table",
                fields=(
                    positive("area", "Area of the part.", "m**2", "A_i"),
                    Param(
                        "transmittance",
                        "Heat transfer coefficient, from mechanical/H-7001 or H-7201.",
                        unit="W/(m**2*K)",
                        symbol="K_i",
                        hard_min=0.0,
                    ),
                    Param(
                        "temperature_factor",
                        "Share of the full difference that the part sees: 1 to the outside, less towards the ground or cooler rooms.",
                        unit="1",
                        symbol="b_i",
                        hard_min=0.0,
                        hard_max=1.0,
                        default=1.0,
                        default_reason="part faces the outside",
                    ),
                ),
                min_rows=1,
                max_rows=40,
            ),
            positive("volume", "Volume of the air inside.", "m**3", "V"),
            Param(
                "air_changes",
                "Air from outside per hour over the volume, by ventilation and leaks.",
                unit="1/h",
                symbol="n",
                hard_min=0.0,
            ),
            fraction(
                "heat_recovery",
                "Share of the ventilation heat that is recovered.",
                "η",
                default=0.0,
                default_reason="no heat recovery",
            ),
            Param(
                "gains",
                "Steady heat set free inside.",
                unit="kW",
                symbol="Q_g",
                hard_min=0.0,
                default=0.0,
                default_reason="none counted",
            ),
            Param(
                "addition",
                "Addition for wind, height, corners and heating up, as a share of the wall losses.",
                unit="1",
                symbol="f",
                hard_min=0.0,
                hard_max=2.0,
                default=0.0,
                default_reason="none",
            ),
            positive("floor_area", "Heated floor area, for the load per area.", "m**2", "A_f", required=False),
        ),
        outputs=(
            Output("heat_load", "Heating power needed.", "kW", "Q"),
            Output("envelope_loss", "Loss through the envelope with the addition.", "kW", "Q_t"),
            Output("ventilation_loss", "Loss by the air change.", "kW", "Q_v"),
            Output("loss_coefficient", "Loss of envelope and air per degree.", "W/K", "H"),
            Output("load_per_area", "Heating power per floor area.", "W/m**2", "q_f"),
            Output("largest_share", "Share of the envelope loss of the largest part.", "1", "φ_1"),
            Output("free_temperature", "Temperature inside with the gains alone.", "degC", "t_0"),
        ),
        formulas=(
            "Q = max(Q_t + Q_v − Q_g, 0)",
            "Q_t = (1 + f)·(t_i − t_e)·Σ b_i·K_i·A_i",
            "Q_v = (1 − η)·ρ·c·n·V·(t_i − t_e)",
            "ρ = p_0/(R·T_e), c = 1005 J/(kg·K), p_0 = 101.325 kPa",
            "H = (Q_t + Q_v)/(t_i − t_e), t_0 = t_e + Q_g/H, q_f = Q/A_f",
        ),
        assumptions=(
            "Steady state: the coldest days last long enough for the walls to follow.",
            "The air change is counted as air of the outdoor density that flows in.",
        ),
        limitations=(
            (
                "For the design of heating in a building use the additions, temperatures and air changes of the code "
                "that applies; they are inputs here."
            ),
            "Sun, stored heat and the change over the day are left out: this is not a cooling load.",
            "High halls are warmer under the roof: use the temperature there for the roof.",
        ),
        sources=(ROOM,),
        related=(
            "mechanical/H-7001",
            "mechanical/H-7003",
            "mechanical/H-7102",
            "mechanical/H-7201",
        ),
        formula=_formula,
    )
)
