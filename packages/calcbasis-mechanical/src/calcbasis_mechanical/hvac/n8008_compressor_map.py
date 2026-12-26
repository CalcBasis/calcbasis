"""mechanical/N-8008 — ten-coefficient compressor map."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import AHRI_MAP, missing, scope_error

CALC_ID = "mechanical/N-8008"


def _poly(c: list[float], s: float, d: float) -> float:
    return (
        c[0]
        + c[1] * s
        + c[2] * d
        + c[3] * s**2
        + c[4] * s * d
        + c[5] * d**2
        + c[6] * s**3
        + c[7] * d * s**2
        + c[8] * s * d**2
        + c[9] * d**3
    )


def _formula(v, ctx):
    ahri = v["scale"] == "ahri"
    low, high = v["suction_dew_point"], v["discharge_dew_point"]
    if high <= low:
        raise scope_error(CALC_ID, "the discharge is not above the suction.", "Check the two saturation temperatures.")
    s, d = (32.0 + 1.8 * low, 32.0 + 1.8 * high) if ahri else (low, high)
    rows = {k: v[k + "_coefficients"] for k in ("capacity", "power", "flow")}
    if all(r is None for r in rows.values()):
        raise missing(CALC_ID, "no coefficients are given.", "Give at least one set of ten coefficients.")
    value = {}
    for key, table in rows.items():
        if table is None:
            continue
        if len(table) != 10:
            raise scope_error(CALC_ID, f"{key}_coefficients has {len(table)} rows.", "Give exactly ten, C1 to C10.")
        value[key] = _poly([r["coefficient"] for r in table], s, d)
    out = {"lift": high - low}
    if "capacity" in value:
        out["capacity"] = value["capacity"] * (0.29307107e-3 if ahri else 1e-3)
    if "power" in value:
        out["power"] = value["power"] * 1e-3
    if "flow" in value:
        out["mass_flow"] = value["flow"] * (0.45359237 if ahri else 1.0)
    for name in ("capacity", "power", "mass_flow"):
        if name in out and out[name] <= 0.0:
            raise scope_error(
                CALC_ID,
                f"the polynomial gives {out[name]:.4g} for the {name.replace('_', ' ')}.",
                "The point is outside the map of this compressor, or the scale does not fit the coefficients.",
            )
    if "capacity" in out and "power" in out:
        out["cop"] = out["capacity"] / out["power"]
        out["eer"] = 3.412141633 * out["cop"]
    if "capacity" in out and "mass_flow" in out:
        out["specific_capacity"] = 3600.0 * out["capacity"] / out["mass_flow"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compressor performance from the ten-coefficient polynomial of ANSI/AHRI 540",
        version="1.0.0",
        summary=(
            "Capacity, power, refrigerant flow and coefficient of performance of a compressor at a working point, "
            "from the ten coefficients that makers publish in the form of ANSI/AHRI 540 as a polynomial of the "
            "two saturation temperatures."
        ),
        keywords=(
            "compressor map",
            "ten coefficient polynomial",
            "AHRI 540",
            "compressor performance curve",
            "capacity at other temperatures",
            "selection software coefficients",
            "EER of a compressor",
            "压缩机性能曲线",
            "十系数多项式",
            "压缩机选型",
            "冷量与功率拟合",
            "AHRI 540",
        ),
        inputs=(
            Param(
                "scale",
                "ahri: the coefficients are for temperatures in °F and give capacity in Btu/h, power in W and flow in lb/h, as in ANSI/AHRI 540. si: they are for temperatures in °C and give capacity in W, power in W and flow in kg/h.",
                kind="choice",
                choices=("ahri", "si"),
                default="ahri",
                default_reason="the form of ANSI/AHRI 540",
            ),
            Param(
                "suction_dew_point",
                "Saturation temperature at the suction, the dew point of the pressure there.",
                unit="degC",
                symbol="S",
                hard_min=-70.0,
                hard_max=30.0,
            ),
            Param(
                "discharge_dew_point",
                "Saturation temperature at the discharge, the dew point of the pressure there.",
                unit="degC",
                symbol="D",
                hard_min=-10.0,
                hard_max=90.0,
            ),
            Param(
                "capacity_coefficients",
                "The ten coefficients of the capacity, C1 to C10 in this order.",
                kind="table",
                min_rows=10,
                max_rows=10,
                fields=(Param("coefficient", "Value of the coefficient.", symbol="C_i"),),
                required=False,
            ),
            Param(
                "power_coefficients",
                "The ten coefficients of the power, C1 to C10 in this order.",
                kind="table",
                min_rows=10,
                max_rows=10,
                fields=(Param("coefficient", "Value of the coefficient.", symbol="P_i"),),
                required=False,
            ),
            Param(
                "flow_coefficients",
                "The ten coefficients of the refrigerant flow, C1 to C10 in this order.",
                kind="table",
                min_rows=10,
                max_rows=10,
                fields=(Param("coefficient", "Value of the coefficient.", symbol="M_i"),),
                required=False,
            ),
        ),
        outputs=(
            Output("capacity", "Refrigeration capacity at this point.", "kW", "Q_e"),
            Output("power", "Power that the compressor takes.", "kW", "P"),
            Output("mass_flow", "Refrigerant through the compressor.", "kg/h", "m_r"),
            Output("cop", "Coefficient of performance for cooling.", "1", "COP"),
            Output("eer", "Energy efficiency ratio in Btu per watt hour.", "Btu/(W*h)", "EER"),
            Output("lift", "Difference of the two saturation temperatures.", "delta_degC", "Δt"),
            Output("specific_capacity", "Capacity per kg of refrigerant.", "kJ/kg", "q_e"),
        ),
        formulas=(
            "X = C1 + C2·S + C3·D + C4·S² + C5·S·D + C6·D²",
            "+ C7·S³ + C8·D·S² + C9·S·D² + C10·D³",
            "S and D in °F (ahri) or in °C (si)",
            "COP = Q_e/P, EER = 3.412·COP",
            "q_e = 3600·Q_e/m_r",
            "Δt = D − S",
        ),
        assumptions=(
            (
                "The coefficients belong to one compressor, one refrigerant and one set of conditions of superheat "
                "and subcooling."
            ),
            "The polynomial is a fit of measurements, not a model of the machine.",
        ),
        limitations=(
            (
                "Outside the range of the measurements the polynomial says nothing. A cubic turns over quickly: do "
                "not use it beyond the map of the maker."
            ),
            (
                "Capacity and power hold for the superheat and the subcooling of the rating, usually 20 °F of "
                "superheat at the suction in ANSI/AHRI 540. Other conditions need the corrections of the maker."
            ),
            "The capacity is at the compressor, without the fan or pump power of the machine around it.",
            (
                "Coefficients from a catalogue in IP units must be used with the scale ahri. Mixing the two scales "
                "gives a wrong result that looks reasonable."
            ),
            (
                "For a cycle from the enthalpies use mechanical/N-8001, for the balance with the heat exchangers "
                "mechanical/N-8009."
            ),
        ),
        sources=(AHRI_MAP,),
        related=(
            "mechanical/N-8001",
            "mechanical/N-8006",
            "mechanical/N-8009",
        ),
        formula=_formula,
    )
)
