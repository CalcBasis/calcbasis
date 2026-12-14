"""mechanical/B-15 — unified inch (UN) thread geometry and tensile stress area."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import NASA_RP_1228

ASME_B1_1 = Source(
    title="ASME B1.1, Unified Inch Screw Threads (UN, UNR and UNJ Thread Forms)",
    publisher="ASME",
    license_status="method_cited",
    note="Basic profile relations and the tensile stress area formula. Method cited; tables not reproduced.",
)

# Standard coarse (UNC) and fine (UNF) series: nominal diameter in sixteenths of an inch -> threads per inch.
# Thread designations are facts; they are restated here, not copied as a table layout.
_UNC = {4: 20, 5: 18, 6: 16, 7: 14, 8: 13, 9: 12, 10: 11, 12: 10, 14: 9, 16: 8, 18: 7, 20: 7, 22: 6, 24: 6}
_UNF = {4: 28, 5: 24, 6: 24, 7: 20, 8: 20, 9: 18, 10: 18, 12: 16, 14: 14, 16: 12, 18: 12, 20: 12, 22: 12, 24: 12}
_SERIES = {"UNC": _UNC, "UNF": _UNF}


def _standard_tpi(d_in: float, series: str) -> int | None:
    sixteenths = d_in * 16.0
    if abs(sixteenths - round(sixteenths)) > 1e-9:
        return None
    return _SERIES[series].get(round(sixteenths))


def _formula(v, ctx):
    d, tpi, series = v["nominal_diameter"], v["threads_per_inch"], v["series"]
    if tpi is None:
        if series is None:
            raise CalcError(
                "missing_input",
                "Neither threads_per_inch nor series was given, so the pitch is unknown.",
                hint='Give "threads_per_inch", for example 13 for 1/2-13, or "series": "UNC" or "UNF" for a '
                "standard size from 1/4 in to 1 1/2 in.",
                details={"missing": ["threads_per_inch"]},
            )
        tpi = _standard_tpi(d, series)
        if tpi is None:
            raise CalcError(
                "missing_input",
                f"{d:g} in is not a standard {series} size between 1/4 in and 1 1/2 in, so there is no default "
                "number of threads per inch.",
                hint='Give "threads_per_inch" explicitly.',
                details={"missing": ["threads_per_inch"]},
            )
        ctx.default_used(
            "threads_per_inch",
            tpi,
            "1",
            f"Standard {series} series for a {d:g} in thread; used because threads_per_inch was not given.",
        )
    else:
        if tpi != round(tpi):
            ctx.warn("fractional_threads_per_inch", f"{tpi:g} threads per inch is not a whole number; used as given.")
        standard = _standard_tpi(d, series) if series is not None else None
        if standard is not None and standard != tpi:
            ctx.warn(
                "not_the_series_pitch",
                f"The {series} series has {standard} threads per inch at {d:g} in; {tpi:g} is used as given.",
            )
    pitch = 1.0 / tpi
    if pitch > 0.3 * d:
        raise CalcError(
            "out_of_scope",
            "mechanical/B-15 does not apply to these inputs: the pitch is more than 0.3 times the diameter. "
            "No result is returned.",
            hint="Check threads_per_inch: it is the number of threads in one inch, for example 13, not the pitch.",
            details={"violations": ["pitch > 0.3 · d"]},
        )
    height = math.sqrt(3.0) / 2.0 * pitch
    stress_diameter = d - 0.9743 / tpi
    root_diameter = d - 1.3 / tpi
    return {
        "threads_per_inch": tpi,
        "pitch": pitch,
        "pitch_diameter": d - 0.75 * height,
        "minor_diameter": d - 1.25 * height,
        "stress_area": math.pi / 4.0 * stress_diameter**2,
        "root_area": math.pi / 4.0 * root_diameter**2,
    }


register(
    Calculation(
        id="mechanical/B-15",
        name="Unified inch thread geometry and tensile stress area",
        version="1.0.0",
        summary=(
            "Basic dimensions of a unified inch (UN, UNC, UNF) 60° thread from the nominal diameter and the "
            "number of threads per inch: pitch, pitch diameter, basic minor diameter, tensile stress area and "
            "root area. The inch counterpart of mechanical/B-01. Not for metric, pipe, Acme or UNJ threads."
        ),
        keywords=(
            "unified thread",
            "UNC",
            "UNF",
            "inch thread",
            "threads per inch",
            "TPI",
            "stress area",
            "1/2-13",
            "英制螺纹",
            "统一螺纹",
            "应力截面积",
        ),  # fmt: skip
        inputs=(
            Param(
                "nominal_diameter",
                "Nominal (major) diameter of the thread, for example 0.5 in for a 1/2-13 thread.",
                unit="in",
                symbol="D",
                hard_min=0.06,
                hard_max=6.0,
                range_reason="No. 0 (0.060 in) to 6 in.",
            ),
            Param(
                "threads_per_inch",
                "Number of threads in one inch of length, for example 13 for 1/2-13 UNC. If omitted, it is taken "
                "from the series for standard sizes from 1/4 in to 1 1/2 in.",
                symbol="n",
                required=False,
                hard_min=1.0,
                hard_max=100.0,
            ),
            Param(
                "series",
                "Thread series, used to find threads_per_inch when it is not given, and to check it when it is: "
                "UNC (coarse) or UNF (fine).",
                kind="choice",
                choices=("UNC", "UNF"),
                required=False,
            ),
        ),
        outputs=(
            Output("threads_per_inch", "Threads per inch used.", "1", "n"),
            Output("pitch", "Pitch P = 1 / n.", "in", "P"),
            Output("pitch_diameter", "Basic pitch diameter.", "in", "D2"),
            Output("minor_diameter", "Basic minor diameter of the internal thread.", "in", "D1"),
            Output("stress_area", "Tensile stress area of the external thread.", "in**2", "A_t"),
            Output("root_area", "Area at the root (minor diameter) of the external thread.", "in**2", "A_r"),
        ),
        formulas=(
            "P = 1 / n,   H = (√3 / 2) · P",
            "D2 = D − 0.75 · H = D − 0.649519 / n",
            "D1 = D − 1.25 · H = D − 1.082532 / n",
            "A_t = (π / 4) · (D − 0.9743 / n)²",
            "A_r = (π / 4) · (D − 1.3 / n)²",
        ),
        assumptions=(
            "Basic (nominal) profile; tolerances and allowances of the thread class are not applied.",
            "The stress area formula is the one for steels up to about 100 ksi (690 MPa) tensile strength.",
        ),
        limitations=(
            "For very high-strength bolts some specifications use a smaller stress area based on the minimum "
            "pitch diameter; that variant is not computed.",
            "Standard series defaults cover 1/4 in to 1 1/2 in only; numbered sizes and larger sizes need "
            "threads_per_inch.",
        ),
        sources=(ASME_B1_1, NASA_RP_1228),
        related=("mechanical/B-01", "mechanical/B-02-short"),
        formula=_formula,
    )
)
