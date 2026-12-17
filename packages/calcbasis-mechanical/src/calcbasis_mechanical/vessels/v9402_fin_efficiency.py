"""mechanical/V-9402 — fin efficiency of straight, pin and annular fins."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9402"

FIN_TYPES = ("straight", "pin", "annular")

FINS = Source(
    title="Fin efficiency of fins of uniform thickness (standard heat transfer theory, e.g. Incropera and "
    "DeWitt, chapter 3); Schmidt, Th. E., Heat transfer calculations for extended surfaces, Refrigerating "
    "Engineering 57 (1949), 351-357, for the annular fin",
    license_status="method_cited",
    note="Straight fin of rectangular profile and pin fin with the tip allowed for by a corrected length: "
    "η = tanh(m·L_c)/(m·L_c), with m = √(2h/(k·t)) and L_c = L + t/2 for the straight fin, m = √(4h/(k·d)) and "
    "L_c = L + d/4 for the pin. Annular (circular) fin: Schmidt's approximation η = tanh(m·r_i·φ)/(m·r_i·φ) "
    "with φ = (r_oc/r_i − 1)·[1 + 0.35·ln(r_oc/r_i)] and r_oc = r_o + t/2, in place of the exact solution in "
    "Bessel functions. The books and the paper were not read for this entry. Checked on 2026-12-17 against "
    "the exact annular-fin solution of the open-source ht library (fin_efficiency_Kern_Kraus): the "
    "approximation differed by 1.4 to 2.7 % in five fins with efficiencies above 0.5 and radius ratios up to 3.",
    url="https://ht.readthedocs.io/en/release/ht.air_cooler.html",
)


def schmidt_annular(h: float, k: float, t: float, r_i: float, r_o: float) -> tuple[float, float, float]:
    """(efficiency, m, m·r_i·φ) of an annular fin of thickness t between radii r_i and r_o, SI units."""
    m = math.sqrt(2.0 * h / (k * t))
    ratio = (r_o + t / 2.0) / r_i
    x = m * r_i * (ratio - 1.0) * (1.0 + 0.35 * math.log(ratio))
    return math.tanh(x) / x, m, x


def _formula(v, ctx):
    kind = v["fin_type"]
    h, k = v["heat_transfer_coefficient"], v["fin_conductivity"]

    def need(name: str) -> float:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a {kind} fin needs {name}.",
                hint="straight: fin_thickness and fin_height; pin: pin_diameter and fin_height; annular: "
                "fin_thickness, tube_outside_diameter and fin_outside_diameter.",
            )
        return v[name] / 1e3

    if kind == "straight":
        t, length = need("fin_thickness"), need("fin_height")
        m = math.sqrt(2.0 * h / (k * t))
        x = m * (length + t / 2.0)
        eta = math.tanh(x) / x
    elif kind == "pin":
        d, length = need("pin_diameter"), need("fin_height")
        m = math.sqrt(4.0 * h / (k * d))
        x = m * (length + d / 4.0)
        eta = math.tanh(x) / x
    else:
        t = need("fin_thickness")
        r_i, r_o = need("tube_outside_diameter") / 2.0, need("fin_outside_diameter") / 2.0
        if r_o <= r_i:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the fin outside diameter must be larger than the tube outside diameter.",
                hint="fin_outside_diameter is measured over the fin tips.",
            )
        eta, m, x = schmidt_annular(h, k, t, r_i, r_o)
        if (r_o + t / 2.0) / r_i > 3.0 or eta < 0.5:
            ctx.warn(
                "approximation_range",
                "Schmidt's approximation is used outside the range in which it was checked here (efficiency "
                "above 0.5, radius ratio up to 3); the error can exceed the 2 to 3 % found there.",
            )
    if eta < 0.6:
        ctx.warn(
            "low_fin_efficiency",
            f"The fin efficiency is {eta:.2f}: the outer part of the fin transfers little heat. A shorter, "
            "thicker or more conductive fin uses the material better.",
        )
    out = {"fin_efficiency": eta, "fin_parameter": m, "fin_number": x}
    if v["fin_area_fraction"] is not None:
        out["surface_efficiency"] = 1.0 - v["fin_area_fraction"] * (1.0 - eta)
    return out


def _length(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Fin efficiency (straight, pin and annular fins)",
        version="1.0.0",
        summary=(
            "Efficiency of a fin of uniform thickness: a straight rectangular fin, a cylindrical pin, or an "
            "annular fin on a tube (Schmidt's approximation), from the film coefficient, the fin "
            "conductivity and the fin dimensions; and the efficiency of the whole finned surface."
        ),
        keywords=(
            "fin efficiency",
            "extended surface",
            "annular fin",
            "circular fin",
            "pin fin",
            "straight fin",
            "finned tube",
            "surface efficiency",
            "翅片效率",
            "肋效率",
            "环形翅片",
            "直肋",
            "针肋",
            "翅片管",
            "肋片",
        ),
        inputs=(
            Param("fin_type", "Shape of the fin.", kind="choice", choices=FIN_TYPES),
            Param(
                "heat_transfer_coefficient",
                "Film coefficient on the fin surface.",
                unit="W/(m**2*K)",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fin_conductivity",
                "Thermal conductivity of the fin material (aluminium about 200, carbon steel about 50, copper "
                "about 380 W/(m·K)). No default.",
                unit="W/(m*K)",
                symbol="k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _length("fin_thickness", "Thickness of the fin (straight and annular).", "t"),
            _length("fin_height", "Height of the fin from base to tip (straight and pin).", "L"),
            _length("pin_diameter", "Diameter of the pin (pin).", "d"),
            _length(
                "tube_outside_diameter", "Diameter at the base of the fin, the tube outside diameter (annular).", "d_o"
            ),
            _length("fin_outside_diameter", "Diameter over the fin tips (annular).", "d_f"),
            Param(
                "fin_area_fraction",
                "Fin area over total outside area, fins plus bare tube between them (optional; gives the "
                "surface efficiency).",
                unit="1",
                symbol="A_f/A",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output(
                "fin_efficiency",
                "Heat transferred by the fin over that of a fin entirely at base temperature.",
                "1",
                "η_f",
            ),
            Output(
                "surface_efficiency", "Efficiency of the whole finned surface (with fin_area_fraction).", "1", "η_o"
            ),
            Output("fin_parameter", "Fin parameter m.", "1/m", "m", intermediate=True),
            Output("fin_number", "Argument of the hyperbolic tangent, m·L_c or m·r_i·φ.", "1", "X", intermediate=True),
        ),
        formulas=(
            "η_f = tanh(X)/X",
            "X = m·(L + t/2), m = √[2·h/(k·t)]   (straight fin)",
            "X = m·(L + d/4), m = √[4·h/(k·d)]   (pin fin)",
            "X = m·r_i·φ, φ = (r_oc/r_i − 1)·[1 + 0.35·ln(r_oc/r_i)], r_oc = d_f/2 + t/2, r_i = d_o/2   (annular fin)",
            "η_o = 1 − (A_f/A)·(1 − η_f)",
        ),
        assumptions=(
            "One-dimensional conduction along the fin, uniform film coefficient and fluid temperature, "
            "constant conductivity, perfect contact at the base.",
            "The heat loss from the tip is allowed for by the corrected length.",
        ),
        limitations=(
            "Tapered, triangular and parabolic profiles, plate fins around several tubes, and wet fins "
            "(dehumidifying coils) are not covered.",
            "A contact resistance between a wrapped or tension-wound fin and the tube lowers the "
            "performance further and is not included.",
        ),
        sources=(FINS,),
        related=("mechanical/V-9008", "mechanical/V-9004", "mechanical/V-9012"),
        formula=_formula,
    )
)
