"""mechanical/U-3102 — stirred tanks in series."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import DESIGN_EQUATIONS, RATE_INTEGRAL, bisect, fraction, positive, scope_error
from ._kinetics import KINETICS, RATE_LAWS, rate_law

CALC_ID = "mechanical/U-3102"


def _formula(v, ctx):
    law, flow = rate_law(CALC_ID, v), v["flow"]
    n, size, target = v["tanks"], v["tank_volume"], v["conversion"]
    if sum(x is not None for x in (n, size, target)) != 2:
        raise CalcError(
            "missing_input" if sum(x is not None for x in (n, size, target)) < 2 else "invalid_value",
            f"{CALC_ID}: give exactly two of tanks, tank_volume and conversion.",
            hint="The third one is calculated.",
        )

    def chain(number, count):
        values = [0.0]
        for _ in range(count):
            values.append(law.tank(number, values[-1]))
        return values[1:]

    if target is not None:
        if target == 0.0:
            raise CalcError("invalid_value", f"{CALC_ID}: the conversion must be above zero.", hint="Raise it.")
        single = law.tank_number(target)
    if size is None:
        n = int(n)
        number = bisect(lambda z: chain(z, n)[-1] - target, 0.0, single) if n > 1 else single
        size = number / law.speed * flow / 60.0
        steps = chain(number, n)
    else:
        number = law.speed * 60.0 * size / flow
        if n is None:
            steps, x = [], 0.0
            while x < target * (1.0 - 1e-9):
                if len(steps) == 100:
                    raise scope_error(CALC_ID, "more than 100 tanks would be needed.", "Take larger tanks.")
                x = law.tank(number, x)
                steps.append(x)
            n = len(steps)
        else:
            steps = chain(number, int(n))
    x = steps[-1]
    out = {
        "tanks_result": n,
        "tank_volume_result": size,
        "total_volume": n * size,
        "conversion_result": x,
        "space_time_total": 60.0 * n * size / flow,
        "concentration_out": law.c0 * (1.0 - x),
    }
    for i, value in enumerate(steps[:6], 1):
        out[f"conversion_{i}"] = value
    if x < law.limit * (1.0 - 1e-12):
        out["single_tank_volume"] = flow * law.tank_number(x) / law.speed / 60.0
        out["plug_flow_volume"] = flow * law.integral(x) / law.speed / 60.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stirred tanks in series: number, size and conversion",
        version="1.0.0",
        summary=(
            "Equal continuous stirred tanks one behind the other: from two of the number of tanks, the volume of "
            "each and the final conversion the third, with the conversion behind the first tanks and the volume "
            "saved over one tank."
        ),
        keywords=(
            "CSTR in series",
            "cascade of stirred tanks",
            "number of tanks in series",
            "tank cascade conversion",
            "multistage stirred reactor",
            "多釜串联",
            "连续釜串联",
            "釜数",
            "级联反应器",
            "各釜转化率",
        ),
        inputs=(
            *KINETICS,
            positive("flow", "Volume flow of the feed.", "m**3/h", "q"),
            positive(
                "tanks",
                "Number of equal tanks. Give two of tanks, tank_volume and conversion.",
                "1",
                "N_g",
                required=False,
                whole=True,
                hard_max=100.0,
            ),
            positive("tank_volume", "Volume of each tank.", "m**3", "V_g", required=False),
            fraction("conversion", "Wanted conversion behind the last tank.", "X_g", required=False),
        ),
        outputs=(
            Output("tanks_result", "Number of tanks.", "1", "N"),
            Output("tank_volume_result", "Volume of each tank.", "m**3", "V_i"),
            Output("total_volume", "Volume of all tanks.", "m**3", "V_t"),
            Output("conversion_result", "Conversion behind the last tank.", "1", "X"),
            Output("space_time_total", "Space time in all tanks.", "min", "τ"),
            Output("conversion_1", "Conversion behind tank 1.", "1", "X_1"),
            Output("conversion_2", "Conversion behind tank 2.", "1", "X_2"),
            Output("conversion_3", "Conversion behind tank 3.", "1", "X_3"),
            Output("conversion_4", "Conversion behind tank 4.", "1", "X_4"),
            Output("conversion_5", "Conversion behind tank 5.", "1", "X_5"),
            Output("conversion_6", "Conversion behind tank 6.", "1", "X_6"),
            Output("single_tank_volume", "Volume of one tank for the same conversion.", "m**3", "V_1"),
            Output("plug_flow_volume", "Volume of a tubular reactor for the same conversion.", "m**3", "V_p"),
            Output("concentration_out", "Concentration of A at the outlet.", "mol/L", "C_A"),
        ),
        formulas=(
            *RATE_LAWS,
            "X_i − X_{i−1} = s·τ_i·g(X_i), X_0 = 0, τ_i = 60·V_i/q",
            "V_t = N·V_i, τ = N·τ_i",
            "V_1 = q·X/(60·s·g(X)), V_p = q·G(X)/(60·s), G(X) = ∫dX/g from 0 to X",
            "C_A = C_A0·(1 − X)",
        ),
        assumptions=(
            ("Every tank is perfectly mixed and has the same volume and temperature. Steady state, constant density."),
        ),
        limitations=("For orders other than 1 slightly unequal tanks need a little less volume. The gain is small.",),
        sources=(
            DESIGN_EQUATIONS,
            RATE_INTEGRAL,
        ),
        related=(
            "mechanical/U-3101",
            "mechanical/U-3201",
            "mechanical/U-4101",
        ),
        formula=_formula,
    )
)
