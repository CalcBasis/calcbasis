"""mechanical/C-8007 — Centre of gravity and mass moments of inertia of a machine foundation (GB 50040)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, is2974_1, positive
from ._machine import SCOPE

CALC_ID = "mechanical/C-8007"


def _formula(v, ctx):
    parts = []
    for r in v["blocks"]:
        if min(r["size_x"], r["size_y"], r["size_z"]) <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a box needs three sizes above zero.",
                hint="For a hole give the sizes and a negative density.",
            )
        mass = r["density"] * r["size_x"] * r["size_y"] * r["size_z"]
        parts.append((mass, r["x"], r["y"], r["z"], r["size_x"], r["size_y"], r["size_z"]))
    parts += [(r["mass"], r["x"], r["y"], r["z"], 0.0, 0.0, 0.0) for r in v["machines"] or ()]
    total = sum(p[0] for p in parts)
    if total <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the total mass is not above zero.", hint="Only holes have a negative density."
        )
    x, y, z = (sum(p[0] * p[i] for p in parts) / total for i in (1, 2, 3))
    if z <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the centre of gravity lies below the base.",
            hint="z counts upwards from the bottom of the base.",
        )

    def inertia(i, j):
        return sum(
            p[0]
            * ((p[i + 3] ** 2 + p[j + 3] ** 2) / 12.0 + (p[i] - (x, y, z)[i - 1]) ** 2 + (p[j] - (x, y, z)[j - 1]) ** 2)
            for p in parts
        )

    about_x, about_y, about_z = inertia(2, 3), inertia(1, 3), inertia(1, 2)
    ex, ey = 100.0 * abs(x) / v["base_x"], 100.0 * abs(y) / v["base_y"]
    limit = 3.0 if v["machine_type"] == "reciprocating" else 5.0
    use = 100.0 * max(ex, ey) / limit
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "eccentricity_exceeded",
            f"The eccentricity is {max(ex, ey):.3g} % of the side of the base, above {limit:.0f} %. Move the block, or count the extra moment.",
        )
    return {
        "mass": total,
        "centre_x": x,
        "centre_y": y,
        "centre_height": z,
        "eccentricity_x": ex,
        "eccentricity_y": ey,
        "utilization": use,
        "inertia_x": about_x,
        "inertia_y": about_y,
        "inertia_z": about_z,
        "base_inertia_x": about_x + total * z**2,
        "base_inertia_y": about_y + total * z**2,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Centre of gravity and mass moments of inertia of a machine foundation (GB 50040)",
        version="1.0.0",
        summary="Mass, centre of gravity, eccentricity and mass moments of inertia of a machine with its foundation built up from boxes and point masses, with the limits of GB 50040-2020, 3.2.3 and 5.1.3.",
        keywords=(
            "machine foundation",
            "centre of gravity",
            "mass moment of inertia",
            "eccentricity",
            "block foundation",
            "动力机器基础",
            "基组重心",
            "转动惯量",
            "偏心率",
            "偏心距",
            "质量惯性矩",
            "块体组合",
            "GB 50040",
        ),
        inputs=(
            Param(
                "blocks",
                "Boxes of concrete and of soil on the base, one row each. Give a hole a negative density.",
                kind="table",
                min_rows=1,
                max_rows=200,
                fields=(
                    Param("size_x", "Size along x.", unit="m", symbol="a_i", hard_min=0.0),
                    Param("size_y", "Size along y.", unit="m", symbol="b_i", hard_min=0.0),
                    Param("size_z", "Height.", unit="m", symbol="h_i", hard_min=0.0),
                    Param("x", "Centre along x, from the centre of the base.", unit="m", symbol="x_i"),
                    Param("y", "Centre along y, from the centre of the base.", unit="m", symbol="y_i"),
                    Param("z", "Height of the centre above the bottom of the base.", unit="m", symbol="z_i"),
                    Param("density", "Density, about 2.5 t/m³ for reinforced concrete.", unit="t/m**3", symbol="ρ_i"),
                ),
            ),
            Param(
                "machines",
                "Machines and other parts as point masses, one row each.",
                kind="table",
                min_rows=1,
                max_rows=200,
                required=False,
                fields=(
                    Param("mass", "Mass.", unit="t", symbol="m_i", hard_min=0.0),
                    Param("x", "Centre along x.", unit="m", symbol="x_i"),
                    Param("y", "Centre along y.", unit="m", symbol="y_i"),
                    Param("z", "Height of the centre above the bottom of the base.", unit="m", symbol="z_i"),
                ),
            ),
            positive("base_x", "Side of the base along x.", "m", "a"),
            positive("base_y", "Side of the base along y.", "m", "b"),
            Param(
                "machine_type",
                "Machine, for the limit of the eccentricity: 3 % for reciprocating machines, 5 % for others.",
                kind="choice",
                choices=("reciprocating", "other"),
                default="other",
                default_reason="the general limit",
            ),
        ),
        outputs=(
            Output("mass", "Total mass.", "t", "m"),
            Output("centre_height", "Height of the centre of gravity above the bottom of the base.", "m", "h_2"),
            Output("centre_x", "Centre of gravity along x.", "m", "x_c"),
            Output("centre_y", "Centre of gravity along y.", "m", "y_c"),
            Output("eccentricity_x", "Eccentricity over the side along x.", "percent", "ε_x"),
            Output("eccentricity_y", "Eccentricity over the side along y.", "percent", "ε_y"),
            Output("utilization", "Larger eccentricity over its limit.", "percent", "η"),
            Output(
                "inertia_x", "Mass moment of inertia about the x axis through the centre of gravity.", "t*m**2", "J_θ"
            ),
            Output(
                "inertia_y", "Mass moment of inertia about the y axis through the centre of gravity.", "t*m**2", "J_φ"
            ),
            Output(
                "inertia_z",
                "Mass moment of inertia about the vertical axis through the centre of gravity.",
                "t*m**2",
                "J_ψ",
            ),
            Output(
                "base_inertia_x",
                "Mass moment of inertia about the x direction at the bottom of the base.",
                "t*m**2",
                "J_θ0",
            ),
            Output(
                "base_inertia_y",
                "Mass moment of inertia about the y direction at the bottom of the base.",
                "t*m**2",
                "J_φ0",
            ),
        ),
        formulas=(
            "m = Σ m_i, box: m_i = ρ_i·a_i·b_i·h_i",
            "x_c = Σ m_i·x_i/m, y_c = Σ m_i·y_i/m, h_2 = Σ m_i·z_i/m",
            "ε_x = |x_c|/a, ε_y = |y_c|/b",
            "J_θ = Σ m_i·((b_i² + h_i²)/12 + (y_i − y_c)² + (z_i − h_2)²)",
            "J_φ = Σ m_i·((a_i² + h_i²)/12 + (x_i − x_c)² + (z_i − h_2)²)",
            "J_ψ = Σ m_i·((a_i² + b_i²)/12 + (x_i − x_c)² + (y_i − y_c)²)",
            "J_θ0 = J_θ + m·h_2², J_φ0 = J_φ + m·h_2²",
        ),
        assumptions=(
            "The sides of the boxes run along x and y.",
            "Machines count as point masses. Split a long machine into several points.",
        ),
        limitations=(
            SCOPE,
            "Products of inertia are not given. They vanish when the parts lie symmetric.",
            "For eccentricities above 5 % the standard asks to count the extra moment (3.2.3).",
        ),
        sources=(
            gb50040("3.2.3, 5.1.3", "Limits of the eccentricity."),
            is2974_1("5.4.2.2", "The same limit of 5 percent."),
        ),
        related=(
            "mechanical/C-8103",
            "mechanical/C-8101",
            "mechanical/C-8102",
            "mechanical/C-8003",
        ),
        formula=_formula,
    )
)
