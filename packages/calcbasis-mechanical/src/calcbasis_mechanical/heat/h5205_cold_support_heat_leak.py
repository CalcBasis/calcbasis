"""mechanical/H-5205 — heat leak through supports of cold equipment."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import FOURIER, dew_point, fraction, positive, saturation_pressure, scope_error, temperature
from ._insulation import AMBIENT

CALC_ID = "mechanical/H-5205"


def _formula(v, ctx):
    equipment, air = v["equipment_temperature"], v["ambient_temperature"]
    parts = [
        row["length"] / 1000.0 / (row["section_conductivity"] * row["section_area"] * 1e-4) for row in v["sections"]
    ]
    if equipment == air:
        raise scope_error(CALC_ID, "equipment and air have the same temperature.", "Check the temperatures.")
    end = 1.0 / v["end_conductance"] if v["end_conductance"] is not None else 0.0
    total = sum(parts) + end
    flow = (air - equipment) / total
    out, t = {}, equipment
    for i, r in enumerate(parts, 1):
        t += flow * r
        out[f"temperature_{i}"] = t
    out["heat_flow"] = flow
    out["total_heat_flow"] = v["count"] * flow
    out["conductance"] = v["count"] / total
    out["end_temperature"] = t
    main = max(range(len(parts)), key=parts.__getitem__)
    out["main_section"], out["main_share"] = main + 1, parts[main] / total
    if v["relative_humidity"]:
        out["dew_point"] = dew_point(CALC_ID, v["relative_humidity"] * saturation_pressure(CALC_ID, air))
        if t < out["dew_point"]:
            ctx.warn("condensation", "The outer end is colder than the dew point: water condenses on it.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat leak and condensation at supports of cold equipment",
        version="1.0.0",
        summary=(
            "Heat that flows through the legs, saddles and insulated blocks of cold or hot equipment, the "
            "temperature at each joint, and whether the outer end stays above the dew point: hardwood and dense "
            "polyurethane blocks, steel legs, cryogenic saddles."
        ),
        keywords=(
            "cold support heat leak",
            "pipe shoe insulation block heat gain",
            "vessel leg condensation",
            "cryogenic saddle heat leak",
            "wood block cold support",
            "保冷支座漏热",
            "硬木垫块传热",
            "冷设备支腿结露",
            "高密度聚氨酯管托",
            "低温支座",
        ),
        inputs=(
            Param(
                "sections",
                "Parts of one support from the equipment outwards.",
                kind="table",
                fields=(
                    positive("length", "Length along the heat flow.", "mm", "l_i"),
                    positive("section_area", "Cross-section.", "cm**2", "A_i"),
                    positive("section_conductivity", "Thermal conductivity.", "W/(m*K)", "k_i"),
                ),
                min_rows=1,
                max_rows=6,
            ),
            temperature("equipment_temperature", "Temperature of the equipment.", "t_w"),
            AMBIENT,
            positive(
                "end_conductance",
                "Heat flow per kelvin from the outer end to air and foundation; left out, the end has the temperature of the air.",
                "W/K",
                "G_e",
                required=False,
            ),
            fraction(
                "relative_humidity", "Relative humidity of the air, for the check of condensation.", "φ", required=False
            ),
            Param(
                "count",
                "Number of supports.",
                unit="1",
                symbol="n",
                hard_min=1.0,
                whole=True,
                default=1.0,
                default_reason="one support",
            ),
        ),
        outputs=(
            Output(
                "heat_flow", "Heat flow into the equipment through one support; negative when it is hot.", "W", "Q_1"
            ),
            Output("total_heat_flow", "Heat flow through all supports.", "W", "Q"),
            Output("conductance", "Heat flow per kelvin of all supports, for mechanical/H-5101.", "W/K", "G"),
            Output("end_temperature", "Temperature of the outer end.", "degC", "t_e"),
            Output("dew_point", "Dew point of the air.", "degC", "t_d"),
            Output("main_section", "Part with the largest resistance.", "1", "i_m"),
            Output("main_share", "Its share of the resistance.", "1", "x_m"),
            *(
                Output(f"temperature_{i}", f"Temperature at the outer end of part {i}.", "degC", f"t_{i}")
                for i in range(1, 7)
            ),
        ),
        formulas=(
            "R_i = l_i/(k_i·A_i), R = Σ R_i + 1/G_e",
            "Q_1 = (t_a − t_w)/R, Q = n·Q_1, G = n/R",
            "t_i = t_w + Q_1·Σ R_j (j ≤ i), t_e = t_n",
        ),
        assumptions=(
            "Heat flows straight through each part; the sides are insulated.",
            "Joints have no resistance of their own.",
        ),
        limitations=(
            "A bare leg takes up heat along its length like a fin: see mechanical/H-1303.",
            "Bolts through a block run beside it: add their conductance or give the block a mean conductivity.",
            "Strength and creep of the block are not checked.",
        ),
        sources=(FOURIER,),
        related=(
            "mechanical/H-5101",
            "mechanical/H-1006",
            "mechanical/H-1303",
            "mechanical/P-814",
        ),
        formula=_formula,
    )
)
