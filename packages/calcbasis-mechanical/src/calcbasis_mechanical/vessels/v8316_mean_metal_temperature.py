"""mechanical/V-8316 — mean metal temperatures of the shell and the tubes of an exchanger."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8316"

RESISTANCES = Source(
    title="Mean metal temperatures from the series of thermal resistances (heat transfer theory), the approach "
    "of the TEMA Standards, section 7, T-4",
    license_status="public_domain_theory",
    note="With no heat loss an insulated shell runs at the mean temperature of the shell-side fluid. The tube "
    "wall lies between the two fluids in proportion to the resistances: its mid-wall temperature is the "
    "tube-side temperature plus the share (inside film + inside fouling + half the wall) of the total "
    "resistance times the difference, all resistances referred to the outside surface. For the mean fluid "
    "temperatures along the exchanger, the stream with the smaller temperature change is taken at its "
    "arithmetic mean and the other is placed the mean temperature difference away from it, so the two are "
    "consistent with the heat transferred. This is the series-resistance result restated from first "
    "principles; TEMA T-4 was not read and may differ in detail. The result feeds the differential expansion "
    "check (V-8008).",
)


def _formula(v, ctx):
    s_in, s_out = v["shell_inlet_temperature"], v["shell_outlet_temperature"]
    t_in, t_out = v["tube_inlet_temperature"], v["tube_outlet_temperature"]
    shell_hot = s_in + s_out > t_in + t_out
    if (s_in - s_out) * (t_in - t_out) > 0.0 or (s_in == s_out and t_in == t_out):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: one stream has to cool and the other to heat.",
            hint="Check the four terminal temperatures.",
        )
    dtm = v["mean_temperature_difference"]
    sign = 1.0 if shell_hot else -1.0
    if abs(s_in - s_out) <= abs(t_in - t_out):
        shell_mean = (s_in + s_out) / 2.0
        tube_mean = shell_mean - sign * dtm
    else:
        tube_mean = (t_in + t_out) / 2.0
        shell_mean = tube_mean + sign * dtm
    ratio = v["tube_od"] / v["tube_id"]
    if ratio <= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the tube inside diameter is not smaller than the "
            "outside diameter.",
            hint="Check tube_od and tube_id.",
        )
    r_in = ratio / v["inside_coefficient"] + ratio * v["inside_fouling_resistance"]
    r_wall = v["wall_resistance"]
    r_out = 1.0 / v["outside_coefficient"] + v["outside_fouling_resistance"]
    total = r_in + r_wall + r_out
    share = (r_in + r_wall / 2.0) / total
    tube_metal = tube_mean + share * (shell_mean - tube_mean)
    return {
        "tube_metal_temperature": tube_metal,
        "shell_metal_temperature": shell_mean,
        "metal_temperature_difference": shell_mean - tube_metal,
        "shell_fluid_mean_temperature": shell_mean,
        "tube_fluid_mean_temperature": tube_mean,
        "tube_side_resistance_share": share,
        "overall_coefficient": 1.0 / total,
    }


def _temp(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="degC", symbol=symbol, hard_min=-273.15, hard_max=2000.0)


def _coefficient(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="W/(m**2*K)", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


def _resistance(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="m**2*K/W", symbol=symbol, hard_min=0.0)


register(
    Calculation(
        id=CALC_ID,
        name="Mean metal temperatures of shell and tubes",
        version="1.0.0",
        summary=(
            "Mean metal temperature of the tubes and of the shell of a shell-and-tube exchanger from the "
            "terminal temperatures, the mean temperature difference and the film, fouling and wall "
            "resistances: the temperatures needed for the differential expansion of a fixed tubesheet unit."
        ),
        keywords=(
            "mean metal temperature",
            "tube wall temperature",
            "shell metal temperature",
            "fixed tubesheet",
            "differential expansion",
            "平均金属温度",
            "管壁温度",
            "壳体壁温",
            "固定管板",
            "热膨胀差",
        ),
        inputs=(
            _temp("shell_inlet_temperature", "Shell-side inlet temperature.", "T_s1"),
            _temp("shell_outlet_temperature", "Shell-side outlet temperature.", "T_s2"),
            _temp("tube_inlet_temperature", "Tube-side inlet temperature.", "T_t1"),
            _temp("tube_outlet_temperature", "Tube-side outlet temperature.", "T_t2"),
            Param(
                "mean_temperature_difference",
                "Corrected mean temperature difference F·LMTD between the streams (V-9002, V-9003).",
                unit="delta_degC",
                symbol="ΔT_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _coefficient("outside_coefficient", "Shell-side film coefficient.", "h_o"),
            _coefficient("inside_coefficient", "Tube-side film coefficient, on the inside surface.", "h_i"),
            _resistance(
                "outside_fouling_resistance", "Shell-side fouling resistance (0 for a clean start-up case).", "R_fo"
            ),
            _resistance("inside_fouling_resistance", "Tube-side fouling resistance, on the inside surface.", "R_fi"),
            _resistance("wall_resistance", "Tube wall resistance referred to the outside surface (V-9008).", "R_w"),
            Param("tube_od", "Tube outside diameter.", unit="mm", symbol="d_o", hard_min=0.0, hard_min_exclusive=True),
            Param("tube_id", "Tube inside diameter.", unit="mm", symbol="d_i", hard_min=0.0, hard_min_exclusive=True),
        ),
        outputs=(
            Output("tube_metal_temperature", "Mean mid-wall temperature of the tubes.", "degC", "T_tm"),
            Output("shell_metal_temperature", "Mean metal temperature of an insulated shell.", "degC", "T_sm"),
            Output("metal_temperature_difference", "Shell metal minus tube metal temperature.", "delta_degC", "ΔT_st"),
            Output(
                "shell_fluid_mean_temperature", "Mean shell-side fluid temperature.", "degC", "T_s", intermediate=True
            ),
            Output(
                "tube_fluid_mean_temperature", "Mean tube-side fluid temperature.", "degC", "T_t", intermediate=True
            ),
            Output(
                "tube_side_resistance_share",
                "Share of the resistance between the tube fluid and mid-wall.",
                "1",
                "x_t",
                intermediate=True,
            ),
            Output(
                "overall_coefficient",
                "Overall coefficient on the outside surface.",
                "W/(m**2*K)",
                "U",
                intermediate=True,
            ),
        ),
        formulas=(
            "mean fluid temperatures: arithmetic mean of the stream with the smaller change; the other ΔT_m away",
            "x_t = [(d_o/d_i)·(1/h_i + R_fi) + R_w/2]/[(d_o/d_i)·(1/h_i + R_fi) + R_w + R_fo + 1/h_o]",
            "T_tm = T_t + x_t·(T_s − T_t), T_sm = T_s",
        ),
        assumptions=(
            "Shell insulated or losing no significant heat, so its metal follows the shell-side fluid.",
            "Coefficients constant along the exchanger.",
        ),
        limitations=(
            "Start-up, shut-down, loss of one stream and steam-out give other metal temperatures and often "
            "govern the tubesheet design; run each case with its own temperatures and coefficients.",
            "An uninsulated shell in cold weather runs cooler than the fluid.",
        ),
        sources=(RESISTANCES,),
        related=("mechanical/V-8008", "mechanical/V-9012", "mechanical/V-9008"),
        formula=_formula,
    )
)
