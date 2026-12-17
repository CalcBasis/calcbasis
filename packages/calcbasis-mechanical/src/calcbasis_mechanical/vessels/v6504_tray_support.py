"""mechanical/V-6504 — tray support beam and support ring of a column."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6504"
G = 9.80665

BEAM_THEORY = Source(
    title="Simply supported beam under uniform load and a cantilever strip under an edge load (beam theory, as "
    "applied to tray supports in Moss, Pressure Vessel Design Manual)",
    license_status="public_domain_theory",
    note="A tray support beam spans the column as a simply supported beam carrying the tray load over its "
    "tributary width plus its own weight: M = w·L²/8, δ = 5·w·L⁴/(384·E·I). The support ring is taken as a "
    "cantilever strip of unit circumferential length loaded by the tray edge reaction at its bearing point, "
    "M = q·a and σ = 6·q·a/t², which ignores the hoop stiffness of the ring and is on the safe side. Moss was "
    "not read; tray makers set their own design loads and deflection limits (commonly a few millimetres, "
    "or about span/900), so both are inputs.",
)


def _formula(v, ctx):
    pressure = v["design_load"]
    span, width = v["beam_span"], v["tributary_width"]
    line = pressure * width + v["beam_mass_per_length"] * G
    moment = line * span**2 / 8.0
    modulus_z = v["section_modulus"] * 1.0e-6
    stress = moment / modulus_z / 1.0e6
    inertia = v["moment_of_inertia"] * 1.0e-8
    e = v["elastic_modulus"] * 1.0e6
    deflection = 5.0 * line * span**4 / (384.0 * e * inertia) * 1000.0
    out = {
        "beam_line_load": line,
        "beam_moment": moment / 1000.0,
        "beam_stress": stress,
        "beam_deflection": deflection,
        "span_to_deflection": span * 1000.0 / deflection,
        "beam_reaction": line * span / 2.0 / 1000.0,
    }
    allowable = v["allowable_stress"]
    if allowable is not None:
        out["beam_stress_ratio"] = stress / allowable
        if stress > allowable * (1.0 + 1.0e-9):
            ctx.warn("beam_overstressed", f"Beam bending stress {stress:.1f} MPa exceeds {allowable:.1f} MPa.")
    limit = v["deflection_limit"]
    if limit is not None and deflection > limit * (1.0 + 1.0e-9):
        ctx.warn("beam_deflection_high", f"Beam deflection {deflection:.2f} mm exceeds the limit of {limit:.2f} mm.")
    ring = (v["ring_thickness"], v["ring_load_arm"], v["supported_width"])
    given = [x is not None for x in ring]
    if any(given) and not all(given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the ring check needs the ring thickness, the load arm and the tray width carried by the ring.",
            hint="Give all three, or leave all three out.",
        )
    if all(given):
        thickness, arm, carried = ring
        edge = pressure * carried / 1000.0
        ring_stress = 6.0 * edge * arm / thickness**2
        out["ring_edge_load"] = edge
        out["ring_stress"] = ring_stress
        if allowable is not None:
            out["ring_stress_ratio"] = ring_stress / (1.5 * allowable)
            if ring_stress > 1.5 * allowable * (1.0 + 1.0e-9):
                ctx.warn(
                    "ring_overstressed",
                    f"Ring bending stress {ring_stress:.1f} MPa exceeds 1.5 times the allowable stress.",
                )
    return out


def _positive(name: str, text: str, unit: str, symbol: str, **kw) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Tray support beam and support ring",
        version="1.0.0",
        summary=(
            "Bending stress, deflection and end reaction of a tray support beam spanning a column, and the "
            "bending stress in the tray support ring taken as a cantilever strip under the tray edge load."
        ),
        keywords=(
            "tray support ring",
            "tray support beam",
            "column internals",
            "beam deflection",
            "tray load",
            "塔盘支承圈",
            "塔盘支承梁",
            "塔内件",
        ),
        inputs=(
            _positive("design_load", "Design load on the tray area (tray, liquid, maintenance load).", "Pa", "p"),
            _positive("beam_span", "Span of the beam between its supports.", "m", "L"),
            _positive("tributary_width", "Width of tray carried by the beam.", "m", "b"),
            Param(
                "beam_mass_per_length",
                "Mass of the beam per length.",
                unit="kg/m",
                symbol="m_b",
                default=0.0,
                default_reason="beam weight neglected; enter it for heavy beams",
                hard_min=0.0,
            ),
            _positive("section_modulus", "Elastic section modulus of the beam.", "cm**3", "Z"),
            _positive("moment_of_inertia", "Second moment of area of the beam.", "cm**4", "I"),
            _positive("elastic_modulus", "Elastic modulus at design temperature.", "MPa", "E"),
            _positive(
                "allowable_stress", "Allowable stress at design temperature (optional).", "MPa", "S", required=False
            ),
            _positive("deflection_limit", "Allowed beam deflection (optional).", "mm", "δ_lim", required=False),
            _positive("ring_thickness", "Support ring thickness, corroded (optional).", "mm", "t_r", required=False),
            _positive(
                "ring_load_arm",
                "Distance from the shell wall to where the tray bears on the ring (optional).",
                "mm",
                "a",
                required=False,
            ),
            _positive(
                "supported_width",
                "Width of tray whose load goes to each unit length of ring (optional).",
                "m",
                "b_r",
                required=False,
            ),
        ),
        outputs=(
            Output("beam_stress", "Bending stress in the beam.", "MPa", "σ_b"),
            Output("beam_deflection", "Midspan deflection of the beam.", "mm", "δ"),
            Output("beam_stress_ratio", "Beam stress over the allowable stress.", "1", "σ_b/S"),
            Output("span_to_deflection", "Span over deflection.", "1", "L/δ"),
            Output("beam_reaction", "Reaction at each end of the beam.", "kN", "R"),
            Output("beam_moment", "Midspan bending moment.", "kN*m", "M"),
            Output("beam_line_load", "Load per length of beam.", "N/m", "w"),
            Output("ring_stress", "Bending stress in the support ring.", "MPa", "σ_r"),
            Output("ring_stress_ratio", "Ring stress over 1.5 times the allowable stress.", "1", "σ_r/1.5S"),
            Output("ring_edge_load", "Tray load per length of ring.", "N/mm", "q"),
        ),
        formulas=(
            "w = p·b + m_b·g",
            "M = w·L²/8, σ_b = M/Z, R = w·L/2",
            "δ = 5·w·L⁴/(384·E·I)",
            "q = p·b_r, σ_r = 6·q·a/t_r²",
        ),
        assumptions=(
            "The beam is simply supported and laterally restrained by the tray panels.",
            "The ring acts as a cantilever from the shell; its bending is local, so 1.5 times the allowable "
            "stress is used as the limit.",
        ),
        limitations=(
            "Clip, bolt and weld checks at the beam ends and the local shell stress under the ring are not covered.",
            "Uplift from process upsets needs its own load case.",
        ),
        sources=(BEAM_THEORY,),
        related=("mechanical/V-6502", "mechanical/V-1017", "mechanical/V-2311"),
        formula=_formula,
    )
)
