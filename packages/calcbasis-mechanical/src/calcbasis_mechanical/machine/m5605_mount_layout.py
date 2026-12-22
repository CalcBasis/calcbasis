"""mechanical/M-5605 — machine on several mounts: loads, tilt and natural frequencies."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._isolation import GRAVITY, ISOLATION

CALC_ID = "mechanical/M-5605"


def _solve(a, b):
    """Solution of three linear equations by Cramer's rule."""

    def det(m):
        return (
            m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
            - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
        )

    whole = det(a)
    return [det([[b[i] if j == k else a[i][j] for j in range(3)] for i in range(3)]) / whole for k in range(3)]


def _eigenvalues(a):
    """Eigenvalues of a symmetric 3×3 matrix in rising order (Jacobi rotations)."""
    a = [row[:] for row in a]
    for _ in range(60):
        p, q = max(((0, 1), (0, 2), (1, 2)), key=lambda x: abs(a[x[0]][x[1]]))
        if abs(a[p][q]) <= 1e-15 * max(abs(a[i][i]) for i in range(3)):
            break
        turn = 0.5 * math.atan2(2.0 * a[p][q], a[q][q] - a[p][p])
        c, s = math.cos(turn), math.sin(turn)
        for k in range(3):
            a[k][p], a[k][q] = c * a[k][p] - s * a[k][q], s * a[k][p] + c * a[k][q]
        for k in range(3):
            a[p][k], a[q][k] = c * a[p][k] - s * a[q][k], s * a[p][k] + c * a[q][k]
    return sorted(a[i][i] for i in range(3))


def _formula(v, ctx):
    mass, rows = v["mass"], v["mounts"]
    points = [(r["x"] - v["centre_x"], r["y"] - v["centre_y"], r["stiffness"]) for r in rows]  # mm, N/mm
    total = sum(k for _, _, k in points)
    ex, ey = (sum(p[i] * p[2] for p in points) / total for i in (0, 1))
    kxx = sum(k * (x - ex) ** 2 for x, _, k in points)
    kyy = sum(k * (y - ey) ** 2 for _, y, k in points)
    kxy = sum(k * (x - ex) * (y - ey) for x, y, k in points)
    if kxx * kyy - kxy**2 <= 1e-9 * max(kxx, kyy) ** 2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: all mounts lie on one line, so the machine tips over.",
            hint="Give at least three mounts that do not lie on one line.",
        )
    weight = mass * GRAVITY
    s1 = [sum(k * a * b for (x, y, k) in points for a, b in [(f(x, y), g(x, y))]) for f, g in _PAIRS]
    matrix = [[s1[0], s1[1], s1[2]], [s1[1], s1[3], s1[4]], [s1[2], s1[4], s1[5]]]
    sink, by_x, by_y = _solve(matrix, [weight, 0.0, 0.0])
    loads = [k * (sink + by_x * x + by_y * y) for x, y, k in points]
    sinks = [load / k for load, (_, _, k) in zip(loads, points, strict=True)]
    out = {
        "largest_load": max(loads),
        "largest_load_mount": float(loads.index(max(loads)) + 1),
        "smallest_load": min(loads),
        "smallest_load_mount": float(loads.index(min(loads)) + 1),
        "largest_deflection": max(sinks),
        "smallest_deflection": min(sinks),
        "tilt": math.degrees(math.atan(math.hypot(by_x, by_y))),
        "stiffness_centre_x": ex + v["centre_x"],
        "stiffness_centre_y": ey + v["centre_y"],
        "eccentricity": math.hypot(ex, ey),
        "uncoupled_frequency": math.sqrt(total * 1000.0 / mass) / (2.0 * math.pi),
    }
    about_x, about_y = v["inertia_x"], v["inertia_y"]
    if (about_x is None) != (about_y is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: only one of the two inertias is given.",
            hint="Give inertia_x and inertia_y to get the natural frequencies, or none of them.",
        )
    if about_x is not None:
        # coordinates: z, turn about y times its radius (slope along x), turn about x (slope along y); SI units
        scale = [math.sqrt(mass), math.sqrt(about_y), math.sqrt(about_x)]
        size = [1.0, 1e-3, 1e-3]
        stiff = [
            [matrix[i][j] * 1000.0 * size[i] * size[j] / (scale[i] * scale[j]) for j in range(3)] for i in range(3)
        ]
        for name, square in zip(("first", "second", "third"), _eigenvalues(stiff), strict=True):
            out[f"{name}_natural_frequency"] = math.sqrt(max(square, 0.0)) / (2.0 * math.pi)
    if min(loads) < -1e-9 * weight:
        ctx.warn(
            "mount_lifts", "A mount would have to pull. The machine lifts off there; move the mounts or the weight."
        )
    if max(sinks) > 1.1 * min(sinks) * (1.0 + 1e-9):
        ctx.warn(
            "uneven_deflection",
            "The mounts sink by different amounts, by more than 10 %, so the machine stands askew and its motions couple. Use "
            "stiffer mounts where the load is larger, or level the machine.",
        )
    return out


_ONE, _X, _Y = (lambda x, y: 1.0), (lambda x, y: x), (lambda x, y: y)
_PAIRS = ((_ONE, _ONE), (_ONE, _X), (_ONE, _Y), (_X, _X), (_X, _Y), (_Y, _Y))


register(
    Calculation(
        id=CALC_ID,
        name="Machine on several vibration mounts: loads, tilt and natural frequencies",
        version="1.0.0",
        summary="Load and deflection of the mounts under a machine whose weight is not centred, its tilt, and the three natural "
        "frequencies of bouncing and rocking.",
        keywords=(
            "mount layout",
            "load per mount",
            "centre of gravity",
            "elastic centre",
            "rocking frequency",
            "machine feet",
            "多点隔振",
            "隔振器布置",
            "重心偏置",
            "支点受力",
            "摇摆固有频率",
        ),
        inputs=(
            positive("mass", "Mass of the machine with its base.", "kg", "m"),
            Param(
                "mounts",
                "Mounts with their place in plan and their vertical stiffness, one row each.",
                kind="table",
                fields=(
                    Param("x", "Place of the mount along the machine.", unit="mm", symbol="x_i"),
                    Param("y", "Place of the mount across the machine.", unit="mm", symbol="y_i"),
                    positive("stiffness", "Vertical dynamic stiffness of the mount.", "N/mm", "k_i"),
                ),
                min_rows=3,
            ),
            Param(
                "centre_x",
                "Centre of gravity along the machine.",
                unit="mm",
                symbol="x_S",
                default=0.0,
                default_reason="the origin is set at the centre of gravity",
            ),
            Param(
                "centre_y",
                "Centre of gravity across the machine.",
                unit="mm",
                symbol="y_S",
                default=0.0,
                default_reason="the origin is set at the centre of gravity",
            ),
            positive(
                "inertia_x",
                "Inertia of the machine about the x axis through its centre of gravity.",
                "kg*m**2",
                "J_x",
                required=False,
            ),
            positive(
                "inertia_y",
                "Inertia about the y axis through the centre of gravity.",
                "kg*m**2",
                "J_y",
                required=False,
            ),
        ),
        outputs=(
            Output("largest_load", "Largest load on a mount.", "N", "F_max"),
            Output("largest_load_mount", "Row of that mount.", "1"),
            Output("smallest_load", "Smallest load on a mount.", "N", "F_min"),
            Output("smallest_load_mount", "Row of that mount.", "1"),
            Output("largest_deflection", "Largest static deflection.", "mm", "δ_max"),
            Output("smallest_deflection", "Smallest static deflection.", "mm", "δ_min"),
            Output("tilt", "Angle by which the machine stands askew.", "deg", "θ"),
            Output("stiffness_centre_x", "Centre of stiffness along the machine.", "mm", "x_C"),
            Output("stiffness_centre_y", "Centre of stiffness across the machine.", "mm", "y_C"),
            Output("eccentricity", "Distance from the centre of gravity to the centre of stiffness.", "mm", "e"),
            Output("uncoupled_frequency", "Vertical natural frequency without rocking.", "Hz", "f_0"),
            Output("first_natural_frequency", "First natural frequency with rocking.", "Hz", "f_1"),
            Output("second_natural_frequency", "Second natural frequency.", "Hz", "f_2"),
            Output("third_natural_frequency", "Third natural frequency.", "Hz", "f_3"),
        ),
        formulas=(
            "δ_i = δ_S + a·(x_i − x_S) + b·(y_i − y_S), F_i = k_i·δ_i",
            "Σ F_i = m·g, Σ F_i·(x_i − x_S) = 0, Σ F_i·(y_i − y_S) = 0",
            "tan θ = √(a² + b²)",
            "x_C = Σ k_i·x_i/Σ k_i, y_C = Σ k_i·y_i/Σ k_i, e = √((x_C − x_S)² + (y_C − y_S)²)",
            "f_0 = √(Σ k_i/m)/(2π)",
            "f_1, f_2, f_3: det(K − (2π·f)²·M) = 0, M = diag(m, J_y, J_x)",
        ),
        assumptions=(
            "Machine and base are rigid, the mounts are linear and the angles are small.",
            "The machine moves up and down and rocks about both axes. Sideways motion is not included.",
        ),
        limitations=(
            "Mounts are also soft sideways. If the centre of gravity lies high above them, rocking couples with the sideways motion "
            "and the lowest frequencies drop.",
        ),
        sources=(ISOLATION,),
        related=("mechanical/M-5604", "mechanical/M-5009"),
        formula=_formula,
    )
)
