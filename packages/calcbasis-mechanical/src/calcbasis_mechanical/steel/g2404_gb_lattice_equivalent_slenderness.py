"""mechanical/G-2404 — GB 50017 equivalent slenderness of laced and battened compression members."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2404"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="7.2.3, expressions (7.2.3-1) to (7.2.3-8)",
    note="Equivalent slenderness about the open (virtual) axes of built-up compression members: two limbs "
    "with battens √(λ_x² + λ_1²) or lacing √(λ_x² + 27·A/A_1x); four limbs with battens or lacing "
    "√(λ² + 40·A/A_1); three limbs with lacing, with 42·A/(A_1·(1.5 − cos²θ)) and 42·A/(A_1·cos²θ). Method "
    "cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

TYPES = ("two_limb_battened", "two_limb_laced", "four_limb_battened", "four_limb_laced", "three_limb_laced")


def _need(v, names, kind):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "invalid_value",
            f"A {kind.replace('_', ' ')} member needs: {', '.join(missing)}.",
            hint=f"Enter {' and '.join(missing)}.",
        )


def _formula(v, ctx):
    kind, lam_x, lam_y = v["member_type"], v["slenderness_x"], v["slenderness_y"]
    area, a1x, a1y = v["gross_area"], v["lacing_area_x"], v["lacing_area_y"]
    out = {}
    if kind.endswith("battened"):
        _need(v, ["limb_slenderness"], kind)
        lam_1 = v["limb_slenderness"]
        out["equivalent_slenderness_x"] = math.hypot(lam_x, lam_1)
        if kind.startswith("four") and lam_y is not None:
            out["equivalent_slenderness_y"] = math.hypot(lam_y, lam_1)
    elif kind == "two_limb_laced":
        _need(v, ["gross_area", "lacing_area_x"], kind)
        out["equivalent_slenderness_x"] = math.sqrt(lam_x**2 + 27.0 * area / a1x)
    elif kind == "four_limb_laced":
        _need(v, ["gross_area", "lacing_area_x"], kind)
        out["equivalent_slenderness_x"] = math.sqrt(lam_x**2 + 40.0 * area / a1x)
        if lam_y is not None:
            _need(v, ["lacing_area_y"], kind)
            out["equivalent_slenderness_y"] = math.sqrt(lam_y**2 + 40.0 * area / a1y)
    else:
        _need(v, ["gross_area", "lacing_area_x", "lacing_plane_angle"], kind)
        cos2 = math.cos(math.radians(v["lacing_plane_angle"])) ** 2
        out["equivalent_slenderness_x"] = math.sqrt(lam_x**2 + 42.0 * area / (a1x * (1.5 - cos2)))
        if lam_y is not None:
            if cos2 < 1e-12:
                raise CalcError(
                    "out_of_scope",
                    "With the lacing planes at 90° to the x axis the expression for the y axis has no value.",
                    hint="Check lacing_plane_angle; it is the angle between a lacing plane and the x axis.",
                )
            out["equivalent_slenderness_y"] = math.sqrt(lam_y**2 + 42.0 * area / (a1x * cos2))
    out["slenderness_increase"] = out["equivalent_slenderness_x"] / lam_x
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent slenderness of laced and battened columns (GB 50017)",
        version="1.0.0",
        summary=(
            "Equivalent slenderness about the open axis of a built-up (lattice) compression member, GB 50017 "
            "clause 7.2.3, which allows for the shear flexibility of battens or lacing: two-limb, four-limb "
            "and three-limb members. Use the result in place of the ordinary slenderness in the stability "
            "check of clause 7.2.1."
        ),
        keywords=(
            "GB 50017 laced column",
            "battened column equivalent slenderness",
            "built-up compression member",
            "lattice column virtual axis",
            "换算长细比",
            "格构式轴心受压构件",
            "缀条柱",
            "缀板柱",
            "虚轴换算长细比",
        ),
        inputs=(
            Param(
                "member_type",
                "Number of limbs and kind of connection: two_limb_battened, two_limb_laced, four_limb_battened, "
                "four_limb_laced or three_limb_laced.",
                kind="choice",
                choices=TYPES,
            ),
            Param(
                "slenderness_x",
                "Slenderness of the whole member about the x axis (the open axis of a two-limb member).",
                symbol="λ_x",
                **_POS,
            ),
            Param(
                "slenderness_y",
                "Slenderness of the whole member about the y axis, for four-limb and three-limb members.",
                symbol="λ_y",
                required=False,
                **_POS,
            ),
            Param(
                "limb_slenderness",
                "Slenderness of one limb about its own weakest axis 1-1, with the clear distance between "
                "battens (welded) or the distance between the end bolts of adjacent battens as length. For "
                "battened members.",
                symbol="λ_1",
                required=False,
                **_POS,
            ),
            Param("gross_area", "Gross area of all limbs together.", unit="mm**2", symbol="A", required=False, **_POS),
            Param(
                "lacing_area_x",
                "Sum of the gross areas of the diagonal lacing bars in the cross-section that lie in the planes "
                "perpendicular to the x axis; for a three-limb member, of all diagonal lacing bars in the "
                "cross-section.",
                unit="mm**2",
                symbol="A_1x",
                required=False,
                **_POS,
            ),
            Param(
                "lacing_area_y",
                "Sum of the gross areas of the diagonal lacing bars in the planes perpendicular to the y axis, "
                "for a four-limb laced member.",
                unit="mm**2",
                symbol="A_1y",
                required=False,
                **_POS,
            ),
            Param(
                "lacing_plane_angle",
                "Angle between a lacing plane and the x axis within the cross-section, for a three-limb member.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("equivalent_slenderness_x", "Equivalent slenderness about the x axis.", "1", "λ_0x"),
            Output(
                "equivalent_slenderness_y", "Equivalent slenderness about the y axis, when λ_y is given.", "1", "λ_0y"
            ),
            Output("slenderness_increase", "λ_0x divided by λ_x.", "1", "λ_0x/λ_x", intermediate=True),
        ),
        formulas=(
            "two limbs, battens: λ_0x = √(λ_x² + λ_1²)",
            "two limbs, lacing: λ_0x = √(λ_x² + 27·A/A_1x)",
            "four limbs, battens: λ_0x = √(λ_x² + λ_1²), λ_0y = √(λ_y² + λ_1²)",
            "four limbs, lacing: λ_0x = √(λ_x² + 40·A/A_1x), λ_0y = √(λ_y² + 40·A/A_1y)",
            "three limbs, lacing: λ_0x = √(λ_x² + 42·A/(A_1·(1.5 − cos²θ))), λ_0y = √(λ_y² + 42·A/(A_1·cos²θ))",
        ),
        assumptions=(
            "About the solid axis of a two-limb member the ordinary slenderness applies; only the open axis "
            "needs the equivalent value.",
        ),
        limitations=(
            "The limits on the limb slenderness and the shear for the battens or lacing are in G-2405.",
            "The lacing coefficients assume lacing bars inclined at 40° to 70° to the member axis, as clause "
            "7.2.4 requires.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2405", "mechanical/G-2302", "mechanical/G-2104"),
        formula=_formula,
    )
)
