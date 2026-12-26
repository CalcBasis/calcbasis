"""mechanical/Y-4001 — stiffness of tool, holder and spindle at the tool tip."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BENDING, SPRINGS, ring_inertia

CALC_ID = "mechanical/Y-4001"


def _formula(v, ctx):
    force, length = v["force"], v["overhang"]
    tool = force * length**3 / (3.0 * v["elastic_modulus"] * 1000.0 * ring_inertia(v["diameter"], 0.0)) * 1000.0
    # kN·m/rad = 1e6 N·mm/rad; result in µm
    tilt = force * length**2 / (v["tilt_stiffness"] * 1.0e6) * 1000.0 if v["tilt_stiffness"] is not None else 0.0
    base = sum(force / v[n] for n in ("holder_stiffness", "spindle_stiffness") if v[n] is not None)
    total = tool + tilt + base
    if length < 2.0 * v["diameter"]:
        ctx.warn("short_tool", "The tool is shorter than twice its diameter: shear adds to the bending.")
    return {
        "tool_deflection": tool,
        "tilt_deflection": tilt,
        "base_deflection": base,
        "deflection": total,
        "stiffness": force / total,
        "tool_share": tool / total,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stiffness of tool, holder and spindle at the tool tip",
        version="1.0.0",
        summary="Deflection and stiffness at the tip of a round tool from the bending of the tool, the tilt of the clamping and the give of holder and spindle, with the share of each.",
        keywords=(
            "tool point stiffness",
            "tool deflection",
            "holder stiffness",
            "spindle stiffness",
            "刀尖刚度",
            "刀柄刚度",
            "主轴刚度",
            "串联刚度",
        ),
        inputs=(
            Param(
                "force",
                "Force on the tip, across the axis.",
                unit="N",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter", "Diameter of the tool shank.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("overhang", "Free length of the tool.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "elastic_modulus",
                "Elastic modulus of the material.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tilt_stiffness",
                "Stiffness of the clamping against tilting.",
                unit="kN*m/rad",
                symbol="k_φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "holder_stiffness",
                "Radial stiffness of the holder at the clamping.",
                unit="N/um",
                symbol="k_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spindle_stiffness",
                "Radial stiffness of the spindle nose.",
                unit="N/um",
                symbol="k_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("tool_deflection", "Bending of the tool.", "um", "δ_t"),
            Output("tilt_deflection", "Movement of the tip from the tilt of the clamping.", "um", "δ_φ"),
            Output("base_deflection", "Movement of holder and spindle.", "um", "δ_b"),
            Output("deflection", "Total deflection of the tip.", "um", "δ"),
            Output("stiffness", "Stiffness at the tip.", "N/um", "k"),
            Output("tool_share", "Share of the tool in the total.", "1", "s_t"),
        ),
        formulas=(
            "δ_t = 64·F·L³/(3·π·E·D⁴)",
            "δ_φ = F·L²/k_φ",
            "δ_b = F/k_h + F/k_s",
            "δ = δ_t + δ_φ + δ_b, k = F/δ",
        ),
        assumptions=(
            "The tool is a round bar of constant section, held rigidly unless a tilt stiffness is given.",
            "All parts behave linearly.",
            "A stiffness that is left out counts as rigid.",
        ),
        limitations=(
            "Static stiffness only: near a natural frequency the tip gives way much more.",
            "Flutes make the front of an end mill weaker than its shank; see mechanical/Y-2110.",
        ),
        sources=(
            SPRINGS,
            BENDING,
        ),
        related=(
            "mechanical/Y-2110",
            "mechanical/Y-2007",
            "mechanical/Y-4004",
        ),
        formula=_formula,
    )
)
