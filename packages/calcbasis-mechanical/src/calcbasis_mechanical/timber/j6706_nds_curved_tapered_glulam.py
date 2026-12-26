"""mechanical/J-6706 — curved and tapered glulam beams (NDS)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_SCOPE, missing, nds2024, scope_error

CALC_ID = "mechanical/J-6706"


_C_VR = 0.72


def _need(v, *names: str) -> None:
    lost = [name for name in names if v[name] is None]
    if lost:
        raise missing(CALC_ID, f"shape {v['shape']} needs {', '.join(lost)}.", "Give all of them.")


def _curvature(v) -> float:
    """Factor C_c, 5.3.8."""
    ratio = v["lamination"] / (1000.0 * v["radius"])
    limit = 100.0 if v["species"] == "southern_pine_or_hardwood" else 125.0
    if ratio > (1.0 + 1e-9) / limit:
        raise scope_error(CALC_ID, f"t/R may not pass 1/{limit:.0f}.", "Use thinner laminations or a larger radius.")
    return 1.0 - 2000.0 * ratio**2


def _taper(v, slope: float, face: str) -> tuple[float, float]:
    """Factor C_I and all bending factors together, 5.3.9."""
    name = "cross_strength" if face == "compression" else "radial_strength"
    if v[name] is None:
        raise missing(CALC_ID, f"a taper on the {face} face needs {name}.", "Give the design value.")
    strength, volume, stability = v["bending_strength"], v["volume_factor"], v["beam_factor"]
    along = strength * slope / (v["shear_strength"] * _C_VR)
    factor = 1.0 / math.sqrt(1.0 + along**2 + (strength * slope**2 / v[name]) ** 2)
    if face == "compression":
        return factor, min(volume, factor * stability)
    return factor, min(stability, factor * volume)


def _leg(v, slope: float, end: float) -> tuple[float, float]:
    """Position and size of the largest bending stress in a part that grows from the small end, up to end."""
    span, small = 1000.0 * v["span"], v["depth"]
    place = min(span * small / (2.0 * small + slope * span), end)
    moment = v["line_load"] * place * (span - place) / 2.0
    return place, 6.0 * moment / (v["width"] * (small + slope * place) ** 2)


def _peak(v, moment: float):
    """Bending and radial stress at the ridge of a double-tapered curved beam, its slope and its equal depth."""
    small, large, span = v["depth"], v["large_depth"], 1000.0 * v["span"]
    top, low = math.tan(math.radians(v["roof_angle"])), math.tan(math.radians(v["soffit_angle"]))
    curved = 1000.0 * v["curved_length"]
    if top <= low or large <= small:
        raise scope_error(CALC_ID, "the beam must grow towards the ridge.", "Check the slopes and the depths.")
    if curved >= span:
        raise scope_error(CALC_ID, "curved_length must be below the span.", "Check the lengths.")
    bend = large / (1000.0 * v["radius"] + large / 2.0)
    if bend > 0.3 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "d_c/R_m may not pass 0.3.", "Use a larger radius.")
    shape = 0.27 * math.log(top) + 0.28 * math.log(span / curved) - 0.8 * bend + 1.0
    if shape <= 0.0:
        raise scope_error(CALC_ID, "the formula for C_rs gives no positive value here.", "Use a steeper roof.")
    plain = 6.0 * moment / (v["width"] * large**2)
    radial = (0.29 * bend + 0.32 * top**1.2) * min(shape, 1.0) * plain
    equal = (small + large) * (0.5 + 0.735 * top) - 1.41 * large * low
    return (1.0 + 2.7 * top) * plain, radial, top, low, equal


def _straight_depth(v) -> float:
    """Depth of the prismatic beam with the same deflection, 5.4.4.3."""
    small = v["depth"]
    growth = (v["large_depth"] - small) / small
    if growth <= 0.0:
        raise scope_error(CALC_ID, "large_depth must be above depth.", "Use J-6701 for a beam of constant depth.")
    first, low, second, high = (1.0, 0.66, 3.0, 0.62) if v["shape"] == "double_tapered" else (1.1, 0.46, 2.0, 0.43)
    if growth > second * (1.0 + 1e-9):
        raise scope_error(CALC_ID, f"(d_c - d_e)/d_e may not pass {second:.0f}.", "Use a deeper small end.")
    return small * (1.0 + (low if growth <= first else high) * growth)


def _formula(v, ctx):
    shape, width, span = v["shape"], v["width"], 1000.0 * v["span"]
    moment, load = v["line_load"] * span**2 / 8.0, v["line_load"]
    whole = min(v["volume_factor"], v["beam_factor"])
    curve = taper = 1.0
    radial = allowed_radial = movement = 0.0
    shear = _C_VR * v["shear_strength"]
    # sections: position, stress, factor
    sections = []
    if shape in ("curved", "double_tapered_curved"):
        _need(v, "radius", "lamination")
        curve = _curvature(v)
        allowed_radial = shear / 3.0
        if v["reinforced"] == "no":
            _need(v, "radial_strength")
            allowed_radial = min(allowed_radial, v["radial_strength"])
    if shape == "curved":
        depth = equal = v["depth"]
        middle = 1000.0 * v["radius"] + depth / 2.0
        radial = 1.5 * moment / (middle * width * depth)
        sections.append((span / 2.0, 6.0 * moment / (width * depth**2), curve * whole))
    elif shape == "double_tapered_curved":
        _need(v, "large_depth", "roof_angle", "curved_length")
        stress, radial, top, low, equal = _peak(v, moment)
        slope = math.tan(math.atan(top) - math.atan(low))
        taper, factor = _taper(v, slope, "compression")
        place, leg = _leg(v, slope, (span - 1000.0 * v["curved_length"]) / 2.0)
        sections += [(span / 2.0, stress, curve * whole), (place, leg, factor)]
    else:
        _need(v, "large_depth")
        equal = _straight_depth(v)
        reach = span / 2.0 if shape == "double_tapered" else span
        slope = (v["large_depth"] - v["depth"]) / reach
        taper, factor = _taper(v, slope, v["taper_face"])
        sections.append((*_leg(v, slope, reach), factor))
    place, stress, factor = max(sections, key=lambda x: x[1] / x[2])
    allowed = v["bending_strength"] * factor
    shear_stress = 0.75 * load * span / (width * v["depth"])
    deflection = 5.0 * load * span**4 / (32.0 * v["modulus"] * width * equal**3)
    if shape == "double_tapered_curved":
        movement = 2.0 * (span / 2.0 * top + (v["depth"] - v["large_depth"]) / 2.0) * deflection / span
    use = max(stress / allowed, shear_stress / shear, radial / allowed_radial if allowed_radial else 0.0)
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "Bending, shear or radial tension is above its design value.")
    return {
        "utilization": use,
        "bending_stress": stress,
        "allowed_bending": allowed,
        "critical_position": place / 1000.0,
        "curvature_factor": curve,
        "interaction_factor": taper,
        "radial_stress": radial,
        "allowed_radial": allowed_radial,
        "shear_stress": shear_stress,
        "allowed_shear": shear,
        "deflection": deflection,
        "end_movement": movement,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Curved and tapered glulam beams (NDS)",
        version="1.0.0",
        summary="Bending with the curvature and taper factors, radial tension, shear and deflection of a simply supported curved, double-tapered curved, single-tapered or double-tapered glulam beam under an even load.",
        keywords=(
            "glulam",
            "curved beam",
            "tapered beam",
            "pitched cambered beam",
            "radial tension",
            "radial stress",
            "curvature factor",
            "stress interaction factor",
            "CI",
            "Cc",
            "胶合木",
            "曲梁",
            "变截面梁",
            "坡梁",
            "径向应力",
            "横纹受拉",
            "曲率系数",
            "NDS",
            "NDS 2024",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param(
                "shape",
                "curved: constant depth. double_tapered_curved: curved soffit and a ridge in the middle. single_tapered, double_tapered: straight, with one or two slopes.",
                kind="choice",
                choices=("curved", "double_tapered_curved", "single_tapered", "double_tapered"),
            ),
            Param("width", "Width of the beam.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "depth",
                "Depth of a curved beam, or the depth at the small end of the others.",
                unit="mm",
                symbol="d_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "large_depth",
                "Depth at the ridge or at the large end. Not for a curved beam.",
                unit="mm",
                symbol="d_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("span", "Span.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "line_load", "Even load along the span.", unit="kN/m", symbol="w", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "bending_strength",
                "Adjusted bending design value without C_L, C_V, C_c and C_I.",
                unit="MPa",
                symbol="F_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Adjusted shear design value without C_vr = 0.72.",
                unit="MPa",
                symbol="F_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Adjusted modulus of elasticity.",
                unit="MPa",
                symbol="E'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume_factor",
                "Volume factor.",
                symbol="C_V",
                required=False,
                default=1.0,
                default_reason="no size effect",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "beam_factor",
                "Beam stability factor.",
                symbol="C_L",
                required=False,
                default=1.0,
                default_reason="braced along its length",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "radius",
                "Curved shapes: radius of the inside face.",
                unit="m",
                symbol="R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lamination",
                "Curved shapes: thickness of the laminations.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "species",
                "Sets the smallest radius: t/R up to 1/100 for hardwoods and southern pine, 1/125 for other softwoods.",
                kind="choice",
                choices=("other_softwood", "southern_pine_or_hardwood"),
                required=False,
                default="other_softwood",
                default_reason="the lower limit",
            ),
            Param(
                "radial_strength",
                "Curved shapes and a taper on the tension face: adjusted radial tension design value. Southern pine: F_v·0.72/3. Other softwoods: the same in wind and earthquake, else 15 psi before the factors for moisture and heat.",
                unit="MPa",
                symbol="F_rt'",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reinforced",
                "Curved shapes: yes if steel rods or screws carry the whole radial tension.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="plain wood",
            ),
            Param(
                "roof_angle",
                "double_tapered_curved: slope of the top.",
                unit="deg",
                symbol="φ_T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=45.0,
            ),
            Param(
                "soffit_angle",
                "double_tapered_curved: slope of the soffit at the ends.",
                unit="deg",
                symbol="φ_B",
                required=False,
                default=0.0,
                default_reason="level soffit at the ends",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "curved_length",
                "double_tapered_curved: length between the points where the curve begins and ends.",
                unit="m",
                symbol="l_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "taper_face",
                "Straight tapered beams: the face that is cut.",
                kind="choice",
                choices=("compression", "tension"),
                required=False,
                default="compression",
                default_reason="the upper face",
            ),
            Param(
                "cross_strength",
                "Taper on the compression face: adjusted design value across the grain.",
                unit="MPa",
                symbol="F_c⊥'",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("bending_stress", "Bending stress where bending governs.", "MPa", "f_b"),
            Output("allowed_bending", "Bending design value there, with all factors.", "MPa", "F_b'"),
            Output("critical_position", "Distance of that section from the small end or from the support.", "m", "x"),
            Output("curvature_factor", "Curvature factor. 1 for a straight beam.", "1", "C_c"),
            Output("interaction_factor", "Factor for the taper. 1 without a taper.", "1", "C_I"),
            Output("radial_stress", "Radial tension at midspan. 0 for a straight beam.", "MPa", "f_r"),
            Output("allowed_radial", "Largest radial tension. 0 for a straight beam.", "MPa", "F_r"),
            Output("shear_stress", "Shear stress at the small end.", "MPa", "f_v"),
            Output("allowed_shear", "Shear design value with C_vr.", "MPa", "F_v'"),
            Output("deflection", "Largest deflection.", "mm", "Δ_c"),
            Output(
                "end_movement",
                "double_tapered_curved: outward movement at either support. 0 for the others.",
                "mm",
                "Δ_H",
            ),
        ),
        formulas=(
            "curved: f_r = 3·M/(2·R_m·b·d), C_c = 1 - 2000·(t/R)², R_m = R + d/2",
            "ridge: f_b = (1 + 2.7·tan φ_T)·6·M/(b·d_c²), f_r = K_rs·C_rs·6·M/(b·d_c²)",
            "K_rs = 0.29·d_c/R_m + 0.32·(tan φ_T)^1.2, C_rs = 0.27·ln(tan φ_T) + 0.28·ln(L/l_c) - 0.8·d_c/R_m + 1 ≤ 1",
            "taper: C_I = 1/√(1 + (F_b·tan θ/(F_v·C_vr))² + (F_b·tan²θ/F_c⊥')²), with F_rt' for a cut tension face",
            "critical section of a taper: x = L·d_e/(2·d_e + L·tan θ)",
            "F_b' = F_b·C_c·min(C_V, C_L); compression taper: F_b·min(C_V, C_I·C_L); tension taper: F_b·min(C_L, C_I·C_V)",
            "F_r = min(F_rt', F_v'/3), F_v' = 0.72·F_v, f_v = 1.5·w·L/(2·b·d_e)",
            "Δ_c = 5·w·L⁴/(32·E'·b·d_q³)",
            "d_q = (d_e + d_c)·(0.5 + 0.735·tan φ_T) - 1.41·d_c·tan φ_B; double taper: d_e·(1 + 0.66·C_y) or 0.62 above C_y = 1; single taper: 0.46, or 0.43 above 1.1; C_y = (d_c - d_e)/d_e",
            "Δ_H = 2·h·Δ_c/L, h = L/2·tan φ_T + d_e/2 - d_c/2",
        ),
        assumptions=(
            "The beam is simply supported, and the load acts down, so that the moment opens a curved beam and pulls its layers apart.",
            "The shear force counts in full, because 3.4.2.2 may not be used for these shapes.",
            "The straight legs of a double-tapered curved beam grow with the difference of the two slopes.",
            "The deflection of a curved beam is that of a straight beam with the same section and span.",
        ),
        limitations=(
            NDS_SCOPE,
            "With a moment that closes the curve the radial stress is compression; compare it with F_c⊥' yourself.",
            "The end movement of a beam of constant curved depth is not given, although the code asks you to allow for it.",
            "The code does not recommend a taper on the tension face. Beams that are cut on site lose their best layers; reduce F_b and E as the maker says.",
            "Arches and other loads are not covered. The reinforcement itself is not designed here.",
        ),
        sources=(
            nds2024(
                "5.2.8, 5.3.8 to 5.3.10, 5.4.1, 5.4.2, 5.4.4",
                "Curvature, stress interaction and shear factors, curved, double-tapered curved and tapered straight beams.",
            ),
        ),
        related=(
            "mechanical/J-6701",
            "mechanical/J-6702",
            "mechanical/J-9204",
            "mechanical/J-6405",
        ),
        formula=_formula,
    )
)
