"""mechanical/N-3310 — leak scan of an exhaust filter of a biosafety laboratory."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50346_LEAK

CALC_ID = "mechanical/N-3310"


def _formula(v, ctx):
    method = v["method"]
    upstream, downstream = v["upstream_concentration"], v["downstream_concentration"]
    penetration = downstream / upstream
    out = {
        "penetration": penetration,
        "penetration_percent": 100.0 * penetration,
        "efficiency": 100.0 * (1.0 - penetration),
    }
    if method == "counter":
        if upstream < 4000.0:
            ctx.warn(
                "upstream_too_low",
                "Clause 10.1.7 wants at least 4000 particles a litre of 0.5 µm and larger upstream before a "
                "filter is scanned with a particle counter.",
            )
        out["limit"] = 3.0
        out["margin"] = 3.0 - downstream
        out["leak"] = 1.0 if downstream > 3.0 else 0.0
    elif method == "photometer":
        limit = 1e-4 * upstream
        out["limit"] = limit
        out["margin"] = limit - downstream
        out["leak"] = 1.0 if penetration > 1e-4 else 0.0
    else:
        limit = 1e-4 * upstream
        out["limit"] = limit
        out["margin"] = limit - downstream
        out["leak"] = 1.0 if out["efficiency"] < 99.99 else 0.0
    if out["leak"]:
        ctx.warn("point_leaks", "The point is a leak, so the filter may not be left as it is.")
    flow, rated = v["filter_flow"], v["rated_flow"]
    if flow is not None and rated is not None:
        out["flow_share"] = flow / rated
        if flow < rated:
            ctx.warn(
                "flow_below_rated",
                "Clause 10.1.7 does not let a filter be scanned at less air than it gets when the laboratory "
                "runs normally.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Leak scan of a high efficiency filter of a biosafety laboratory, and the efficiency it shows (GB 50346)"
        ),
        version="1.0.0",
        summary=(
            "Judgement of a high efficiency filter of a biosafety laboratory after clauses 10.1.7 and 10.1.8 of "
            "GB 50346: a scan with a particle counter needs at least 4000 particles a litre of 0.5 µm and larger "
            "on the upstream side and counts more than three particles a litre downstream as a leak, a scan with "
            "a photometer counts more than 0.01 % of the upstream reading as a leak, and where the filter cannot "
            "be scanned it is judged by its efficiency, which may not fall below 99.99 %."
        ),
        keywords=(
            "leak scan of a high efficiency filter",
            "HEPA filter integrity test",
            "particle counter scan",
            "photometer scan",
            "filter efficiency test",
            "高效过滤器检漏",
            "原位扫描检漏",
            "粒子计数器扫描法",
            "光度计扫描法",
            "过滤效率法",
        ),
        inputs=(
            Param(
                "method",
                "Way the filter is judged. A particle counter counts particles of 0.5 µm and larger, a photometer reads the mass of an aerosol, and the efficiency method is for a filter that cannot be scanned.",
                kind="choice",
                choices=["counter", "photometer", "efficiency"],
                default="counter",
                default_reason="the direct scan with a particle counter, which clause 10.1.8 prefers",
            ),
            Param(
                "upstream_concentration",
                "Concentration on the upstream side of the filter: particles a litre of 0.5 µm and larger for a counter, or the reading of the photometer in its own measure.",
                unit="1/L",
                symbol="C_u",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e12,
            ),
            Param(
                "downstream_concentration",
                "Concentration the scan reads at the point in question, in the same measure as the upstream value.",
                unit="1/L",
                symbol="C_d",
                hard_min=0.0,
                hard_max=1e12,
            ),
            Param(
                "filter_flow",
                "Air that goes through the filter while it is scanned. Leave it out not to compare with the running flow.",
                unit="m**3/h",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
                required=False,
            ),
            Param(
                "rated_flow",
                "Air that goes through the filter when the laboratory runs normally.",
                unit="m**3/h",
                symbol="q_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
                required=False,
            ),
        ),
        outputs=(
            Output("penetration", "Share of the upstream concentration that comes through at the point.", "1", "P"),
            Output("penetration_percent", "The same as a percentage.", "%", "P_p"),
            Output("efficiency", "Efficiency the filter shows at the point.", "%", "η"),
            Output(
                "limit",
                "Value the clause allows at the point, in the same measure as the concentrations.",
                "1/L",
                "C_l",
            ),
            Output("margin", "Allowed value less the value read. Below zero the point is a leak.", "1/L", "C_m"),
            Output("leak", "1 when the point counts as a leak, 0 when it passes.", "1", "L"),
            Output("flow_share", "Flow of the scan against the running flow.", "1", "x_q"),
        ),
        formulas=(
            "P = C_d/C_u",
            "η = (1 − P)·100 %",
            "counter: the point leaks where C_d > 3 particles a litre",
            "photometer: the point leaks where P > 0.01 %",
            "efficiency method: the filter fails where η < 99.99 %",
        ),
        assumptions=(
            (
                "The aerosol is mixed evenly over the upstream face, which clause 10.1.7 asks to be shown where an "
                "artificial aerosol is used."
            ),
            (
                "The probe is held still over the point while it is read, which is what the limit of the photometer "
                "is written for."
            ),
            "Upstream and downstream are read in the same measure, so their ratio is the penetration.",
        ),
        limitations=(
            (
                "This judges one point of a scan. The filter passes when every point of the face, its frame and its "
                "seal pass, which is a whole scan and not one reading."
            ),
            (
                "The three particles a litre of clause 10.1.7 are for the first filter of the exhaust. A second "
                "filter in series is judged against the standard of clean room construction the clause points to."
            ),
            (
                "The clause wants at least 4000 particles a litre of 0.5 µm and larger upstream when the atmosphere "
                "itself is used as the aerosol. Below that an artificial aerosol has to be brought in and shown to be "
                "even."
            ),
            (
                "The flow during the scan may not fall below the flow of normal running, which is checked here only "
                "where both are given."
            ),
            "Leak testing of the filter housing, which clause 10.1.11 wants by pressure decay, is another test.",
        ),
        sources=(GB_50346_LEAK,),
        related=(
            "mechanical/N-3305",
            "mechanical/N-3306",
            "mechanical/N-3308",
            "mechanical/N-3301",
        ),
        formula=_formula,
    )
)
