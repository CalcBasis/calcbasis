"""mechanical/F-1303 — old and new scale of particle sizes."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import exactly_one

ISO_TR_16386 = Source(
    title="ISO/TR 16386:1999, Impact of changes in ISO fluid power particle counting (free sample)",
    publisher="ISO, sample by iTeh",
    license_status="method_cited",
    year=1999,
    section="Table 1",
    url="https://cdn.standards.iteh.ai/samples/30945/5bce68afe8494f4dabeb62195df3ea79/ISO-TR-16386-1999.pdf",
    note="Read for the eleven pairs of sizes from 1 to 40 µm, to which the curve used here was fitted.",
)
BECKMAN_ACFTD = Source(
    title="What to do now that ACFTD is discontinued",
    publisher="Beckman Coulter",
    license_status="method_cited",
    url="https://media.beckman.com/-/media/pdf-assets/application-notes/"
    "particle-counting-hiac-acftd-calibration-discontinue-to-do-201903.pdf",
    note="Read for the pairs 50 µm with 38 µm(c) and 100 µm with 68.8 µm(c).",
)
SCALE_FIT = Source(
    title="CalcBasis fit: one smooth curve through the pairs of sizes of both sources",
    license_status="own_derivation",
    note="It meets all thirteen pairs within 1.6 %.",
)
FLOOR, FACTOR, POWER, BLEND = 4.14, 1.24, 0.875, 2.25

CALC_ID = "mechanical/F-1303"


def new_size(old: float) -> float:
    return (FLOOR**BLEND + (FACTOR * old**POWER) ** BLEND) ** (1.0 / BLEND)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, ("old_size", "new_size"), "One size on either scale.")
    if given == "old_size":
        old, new = v["old_size"], new_size(v["old_size"])
    else:
        new = v["new_size"]
        if not new_size(1.0) <= new <= new_size(100.0):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: only sizes from {new_size(1.0):.2f} to {new_size(100.0):.1f} µm(c) have an old counterpart. No "
                "result is returned.",
                hint="Below about 4.3 µm(c) the old scale has no size at all.",
            )
        old = ((new**BLEND - FLOOR**BLEND) ** (1.0 / BLEND) / FACTOR) ** (1.0 / POWER)
    return {"size_old_scale": old, "size_new_scale": new, "size_ratio": new / old}


register(
    Calculation(
        id=CALC_ID,
        name="Particle size on the old (ACFTD) and new (ISO MTD) scale",
        version="1.0.0",
        summary=(
            "Converts a particle size measured with the old calibration by test dust ACFTD (ISO 4402) into the "
            "size in µm(c) of the present calibration (ISO 11171), or back, for example to compare the fineness "
            "of old and new filter elements."
        ),
        keywords=(
            "ACFTD to ISO MTD",
            "ISO 4402 to ISO 11171",
            "micron(c) conversion",
            "old and new particle size filter",
            "µm(c) meaning",
            "颗粒尺寸 新旧标定",
            "ACFTD 微米 µm(c)",
            "ISO 11171 标定",
            "过滤精度 新旧对照",
            "滤芯精度 µm(c)",
        ),
        inputs=(
            Param(
                "old_size",
                "Size on the old scale (ACFTD, ISO 4402).",
                unit="um",
                symbol="d",
                required=False,
                hard_min=1.0,
                hard_max=100.0,
            ),
            Param(
                "new_size",
                "Size on the new scale in µm(c) (ISO 11171).",
                unit="um",
                symbol="d_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("size_old_scale", "Size on the old scale.", "um", "d_1"),
            Output("size_new_scale", "Size on the new scale, µm(c).", "um", "d_c1"),
            Output("size_ratio", "New size over old size.", "1", "k"),
        ),
        formulas=(
            "d_c1 = [4.14^2.25 + (1.24·d^0.875)^2.25]^(1/2.25), sizes in µm",
            "d_1 = {[(d_c^2.25 − 4.14^2.25)^(1/2.25)]/1.24}^(1/0.875)",
            "k = d_c1/d_1",
        ),
        assumptions=(("The same particle is meant on both scales; only the way of measuring it changed."),),
        limitations=(
            (
                "The curve is a fit within 1.6 % of the pairs in the sources, close enough to compare filters, "
                "not to calibrate a counter."
            ),
            ("A beta ratio cannot be carried over exactly: it also depends on the dust of the test."),
        ),
        sources=(
            SCALE_FIT,
            ISO_TR_16386,
            BECKMAN_ACFTD,
        ),
        related=(
            "mechanical/F-1301",
            "mechanical/F-1305",
            "mechanical/F-1302",
        ),
        formula=_formula,
    )
)
