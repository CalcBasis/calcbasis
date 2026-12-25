"""mechanical/Q-8305 — pressure of a vacuum chamber from outgassing."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import OUTGASSING, bisect, scope_error

CALC_ID = "mechanical/Q-8305"


def _formula(v, ctx):
    rows, speed = v["surfaces"], v["pumping_speed"] / 1000.0
    leak, base = v["leak_rate"], v["pump_ultimate_pressure"]

    def released(hours):
        return [r["area"] * r["outgassing_rate"] * hours ** -r["decay_exponent"] for r in rows]

    parts = released(v["time"])
    surfaces = sum(parts)
    load = surfaces + leak
    if v["time"] < 1.0:
        ctx.warn(
            "early",
            "In the first hour the law of decay is uncertain and the gas of the volume may still be in the chamber.",
        )
    out = {
        "pressure": base + load / speed,
        "gas_load": load,
        "outgassing": surfaces,
        "largest_share": max(parts) / surfaces,
    }
    target = v["target_pressure"]
    if target is not None:
        if target <= base:
            raise scope_error(
                CALC_ID, "the wanted pressure is not above the lowest pressure of the pump.", "Choose another pump."
            )
        out["needed_pumping_speed"] = 1000.0 * load / (target - base)
        allowed = speed * (target - base) - leak  # gas flow left for the surfaces
        never = "With this pump the wanted pressure is not reached: {}."
        if allowed <= 0.0:
            ctx.warn("never", never.format("the leak alone holds the pressure above it"))
        elif sum(released(1e5)) > allowed:
            ctx.warn("never", never.format("the surfaces still give off too much after 100 000 hours"))
        elif sum(released(1e-3)) <= allowed:
            out["time_to_target"] = 1e-3
            ctx.warn("at_once", "Outgassing never sets the limit here: the time to pump the volume down decides.")
        else:
            out["time_to_target"] = 10.0 ** bisect(lambda x: allowed - sum(released(10.0**x)), -3.0, 5.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure of a vacuum chamber from outgassing",
        version="1.0.0",
        summary="Gas that the surfaces of a vacuum chamber give off after a time of pumping, the pressure that the pump then holds, the time until a wanted pressure is reached, and the pumping speed that reaches it in a given time.",
        keywords=(
            "outgassing",
            "ultimate pressure",
            "gas load vacuum chamber",
            "desorption rate",
            "材料放气",
            "放气率",
            "极限压力",
            "极限真空",
            "气体负荷",
        ),
        inputs=(
            Param(
                "surfaces",
                "Surfaces in the vacuum with their outgassing after one hour.",
                kind="table",
                fields=(
                    Param("area", "Surface in the vacuum.", unit="m**2", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "outgassing_rate",
                        "Gas released per area after one hour.",
                        unit="Pa*m**3/(s*m**2)",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("decay_exponent", "Exponent of the fall with time.", hard_min=0.0, hard_max=2.0),
                ),
                min_rows=1,
                max_rows=30,
            ),
            Param("time", "Time of pumping.", unit="hour", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "pumping_speed",
                "Pumping speed at the chamber.",
                unit="L/s",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "leak_rate",
                "Leak rate into the chamber.",
                unit="Pa*m**3/s",
                symbol="q_L",
                required=False,
                default=0.0,
                default_reason="tight chamber",
                hard_min=0.0,
            ),
            Param(
                "pump_ultimate_pressure",
                "Lowest pressure of the pump alone.",
                unit="Pa",
                symbol="p_u",
                required=False,
                default=0.0,
                default_reason="ideal pump",
                hard_min=0.0,
            ),
            Param(
                "target_pressure",
                "Pressure wanted in the chamber.",
                unit="Pa",
                symbol="p_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pressure", "Pressure in the chamber at this time.", "Pa", "p"),
            Output("gas_load", "Gas from surfaces and leaks at this time.", "Pa*m**3/s", "q"),
            Output("outgassing", "Gas from the surfaces alone.", "Pa*m**3/s", "q_s"),
            Output("largest_share", "Share of the outgassing from the worst surface.", "1", "s_max"),
            Output("needed_pumping_speed", "Pumping speed that holds the wanted pressure at this time.", "L/s", "S_z"),
            Output("time_to_target", "Time until the wanted pressure is reached with the pump on hand.", "hour", "t_z"),
        ),
        formulas=(
            "q_s = Σ A_i·j_i·(t/1 h)^(−α_i)",
            "p = p_u + (q_s + q_L)/S",
            "S_z = (q_s + q_L)/(p_z − p_u), t_z: p(t_z) = p_z",
        ),
        assumptions=(
            "The outgassing falls with a power of the time, starting from its value after one hour.",
            "The gas of the volume has been pumped away.",
            "The pumping speed does not change with pressure or gas.",
        ),
        limitations=(
            "Rates scatter by a factor of ten with cleaning, baking and storage: take them for the same treatment.",
            "Baking is not modelled; use rates measured after it.",
        ),
        sources=(OUTGASSING,),
        related=(
            "mechanical/Q-8301",
            "mechanical/Q-8303",
            "mechanical/Q-8307",
        ),
        formula=_formula,
    )
)
