"""mechanical/H-8003 — thickness of a furnace lining layer."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._furnace import (
    AHTT_WALL,
    HEIGHT,
    HOT,
    LAYERS,
    OUTSIDE,
    WALL,
    Outside,
    behind,
    check_layers,
    integral,
    march,
    solve_wall,
    warn_limits,
)

CALC_ID = "mechanical/H-8003"


def _formula(v, ctx):
    rows, hot, n = v["layers"], v["hot_face"], round(v["sized_layer"]) - 1
    if n >= len(rows):
        raise scope_error(CALC_ID, "sized_layer is beyond the last layer.", "Count the layers from the hot face.")
    if v["shell_limit"] is None and v["heat_flux_limit"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: give shell_limit or heat_flux_limit.", hint="Or both.")
    outside = Outside(CALC_ID, v, height=v["height"])
    if hot <= outside.ambient:
        raise scope_error(CALC_ID, "the hot face is not hotter than the air outside.", "Check the temperatures.")
    check_layers(CALC_ID, rows, hot, outside.ambient)
    fluxes = [v["heat_flux_limit"]] if v["heat_flux_limit"] is not None else []
    if v["shell_limit"] is not None:
        if not outside.ambient < v["shell_limit"] < hot:
            raise scope_error(
                CALC_ID, "shell_limit is not between the air and the hot face.", "No thickness reaches it."
            )
        fluxes.append(outside.flux(v["shell_limit"]))
    flux = min(fluxes)
    if flux >= outside.flux(hot):
        raise scope_error(CALC_ID, "even a bare wall loses less than heat_flux_limit.", "No lining is needed.")

    def wall(flux):
        ahead = march(rows[:n], hot, [flux * r["thickness"] / 1000.0 for r in rows[:n]])
        t = shell = outside.surface(flux, hot)
        for row in reversed(rows[n + 1 :]):
            t = behind(row, t, -flux * row["thickness"] / 1000.0)
            if t is None:
                return None, None, shell
        return (ahead[-1] if ahead else hot) if ahead is not None else None, t, shell

    first, second, shell = wall(flux)
    row = rows[n]
    if first is None or second is None or second >= first:
        ctx.warn("not_needed", "The other layers alone keep the limit: this layer is not needed.")
        others = rows[:n] + rows[n + 1 :]
        if not others:
            raise scope_error(CALC_ID, "the limit needs no lining.", "Check the limits.")
        flux, faces = solve_wall(CALC_ID, others, hot, [r["thickness"] / 1000.0 for r in others], outside)
        first = second = ([hot, *faces])[n]
        thickness, shell = 0.0, faces[-1]
        mean = row["conductivity"] + row["conductivity_slope"] * first
    else:
        thickness = integral(row["conductivity"], row["conductivity_slope"], first, second) / flux * 1000.0
        mean = flux * thickness / 1000.0 / (first - second)
        faces = [first, second]
        for other in rows[n + 1 : -1]:
            faces.append(behind(other, faces[-1], flux * other["thickness"] / 1000.0))
        before = march(rows[:n], hot, [flux * r["thickness"] / 1000.0 for r in rows[:n]])
        starts = [hot, *before, *faces[1:]][: len(rows)]
        warn_limits(ctx, rows, starts)
    return {
        "thickness": thickness,
        "thickness_change": thickness - row["thickness"],
        "heat_flux": flux,
        "shell_temperature": shell,
        "hot_side": first,
        "cold_side": second,
        "mean_conductivity": mean,
        "total_thickness": thickness + sum(r["thickness"] for i, r in enumerate(rows) if i != n),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Lining thickness for a shell temperature or heat loss limit",
        version="1.0.0",
        summary=(
            "Thickness that one layer of a furnace wall needs so that the shell stays at a given temperature or "
            "the heat flux at a given value, with the temperatures at both sides of that layer."
        ),
        keywords=(
            "refractory thickness calculation",
            "furnace insulation thickness",
            "lining thickness for shell temperature",
            "ceramic fibre thickness",
            "backup insulation thickness",
            "炉衬厚度计算",
            "炉墙保温厚度",
            "按外壁温度求炉衬厚度",
            "陶瓷纤维厚度",
            "隔热层厚度",
        ),
        inputs=(
            HOT,
            LAYERS,
            Param(
                "sized_layer",
                "Number of the layer whose thickness is wanted; its thickness in the table is only compared.",
                unit="1",
                symbol="n",
                hard_min=1.0,
                hard_max=6.0,
                whole=True,
            ),
            temperature("shell_limit", "Highest permitted shell temperature.", "t_m", required=False),
            positive("heat_flux_limit", "Highest permitted heat flux.", "W/m**2", "q_m", required=False),
            *OUTSIDE,
            HEIGHT,
        ),
        outputs=(
            Output("thickness", "Thickness the layer needs.", "mm", "d_n"),
            Output("thickness_change", "Thickness needed less that in the table.", "mm", "Δd"),
            Output("heat_flux", "Heat flux with this thickness.", "W/m**2", "q"),
            Output("shell_temperature", "Shell temperature with this thickness.", "degC", "t_s"),
            Output("hot_side", "Temperature on the hot side of the layer.", "degC", "t_1"),
            Output("cold_side", "Temperature on the cold side of the layer.", "degC", "t_2"),
            Output("mean_conductivity", "Mean conductivity of the layer.", "W/(m*K)", "k_m"),
            Output("total_thickness", "Thickness of the whole wall.", "mm", "d"),
        ),
        formulas=(
            "k(t) = k_i + b_i·t, K(t) = k_i·t + b_i·t²/2",
            "q_o(t_s) = h_c·(t_s − t_a) + ε·σ·(T_s⁴ − T_a⁴)",
            "q = q_o(t_m), or q_m with q_o(t_s) = q_m; the smaller of the two",
            "layers before n from the hot face: K(t_{i−1}) − K(t_i) = q·d_i, ending at t_1",
            "layers behind n from the shell: K(t_{i−1}) = K(t_i) + q·d_i, ending at t_2",
            "d_n = (K_n(t_1) − K_n(t_2))/q, k_m = q·d_n/(t_1 − t_2), Δd = d_n − d_n,given",
        ),
        assumptions=(
            "Steady state; heat flows straight through the wall.",
            "The layers touch without a gap.",
        ),
        limitations=(
            "A thicker outer insulation makes the layers inside it hotter: check their service limits.",
            (
                "A thickness that comes out negative means that the other layers alone are enough; zero is then "
                "returned with a warning."
            ),
        ),
        sources=(
            WALL,
            AHTT_WALL,
        ),
        related=(
            "mechanical/H-8001",
            "mechanical/H-5102",
            "mechanical/H-8005",
        ),
        formula=_formula,
    )
)
