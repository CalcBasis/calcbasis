"""mechanical/H-7001 — thermal resistance and transmittance of a wall or roof to GB 50176."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, gb50176, layer_table, scope_error

CALC_ID = "mechanical/H-7001"


GB_BASIC = gb50176(
    "Clauses 3.4.1, 3.4.2, 3.4.4 and 3.4.5, table B.4.1",
    "Read for the resistances, the coefficient K and the surface resistances. The thickness for a required K follows "
    "by solving for it.",
)


def _formula(v, ctx):
    rows = v["layers"]
    each = [r["thickness"] / 1000.0 / (r["correction"] * r["conductivity"]) for r in rows]
    solid = sum(each) + v["air_layer_resistance"]
    films = v["inner_film"] + v["outer_film"]
    out = {
        "layer_resistance": solid,
        "total_resistance": films + solid,
        "transmittance": 1.0 / (films + solid),
        "largest_layer": max(range(len(each)), key=each.__getitem__) + 1,
    }
    chosen = v["insulation_layer"]
    if v["required_transmittance"] is None:
        if chosen is not None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: insulation_layer is given without required_transmittance.",
                hint="Give the K to reach.",
            )
        return out
    needed = 1.0 / v["required_transmittance"] - films
    out["required_resistance"] = max(needed, 0.0)
    if chosen is not None:
        if chosen > len(rows):
            raise scope_error(CALC_ID, f"there are only {len(rows)} layers.", "Count from the inside, from 1.")
        row = rows[int(chosen) - 1]
        extra = (needed - solid) * row["correction"] * row["conductivity"]
        out["required_thickness"] = max(row["thickness"] + 1000.0 * extra, 0.0)
    if out["transmittance"] > v["required_transmittance"] * (1.0 + 1e-9):
        ctx.warn("not_met", "The heat transfer coefficient exceeds the required one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wall or roof: thermal resistance and heat transfer coefficient K (GB 50176)",
        version="1.0.0",
        summary=(
            "Thermal resistance R, total resistance R_0 and heat transfer coefficient K of a wall or roof of even "
            "layers, and the thickness one of the layers needs for a required K."
        ),
        keywords=(
            "GB 50176",
            "wall U-value China",
            "heat transfer coefficient K wall",
            "roof thermal resistance",
            "insulation thickness for K value",
            "墙体传热系数",
            "屋面热阻",
            "围护结构传热系数",
            "保温层厚度计算",
            "民用建筑热工",
        ),
        inputs=(
            layer_table(
                "Solid layers from the inside to the outside.",
                Param(
                    "correction",
                    "Factor on the conductivity for moisture, joints and compression, table B.2.",
                    unit="1",
                    symbol="a_i",
                    hard_min=1.0,
                    default=1.0,
                    default_reason="conductivity already corrected",
                ),
            ),
            Param(
                "inner_film",
                "Resistance of the inner surface R_i, table B.4.1-1.",
                unit="m**2*K/W",
                symbol="R_i",
                required=False,
                default=0.11,
                default_reason="GB 50176-2016 table B.4.1-1: walls, floors and flat ceilings",
                hard_min=0.0,
            ),
            Param(
                "outer_film",
                "Resistance of the outer surface R_e, table B.4.1-2.",
                unit="m**2*K/W",
                symbol="R_e",
                required=False,
                default=0.04,
                default_reason="GB 50176-2016 table B.4.1-2: outer walls and roofs in winter",
                hard_min=0.0,
            ),
            Param(
                "air_layer_resistance",
                "Resistance of closed air layers, table B.3.",
                unit="m**2*K/W",
                symbol="R_a",
                required=False,
                default=0.0,
                default_reason="no air layer",
                hard_min=0.0,
            ),
            coefficient("required_transmittance", "Heat transfer coefficient K required.", "K_q", required=False),
            Param(
                "insulation_layer",
                "Number of the layer whose thickness is to be found for the required K.",
                unit="1",
                symbol="i_s",
                required=False,
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("layer_resistance", "Resistance R of the layers.", "m**2*K/W", "R"),
            Output("total_resistance", "Total resistance R_0 with both surfaces.", "m**2*K/W", "R_0"),
            Output("transmittance", "Heat transfer coefficient K.", "W/(m**2*K)", "K"),
            Output("required_resistance", "Resistance R that the required K asks for.", "m**2*K/W", "R_q"),
            Output(
                "required_thickness",
                "Thickness of the chosen layer for the required K, 0 when it is not needed.",
                "mm",
                "d_q",
            ),
            Output("largest_layer", "Number of the layer with the greatest resistance.", "1", "i_m"),
        ),
        formulas=(
            "R = Σ d_i/(a_i·k_i) + R_a (3.4.1, 3.4.2)",
            "R_0 = R_i + R + R_e (3.4.4), K = 1/R_0 (3.4.5)",
            "R_q = 1/K_q − R_i − R_e",
            "d_q = d_s + (R_q − R)·a_s·k_s ≥ 0 for the layer s = i_s",
        ),
        assumptions=("Even layers and heat flow at right angles to them.",),
        limitations=(
            "Bridges are added with mechanical/H-7003, layers of several materials with mechanical/H-7002.",
            ("The required K comes from the energy code of the climate zone, which is not part of this calculation."),
            "Conductivities and their correction factors are in annex B of the code and must be given.",
        ),
        sources=(GB_BASIC,),
        related=(
            "mechanical/H-7002",
            "mechanical/H-7003",
            "mechanical/H-7005",
            "mechanical/H-7101",
            "mechanical/H-1001",
        ),
        formula=_formula,
    )
)
