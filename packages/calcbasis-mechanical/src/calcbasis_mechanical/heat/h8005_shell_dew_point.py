"""mechanical/H-8005 — dew point corrosion of a lined shell."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._furnace import HOT, LAYERS, WALL, Outside, solve_wall
from ._radiation import emissivity

CALC_ID = "mechanical/H-8005"


def _formula(v, ctx):
    rows, hot = v["layers"], v["hot_face"]
    k_o, given = v["outer_conductivity"], v["outer_insulation"]
    if given > 0.0 and k_o is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: outer_insulation needs outer_conductivity.", hint="Give both of them."
        )
    if v["cold_ambient"] > v["hot_ambient"]:
        raise scope_error(CALC_ID, "cold_ambient is above hot_ambient.", "Check the temperatures.")

    def shell(ambient, convection, thickness):
        outside = Outside(
            CALC_ID, {"emissivity": v["emissivity"], "convection_coefficient": convection}, ambient=ambient
        )
        layers, shares = list(rows), [r["thickness"] / 1000.0 for r in rows]
        if thickness > 0.0:
            layers.append({"conductivity": k_o, "conductivity_slope": 0.0})
            shares.append(thickness / 1000.0)
        flux, behind = solve_wall(CALC_ID, layers, hot, shares, outside)
        return behind[len(rows) - 1], flux

    def cold(thickness):
        return shell(v["cold_ambient"], v["cold_convection"], thickness)

    def warm(thickness):
        return shell(v["hot_ambient"], v["hot_convection"], thickness)

    (first, flux_1), (second, flux_2) = cold(given), warm(given)
    target = v["dew_point"] + v["dew_margin"]
    out = {
        "shell_cold": first,
        "shell_hot": second,
        "margin_dew": first - v["dew_point"],
        "flux_cold": flux_1,
        "flux_hot": flux_2,
    }
    if first < target:
        ctx.warn("below_dew_point", "In cold weather the shell is not kept above the dew point: acid can condense.")
    limit = v["steel_limit"]
    if limit is not None:
        out["margin_steel"] = limit - second
        if second > limit:
            ctx.warn("steel_too_hot", "In hot weather the shell passes the limit of the steel.")
    if k_o is not None:
        if target >= hot:
            raise scope_error(CALC_ID, "the dew point is not below the hot face.", "Check dew_point.")
        needed = 0.0
        if cold(0.0)[0] < target:
            low, high = 0.0, 1.0
            while cold(high)[0] < target:
                low, high = high, 2.0 * high
                if high > 2000.0:
                    raise scope_error(
                        CALC_ID, "more than 2 m of insulation would be needed.", "Reduce the lining inside."
                    )
            for _ in range(60):
                middle = (low + high) / 2.0
                low, high = (middle, high) if cold(middle)[0] < target else (low, middle)
            needed = high
        out |= {"insulation_needed": needed, "shell_hot_insulated": warm(needed)[0]}
        if limit is not None and out["shell_hot_insulated"] > limit:
            ctx.warn("no_window", "The insulation needed in winter makes the shell too hot in summer.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lined steel shell: is it kept above the acid dew point?",
        version="1.0.1",
        summary=(
            "Shell temperature of a lined duct, stack, reactor or sulfur furnace in cold, windy and in hot, still "
            "weather, the distance to the dew point of the gas and to the limit of the steel, and the outer "
            "insulation that keeps the shell warm."
        ),
        keywords=(
            "shell acid dew point corrosion",
            "lined duct shell temperature",
            "sulfuric acid dew point shell",
            "internal lining external insulation",
            "sulfur recovery furnace shell temperature",
            "衬里壳体露点腐蚀",
            "酸露点壳壁温度",
            "衬里设备壁温",
            "热壁冷壁设计",
            "烟道壳体露点校核",
        ),
        inputs=(
            HOT,
            LAYERS,
            temperature("dew_point", "Dew point of the acid or water in the gas.", "t_d"),
            Param(
                "dew_margin",
                "Distance the shell keeps above the dew point.",
                unit="delta_degC",
                symbol="Δt_d",
                hard_min=0.0,
                hard_max=200.0,
                default=0.0,
                default_reason="shell at the dew point",
            ),
            temperature("cold_ambient", "Lowest air temperature.", "t_1"),
            positive("cold_convection", "Coefficient of convection in wind.", "W/(m**2*K)", "h_1"),
            temperature("hot_ambient", "Highest air temperature.", "t_2"),
            positive("hot_convection", "Coefficient of convection in still air.", "W/(m**2*K)", "h_2"),
            emissivity("emissivity", "Emissivity of the outer surface.", "ε"),
            temperature("steel_limit", "Highest permitted shell temperature.", "t_m", required=False),
            Param(
                "outer_insulation",
                "Thickness of insulation outside the shell.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                default=0.0,
                default_reason="bare shell",
            ),
            positive("outer_conductivity", "Conductivity of the insulation outside.", "W/(m*K)", "k_o", required=False),
        ),
        outputs=(
            Output("shell_cold", "Shell temperature in cold weather.", "degC", "t_s1"),
            Output("shell_hot", "Shell temperature in hot weather.", "degC", "t_s2"),
            Output("margin_dew", "Shell temperature in cold weather less the dew point.", "delta_degC", "Δt_1"),
            Output(
                "margin_steel", "Limit of the steel less the shell temperature in hot weather.", "delta_degC", "Δt_2"
            ),
            Output("flux_cold", "Heat flux in cold weather.", "W/m**2", "q_1"),
            Output("flux_hot", "Heat flux in hot weather.", "W/m**2", "q_2"),
            Output(
                "insulation_needed",
                "Insulation outside the bare shell that keeps it above the dew point; it replaces outer_insulation.",
                "mm",
                "s_n",
            ),
            Output(
                "shell_hot_insulated", "Shell temperature in hot weather with that insulation alone.", "degC", "t_s3"
            ),
        ),
        formulas=(
            "k(t) = k_i + b_i·t, K(t) = k_i·t + b_i·t²/2",
            "K(t_{i−1}) − K(t_i) = q·d_i through the lining, t_s behind the last layer",
            "t_o = t_s − q·s/k_o, q = h_c·(t_o − t_a) + ε·σ·(T_o⁴ − T_a⁴)",
            "cold: t_a = t_1, h_c = h_1; hot: t_a = t_2, h_c = h_2",
            "Δt_1 = t_s1 − t_d, Δt_2 = t_m − t_s2",
            "s_n: t_s1(s_n) = t_d + Δt_d, zero where the bare shell is warm enough",
        ),
        assumptions=(
            "Steady state; heat flows straight through the wall.",
            "Gas reaches the shell through joints, so its temperature decides.",
        ),
        limitations=(
            (
                "The dew point has to come from the analysis of the gas. Supports, nozzles, stiffeners and rain make "
                "cold spots that lie below the value found here."
            ),
            "Outer insulation makes the shell hotter all year: check the limit of the steel.",
        ),
        sources=(WALL,),
        related=(
            "mechanical/H-8001",
            "mechanical/H-8003",
            "mechanical/C-4604",
        ),
        formula=_formula,
    )
)
