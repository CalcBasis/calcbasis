"""mechanical/A-7104 — fatigue classes of welded aluminium details (IIW recommendations 2008)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en1999 import choice, positive
from ._iiw import IIW_NOTE, REFERENCE, iiw, knee_strength

CALC_ID = "mechanical/A-7104"

# detail key: (FAT class in MPa, kind of curve, description in our own words); the comment is the number in the document
DETAILS: dict[str, tuple[float, str, str]] = {
    # 111
    "base_5000_6000": (71.0, "base", "rolled or extruded metal of the 5000 or 6000 series, no weld"),
    "base_7000": (80.0, "base", "rolled or extruded metal of the 7000 series, no weld"),
    # 122
    "thermal_cut_edge": (40.0, "weld", "edge cut by a machine with heat, corners taken off, free of cracks"),
    # 211 to 216
    "butt_ground_flush": (45.0, "weld", "butt weld across the stress, from both sides, ground flush, fully tested"),
    "butt_shop_flat": (36.0, "weld", "butt weld across the stress, from both sides, made flat in the shop, low cap"),
    "butt_flat_toe": (32.0, "weld", "other butt weld across the stress, from both sides, toe angle up to 50°"),
    "butt_steep_toe": (25.0, "weld", "other butt weld across the stress, from both sides, toe angle above 50°"),
    "butt_removed_backing": (28.0, "weld", "butt weld across the stress on a backing that is taken off again"),
    "butt_permanent_backing": (25.0, "weld", "butt weld across the stress on a backing bar that stays"),
    "butt_one_side_tested": (28.0, "weld", "butt weld across the stress from one side, root tested"),
    "butt_one_side_untested": (12.0, "weld", "butt weld across the stress from one side, root not tested"),
    # 217
    "butt_partial_penetration": (12.0, "weld", "butt weld across the stress without full penetration, throat stress"),
    # 311 to 313, 321 to 323
    "seam_automatic": (50.0, "weld", "automatic full penetration weld along the stress without stops, or ground flush"),
    "seam_as_welded": (45.0, "weld", "butt weld, or automatic fillet welds on both sides, along the stress, no stops"),
    "seam_with_stops": (36.0, "weld", "weld along the stress made by hand or with stops and starts"),
    # 411 to 414
    "cross_full_toe_ground": (28.0, "weld", "cruciform or T-joint, full penetration, toes ground, crack at the toe"),
    "cross_full": (25.0, "weld", "cruciform or T-joint, full penetration, as welded, crack at the toe"),
    "cross_fillet_toe": (22.0, "weld", "cruciform or T-joint with fillet welds, crack at the toe; check the root too"),
    "cross_fillet_root": (12.0, "weld", "cruciform or T-joint with fillet welds, crack at the root, throat stress"),
    # 511, 512
    "crosswise_attachment_ground": (
        36.0,
        "weld",
        "stiffener or plate across the stress that carries no load, toe ground",
    ),
    "crosswise_attachment": (28.0, "weld", "stiffener or plate across the stress that carries no load, fillet welds"),
    "crosswise_attachment_thick": (25.0, "weld", "the same, but thicker than the main plate"),
    # 611, 612
    "lap_end_fillet_plate": (22.0, "weld", "lap joint with fillet welds across the stress, crack in the plate"),
    "lap_end_fillet_weld": (
        16.0,
        "weld",
        "lap joint with fillet welds across the stress, crack in the weld, throat stress",
    ),
    "lap_side_fillet": (18.0, "weld", "lap joint with fillet welds along the stress, plate or weld"),
    # table 3.2-2
    "shear_metal_or_butt": (36.0, "shear", "shear stress in the metal or in a full penetration butt weld"),
    "shear_fillet": (28.0, "shear", "shear stress in a fillet weld or a weld without full penetration"),
    # table 3.3-1
    "hot_spot": (40.0, "weld", "stress at the hot spot: butt welds, full penetration, welds that carry no load"),
    "hot_spot_loaded_fillet": (
        36.0,
        "weld",
        "stress at the hot spot: fillet welds that carry load, or edge gussets longer than 100 mm",
    ),
    # 3.4
    "effective_notch": (71.0, "weld", "stress in a notch rounded with a radius of 1 mm"),
}
# 521, gusset on the surface along the stress: (length up to, FAT); 525, on the edge
GUSSET = ((50.0, 28.0), (150.0, 25.0), (300.0, 20.0), (float("inf"), 18.0))
EDGE_GUSSET = ((150.0, 18.0), (300.0, 16.0), (float("inf"), 14.0))
# 711, end of a cover plate: (thickness of cover plate over flange up to, FAT)
COVER = ((0.8, 20.0), (1.5, 18.0), (float("inf"), 16.0))
CROSS_JOINTS = {"cross_full_toe_ground": 32.0, "cross_full": 28.0, "cross_fillet_toe": 25.0}  # without misalignment
STAGGERED = {"intermittent_fillet": 32.0, "cope_hole": 28.0}  # 324, 325: at least 14 MPa
SPECIAL = {
    "gusset": "gusset on the surface along the stress, needs attachment_length",
    "edge_gusset": "gusset on the edge of a plate or flange, needs attachment_length",
    "cover_plate_end": "end of a cover plate on a flange, needs thickness_ratio",
    "intermittent_fillet": "fillet weld with gaps between flange and web, needs shear_ratio",
    "cope_hole": "weld between flange and web at a cope hole, needs shear_ratio",
}
CURVES = {"weld": (3.0, 1.0e7), "base": (5.0, 1.0e7), "shear": (5.0, 1.0e8)}
NEEDS = {"gusset": "attachment_length", "edge_gusset": "attachment_length", "cover_plate_end": "thickness_ratio"} | {
    key: "shear_ratio" for key in STAGGERED
}


def _formula(v, ctx):
    detail = v["detail"]
    name = NEEDS.get(detail)
    if name and v[name] is None:
        raise CalcError("missing_input", f"The class of {detail} depends on {name}.", hint=f"Enter {name}.")
    kind = "weld"
    if detail == "gusset":
        # the document prints "l < 50 mm" and so on: a length on the limit takes the lower class
        fat = next(f for limit, f in GUSSET if v[name] < limit)
    elif detail == "edge_gusset":
        fat = next(f for limit, f in EDGE_GUSSET if v[name] < limit)
    elif detail == "cover_plate_end":
        fat = next(f for limit, f in COVER if v[name] <= limit)
    elif detail in STAGGERED:
        fat = max(14.0, STAGGERED[detail] * (1.0 - v[name]))
    else:
        fat, kind, _ = DETAILS[detail]
    if v["misalignment"] == "none" and detail in CROSS_JOINTS:
        fat = CROSS_JOINTS[detail]
    slope, knee = CURVES[kind]
    if "root" in detail or detail in ("lap_end_fillet_weld", "butt_partial_penetration"):
        ctx.warn("throat_stress", "This class goes with the stress in the throat of the weld, not in the plate.")
    if detail == "cross_fillet_toe":
        ctx.warn("check_root", "Check the root as well, with cross_fillet_root.")
    if detail == "effective_notch":
        ctx.warn("check_metal", "Check the metal beside the weld as well, with its own class.")
    return {
        "fat_class": fat,
        "slope": slope,
        "knee_cycles": knee,
        "knee_range": knee_strength(fat, slope, knee),
        "slope_beyond": 2.0 * slope - 1.0,
        "constant": REFERENCE * fat**slope,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue class (FAT) of welded aluminium details (IIW)",
        version="1.0.0",
        summary=(
            "Looks up the IIW fatigue class of common welds, attachments and edges in aluminium: the stress range at "
            "2 million cycles, with the slope and knee of its curve."
        ),
        keywords=(
            "FAT class aluminium weld",
            "IIW aluminum detail category",
            "aluminium S-N curve IIW FAT 28",
            "hot spot FAT 40 aluminium",
            "铝合金 FAT 等级",
            "铝合金 焊接细节 疲劳等级 IIW",
            "国际焊接学会 铝 疲劳",
        ),
        inputs=(
            Param(
                "detail",
                "The detail. "
                + " ".join(f"{key}: {text}." for key, (_, _, text) in DETAILS.items())
                + " "
                + " ".join(f"{key}: {text}." for key, text in SPECIAL.items()),
                kind="choice",
                choices=(*DETAILS, *SPECIAL),
            ),
            positive(
                "attachment_length",
                "Length of the gusset along the stress.",
                "mm",
                "l",
                required=False,
                soft_max=5000.0,
            ),
            positive(
                "thickness_ratio", "Thickness of the cover plate over that of the flange.", "1", "t_D/t", required=False
            ),
            Param(
                "shear_ratio",
                "Shear stress range in the web over the normal stress range in the flange, at the weld end.",
                unit="1",
                symbol="r_τ",
                required=False,
                hard_min=0.0,
            ),
            choice(
                "misalignment",
                "For cruciform and T-joints with a crack at the toe: usual (up to 15 % of the thickness) or none (T-joint "
                "from one side, or a cruciform joint without offset).",
                "usual",
                "none",
                default="usual",
                default_reason="An offset is normal in a cruciform joint.",
            ),
        ),
        outputs=(
            Output("fat_class", "Fatigue class: characteristic stress range at 2 million cycles.", "MPa", "FAT"),
            Output("slope", "Slope of the curve up to the knee.", "1", "m_1"),
            Output("knee_range", "Stress range at the knee.", "MPa", "Δσ_L"),
            Output("knee_cycles", "Cycles at the knee.", "1", "N_L"),
            Output("slope_beyond", "Slope beyond the knee for loads that vary.", "1", "m_2"),
            Output(
                "constant",
                "Constant C of N = C/Δσ^m_1, stress in MPa.",
                "1",
                "C_1",
                intermediate=True,
            ),
        ),
        formulas=(
            "FAT = table (detail)",
            "FAT = max(14, F_0·(1 − r_τ)), F_0 = 32 (intermittent_fillet) or 28 (cope_hole)",
            "C_1 = 2·10⁶·FAT^m_1",
            "Δσ_L = FAT·(2·10⁶/N_L)^(1/m_1)",
            "m_2 = 2·m_1 − 1",
        ),
        assumptions=(
            "Welds of normal quality, as welded unless the detail says otherwise. High residual stress is included.",
            "Classes of joints include the usual offset of the plates: up to 5 or 10 % of the thickness for butt welds.",
            "For a weld with gaps or a cope hole the formula of the document is used, not its steps.",
        ),
        limitations=(
            IIW_NOTE,
            "A selection of common details. Hollow section joints, pipes, flanges and other details are in the document.",
            "Hot spot stress: take one class less for fillet welds with a throat below a third of the plate thickness.",
            "Eurocode 9 has its own classes and slopes: use A-7001 to A-7005 for a check to EN 1999-1-3.",
            "For constant loads the document uses a slope of 22 beyond the knee.",
        ),
        sources=(iiw("Tables 3.2-1, 3.2-2, 3.3-1 and 4.3-2; 3.2, 3.4 and 4.3", "Classes entered in our own words."),),
        related=("mechanical/A-7105", "mechanical/A-7002", "mechanical/A-7003", "mechanical/W-23"),
        formula=_formula,
    )
)
