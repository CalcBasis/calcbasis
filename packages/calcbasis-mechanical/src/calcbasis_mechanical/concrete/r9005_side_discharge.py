"""mechanical/R-9005 — Pressures in a round silo that empties at its side (GB 50077)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._silo import SCOPE_SILO, gb50077

CALC_ID = "mechanical/R-9005"

SHARES = (0.25, 0.4, 0.6)
"""r_c/r of B.0.8"""


def channel(share, rough):
    """middle, contact angle, angle in the channel, wall arc, inner arc and area, for a silo of radius 1"""
    middle = rough * (1.0 - share) + (1.0 - rough) * math.sqrt(1.0 - share)
    contact = math.acos(min((1.0 + middle**2 - share**2) / (2.0 * middle), 1.0))
    inner = math.acos(max(min((math.cos(contact) - middle) / share, 1.0), -1.0))
    area = (math.pi - inner) * share**2 + contact - share * math.sin(inner - contact)
    return middle, contact, inner, 2.0 * contact, 2.0 * share * (math.pi - inner), area


def _formula(v, ctx):
    r, wall, phi = v["diameter"] / 2.0, v["wall_friction"], math.radians(v["friction_angle"])
    slip = math.tan(phi)
    if wall > slip:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall friction is larger than the friction in the goods, tan φ = {slip:.3g}.",
            hint="The goods then slip in themselves. Use at most tan φ.",
        )
    k = v["side_ratio"]
    if k is None:
        k = math.tan(math.pi / 4.0 - phi / 2.0) ** 2
    radius = r / 2.0
    weight, depth = v["unit_weight"], v["depth"]
    rest = weight * radius / wall * (1.0 - math.exp(-wall * k * depth / radius))

    def flow(share):
        middle, contact, inner, outer_arc, inner_arc, area = channel(share, wall / slip)
        reach = area * r / (k * (outer_arc * wall + inner_arc * slip))
        low = k * weight * reach * (1.0 - math.exp(-depth / reach))
        return low, reach, middle, contact, inner, area

    shares = SHARES if v["channel_share"] is None else (v["channel_share"],)
    share = max(shares, key=lambda x: rest - flow(x)[0])
    low, reach, middle, contact, inner, area = flow(share)
    high = 2.0 * rest - low
    if low > rest:
        ctx.warn(
            "no_drop",
            "The pressure in the channel is not lower than beside it. The rule for the high pressure does not fit.",
        )
    return {
        "still_pressure": rest,
        "channel_pressure": low,
        "edge_pressure": high,
        "pressure_jump": high - low,
        "still_friction": wall * rest,
        "channel_friction": wall * low,
        "edge_friction": wall * high,
        "channel_radius": share * r,
        "channel_middle": middle * r,
        "contact_angle": math.degrees(contact),
        "channel_angle": math.degrees(inner),
        "channel_area": area * r**2,
        "flow_depth": reach,
        "side_ratio_used": k,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressures in a round silo that empties at its side (GB 50077)",
        version="1.0.0",
        summary="Pressures on the wall of a round silo when the goods flow in a pipe-shaped channel along one side: low pressure in the channel, high pressure beside it, and the wall friction, to GB 50077, annex B.",
        keywords=(
            "eccentric discharge",
            "side discharge",
            "flow channel",
            "silo wall",
            "uneven pressure",
            "偏心卸料",
            "仓侧卸料",
            "流动腔",
            "筒仓",
            "贮料压力",
            "GB 50077",
        ),
        inputs=(
            positive("diameter", "Inner diameter of the silo.", "m", "d_n"),
            positive("depth", "Depth of the level below the surface of the goods.", "m", "z"),
            positive("unit_weight", "Unit weight of the goods.", "kN/m**3", "γ"),
            Param(
                "wall_friction",
                "Friction factor between the goods and the wall. Use the smallest value.",
                unit="1",
                symbol="μ",
                hard_min=0.05,
                hard_max=0.9,
            ),
            Param(
                "friction_angle",
                "Angle of inner friction of the goods. Use the largest value.",
                unit="deg",
                symbol="φ",
                hard_min=10.0,
                hard_max=60.0,
            ),
            Param(
                "side_ratio",
                "Side pressure over vertical pressure. tan²(45° − φ/2) if left out.",
                unit="1",
                symbol="K",
                required=False,
                hard_min=0.1,
                hard_max=1.0,
            ),
            Param(
                "channel_share",
                "Radius of the flow channel over the radius of the silo. The worst of 0.25, 0.4 and 0.6 if left out.",
                unit="1",
                symbol="n",
                required=False,
                hard_min=0.1,
                hard_max=0.9,
            ),
        ),
        outputs=(
            Output("still_pressure", "Pressure on the wall far from the channel, from goods at rest.", "kPa", "p_hf"),
            Output("channel_pressure", "Pressure on the wall inside the channel.", "kPa", "p_hc"),
            Output("edge_pressure", "High pressure on the wall just beside the channel.", "kPa", "p_ha"),
            Output("pressure_jump", "Difference between these two pressures.", "kPa", "Δ p"),
            Output("still_friction", "Friction on the wall far from the channel.", "kPa", "p_wf"),
            Output("channel_friction", "Friction on the wall inside the channel.", "kPa", "p_wc"),
            Output("edge_friction", "Friction on the wall beside the channel.", "kPa", "p_wa"),
            Output("channel_radius", "Radius of the channel.", "m", "r_c"),
            Output("channel_middle", "Distance of its middle from the middle of the silo.", "m", "e_c"),
            Output("contact_angle", "Half of the angle over which the channel touches the wall.", "deg", "θ_c"),
            Output("channel_angle", "The same angle seen from the middle of the channel.", "deg", "ψ"),
            Output("channel_area", "Area of the channel.", "m**2", "A_c"),
            Output("flow_depth", "Depth that sets how fast the pressure in the channel grows.", "m", "z_oc"),
            Output("side_ratio_used", "Side pressure over vertical pressure that was used.", "1", "k_s"),
        ),
        formulas=(
            "p_ha = 2·p_hf − p_hc",
            "p_hc = K·γ·z_oc·(1 − e^(−z/z_oc)), z_oc = A_c/[K·(U_w·μ + U_s·tan(φ))]",
            "p_hf = γ·ρ/μ·(1 − e^(−μ·K·z/ρ)), ρ = d_n/4",
            "e_c = r·[η·(1 − n) + (1 − η)·√(1 − n)], η = μ/tan(φ), n = r_c/r",
            "cos(θ_c) = (r² + e_c² − r_c²)/(2·r·e_c), sin(ψ) = r·sin(θ_c)/r_c",
            "U_w = 2·θ_c·r, U_s = 2·r_c·(π − ψ)",
            "A_c = (π − ψ)·r_c² + θ_c·r² − r·r_c·sin(ψ − θ_c)",
            "p_wf = μ·p_hf, p_wc = μ·p_hc, p_wa = μ·p_ha",
        ),
        assumptions=(
            "The channel is a vertical pipe with a constant radius that touches the wall.",
            "The high pressure acts on both sides of the channel, each time over the angle θ_c.",
            "The depth z is measured from the surface of the goods, or from the centre of gravity of the heap on top.",
        ),
        limitations=(
            SCOPE_SILO,
            "In the copy that was read, equation B.0.7-1 shows one bracket at a wrong place. The form of EN 1991-4, equation 5.55, is used here: with it, a channel as wide as the silo has its middle at the middle of the silo.",
            "The code asks for this check when the outlet is at least 0.25·d_n off the middle.",
            "The uneven pressure bends the wall. That moment needs a ring analysis or a shell model.",
            "These are characteristic values without partial factors.",
        ),
        sources=(gb50077("Annex B and 4.2.2", "Flow channel at the side of the silo and the pressures on the wall."),),
        related=(
            "mechanical/R-9004",
            "mechanical/R-9001",
            "mechanical/R-9006",
        ),
        formula=_formula,
    )
)
