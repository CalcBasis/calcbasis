"""mechanical/M-4020 — mass and moment of inertia of a gear blank."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole

CALC_ID = "mechanical/M-4020"

RINGS = Source(
    title="Mass and moment of inertia of rings",
    license_status="own_derivation",
    note="Ring of the width b between the diameters D and d: m = π/4·ρ·b·(D² − d²), J = m·(D² + d²)/8. Holes in the web are "
    "taken off with the parallel axis theorem, m_h·(d_h²/8 + d_c²/4) each.",
)


def _ring(outer: float, inner: float, width: float, density: float) -> tuple[float, float]:
    """Mass in kg and moment of inertia in kg·m² of a ring; lengths in mm."""
    mass = math.pi / 4.0 * density * width * (outer**2 - inner**2) * 1e-9
    return mass, mass * (outer**2 + inner**2) / 8.0 * 1e-6


def _web(v: dict, bore: float) -> list[tuple[float, float]]:
    """Rim, web and hub instead of a full disk, less the holes."""
    d, b, rho = v["diameter"], v["face_width"], v["density"]
    rim, hub, web = v["rim_inside_diameter"], v["hub_diameter"], v["web_thickness"]
    if hub is None or web is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a gear with a web needs the hub diameter and the web thickness as well.",
            hint="Give hub_diameter and web_thickness, or leave rim_inside_diameter out for a full disk.",
        )
    if not bore < hub < rim < d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bore, hub, inside of the rim and gear diameter ({bore:g}, {hub:g}, {rim:g}, {d:g} mm) have to grow in "
            "this order.",
            hint="Check the diameters.",
        )
    hub_width = b if v["hub_width"] is None else v["hub_width"]
    parts = [_ring(d, rim, b, rho), _ring(rim, hub, web, rho), _ring(hub, bore, hub_width, rho)]
    if v["holes"]:
        count = whole(CALC_ID, v["holes"], "the number of holes", 1)
        size = v["hole_diameter"]
        if size is None:
            raise CalcError("missing_input", f"{CALC_ID}: the holes need a diameter.", hint="Give hole_diameter.")
        circle = (rim + hub) / 2.0 if v["hole_circle"] is None else v["hole_circle"]
        if circle + size > rim or circle - size < hub or count * size > math.pi * circle:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {count} holes of {size:g} mm do not fit into the web.",
                hint="The web reaches from the hub to the inside of the rim; check hole_diameter, hole_circle and holes.",
            )
        mass, own = _ring(size, 0.0, web, rho)
        parts.append((-count * mass, -count * (own + mass * circle**2 / 4.0 * 1e-6)))
    return parts


def _formula(v, ctx):
    bore = v["bore"]
    if bore >= v["diameter"]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the bore is not smaller than the gear.", hint="Check diameter and bore."
        )
    if v["rim_inside_diameter"] is None:
        if (
            any(v[name] is not None for name in ("hub_diameter", "web_thickness", "hub_width", "hole_diameter"))
            or v["holes"]
        ):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: sizes of the web are given, but not the inside diameter of the rim.",
                hint="Give rim_inside_diameter, or leave out hub, web and holes for a full disk.",
            )
        parts = [_ring(v["diameter"], bore, v["face_width"], v["density"])]
    else:
        parts = _web(v, bore)
    mass, inertia = sum(p[0] for p in parts), sum(p[1] for p in parts)
    result = {
        "mass": mass,
        "inertia": inertia,
        "gyration_radius": 1000.0 * math.sqrt(inertia / mass),
        "flywheel_effect": 4.0 * inertia,
        "solid_ratio": 100.0 * inertia / _ring(v["diameter"], bore, v["face_width"], v["density"])[1],
    }
    if v["speed"] is not None:
        result["kinetic_energy"] = 0.5 * inertia * (math.pi * v["speed"] / 30.0) ** 2 / 1000.0
    return result


def _size(name: str, text: str, symbol: str) -> Param:
    return positive(name, text, "mm", symbol, required=False)


register(
    Calculation(
        id=CALC_ID,
        name="Mass and moment of inertia of a gear",
        version="1.0.0",
        summary=(
            "Mass, moment of inertia, radius of gyration and stored energy of a gear or pulley as a full disk or with rim, web, hub "
            "and lightening holes."
        ),
        keywords=(
            "gear inertia",
            "gear weight",
            "moment of inertia of a gear",
            "mass of a gear",
            "flywheel effect",
            "GD2",
            "radius of gyration",
            "齿轮重量",
            "齿轮转动惯量",
            "飞轮矩",
            "回转半径",
            "皮带轮惯量",
        ),
        inputs=(
            positive(
                "diameter",
                "Diameter of a smooth cylinder in place of the teeth. The reference diameter comes close, for a gear with profile "
                "shift plus 2·x·m_n.",
                "mm",
                "D",
            ),
            positive("face_width", "Width of the toothed rim.", "mm", "b"),
            Param("bore", "Bore.", unit="mm", symbol="d", default=0.0, default_reason="no bore", hard_min=0.0),
            positive(
                "density",
                "Density of the gear.",
                "kg/m**3",
                "ρ",
                required=False,
                default=7850.0,
                default_reason="steel",
            ),
            _size("rim_inside_diameter", "Inside diameter of the rim. Leave out for a full disk.", "D_i"),
            _size("hub_diameter", "Outside diameter of the hub, with a web.", "d_h"),
            _size("web_thickness", "Thickness of the web.", "s"),
            _size("hub_width", "Width of the hub. Leave out if it equals the face width.", "b_h"),
            Param(
                "holes",
                "Number of holes in the web.",
                unit="1",
                symbol="n_h",
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            _size("hole_diameter", "Diameter of the holes in the web.", "d_o"),
            _size("hole_circle", "Diameter of the hole circle. Leave out for the middle of the web.", "D_o"),
            positive("speed", "Speed, for the stored energy.", "rpm", "n", required=False),
        ),
        outputs=(
            Output("inertia", "Moment of inertia about the axis.", "kg*m**2", "J"),
            Output("mass", "Mass.", "kg", "m"),
            Output("gyration_radius", "Radius of gyration.", "mm", "k"),
            Output("flywheel_effect", "GD² in kg·m², four times the moment of inertia.", "kg*m**2", "GD²"),
            Output("solid_ratio", "Moment of inertia compared with the full disk.", "percent", "κ"),
            Output("kinetic_energy", "Energy stored at the speed.", "kJ", "W"),
        ),
        formulas=(
            "m = Σ π/4·ρ·b·(D² − d²)",
            "J = Σ m·(D² + d²)/8",
            "J_o = n_h·m_o·(d_o²/8 + D_o²/4)",
            "k = √(J/m), GD² = 4·J",
            "W = J·ω²/2, ω = 2·π·n/60",
        ),
        assumptions=(
            "Rim, web and hub are plain rings; fillets, keyways and draft are left out.",
            "Tooth tips and tooth spaces balance around the reference circle; for standard teeth the error is about 1 % of J.",
        ),
        limitations=(
            "Shafts, clutches and motors have to be added; mechanical/M-2111 refers them to one shaft.",
            "The stress from rotation is not checked.",
        ),
        sources=(RINGS,),
        related=("mechanical/M-2111", "mechanical/M-4003", "mechanical/M-2109"),
        formula=_formula,
    )
)
