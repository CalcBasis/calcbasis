"""mechanical/M-3106 — equivalent load of a rolling bearing under varying load and speed."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._bearing import BEARING_TYPE, EXPONENT, heavy_load_warning, iso_281, life_hours, positive

CALC_ID = "mechanical/M-3106"

DAMAGE = Source(
    title="Linear damage accumulation (Palmgren-Miner) applied to the bearing life equation",
    license_status="own_derivation",
    note="In step i the bearing makes N_i ∝ n_i·q_i revolutions and uses up N_i/L_i of its life with L_i = "
    "(C/P_i)^p. The constant load that uses up the same life in the same number of revolutions is P_m = "
    "(Σ P_i^p·n_i·q_i / Σ n_i·q_i)^(1/p). C cancels out.",
)


def _formula(v, ctx):
    p = EXPONENT[v["bearing_type"]]
    steps = v["steps"]
    time = sum(row["time_share"] for row in steps)
    turns = sum(row["speed"] * row["time_share"] for row in steps)
    if turns <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bearing does not turn in any step.",
            hint="At least one step needs a speed and a time share above zero.",
        )
    damage = [row["load"] ** p * row["speed"] * row["time_share"] for row in steps]
    if sum(damage) <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: no step with rotation carries a load.")
    load = (sum(damage) / turns) ** (1.0 / p)
    speed = turns / time
    out = {
        "equivalent_load": load,
        "mean_speed": speed,
        "largest_damage_share": max(damage) / sum(damage) * 100.0,
    }
    standing = [number for number, row in enumerate(steps, 1) if row["speed"] == 0.0 and row["load"] > 0.0]
    if standing:
        ctx.warn(
            "load_at_standstill",
            f"Step(s) {', '.join(map(str, standing))} load the bearing without rotation. They do not count for "
            "fatigue life; check them against the static load rating.",
        )
    rating = v["dynamic_load_rating"]
    if rating is not None:
        life = (rating / load) ** p
        out["basic_life"] = life
        out["basic_life_hours"] = life_hours(life, speed)
        heavy_load_warning(ctx, max(row["load"] for row in steps if row["speed"] * row["time_share"] > 0.0), rating)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rolling bearing: equivalent load and life under varying load and speed",
        version="1.0.0",
        summary=(
            "Constant load and mean speed that give a rolling bearing the same fatigue life as a duty cycle of "
            "steps with different loads, speeds and time shares. With the dynamic load rating it also gives the "
            "basic rating life of the duty cycle in hours."
        ),
        keywords=(
            "equivalent mean load",
            "variable load bearing",
            "duty cycle",
            "load spectrum",
            "varying speed",
            "bearing life",
            "cubic mean load",
            "ISO 281",
            "变载荷轴承",
            "当量动载荷",
            "平均当量载荷",
            "载荷谱",
            "变转速",
            "轴承寿命",
        ),
        inputs=(
            BEARING_TYPE,
            Param(
                "steps",
                "Duty cycle, one row per step.",
                kind="table",
                fields=(
                    Param(
                        "load",
                        "Dynamic equivalent load P = X·F_r + Y·F_a during the step.",
                        unit="kN",
                        symbol="P_i",
                        hard_min=0.0,
                    ),
                    Param("speed", "Speed during the step; 0 for standstill.", unit="rpm", symbol="n_i", hard_min=0.0),
                    Param(
                        "time_share",
                        "Share of the operating time; percentages, fractions or hours per cycle all work because "
                        "only the proportions count.",
                        symbol="q_i",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
            ),
            positive(
                "dynamic_load_rating",
                "Basic dynamic load rating C from the catalogue (optional; gives the life).",
                "kN",
                "C",
            ),
        ),
        outputs=(
            Output("equivalent_load", "Constant load with the same fatigue effect.", "kN", "P_m"),
            Output("mean_speed", "Mean speed over the whole time, standstill included.", "rpm", "n_m"),
            Output("basic_life_hours", "Basic rating life of the duty cycle, when C is given.", "h", "L_10h"),
            Output("basic_life", "Basic rating life in million revolutions, when C is given.", "1", "L_10"),
            Output("largest_damage_share", "Share of the most damaging step in the fatigue damage.", "percent"),
        ),
        formulas=(
            "P_m = (Σ P_i^p·n_i·q_i / Σ n_i·q_i)^(1/p)",
            "n_m = Σ n_i·q_i / Σ q_i",
            "p = 3 (ball), 10/3 (roller)",
            "L_10 = (C/P_m)^p, L_10h = 10⁶·L_10/(60·n_m)",
        ),
        assumptions=(
            "Damage adds up linearly and does not depend on the order of the steps.",
            "Each step has a constant load and speed.",
        ),
        limitations=(
            "Within a step the load ratio F_a/F_r, and with it X and Y, must be constant.",
            "A load that oscillates within one revolution or an oscillating bearing is not covered.",
        ),
        sources=(DAMAGE, iso_281("5.3.1 and 7.3.1", "Life exponents 3 and 10/3.")),
        related=("mechanical/M-3101", "mechanical/M-3107"),
        formula=_formula,
    )
)
