"""mechanical/A-9706 — change from steel to aluminium (statics)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import YOUNG, choice, positive
from ._sheet_shell import mechanics

CALC_ID = "mechanical/A-9706"


def _formula(v, ctx):
    stiff = v["steel_modulus"] / YOUNG
    strong = v["steel_strength"] / v["aluminium_strength"]
    light = v["density"] / v["steel_density"]
    scale = {"stiffness": stiff**0.25, "bending": strong ** (1.0 / 3.0), "axial": strong**0.5}
    wanted = {"stiffness": ("stiffness",), "strength": ("bending", "axial"), "both": tuple(scale)}[v["target"]]
    factor = max(scale[name] for name in wanted)
    out = {"stiffness_ratio": stiff, "strength_ratio": strong, "scale": factor, "mass_ratio": factor**2 * light}
    plate = {
        "stiffness": stiff ** (1.0 / 3.0),
        "strength": max(strong**0.5, strong),
        "both": max(stiff ** (1.0 / 3.0), strong**0.5, strong),
    }
    out["plate_factor"] = plate[v["target"]]
    out["plate_mass_ratio"] = out["plate_factor"] * light
    if v["steel_inertia"] is not None:
        out["inertia"] = v["steel_inertia"] * stiff
    if v["steel_modulus_w"] is not None:
        out["section_modulus"] = v["steel_modulus_w"] * strong
    if v["steel_area"] is not None:
        out["area"] = v["steel_area"] * strong
    if v["steel_depth"] is not None:
        out["depth"] = v["steel_depth"] * factor
    if v["steel_thickness"] is not None:
        out["thickness"] = v["steel_thickness"] * out["plate_factor"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Change a steel member to aluminium",
        version="1.0.0",
        summary=(
            "Section values, size and mass an aluminium member needs to be as stiff or as strong as a given "
            "steel member."
        ),
        keywords=(
            "steel to aluminium equivalent section",
            "replace steel beam with aluminum",
            "aluminium thickness equal stiffness to steel",
            "钢改铝 等刚度 等强度 换算",
            "钢构件换铝合金 截面",
            "铝代钢 减重",
        ),
        inputs=(
            choice("target", "What must stay the same.", "stiffness", "strength", "both"),
            positive("steel_strength", "Design strength of the steel.", "MPa", "f_s"),
            positive(
                "aluminium_strength",
                "Design strength of the aluminium; near welds that of the heat-affected zone.",
                "MPa",
                "f_a",
            ),
            positive("steel_inertia", "Second moment of area of the steel section.", "mm**4", "I_s", required=False),
            positive("steel_modulus_w", "Section modulus of the steel section.", "mm**3", "W_s", required=False),
            positive("steel_area", "Area of the steel section.", "mm**2", "A_s", required=False),
            positive("steel_depth", "Depth of the steel section.", "mm", "h_s", required=False),
            positive("steel_thickness", "Thickness of a steel plate.", "mm", "t_s", required=False),
            positive(
                "steel_modulus",
                "Elastic modulus of the steel.",
                "MPa",
                "E_s",
                default=206000.0,
                default_reason="Structural steel; EN 1993 uses 210000 MPa.",
            ),
            positive(
                "density",
                "Density of the aluminium.",
                "kg/m**3",
                "ρ_a",
                default=2700.0,
                default_reason="GB 50429 table 4.3.7 and EN 1999-1-1 3.2.5.",
            ),
            positive(
                "steel_density",
                "Density of the steel.",
                "kg/m**3",
                "ρ_s",
                default=7850.0,
                default_reason="Structural steel.",
            ),
        ),
        outputs=(
            Output("scale", "Factor on all sizes of a section of the same shape.", "1", "k"),
            Output("mass_ratio", "Mass of that aluminium section over the steel one.", "1", "m_a/m_s"),
            Output("plate_factor", "Factor on the thickness of a plate.", "1", "k_t"),
            Output("plate_mass_ratio", "Mass of that aluminium plate over the steel one.", "1", "m_t"),
            Output("inertia", "Second moment of area for equal stiffness.", "mm**4", "I_a"),
            Output("section_modulus", "Section modulus for equal bending strength.", "mm**3", "W_a"),
            Output("area", "Area for equal axial strength.", "mm**2", "A_a"),
            Output("depth", "Depth of the section of the same shape.", "mm", "h_a"),
            Output("thickness", "Thickness of the plate.", "mm", "t_a"),
            Output("stiffness_ratio", "Elastic modulus of steel over aluminium.", "1", "E_s/E_a", intermediate=True),
            Output("strength_ratio", "Strength of steel over aluminium.", "1", "f_s/f_a", intermediate=True),
        ),
        formulas=(
            "I_a = I_s·E_s/E_a, W_a = W_s·f_s/f_a, A_a = A_s·f_s/f_a, E_a = 70000 MPa",
            ("k = (E_s/E_a)^(1/4) for stiffness, larger of (f_s/f_a)^(1/3) and √(f_s/f_a) for strength"),
            "k_t = (E_s/E_a)^(1/3) for stiffness, larger of √(f_s/f_a) and f_s/f_a for strength",
            "m_a/m_s = k²·ρ_a/ρ_s, m_t = k_t·ρ_a/ρ_s",
        ),
        assumptions=(
            "Strength covers bending and axial force, stiffness covers bending.",
            "All sizes of the section grow by the same factor.",
        ),
        limitations=(
            (
                "A first size only. Local buckling, buckling of the member, welds, fatigue and joints need "
                "their own checks."
            ),
            (
                "An aluminium profile made deeper instead of larger all over needs less metal than the scale "
                "factor says."
            ),
        ),
        sources=(
            mechanics(
                "Equal stiffness and equal strength",
                ("Bending stiffness E·I, bending strength f·W and axial strength f·A set equal for both metals."),
            ),
        ),
        related=(
            "mechanical/A-9701",
            "mechanical/A-1301",
            "mechanical/A-1501",
            "mechanical/A-1002",
        ),
        formula=_formula,
    )
)
