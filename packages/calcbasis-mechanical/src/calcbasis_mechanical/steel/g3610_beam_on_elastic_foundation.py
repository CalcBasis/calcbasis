"""mechanical/G-3610 — long beam on an elastic (Winkler) foundation under a point load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3610"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
POSITIONS = ("interior", "end")

HETENYI = Source(
    title="Hetényi, Beams on Elastic Foundation (1946); Timoshenko, Strength of Materials, Part II",
    license_status="public_domain",
    note="λ = (k/(4·E·I))^¼. Infinite beam, load P: y = P·λ/(2k)·e^(−λx)(cos λx + sin λx), "
    "M = P/(4λ)·e^(−λx)(cos λx − sin λx), V = −P/2·e^(−λx)·cos λx. Semi-infinite beam, load P at the free end: "
    "y = 2·P·λ/k·e^(−λx)·cos λx, M = −P/λ·e^(−λx)·sin λx (largest 0.3224·P/λ at λx = π/4), "
    "V = −P·e^(−λx)(cos λx − sin λx).",
)


def response(position: str, load: float, k: float, lam: float, x: float) -> tuple[float, float, float]:
    """Deflection (mm, downwards), bending moment (N·mm, sagging positive) and shear (N) at distance x."""
    u = lam * x
    decay = math.exp(-u)
    if position == "interior":
        return (
            load * lam / (2.0 * k) * decay * (math.cos(u) + math.sin(u)),
            load / (4.0 * lam) * decay * (math.cos(u) - math.sin(u)),
            -load / 2.0 * decay * math.cos(u),
        )
    return (
        2.0 * load * lam / k * decay * math.cos(u),
        -load / lam * decay * math.sin(u),
        -load * decay * (math.cos(u) - math.sin(u)),
    )


def _formula(v, ctx):
    position = v["load_position"]
    if position not in POSITIONS:
        raise CalcError(
            "invalid_value",
            f"load_position = {position!r} is not one of {', '.join(POSITIONS)}.",
            hint="Use interior or end.",
        )
    load = v["load"] * 1.0e3
    ei = v["elastic_modulus"] * v["moment_of_inertia"]
    ks = v["subgrade_modulus"] * 1.0e-3  # N/mm³
    k = ks * v["width"]  # N/mm per mm of beam
    lam = (k / (4.0 * ei)) ** 0.25
    length = v["length"] * 1.0e3
    x = v["distance"] * 1.0e3
    if x > length:
        raise CalcError(
            "invalid_value",
            f"distance ({x / 1.0e3:g} m) is beyond the beam length ({length / 1.0e3:g} m).",
            hint="Give a distance from the load that lies on the beam.",
        )
    y0, m0, _ = response(position, load, k, lam, 0.0)
    y, m, shear = response(position, load, k, lam, x)
    reach = length / 2.0 if position == "interior" else length
    if lam * reach < math.pi:
        ctx.warn(
            "short_beam",
            f"λ times the length on each side of the load is {lam * reach:.2f}, below π: the beam is not "
            "long enough for the infinite-beam solution, and the far end affects the results.",
        )
    if position == "interior":
        m_max = m0
    else:
        m_max = 0.3224 * load / lam
    return {
        "characteristic_length": 1.0 / lam,
        "max_deflection": y0,
        "max_moment": m_max / 1.0e6,
        "max_pressure": ks * y0,
        "deflection": y,
        "moment": m / 1.0e6,
        "shear": shear / 1.0e3,
        "pressure": ks * y,
        "relative_length": lam * length,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Long beam on an elastic foundation under a point load",
        version="1.0.0",
        summary=(
            "Deflection, bending moment, shear and contact pressure of a long beam resting on an elastic "
            "(Winkler) foundation under a point load, either away from the ends or at a free end, by "
            "Hetényi's closed-form solutions. Returns the characteristic length, the peak values under the "
            "load and the values at any distance from it. Use it for grade beams, crane rails and rails on "
            "continuous support, and base beams on soil or grout."
        ),
        keywords=(
            "beam on elastic foundation",
            "Winkler foundation",
            "Hetenyi",
            "subgrade modulus",
            "characteristic length",
            "rail on continuous support",
            "弹性地基梁",
            "文克尔地基",
            "Winkler 地基",
            "基床系数",
            "特征长度",
            "地基梁弯矩",
        ),
        inputs=(
            Param("load", "Point load on the beam.", unit="kN", symbol="P", **_POS),
            Param(
                "load_position",
                "interior: load far from both ends. end: load at a free end.",
                kind="choice",
                choices=POSITIONS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the beam. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                **_POS,
            ),
            Param("moment_of_inertia", "Second moment of area of the beam.", unit="mm**4", symbol="I", **_POS),
            Param(
                "subgrade_modulus",
                "Modulus of subgrade reaction of the foundation: pressure per unit settlement.",
                unit="MPa/m",
                symbol="k_s",
                **_POS,
            ),
            Param("width", "Width of the beam in contact with the foundation.", unit="mm", symbol="b", **_POS),
            Param("length", "Length of the beam, to check that it is long.", unit="m", symbol="L", **_POS),
            Param(
                "distance",
                "Distance from the load at which the local values are wanted.",
                unit="m",
                symbol="x",
                hard_min=0.0,
                default=0.0,
                default_reason="Values under the load.",
            ),
        ),
        outputs=(
            Output("max_deflection", "Deflection under the load.", "mm", "y_max"),
            Output("max_moment", "Largest bending moment in the beam.", "kN*m", "M_max"),
            Output("max_pressure", "Contact pressure under the load.", "MPa", "p_max"),
            Output("characteristic_length", "1/λ.", "mm", "1/λ"),
            Output("deflection", "Deflection at the given distance (downwards positive).", "mm", "y"),
            Output("moment", "Bending moment at the given distance (sagging positive).", "kN*m", "M"),
            Output("shear", "Shear force at the given distance.", "kN", "V"),
            Output("pressure", "Contact pressure at the given distance (negative means uplift).", "MPa", "p"),
            Output("relative_length", "λ·L.", "1", "λ·L", intermediate=True),
        ),
        formulas=(
            "λ = (k_s·b/(4·E·I))^(1/4)",
            "y = P·λ/(2·k_s·b) · e^(−λx)·(cos λx + sin λx)",
            "M = P/(4·λ) · e^(−λx)·(cos λx − sin λx)",
            "y_end = 2·P·λ/(k_s·b) · e^(−λx)·cos λx",
            "M_end = −P/λ · e^(−λx)·sin λx",
            "p = k_s·y",
        ),
        assumptions=(
            "Winkler foundation: the pressure at each point is proportional to the settlement there, in "
            "compression and in tension alike.",
            "The beam is prismatic, elastic and long: at least π/λ on each side of an interior load, or "
            "π/λ in all for a load at the end.",
            "The weight of the beam gives uniform settlement and no bending; it is not included.",
        ),
        limitations=(
            "Where the solution gives uplift (negative pressure) a real foundation separates; the effect on "
            "the peak values is small.",
            "Short beams, several loads close together and loads near but not at an end are not covered; "
            "several loads far apart may be superposed by hand from the values at a distance.",
            "The subgrade modulus depends on the soil and on the loaded width; it is an input.",
        ),
        sources=(HETENYI,),
        related=("mechanical/G-3601", "mechanical/G-3608"),
        formula=_formula,
    )
)
