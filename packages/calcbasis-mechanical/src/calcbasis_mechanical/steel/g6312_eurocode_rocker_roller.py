"""mechanical/G-6312 — contact resistance of roller and rocker bearings to EN 1337-4 and EN 1337-6."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6312"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    kind, radius = v["bearing"], v["radius"]
    fu, modulus, gamma = v["tensile_strength"], v["elastic_modulus"], v["partial_factor"]
    seat = v["seat_radius"]
    if kind != "spherical_seat" and seat is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the seat radius is only for a spherical seat. No result is returned.",
            hint="Remove seat_radius, or choose bearing spherical_seat.",
        )
    out = {}
    if kind in ("roller", "line_rocker"):
        length = v["contact_length"]
        if length is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a line contact needs its length. No result is returned.",
                hint="Enter contact_length.",
            )
        number = v["rollers"]
        if number > 1 and kind != "roller":
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: only roller bearings can have more than one roller. No result is returned.",
                hint="Enter 1 for rollers.",
            )
        line = 23.0 * radius * fu**2 / modulus
        share = 2.0 / 3.0 if number > 2 else 1.0
        out["line_resistance"] = line / gamma**2 * share
        out["resistance"] = out["line_resistance"] * length * number / 1e3
        if kind == "roller" and not 2.0 <= length / (2.0 * radius) <= 6.0:
            ctx.warn(
                "roller_length",
                f"A roller must be two to six times as long as its diameter. This one has {length / (2.0 * radius):.2f}.",
            )
        needed = v["load"] * 1e3 / (length * number * share) * gamma**2 * modulus / (23.0 * fu**2)
    else:
        if v["contact_length"] is not None or v["rollers"] > 1:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a point rocker has no contact length and no rollers. No result is returned.",
                hint="Remove contact_length and rollers.",
            )
        effective = radius
        if kind == "spherical_seat":
            if seat is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the radius of the seat is missing. No result is returned.",
                    hint="Enter seat_radius, or choose point_on_flat.",
                )
            if seat <= radius:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the seat must have a larger radius than the rocker. No result is returned.",
                    hint="Check the two radii.",
                )
            effective = seat * radius / (seat - radius)
        out["resistance"] = 220.0 * effective**2 * fu**3 / modulus**2 / gamma**3 / 1e3
        needed = sqrt(v["load"] * 1e3 * gamma**3 * modulus**2 / (220.0 * fu**3))
        if kind == "spherical_seat":
            needed = needed * seat / (seat + needed)
        out["effective_radius"] = effective
    out["use"] = v["load"] / out["resistance"]
    out["needed_radius"] = needed
    if out["use"] > 1.0:
        ctx.warn(
            "resistance_exceeded",
            f"The load is above the contact resistance. The radius must be at least {needed:.0f} mm.",
        )
    if v["rotation"] is not None and v["rotation"] > 0.05:
        ctx.warn("rotation_exceeded", "The rotation is above 0.05 rad, the largest value that the standard allows.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Roller and rocker bearings: contact resistance (EN 1337-4 and EN 1337-6)",
        version="1.0.0",
        summary="Contact resistance of a steel roller, line rocker or point rocker bearing from its radius and tensile strength, with the use under the design load and the radius that is needed, by EN 1337-4 and EN 1337-6 (2004).",
        keywords=(
            "EN 1337-4 roller bearing",
            "EN 1337-6 rocker bearing",
            "line rocker contact resistance",
            "point rocker spherical seating",
            "structural bearing Hertz contact Eurocode",
            "steel roller support radius",
            "bridge bearing roller Eurocode",
            "欧标 滚轴支座",
            "欧标 摇轴支座",
            "支座 接触承压",
            "球面支座 接触",
            "EN 1337 支座",
        ),
        inputs=(
            Param(
                "bearing",
                "roller: cylindrical roller between plates (EN 1337-4). line_rocker: part cylinder on a flat plate. point_on_flat: spherical rocker on a flat plate. spherical_seat: spherical rocker in a hollow seat.",
                kind="choice",
                choices=("roller", "line_rocker", "point_on_flat", "spherical_seat"),
            ),
            Param(
                "load",
                "Vertical design load on the bearing in the ultimate limit state. For a line contact, raise it for uneven loading along the length.",
                unit="kN",
                symbol="N_Sd",
                **_POS,
            ),
            Param(
                "radius", "Radius of the roller or of the curved surface of the rocker.", unit="mm", symbol="R", **_POS
            ),
            Param(
                "contact_length",
                "Effective length of one roller or of the line rocker.",
                unit="mm",
                symbol="L",
                required=False,
                **_POS,
            ),
            Param(
                "rollers",
                "Number of rollers.",
                unit="1",
                symbol="n",
                default=1.0,
                default_reason="One roller.",
                hard_min=1.0,
            ),
            Param(
                "seat_radius",
                "Radius of the hollow seat of a point rocker.",
                unit="mm",
                symbol="R_1",
                required=False,
                **_POS,
            ),
            Param(
                "tensile_strength",
                "Ultimate strength of the surfaces in contact. Both must have the same nominal strength.",
                unit="MPa",
                symbol="f_u",
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="MPa",
                symbol="E_d",
                default=210000.0,
                default_reason="Steel.",
                **_POS,
            ),
            Param(
                "partial_factor",
                "Partial factor of the material. The recommended value is 1.0; national annexes can differ.",
                unit="1",
                symbol="γ_m",
                default=1.0,
                default_reason="Value recommended in EN 1337.",
                hard_min=1.0,
            ),
            Param(
                "rotation",
                "Design rotation of the bearing, to compare with the limit of 0.05 rad.",
                unit="rad",
                symbol="α_d",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("resistance", "Design resistance of the contact.", "kN", "N_Rd"),
            Output("use", "Load over resistance.", "1", "U"),
            Output("needed_radius", "Radius at which the load just equals the resistance.", "mm", "R_req"),
            Output("line_resistance", "Design resistance per unit length of one roller or rocker.", "N/mm", "n_Rd"),
            Output(
                "effective_radius",
                "Radius of a sphere on a flat plate with the same contact.",
                "mm",
                "R_eff",
                intermediate=True,
            ),
        ),
        formulas=(
            "line contact: n_Rk = 23·R·f_u²/E_d",
            "N_Rd = n_Rk/γ_m²·n·L, times 2/3 with more than two rollers",
            "point contact: N_Rk = 220·R_eff²·f_u³/E_d²",
            "R_eff = R on a flat plate, R_1·R/(R_1 − R) in a seat",
            "N_Rd = N_Rk/γ_m³",
        ),
        assumptions=(
            "Both surfaces have the same nominal strength and hardness.",
            "The load is shared evenly by the rollers and along their length.",
            "Equation (4) of EN 1337-6 is printed with (R_1 − R)/(R_1·R). That does not agree with equation (6) for a flat plate or with the theory of Hertz, so the inverse is used here.",
        ),
        limitations=(
            "Bending of the plates, load spread, guides, shear dowels and rolling friction are not covered.",
            "Stainless steel needs a tensile strength of at least 490 MPa in a roller and 510 MPa in a rocker. This is not checked.",
            "Hardness, toughness and testing requirements of the standards are not checked.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="EN 1337-4:2004, Structural bearings, Part 4: Roller bearings",
                publisher="CEN",
                url="https://standards.iteh.ai/catalog/standards/cen/2bafd620-352a-4319-b8fd-7ac62991fb06/en-1337-4-2004",
                license_status="method_cited",
                section="Clauses 4.3, 5.3, 6.4, 6.5, 6.7.1 and 6.8.2, equations (1) and (2)",
                note="Rollers. Method cited; text not reproduced. Read from the public preview pages on 2026-12-23.",
            ),
            Source(
                title="EN 1337-6:2004, Structural bearings, Part 6: Rocker bearings",
                publisher="CEN",
                url="https://standards.iteh.ai/catalog/standards/cen/c5c251c4-c935-46ee-8803-061f31dd0e7f/en-1337-6-2004",
                license_status="method_cited",
                section="Clauses 4.3, 5.3, 6.3 and 6.5.1 to 6.5.3, equations (1) to (6)",
                note="Line and point rockers. Method cited; text not reproduced. Read from the public preview pages on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-6311",
            "mechanical/G-6314",
            "mechanical/G-7631",
            "mechanical/M-1402",
        ),
        formula=_formula,
    )
)
