"""mechanical/L-5212 — snow drift beside a roof projection, National Building Code of Canada 2025, 4.1.6.7."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._nbc_canada import nbc, warn_edition
from ._nbc_snow import GENERAL, GROUND, LOAD_FORMULA, LOW_NOTE, PLACE_NOTE, PLAN, RoofSnow, length

CALC_ID = "mechanical/L-5212"


def _formula(v, ctx):
    roof = RoofSnow(v)
    h, longest = v["projection_height"], v["projection_length"]
    depth = roof.basic * roof.covered * roof.ground / roof.density
    uniform = roof.load(1.0, roof.exposure)
    warn_edition(ctx)
    out = {
        "snow_load": uniform,
        "drift_peak_load": uniform,
        "drift_factor": 1.0,
        "drift_length": 0.0,
        "drift_line_load": 0.0,
        "basic_factor": roof.basic,
        "drift_wind_factor": roof.wind,
        "snow_density": roof.density,
    }
    if longest < 3.0:
        ctx.warn("no_drift", "The projection is shorter than 3 m: the drift beside it need not be considered.")
        peak = 1.0
    else:
        by_height = 0.67 * h / depth
        by_length = roof.wind * longest / (7.5 * depth) + 1.0
        peak = min(by_height, by_length)
        out |= {"factor_by_height": by_height, "factor_by_length": by_length}
        if peak <= 1.0:
            ctx.warn("no_drift", "The accumulation factor at the projection is not above 1.0.")
    if peak > 1.0:
        reach = min(3.35 * h, 2.0 / 3.0 * longest)
        level = roof.load(1.0, roof.covered)
        top = roof.load(peak, roof.covered)
        out |= {
            "drift_peak_load": top,
            "drift_factor": peak,
            "drift_length": reach,
            "drift_line_load": 0.5 * (top - level) * reach,
        }
    x = v["distance"]
    if x is not None:
        reach = out["drift_length"]
        out["load_at_distance"] = (
            roof.load(peak - (peak - 1.0) * x / reach, roof.covered) if peak > 1.0 and x <= reach else uniform
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Snow drift at a roof projection (NBC Canada 2025)",
        version="1.0.0",
        summary="Snow drift beside a penthouse, chimney or piece of equipment on a roof in Canada: peak load, drift length and extra load per metre to the National Building Code 2025.",
        keywords=(
            "NBCC 2025 snow drift roof projection",
            "snow drift penthouse Canada",
            "rooftop unit snow drift",
            "areas adjacent to roof projections",
            "加拿大屋顶设备积雪",
            "屋面突出物积雪 加拿大",
        ),
        inputs=(
            *GROUND,
            *PLAN,
            length("projection_height", "Height of the projection above the roof.", "h"),
            length("projection_length", "Longest horizontal dimension of the projection.", "l_0"),
            length(
                "distance",
                "Distance from the projection of a point where the load is wanted.",
                "x",
                required=False,
            ),
            *GENERAL,
        ),
        outputs=(
            Output("drift_peak_load", "Load at the face of the projection.", "kPa", "S_0"),
            Output("drift_length", "Length of the drift from the projection.", "m", "x_d"),
            Output("snow_load", "Uniform load of the roof away from the drift.", "kPa", "S"),
            Output("drift_line_load", "Drift above the level load, per metre of face.", "kN/m", "Q_d"),
            Output("load_at_distance", "Load at the given distance.", "kPa", "S_x"),
            Output("drift_factor", "Peak accumulation factor.", "1", "C_a0"),
            Output("factor_by_height", "Accumulation factor limited by the height of the projection.", "1", "C_h"),
            Output("factor_by_length", "Accumulation factor limited by the length of the projection.", "1", "C_l"),
            Output("basic_factor", "Basic roof snow load factor.", "1", "C_b"),
            Output("drift_wind_factor", "Winter wind factor.", "1", "F_ws", True),
            Output("snow_density", "Specific weight of the snow.", "kN/m^3", "γ", True),
        ),
        formulas=(
            "C_a0 = min(0.67 γ h/(C_b C_w S_s), F_ws γ l_0/(7.5 C_b C_w S_s) + 1)",
            "x_d = min(3.35 h, 2/3 l_0)",
            "C_a = C_a0 − (C_a0 − 1) x/x_d",
            LOAD_FORMULA,
            "F_ws = 0.019 (−T_ws)^0.45 V_ws^1.6 + 0.45, γ = min(4.0, 0.43 S_s + 2.2)",
        ),
        assumptions=(
            "C_w is at least 1.0 in the drift, and C_s = 1.0 as for other increased loads.",
            "Around an outside corner the drift is extended radially with the radius x_d (4.1.6.8).",
        ),
        limitations=(
            "For large projections the code also permits the drift rules of a higher roof: mechanical/L-5207.",
            LOW_NOTE,
            PLACE_NOTE,
        ),
        sources=(
            nbc("4.1.6.2, 4.1.6.5.(1) and (3), 4.1.6.7, 4.1.6.8, 4.1.6.13", "Drifts at roof projections and corners."),
        ),
        related=("mechanical/L-5207", "mechanical/L-5211", "mechanical/L-5216"),
        formula=_formula,
    )
)
