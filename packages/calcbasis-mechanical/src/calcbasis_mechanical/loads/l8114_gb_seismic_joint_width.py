"""mechanical/L-8114 — minimum seismic joint width, GB/T 50011 6.1.4 and 8.1.4."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_seismic_sources import gb50011

CALC_ID = "mechanical/L-8114"

STEP = {"6": 5.0, "7": 4.0, "8": 3.0, "9": 2.0}
SYSTEM = {"frame": 1.0, "frame_wall": 0.7, "wall": 0.5}
MINIMUM = 100.0
STEEL = 1.5

SOURCE = gb50011(
    "6.1.4 item 1, 8.1.4",
    "Concrete frames: not less than 100 mm up to 15 m, widened by 20 mm for every further 5, 4, 3 or 2 m of "
    "height at intensity 6, 7, 8 or 9; frame-shear wall not less than 70 % and shear wall 50 % of that, and "
    "not less than 100 mm; with different systems on the two sides, the system needing the wider joint and "
    "the lower height; steel buildings not less than 1.5 times the concrete value.",
)


def _formula(v, ctx):
    h = v["height"]
    frame = MINIMUM + (20.0 * (h - 15.0) / STEP[v["intensity"]] if h > 15.0 else 0.0)
    width = max(SYSTEM[v["structural_system"]] * frame, MINIMUM)
    if v["material"] == "steel":
        width *= STEEL
    return {"joint_width": width, "frame_joint_width": frame}


register(
    Calculation(
        id=CALC_ID,
        name="Minimum seismic joint width (GB 50011)",
        version="1.0.0",
        summary=(
            "Minimum width of a seismic joint between buildings by GB/T 50011-2010 (2024 edition) 6.1.4: 100 mm "
            "for concrete frames up to 15 m, plus 20 mm for each 5, 4, 3 or 2 m above at intensity 6 to 9; 70 % "
            "for frame-shear wall and 50 % for shear wall systems, not below 100 mm; ×1.5 for steel buildings "
            "(8.1.4)."
        ),
        keywords=(
            "GB 50011",
            "seismic joint",
            "seismic gap",
            "building separation",
            "pounding",
            "防震缝宽度",
            "防震缝",
            "抗震缝",
            "抗震",
        ),
        inputs=(
            Param(
                "height",
                "Height of the lower of the two buildings at the joint.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param("intensity", "Seismic fortification intensity.", kind="choice", choices=tuple(STEP)),
            Param(
                "structural_system",
                "frame, frame_wall or wall; with different systems on the two sides, the one needing the wider joint.",
                kind="choice",
                choices=tuple(SYSTEM),
            ),  # fmt: skip
            Param(
                "material",
                "concrete or steel.",
                kind="choice",
                choices=("concrete", "steel"),
                default="concrete",
                default_reason="6.1.4 is written for concrete buildings",
            ),  # fmt: skip
        ),
        outputs=(
            Output("joint_width", "Minimum seismic joint width.", "mm", "Δ"),
            Output(
                "frame_joint_width", "Width for a concrete frame of that height.", "mm", "Δ_frame", intermediate=True
            ),  # fmt: skip
        ),
        formulas=(
            "Δ_frame = 100 mm (H ≤ 15 m); 100 + 20 (H − 15)/s, s = 5, 4, 3, 2 m (intensity 6 to 9)",
            "Δ = max(k Δ_frame, 100 mm), k = 1.0 frame, 0.7 frame-wall, 0.5 wall; × 1.5 steel",
        ),
        assumptions=("The 20 mm steps are applied in proportion to the extra height (not rounded up).",),
        limitations=(
            "Rounding each started step up to a full 20 mm gives a slightly wider joint and is also common.",
            "Joints may still pound in a strong earthquake; anti-collision walls (6.1.4 item 2) are not covered.",
        ),
        sources=(SOURCE,),
        related=("mechanical/L-8109",),
        formula=_formula,
    )
)
