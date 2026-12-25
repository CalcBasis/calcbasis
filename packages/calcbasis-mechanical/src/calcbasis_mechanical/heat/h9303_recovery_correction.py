"""mechanical/H-9303 — recovery correction of a temperature probe in fast gas."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import fraction, own, positive, scope_error, temperature
from ._sensors import nasa_probe

CALC_ID = "mechanical/H-9303"


PROBE_TESTS = nasa_probe(
    "Equations 1 and 2, tables III and IV",
    "Read for the correction of wedge probes at Mach 0.3, 0.6 and 0.9, here the mean of the sizes tested; between the "
    "Mach numbers the recovery factor is interpolated, which the report does not do.",
)
TOTAL = own(
    "Total, static and recovery temperature of an ideal gas",
    "Derived from the balance of energy of a stream of ideal gas.",
)
LOSS = {"nasa_bare": (0.0030, 0.0116, 0.0230), "nasa_shielded": (0.0010, 0.0020, 0.0030)}


def _recovery(probe: str, mach: float) -> float:
    """1 - r at the tested Mach numbers, straight between them."""
    points = []
    for m, loss in zip((0.3, 0.6, 0.9), LOSS[probe], strict=True):
        a = 0.2 * m**2  # the tests were made in air
        points.append((m, loss * (1.0 + a) / a))
    (m1, y1), (m2, y2) = points[:2] if mach <= 0.6 else points[1:]
    return 1.0 - (y1 + (y2 - y1) * (mach - m1) / (m2 - m1))


def _formula(v, ctx):
    if (v["mach"] is None) == (v["velocity"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: give mach or velocity.", hint="Give one of the two.")
    given = v["probe"] == "given"
    if given == (v["recovery_factor"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: recovery_factor belongs to probe given, and only to it.",
            hint="Give the factor, or choose a NASA probe.",
        )
    shown = v["indicated_temperature"] + 273.15
    if shown <= 0.0:
        raise scope_error(CALC_ID, "the probe is at absolute zero.", "Check the temperature.")
    half, constant = (v["heat_ratio"] - 1.0) / 2.0, v["heat_ratio"] * 8.314462618 / (v["molar_mass"] / 1000.0)

    def at(mach: float) -> tuple[float, float, float]:
        r = v["recovery_factor"] if given else _recovery(v["probe"], mach)
        static = shown / (1.0 + r * half * mach**2)
        return r, static, mach * math.sqrt(constant * static)

    mach, low, high = v["mach"], 0.0 if given else 0.3, 1.0 if given else 0.9
    if mach is None:
        if not at(low)[2] <= v["velocity"] <= at(high)[2]:
            raise scope_error(
                CALC_ID, f"the speed is outside Mach {low:g} to {high:g}.", "Check speed, temperature and gas."
            )
        for _ in range(100):
            mach = (low + high) / 2.0
            low, high = (mach, high) if at(mach)[2] < v["velocity"] else (low, mach)
    elif not low <= mach <= high:
        raise scope_error(CALC_ID, "the probes were measured at Mach 0.3 to 0.9.", "Give a recovery factor.")
    r, static, velocity = at(mach)
    total = static * (1.0 + half * mach**2)
    return {
        "total_temperature": total - 273.15,
        "static_temperature": static - 273.15,
        "correction": total - shown,
        "correction_factor": (total - shown) / total,
        "used_recovery": r,
        "mach_number": mach,
        "gas_velocity": velocity,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Temperature probe in fast gas: recovery correction",
        version="1.0.0",
        summary=(
            "Total and static temperature of a fast gas stream from the reading of a probe, which stands between "
            "the two, with a recovery factor of the probe or the values NASA measured on wedge probes."
        ),
        keywords=(
            "recovery factor thermocouple",
            "total temperature probe",
            "stagnation temperature measurement",
            "static temperature from probe",
            "recovery correction",
            "high speed gas temperature",
            "恢复系数",
            "总温测量",
            "静温",
            "滞止温度",
            "高速气流测温",
            "总温探针",
        ),
        inputs=(
            temperature("indicated_temperature", "Temperature shown by the probe.", "t_i"),
            Param(
                "mach",
                "Mach number of the stream.",
                unit="1",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            positive("velocity", "Speed of the gas, in place of the Mach number.", "m/s", "V", required=False),
            Param(
                "probe",
                "Given recovery factor, or the wedge probes of the tests, bare or in a shield.",
                kind="choice",
                choices=("given", "nasa_bare", "nasa_shielded"),
                default="given",
                default_reason="factor of the probe in use",
            ),
            fraction("recovery_factor", "Recovery factor of the probe.", "r", required=False),
            Param(
                "heat_ratio",
                "Ratio of the specific heats of the gas.",
                unit="1",
                symbol="γ",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1.67,
                default=1.4,
                default_reason="air and other gases of two atoms, not too hot",
            ),
            positive("molar_mass", "Molar mass of the gas.", "g/mol", "M_g", default=28.96, default_reason="dry air"),
        ),
        outputs=(
            Output("total_temperature", "Total temperature.", "degC", "t_t"),
            Output("static_temperature", "Static temperature.", "degC", "t_s"),
            Output("correction", "Total temperature less that shown.", "K", "Δt"),
            Output("correction_factor", "Correction over the absolute total temperature.", "1", "Δ"),
            Output("used_recovery", "Recovery factor used.", "1", "r_u"),
            Output("mach_number", "Mach number.", "1", "M_a"),
            Output("gas_velocity", "Speed of the gas.", "m/s", "V_g"),
        ),
        formulas=(
            "T_t = T_s·(1 + a), a = (γ − 1)/2·M_a²",
            "T_i = T_s·(1 + r_u·a), Δt = T_t − T_i, Δ = Δt/T_t",
            "V_g = M_a·(γ·R·T_s/M_g)^0.5",
            "Δ = 0.0030, 0.0116, 0.0230 at M_a = 0.3, 0.6, 0.9 (nasa_bare)",
            "Δ = 0.0010, 0.0020, 0.0030 at M_a = 0.3, 0.6, 0.9 (nasa_shielded)",
            "r_u = 1 − Δ·(1 + a)/a, read between the Mach numbers",
        ),
        assumptions=(
            "The gas has constant specific heats, and the probe points into the stream.",
            "No heat leaves the probe by radiation or along its stem.",
        ),
        limitations=(
            (
                "The measured values scatter by 10 % at Mach 0.5 and 25 % at Mach 0.9 for the bare probes, by 40 % "
                "for the shielded ones; they are for a total pressure near 0.1 MPa."
            ),
            ("Junctions of other shapes have other recovery factors: take the value of the maker or of a calibration."),
            "Yaw of more than 30° for a bare and 10° for a shielded probe changes the reading.",
        ),
        sources=(
            PROBE_TESTS,
            TOTAL,
        ),
        related=(
            "mechanical/H-9301",
            "mechanical/H-9302",
            "mechanical/H-9304",
        ),
        formula=_formula,
    )
)
