"""mechanical/G-1210 — St Venant torsion constant of open and closed thin-walled sections."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1210"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
TYPES = ("open", "closed")
RECTANGLES = ("thin", "thick")

TORSION = Source(
    title="St Venant torsion of thin-walled sections (Timoshenko & Goodier, Theory of Elasticity; Bredt's "
    "formulas for closed sections)",
    license_status="public_domain",
    note="Open: I_t = Σ b·t³/3; a single thick rectangle has I_t = b·t³·(1/3 − 0.21·(t/b)·(1 − t⁴/(12·b⁴))). "
    "Closed single cell: I_t = 4·A_m²/Σ(l/t). Shear stress T·t/I_t (open) and T/(2·A_m·t) (closed).",
)


def rectangle_factor(b: float, t: float) -> float:
    """I_t/(b·t³) of a solid rectangle with long side b and short side t."""
    ratio = t / b
    return 1.0 / 3.0 - 0.21 * ratio * (1.0 - ratio**4 / 12.0)


def _formula(v, ctx):
    kind, model = v["section_type"], v["rectangle_model"]
    if kind not in TYPES:
        raise CalcError(
            "invalid_value",
            f"section_type = {kind!r} is not one of {', '.join(TYPES)}.",
            hint="Use open or closed.",
        )
    if model not in RECTANGLES:
        raise CalcError(
            "invalid_value",
            f"rectangle_model = {model!r} is not one of {', '.join(RECTANGLES)}.",
            hint="Use thin or thick.",
        )
    rows = v["walls"]
    if not 1 <= len(rows) <= 30:
        raise CalcError(
            "out_of_scope",
            f"{len(rows)} wall(s) given; {CALC_ID} takes 1 to 30 walls.",
            hint="Give between one and 30 walls.",
        )
    walls = [(max(r["length"], r["thickness"]), min(r["length"], r["thickness"])) for r in rows]
    t_max, t_min = max(t for _, t in walls), min(t for _, t in walls)
    out = {}
    if kind == "open":
        if model == "thick":
            it = sum(b * t**3 * rectangle_factor(b, t) for b, t in walls)
        else:
            it = sum(b * t**3 / 3.0 for b, t in walls)
            if any(t > b / 4.0 for b, t in walls):
                ctx.warn(
                    "thick_wall",
                    "A wall is thicker than a quarter of its length; b·t³/3 overestimates its torsion "
                    "constant. Use rectangle_model = thick for separate thick rectangles.",
                )
        modulus = it / t_max
    else:
        area = v["enclosed_area"]
        if area is None:
            raise CalcError(
                "missing_input",
                "enclosed_area is needed for a closed section.",
                hint="Give the area enclosed by the wall centre line.",
            )
        if len(walls) < 2:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: a closed section needs at least two walls. "
                "No result is returned.",
                hint="List every wall around the cell, or one entry per different thickness.",
            )
        perimeter = sum(b for b, _ in walls)
        if area > perimeter**2 / (4.0 * math.pi) * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"The enclosed area ({area:g} mm²) is larger than a circle of the same perimeter "
                f"({perimeter**2 / (4.0 * math.pi):.4g} mm²).",
                hint="Check the enclosed area and the wall lengths, which are measured on the centre line.",
            )
        it = 4.0 * area**2 / sum(b / t for b, t in walls)
        modulus = 2.0 * area * t_min
        out["perimeter"] = perimeter
    out["torsion_constant"] = it
    out["torsional_modulus"] = modulus
    if v["torque"] is not None:
        torque = v["torque"] * 1.0e6
        out["max_shear_stress"] = torque / modulus
        out["twist_rate"] = math.degrees(torque / (v["shear_modulus"] * it)) * 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="St Venant torsion constant of thin-walled sections",
        version="1.0.0",
        summary=(
            "St Venant torsion constant of a thin-walled section given as a list of walls. Open sections "
            "(I, channel, angle, tee and other shapes made of plates) use the sum of b·t³/3, with an option "
            "for separate thick rectangles; closed single-cell sections (boxes and tubes) use Bredt's "
            "formula with the area enclosed by the wall centre line. With a torque, the largest shear stress "
            "and the rate of twist are also returned."
        ),
        keywords=(
            "torsion constant",
            "St Venant torsion constant",
            "torsional constant J",
            "Bredt formula",
            "thin-walled open section torsion",
            "rate of twist",
            "扭转常数",
            "自由扭转常数",
            "抗扭惯性矩",
            "Bredt 公式",
            "闭口截面扭转",
            "开口薄壁截面",
        ),
        inputs=(
            Param("section_type", "Open section or closed single cell.", kind="choice", choices=TYPES),
            Param(
                "walls",
                "The walls of the section. For an open section list each plate; for a closed section list "
                "the walls around the cell, with lengths on the centre line.",
                kind="table",
                fields=(
                    Param("length", "Length of the wall.", unit="mm", **_POS),
                    Param("thickness", "Thickness of the wall.", unit="mm", **_POS),
                ),
            ),
            Param(
                "enclosed_area",
                "Area enclosed by the wall centre line. Closed sections only.",
                unit="mm**2",
                symbol="A_m",
                required=False,
                **_POS,
            ),
            Param(
                "rectangle_model",
                "Open sections: thin uses b·t³/3 for each wall; thick uses the solid-rectangle formula for "
                "each wall, for plates that are not connected along their long edges into a thin section.",
                kind="choice",
                choices=RECTANGLES,
                default="thin",
                default_reason="Usual thin-wall approximation.",
            ),
            Param("torque", "Torque on the section. Optional.", unit="kN*m", symbol="T", required=False, **_POS),
            Param(
                "shear_modulus",
                "Shear modulus, for the rate of twist.",
                unit="MPa",
                symbol="G",
                default=77000.0,
                default_reason="Structural steel, about 77 000 MPa (79 000 MPa in GB 50017, 81 000 MPa in EN 1993).",
                **_POS,
            ),
        ),
        outputs=(
            Output("torsion_constant", "St Venant torsion constant.", "mm**4", "I_t"),
            Output("torsional_modulus", "Torque per unit of largest shear stress.", "mm**3", "W_t"),
            Output("max_shear_stress", "Largest shear stress under the torque.", "MPa", "τ_max"),
            Output("twist_rate", "Twist per metre of length under the torque.", "deg/m", "θ'"),
            Output("perimeter", "Closed sections: length of the wall centre line.", "mm", intermediate=True),
        ),
        formulas=(
            "I_t = Σ b_i·t_i³/3",
            "I_t = 4·A_m²/Σ(l_i/t_i)",
            "τ_max = T·t_max/I_t",
            "τ_max = T/(2·A_m·t_min)",
            "θ' = T/(G·I_t)",
        ),
        assumptions=(
            "Uniform (St Venant) torsion: the section is free to warp. For open sections with restrained "
            "warping see G-3506 and G-3507.",
            "Closed sections have one cell and walls that are thin compared with the cell size.",
            "In an open section the largest shear stress is in the thickest wall.",
        ),
        limitations=(
            "Fillets and junction corrections of rolled shapes are not included; they raise the torsion "
            "constant of rolled I sections by roughly 10 to 30 percent.",
            "Multi-cell closed sections are not covered.",
            "Stress concentrations at re-entrant corners are not included.",
        ),
        sources=(TORSION,),
        related=("mechanical/G-3509", "mechanical/G-3506", "mechanical/G-1201", "mechanical/G-1211"),
        formula=_formula,
    )
)
