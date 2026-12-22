"""mechanical/F-9001 — free air, reference air (ANR), normal air and compressed air flows."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import ESPOSITO_AIR, KELVIN, gauge
from ._common import MECHANICS
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-9001"

ISO_8778 = Source(
    title="ISO 8778:2003 Pneumatic fluid power: standard reference atmosphere (official preview)",
    publisher="ISO",
    license_status="method_cited",
    year=2003,
    section="Clause 4",
    url="https://cdn.standards.iteh.ai/samples/26559/a9b11ca8dd0f4437a017aea5deeaab02/ISO-8778-2003.pdf",
    note="Read for the reference atmosphere of 100 kPa, 20 °C and 65 % relative humidity and the mark (ANR).",
)
ATLAS_FAD = Source(
    title="Compressed air wiki: physical units",
    publisher="Atlas Copco",
    license_status="method_cited",
    url="https://www.atlascopco.com/en-ua/compressors/wiki/compressed-air-articles/physics-physicalunits2",
    note="Read for the conversion from normal flow (0 °C, 1.013 bar) to free air delivery at 20 °C and 1.00 bar, "
    "which leaves the humidity out.",
)
STATES = ("compressed", "free_air", "anr", "normal")
ANR = (1.0, 20.0 + KELVIN)
NORMAL = (1.01325, KELVIN)


def _temperature(name: str, description: str, symbol: str) -> Param:
    return Param(
        name,
        description,
        unit="degC",
        symbol=symbol,
        required=False,
        default=20.0,
        default_reason="reference temperature of ISO 8778",
        hard_min=-KELVIN,
        hard_min_exclusive=True,
        soft_min=-40.0,
        soft_max=200.0,
        range_reason="unusual for compressed air; check the unit",
    )


def _formula(v, ctx):
    line = None
    if v["line_pressure"] is not None:
        line = (v["line_pressure"] + v["atmospheric_pressure"], v["line_temperature"] + KELVIN)
    states = {
        "compressed": line,
        "free_air": (v["intake_pressure"], v["intake_temperature"] + KELVIN),
        "anr": ANR,
        "normal": NORMAL,
    }
    known = states[v["given_state"]]
    if known is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a compressed flow needs line_pressure.",
            hint="Give the gauge pressure at which the flow was measured.",
        )
    amount = v["flow"] * known[0] / known[1]  # p·V/T is the same in every state
    out = {f"{name}_flow": amount * s[1] / s[0] for name, s in states.items() if s is not None}
    if line is not None:
        out["free_air_ratio"] = out["free_air_flow"] / out["compressed_flow"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Free air, ANR, normal and compressed air flow conversion",
        version="1.0.0",
        summary=(
            "One air flow in the four ways it is quoted in pneumatics: volume at line pressure, free air at the "
            "intake of the compressor, litres ANR of ISO 8778 (20 °C, 1 bar) and normal cubic metres (0 °C, "
            "1.013 bar)."
        ),
        keywords=(
            "free air",
            "ANR",
            "ISO 8778",
            "free air delivery",
            "scfm",
            "normal litres",
            "standard reference atmosphere",
            "compressed air volume",
            "自由空气",
            "标准参考大气",
            "自由空气流量",
            "标准升",
            "压缩空气流量",
            "吸入状态流量",
        ),
        inputs=(
            positive("flow", "Known flow.", "L/min", "Q"),
            Param(
                "given_state",
                "State in which the flow is known. compressed: at line pressure. free_air: at the compressor intake. "
                "anr: 20 °C and 1 bar, ISO 8778. normal: 0 °C and 1.013 bar.",
                kind="choice",
                choices=STATES,
            ),
            gauge("line_pressure", "Pressure in the line.", "p", required=False),
            _temperature("line_temperature", "Temperature of the air in the line.", "T"),
            positive(
                "intake_pressure",
                "Absolute pressure at the compressor intake: lower at altitude and behind a dirty filter.",
                "bar",
                "p_i",
                required=False,
                default=1.0,
                default_reason="1 bar absolute, as for free air delivery in data sheets",
            ),
            _temperature("intake_temperature", "Temperature at the compressor intake.", "T_i"),
            ATMOSPHERE,
        ),
        outputs=(
            Output("free_air_flow", "Free air at the intake.", "L/min", "Q_FAD"),
            Output("anr_flow", "Flow at the reference atmosphere of ISO 8778 (ANR).", "L/min", "Q_ANR"),
            Output("normal_flow", "Flow at 0 °C and 1.013 bar.", "L/min", "Q_N"),
            Output("compressed_flow", "Volume flow at line pressure.", "L/min", "Q_p"),
            Output("free_air_ratio", "Free air for one volume of compressed air.", "1", "r"),
        ),
        formulas=(
            "Q_a/Q_b = (p_b/p_a)·(T_a/T_b), absolute pressures, T in kelvin",
            "ANR: 1 bar, 293.15 K; normal: 1.01325 bar, 273.15 K",
            "r = Q_FAD/Q_p",
        ),
        assumptions=("Ideal gas; the humidity of the air is left out.",),
        limitations=(
            "The word standard means different states in different countries (0, 15 or 20 °C, 60 °F). Ask which one "
            "a data sheet uses; mechanical/P-401 has the usual ones.",
            "Warm, moist intake air holds up to a few percent of water that drops out after the compressor, see "
            "mechanical/F-9004.",
        ),
        sources=(ISO_8778, ATLAS_FAD, ESPOSITO_AIR, MECHANICS),
        related=("mechanical/P-401", "mechanical/F-9004", "mechanical/F-9103", "mechanical/F-9302"),
        formula=_formula,
    )
)
