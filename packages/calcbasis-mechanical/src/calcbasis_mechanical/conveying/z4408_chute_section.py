"""mechanical/Z-4408 — section of a chute and check against blocking."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FLOW

CALC_ID = "mechanical/Z-4408"


def _formula(v, ctx):
    stream = v["flow"] / 3.6 / (v["bulk_density"] * v["speed"])
    section = v["width"] * v["depth"] / 1e6
    filling = stream / section
    out = {
        "filling": filling,
        "stream_section": stream,
        "chute_section": section,
        "needed_section": stream / v["allowed_filling"],
        "needed_depth": 1e6 * stream / v["allowed_filling"] / v["width"],
        "blocking_flow": v["flow"] / filling,
    }
    if (v["lump_size"] is None) != (v["lump_factor"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: lumps need lump_size and lump_factor.", hint="Give both.")
    if filling >= 1.0:
        ctx.warn("blocked", "The flow does not pass: the chute fills up.")
    elif filling > v["allowed_filling"] * (1.0 + 1e-12):
        ctx.warn("too_full", "The chute is fuller than allowed.")
    if v["lump_size"] is not None:
        out["least_side"] = v["lump_size"] * v["lump_factor"]
        if min(v["width"], v["depth"]) < out["least_side"]:
            ctx.warn("lumps_jam", "Width or depth is too small for the lumps.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Section of a chute and check against blocking",
        version="1.0.0",
        summary="How full a chute runs at the speed of the material, the section it needs for a wanted filling, and the space for the largest lumps.",
        keywords=(
            "chute size",
            "chute cross section",
            "chute blockage",
            "plugging",
            "lump size chute width",
            "溜槽截面",
            "溜槽堵塞",
            "溜槽宽度",
            "块度",
            "落料管",
        ),
        inputs=(
            Param("flow", "Highest mass flow.", unit="t/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "speed",
                "Lowest speed of the material in the chute, for example from mechanical/Z-4404.",
                unit="m/s",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("width", "Width of the chute.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the chute.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "allowed_filling",
                "Share of the section that the material may fill.",
                symbol="φ_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "lump_size",
                "Largest lump.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lump_factor",
                "Least width and depth over the largest lump.",
                symbol="k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("filling", "Share of the section that is filled.", "1", "φ"),
            Output("stream_section", "Section of the stream.", "m**2", "A_s"),
            Output("chute_section", "Section of the chute.", "m**2", "A"),
            Output("needed_section", "Section for the allowed filling.", "m**2", "A_n"),
            Output("needed_depth", "Depth for it at this width.", "mm", "d_n"),
            Output("blocking_flow", "Flow that would fill the whole section at this speed.", "t/h", "Q_b"),
            Output("least_side", "Least width and depth for the lumps.", "mm", "b_min"),
        ),
        formulas=(
            "A_s = Q/(ρ·v), φ = A_s/(b·d)",
            "A_n = A_s/φ_a, d_n = A_n/b",
            "Q_b = Q/φ, b_min = k·a",
        ),
        assumptions=("The stream moves with the given speed over its whole section.",),
        limitations=(
            "The allowed filling and the lump factor are inputs: they depend on the material and on the practice of the plant, and no readable source was found for a value.",
            "Take the flow of a full belt after a stop under load, not the mean flow.",
        ),
        sources=(FLOW,),
        related=(
            "mechanical/Z-4404",
            "mechanical/Z-4406",
            "mechanical/Z-2006",
        ),
        formula=_formula,
    )
)
