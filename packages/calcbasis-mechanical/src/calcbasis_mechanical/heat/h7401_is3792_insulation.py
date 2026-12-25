"""mechanical/H-7401 — thermal transmittance and time constant to IS 3792."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MAX_LAYERS, coefficient, positive
from ._is3792 import PART, ZONE, is3792, limits

CALC_ID = "mechanical/H-7401"


IS_LAYERS = is3792(
    "Clause 4.1, tables 1 and 2, appendix D",
    "Read for the transmittance, the time constant, the damping and the limits; the worked examples are used as "
    "verification cases.",
)


def _formula(v, ctx):
    outer = 1.0 / v["outside_coefficient"]
    depth, seconds = outer, 0.0
    for i, row in enumerate(v["layers"], 1):
        k, c = row["conductivity"], row["conductance"]
        if (k > 0.0) == (c > 0.0):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: layer {i} needs a conductivity or a conductance.",
                hint="Give one of them.",
            )
        r = row["thickness"] / 1000.0 / k if k > 0.0 else 1.0 / c
        seconds += (depth + r / 2.0) * row["thickness"] * row["density"] * row["specific_heat"]
        depth += r
    total = depth + 1.0 / v["inside_coefficient"]
    limit = limits(v["part"], v["zone"])
    out = {
        "transmittance": 1.0 / total,
        "resistance": total,
        "time_constant": seconds / 3600.0,
        "largest_transmittance": limit["transmittance"],
        "smallest_time_constant": limit["time_constant"],
        "smallest_damping": limit["damping"],
    }
    if (v["outside_range"] is None) != (v["inside_range"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: the damping needs both ranges.", hint="Give both or none.")
    if v["outside_range"] is not None:
        out["damping"] = 100.0 * (v["outside_range"] - v["inside_range"]) / v["outside_range"]
        if out["damping"] < limit["damping"] * (1.0 - 1e-9):
            ctx.warn("damping_low", "The damping is below the limit of table 2.")
    if out["transmittance"] > limit["transmittance"] * (1.0 + 1e-9):
        ctx.warn("transmittance_high", "The transmittance is above the limit of table 2.")
    if out["time_constant"] < limit["time_constant"] * (1.0 - 1e-9):
        ctx.warn("time_constant_low", "The time constant is below the limit of table 2.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wall or roof to IS 3792: transmittance, time constant and damping",
        version="1.0.0",
        summary=(
            "Thermal transmittance and thermal time constant of a wall or roof in India to IS 3792, the thermal "
            "damping from measured temperatures, and the check against the limits for the climatic zone."
        ),
        keywords=(
            "IS 3792 thermal transmittance",
            "thermal time constant wall",
            "thermal damping percent",
            "U value wall India",
            "heat insulation non-industrial buildings",
            "Q/U ratio roof",
            "印度标准 IS 3792",
            "热时间常数",
            "热阻尼",
            "印度建筑传热系数",
            "墙体热时间常数",
        ),
        inputs=(
            PART,
            ZONE,
            Param(
                "layers",
                "Layers from the outside to the inside. Give the conductivity of a solid layer or the conductance of an air space.",
                kind="table",
                fields=(
                    Param("thickness", "Thickness of the layer.", unit="mm", symbol="L_i", hard_min=0.0),
                    Param(
                        "conductivity",
                        "Thermal conductivity of a solid layer; 0 for an air space.",
                        unit="W/(m*K)",
                        symbol="k_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="air space",
                    ),
                    Param(
                        "conductance",
                        "Conductance of an air space; 0 for a solid layer.",
                        unit="W/(m**2*K)",
                        symbol="C_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="solid layer",
                    ),
                    Param(
                        "density",
                        "Density.",
                        unit="kg/m**3",
                        symbol="ρ_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="air space",
                    ),
                    Param(
                        "specific_heat",
                        "Specific heat.",
                        unit="kJ/(kg*K)",
                        symbol="c_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="air space",
                    ),
                ),
                min_rows=1,
                max_rows=MAX_LAYERS,
            ),
            coefficient(
                "outside_coefficient",
                "Surface coefficient outside.",
                "f_o",
                default=19.86,
                default_reason="IS 3792 appendix D: wind of 8 km/h",
            ),
            coefficient(
                "inside_coefficient",
                "Surface coefficient inside.",
                "f_i",
                default=9.36,
                default_reason="IS 3792 appendix D: still air",
            ),
            positive(
                "outside_range", "Daily range of the temperature outside, for the damping.", "K", "ΔT_o", required=False
            ),
            Param(
                "inside_range",
                "Daily range of the temperature inside, for the damping.",
                unit="K",
                symbol="ΔT_i",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("transmittance", "Thermal transmittance.", "W/(m**2*K)", "U"),
            Output("resistance", "Total thermal resistance.", "m**2*K/W", "R_T"),
            Output("time_constant", "Thermal time constant.", "hour", "T"),
            Output("largest_transmittance", "Largest transmittance allowed.", "W/(m**2*K)", "U_m"),
            Output("smallest_time_constant", "Smallest time constant allowed.", "hour", "T_m"),
            Output("smallest_damping", "Smallest damping allowed.", "%", "D_m"),
            Output("damping", "Thermal damping.", "%", "D"),
        ),
        formulas=(
            "R_T = 1/f_o + Σ R_i + 1/f_i, R_i = L_i/k_i (solid), R_i = 1/C_i (air space)",
            "U = 1/R_T",
            "T = Σ_i [1/f_o + Σ_(j<i) R_j + R_i/2]·L_i·ρ_i·c_i",
            "D = 100·(ΔT_o − ΔT_i)/ΔT_o",
            "U ≤ U_m, T ≥ T_m, D ≥ D_m (table 2)",
        ),
        assumptions=("Even layers without frames or other thermal bridges.",),
        limitations=(
            "The guide is meant for houses, schools, hospitals and offices without cooling or heating.",
            (
                "The damping cannot be worked out from the layers with this guide; it comes from measured or computed "
                "temperatures. Mechanical/H-7007 gives a value from the layers by another method."
            ),
            (
                "Conductivities are in appendix C of the guide, at a mean temperature of 50 °C; those of the maker go "
                "first."
            ),
        ),
        sources=(IS_LAYERS,),
        related=(
            "mechanical/H-1001",
            "mechanical/H-7001",
            "mechanical/H-7007",
            "mechanical/H-7402",
        ),
        formula=_formula,
    )
)
