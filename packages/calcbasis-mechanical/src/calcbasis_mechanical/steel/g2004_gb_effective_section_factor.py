"""mechanical/G-2004 — GB 50017 effective section factor for members connected through part of the section."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2004"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="7.1.3, Table 7.1.3; 7.1.1, expressions (7.1.1-1) and (7.1.1-2)",
    note="Where the plates of an axially loaded member do not all transmit force directly at a joint or "
    "splice, the area of the critical section is multiplied by the effective section factor η: 0.85 for an "
    "angle connected by one leg, 0.90 for an I or H section connected by its flanges, 0.70 for an I or H "
    "section connected by its web. The factor is applied here to both the gross-section check N/A ≤ f and "
    "the net-section check N/A_n ≤ 0.7·f_u at the joint, which is this implementation's reading of "
    "'critical section'. Method cited; text not reproduced. Checked against a public online copy of the "
    "text of GB 50017-2017 on 2026-12-19.",
)

FACTORS = {"angle_one_leg": 0.85, "i_section_flanges": 0.90, "i_section_web": 0.70}


def _formula(v, ctx):
    eta = FACTORS[v["connection"]]
    area, f = v["area"], v["design_strength"]
    a_net, fu = v["net_area"], v["ultimate_strength"]
    if (a_net is None) != (fu is None):
        raise CalcError(
            "invalid_value",
            "net_area and ultimate_strength go together for the net-section check.",
            hint="Give both for a member with holes at the joint, or neither.",
        )
    gross = eta * area * f * 1e-3
    out = {"effective_factor": eta, "effective_area": eta * area, "gross_capacity": gross, "capacity": gross}
    if a_net is not None:
        if a_net > area:
            raise CalcError(
                "invalid_value",
                "The net area is larger than the gross area.",
                hint="net_area is the gross area less the holes.",
            )
        net = 0.7 * fu * eta * a_net * 1e-3
        out["net_capacity"] = net
        out["effective_net_area"] = eta * a_net
        out["capacity"] = min(gross, net)
        if net < gross:
            ctx.warn("net_section_governs", "Fracture of the net section governs, not yielding of the gross section.")
    if v["axial_force"] is not None:
        out["utilisation"] = v["axial_force"] / out["capacity"]
        if out["utilisation"] > 1.0:
            ctx.warn("check_fails", "The axial force exceeds the capacity of the section at the joint.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective section factor at joints of axially loaded members (GB 50017)",
        version="1.0.0",
        summary=(
            "Effective section factor η of GB 50017 Table 7.1.3 for an angle connected by one leg and for I "
            "or H sections connected by the flanges or by the web only, with the section strength of the "
            "member at the joint that follows from it."
        ),
        keywords=(
            "GB 50017 effective section factor",
            "shear lag angle connected by one leg",
            "partially connected tension member strength",
            "H section web connection only axial",
            "有效截面系数",
            "单边连接角钢 强度",
            "危险截面 非全部直接传力",
            "工字形 腹板连接 翼缘连接",
        ),
        inputs=(
            Param(
                "connection",
                "Section and the part through which it is connected at the joint or splice.",
                kind="choice",
                choices=tuple(FACTORS),
            ),
            Param("area", "Gross area of the member.", unit="mm**2", symbol="A", **_POS),
            Param("design_strength", "Design strength of the steel.", unit="MPa", symbol="f", **_POS),
            Param("net_area", "Net area at the joint.", unit="mm**2", symbol="A_n", required=False, **_POS),
            Param(
                "ultimate_strength",
                "Minimum tensile strength of the steel.",
                unit="MPa",
                symbol="f_u",
                required=False,
                **_POS,
            ),
            Param("axial_force", "Design axial force.", unit="kN", symbol="N", required=False, **_POS),
        ),
        outputs=(
            Output("capacity", "Axial force the section at the joint can carry.", "kN", "N_max"),
            Output("gross_capacity", "Gross-section capacity η·A·f.", "kN", "N_g"),
            Output("net_capacity", "Net-section capacity 0.7·f_u·η·A_n.", "kN", "N_n"),
            Output("utilisation", "N divided by the capacity.", "1", "N/N_max"),
            Output("effective_factor", "Effective section factor.", "1", "η"),
            Output("effective_area", "η·A.", "mm**2", "A_e", intermediate=True),
            Output("effective_net_area", "η·A_n.", "mm**2", "A_ne", intermediate=True),
        ),
        formulas=(
            "η = 0.85 (angle, one leg), 0.90 (I or H, flanges), 0.70 (I or H, web)",
            "N ≤ η·A·f",
            "N ≤ 0.7·f_u·η·A_n",
        ),
        assumptions=("The factor applies at the joint or splice only; the member away from it has its full area.",),
        limitations=(
            "Only the three cases of Table 7.1.3. Members whose parts are all connected directly use G-2003.",
            "The reduction of the net-section force for friction-type high-strength bolts is not included.",
            "Stability of compression members is a separate check.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2003", "mechanical/G-2305", "mechanical/G-2302"),
        formula=_formula,
    )
)
