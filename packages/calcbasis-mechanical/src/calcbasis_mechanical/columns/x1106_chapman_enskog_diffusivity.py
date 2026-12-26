"""mechanical/X-1106 — diffusion coefficient from kinetic theory."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import R_GAS, ZERO, own, positive, scope_error, temperature

CALC_ID = "mechanical/X-1106"


NEUFELD = Source(
    title="Empirical equations to calculate 16 of the transport collision integrals for the Lennard-Jones (12-6) potential",
    publisher="P. D. Neufeld, A. R. Janzen, R. A. Aziz, Journal of Chemical Physics 57, 1100-1102",
    year=1972,
    license_status="method_cited",
    url="https://doi.org/10.1063/1.1678363",
    note=("Constants checked against the documentation and the source code of the open-source library chemicals."),
)
BSL = Source(
    title="Transport Phenomena, 2nd edition",
    publisher="R. B. Bird, W. E. Stewart, E. N. Lightfoot, Wiley",
    year=2002,
    license_status="method_cited",
    note=("Estimates from the critical point, checked against the documentation of the open-source library chemicals."),
)
KINETIC = own(
    "Chapman-Enskog theory, first approximation",
    "Written with the number of molecules per volume, so that no fitted factor is needed.",
)
AVOGADRO = 6.02214076e23


def _side(v, i):
    size, force = v[f"diameter_{i}"], v[f"energy_{i}"]
    tc, pc = v[f"critical_temperature_{i}"], v[f"critical_pressure_{i}"]
    if size is not None and force is not None and tc is None and pc is None:
        return size, force, False
    if size is None and force is None and tc is not None and pc is not None:
        return 0.244 * (tc / (pc / 101.325)) ** (1.0 / 3.0), 0.77 * tc, True
    raise CalcError(
        "missing_input",
        f"{CALC_ID}: gas {i} needs either its molecular data or its critical point.",
        hint=f"Give diameter_{i} with energy_{i}, or critical_temperature_{i} with critical_pressure_{i}.",
    )


def _formula(v, ctx):
    t = v["temperature"] + ZERO
    first, second = _side(v, 1), _side(v, 2)
    size, force = 0.5 * (first[0] + second[0]), math.sqrt(first[1] * second[1])
    x = t / force
    if not 0.3 <= x <= 100.0:
        raise scope_error(
            CALC_ID,
            f"the reduced temperature is {x:.3g}; the collision integral holds from 0.3 to 100.",
            "Check the energies.",
        )
    if not 0.1 <= size <= 2.0:
        raise scope_error(
            CALC_ID, "the collision diameter is not that of a gas molecule.", "Diameters are about 0.25 to 0.8 nm."
        )
    omega = (
        1.06036 / x**0.1561
        + 0.193 * math.exp(-0.47635 * x)
        + 1.03587 * math.exp(-1.52996 * x)
        + 1.76474 * math.exp(-3.89411 * x)
    )
    count = v["pressure"] * 1000.0 * AVOGADRO / (R_GAS * t)
    speed = math.sqrt(R_GAS * t / (2.0 * math.pi) * 1000.0 * (1.0 / v["molar_mass_1"] + 1.0 / v["molar_mass_2"]))
    if first[2] or second[2]:
        ctx.warn("estimated", "Molecular data were estimated from a critical point: expect errors of 10 % and more.")
    if v["pressure"] > 1000.0:
        ctx.warn("high_pressure", "Above about 10 bar the coefficient falls faster than the pressure rises.")
    return {
        "diffusivity": 3.0 / (8.0 * count * (size * 1e-9) ** 2 * omega) * speed,
        "mean_diameter": size,
        "mean_energy": force,
        "reduced_temperature": x,
        "collision_integral": omega,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Diffusion coefficient of two gases from kinetic theory (Chapman-Enskog)",
        version="1.0.0",
        summary=(
            "Diffusion coefficient of a gas pair at low pressure from collision diameters and energies of "
            "attraction, given or estimated from the critical points."
        ),
        keywords=(
            "Chapman-Enskog diffusivity",
            "Lennard-Jones diffusion coefficient",
            "collision integral",
            "Neufeld collision integral",
            "kinetic theory diffusion coefficient",
            "Chapman-Enskog 方程",
            "碰撞积分",
            "气相扩散系数 分子动力学",
            "Lennard-Jones 参数 扩散系数",
        ),
        inputs=(
            positive("molar_mass_1", "Molar mass of gas 1.", "g/mol", "M_1"),
            positive("diameter_1", "Collision diameter of gas 1.", "nm", "σ_1", required=False),
            positive(
                "energy_1", "Energy of attraction of gas 1 over the Boltzmann constant.", "K", "ε_1", required=False
            ),
            positive(
                "critical_temperature_1",
                "Critical temperature of gas 1, when its molecular data are not known.",
                "K",
                "T_c1",
                required=False,
            ),
            positive(
                "critical_pressure_1",
                "Critical pressure of gas 1, when its molecular data are not known.",
                "kPa",
                "P_c1",
                required=False,
            ),
            positive("molar_mass_2", "Molar mass of gas 2.", "g/mol", "M_2"),
            positive("diameter_2", "Collision diameter of gas 2.", "nm", "σ_2", required=False),
            positive(
                "energy_2", "Energy of attraction of gas 2 over the Boltzmann constant.", "K", "ε_2", required=False
            ),
            positive(
                "critical_temperature_2",
                "Critical temperature of gas 2, when its molecular data are not known.",
                "K",
                "T_c2",
                required=False,
            ),
            positive(
                "critical_pressure_2",
                "Critical pressure of gas 2, when its molecular data are not known.",
                "kPa",
                "P_c2",
                required=False,
            ),
            temperature("temperature", "Temperature.", "t"),
            positive("pressure", "Pressure.", "kPa", "P", default=101.325, default_reason="atmospheric pressure"),
        ),
        outputs=(
            Output("diffusivity", "Diffusion coefficient.", "m**2/s", "D_12"),
            Output("mean_diameter", "Collision diameter of the pair.", "nm", "σ_12"),
            Output("mean_energy", "Energy of attraction of the pair over the Boltzmann constant.", "K", "ε_12"),
            Output("reduced_temperature", "Temperature over the energy of attraction.", "1", "T_s"),
            Output("collision_integral", "Collision integral for diffusion.", "1", "Ω_D"),
        ),
        formulas=(
            "given or estimated: σ_i = 0.244·(T_ci/p_ci)^(1/3) nm with p_ci in atm, ε_i = 0.77·T_ci",
            "σ_12 = (σ_1 + σ_2)/2, ε_12 = √(ε_1·ε_2), T_s = T/ε_12",
            (
                "Ω_D = 1.06036/T_s^0.1561 + 0.193·exp(−0.47635·T_s) + 1.03587·exp(−1.52996·T_s) + "
                "1.76474·exp(−3.89411·T_s)"
            ),
            "D_12 = 3/(8·n·σ_12^2·Ω_D)·√[R·T/(2·π)·(1/M_1 + 1/M_2)]",
            "n = P·N_A/(R·T)",
        ),
        assumptions=(
            "Gases at low pressure, whose molecules attract each other like spheres (Lennard-Jones).",
            "First approximation of the theory: the content does not matter.",
        ),
        limitations=(
            (
                "Good for nonpolar gases. For polar vapours such as water the result can be too high by some ten "
                "percent."
            ),
            (
                "Take molecular data of both gases from one table: values from different tables do not go together. "
                "Data estimated from the critical point cost accuracy; then mechanical/X-1105 is often the better "
                "choice."
            ),
        ),
        sources=(
            NEUFELD,
            KINETIC,
            BSL,
        ),
        related=(
            "mechanical/X-1105",
            "mechanical/X-1107",
            "mechanical/X-1108",
            "mechanical/X-5106",
        ),
        formula=_formula,
    )
)
