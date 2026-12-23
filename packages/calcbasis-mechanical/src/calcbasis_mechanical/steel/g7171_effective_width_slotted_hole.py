"""mechanical/G-7171 — effective width beside noncircular holes and in punched webs, AISI S100-16 appendix 1, 1.1.1 and 1.1.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import s100
from .g7117_aisi_effective_width import reduction

CALC_ID = "mechanical/G-7171"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _refuse(text, hint):
    return CalcError("out_of_scope", f"{CALC_ID}: {text} No result is returned.", hint=hint)


def _formula(v, ctx):
    w, t, f, dh, bending = v["flat_width"], v["thickness"], v["stress"], v["hole_depth"], v["loading"] == "bending"
    circular = v["hole_shape"] == "circular"
    if dh >= w:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hole is as wide as the element. No result is returned.",
            hint="Check hole_depth and flat_width.",
        )
    if dh > (152.0 if circular else 63.5):
        raise _refuse(
            f"a {v['hole_shape']} hole may be {152 if circular else 63.5} mm deep at most.", "Use a smaller hole."
        )
    if not circular and (v["hole_length"] is None or v["hole_length"] > 114.3):
        raise _refuse("a noncircular hole needs hole_length, at most 114 mm.", "Use a shorter hole or tests.")
    if bending:
        psi = v["stress_ratio"]
        if psi is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: stress_ratio is needed for bending. No result is returned.",
                hint="Tension over compression at the two edges of the web, 1 for a symmetric section.",
            )
        if v["edge_strip"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: edge_strip is for uniform compression. No result is returned.",
                hint="Leave it out: in bending the hole must be at mid-depth.",
            )
        if w / t > 200.0 or dh / w > 0.7:
            raise _refuse(
                f"h/t = {w / t:.0f} and d_h/h = {dh / w:.2f}, but the rule ends at 200 and 0.7.", "Use a smaller hole."
            )
        if dh / w < 0.38:
            raise _refuse(
                f"d_h/h = {dh / w:.2f} is below 0.38, so the hole does not reduce the web in bending.",
                "Use mechanical/G-7117 for the web without a hole.",
            )
        compressed = w / (1.0 + psi)
        strips = [min(compressed, (w - dh) / 2.0)]
    else:
        if circular:
            raise _refuse("circular holes in uniform compression have their own formula.", "Use mechanical/G-7117.")
        if v["stress_ratio"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: stress_ratio is for bending. No result is returned.",
                hint="Leave it out for uniform compression.",
            )
        overall = v["overall_width"] or w
        if overall < w:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: overall_width is below flat_width. No result is returned.",
                hint="The overall width runs over the corners.",
            )
        if dh / overall > 0.5:
            raise _refuse(f"d_h/w_o = {dh / overall:.2f} is above 0.5.", "Use a smaller hole.")
        first = (w - dh) / 2.0 if v["edge_strip"] is None else v["edge_strip"]
        if first >= w - dh:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: edge_strip leaves no strip on the other side. No result is returned.",
                hint="Enter the flat width from one edge to the hole.",
            )
        compressed, strips = w, [first, w - dh - first]
    parts = [reduction(c, t, 0.43, f) for c in strips]
    widths = [rho * c for (rho, _), c in zip(parts, strips, strict=True)]
    out = {
        "effective_width": sum(widths),
        "effective_ratio": sum(widths) / compressed,
        "first_width": widths[0],
        "first_strip": strips[0],
        "first_slenderness": parts[0][1],
    }
    if bending:
        out["compressed_width"] = compressed
    else:
        out |= {"second_width": widths[1], "second_strip": strips[1], "second_slenderness": parts[1][1]}
    if max(strips) / t > 60.0:
        raise _refuse(f"the strip beside the hole has c/t = {max(strips) / t:.0f}, above 60.", "Use a thicker sheet.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective width of cold-formed studs and webs with slotted holes (AISI S100)",
        version="1.0.0",
        summary=(
            "Effective width of a cold-formed web or flange with punched noncircular holes in uniform compression, and of a "
            "punched C-section web in bending, from unstiffened strips beside the hole."
        ),
        keywords=(
            "punched stud effective width",
            "noncircular hole effective width cold-formed",
            "perforated wall stud web compression",
            "AISI S100 1.1.3 web holes stress gradient",
            "开孔 墙骨 腹板 有效宽度",
            "长圆孔 冷弯型钢 有效宽度",
            "腹板 冲孔 受弯 有效宽度 AISI S100",
        ),
        inputs=(
            Param(
                "loading",
                "Uniform compression, or a web of a C-section in bending.",
                kind="choice",
                choices=("compression", "bending"),
            ),
            Param("flat_width", "Flat width of the element, across the hole.", unit="mm", symbol="w", **_POS),
            Param(
                "overall_width",
                "Width over the corners. The flat width if left out.",
                unit="mm",
                symbol="w_o",
                required=False,
                **_POS,
            ),
            Param("thickness", "Thickness.", unit="mm", symbol="t", **_POS),
            Param("stress", "Largest compression in the element.", unit="MPa", symbol="f", **_POS),
            Param("hole_shape", "Shape of the hole.", kind="choice", choices=("noncircular", "circular")),
            Param(
                "hole_depth",
                "Size of the hole across the element.",
                unit="mm",
                symbol="d_h",
                hard_min=14.3,
                hard_min_exclusive=True,
            ),
            Param(
                "hole_length",
                "Length of a noncircular hole along the member.",
                unit="mm",
                symbol="L_h",
                required=False,
                **_POS,
            ),
            Param(
                "edge_strip",
                "Flat width from one edge to the hole, in uniform compression. The hole is at the centre if left out.",
                unit="mm",
                symbol="c_1",
                required=False,
                **_POS,
            ),
            Param(
                "stress_ratio",
                "Bending: tension at one edge of the web over compression at the other.",
                unit="1",
                symbol="ψ",
                required=False,
                hard_min=1.0,
                hard_max=20.0,
            ),
        ),
        outputs=(
            Output("effective_width", "Effective width beside the hole.", "mm", "b"),
            Output("effective_ratio", "Effective width over the compressed width without a hole.", "1", "r_b"),
            Output("first_width", "Effective width of the first strip.", "mm", "b_1"),
            Output("second_width", "Effective width of the second strip.", "mm", "b_2"),
            Output("first_strip", "Width of the first strip.", "mm", "c_a", intermediate=True),
            Output("second_strip", "Width of the second strip.", "mm", "c_b", intermediate=True),
            Output("first_slenderness", "Slenderness of the first strip.", "1", "λ_a", intermediate=True),
            Output("second_slenderness", "Slenderness of the second strip.", "1", "λ_b", intermediate=True),
            Output("compressed_width", "Compressed depth of the web.", "mm", "h_c", intermediate=True),
        ),
        formulas=(
            "b = Σ ρ·c, ρ = (1 − 0.22/λ)/λ ≤ 1 for each strip",
            "λ = √(f/F_cr), F_cr = 0.43·π²·E/(12·(1 − μ²))·(t/c)²",
            "Compression: c_a + c_b = w − d_h",
            "Bending: c_a = min(h_c, (w − d_h)/2), h_c = w/(1 + ψ), d_h/w ≥ 0.38",
        ),
        assumptions=(
            "E = 203 000 MPa, μ = 0.3.",
            "Compression: holes at least 610 mm apart, centre to centre, and 254 mm clear from the ends.",
            "Bending: hole at mid-depth, at least 457 mm clear between holes, corner radii of at least 2·t.",
        ),
        limitations=(
            "Holes without stiffened edges.",
            "Webs with more compression than tension need tests.",
        ),
        sources=(s100("appendix 1, 1.1, 1.1.1, 1.1.3, 1.2.1 and commentary"),),
        related=("mechanical/G-7117", "mechanical/G-7155", "mechanical/G-7169"),
        formula=_formula,
    )
)
