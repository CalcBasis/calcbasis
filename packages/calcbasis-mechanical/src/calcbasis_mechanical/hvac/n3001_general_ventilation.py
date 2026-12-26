"""mechanical/N-3001 — general ventilation."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50019, GB_50736, missing, scope_error

CALC_ID = "mechanical/N-3001"


def _formula(v, ctx):
    flows = {}
    if v["heat"] > 0.0:
        warm, cold = v["exhaust_temperature"], v["supply_temperature"]
        if warm is None or cold is None:
            raise missing(CALC_ID, "the heat needs both temperatures.", "Give those of exhaust and supply air.")
        if warm <= cold:
            raise scope_error(CALC_ID, "the air must leave warmer than it enters.", "Check the temperatures.")
        flows["heat_flow"] = 3600.0 * v["heat"] / (1.01 * (warm - cold))
    if v["moisture"] > 0.0:
        wet, dry = v["exhaust_humidity"], v["supply_humidity"]
        if wet is None or dry is None:
            raise missing(CALC_ID, "the moisture needs both humidities.", "Give those of exhaust and supply air.")
        if wet <= dry:
            raise scope_error(CALC_ID, "the air must leave more humid than it enters.", "Check the humidities.")
        flows["moisture_flow"] = v["moisture"] / (wet - dry)
    if v["pollutants"]:
        together, alone = 0.0, 0.0
        for row in v["pollutants"]:
            if row["incoming"] >= row["allowed"]:
                raise scope_error(CALC_ID, "the air that enters is not cleaner than allowed.", "Clean it first.")
            need = row["emission"] / (row["allowed"] - row["incoming"])
            if row["adds_up"] == 1:
                together += need
            else:
                alone = max(alone, need)
        flows["pollutant_flow"] = v["density"] * max(together, alone)
    if not flows:
        raise missing(CALC_ID, "nothing has to be carried off.", "Give heat, moisture or pollutants.")
    mass = max(flows.values())
    out = {**flows, "mass_flow": mass, "volume_flow": mass / v["density"]}
    if v["volume"] is not None:
        out["air_changes"] = out["volume_flow"] / v["volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="General ventilation of a room: heat, moisture and pollutants (GB 50736)",
        version="1.0.0",
        summary=(
            "Air flow that carries off the heat, the moisture and the pollutants of a room or workshop, with the "
            "rule when the flows for several substances are added and when the largest one decides."
        ),
        keywords=(
            "general ventilation",
            "dilution ventilation",
            "ventilation for heat removal",
            "ventilation for moisture removal",
            "threshold limit dilution",
            "全面通风量",
            "余热余湿",
            "稀释通风",
            "有害物通风量",
            "多种有害物质叠加",
        ),
        inputs=(
            Param(
                "heat",
                "Heat to be carried off.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                default=0.0,
                default_reason="no surplus heat",
            ),
            Param(
                "exhaust_temperature",
                "Temperature of the air that leaves.",
                unit="degC",
                symbol="t_p",
                hard_min=-40.0,
                hard_max=150.0,
                required=False,
            ),
            Param(
                "supply_temperature",
                "Temperature of the air that enters.",
                unit="degC",
                symbol="t_j",
                hard_min=-60.0,
                hard_max=80.0,
                required=False,
            ),
            Param(
                "moisture",
                "Water vapour to be carried off.",
                unit="kg/h",
                symbol="G_w",
                hard_min=0.0,
                default=0.0,
                default_reason="no surplus moisture",
            ),
            Param(
                "exhaust_humidity",
                "Water in the air that leaves, kg per kg of dry air (12 g/kg = 0.012).",
                symbol="W_p",
                hard_min=0.0,
                hard_max=0.5,
                required=False,
            ),
            Param(
                "supply_humidity",
                "Water in the air that enters, kg per kg of dry air.",
                symbol="W_j",
                hard_min=0.0,
                hard_max=0.5,
                required=False,
            ),
            Param(
                "pollutants",
                "Substances set free in the room.",
                kind="table",
                min_rows=1,
                max_rows=20,
                required=False,
                fields=(
                    Param("emission", "Substance set free.", unit="mg/h", symbol="M_j", hard_min=0.0),
                    Param(
                        "allowed",
                        "Highest concentration allowed in the room.",
                        unit="mg/m**3",
                        symbol="c_y",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "incoming", "Concentration in the air that enters.", unit="mg/m**3", symbol="c_i", hard_min=0.0
                    ),
                    Param(
                        "adds_up",
                        "1 for vapours of solvents and irritant gases that act together, 0 for a substance that acts by itself.",
                        symbol="k_j",
                        hard_min=0.0,
                        hard_max=1.0,
                        whole=True,
                    ),
                ),
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param(
                "volume",
                "Volume of the room, for the air changes.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("mass_flow", "Air flow needed.", "kg/h", "G_n"),
            Output("volume_flow", "The same as volume.", "m**3/h", "L_n"),
            Output("heat_flow", "Air flow for the heat.", "kg/h", "G_1"),
            Output("moisture_flow", "Air flow for the moisture.", "kg/h", "G_2"),
            Output("pollutant_flow", "Air flow for the pollutants.", "kg/h", "G_3"),
            Output("air_changes", "Air changes per hour.", "1/h", "n_a"),
        ),
        formulas=(
            "G_1 = 3600·Q/[1.01·(t_p − t_j)]",
            "G_2 = G_w/(W_p − W_j)",
            "L_j = M_j/(c_y − c_i)",
            "G_3 = ρ·max(Σ L_j (k_j = 1), max L_j (k_j = 0))",
            "G_n = max(G_1, G_2, G_3)",
            "L_n = G_n/ρ, n_a = L_n/V_r",
        ),
        assumptions=(
            "The substances mix with the whole air of the room before they reach a person.",
            "Heat, moisture and pollutants leave with the same air.",
        ),
        limitations=(
            ("Catch the pollutants at their source where you can: a hood needs far less air, see mechanical/Q-6109."),
            "The sources are never even in time and place. The need can be several times larger near them.",
            "The limits come from the law of the place.",
        ),
        sources=(
            GB_50736,
            GB_50019,
        ),
        related=(
            "mechanical/N-3003",
            "mechanical/Q-6109",
            "mechanical/H-9106",
        ),
        formula=_formula,
    )
)
