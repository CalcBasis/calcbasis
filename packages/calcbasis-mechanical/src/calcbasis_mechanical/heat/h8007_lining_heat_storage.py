"""mechanical/H-8007 — heat stored in a furnace lining."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, positive, scope_error, temperature
from ._furnace import AHTT_WALL, HEIGHT, HOT, LAYERS, MAX_LAYERS, OUTSIDE, WALL, Outside, solve_wall

CALC_ID = "mechanical/H-8007"


def _formula(v, ctx):
    rows, hot, area = v["layers"], v["hot_face"], v["area"]
    outside = Outside(CALC_ID, v, height=v["height"])
    start = v["start_temperature"] if v["start_temperature"] is not None else outside.ambient
    flux, behind = solve_wall(CALC_ID, rows, hot, [r["thickness"] / 1000.0 for r in rows], outside)
    faces = [hot, *behind]
    stored, capacity = [], 0.0
    for row, a, b in zip(rows, faces[:-1], faces[1:], strict=True):
        k, s = row["conductivity"], row["conductivity_slope"]
        moment = k * (a + b) / 2.0 + s * (a * a + a * b + b * b) / 3.0
        mean = moment / (k + s * (a + b) / 2.0)
        heat = row["density"] * row["specific_heat"] * row["thickness"] / 1000.0
        capacity += heat
        stored.append(heat * (mean - start))
    total = sum(stored)
    if total <= 0.0:
        raise scope_error(CALC_ID, "the lining is hotter before the start than in the run.", "Check start_temperature.")
    loss = flux * area
    out = {
        "stored_per_area": total / 1e6,
        "stored_heat": total * area / 1e6,
        "lining_mass": area * sum(r["density"] * r["thickness"] / 1000.0 for r in rows),
        "mean_temperature": start + total / capacity,
        "steady_loss": loss / 1000.0,
        "shell_temperature": behind[-1],
        "equal_hours": total / flux / 3600.0,
        "largest_layer": max(range(len(rows)), key=stored.__getitem__) + 1,
    }
    if v["starts"] is not None:
        out["yearly_storage_loss"] = v["starts"] * v["lost_share"] * total * area / 1e9
    if v["hours"] is not None:
        out["yearly_wall_loss"] = loss * v["hours"] * 3600.0 / 1e9
    if v["starts"] is not None and v["hours"] is not None:
        both = out["yearly_storage_loss"] + out["yearly_wall_loss"]
        if both > 0.0:
            out["storage_share"] = out["yearly_storage_loss"] / both
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat stored in a furnace lining and loss by starting and stopping",
        version="1.0.0",
        summary=(
            "Heat that the lining of a furnace takes up until it is steady, the heat lost with each stop, and its "
            "share beside the steady loss through the wall over a year, for the choice between dense brick, light "
            "brick and fibre."
        ),
        keywords=(
            "furnace heat storage loss",
            "lining heat stored",
            "batch furnace startup energy",
            "refractory stored heat",
            "intermittent furnace loss",
            "炉衬蓄热",
            "炉墙蓄热损失",
            "间歇炉开停热损失",
            "炉体蓄热量",
            "升温蓄热",
        ),
        inputs=(
            HOT,
            Param(
                "layers",
                "Layers from the hot face to the shell.",
                kind="table",
                fields=(
                    *LAYERS.fields[:3],
                    positive("density", "Density of the layer.", "kg/m**3", "ρ_i"),
                    positive("specific_heat", "Mean specific heat of the layer.", "J/(kg*K)", "c_i"),
                ),
                max_rows=MAX_LAYERS,
            ),
            *OUTSIDE,
            HEIGHT,
            positive("area", "Area of the lining.", "m**2", "A"),
            temperature(
                "start_temperature",
                "Even temperature of the lining before a start; that of the air when left out.",
                "t_0",
                required=False,
            ),
            fraction(
                "lost_share",
                "Share of the stored heat that is lost at each stop.",
                "x_l",
                default=1.0,
                default_reason="the lining cools down fully",
            ),
            Param("starts", "Number of starts per year.", unit="1", symbol="z", hard_min=0.0, required=False),
            Param(
                "hours",
                "Hours at temperature per year.",
                unit="hour",
                symbol="τ",
                hard_min=0.0,
                hard_max=8784.0,
                required=False,
            ),
        ),
        outputs=(
            Output("stored_per_area", "Heat stored per area of wall.", "MJ/m**2", "e"),
            Output("stored_heat", "Heat stored in the lining.", "MJ", "E"),
            Output("lining_mass", "Mass of the lining.", "kg", "m"),
            Output("mean_temperature", "Mean temperature of the lining by heat capacity.", "degC", "t_m"),
            Output("steady_loss", "Heat loss through the wall in the steady state.", "kW", "Q"),
            Output("shell_temperature", "Shell temperature in the steady state.", "degC", "t_s"),
            Output("equal_hours", "Hours of steady loss that equal the heat stored.", "hour", "τ_e"),
            Output("largest_layer", "Layer that stores the most.", "1", "i_m"),
            Output("yearly_storage_loss", "Heat lost by starts and stops per year.", "GJ", "E_z"),
            Output("yearly_wall_loss", "Heat lost through the wall per year.", "GJ", "E_w"),
            Output("storage_share", "Share of the starts and stops in both.", "1", "x_z"),
        ),
        formulas=(
            "k(t) = k_i + b_i·t, K(t) = k_i·t + b_i·t²/2",
            "q, t_i: steady state as in mechanical/H-8001",
            "t_mi = ∫t·k(t) dt/∫k(t) dt over the layer",
            "e = Σ ρ_i·c_i·d_i·(t_mi − t_0), E = e·A, m = A·Σ ρ_i·d_i",
            "t_m = t_0 + e/Σ(ρ_i·c_i·d_i), Q = q·A, τ_e = E/Q",
            "E_z = z·x_l·E, E_w = Q·τ, x_z = E_z/(E_z + E_w)",
        ),
        assumptions=(
            "The lining becomes steady in each run.",
            "Specific heats are constant; heat stored in the load, the steel and the gas is not counted.",
        ),
        limitations=(
            (
                "Short runs do not fill the lining: the heat stored is then smaller than found here. Drying of a new "
                "lining takes extra heat."
            ),
            (
                "The fuel needed is larger than this heat, because part of the fuel leaves with the flue gas: see "
                "mechanical/H-8103."
            ),
        ),
        sources=(
            WALL,
            AHTT_WALL,
        ),
        related=(
            "mechanical/H-8001",
            "mechanical/H-8103",
            "mechanical/H-2305",
        ),
        formula=_formula,
    )
)
