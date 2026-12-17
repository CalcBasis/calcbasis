"""mechanical/L-2006 — velocity pressure exposure coefficient K_z, ASCE 7 Table 26.10-1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-2006"
FT = 0.3048

# edition -> (coefficient, {exposure: (alpha, gradient height z_g in ft)}, height in ft up to which the profile is defined)
PROFILES = {
    "asce_7_22": (2.41, {"B": (7.5, 3280.0), "C": (9.8, 2460.0), "D": (11.5, 1935.0)}, 3280.0),
    "asce_7_16": (2.01, {"B": (7.0, 1200.0), "C": (9.5, 900.0), "D": (11.5, 700.0)}, None),
}
MIN_HEIGHT_FT = 15.0

ASCE_7 = Source(
    title="ASCE/SEI 7, Minimum Design Loads and Associated Criteria for Buildings and Other Structures",
    publisher="American Society of Civil Engineers",
    license_status="method_cited",
    section="26.10.1, Table 26.10-1 and its footnote; Table 26.11-1 (editions 7-16 and 7-22)",
    note="Power-law expression behind the tabulated K_z: K_z = 2.01 (z/z_g)^(2/α) in ASCE 7-16 and "
    "2.41 (z/z_g)^(2/α) in ASCE 7-22, with z taken as 15 ft below 15 ft. The constants α and z_g of both "
    "editions and the constant value above z_g in 7-22 are written from memory, not read from the "
    "standard; they reproduce the tabulated values at 15 ft (0.57, 0.85, 1.03 for Exposures B, C, D) seen in "
    "a public ICC seminar handout on ASCE 7-22. Method cited; the table is not reproduced.",
)


def exposure_coefficient(edition: str, exposure: str, height_m: float) -> tuple[float, float, float, float]:
    """K_z with the height used (ft), α and z_g (ft)."""
    coefficient, constants, top = PROFILES[edition]
    alpha, zg = constants[exposure]
    z = height_m / FT
    limit = top if top is not None else zg
    if z > limit * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: a height of {z:.0f} ft is above the "
            f"{limit:.0f} ft up to which {edition.replace('_', ' ').upper().replace('ASCE 7 ', 'ASCE 7-')} "
            f"defines the profile for Exposure {exposure}. No result is returned.",
            hint="Check the height and its unit.",
        )
    used = min(max(z, MIN_HEIGHT_FT), zg)
    return coefficient * (used / zg) ** (2.0 / alpha), used, alpha, zg


def _formula(v, ctx):
    kz, used, alpha, zg = exposure_coefficient(v["edition"], v["exposure"], v["height"])
    z = v["height"] / FT
    if z < MIN_HEIGHT_FT * (1.0 - 1e-9):
        ctx.warn(
            "below_minimum_height",
            f"The height ({z:.1f} ft) is below 15 ft (4.6 m); K_z is constant below that height and was taken "
            "at 15 ft.",
        )
    if z > zg * (1.0 + 1e-9):
        ctx.warn(
            "above_gradient_height",
            f"The height is above the gradient height z_g = {zg:.0f} ft of Exposure {v['exposure']}; K_z keeps "
            "its value at z_g.",
        )
    if v["exposure"] == "B" and z < 30.0 * (1.0 - 1e-9):
        ctx.warn(
            "envelope_procedure_minimum",
            "For Exposure B below 30 ft the table footnote asks for K_z not below 0.70 in the envelope "
            "procedure for low-rise buildings (Chapter 28). That minimum is not applied here.",
        )
    return {
        "exposure_coefficient": kz,
        "height_used": used * FT,
        "exponent_alpha": alpha,
        "gradient_height": zg * FT,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Velocity pressure exposure coefficient K_z (ASCE 7)",
        version="1.0.0",
        summary=(
            "Velocity pressure exposure coefficient K_z (K_h at the mean roof height) of ASCE 7 for "
            "Exposure B, C or D at a height above ground, from the power-law expression behind "
            "Table 26.10-1. The edition has to be chosen because ASCE 7-22 changed the profile constants: "
            "the two editions agree near the ground and differ at height in Exposures B and C. The result "
            "goes into the velocity pressure q_z of mechanical/L-2007."
        ),
        keywords=(
            "ASCE 7",
            "Kz",
            "Kh",
            "velocity pressure exposure coefficient",
            "exposure category",
            "Exposure B",
            "Exposure C",
            "Exposure D",
            "wind profile",
            "美标风荷载",
            "风压高度系数",
            "暴露类别",
            "速度压暴露系数",
        ),
        inputs=(
            Param(
                "edition",
                "Edition of ASCE 7. No default: the profile constants differ between the two.",
                kind="choice",
                choices=tuple(PROFILES),
            ),
            Param(
                "exposure",
                "Exposure category of the site for the wind direction considered (ASCE 7 26.7).",
                kind="choice",
                choices=("B", "C", "D"),
            ),
            Param(
                "height",
                "Height above ground: z for a windward wall strip, the mean roof height h for K_h.",
                unit="m",
                symbol="z",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("exposure_coefficient", "Velocity pressure exposure coefficient.", "1", "K_z"),
            Output("height_used", "Height the expression was evaluated at.", "m", intermediate=True),
            Output("exponent_alpha", "Power-law exponent α of the exposure.", "1", "α", intermediate=True),
            Output("gradient_height", "Gradient height of the exposure.", "m", "z_g", intermediate=True),
        ),
        formulas=(
            "K_z = c·(z/z_g)^(2/α), z not below 15 ft and not above z_g",
            "c = 2.41 (ASCE 7-22), c = 2.01 (ASCE 7-16)",
        ),
        assumptions=(
            "The exposure category has been settled from the upwind surface roughness; one category "
            "applies over the whole height.",
        ),
        limitations=(
            "The expression is not rounded as the table is, so a result can differ from the tabulated value "
            "in the second decimal.",
            "Does not apply the K_z minimum of the Chapter 28 envelope procedure in Exposure B.",
            "No interpolation between exposure categories and no transition zones after a change of roughness.",
        ),
        sources=(ASCE_7,),
        related=("mechanical/L-2007",),
        formula=_formula,
    )
)
