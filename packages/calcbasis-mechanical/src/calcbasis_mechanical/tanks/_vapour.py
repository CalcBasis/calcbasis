"""Vapour pressure and tank temperatures of AP-42, Section 7.1, shared by T-8101 to T-8104.

AP-42 works in ft, psi and degrees Rankine. The helpers here do the same, so that the constants stay as printed.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ._common import positive

FT = 0.3048
PSI = 6.894757293168361  # kPa
LB = 0.45359237  # kg
BTU_FT2 = 0.0113565282686  # MJ/m² in one Btu/ft²
MMHG = 14.695948775 / 760.0  # psi in one mm of mercury
WHITE = "white paint in average condition (AP-42, 7.1.3.1.1)"
URL = "https://www.epa.gov/system/files/documents/2026-08/c7s1_2026.pdf"


def ap42(section: str, note: str) -> Source:
    return Source(
        title="AP-42, Compilation of Air Pollutant Emission Factors, Section 7.1, Organic Liquid Storage Tanks, June 2026",
        publisher="U.S. Environmental Protection Agency",
        license_status="public_domain",
        year=2026,
        section=section,
        url=URL,
        note=note,
    )


def rankine(celsius: float) -> float:
    return (celsius + 273.15) * 1.8


def celsius(rankine_: float) -> float:
    return rankine_ / 1.8 - 273.15


# Vapour pressure -----------------------------------------------------------------------------------------------------

LIQUID = Param(
    "liquid",
    "How the vapour pressure is known: refined stock or crude oil by its Reid vapour pressure, constants A and B, or a list of chemicals with Antoine constants.",
    kind="choice",
    choices=("refined_rvp", "crude_rvp", "constants", "chemicals"),
)
LIQUID_INPUTS = (
    LIQUID,
    positive(
        "reid_vapor_pressure",
        "Reid vapour pressure of the refined stock or crude oil.",
        "kPa",
        "RVP",
        required=False,
        hard_max=200.0,
    ),
    Param(
        "distillation_slope",
        "Refined stock: rise of the ASTM D86 temperature for each volume percent, at 10 percent evaporated.",
        unit="delta_degC",
        symbol="S",
        default=3.0 / 1.8,
        default_reason="3.0 °F per percent, motor gasoline in AP-42; naphtha has 2.5 to 3.5 °F",
        hard_min=0.0,
        hard_max=4.0 / 1.8 * (1.0 + 1e-9),
    ),
    Param("constant_a", "Constant A of ln P = A − B/T, with P in psi.", symbol="A", required=False),
    positive("constant_b", "Constant B of ln P = A − B/T, as an absolute temperature.", "K", "B", required=False),
    Param(
        "components",
        "Chemicals in the liquid, one row for each. One row is a pure chemical.",
        kind="table",
        required=False,
        min_rows=1,
        max_rows=40,
        fields=(
            positive("amount", "Mass fraction, or mass in any one unit.", None, "w_i"),
            positive("molar_mass", "Molar mass.", "g/mol", "M_i"),
            Param("antoine_a", "Antoine constant A for log10, mm Hg and °C.", symbol="A_i"),
            positive("antoine_b", "Antoine constant B, in °C.", None, "B_i"),
            Param("antoine_c", "Antoine constant C, in °C.", symbol="C_i"),
        ),
    ),
)
VAPOR_MASS = positive(
    "vapor_molar_mass",
    "Molar mass of the vapour. A list of chemicals gives it; otherwise it is needed (gasoline: 62 to 68).",
    "g/mol",
    "M_V",
    required=False,
    hard_max=1000.0,
)


def _need(calc_id: str, v: dict, liquid: str, *names: str) -> None:
    missing = [name for name in names if v[name] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{calc_id}: {liquid} needs {', '.join(missing)}.",
            hint="Give it or choose another liquid.",
        )


class Liquid:
    """Vapour pressure in psi at a temperature in degrees Rankine."""

    def __init__(self, calc_id: str, v: dict):
        self.calc_id, self.kind = calc_id, v["liquid"]
        self.a = self.b = None
        if self.kind in ("refined_rvp", "crude_rvp"):
            _need(calc_id, v, self.kind, "reid_vapor_pressure")
            rvp, crude = v["reid_vapor_pressure"] / PSI, self.kind == "crude_rvp"
            low, high = (2.0, 15.0) if crude else (1.0, 20.0)
            if not low * (1.0 - 1e-6) <= rvp <= high * (1.0 + 1e-6):
                raise CalcError(
                    "out_of_scope",
                    f"{calc_id}: the equation holds for Reid vapour pressures of {low * PSI:.3g} to {high * PSI:.4g} kPa.",
                    hint="Use measured constants A and B for this stock.",
                )
            log = math.log(rvp)
            if crude:
                self.a, self.b = 12.82 - 0.9672 * log, 7261.0 - 1216.0 * log
            else:
                root = math.sqrt(v["distillation_slope"] * 1.8)
                self.a = 15.64 - 1.854 * root - (0.8741 - 0.3280 * root) * log
                self.b = 8742.0 - 1042.0 * root - (1049.0 - 179.4 * root) * log
        elif self.kind == "constants":
            _need(calc_id, v, self.kind, "constant_a", "constant_b")
            self.a, self.b = v["constant_a"], v["constant_b"] * 1.8
        else:
            _need(calc_id, v, self.kind, "components")
            self.rows = v["components"]
            moles = [row["amount"] / row["molar_mass"] for row in self.rows]
            self.x = [n / sum(moles) for n in moles]

    def partial(self, t: float) -> list[float]:
        out = []
        for x, row in zip(self.x, self.rows, strict=True):
            below = celsius(t) + row["antoine_c"]
            if below <= 0.0:
                raise CalcError(
                    "out_of_scope",
                    f"{self.calc_id}: the Antoine equation has no value at {celsius(t):.4g} °C.",
                    hint="Check the constants: they must be for log10, mm Hg and °C.",
                )
            exponent = row["antoine_a"] - row["antoine_b"] / below
            if exponent > 9.0:
                raise CalcError(
                    "invalid_value",
                    f"{self.calc_id}: the Antoine constants give an impossible pressure.",
                    hint="Check the constants: they must be for log10, mm Hg and °C.",
                )
            out.append(x * 10.0**exponent * MMHG)
        return out

    def pressure(self, t: float) -> float:
        if self.a is None:
            return sum(self.partial(t))
        exponent = self.a - self.b / t
        if exponent > 15.0:
            raise CalcError(
                "invalid_value",
                f"{self.calc_id}: the constants A and B give an impossible pressure.",
                hint="Check them: P in psi, ln, B as an absolute temperature.",
            )
        return math.exp(exponent)

    def vapor_mass(self, t: float, given: float | None) -> float:
        if given is not None:
            return given
        if self.a is not None:
            raise CalcError(
                "missing_input",
                f"{self.calc_id}: this liquid needs vapor_molar_mass.",
                hint="AP-42, Table 7.1-2 lists it for petroleum liquids. For gasoline, 66 g/mol may be assumed.",
            )
        parts = self.partial(t)
        return sum(p * row["molar_mass"] for p, row in zip(parts, self.rows, strict=True)) / sum(parts)

    def warn(self, ctx, t: float) -> None:
        f = t - 459.67
        top = {"refined_rvp": 120.0, "crude_rvp": 140.0}.get(self.kind)
        if top is not None and not -1e-6 <= f <= top + 1e-6:
            ctx.warn(
                "outside_chart",
                f"The equation was fitted to a chart from -18 °C to {(top - 32.0) / 1.8:.0f} °C. This temperature is outside.",
            )
        if self.kind == "crude_rvp" and self.pressure(t) > 3.6:
            ctx.warn(
                "crude_reads_high",
                "AP-42 says that this equation gives too high values for crude oil. Above 24.8 kPa, measure it by ASTM D6377.",
            )


# Temperatures --------------------------------------------------------------------------------------------------------


def _air(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="degC", symbol=symbol, hard_min=-90.0, hard_max=70.0)


def _absorptance(part: str, symbol: str) -> Param:
    return Param(
        f"{part}_absorptance",
        f"Solar absorptance of the {part} surface (AP-42, Table 7.1-6).",
        symbol=symbol,
        default=0.25,
        default_reason=WHITE,
        hard_min=0.0,
        hard_max=1.0,
    )


WEATHER = (
    _air("max_air_temperature", "Average daily maximum of the air temperature.", "T_AX"),
    _air("min_air_temperature", "Average daily minimum of the air temperature.", "T_AN"),
    Param(
        "insolation",
        "Average daily solar energy on a horizontal surface.",
        unit="MJ/(m**2*day)",
        symbol="I",
        hard_min=0.0,
        hard_max=45.0,
    ),
    _absorptance("roof", "α_R"),
    _absorptance("shell", "α_S"),
    Param(
        "bulk_temperature",
        "Average temperature of the liquid bulk. Needed for insulated tanks; otherwise estimated if not given.",
        unit="degC",
        symbol="T_B",
        required=False,
        hard_min=-90.0,
        hard_max=300.0,
    ),
)
INSULATED = ("shell_insulated", "insulated")


def temperatures(calc_id: str, v: dict, tank: str, ratio: float) -> dict[str, float | None]:
    """Temperatures in degrees Rankine. ``ratio`` is shell height over diameter.

    ``tank``: uninsulated, shell_insulated, insulated, horizontal, internal_floating, external_pontoon, external_double.
    """
    high, low = rankine(v["max_air_temperature"]), rankine(v["min_air_temperature"])
    if high < low:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the daily maximum is below the minimum.",
            hint="Swap the two air temperatures.",
        )
    air, swing = (high + low) / 2.0, high - low
    sun = v["insolation"] / BTU_FT2
    roof, shell = v["roof_absorptance"] * sun, v["shell_absorptance"] * sun
    bulk = None if v["bulk_temperature"] is None else rankine(v["bulk_temperature"])
    if bulk is None:
        if tank in INSULATED:
            raise CalcError(
                "missing_input",
                f"{calc_id}: an insulated tank needs bulk_temperature.",
                hint="AP-42 has no estimate for it. Use the storage temperature.",
            )
        if tank == "external_pontoon":
            bulk = air + (0.71 * roof + 0.485 * ratio * shell) / (170.0 * ratio + 57.0)
        elif tank == "external_double":
            bulk = air + (0.39 * roof + 0.485 * ratio * shell) / (170.0 * ratio + 45.0)
        else:
            bulk = air + 0.003 * shell
    vapor = vapor_swing = None
    if tank == "uninsulated":
        k = 4.4 * ratio + 3.8
        surface = (0.5 - 0.8 / k) * air + (0.5 + 0.8 / k) * bulk + (0.021 * roof + 0.013 * ratio * shell) / k
        k = 2.2 * ratio + 1.9
        vapor = ((2.2 * ratio + 1.1) * air + 0.8 * bulk + 0.021 * roof + 0.013 * ratio * shell) / k
        vapor_swing = (1.0 - 0.8 / k) * swing + (0.042 * roof + 0.026 * ratio * shell) / k
    elif tank == "horizontal":
        surface = 0.4 * air + 0.6 * bulk + 0.005 * shell
        vapor = 0.7 * air + 0.3 * bulk + 0.009 * shell
        vapor_swing = 0.7 * swing + 0.02 * shell
    elif tank == "shell_insulated":
        surface = 0.3 * air + 0.7 * bulk + 0.005 * roof
        vapor = 0.6 * air + 0.4 * bulk + 0.01 * roof
        vapor_swing = 0.6 * swing + 0.02 * roof
    elif tank == "insulated":
        surface, vapor, vapor_swing = bulk, bulk, 0.0
    elif tank == "internal_floating":
        surface = (
            (2.86 * ratio + 1.43) * air + (3.52 * ratio + 3.79) * bulk + 0.027 * roof + 0.017 * ratio * shell
        ) / (6.38 * ratio + 5.22)
    elif tank == "external_pontoon":
        surface = 0.7 * air + 0.3 * bulk + 0.008 * roof
    else:
        surface = 0.3 * air + 0.7 * bulk + 0.009 * roof
    return {"air": air, "bulk": bulk, "surface": surface, "vapor": vapor, "swing": vapor_swing}
