"""mechanical/A-9409 — deflection limit of framing that supports glass in the United States."""

from __future__ import annotations

from calcbasis import Calculation, Output, Source, register

from ._en1999 import EPS, load, passes, positive

CALC_ID = "mechanical/A-9409"
INCH = 25.4
BREAK = 162.0 * INCH  # 13 ft 6 in


def _formula(v, ctx):
    span = v["span"]
    limit = span / 175.0 if span <= BREAK * (1.0 + EPS) else span / 240.0 + INCH / 4.0
    out = {"deflection_limit": limit, "limit_ratio": span / limit}
    deflection = v["deflection"]
    if v["line_load"] is not None:
        # 5·w·L⁴/(384·E·I) for a member held at both ends; kN/m equals N/mm
        product = 5.0 * v["line_load"] * span**4 / (384.0 * v["modulus"])
        out["needed_inertia"] = product / limit
        if deflection is None and v["inertia"] is not None:
            deflection = product / v["inertia"]
    if deflection is not None:
        out["computed_deflection"] = deflection
        out["utilization"] = deflection / limit
        passes(ctx, out["utilization"], "The deflection")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Deflection limit of curtain wall and window framing (US practice, AAMA TIR-A11 and IBC)",
        version="1.0.0",
        summary=(
            "Largest deflection under wind of a mullion or other member that supports glass, by the US rule L/175 and L/240 + "
            "1/4 inch, with the second moment of area that a uniform wind load needs."
        ),
        keywords=(
            "curtain wall mullion deflection limit L/175",
            "AAMA TIR-A11 deflection L/240 + 1/4 inch",
            "IBC 2018 framing supporting glass deflection",
            "storefront window mullion wind deflection US",
            "美标 幕墙 立柱 L/175 挠度",
            "美国 门窗 竖梃 挠度 L/175",
            "幕墙横梁 立柱 IBC 挠度",
        ),
        inputs=(
            positive("span", "Clear span of the member between its supports.", "mm", "L"),
            load(
                "deflection",
                "Deflection across the glass under the wind load, if you know it.",
                "mm",
                "f",
                required=False,
            ),
            positive(
                "line_load", "Uniform wind load on the member: pressure times spacing.", "kN/m", "w", required=False
            ),
            positive("inertia", "Second moment of area for bending across the glass.", "mm**4", "I", required=False),
            positive(
                "modulus",
                "Modulus of elasticity.",
                "MPa",
                "E",
                default=69600.0,
                default_reason="Usual US value for aluminium, 10 100 ksi.",
            ),
        ),
        outputs=(
            Output("deflection_limit", "Largest deflection allowed.", "mm", "f_u"),
            Output("limit_ratio", "Span over that deflection.", "1", "n", intermediate=True),
            Output("needed_inertia", "Second moment of area that the load needs.", "mm**4", "I_req"),
            Output("computed_deflection", "Deflection that is compared.", "mm", "f_c"),
            Output("utilization", "Deflection over the limit.", "1", "U"),
        ),
        formulas=(
            "f_u = L/175 for L ≤ 4115 mm (13 ft 6 in), L/240 + 6.35 mm above",
            "n = L/f_u",
            "I_req = 5·w·L⁴/(384·E·f_u)",
            "f_c = f as entered, or 5·w·L⁴/(384·E·I)",
            "U = f_c/f_u",
        ),
        assumptions=(
            "The member is held at both ends, with a uniform load.",
            "The International Building Code has this rule for framing that supports glass since its 2018 edition.",
        ),
        limitations=(
            "The code tells which wind load to use for deflection. It is lower than the one for strength.",
            "Many specifications add a fixed limit such as 3/4 inch (19 mm), and a separate limit for dead load on transoms.",
            "Framing that also supports plaster or other brittle finishes has stricter limits.",
        ),
        sources=(
            Source(
                title="2018 Codes Clarify Deflection Limits for Glass Wall Systems (J. Ruth), on IBC 2018 and AAMA TIR-A11",
                publisher="Glass Magazine, National Glass Association",
                year=2017,
                url="https://www.glassmagazine.com/article/2018-codes-clarify-deflection-limits-glass-wall-systems",
                license_status="method_cited",
                section="Limits by span",
                note="Method cited; text not reproduced. Read online on 2026-12-25.",
            ),
        ),
        related=("mechanical/A-9401", "mechanical/A-1002", "mechanical/A-3704"),
        formula=_formula,
    )
)
