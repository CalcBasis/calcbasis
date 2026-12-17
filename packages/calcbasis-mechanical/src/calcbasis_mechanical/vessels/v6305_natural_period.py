"""mechanical/V-6305 — fundamental period of a vertical vessel or column of uniform or stepped section."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6305"
POINTS = 200  # integration intervals per section

THEORY = Source(
    title="Fundamental bending mode of a cantilever beam with distributed mass: Euler-Bernoulli beam theory, "
    "Rayleigh's quotient with successive approximation of the mode shape (Stodola's method)",
    license_status="public_domain",
    note="For a uniform cantilever the first natural frequency is ω = 3.5160·√(E·I/(m'·H⁴)), that is "
    "T = 1.787·H²·√(m'/(E·I)), with m' the mass per length; found in every vibration text. For sections that "
    "change over the height the mode shape is found by repeating: load the beam with the inertia forces of "
    "the current shape, compute the deflection, normalise; the ratio of the two shapes converges to ω². "
    "The tower codes (for example NB/T 47041) give closed forms of the same theory, which were not read.",
)


def _deflection(shape, mass, stations, stiffness):
    """Deflection of a cantilever fixed at station 0 under the load mass·shape (trapezoidal integration)."""
    n = len(stations)
    shear = [0.0] * n
    moment = [0.0] * n
    for i in range(n - 2, -1, -1):
        dx = stations[i + 1] - stations[i]
        shear[i] = shear[i + 1] + 0.5 * (mass[i][1] * shape[i] + mass[i + 1][0] * shape[i + 1]) * dx
    for i in range(n - 2, -1, -1):
        dx = stations[i + 1] - stations[i]
        moment[i] = moment[i + 1] + 0.5 * (shear[i] + shear[i + 1]) * dx
    slope = [0.0] * n
    y = [0.0] * n
    for i in range(1, n):
        dx = stations[i] - stations[i - 1]
        k0, k1 = moment[i - 1] / stiffness[i - 1][1], moment[i] / stiffness[i][0]
        slope[i] = slope[i - 1] + 0.5 * (k0 + k1) * dx
        y[i] = y[i - 1] + 0.5 * (slope[i - 1] + slope[i]) * dx
    return y


def fundamental_frequency(sections, modulus: float) -> tuple[float, float]:
    """(ω in rad/s, total height) for sections [(length m, D_o m, t m, mass kg)] listed from the base up."""
    stations, mass, stiffness = [0.0], [], []
    for length, d_o, t, m in sections:
        d_i = d_o - 2.0 * t
        ei = modulus * math.pi / 64.0 * (d_o**4 - d_i**4)
        per_length = m / length
        start = stations[-1]
        for j in range(POINTS + 1):
            if j > 0:
                stations.append(start + length * j / POINTS)
            # (stiffness seen from below, from above) and (mass below, above) at a station
            if j == 0 and stiffness:
                stiffness[-1] = (stiffness[-1][0], ei)
                mass[-1] = (mass[-1][0], per_length)
            else:
                stiffness.append((ei, ei))
                mass.append((per_length, per_length))
    shape = [(x / stations[-1]) ** 2 for x in stations]
    omega2 = 0.0
    for _ in range(60):
        y = _deflection(shape, mass, stations, stiffness)  # inertia load for unit ω²
        new = 1.0 / y[-1]
        shape = [value * new for value in y]
        if abs(new - omega2) <= 1e-12 * new:
            omega2 = new
            break
        omega2 = new
    return math.sqrt(omega2), stations[-1]


def _formula(v, ctx):
    sections = []
    for i, row in enumerate(v["sections"], start=1):
        d_o, t = row["outside_diameter"] / 1e3, row["thickness"] / 1e3
        if 2.0 * t >= d_o:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: section {i}: a wall of {t * 1e3:g} mm does not fit a diameter of {d_o * 1e3:g} mm.",
                hint="thickness is one wall.",
            )
        sections.append((row["length"], d_o, t, row["mass"]))
    modulus = v["elastic_modulus"] * 1e6
    omega, height = fundamental_frequency(sections, modulus)
    period = 2.0 * math.pi / omega
    total = sum(s[3] for s in sections)
    slender = height / max(s[1] for s in sections)
    if slender < 5.0:
        ctx.warn(
            "squat_vessel",
            f"Height over diameter is {slender:.1f}; below about 5 shear deformation and the flexibility of "
            "the base matter and the real period is longer than this bending-beam value.",
        )
    return {
        "natural_period": period,
        "natural_frequency": 1.0 / period,
        "total_height": height,
        "total_mass": total,
        "angular_frequency": omega,
        "slenderness": slender,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Natural period of a vertical vessel (uniform or stepped)",
        version="1.0.0",
        summary=(
            "Fundamental period and frequency of a vertical vessel, column or stack fixed at its base, from "
            "the height, diameter, thickness and mass of each section, for wind and seismic load "
            "calculations."
        ),
        keywords=(
            "natural period",
            "natural frequency",
            "tower vibration",
            "fundamental period",
            "column period",
            "cantilever frequency",
            "自振周期",
            "基本自振周期",
            "塔器",
            "固有频率",
            "塔式容器",
        ),
        inputs=(
            Param(
                "sections",
                "Sections of constant diameter, thickness and mass per length, listed from the base upwards.",
                kind="table",
                fields=(
                    Param("length", "Height of the section.", unit="m", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "outside_diameter",
                        "Outside diameter of the shell or skirt.",
                        unit="mm",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "thickness",
                        "Shell thickness (corroded for the operating case).",
                        unit="mm",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "mass",
                        "Mass of the section with everything it carries: shell, internals, contents, "
                        "insulation, platforms.",
                        unit="kg",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=20,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the shell material at its temperature.",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=5.0e4,
                soft_max=2.2e5,
                range_reason="Metals lie between about 70 000 MPa (aluminium) and 210 000 MPa (steel).",
            ),
        ),
        outputs=(
            Output("natural_period", "Period of the first bending mode.", "s", "T_1"),
            Output("natural_frequency", "Frequency of the first bending mode.", "Hz", "f_1"),
            Output("total_height", "Height of all sections.", "m", "H"),
            Output("total_mass", "Mass of all sections.", "kg", "m"),
            Output("angular_frequency", "Angular frequency.", "rad/s", "ω", intermediate=True),
            Output("slenderness", "Height over the largest diameter.", "1", "H/D", intermediate=True),
        ),
        formulas=(
            "T_1 = 2·π/ω, f_1 = 1/T_1",
            "ω = 3.5160·√[E·I/(m'·H⁴)]   (uniform section, m' = m/H)",
            "I = π·(D_o⁴ − D_i⁴)/64",
            "E·I·y'' = M(x), ω² from the inertia load m'·ω²·y by successive approximation   (stepped section)",
        ),
        assumptions=(
            "Bending beam fixed rigidly at the base; the mass of each section spread evenly over its height.",
            "Linear elastic material with one modulus for all sections.",
        ),
        limitations=(
            "No shear deformation, no rotation of the foundation, no guyed or braced columns; all of these "
            "lengthen or change the period.",
            "Conical transitions must be replaced by a few short cylindrical sections.",
        ),
        sources=(THEORY,),
        related=("mechanical/V-1015",),
        formula=_formula,
    )
)
