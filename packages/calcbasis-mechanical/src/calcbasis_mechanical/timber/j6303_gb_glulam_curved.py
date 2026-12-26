"""mechanical/J-6303 — curved and pitched curved glulam beam (GB/T 50708)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GLU_SCOPE, gb50708, missing, on_line, scope_error, wrong

CALC_ID = "mechanical/J-6303"


# Table 5.3.2: angle, D, H, F
_BENDING = (
    (2.5, 1.042, 4.247, -6.201),
    (5.0, 1.149, 2.036, -1.825),
    (10.0, 1.330, 0.0, 0.927),
    (15.0, 1.738, 0.0, 0.0),
    (20.0, 1.961, 0.0, 0.0),
    (25.0, 2.625, -2.829, 3.538),
    (30.0, 3.062, -2.594, 2.440),
)
# Table E.0.1-1: angle, A, B, C
_RADIAL = (
    (2.5, 0.0079, 0.1747, 0.1284),
    (5.0, 0.0174, 0.1251, 0.1939),
    (7.5, 0.0279, 0.0937, 0.2162),
    (10.0, 0.0391, 0.0754, 0.2119),
    (15.0, 0.0629, 0.0619, 0.1722),
    (20.0, 0.0893, 0.0608, 0.1393),
    (25.0, 0.1214, 0.0605, 0.1238),
    (30.0, 0.1649, 0.0603, 0.1115),
)
# Table E.0.1-3 for l/l_c = 1, 2, 3, 4 and 8: rise over 12, then α, then β
_EVEN_LOAD = (
    (2.0, (0.44, 0.68, 0.82, 0.89, 1.0), (-0.55, -0.65, -0.70, -0.68, 0.0)),
    (3.0, (0.62, 0.82, 0.94, 0.98, 1.0), (-0.85, -0.87, -0.83, -0.63, 0.0)),
    (4.0, (0.71, 0.88, 0.97, 1.00, 1.0), (-0.87, -0.82, -0.82, -0.23, 0.0)),
    (5.0, (0.79, 0.95, 0.98, 1.00, 1.0), (-0.88, -0.78, -0.68, 0.0, 0.0)),
    (6.0, (0.85, 1.00, 1.00, 1.00, 1.0), (-0.88, -0.73, -0.43, 0.0, 0.0)),
)
_PARTS = (1.0, 2.0, 3.0, 4.0, 8.0)


def _row(table, angle: float) -> list[float]:
    columns = tuple(zip(*table, strict=True))
    return [on_line(angle, columns[0], column) for column in columns[1:]]


def _load_factor(v, bend: float) -> float:
    """Factor C_r, Tables E.0.1-2 and E.0.1-3."""
    if v["load"] == "third_points":
        return 1.05
    if v["span"] is None or v["curve_length"] is None:
        raise missing(CALC_ID, "this load of a pitched beam needs span and curve_length.", "Give both.")
    part = v["span"] / v["curve_length"]
    if part < 1.0:
        raise wrong(CALC_ID, "curve_length is above the span.", "Check the lengths.")
    if v["load"] == "midspan":
        if part > 4.0 * (1.0 + 1e-9):
            raise scope_error(CALC_ID, "Table E.0.1-2 ends at l/l_c = 4.", "Use a longer curve.")
        return 0.70 + 0.05 * part
    pitch = 12.0 * math.tan(math.radians(v["top_angle"]))
    if not 2.0 * (1.0 - 1e-3) <= pitch <= 6.0 * (1.0 + 1e-3):
        raise scope_error(
            CALC_ID, "Table E.0.1-3 holds for slopes from 2:12 to 6:12.", "Use top_angle from 9.5 to 26.5 degrees."
        )
    slopes = tuple(row[0] for row in _EVEN_LOAD)
    first, second = (on_line(pitch, slopes, tuple(on_line(part, _PARTS, row[k]) for row in _EVEN_LOAD)) for k in (1, 2))
    return first + second * bend


def _formula(v, ctx):
    width, depth, pitched = v["width"], v["depth"], v["shape"] == "pitched"
    radius = 1000.0 * v["inner_radius"]
    curl = v["lamination"] / radius
    if curl >= 1.0 / 125.0:
        ctx.warn("tight_curve", "The radius must be above 125 times the thickness of the laminations.")
    curve = max(1.0 - 2000.0 * curl**2, 1e-9)
    middle = radius + depth / 2.0
    bend, plain = depth / middle, 6e6 * v["moment"] / (width * depth**2)
    shape, radial, spread = 1.0, bend / 4.0, 1.0
    if pitched:
        if v["top_angle"] is None:
            raise missing(CALC_ID, "a pitched beam needs top_angle.", "Give the slope of its top.")
        shape = sum(c * bend**k for k, c in enumerate(_row(_BENDING, v["top_angle"])))
        radial = sum(c * bend**k for k, c in enumerate(_row(_RADIAL, v["top_angle"])))
        spread = _load_factor(v, bend)
        if spread <= 0.0:
            raise scope_error(CALC_ID, "the factor C_r is not positive here.", "Use a larger radius.")
    opens = v["moment_effect"] == "opens"
    strength = v["shear_strength"] / 3.0 if opens else v["bearing_strength_90"]
    pull = radial * spread * plain
    reduced = min(v["volume_factor"], v["beam_factor"]) * curve * v["bending_strength"]
    use, across = shape * plain / reduced, pull / strength
    if max(use, across) > 1.0 + 1e-9:
        ctx.warn("overloaded", "The beam is not strong enough at midspan.")
    out = {
        "utilization": max(use, across),
        "bending_stress": shape * plain,
        "shape_factor": shape,
        "curvature_factor": curve,
        "bending_use": use,
        "radial_stress": pull,
        "radial_factor": radial,
        "load_factor": spread,
        "radial_strength": strength,
        "radial_use": across,
        "mean_radius": middle / 1000.0,
    }
    for_sag = [v[name] for name in ("bottom_angle", "span", "end_depth", "line_load", "modulus")]
    if pitched and None not in for_sag:
        low, span, end, load, modulus = for_sag
        top = math.tan(math.radians(v["top_angle"]))
        equal = (end + depth) * (0.5 + 0.735 * top) - 1.41 * depth * math.tan(math.radians(low))
        if equal <= 0.0:
            raise scope_error(CALC_ID, "the equivalent depth is not positive.", "Check the slopes and the depths.")
        out["equivalent_depth"] = equal
        out["deflection"] = 5e12 * load * span**4 / (32.0 * modulus * width * equal**3)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Curved and pitched curved glulam beam (GB/T 50708)",
        version="1.0.0",
        summary="Bending and radial stress at midspan of a glulam beam with a curve, of even depth or with two slopes on top, and its deflection.",
        keywords=(
            "curved beam",
            "radial stress",
            "pitched curved beam",
            "curvature factor",
            "曲线梁",
            "径向应力",
            "径向抗拉",
            "变截面曲线梁",
            "弧形梁",
            "GB/T 50708",
            "glulam",
            "glued laminated timber",
            "胶合木",
            "木结构",
        ),
        inputs=(
            Param(
                "shape",
                "even: the depth is the same all along. pitched: straight slopes on top and a curve below.",
                kind="choice",
                choices=("even", "pitched"),
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth at midspan.", unit="mm", symbol="h_b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "inner_radius", "Radius of the lower edge.", unit="m", symbol="R", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "lamination",
                "Thickness of the laminations.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment", "Design moment at midspan.", unit="kN*m", symbol="M", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "moment_effect",
                "opens: the moment straightens the curve, as a load on top of an arched beam does. closes: it bends the curve further.",
                kind="choice",
                choices=("opens", "closes"),
                required=False,
                default="opens",
                default_reason="load on top of an arched beam",
            ),
            Param(
                "bending_strength",
                "Design bending strength without the factors for size and curve.",
                unit="MPa",
                symbol="f_m'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume_factor",
                "Factor for the size of the beam, from mechanical/J-5007.",
                symbol="k_v",
                required=False,
                default=1.0,
                default_reason="depth up to 300 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "beam_factor",
                "Factor for tipping φ_l by 5.1.4.",
                symbol="φ_l",
                required=False,
                default=1.0,
                default_reason="held against tipping",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "shear_strength",
                "Design shear strength.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_strength_90",
                "Design bearing strength across the grain.",
                unit="MPa",
                symbol="f_c,90",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "top_angle",
                "Slope of the top at midspan of a pitched beam, 2.5 to 30 degrees.",
                unit="deg",
                symbol="θ_T",
                required=False,
                hard_min=2.5,
                hard_max=30.0,
            ),
            Param(
                "bottom_angle",
                "Slope of the lower edge at the ends of a pitched beam. Brings the deflection.",
                unit="deg",
                symbol="θ_B",
                required=False,
                hard_min=0.0,
                hard_max=30.0,
            ),
            Param(
                "span",
                "Span of a pitched beam.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "curve_length",
                "Part of the span over which a pitched beam is curved.",
                unit="m",
                symbol="l_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load",
                "Load of a pitched beam: uniform, third_points for two equal loads, or midspan for one.",
                kind="choice",
                choices=("uniform", "third_points", "midspan"),
                required=False,
                default="uniform",
                default_reason="roof load",
            ),
            Param(
                "end_depth",
                "Depth at the ends of a pitched beam. Brings the deflection.",
                unit="mm",
                symbol="h_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "line_load",
                "Even characteristic load of a pitched beam. Brings the deflection.",
                unit="kN/m",
                symbol="q_k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Design modulus of elasticity. Brings the deflection.",
                unit="MPa",
                symbol="E",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("bending_stress", "Bending stress at midspan.", "MPa", "σ_m"),
            Output("shape_factor", "Factor of the bending stress for the pitch.", "1", "K_θ"),
            Output("curvature_factor", "Factor of the strength for the bent laminations.", "1", "k_r"),
            Output("bending_use", "Utilization in bending.", "1", "U_m"),
            Output("radial_stress", "Radial stress at midspan.", "MPa", "σ_r"),
            Output("radial_factor", "Factor of the radial stress.", "1", "K_r"),
            Output("load_factor", "Factor for the load and the shape.", "1", "C_r"),
            Output("radial_strength", "Radial strength that counts.", "MPa", "f_r"),
            Output("radial_use", "Utilization in the radial direction.", "1", "U_r"),
            Output("mean_radius", "Radius of the centre line.", "m", "R_m"),
            Output("deflection", "Deflection at midspan of a pitched beam under the even load.", "mm", "ω_c"),
            Output("equivalent_depth", "Depth of an even beam with the same deflection.", "mm", "h_eq"),
        ),
        formulas=(
            "σ_m = K_θ·6·M/(b·h_b²) ≤ min(φ_l, k_v)·k_r·f_m'",
            "K_θ = D + H·(h_b/R_m) + F·(h_b/R_m)² (pitched), 1 (even)",
            "k_r = 1 - 2000·(t/R)², R_m = R + h_b/2",
            "σ_r = 3·M/(2·R_m·b·h_b) ≤ f_r (even)",
            "σ_r = K_r·C_r·6·M/(b·h_b²) ≤ f_r (pitched), K_r = A + B·(h_b/R_m) + C·(h_b/R_m)²",
            "C_r = α + β·h_b/R_m (even load)",
            "f_r = f_v/3 (opens), f_c,90 (closes)",
            "ω_c = 5·q_k·l⁴/(32·E·b·h_eq³), h_eq = (h_a + h_b)·(0.5 + 0.735·tan θ_T) - 1.41·h_b·tan θ_B",
        ),
        assumptions=(
            "Rectangular section without holes at midspan.",
            "Between the rows of the tables straight lines hold, also between the slopes of Table E.0.1-3. The angles of the tables are in degrees, although the head of the column prints radians.",
            "For a beam of even depth the radial stress is the printed 3·M/(2·R_m·b·h), which is K_r = h/(4·R_m).",
        ),
        limitations=(
            GLU_SCOPE,
            "Check the straight sloped parts of a pitched beam with mechanical/J-6301 and the shear at the ends with mechanical/J-6102.",
            "The standard has no rule for radial steel, which other codes ask for or allow. Eurocode 5 also takes the volume under tension into account: mechanical/J-6409.",
        ),
        sources=(gb50708("4.2.1, 5.3.1 to 5.3.5, Annex E", "Equations 5.3.2-1 to 5.3.5-2 and E.0.1-1 to E.0.1-4."),),
        related=(
            "mechanical/J-6301",
            "mechanical/J-6409",
            "mechanical/J-6706",
            "mechanical/J-5007",
        ),
        formula=_formula,
    )
)
