"""mechanical/L-2007 — velocity pressure q_z, ASCE 7 section 26.10.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-2007"
MPH = 0.44704  # m/s
PSF = 47.880259  # Pa
FT = 0.3048

ASCE_7 = Source(
    title="ASCE/SEI 7, Minimum Design Loads and Associated Criteria for Buildings and Other Structures",
    publisher="American Society of Civil Engineers",
    license_status="method_cited",
    section="26.10.2, Eq. (26.10-1); 26.9 (ground elevation factor); 26.6 (directionality), editions 7-16 and 7-22",
    note="q_z = 0.00256 K_z K_zt K_e V² (lb/ft², V in mi/h), or 0.613 K_z K_zt K_e V² (N/m², V in m/s). "
    "ASCE 7-16 also has the directionality factor K_d in this equation; ASCE 7-22 took it out and applies it "
    "in the pressure and force equations instead. The standard itself was not read. Both constants, "
    "K_e = e^(−0.0000362 z_e) with z_e in ft, the permission to take K_e = 1 and the removal of K_d were "
    "checked against public secondary sources: a CED Engineering course on ASCE 7-22 wind loads, the "
    "ProSE Engineering summary of the 7-22 changes, the NCSEA wind design examples and GAF building "
    "science notes.",
)


def _formula(v, ctx):
    edition, kd, ke, elevation = v["edition"], v["directionality_factor"], v["elevation_factor"], v["ground_elevation"]
    if ke is not None and elevation is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: give elevation_factor or ground_elevation, not both.",
            hint="ground_elevation is turned into K_e here; elevation_factor is a K_e you already have.",
        )
    if edition == "asce_7_02":
        warn_edition(ctx)
        if ke is not None or elevation is not None:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: ASCE 7-02 has no ground elevation factor in Eq. 6-15.",
                hint="Leave out elevation_factor and ground_elevation with edition asce_7_02.",
            )
        ke = 1.0
    elif elevation is not None:
        ke = math.exp(-0.0000362 * elevation / FT)
    elif ke is None:
        ke = 1.0
        ctx.default_used(
            "elevation_factor", 1.0, None, "K_e = 1.0 is permitted at any elevation and is the sea-level value"
        )
    factors = v["exposure_coefficient"] * v["topographic_factor"] * ke
    if edition != "asce_7_02" and v["importance_factor"] is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: only ASCE 7-02 has an importance factor in the velocity pressure.",
            hint="In the later editions the wind speed map already belongs to the risk category.",
        )
    if edition != "asce_7_22":
        if kd is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: ASCE 7-16 and 7-02 have the directionality factor K_d in the velocity pressure, so "
                f"directionality_factor is needed with edition {edition}.",
                hint="K_d is 0.85 for buildings; other structures have their own values (mechanical/L-2002).",
            )
        factors *= kd
        if edition == "asce_7_02":
            if v["importance_factor"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: ASCE 7-02 has the importance factor I in the velocity pressure.",
                    hint="Take importance_factor from mechanical/L-2002; it is 1.0 for ordinary buildings.",
                )
            factors *= v["importance_factor"]
    elif kd is not None:
        ctx.warn(
            "directionality_not_in_velocity_pressure",
            "ASCE 7-22 does not have K_d in the velocity pressure; directionality_factor was not applied. It "
            "enters the pressure or force equation (p = q·K_d·G·C_p and the like).",
        )
    speed = v["wind_speed"]
    if v["equation_units"] == "us_customary":
        q = 0.00256 * factors * (speed / MPH) ** 2 * PSF
    else:
        q = 0.613 * factors * speed**2
    return {"velocity_pressure": q, "velocity_pressure_psf": q / PSF, "elevation_factor": ke}


register(
    Calculation(
        id=CALC_ID,
        name="Velocity pressure q_z (ASCE 7)",
        version="1.1.0",
        summary=(
            "Velocity pressure q_z (q_h at the mean roof height) of ASCE 7 from the basic wind speed, the "
            "exposure coefficient K_z, the topographic factor K_zt and the ground elevation factor K_e. "
            "ASCE 7-16 includes the directionality factor K_d in the velocity pressure and ASCE 7-22 does "
            "not, so the edition has to be chosen; ASCE 7-02 has K_d and an importance factor. It is the starting value of every ASCE 7 wind pressure "
            "and force; the pressure coefficients are separate calculations."
        ),
        keywords=(
            "ASCE 7",
            "velocity pressure",
            "qz",
            "qh",
            "0.00256",
            "basic wind speed",
            "Kzt",
            "Kd",
            "Ke",
            "ground elevation factor",
            "wind load",
            "美标风荷载",
            "速度压",
            "风压",
            "基本风速",
        ),
        inputs=(
            Param(
                "edition",
                "Edition of ASCE 7. No default: 7-16 has K_d in the velocity pressure, 7-22 does not.",
                kind="choice",
                choices=("asce_7_22", "asce_7_16", "asce_7_02"),
            ),
            Param(
                "wind_speed",
                "Basic wind speed V for the risk category (3-second gust at 33 ft in Exposure C), for example 115 mph.",
                unit="m/s",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=35.0,
                soft_max=100.0,
                range_reason="basic wind speeds of the ASCE 7 maps run from about 85 to 200 mph",
            ),
            Param(
                "exposure_coefficient",
                "Velocity pressure exposure coefficient K_z or K_h (mechanical/L-2006).",
                symbol="K_z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "topographic_factor",
                "Topographic factor K_zt.",
                symbol="K_zt",
                default=1.0,
                default_reason="level ground with no speed-up over a hill, ridge or escarpment",
                hard_min=1.0,
                hard_max=4.0,
            ),
            Param(
                "elevation_factor",
                "Ground elevation factor K_e. Optional: left out, it is found from ground_elevation or taken as 1.0.",
                symbol="K_e",
                required=False,
                hard_min=0.5,
                hard_max=1.1,
            ),
            Param(
                "ground_elevation",
                "Ground elevation above sea level, used for K_e. Optional.",
                unit="m",
                symbol="z_e",
                required=False,
                hard_min=-500.0,
                hard_max=6000.0,
            ),
            Param(
                "directionality_factor",
                "Wind directionality factor K_d. Needed with asce_7_16 and asce_7_02.",
                symbol="K_d",
                required=False,
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param(
                "importance_factor",
                "Wind importance factor I (mechanical/L-2002). Needed with asce_7_02 only.",
                symbol="I",
                required=False,
                hard_min=0.5,
                hard_max=1.5,
            ),
            Param(
                "equation_units",
                "Which form of the equation is evaluated: 0.00256 with mi/h and lb/ft², or 0.613 with m/s and "
                "N/m². The two rounded constants differ by 0.05 %.",
                kind="choice",
                choices=("us_customary", "si"),
                default="us_customary",
                default_reason="ASCE 7 is written in US customary units; SI values are its conversions",
            ),
        ),
        outputs=(
            Output("velocity_pressure", "Velocity pressure.", "Pa", "q_z"),
            Output("velocity_pressure_psf", "The same in pounds per square foot.", "lbf/ft**2"),
            Output("elevation_factor", "Ground elevation factor used.", "1", "K_e"),
        ),
        formulas=(
            "q_z = 0.00256·K_z·K_zt·K_e·V² (lb/ft², V in mi/h), ASCE 7-22",
            "q_z = 0.00256·K_z·K_zt·K_d·K_e·V² (lb/ft², V in mi/h), ASCE 7-16",
            "q_z = 0.00256·K_z·K_zt·K_d·V²·I (lb/ft², V in mi/h), ASCE 7-02",
            "q_z = 0.613·K_z·K_zt·K_e·V² (N/m², V in m/s), SI form",
            "K_e = exp(−0.0000362·z_e), z_e in ft",
        ),
        assumptions=(
            "V is the basic wind speed of the edition chosen, for the risk category of the structure.",
            "The constant 0.00256 stands for the mass density of air at sea level and 59 °F; K_e adjusts it "
            "for elevation.",
        ),
        limitations=(
            "Returns the velocity pressure only: gust effect, pressure and force coefficients and, in "
            "ASCE 7-22, K_d are applied afterwards.",
            "Not the tornado velocity pressure of ASCE 7-22 Chapter 32.",
        ),
        sources=(
            ASCE_7,
            asce7_02("6.5.10, Eq. 6-15", "Velocity pressure with K_z, K_zt, K_d and the importance factor."),
        ),
        related=("mechanical/L-2006", "mechanical/L-2002", "mechanical/L-3005", "mechanical/L-4005"),
        formula=_formula,
    )
)
