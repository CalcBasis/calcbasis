"""mechanical/R-8507 — Beam strengthened with wire rope mesh and polymer mortar (GB 50367)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    web_factor,
)
from ._strengthen import (
    LAYERS,
    OLD_CONCRETE,
    OLD_STEEL,
    SCOPE_STRENGTHEN,
    SPARE,
    gb50367,
    glued_bending,
    lag_strain,
)

CALC_ID = "mechanical/R-8507"


def _formula(v, ctx):
    b, h, h0 = v["width"], v["depth"], v["effective_depth"]
    lag = lag_strain(v["first_moment"] * 1e6, v["bars"], h0, b, h, v["bar_layers"])
    force = v["side_factor"] * v["rope_strength"] * v["ropes"]
    part = glued_bending(v, CALC_ID, force, v["rope_strength"] / v["rope_modulus"], lag)
    counted = min(part["strength"], 1.3 * part["before"])
    use = 100.0 * v["moment"] * 1e6 / counted
    if part["capped"]:
        ctx.warn("much_steel", "The compression zone is deeper than allowed. The strength is taken at the limit depth.")
    if part["strength"] > 1.3 * part["before"] * (1.0 + 1e-9):
        ctx.warn("gain_capped", "The gain is above 30 %. Only 1.3 times the old strength counts.")
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("too_weak", "The strengthened section is still too weak in bending.")
    if v["first_moment"] * 1e6 > part["before"] * (1.0 + 1e-9):
        ctx.warn(
            "old_overloaded",
            "The moment during the work is above the strength of the old section. Take load off first.",
        )
    result = {
        "utilization": use,
        "strength": counted / 1e6,
        "section_strength": part["strength"] / 1e6,
        "old_strength": part["before"] / 1e6,
        "rope_use": part["use"],
        "lag_strain": 1000.0 * lag,
        "depth": part["x"],
        "largest_depth": part["most"],
        "pretension": 0.3 * v["rope_strength"],
    }
    if v["shear"] is None:
        return result
    names = ("old_shear_strength", "links", "link_spacing", "link_height")
    if any(v[name] is None for name in names):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the shear check needs {', '.join(names)}.",
            hint="Give them, or leave shear out.",
        )
    if (v["load"] == "point") == (v["shear_ratio"] is None):
        raise CalcError(
            "missing_input" if v["load"] == "point" else "invalid_value",
            f"{CALC_ID}: shear_ratio goes with point loads only.",
            hint="Give shear_ratio for point loads and leave it out otherwise.",
        )
    high, low = (1.00, 0.65) if v["wrap"] == "closed" else (0.80, 0.50)
    factor = high
    if v["load"] == "point":
        factor = low + (high - low) * (min(max(v["shear_ratio"], 1.5), 3.0) - 1.5) / 1.5
    share = 0.25 if v["member"] == "frame_or_cantilever" else 0.50
    added = factor * share * v["rope_strength"] * v["links"] * v["link_height"] / v["link_spacing"] / 1e3
    limit = web_factor(h0 / b) * v["old_concrete_strength"] * b * h0 / 1e3
    whole = min(v["old_shear_strength"] + added, limit)
    if v["shear"] > whole * (1.0 + 1e-9):
        ctx.warn("shear_too_weak", "The strengthened beam is still too weak in shear.")
    result.update(
        {
            "shear_utilization": 100.0 * v["shear"] / whole,
            "shear_strength": whole,
            "rope_shear": added,
            "shear_limit": limit,
            "link_factor": factor,
        }
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam strengthened with wire rope mesh and polymer mortar (GB 50367)",
        version="1.0.0",
        summary="Bending and shear strength of a concrete beam or slab with a tensioned mesh of high-strength wire ropes in a layer of polymer mortar, to GB 50367.",
        keywords=(
            "strengthening",
            "wire rope mesh",
            "steel wire mesh",
            "polymer mortar",
            "beam",
            "bending strength",
            "shear strength",
            "钢丝绳网片",
            "聚合物砂浆面层",
            "加固",
            "受弯",
            "抗剪加固",
            "GB 50367",
        ),
        inputs=(
            positive("moment", "Design moment after the work.", "kN*m", "M"),
            zero(
                "first_moment",
                "Moment that acts while the mesh is put on, characteristic value.",
                "kN*m",
                "M_0k",
                "all load is off",
            ),
            positive("width", "Width of the section.", "mm", "b"),
            positive("depth", "Depth of the section.", "mm", "h"),
            positive("effective_depth", "Depth from the compression face to the old bars.", "mm", "h_0"),
            OLD_CONCRETE,
            positive("bars", "Old tension bars.", "mm**2", "A_s0"),
            OLD_STEEL,
            LAYERS,
            zero("top_bars", "Old compression bars.", "mm**2", "A_s2", "left out"),
            Param(
                "top_bar_edge",
                "Distance from the compression face to these bars.",
                unit="mm",
                symbol="a_2",
                default=40.0,
                default_reason="usual cover",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("ropes", "Area of the ropes along the member on the tension face.", "mm**2", "A_rw"),
            Param(
                "rope_strength",
                "Design strength of the ropes, from table 4.5.4 of the code.",
                unit="MPa",
                symbol="f_rw",
                default=1100.0,
                default_reason="galvanised rope 6×7+IWS",
                hard_min=500.0,
                hard_max=1300.0,
            ),
            Param(
                "rope_modulus",
                "Modulus of the ropes, from table 4.5.5 of the code.",
                unit="MPa",
                symbol="E_rw",
                default=140000.0,
                default_reason="galvanised rope 6×7+IWS",
                hard_min=90000.0,
                hard_max=160000.0,
            ),
            Param(
                "side_factor",
                "Gain from the same ropes on the lower part of the sides, from table 13.2.3 of the code.",
                unit="1",
                symbol="η_r1",
                default=1.0,
                default_reason="mesh on one face only",
                hard_min=1.0,
                hard_max=2.42,
            ),
            positive("shear", "Design shear force. Left out: no shear check.", "kN", "V", False),
            not_negative(
                "old_shear_strength", "Shear strength of the old beam (mechanical/R-2102).", "kN", "V_b0", False
            ),
            Param(
                "wrap",
                "The rope links are closed, or have the shape of a U.",
                kind="choice",
                choices=("closed", "u_shape"),
                default="u_shape",
                default_reason="usual below a slab",
            ),
            Param(
                "member",
                "A frame beam or a cantilever has a lower rope strength in shear.",
                kind="choice",
                choices=("other", "frame_or_cantilever"),
                default="other",
                default_reason="simple beam",
            ),
            positive("links", "Area of all rope legs in one section.", "mm**2", "A_rwv", False),
            positive("link_spacing", "Spacing of the rope links.", "mm", "s_rw", False),
            positive("link_height", "Height of the rope links on the side of the beam.", "mm", "h_rw", False),
            Param(
                "load",
                "distributed load, or point loads that cause most of the shear force.",
                kind="choice",
                choices=("distributed", "point"),
                default="distributed",
                default_reason="usual floor beam",
            ),
            positive("shear_ratio", "Shear span over effective depth, for point loads.", "1", "λ", False),
        ),
        outputs=(
            Output("utilization", "Design moment against the strength that counts.", "percent", "η"),
            Output("strength", "Bending strength that counts.", "kN*m", "M_u"),
            Output("section_strength", "Bending strength of the section by itself.", "kN*m", "M_s"),
            Output("old_strength", "Bending strength before the work.", "kN*m", "M_u0"),
            Output("rope_use", "Share of the rope strength that is reached.", "1", "ψ_rw"),
            Output("lag_strain", "Strain in the face when the mesh is put on.", "mm/m", "ε_rw0"),
            Output("depth", "Depth of the stress block.", "mm", "x"),
            Output("largest_depth", "Largest depth that is allowed.", "mm", "x_b"),
            Output("pretension", "Stress to which the ropes are tightened first.", "MPa", "σ_p"),
            Output("shear_utilization", "Shear force against the strength.", "percent", "η_V"),
            Output("shear_strength", "Shear strength after the work.", "kN", "V_u"),
            Output("rope_shear", "Part of the ropes.", "kN", "V_br"),
            Output("shear_limit", "Largest shear force of the section.", "kN", "V_max"),
            Output("link_factor", "Factor for the kind of links and the load.", "1", "ψ_vb"),
        ),
        formulas=(
            "f_c0·b·x = f_y0·A_s0 + η_r1·ψ_rw·f_rw·A_rw − f_y0·A_s2",
            "M_s = f_c0·b·x·(h − x/2) + f_y0·A_s2·(h − a_2) − f_y0·A_s0·(h − h_0)",
            "ψ_rw = (0.8·0.0033·h/x − 0.0033 − ε_rw0)/(f_rw/E_rw) ≤ 1",
            "ε_rw0 = α_rw·M_0k/(E_s·A_s0·h_0), α_rw from table 13.2.4",
            "x ≤ x_b = 0.85·ξ_b·h_0, M_u = min(M_s, 1.3·M_u0)",
            "V_br = ψ_vb·k_V·f_rw·A_rwv·h_rw/s_rw, k_V = 0.5, for frame beams and cantilevers 0.25",
            "ψ_vb = 1.00 or 0.80 for even load or λ ≥ 3; 0.65 or 0.50 for λ ≤ 1.5; linear between",
            "V_u = min(V_b0 + V_br, V_max), V_max = k·f_c0·b·h_0, k = 0.25 for h_0/b ≤ 4, 0.20 from 6 on",
            "σ_p = 0.3·f_rw",
        ),
        assumptions=(
            "Plane sections stay plane, and the layer does not come off.",
            "With x < 2·a_2 the moments are taken about the compression bars.",
            "The old bars have E_s = 200000 MPa.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            SPARE,
            "The section is a rectangle. The old concrete must be at least C15, and its face must reach a pull-off strength of 1.5 MPa (13.1.2).",
            "The code lets the gain go up to 40 % if tests prove it. Only 30 % is used here (13.2.6).",
            "The factor α_rw may be cut by 10 % at low bar stress. This is not used, which is safe.",
            "The place must stay below 60 °C.",
        ),
        sources=(
            gb50367(
                "13.1.2 to 13.1.6, 13.2.1 to 13.2.6, 13.3.1 to 13.3.3, 4.5.4, 4.5.5",
                "Bending and shear with wire rope mesh in polymer mortar.",
            ),
        ),
        related=(
            "mechanical/R-8606",
            "mechanical/R-8601",
            "mechanical/R-8607",
            "mechanical/R-2102",
        ),
        formula=_formula,
    )
)
