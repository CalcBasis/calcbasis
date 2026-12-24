"""mechanical/C-4604 — Temperature in a chimney foundation heated by flue gas (GB 50051)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50051, positive

CALC_ID = "mechanical/C-4604"
SCOPE = "Follows GB 50051-2013, 5.6.4 to 5.6.8 and 12.4.12 to 12.4.14, with steady heat flow."


def gas_side(gas: float) -> float:
    """Heat transfer from the gas to the lining in W/(m2 K), table 5.6.7-1."""
    return 33.0 if gas <= 100.0 else 38.0 if gas <= 300.0 else 58.0


def _formula(v, ctx):
    gas, wall = v["gas_temperature"], v["part"] == "ring_wall"
    if gas < 50.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the table for the gas side starts at 50 degC.",
            hint="Cooler gas does not heat the foundation much.",
        )
    if wall and v["inner_diameter"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the ring wall needs inner_diameter.",
            hint="Diameter of the inner face of the lining.",
        )
    summer = v["check"] == "highest"
    rows = v["layers"]
    if v["concrete_layer"] != round(v["concrete_layer"]):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: concrete_layer must be a whole number.",
            hint="Count the layers from the gas side.",
        )
    if v["concrete_layer"] > len(rows):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: concrete_layer is larger than the number of layers.",
            hint="Count the layers from the gas side.",
        )
    result = {}
    if wall:
        if v["wall_depth"] is None or v["soil_conductivity"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the ring wall needs wall_depth and soil_conductivity.",
                hint="The soil next to the wall is the last layer.",
            )
        outer = v["inner_diameter"] + 2.0 * sum(r["thickness"] for r in rows)
        soil = 0.505 * v["wall_depth"] - 0.325 + 0.05 * v["wall_depth"] * outer
        if soil <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the wall is too shallow for the formula of the soil layer.",
                hint="The rule of GB 50051 gives no soil layer here.",
            )
        far = v["air_temperature"]
        if far is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the ring wall needs air_temperature.",
                hint="Summer value for the highest temperature, winter value for the difference.",
            )
    else:
        if v["soil_conductivity"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the slab needs soil_conductivity.",
                hint="Conductivity of the soil below the slab.",
            )
        soil = 0.3 if summer else 0.2
        far = 15.0 if summer else 10.0
    if far >= gas:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the gas must be hotter than the outside.", hint="Check the two temperatures."
        )
    stack = [(r["thickness"], r["conductivity"], r["conductivity_slope"]) for r in rows] + [
        (soil, v["soil_conductivity"], 0.0)
    ]
    faces = [gas] * (len(stack) + 1)
    inside, outside = gas_side(gas), 12.0 if summer else 23.0
    for _ in range(200):
        parts, size = [], v["inner_diameter"] if wall else 0.0
        parts.append(1.0 / (inside * size) if wall else 1.0 / inside)
        for n, (thick, base, slope) in enumerate(stack):
            conduct = base + slope * (faces[n] + faces[n + 1]) / 2.0
            parts.append(math.log((size + 2.0 * thick) / size) / (2.0 * conduct) if wall else thick / conduct)
            size += 2.0 * thick
        whole = sum(parts) + (1.0 / (outside * size) if wall else 0.0)
        new, used = [], 0.0
        for part in parts:
            used += part
            new.append(gas - (gas - far) * used / whole)
        done = max(abs(a - b) for a, b in zip(new, faces, strict=True)) < 1e-10
        faces = new
        if done:
            break
    spot = int(v["concrete_layer"])
    hot, cold = faces[spot - 1], faces[spot]
    result |= {
        "concrete_hot_face": hot,
        "concrete_cold_face": cold,
        "temperature_difference": hot - cold,
        "lining_face": faces[0],
        "soil_layer": soil,
    }
    if summer:
        use = 100.0 * hot / v["temperature_limit"]
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "concrete_too_hot",
                f"The concrete reaches {hot:.4g} degC, above the limit of {v['temperature_limit']:.4g} degC.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Temperature in a chimney foundation heated by flue gas (GB 50051)",
        version="1.0.0",
        summary="Temperatures from the hot gas through the lining, the insulation, the concrete and the soil next to it, for the ring wall or the base slab of a chimney foundation, and the check against the limit of the concrete.",
        keywords=(
            "烟囱下面的混凝土 多热",
            "how hot is the concrete below a chimney",
            "chimney foundation",
            "flue gas",
            "temperature",
            "heat transfer",
            "insulation",
            "ring wall",
            "base slab",
            "hot foundation",
            "烟囱基础",
            "烟气温度",
            "受热温度",
            "隔热层",
            "内衬",
            "环壁",
            "底板",
            "地下烟道",
            "GB 50051",
        ),
        inputs=(
            Param(
                "part",
                "ring_wall for the round wall with soil outside, slab for the base slab under the gas.",
                kind="choice",
                choices=("ring_wall", "slab"),
            ),
            Param(
                "check",
                "highest for the highest temperature of the concrete, difference for the largest temperature difference.",
                kind="choice",
                choices=("highest", "difference"),
                default="highest",
                default_reason="the limit of the material comes first",
            ),
            positive("gas_temperature", "Highest temperature of the flue gas.", "degC", "T_g"),
            Param(
                "air_temperature",
                "Outside air temperature for the ring wall: summer value for highest, winter value for difference.",
                unit="degC",
                symbol="T_a",
                required=False,
            ),
            positive("inner_diameter", "Inner diameter of the lining, for the ring wall.", "m", "d_0", False),
            positive(
                "wall_depth", "Depth of the calculated section below the ground, for the ring wall.", "m", "H_w", False
            ),
            Param(
                "layers",
                "Layers from the gas side to the concrete, without the soil.",
                kind="table",
                min_rows=1,
                max_rows=10,
                fields=(
                    Param("thickness", "Thickness.", unit="m", symbol="t_i", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "conductivity",
                        "Thermal conductivity at 0 degC.",
                        unit="W/(m*K)",
                        symbol="λ_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "conductivity_slope",
                        "Growth of the conductivity per degree. 0.0005 for reinforced concrete, 0.0006 for clay brick. Use 0 when it is constant.",
                        unit="W/(m*K**2)",
                        symbol="b_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "concrete_layer",
                "Number of the concrete layer, counted from the gas side.",
                unit="1",
                symbol="n_c",
                hard_min=1.0,
                hard_max=10.0,
            ),
            positive(
                "soil_conductivity",
                "Thermal conductivity of the soil. The code gives 0.58 to 1.45 for clay and 0.35 to 1.28 for sand. A low value is on the safe side for the highest temperature.",
                "W/(m*K)",
                "λ_s",
                False,
            ),
            positive(
                "temperature_limit",
                "Highest temperature allowed for the concrete.",
                "degC",
                "T_lim",
                default=150.0,
                default_reason="limit of GB 50051, 3.3.1, for concrete of the foundation",
            ),
        ),
        outputs=(
            Output("concrete_hot_face", "Temperature of the concrete on the gas side.", "degC", "T_h"),
            Output("concrete_cold_face", "Temperature of the concrete on the soil side.", "degC", "T_c"),
            Output("temperature_difference", "Temperature difference through the concrete.", "delta_degC", "ΔT"),
            Output("lining_face", "Temperature of the inner face of the lining.", "degC", "T_0"),
            Output("soil_layer", "Thickness of the soil layer in the calculation.", "m", "H_s"),
            Output("utilization", "Hot face over the limit.", "percent", "η"),
        ),
        formulas=(
            "T_j = T_g − (T_g − T_a)/R_tot·(R_in + Σ R_i)",
            "R_i = ln(d_i/d_{i−1})/(2·λ_i) (ring wall)",
            "R_i = t_i/λ_i (slab)",
            "H_s = 0.505·H_w − 0.325 + 0.05·D·H_w (soil next to the ring wall)",
            "λ_i = λ_0i + b_i·T_mi",
        ),
        assumptions=(
            "The heat flow is steady and the gas has its highest temperature all the time.",
            "The slab has 0.3 m of soil and 15 degC below for the highest temperature, 0.2 m and 10 degC for the difference.",
            "The gas side gives 33, 38 or 58 W/(m²·K) by the gas temperature, the outside 12 in summer and 23 in winter.",
        ),
        limitations=(
            SCOPE,
            "The readable text prints the second gas range as 101 to 1300 degC. It is read as 101 to 300 degC, because the next range starts above 300 degC.",
            "Where the stresses from heat are not calculated, 12.4.14 asks for 15 % more reinforcement in the slab.",
            "The limits of the lining and the insulation must be checked with their own data.",
        ),
        sources=(
            gb50051("5.6.4 to 5.6.8", "Temperatures through the layers and heat transfer at the faces."),
            gb50051("12.4.12 to 12.4.14", "Soil layer at the ring wall and below the slab."),
            gb50051("3.3.1", "Highest temperature of the concrete."),
        ),
        related=(
            "mechanical/C-4601",
            "mechanical/C-4602",
            "mechanical/C-4603",
        ),
        formula=_formula,
    )
)
