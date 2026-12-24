"""mechanical/M-4108 — form and runout tolerances of gear blanks (ISO/TR 10064-3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-4108"
ISO_TR_10064_3 = Source(
    title="ISO/TR 10064-3:1996, Cylindrical gears — Code of inspection practice — Part 3: Recommendations relative to "
    "gear blanks, shaft centre distance and parallelism of axes",
    publisher="ISO, 1996",
    license_status="method_cited",
    section="Clause 4, tables 2 and 3",
    url="https://cdn.standards.iteh.ai/samples/23866/15cb7e975a6a4b30b59a2829e63de009/ISO-TR-10064-3-1996.pdf",
    note="Read in the public preview, which ends after clause 4. The clauses on centre distance and parallelism of axes were not read.",
)
DATUMS = ("two_short_surfaces", "one_long_surface", "short_surface_and_face")


def _formula(v, ctx):
    pitch, helix, b = v["total_pitch_tolerance"], v["helix_tolerance"], v["face_width"]
    datum = v["datum"]
    out = {}
    if datum == "short_surface_and_face":
        need(CALC_ID, v, "a datum end face", "face_diameter")
        ratio = v["face_diameter"] / b
        out["circularity"] = 0.06 * pitch
        out["flatness"] = 0.06 * ratio * helix
        out["radial_runout"] = 0.3 * pitch
        out["axial_runout"] = 0.2 * ratio * helix
    else:
        need(CALC_ID, v, "an axis from cylindrical surfaces", "bearing_span")
        ratio = v["bearing_span"] / b
        out["circularity" if datum == "two_short_surfaces" else "cylindricity"] = min(0.04 * ratio * helix, 0.1 * pitch)
        out["radial_runout"] = max(0.15 * ratio * helix, 0.3 * pitch)
        if ratio < 1.0:
            ctx.warn("short_span", "The bearings are closer together than the gear is wide. Check the bearing span.")
    return out | {"length_ratio": ratio}


register(
    Calculation(
        id=CALC_ID,
        name="Gear blank tolerances: form and runout of datum surfaces (ISO/TR 10064-3)",
        version="1.0.0",
        summary="How round, cylindrical and flat the datum surfaces of a gear blank should be, and how far bore, journals and end faces may run "
        "out, from the tooth tolerances of the gear.",
        keywords=(
            "gear blank tolerance",
            "gear blank runout",
            "datum surface circularity",
            "gear bore cylindricity",
            "gear face runout",
            "gear drawing datum",
            "ISO/TR 10064-3",
            "GB/Z 18620.3",
            "齿坯公差",
            "齿坯端面跳动",
            "齿坯径向跳动",
            "齿轮基准面圆度",
            "齿轮孔圆柱度",
            "齿轮基准轴线",
        ),
        inputs=(
            Param(
                "datum",
                "What defines the axis: two short cylinders (journals), one long cylinder (bore), or a short cylinder and an end face.",
                kind="choice",
                choices=DATUMS,
            ),
            positive(
                "total_pitch_tolerance", "Total cumulative pitch tolerance of the gear, from M-4104.", "um", "F_p"
            ),
            positive("helix_tolerance", "Total helix tolerance of the gear, from M-4104.", "um", "F_β"),
            positive("face_width", "Face width of the gear.", "mm", "b"),
            optional("bearing_span", "Distance between the bearings of the shaft, the larger one.", "mm", "L"),
            optional("face_diameter", "Diameter of the datum end face.", "mm", "D_d"),
        ),
        outputs=(
            Output("circularity", "Circularity tolerance of the short datum surfaces.", "um", "t_o"),
            Output("cylindricity", "Cylindricity tolerance of the long datum surface.", "um", "t_z"),
            Output("flatness", "Flatness tolerance of the datum end face.", "um", "t_e"),
            Output(
                "radial_runout", "Radial runout tolerance of mounting surfaces that are not the datum.", "um", "t_r"
            ),
            Output("axial_runout", "Axial runout tolerance of the mounting face.", "um", "t_a"),
            Output("length_ratio", "Bearing span or face diameter over the face width.", "1", "λ", intermediate=True),
        ),
        formulas=(
            "two short surfaces: t_o = min(0.04·(L/b)·F_β, 0.1·F_p)",
            "one long surface: t_z = min(0.04·(L/b)·F_β, 0.1·F_p)",
            "both: t_r = max(0.15·(L/b)·F_β, 0.3·F_p), λ = L/b",
            "short surface and face: t_o = 0.06·F_p, t_e = 0.06·(D_d/b)·F_β, t_r = 0.3·F_p, t_a = 0.2·(D_d/b)·F_β, λ = D_d/b",
        ),
        assumptions=("Steel or iron parts.", "Tolerances are upper limits; go lower where it costs little."),
        limitations=(
            "These are recommendations for an agreement, not acceptance criteria.",
            "The report was written for the tooth tolerances of ISO 1328-1:1995.",
            "The runout counts only when the mounting surface is not itself the datum surface.",
        ),
        sources=(ISO_TR_10064_3,),
        related=("mechanical/M-4104", "mechanical/M-4106", "mechanical/M-1016"),
        formula=_formula,
    )
)
