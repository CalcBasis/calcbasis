"""mechanical/H-1005 — bounds of the resistance of a wall with parallel paths."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import AHTT_RESISTANCE, FOURIER, fraction, layer_table, two_limits

CALC_ID = "mechanical/H-1005"


def _formula(v, ctx):
    upper, lower, paths = two_limits(CALC_ID, v)
    mean = (upper + lower) / 2.0
    shares = (v["share_b"], v["share_c"])
    out = {
        "upper_resistance": upper,
        "lower_resistance": lower,
        "mean_resistance": mean,
        "mean_transmittance": 1.0 / mean,
        "largest_error": (upper - lower) / (2.0 * mean),
        "path_a": paths[0],
        "path_b": paths[1],
        "bridge_share": upper * sum(f / r for f, r in zip(shares, paths[1:], strict=True)),
    }
    if v["share_c"] > 0.0:
        out["path_c"] = paths[2]
    if v["temperature_difference"] is not None:
        out["heat_flux"] = v["temperature_difference"] / mean
    if out["largest_error"] > 0.1:
        ctx.warn("wide_bounds", "The mean can be wrong by more than 10 %: calculate the wall in two dimensions.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wall with parallel heat paths: lower and upper bound of the resistance",
        version="1.0.0",
        summary=(
            "Resistance of a wall made of two or three paths side by side, such as studs and insulation, by the "
            "two limits of the network: separate paths and planes of equal temperature. The true value lies "
            "between them."
        ),
        keywords=(
            "parallel path method",
            "isothermal planes method",
            "stud wall resistance",
            "series parallel thermal network",
            "thermal bridge bounds",
            "串并联热阻",
            "并联热流法",
            "等温面法",
            "龙骨墙热阻",
            "热阻上下限",
        ),
        inputs=(
            layer_table(
                "Layers from side 1 to side 2. The conductivity is that of path A.",
                Param(
                    "conductivity_b",
                    "Conductivity of the layer in path B, 0 if as in path A.",
                    unit="W/(m*K)",
                    symbol="k_b",
                    hard_min=0.0,
                    default=0.0,
                    default_reason="the layer runs through",
                ),
                Param(
                    "conductivity_c",
                    "Conductivity of the layer in path C, 0 if as in path A.",
                    unit="W/(m*K)",
                    symbol="k_c",
                    hard_min=0.0,
                    default=0.0,
                    default_reason="the layer runs through",
                ),
            ),
            fraction("share_b", "Share of the area taken by path B.", "f_b"),
            fraction(
                "share_c",
                "Share of the area taken by path C.",
                "f_c",
                required=False,
                default=0.0,
                default_reason="two paths",
            ),
            Param(
                "film_1",
                "Surface resistance on side 1.",
                unit="m**2*K/W",
                symbol="R_1",
                required=False,
                default=0.0,
                default_reason="surface to surface",
                hard_min=0.0,
            ),
            Param(
                "film_2",
                "Surface resistance on side 2.",
                unit="m**2*K/W",
                symbol="R_2",
                required=False,
                default=0.0,
                default_reason="surface to surface",
                hard_min=0.0,
            ),
            Param(
                "temperature_difference",
                "Temperature difference between the two sides.",
                unit="delta_degC",
                symbol="Δt",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("upper_resistance", "Upper bound, heat flows straight through separate paths.", "m**2*K/W", "R_u"),
            Output("lower_resistance", "Lower bound, every interface has one temperature.", "m**2*K/W", "R_l"),
            Output("mean_resistance", "Mean of the two bounds.", "m**2*K/W", "R_m"),
            Output("mean_transmittance", "Overall coefficient with the mean resistance.", "W/(m**2*K)", "U_m"),
            Output(
                "largest_error",
                "Greatest error of the mean, half the difference of the bounds over the mean.",
                "1",
                "e_m",
            ),
            Output("path_a", "Resistance of path A with the surface films.", "m**2*K/W", "R_a"),
            Output("path_b", "Resistance of path B with the surface films.", "m**2*K/W", "R_b"),
            Output("path_c", "Resistance of path C with the surface films.", "m**2*K/W", "R_c"),
            Output(
                "bridge_share", "Share of the heat that flows through paths B and C, with separate paths.", "1", "x_b"
            ),
            Output("heat_flux", "Mean heat flux with the mean resistance.", "W/m**2", "q_A"),
        ),
        formulas=(
            "f_a = 1 − f_b − f_c",
            "R_p = R_1 + Σ d_i/k_ip + R_2 for each path p",
            "1/R_u = Σ f_p/R_p",
            "R_l = R_1 + Σ d_i/(Σ f_p·k_ip) + R_2",
            "R_m = (R_u + R_l)/2, e_m = (R_u − R_l)/(2·R_m), U_m = 1/R_m",
            "x_b = R_u·(f_b/R_b + f_c/R_c), q_A = Δt·U_m",
        ),
        assumptions=("Steady heat flow. Each path has the same area over the whole thickness of the wall.",),
        limitations=(
            (
                "When a path is of metal the bounds lie far apart and the mean is a poor guess: use a two dimensional "
                "calculation or a test."
            ),
        ),
        sources=(
            AHTT_RESISTANCE,
            FOURIER,
        ),
        related=(
            "mechanical/H-1001",
            "mechanical/H-1007",
            "mechanical/H-7002",
        ),
        formula=_formula,
    )
)
