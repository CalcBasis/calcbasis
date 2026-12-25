"""mechanical/A-5104 — buckling of orthotropic aluminium plates (EN 1999-1-1)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, POISSON, SHEAR, YOUNG, bad, choice, en1999, need, positive

CALC_ID = "mechanical/A-5104"


def _formula(v, ctx):
    kind, length, width, half = v["section"], v["length"], v["width"], v["pitch"]
    along = YOUNG * v["pitch_inertia"] / half
    top, bottom = v["thickness"], 0.0
    single = YOUNG * top**3 / (12.0 * (1.0 - POISSON**2))
    if kind == "open_stiffeners":
        across, twist = single, SHEAR * top**3 / 6.0
    elif kind == "corrugated":
        ratio = half / need(v, "developed_width", "A corrugated plate")
        if ratio > 1.0 + EPS:
            raise bad("The developed width is below the pitch.", "Measure along the metal over one pitch.")
        across, twist = ratio * single, ratio * SHEAR * top**3 / 6.0
    elif kind == "own":
        across, twist = need(v, "stiffness_across", "Your own section"), need(v, "stiffness_twist", "Your own section")
    else:
        twist = SHEAR * need(v, "pitch_torsion", "A hollow panel") / half
        across = 0.0
        if kind == "truss_core":
            bottom, depth = v["second_thickness"] or top, need(v, "sheet_distance", "A truss core panel")
            across = YOUNG * top * bottom * depth**2 / (top + bottom)
    shape = length / width
    if across > 0.0 and shape >= (along / across) ** 0.25:
        critical = 2.0 * pi**2 / width * (sqrt(along * across) + twist)
    else:
        critical = pi**2 / width * (along / shape**2 + 2.0 * twist + across * shape**2)
    out = {
        "critical_force": critical / 1.0e3,
        "stiffness_along": along / 1.0e6,
        "stiffness_across_used": across / 1.0e6,
        "stiffness_twist_used": twist / 1.0e6,
    }
    if across > 0.0:
        mix = twist / sqrt(along * across)
        phi = shape * (across / along) ** 0.25
        if mix < 1.5:
            stiff, soft, span = along, across, length
            if phi > 1.0:
                phi, stiff, soft, span = 1.0 / phi, across, along, width
            factor = 3.25 - 0.567 * phi + 1.92 * phi**2 + (1.95 + 0.1 * phi + 2.75 * phi**2) * mix
            out["critical_shear_stress"] = factor * pi**2 / (span**2 * (top + bottom)) * (soft * stiff**3) ** 0.25
            out["shear_factor"] = factor
        else:
            ctx.warn(
                "no_shear_value", "The shear buckling formula holds only for η_h below 1.5, so no shear value is given."
            )
        out["twist_ratio"] = mix
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buckling load of ribbed and hollow aluminium panels (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Elastic buckling load in compression and shear of aluminium plates with stiffeners, corrugated "
            "plates and hollow extruded panels, by the rules for orthotropic plates in Eurocode 9."
        ),
        keywords=(
            "orthotropic plate buckling aluminium",
            "hollow extruded deck panel buckling load aluminum",
            "corrugated plate buckling Bx By H EN 1999 6.6.6",
            "铝合金 正交异性板 屈曲荷载",
            "欧标 空腹挤压板 波纹板 屈曲",
        ),
        inputs=(
            choice(
                "section",
                "Cross-section of the panel. own: you give the stiffnesses across and in twist.",
                "open_stiffeners",
                "corrugated",
                "truss_core",
                "tongue_and_groove",
                "own",
            ),
            positive("length", "Length along the ribs, in the direction of the force.", "mm", "L"),
            positive("width", "Width between the held long edges.", "mm", "b"),
            positive("pitch", "Width of one repeating part (2·a in the code).", "mm", "p"),
            positive(
                "pitch_inertia",
                "Second moment of area of one repeating part for bending along the ribs.",
                "mm**4",
                "I_L",
            ),
            positive("thickness", "Plate thickness; upper sheet of a hollow panel.", "mm", "t"),
            positive(
                "second_thickness", "Lower sheet of a truss core panel, if it differs.", "mm", "t_2", required=False
            ),
            positive(
                "sheet_distance",
                "Truss core: distance between the middles of the two sheets.",
                "mm",
                "h",
                required=False,
            ),
            positive(
                "developed_width", "Corrugated: length of the metal over one repeating part.", "mm", "s", required=False
            ),
            positive(
                "pitch_torsion",
                "Hollow panels: torsion constant of one repeating part.",
                "mm**4",
                "I_t",
                required=False,
            ),
            positive(
                "stiffness_across", "own: bending stiffness across the ribs, per width.", "N*mm", "B_y", required=False
            ),
            positive("stiffness_twist", "own: twisting stiffness, per width.", "N*mm", "H", required=False),
        ),
        outputs=(
            Output("critical_force", "Elastic buckling load of the whole width in compression.", "kN", "N_cr"),
            Output("critical_shear_stress", "Elastic shear buckling stress.", "MPa", "τ_cr"),
            Output("stiffness_along", "Bending stiffness along the ribs, per width.", "kN*m", "B_x"),
            Output("stiffness_across_used", "Bending stiffness across the ribs, per width.", "kN*m", "B_y'"),
            Output("stiffness_twist_used", "Twisting stiffness, per width.", "kN*m", "H'"),
            Output("twist_ratio", "Twisting stiffness ratio.", "1", "η_h"),
            Output("shear_factor", "Shear buckling coefficient.", "1", "k_τ"),
        ),
        formulas=(
            "B_x = E·I_L/p",
            "open stiffeners: B_y = E·t³/(12·(1 − ν²)), H = G·t³/6; corrugated: both times p/s",
            "truss core: B_y = E·t·t_2·h²/(t + t_2), H = G·I_t/p; tongue and groove: B_y = 0",
            "N_cr = π²/b·(B_x·(b/L)² + 2·H + B_y·(L/b)²) for L/b < (B_x/B_y)^0.25",
            "otherwise N_cr = 2·π²/b·(√(B_x·B_y) + H)",
            "φ = L/b·(B_y/B_x)^0.25, η_h = H/√(B_x·B_y) < 1.5",
            "k_τ = 3.25 − 0.567·φ + 1.92·φ² + (1.95 + 0.1·φ + 2.75·φ²)·η_h",
            "τ_cr = k_τ·π²/(L²·(t + t_2))·(B_y·B_x³)^0.25; φ > 1: swap x with y, L with b",
        ),
        assumptions=("All four edges are simply supported. The panel is wide against one repeating part.",),
        limitations=(
            EN_NOTE,
            (
                "Closed trapezoidal stiffeners and panels with straight ribs between two sheets have long "
                "formulas in the code. Work out their stiffnesses and use own."
            ),
            ("This is an elastic value. For the resistance use it in A-5101 or in the check of a column."),
            "For own with two sheets, enter the sum of the sheet thicknesses.",
        ),
        sources=(en1999("6.6.6 and table 6.11", "Buckling load for orthotropic plates."),),
        related=(
            "mechanical/A-5101",
            "mechanical/A-1603",
            "mechanical/A-5203",
        ),
        formula=_formula,
    )
)
