"""mechanical/W-23 — fatigue class (FAT) of common welded details for the nominal stress method (IIW data)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/W-23"

IIW_DETAILS = Source(
    title="Recommendations for Fatigue Design of Welded Joints and Components (A. F. Hobbacher, ed.), IIW "
    "document IIW-1823-07 (2008), carried on as IIW-2259-15 (2nd edition, 2016): fatigue resistance of "
    "classified structural details in steel, nominal stress method",
    publisher="International Institute of Welding",
    year=2008,
    license_status="method_cited",
    note="Fatigue classes of a selection of common details, entered as data with descriptions in our own "
    "words. No figure, text or complete table of the catalogue is reproduced. Every class and slope here was "
    "compared, detail number by detail number, with a public copy of the 2008 document (IIW-1823-07). They "
    "were not compared with the printed 2016 edition.",
)

# detail key: (FAT class in MPa for steel, kind of stress, what the detail is and where it cracks).
# The number in the comment is the detail number of the IIW catalogue the entry was compared with.
DETAILS: dict[str, tuple[float, str, str]] = {
    # 111
    "base_metal_rolled": (
        160.0,
        "base",
        "rolled or extruded plate or section with machined edges, no weld, sharp edges and surface flaws "
        "removed (S-N slope 5)",
    ),
    # 121
    "edge_machine_gas_cut": (
        140.0,
        "normal",
        "machine gas cut or sheared edge, afterwards machined or ground so that no visible imperfection is "
        "left, burrs removed, no repair by welding",
    ),
    # 122
    "edge_thermally_cut": (
        125.0,
        "normal",
        "machine thermally cut edge, corners removed, no cracks by inspection",
    ),
    # 211
    "butt_transverse_ground_flush": (
        112.0,
        "normal",
        "transverse butt weld welded from both sides and ground flush to the plate, 100 % NDT, misalignment "
        "below 5 % of the thickness",
    ),
    # 212
    "butt_transverse_shop_flat": (
        90.0,
        "normal",
        "transverse butt weld made in the shop in flat position from both sides, NDT, weld reinforcement "
        "below 0.1 times the thickness, misalignment below 5 % of the thickness",
    ),
    # 213
    "butt_transverse_general": (
        80.0,
        "normal",
        "transverse butt weld from both sides that does not meet the shop-weld conditions, NDT, misalignment "
        "below 10 % of the thickness",
    ),
    # 215
    "butt_transverse_on_backing": (71.0, "normal", "transverse butt weld on a permanent backing bar"),
    # 216
    "butt_transverse_one_side_ndt": (
        71.0,
        "normal",
        "transverse butt weld welded from one side without backing, full penetration, root checked by NDT",
    ),
    "butt_transverse_one_side_no_ndt": (
        36.0,
        "normal",
        "transverse butt weld welded from one side without backing, root not inspected",
    ),
    # 321 (also 311 seam welds of hollow sections, 312 longitudinal butt weld ground flush)
    "butt_longitudinal_automatic": (
        125.0,
        "normal",
        "continuous automatic longitudinal full penetration K-butt weld without stop and start positions, "
        "automatic seam weld of a hollow section without stop and start positions, or longitudinal butt weld "
        "ground flush on both sides; stress along the weld",
    ),
    # 313
    "butt_longitudinal_as_welded": (
        112.0,
        "normal",
        "longitudinal butt weld, as welded, without stop and start positions, NDT; stress along the weld",
    ),
    # 322
    "fillet_longitudinal_automatic": (
        112.0,
        "normal",
        "continuous automatic longitudinal double-sided fillet weld without stop and start positions; stress "
        "along the weld",
    ),
    # 323 (also 311 and 313 with stop and start positions)
    "weld_longitudinal_manual": (
        90.0,
        "normal",
        "continuous manual longitudinal fillet or butt weld, or an automatic one with stop and start "
        "positions; stress along the weld",
    ),
    # 411
    "cruciform_full_penetration_toe_ground": (
        80.0,
        "normal",
        "cruciform or T-joint with full penetration K-butt welds, toes ground, no lamellar tearing, "
        "misalignment below 15 % of the thickness; toe crack",
    ),
    # 412
    "cruciform_full_penetration": (
        71.0,
        "normal",
        "cruciform or T-joint with full penetration K-butt welds, as welded, misalignment below 15 % of the "
        "thickness; toe crack",
    ),
    # 413
    "cruciform_fillet_toe": (
        63.0,
        "normal",
        "cruciform or T-joint with fillet welds or partial penetration welds; toe crack, stress in the loaded plate",
    ),
    # 414
    "cruciform_fillet_root": (
        36.0,
        "normal",
        "cruciform or T-joint with fillet welds or partial penetration welds; root crack, stress in the weld "
        "throat; check the toe as well",
    ),
    # 511
    "transverse_attachment_toe_ground": (
        100.0,
        "normal",
        "transverse non-load-carrying attachment (stiffener) not thicker than the main plate, weld toes ground",
    ),
    # 511
    "transverse_attachment": (
        80.0,
        "normal",
        "transverse non-load-carrying attachment (stiffener) not thicker than the main plate, fillet welds as welded",
    ),
    # 511
    "transverse_attachment_thick": (
        71.0,
        "normal",
        "transverse non-load-carrying attachment thicker than the main plate",
    ),
    # 611
    "lap_transverse_parent": (
        63.0,
        "normal",
        "transversely loaded lap joint with fillet welds; crack in the parent plate at the weld toe",
    ),
    # 611
    "lap_transverse_weld": (
        45.0,
        "normal",
        "transversely loaded lap joint with fillet welds; crack through the weld throat, stress in the throat",
    ),
    # 612
    "lap_longitudinal_parent": (
        50.0,
        "normal",
        "longitudinally loaded lap joint with side fillet welds; crack in the parent plate at the weld end, "
        "with the larger stress of the two members",
    ),
    # shear table, rows 1 and 2
    "shear_full_penetration": (100.0, "shear", "shear stress in parent metal or in a full penetration butt weld"),
    "shear_fillet": (80.0, "shear", "shear stress in the throat of a fillet weld or partial penetration weld"),
}
# 521, longitudinal fillet-welded attachment (gusset) on the plate surface: (length below, FAT)   [mm, MPa]
GUSSET = ((50.0, 80.0), (150.0, 71.0), (300.0, 63.0), (float("inf"), 50.0))
GUSSET_KEY = "longitudinal_attachment"
CHOICES = (*DETAILS, GUSSET_KEY)
SLOPE = {"normal": 3.0, "base": 5.0, "shear": 5.0}


def fat_class(detail: str, attachment_length: float | None = None) -> tuple[float, str]:
    """(FAT class in MPa, kind of stress) for a detail key; the gusset needs its length in mm."""
    if detail == GUSSET_KEY:
        if attachment_length is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the class of a longitudinal attachment depends on its length, so attachment_length "
                "is needed.",
                hint="Give attachment_length, the length of the attachment along the stress direction.",
            )
        return next(fat for limit, fat in GUSSET if attachment_length < limit), "normal"
    fat, kind, _ = DETAILS[detail]
    return fat, kind


def _formula(v, ctx):
    detail = v["detail"]
    fat, kind = fat_class(detail, v["attachment_length"])
    if detail != GUSSET_KEY and v["attachment_length"] is not None:
        ctx.warn("length_not_used", "attachment_length only applies to the detail longitudinal_attachment.")
    if kind == "base":
        ctx.warn("base_metal_slope", "The S-N curve of unwelded rolled or extruded material has slope 5, not 3.")
    if kind == "shear":
        ctx.warn("shear_stress_class", "This class is for the shear stress range; its S-N curve has slope 5.")
    if detail.endswith("_root") or detail.endswith("_weld"):
        ctx.warn(
            "stress_in_weld_throat",
            "This class goes with the stress range in the weld throat, not the stress in the plate.",
        )
    return {"fat_class": fat, "sn_slope": SLOPE[kind], "reference_cycles": 2.0e6}


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue class (FAT) of common welded details (IIW data)",
        version="1.1.0",
        summary=(
            "Looks up the fatigue class (FAT, the stress range in MPa at two million cycles) of a common welded "
            "steel detail for the nominal stress method of the IIW recommendations: base metal and cut edges, "
            "transverse and longitudinal butt welds, cruciform and T-joints (toe and root cracking), "
            "non-load-carrying attachments, longitudinal attachments by length, lap joints, and welds in shear. "
            "The class is the input of a fatigue check such as mechanical/W-08 or W-09."
        ),
        keywords=(
            "FAT class",
            "detail category",
            "IIW",
            "weld fatigue",
            "nominal stress",
            "cruciform joint",
            "butt weld fatigue",
            "疲劳等级",
            "细节分类",
            "焊缝疲劳",
            "名义应力",
        ),
        inputs=(
            Param(
                "detail",
                "The welded detail. "
                + " ".join(f"{key}: {text}." for key, (_, _, text) in DETAILS.items())
                + f" {GUSSET_KEY}: longitudinal fillet-welded attachment (gusset) on the plate surface, by its "
                "length.",
                kind="choice",
                choices=CHOICES,
            ),
            Param(
                "attachment_length",
                "Length of the longitudinal attachment along the stress direction. Needed only for the detail "
                "longitudinal_attachment.",
                unit="mm",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("fat_class", "Fatigue class: characteristic stress range at two million cycles.", "MPa", "FAT"),
            Output("sn_slope", "Slope exponent m of the S-N curve above the knee point.", "1", "m"),
            Output("reference_cycles", "Number of cycles at which the class is defined.", "1", intermediate=True),
        ),
        formulas=(
            "table look-up by detail (and by attachment length for a longitudinal attachment)",
            "m = 3 for normal stress at a weld or a cut edge, m = 5 for shear stress and for unwelded rolled material",
        ),
        assumptions=(
            "Structural steel, as-welded unless the detail says otherwise, welds of normal workshop quality "
            "without significant imperfections.",
            "Nominal stress range in the member at the detail, or in the weld throat where the detail says so.",
            "Misalignment within the amount already covered by the class of the joint type.",
        ),
        limitations=(
            "A selection of common details only. Details not listed, tubular joints, cover plates, and "
            "aluminium need the catalogue of the IIW document itself.",
            "No thickness correction, no stress ratio or post-weld improvement bonus: apply those in the "
            "fatigue check.",
            "Choosing the detail is an engineering judgement; a wrong class is the most common error in weld "
            "fatigue checks.",
            "The classes were compared with the 2008 IIW document, not with the 2016 edition. The classes for "
            "joints include a set amount of misalignment; a larger one needs a stress magnification factor.",
        ),
        sources=(IIW_DETAILS,),
        related=("mechanical/W-08", "mechanical/W-09", "mechanical/W-32", "mechanical/W-33"),
        formula=_formula,
    )
)
