"""mechanical/H-4007 — radiation between surfaces whose emissivity changes with wavelength."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import fraction, own, scope_error
from ._radiation import SIGMA, ZERO, emissivity, nasa_radiation
from .h4001_blackbody_bands import share_below

CALC_ID = "mechanical/H-4007"


NONGREY = nasa_radiation(
    "Section 5.3, equations 5-4 to 5-17, examples 5-1 and 5-5",
    "Read for the exchange between surfaces whose emissivity depends on the wavelength, solved band by band with the "
    "share of a black body in each band.",
)
BANDS = own(
    "Band by band balance with an area ratio",
    "The equation of the source for plates is extended to a surface around another by the resistances of each band.",
)


def _formula(v, ctx):
    one, two, ratio, rows = v["temperature_1"] + ZERO, v["temperature_2"] + ZERO, v["area_ratio"], v["bands"]
    if one == two:
        raise scope_error(CALC_ID, "both surfaces have the same temperature.", "Give two temperatures.")
    ends = [r["upper_wavelength"] for r in rows]
    if ends[-1]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the last band has no upper end.", hint="Leave out upper_wavelength in it."
        )
    ends[-1] = math.inf
    if any(b <= a for a, b in zip([0.0, *ends], ends, strict=False)):
        raise scope_error(CALC_ID, "the ends of the bands do not grow.", "Each band needs an end above the one before.")

    def shares(t):
        below = [0.0, *(share_below(e * t) if t > 0.0 and math.isfinite(e) else 1.0 for e in ends)]
        return [b - a for a, b in zip(below, below[1:], strict=False)]

    def total(e1, e2):
        return 1.0 / (1.0 / e1 + ratio * (1.0 / e2 - 1.0))

    first, second, power_1, power_2 = shares(one), shares(two), SIGMA * one**4, SIGMA * two**4
    flux = mean_1 = mean_2 = taken = 0.0
    for row, f, s in zip(rows, first, second, strict=True):
        e1, e2 = row["emissivity_1"], row["emissivity_2"]
        flux += total(e1, e2) * (f * power_1 - s * power_2)
        mean_1 += e1 * f
        mean_2 += e2 * s
        taken += e1 * s
    grey = total(mean_1, mean_2) * (power_1 - power_2)
    if abs(grey - flux) > 0.1 * abs(flux):
        ctx.warn(
            "not_grey", "Grey surfaces at their mean emissivities would give a flux that is off by more than 10 %."
        )
    return {
        "heat_flux": flux,
        "grey_flux": grey,
        "mean_emissivity_1": mean_1,
        "mean_emissivity_2": mean_2,
        "mean_absorptance_1": taken,
        "effective_emissivity": flux / (power_1 - power_2),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Radiation between two surfaces with an emissivity for each wavelength band",
        version="1.0.0",
        summary=(
            "Net radiation between two surfaces whose emissivities differ from band to band, with the mean "
            "emissivity of each and the error of treating them as grey: metals at high temperature, selective "
            "coatings, glass, white paint."
        ),
        keywords=(
            "band emissivity radiation exchange",
            "non-gray surfaces radiation",
            "spectral emissivity heat transfer",
            "selective surface radiation",
            "wavelength dependent emissivity",
            "total emissivity from spectral data",
            "分波段发射率",
            "非灰表面辐射换热",
            "光谱发射率",
            "选择性涂层辐射",
            "波长相关发射率",
        ),
        inputs=(
            Param(
                "bands",
                "Bands from the shortest wavelength on, each with the emissivities of both surfaces.",
                kind="table",
                fields=(
                    Param(
                        "upper_wavelength",
                        "Upper end of the band; leave it out in the last one.",
                        unit="um",
                        symbol="λ_i",
                        hard_min=0.0,
                        required=False,
                        default=0.0,
                        default_reason="the last band has no upper end",
                    ),
                    emissivity("emissivity_1", "Emissivity of surface 1 in the band.", "ε_1i"),
                    emissivity("emissivity_2", "Emissivity of surface 2 in the band.", "ε_2i"),
                ),
                min_rows=1,
                max_rows=20,
            ),
            Param(
                "temperature_1",
                "Temperature of surface 1; that of the sun is 5499 °C.",
                unit="degC",
                symbol="t_1",
                hard_min=-273.15,
                hard_max=10000.0,
            ),
            Param(
                "temperature_2",
                "Temperature of surface 2; that of the sun is 5499 °C.",
                unit="degC",
                symbol="t_2",
                hard_min=-273.15,
                hard_max=10000.0,
            ),
            fraction(
                "area_ratio",
                "Area of surface 1 over that of surface 2 around it: 1 for parallel plates, near 0 for a small body in large surroundings.",
                "a",
                required=False,
                default=1.0,
                default_reason="parallel plates",
            ),
        ),
        outputs=(
            Output("heat_flux", "Net heat flux from 1 to 2 per area of surface 1.", "W/m**2", "q"),
            Output("grey_flux", "The same with each surface grey at its mean emissivity.", "W/m**2", "q_g"),
            Output("mean_emissivity_1", "Mean emissivity of surface 1 at its own temperature.", "1", "ε_1m"),
            Output("mean_emissivity_2", "Mean emissivity of surface 2 at its own temperature.", "1", "ε_2m"),
            Output(
                "mean_absorptance_1",
                "Share that surface 1 absorbs of black radiation from the temperature of surface 2.",
                "1",
                "α_1",
            ),
            Output("effective_emissivity", "Net flux over that of two black surfaces.", "1", "ε_e"),
        ),
        formulas=(
            "q = Σ ε_ei·[F_i(T_1)·σ·T_1⁴ − F_i(T_2)·σ·T_2⁴]",
            "1/ε_ei = 1/ε_1i + a·(1/ε_2i − 1)",
            "F_i(T) = F(λ_i·T) − F(λ_(i−1)·T), F the share of a black body below λ·T",
            "ε_1m = Σ ε_1i·F_i(T_1), ε_2m = Σ ε_2i·F_i(T_2), α_1 = Σ ε_1i·F_i(T_2)",
            "q_g = σ·(T_1⁴ − T_2⁴)/[1/ε_1m + a·(1/ε_2m − 1)]",
            "ε_e = q/[σ·(T_1⁴ − T_2⁴)]",
        ),
        assumptions=(
            (
                "Within a band the emissivities do not change; both surfaces are matt: they send out and reflect "
                "evenly in all directions."
            ),
            "The emissivities are those at the temperature of each surface.",
            "Parallel plates, or a surface with another around it at an even distance.",
        ),
        limitations=(
            "The result is only as good as the bands: set their ends where the emissivity changes.",
            "More than two surfaces need the enclosure of mechanical/H-4004 band by band.",
            "A gas that absorbs between the surfaces is left out.",
        ),
        sources=(
            NONGREY,
            BANDS,
        ),
        related=(
            "mechanical/H-4001",
            "mechanical/H-4004",
            "mechanical/H-4006",
            "mechanical/H-4303",
        ),
        formula=_formula,
    )
)
