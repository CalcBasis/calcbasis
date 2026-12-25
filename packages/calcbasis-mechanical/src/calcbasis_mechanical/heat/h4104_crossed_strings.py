"""mechanical/H-4104 — view factor of long strips by crossed strings."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error
from ._radiation import AHTT_VIEW

CALC_ID = "mechanical/H-4104"


STRINGS = own(
    "Rule of the crossed strings",
    "Derived from the sum and the reciprocity of the view factors in triangles and quadrilaterals of flat sides; "
    "the rule is named after H. C. Hottel.",
)


def _formula(v, ctx):
    a1, b1, a2, b2 = ((v[f"x_{n}"], v[f"y_{n}"]) for n in ("1a", "1b", "2a", "2b"))
    width_1, width_2 = math.dist(a1, b1), math.dist(a2, b2)
    if width_1 == 0.0 or width_2 == 0.0:
        raise scope_error(CALC_ID, "a strip has no width.", "Its two edges must differ.")

    def side(p, q, r, width):  # signed distance of r from the line through p and q
        d = ((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])) / width
        return 0.0 if abs(d) < 1e-9 * max(width_1, width_2) else d

    for p, q, r, s, width in ((a1, b1, a2, b2, width_1), (a2, b2, a1, b1, width_2)):
        one, two = side(p, q, r, width), side(p, q, s, width)
        if one * two < 0.0:
            raise scope_error(
                CALC_ID, "one strip lies on both sides of the other.", "Cut it where the line of the other meets it."
            )
        if one == two == 0.0:
            raise scope_error(CALC_ID, "both strips lie in one plane and do not see each other.", "Check the points.")
    first, second = math.dist(a1, a2) + math.dist(b1, b2), math.dist(a1, b2) + math.dist(b1, a2)
    crossed, uncrossed = max(first, second), min(first, second)
    for name, width in (("profile_1", width_1), ("profile_2", width_2)):
        if v[name] is not None and v[name] < width * (1.0 - 1e-9):
            raise scope_error(
                CALC_ID, f"{name} is shorter than the straight line.", "Give the length of the bent line."
            )
    width_1, width_2 = v["profile_1"] or width_1, v["profile_2"] or width_2
    half = (crossed - uncrossed) / 2.0
    return {
        "view_factor": half / width_1,
        "view_factor_back": half / width_2,
        "to_rest": 1.0 - half / width_1,
        "width_1": width_1,
        "width_2": width_2,
        "crossed": crossed,
        "uncrossed": uncrossed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="View factor between two long strips in any position (crossed strings)",
        version="1.0.0",
        summary=(
            "View factor between two flat surfaces that are very long in one direction, from the coordinates of "
            "their edges in the cross section: ducts, gaps, lamps with reflectors, strips in a furnace. Bent "
            "surfaces enter with the length of their profile."
        ),
        keywords=(
            "crossed strings method",
            "Hottel string rule",
            "view factor two-dimensional strips",
            "view factor long duct walls",
            "view factor from coordinates",
            "交叉线法",
            "角系数 无限长表面",
            "霍特尔交叉线",
            "长条角系数",
            "二维角系数",
        ),
        inputs=(
            Param("x_1a", "Edge a of strip 1, first coordinate.", unit="mm", symbol="x_1a"),
            Param("y_1a", "Edge a of strip 1, second coordinate.", unit="mm", symbol="y_1a"),
            Param("x_1b", "Edge b of strip 1, first coordinate.", unit="mm", symbol="x_1b"),
            Param("y_1b", "Edge b of strip 1, second coordinate.", unit="mm", symbol="y_1b"),
            Param("x_2a", "Edge a of strip 2, first coordinate.", unit="mm", symbol="x_2a"),
            Param("y_2a", "Edge a of strip 2, second coordinate.", unit="mm", symbol="y_2a"),
            Param("x_2b", "Edge b of strip 2, first coordinate.", unit="mm", symbol="x_2b"),
            Param("y_2b", "Edge b of strip 2, second coordinate.", unit="mm", symbol="y_2b"),
            positive(
                "profile_1",
                "Length of the profile of surface 1 if it is not flat but fills the same edges.",
                "mm",
                "L_p1",
                required=False,
            ),
            positive("profile_2", "The same for surface 2.", "mm", "L_p2", required=False),
        ),
        outputs=(
            Output("view_factor", "View factor from surface 1 to surface 2.", "1", "F_12"),
            Output("view_factor_back", "View factor from surface 2 to surface 1.", "1", "F_21"),
            Output("to_rest", "Share of surface 1 that goes elsewhere, to itself included.", "1", "F_1r"),
            Output("width_1", "Width of surface 1.", "mm", "L_1"),
            Output("width_2", "Width of surface 2.", "mm", "L_2"),
            Output("crossed", "Sum of the two crossed strings.", "mm", "S_c"),
            Output("uncrossed", "Sum of the two uncrossed strings.", "mm", "S_u"),
        ),
        formulas=(
            "d(P, Q) = √((x_P − x_Q)² + (y_P − y_Q)²)",
            "S_c, S_u: the greater and the smaller of d(1a, 2a) + d(1b, 2b) and d(1a, 2b) + d(1b, 2a)",
            "F_12 = (S_c − S_u)/(2·L_1), F_21 = F_12·L_1/L_2, F_1r = 1 − F_12",
            "L_1 = d(1a, 1b), L_2 = d(2a, 2b), or the length of the profile",
        ),
        assumptions=(
            "Both surfaces are diffuse and at least about ten times as long as they are wide or far apart.",
            "Each strip lies wholly on one side of the other, and nothing stands between them.",
        ),
        limitations=(
            "Strips that see each other only in part are refused; cut them at the line of sight.",
            "A profile must stay behind the straight line between its edges, as seen from the other surface.",
        ),
        sources=(
            STRINGS,
            AHTT_VIEW,
        ),
        related=(
            "mechanical/H-4101",
            "mechanical/H-4102",
            "mechanical/H-4004",
        ),
        formula=_formula,
    )
)
