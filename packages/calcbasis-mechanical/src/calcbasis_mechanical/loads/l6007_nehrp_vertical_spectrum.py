"""mechanical/L-6007 — vertical design response spectrum, NEHRP Provisions 2015, chapter 23A."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._nehrp2015 import interpolate, provisions

CALC_ID = "mechanical/L-6007"
# Table 23.1-1: vertical coefficient C_v by S_S
LEVELS = (0.2, 0.3, 0.6, 1.0, 2.0)
CV = {
    "A": (0.7, 0.8, 0.9, 0.9, 0.9),
    "B": (0.7, 0.8, 0.9, 0.9, 0.9),
    "C": (0.7, 0.8, 1.0, 1.1, 1.3),
    "D": (0.7, 0.9, 1.1, 1.3, 1.5),
    "E": (0.7, 0.9, 1.1, 1.3, 1.5),
    "F": (0.7, 0.9, 1.1, 1.3, 1.5),
}


def _vertical(t, cv, sds):
    if t <= 0.025:
        return 0.3 * cv * sds
    if t <= 0.05:
        return 20.0 * cv * sds * (t - 0.025) + 0.3 * cv * sds
    if t <= 0.15:
        return 0.8 * cv * sds
    return 0.8 * cv * sds * (0.15 / t) ** 0.75


def _horizontal(t, sds, sd1):
    ts = sd1 / sds
    if t < 0.2 * ts:
        return sds * (0.4 + 0.6 * t / (0.2 * ts))
    return sds if t <= ts else sd1 / t


def _formula(v, ctx):
    t, sds, sd1 = v["vertical_period"], v["sds"], v["sd1"]
    if sd1 > sds:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: S_D1 = {sd1:g} is larger than S_DS = {sds:g}.",
            hint="Check that the two values are not swapped. The Provisions do not let S_MS be less than S_M1.",
        )
    cv = interpolate(LEVELS, CV[v["site_class"]], v["ss"])
    equation, half = _vertical(t, cv, sds), 0.5 * _horizontal(t, sds, sd1)
    if half > equation:
        ctx.warn("half_horizontal", "Half of the horizontal spectrum is larger than the equation and governs.")
    if v["site_class"] == "F":
        ctx.warn("site_class_f", "Site class F needs a site response analysis for S_DS.")
    design = max(equation, half)
    return {
        "design_vertical_acceleration": design,
        "mcer_vertical_acceleration": 1.5 * design,
        "vertical_coefficient": cv,
        "equation_acceleration": equation,
        "half_horizontal_acceleration": half,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vertical design response spectrum (NEHRP 2015)",
        version="1.0.0",
        summary="Vertical spectral acceleration of the design earthquake and of the MCE_R at a vertical period up to 2 s, from S_DS, S_D1, S_S and the site class, after chapter 23 of the 2015 NEHRP Provisions.",
        keywords=(
            "vertical response spectrum",
            "vertical ground motion coefficient Cv",
            "vertical spectral acceleration Sav",
            "vertical earthquake of tanks and long spans",
            "NEHRP chapter 23",
            "竖向地震反应谱",
            "竖向地震动系数 Cv",
            "美标竖向地震加速度",
        ),
        inputs=(
            Param(
                "vertical_period",
                "Vertical period of vibration.",
                unit="s",
                symbol="T_v",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "sds",
                "Design spectral acceleration at short periods, in g.",
                symbol="S_DS",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "sd1",
                "Design spectral acceleration at 1 s, in g.",
                symbol="S_D1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "ss",
                "Mapped MCE_R spectral acceleration at short periods, in g.",
                symbol="S_S",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param("site_class", "Site class.", kind="choice", choices=tuple(CV)),
        ),
        outputs=(
            Output("design_vertical_acceleration", "Design vertical spectral acceleration, in g.", "1", "S_av"),
            Output("mcer_vertical_acceleration", "Vertical spectral acceleration of the MCE_R, in g.", "1", "S_aMv"),
            Output("vertical_coefficient", "Vertical coefficient from Table 23.1-1.", "1", "C_v"),
            Output(
                "equation_acceleration",
                "Value of equations 23.1-1 to 23.1-4 before the lower limit, in g.",
                "1",
                "S_av0",
                True,
            ),
            Output(
                "half_horizontal_acceleration",
                "Lower limit: half of the horizontal design spectrum at the same period, in g.",
                "1",
                "S_a/2",
                True,
            ),
        ),
        formulas=(
            "T_v ≤ 0.025 s: S_av = 0.3 C_v S_DS; to 0.05 s: 20 C_v S_DS (T_v - 0.025) + 0.3 C_v S_DS",
            "to 0.15 s: S_av = 0.8 C_v S_DS; to 2.0 s: S_av = 0.8 C_v S_DS (0.15 / T_v)^0.75",
            "S_av ≥ S_a / 2, S_a from the horizontal design spectrum at T_v",
            "MCE_R: S_aMv = 1.5 S_av",
        ),
        assumptions=(
            "Damping of 5 %.",
            "The horizontal spectrum rises to T_0 = 0.2 S_D1/S_DS, is flat to T_s = S_D1/S_DS, then falls with 1/T; T_L is above 2 s.",
        ),
        limitations=(
            "Vertical periods above 2 s need a site-specific study.",
            "The usual vertical effect of 0.2 S_DS D in the load combinations is another, simpler rule.",
            "The 2020 edition of the Provisions replaced this one.",
        ),
        sources=(
            provisions(
                "Chapter 23A: 23.1, 23.2, Table 23.1-1",
                "Equations, coefficient and lower limit; the chapter was kept from the 2009 edition (FEMA P-750), where it reads the same.",
            ),
        ),
        related=("mechanical/L-6003", "mechanical/L-6004", "mechanical/L-6010"),
        formula=_formula,
    )
)
