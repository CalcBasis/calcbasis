"""mechanical/V-9504 — Colburn and friction factors of offset strip fins (Manglik and Bergles)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .v9102_tube_side_coefficient import VISCOSITY

CALC_ID = "mechanical/V-9504"

MANGLIK = Source(
    title="Manglik, R. M., Bergles, A. E., Heat transfer and pressure drop correlations for the rectangular "
    "offset strip fin compact heat exchanger, Experimental Thermal and Fluid Science 10 (1995), 171-180",
    license_status="method_cited",
    note="One continuous correlation each for the Colburn factor j and the Fanning friction factor f through "
    "the laminar, transition and turbulent ranges, with the hydraulic diameter "
    "D_h = 4·s·h·l/[2·(s·l + h·l + t·h) + t·s]. The paper was not read. Both equations with all constants "
    "were read on 2026-12-17 as quoted in a 2024 open-access article in Applied Thermal Engineering (copy "
    "in the University of Modena repository, equations 19 and 39); the j equation, the hydraulic diameter "
    "and the Reynolds range 120 to 10 000 were also read in the table of earlier correlations of an arXiv "
    "preprint (2204.09605), with the same constants. No worked example with numbers was found, so the "
    "verification cases are hand calculations from these equations. The correlations rest on air data "
    "(Pr about 0.7); other Prandtl numbers enter only through j = St·Pr^(2/3). Plain and louvred fins are "
    "not included.",
    url="https://arxiv.org/abs/2204.09605",
)

RE_MIN, RE_MAX = 120.0, 1.0e4


def hydraulic_diameter(s: float, h: float, t: float, length: float) -> float:
    return 4.0 * s * h * length / (2.0 * (s * length + h * length + t * h) + t * s)


def factors(re: float, alpha: float, delta: float, gamma: float) -> tuple[float, float]:
    """(j, Fanning f)."""
    j = (
        0.6522
        * re**-0.5403
        * alpha**-0.1541
        * delta**0.1499
        * gamma**-0.0678
        * (1.0 + 5.269e-5 * re**1.340 * alpha**0.504 * delta**0.456 * gamma**-1.055) ** 0.1
    )
    f = (
        9.6243
        * re**-0.7422
        * alpha**-0.1856
        * delta**0.3053
        * gamma**-0.2659
        * (1.0 + 7.669e-8 * re**4.429 * alpha**0.920 * delta**3.767 * gamma**0.236) ** 0.1
    )
    return j, f


def _formula(v, ctx):
    s, h, t, length = v["fin_spacing"], v["fin_height"], v["fin_thickness"], v["strip_length"]
    g, mu, cp, pr, rho = (
        v["mass_velocity"],
        v["dynamic_viscosity"] * 1.0e-3,
        v["specific_heat"],
        v["prandtl_number"],
        v["density"],
    )
    dh = hydraulic_diameter(s, h, t, length)
    re = g * dh * 1.0e-3 / mu
    j, f = factors(re, s / h, t / length, t / s)
    if not RE_MIN <= re <= RE_MAX:
        ctx.warn(
            "reynolds_outside_correlation",
            f"Re = {re:.0f} is outside 120 to 10 000, the range of the data behind the correlation.",
        )
    return {
        "heat_transfer_coefficient": j * g * cp / pr ** (2.0 / 3.0),
        "pressure_gradient": 2.0 * f * g * g / (rho * dh * 1.0e-3),
        "colburn_factor": j,
        "friction_factor": f,
        "reynolds_number": re,
        "hydraulic_diameter": dh,
    }


def _length(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Offset strip fin heat transfer and friction (Manglik-Bergles)",
        version="1.0.0",
        summary=(
            "Colburn factor j and Fanning friction factor f of a rectangular offset strip (serrated) fin "
            "surface by the Manglik and Bergles correlations, with the film coefficient and the pressure "
            "gradient for a given mass velocity."
        ),
        keywords=(
            "offset strip fin",
            "serrated fin",
            "plate-fin heat exchanger",
            "Colburn j factor",
            "Manglik Bergles",
            "compact heat exchanger friction factor",
            "锯齿翅片",
            "错位翅片",
            "板翅式换热器",
            "传热因子",
            "摩擦因子",
        ),
        inputs=(
            _length("fin_spacing", "Clear spacing between adjacent fins (fin pitch less fin thickness).", "s"),
            _length("fin_height", "Clear height of the passage (plate spacing less fin thickness).", "h"),
            _length("fin_thickness", "Fin metal thickness.", "t"),
            _length("strip_length", "Length of one strip in the flow direction.", "l"),
            Param(
                "mass_velocity",
                "Mass flow over the free-flow area of the passages.",
                unit="kg/(m**2*s)",
                symbol="G",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            VISCOSITY,
            Param(
                "specific_heat",
                "Specific heat of the fluid.",
                unit="J/(kg*K)",
                symbol="c_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "prandtl_number",
                "Prandtl number of the fluid.",
                unit="1",
                symbol="Pr",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.5,
                soft_max=15.0,
            ),
            Param(
                "density",
                "Mean density of the fluid, for the pressure gradient.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("heat_transfer_coefficient", "Film coefficient on the fin surface.", "W/(m**2*K)", "h_c"),
            Output("pressure_gradient", "Friction pressure drop per length of core.", "Pa/m", "ΔP/L"),
            Output("colburn_factor", "Colburn factor j = St·Pr^(2/3).", "1", "j"),
            Output("friction_factor", "Fanning friction factor.", "1", "f"),
            Output("reynolds_number", "Reynolds number on the hydraulic diameter.", "1", "Re", intermediate=True),
            Output("hydraulic_diameter", "Hydraulic diameter of the correlation.", "mm", "D_h", intermediate=True),
        ),
        formulas=(
            "D_h = 4·s·h·l/[2·(s·l + h·l + t·h) + t·s], Re = G·D_h/μ, α = s/h, δ = t/l, γ = t/s",
            "j = 0.6522·Re^(−0.5403)·α^(−0.1541)·δ^(0.1499)·γ^(−0.0678)·[1 + 5.269×10⁻⁵·Re^(1.340)·α^(0.504)·δ^(0.456)·γ^(−1.055)]^0.1",
            "f = 9.6243·Re^(−0.7422)·α^(−0.1856)·δ^(0.3053)·γ^(−0.2659)·[1 + 7.669×10⁻⁸·Re^(4.429)·α^(0.920)·δ^(3.767)·γ^(0.236)]^0.1",
            "h_c = j·G·c_p/Pr^(2/3), ΔP/L = 2·f·G²/(ρ·D_h)",
        ),
        assumptions=(
            "Rectangular strips offset by half a pitch; properties at the mean temperature.",
            "The fin efficiency is applied separately (V-9505).",
        ),
        limitations=(
            "Core friction only; entrance, exit and acceleration losses are not included.",
            "The correlation fits its air data within about 20 %; burrs and brazing fillets shift real surfaces.",
            "Plain and louvred fins are not covered.",
        ),
        sources=(MANGLIK,),
        related=("mechanical/V-9505", "mechanical/V-9004", "mechanical/V-9006"),
        formula=_formula,
    )
)
