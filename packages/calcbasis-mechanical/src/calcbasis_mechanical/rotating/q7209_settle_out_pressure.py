"""mechanical/Q-7209 — settle-out pressure of a compressor loop."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IDEAL_GAS, KELVIN, MIXING, R_GAS

CALC_ID = "mechanical/Q-7209"


def _formula(v, ctx):
    amounts = [
        (
            p["pressure"] * p["volume"] / (p["compressibility"] * R_GAS * (p["temperature"] + KELVIN)),
            p["temperature"] + KELVIN,
        )
        for p in v["volumes"]
    ]
    amount = sum(n for n, _ in amounts)
    volume = sum(p["volume"] for p in v["volumes"])
    kelvin = sum(n * t for n, t in amounts) / amount
    settled = v["settled_compressibility"] * R_GAS * kelvin * amount / volume
    out = {
        "settle_pressure": settled,
        "settle_temperature": kelvin - KELVIN,
        "total_volume": volume,
        "amount": amount,
    }
    highest = settled
    if v["ambient_temperature"] is not None:
        out["standing_pressure"] = settled * (v["ambient_temperature"] + KELVIN) / kelvin
        highest = max(highest, out["standing_pressure"])
    if v["molar_mass"] is not None:
        out["gas_mass"] = v["molar_mass"] * amount
    if v["suction_design_pressure"] is not None:
        out["design_share"] = highest / v["suction_design_pressure"]
        if out["design_share"] > 1.0 + 1e-9:
            ctx.warn(
                "above_design", "The loop settles above the design pressure of the suction side: gas would be vented."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Settle-out pressure of a compressor loop",
        version="1.0.0",
        summary="Pressure and temperature when a compressor stops and the volumes on its suction and discharge side equalize, before and after cooling to the surroundings, with the mass of gas inside.",
        keywords=(
            "settle-out pressure",
            "compressor shutdown pressure",
            "equalization pressure",
            "suction side design pressure",
            "blocked-in compressor",
            "停机平衡压力",
            "压缩机停机",
            "均压",
            "吸入侧设计压力",
            "封存气体",
        ),
        inputs=(
            Param(
                "volumes",
                "Volumes between the shut valves, in operation: vessels, coolers and pipes.",
                kind="table",
                fields=(
                    Param("volume", "Volume of the part.", unit="m**3", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "pressure", "Absolute pressure in operation.", unit="kPa", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param(
                        "temperature",
                        "Temperature in operation.",
                        unit="degC",
                        hard_min=-273.15,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "compressibility",
                        "Compressibility factor there.",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=3.0,
                    ),
                ),
                min_rows=2,
                max_rows=50,
            ),
            Param(
                "molar_mass",
                "Molar mass of the gas, for its mass.",
                unit="g/mol",
                symbol="M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "settled_compressibility",
                "Compressibility factor after the equalization.",
                symbol="Z_s",
                required=False,
                default=1.0,
                default_reason="ideal gas",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "ambient_temperature",
                "Temperature of the gas after standing.",
                unit="degC",
                symbol="t_a",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_design_pressure",
                "Absolute design pressure of the suction side or set pressure of its relief valve.",
                unit="kPa",
                symbol="p_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("settle_pressure", "Pressure right after the equalization.", "kPa", "p_s"),
            Output("settle_temperature", "Mixing temperature.", "degC", "t_s"),
            Output("standing_pressure", "Pressure at the ambient temperature.", "kPa", "p_a"),
            Output("total_volume", "Volume of all parts.", "m**3", "V"),
            Output("amount", "Amount of gas.", "kmol", "n"),
            Output("gas_mass", "Mass of gas.", "kg", "m"),
            Output("design_share", "Highest of the two pressures over the design pressure.", "1", "r_d"),
        ),
        formulas=(
            "n_i = p_i·V_i/(Z_i·R·T_i)",
            "T_s = Σ(n_i·T_i)/Σn_i",
            "p_s = Z_s·R·T_s·Σn_i/ΣV_i",
            "p_a = p_s·T_a/T_s, m = M·Σn_i, r_d = max(p_s; p_a)/p_d",
        ),
        assumptions=(
            "All valves to the outside are shut and the parts are connected through the machine or its recycle valve.",
            "Specific heats are equal in all parts, and the walls give no heat during the equalization.",
        ),
        limitations=(
            "Gas that leaks past the shut valves raises the pressure with time.",
            "Liquid in separators can evaporate and adds gas.",
            "The walls of hot coolers and pipes warm the gas; take the higher of the two results.",
        ),
        sources=(
            MIXING,
            IDEAL_GAS,
        ),
        related=(
            "mechanical/P-419",
            "mechanical/Q-7001",
            "mechanical/P-404",
        ),
        formula=_formula,
    )
)
