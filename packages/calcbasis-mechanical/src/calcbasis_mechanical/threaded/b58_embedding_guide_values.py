"""mechanical/B-58 — guide values for the amount of embedding of a bolted joint (VDI 2230 data)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/B-58"

VDI_2230_EMBEDDING = Source(
    title="VDI 2230 Part 1, Systematic calculation of highly stressed bolted joints: guide values for the "
    "amount of embedding of threads, head and nut bearing faces and inner interfaces",
    publisher="VDI",
    year=2015,
    license_status="method_cited",
    note="Individual guide values entered as data; no text or complete table is reproduced. All 18 values were "
    "compared with the table of guide values in the public eAssistant handbook (chapter on bolted joints "
    "according to VDI 2230). Not compared with the standard itself.",
)

# upper limit of the roughness range Rz [µm]: {load: (thread, per head or nut bearing face, per inner interface)} [µm]
TABLE: tuple[tuple[float, dict[str, tuple[float, float, float]]], ...] = (
    (10.0, {"axial": (3.0, 2.5, 1.5), "shear": (3.0, 3.0, 2.0)}),
    (40.0, {"axial": (3.0, 3.0, 2.0), "shear": (3.0, 4.5, 2.5)}),
    (160.0, {"axial": (3.0, 4.0, 3.0), "shear": (3.0, 6.5, 3.5)}),
)
BEARING_FACES = {"through_bolt": 2, "tapped_hole": 1}
UM = 1.0e-3  # mm per micrometre


def guide_values(roughness_um: float, load: str) -> tuple[float, float, float] | None:
    """Embedding in µm for (thread, one bearing face, one inner interface); None above the covered roughness."""
    for limit, values in TABLE:
        if roughness_um < limit:
            return values[load]
    return None


def _formula(v, ctx):
    roughness_um = v["roughness"] / UM
    values = guide_values(roughness_um, v["load_kind"])
    if values is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: roughness Rz {roughness_um:g} µm is at or above the "
            "160 µm covered by the guide values. No result is returned.",
            hint="Determine the embedding of very rough surfaces by test.",
        )
    interfaces = v["inner_interfaces"]
    if abs(interfaces - round(interfaces)) > 1.0e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the number of inner interfaces must be a whole number, "
            f"and {interfaces:g} was given. No result is returned.",
            hint="Count the contact faces between the clamped parts, washers included.",
        )
    thread, face, interface = values
    faces = BEARING_FACES[v["joint_kind"]]
    total = thread + faces * face + round(interfaces) * interface
    ctx.warn(
        "steel_on_steel_guide_values",
        "The guide values hold for compact joints of steel parts. Coatings, paint, soft materials (aluminium, "
        "cast iron, plastics) and seals embed more; determine their embedding by test.",
    )
    return {
        "embedding": total * UM,
        "embedding_thread": thread * UM,
        "embedding_per_bearing_face": face * UM,
        "embedding_per_interface": interface * UM,
        "bearing_faces": float(faces),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Embedding guide values of a bolted joint (VDI 2230 data)",
        version="1.0.0",
        summary=(
            "Estimates how much a bolted joint of steel parts settles after tightening: the amount of embedding "
            "f_Z, from the roughness of the surfaces, the kind of working load and the number of contact faces, "
            "with the guide values of VDI 2230. The result is the embedding input of the preload loss "
            "calculations (mechanical/B-13 and B-14)."
        ),
        keywords=(
            "embedding",
            "settlement",
            "preload loss",
            "VDI 2230",
            "surface roughness",
            "f_Z",
            "嵌入量",
            "沉降",
            "预紧力损失",
            "表面粗糙度",
        ),
        inputs=(
            Param(
                "roughness",
                "Mean roughness depth Rz of the contact surfaces (the rougher of each pair).",
                unit="mm",
                symbol="R_z",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_kind",
                "Kind of working load on the joint: axial (tension or compression along the bolt) or shear "
                "(across the bolt).",
                kind="choice",
                choices=("axial", "shear"),
            ),
            Param(
                "inner_interfaces",
                "Number of contact faces between the clamped parts, a whole number. Two plates have one; each "
                "washer or extra plate adds one.",
                unit="1",
                hard_min=0.0,
                soft_max=6.0,
                range_reason="joints with many interfaces settle unpredictably; reduce the number of parts or "
                "measure the embedding.",
            ),
            Param(
                "joint_kind",
                "through_bolt: bolt and nut, two bearing faces. tapped_hole: screw in a threaded part, one "
                "bearing face.",
                kind="choice",
                choices=tuple(BEARING_FACES),
                default="through_bolt",
                default_reason="a bolt with a nut has the larger embedding; say tapped_hole for a screw in a "
                "threaded part.",
            ),
        ),
        outputs=(
            Output("embedding", "Total amount of embedding of the joint.", "mm", "f_Z"),
            Output("embedding_thread", "Share of the thread.", "mm", intermediate=True),
            Output("embedding_per_bearing_face", "Guide value per head or nut bearing face.", "mm", intermediate=True),
            Output("embedding_per_interface", "Guide value per inner interface.", "mm", intermediate=True),
            Output("bearing_faces", "Number of head and nut bearing faces counted.", "1", intermediate=True),
        ),
        formulas=(
            "f_Z = f_thread + n_faces · f_face + n_interfaces · f_interface",
            "guide values by roughness range (R_z < 10 µm, 10 to < 40 µm, 40 to < 160 µm) and load kind",
        ),
        assumptions=(
            "Compact joint of steel parts with uncoated, machined surfaces.",
            "The same roughness range applies to all contact faces.",
        ),
        limitations=(
            "Roughness below 160 µm. No coated, painted, soft or sealed surfaces.",
            "Guide values only: the scatter of real embedding is large, and thin or flexible joints lose more "
            "preload for the same embedding.",
            "The values were compared with a software handbook that reproduces the guide values, not with "
            "the standard itself.",
        ),
        sources=(VDI_2230_EMBEDDING,),
        related=("mechanical/B-03", "mechanical/B-13", "mechanical/B-14"),
        formula=_formula,
    )
)
