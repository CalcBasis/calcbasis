"""mechanical/C-8206 — Load combinations for a turbine or compressor frame foundation (GB 50040)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive, zero
from ._machine import SCOPE

CALC_ID = "mechanical/C-8206"
_CASES = ("basic", "erection", "accidental", "seismic")


def _formula(v, ctx):
    turbine = v["machine"] == "turbine_generator"
    lasting = [(v["permanent"], 1.3), (v["machine_weight"], 1.3 if turbine else 1.5)]
    # these act like permanent loads for a turbine, but may be absent
    changing = [
        (v["vacuum"], 1.3 if turbine else 1.5),
        (v["temperature"], 1.3 if turbine else 1.5),
        (v["operating_load"], 1.5),
    ]
    shake = 1.5 * v["vibration"]
    result, found = {}, {}
    for name, sign in (("highest", 1.0), ("lowest", -1.0)):
        weight = [(sign * x, f) for x, f in lasting]
        still = sum(x * f if x > 0.0 else x for x, f in weight)
        live = sum(max(sign * x, 0.0) * f for x, f in changing)
        others = live + shake
        if turbine and still > others:
            still = sum(x * 1.35 if x > 0.0 else x for x, _ in weight)
        plain = sum(x * f if x > 0.0 else x for x, f in weight)
        cases = {
            "basic": still + others,
            "erection": plain + (1.5 if turbine else 1.4) * max(sign * v["erection_load"], 0.0),
            "accidental": plain + live + 0.25 * shake + v["short_circuit"],
            "seismic": plain + live + 0.25 * shake + 1.3 * v["earthquake"],
        }
        found[name] = sign * max(cases.values())
        result |= {f"{k}_{name}": sign * cases[k] for k in _CASES}
    extra = {}
    if v["motor_power"] is not None:
        if v["motor_speed"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: motor_power needs motor_speed.", hint="The moment is 70·P/n.")
        extra["short_circuit_moment"] = 70.0 * v["motor_power"] / v["motor_speed"]
        if v["force_spacing"] is not None:
            extra["short_circuit_force"] = 2.0 * extra["short_circuit_moment"] / v["force_spacing"]
    if v["condenser_area"] is not None:
        extra["vacuum_force"] = 100.0 * v["condenser_area"]
    return found | result | extra


register(
    Calculation(
        id=CALC_ID,
        name="Load combinations for a turbine or compressor frame foundation (GB 50040)",
        version="1.0.0",
        summary="Design values of the bending moment in a frame foundation from weight, machine, vibration, erection, temperature, vacuum, short circuit and earthquake, with the short-circuit and vacuum loads, to GB 50040-2020, 4.1.9, 4.1.19 to 4.1.22 and 4.2.9 to 4.2.11.",
        keywords=(
            "压缩机基础荷载组合",
            "压缩机基础要考虑的荷载",
            "load combination",
            "turbine foundation",
            "compressor foundation",
            "short-circuit moment",
            "condenser vacuum",
            "erection load",
            "temperature",
            "partial factor",
            "GB 50040",
            "荷载组合",
            "分项系数",
            "短路力矩",
            "凝汽器真空吸力",
            "安装荷载",
            "温差",
            "框架式基础",
            "偶然组合",
        ),
        inputs=(
            Param("machine", "Machine on the frame.", kind="choice", choices=("turbine_generator", "compressor")),
            Param(
                "permanent",
                "Moment from the weight of the foundation and all permanent load except the machine. Positive or negative.",
                unit="kN*m",
                symbol="M_G",
            ),
            Param(
                "machine_weight",
                "Moment from the weight of machine, equipment and pipes.",
                unit="kN*m",
                symbol="M_m",
                default=0.0,
                default_reason="the machine is included in permanent",
            ),
            zero(
                "vibration",
                "Size of the moment from the vibration force or its equivalent load, in one direction. It acts both ways.",
                "kN*m",
                "M_v",
                "no vibration",
            ),
            Param(
                "operating_load",
                "Moment from the live load in operation, for a compressor usually 4 kN/m².",
                unit="kN*m",
                symbol="M_q",
                default=0.0,
                default_reason="no live load",
            ),
            Param(
                "erection_load",
                "Moment from the live load while the machine is set up, for a compressor usually 10 kN/m².",
                unit="kN*m",
                symbol="M_e",
                default=0.0,
                default_reason="no load from erection",
            ),
            Param(
                "vacuum",
                "Moment from the vacuum pull of the condenser.",
                unit="kN*m",
                symbol="M_a",
                default=0.0,
                default_reason="no condenser hangs on the frame",
            ),
            Param(
                "temperature",
                "Moment from the temperature difference.",
                unit="kN*m",
                symbol="M_T",
                default=0.0,
                default_reason="no effect of temperature",
            ),
            zero(
                "short_circuit",
                "Size of the moment from a short circuit, with its dynamic factor 2.",
                "kN*m",
                "M_k",
                "no short circuit",
            ),
            zero("earthquake", "Size of the moment from the earthquake.", "kN*m", "M_E", "no earthquake"),
            positive(
                "motor_power", "Power of a synchronous motor, to estimate its short-circuit moment.", "kW", "P", False
            ),
            positive("motor_speed", "Speed of the motor.", "rpm", "n", False),
            positive("force_spacing", "Distance between the two forces of the short circuit.", "m", "l", False),
            positive(
                "condenser_area",
                "Section of the opening between condenser and turbine, to estimate the vacuum pull.",
                "m**2",
                "A_t",
                False,
            ),
        ),
        outputs=(
            Output("highest", "Highest design moment.", "kN*m", "M_max"),
            Output("lowest", "Lowest design moment.", "kN*m", "M_min"),
            Output("basic_highest", "Basic combination in operation, highest value.", "kN*m", "M_b1"),
            Output("erection_highest", "Combination for erection, highest value.", "kN*m", "M_e1"),
            Output("accidental_highest", "Accidental combination, highest value.", "kN*m", "M_a1"),
            Output("seismic_highest", "Seismic combination, highest value.", "kN*m", "M_s1"),
            Output("basic_lowest", "Basic combination in operation, lowest value.", "kN*m", "M_b2"),
            Output("erection_lowest", "Combination for erection, lowest value.", "kN*m", "M_e2"),
            Output("accidental_lowest", "Accidental combination, lowest value.", "kN*m", "M_a2"),
            Output("seismic_lowest", "Seismic combination, lowest value.", "kN*m", "M_s2"),
            Output("short_circuit_moment", "Short-circuit moment of a synchronous motor.", "kN*m", "M_0"),
            Output("short_circuit_force", "Force on the foundation from the short circuit.", "kN", "F_0"),
            Output("vacuum_force", "Vacuum pull of the condenser.", "kN", "F_a"),
        ),
        formulas=(
            "basic: M = γ_G·M_G + γ_m·M_m + γ_a·(M_a + M_T) + 1.5·M_q + 1.5·M_v",
            "erection: M = γ_G·M_G + γ_m·M_m + γ_e·M_e",
            "accidental: M = γ_G·M_G + γ_m·M_m + γ_a·(M_a + M_T) + 1.5·M_q + 0.25·1.5·M_v + 1.0·M_k",
            "seismic: M = γ_G·M_G + γ_m·M_m + γ_a·(M_a + M_T) + 1.5·M_q + 0.25·1.5·M_v + 1.3·M_E",
            "turbine: γ_G = γ_m = γ_a = 1.3, γ_e = 1.5; γ_G = γ_m = 1.35 when the weight gives the larger part of the basic combination",
            "compressor: γ_G = 1.3, γ_m = γ_a = 1.5, γ_e = 1.4",
            "weight that helps: γ = 1.0; other loads that help: 0",
            "M_0 = 70·P/n, F_0 = 2·M_0/l, F_a = 100·A_t",
        ),
        assumptions=(
            "Vibration, short circuit and earthquake act both ways. Each combination is worked out for the highest and for the lowest moment.",
            "The frame is elastic, so the moments of the single loads add up.",
        ),
        limitations=(
            SCOPE,
            "The standard does not give smaller partial factors for the accidental combination. The factors of the table are used there too, on the safe side.",
            "4.1.22 names no live load in operation for turbines; it is added when you enter it.",
            "Shear or axial force can be combined in the same way: enter the values as if they were moments.",
            "Without data the temperature difference between the faces of a beam is 15 to 20 °C, and between top slab and column base 20 °C (4.1.19).",
            "Vacuum pull is zero when condenser and turbine are joined rigidly. The values of the maker come first for all machine loads.",
        ),
        sources=(gb50040("4.1.9, 4.1.19 to 4.1.22 and 4.2.9 to 4.2.11", "Partial factors, loads and combinations."),),
        related=(
            "mechanical/C-8204",
            "mechanical/C-8201",
            "mechanical/C-8203",
            "mechanical/C-8202",
        ),
        formula=_formula,
    )
)
