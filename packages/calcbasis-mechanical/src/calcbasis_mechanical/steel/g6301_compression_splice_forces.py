"""mechanical/G-6301 — minimum design forces for splices of compression members, AISC 360 J1.4 and EN 1993-1-8 6.2.7.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6301"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J1_4 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, section J1.4 (Compression members "
    "with bearing joints)",
    publisher="AISC",
    license_status="method_cited",
    section="J1.4(a), (b)(1), (b)(2)",
    note="Columns bearing on plates or finished to bear at splices: enough connectors to hold all parts in "
    "place (no force given). Other compression members finished to bear: splice material and connectors "
    "hold all parts in line, with a required strength equal to the lesser of (1) an axial tension of 50 "
    "% of the required compressive strength, or (2) the moment and shear from a transverse load of 2 % "
    "of the required compressive strength applied at the splice, the member taken as pinned and no "
    "other loads acting. Method cited; text not reproduced. Checked against the text of ANSI/AISC "
    "360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)
EN_SPLICE = Source(
    title="EN 1993-1-8:2005 with corrigendum, Eurocode 3: Design of steel structures, part 1-8: Design of joints, "
    "6.2.7.1 (13) to (15)",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.7.1(13), (14) as amended by AC2, (15)",
    note="Not prepared for full contact in bearing: splice material transmits the internal forces and moments at "
    "the splice, taken as not less than 25 % of the moment capacity of the weaker section about both axes and a "
    "shear of 2.5 % of the normal force capacity of the weaker section in both directions. Prepared for full "
    "contact in bearing: splice material transmits at least 25 % of the maximum compressive force in the column "
    "(AC2). Alignment of the abutting ends is maintained by cover plates or other means. Method cited; text not "
    "reproduced. Checked against the text of EN 1993-1-8:2005 (BS EN edition with AC2 markings) on 2026-12-19.",
)


def transverse_effects(pu: float, length: float, position: float) -> tuple[float, float, float]:
    """H = 0.02·P_u at the splice of a pinned member: (H, larger shear at the splice, moment at the splice)."""
    h = 0.02 * pu
    a, b = position, length - position
    return h, h * max(a, b) / length, h * a * b / length


def _need(v, names, why):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {', '.join(missing)} needed {why}. No result is returned.",
            hint=f"Give {', '.join(missing)}.",
        )


def _formula(v, ctx):
    code, contact = v["code"], v["contact_bearing"]
    if code not in ("AISC", "EN"):
        raise CalcError("invalid_value", "code must be AISC or EN.", hint="Use 'AISC' or 'EN'.")
    out: dict[str, float] = {}
    if code == "AISC":
        if v["member"] == "column" and contact == "yes":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: AISC 360 J1.4(a) gives no design force for a column finished to bear; it asks only for "
                "enough connectors to hold all parts in place. No result is returned.",
                hint="For a column splice not finished to bear, design for the actual forces; for EN use code='EN'.",
            )
        if contact == "no":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: J1.4 covers joints that rely on bearing. A splice not finished to bear carries the full "
                "member forces. No result is returned.",
                hint="Design the splice for the member forces, or use code='EN' for the EN minimum forces.",
            )
        _need(v, ["required_compression", "member_length", "splice_position"], "for AISC J1.4(b)")
        pu, length, a = v["required_compression"], v["member_length"], v["splice_position"]
        if a >= length:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the splice at {a:g} m is not inside the member of {length:g} m. No result is returned.",
                hint="splice_position is measured from one end and must be less than member_length.",
            )
        h, shear, moment = transverse_effects(pu, length, a)
        out.update({"splice_tension": 0.5 * pu, "transverse_load": h, "splice_shear": shear, "splice_moment": moment})
        return out
    # EN 1993-1-8
    if contact == "yes":
        _need(v, ["max_compression"], "for a splice prepared for full contact in bearing")
        out["splice_force"] = 0.25 * v["max_compression"]
    else:
        _need(
            v,
            ["moment_capacity_y", "moment_capacity_z", "axial_capacity"],
            "for a splice not prepared for full contact in bearing",
        )
        out["min_moment_y"] = 0.25 * v["moment_capacity_y"]
        out["min_moment_z"] = 0.25 * v["moment_capacity_z"]
        out["min_shear"] = 0.025 * v["axial_capacity"]
        ctx.warn(
            "minimum_only",
            "These are lower bounds: design the splice for the larger of them and the actual internal forces at "
            "the splice, including eccentricity, imperfections and second-order effects.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compression member and column splices: minimum design forces (AISC 360 J1.4, EN 1993-1-8 6.2.7.1)",
        version="1.1.0",
        summary=(
            "Minimum forces for the splice of a compression member. AISC 360 J1.4(b), for members finished to "
            "bear other than columns: the lesser of 50 % of P_u as tension, or the shear and moment from 2 % of "
            "P_u applied laterally at the splice of a pinned member. EN 1993-1-8 6.2.7.1: 25 % of the maximum "
            "compression with full contact bearing, otherwise at least 25 % of the weaker section's moment "
            "capacity about both axes and 2.5 % of its axial capacity as shear."
        ),
        keywords=(
            "column splice",
            "compression splice",
            "AISC 360 J1.4",
            "EN 1993-1-8 6.2.7.1",
            "finished to bear",
            "contact bearing splice",
            "splice design force",
            "2% transverse load",
            "美标",
            "欧标",
            "柱拼接",
            "受压构件拼接",
            "承压拼接",
            "拼接设计力",
            "端面刨平顶紧",
        ),
        inputs=(
            Param("code", "AISC (360-22 J1.4) or EN (1993-1-8).", kind="choice", choices=("AISC", "EN")),
            Param(
                "contact_bearing",
                "Are the ends finished (prepared) for full contact in bearing?",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="the usual detail for compression splices",
            ),
            Param(
                "member",
                "AISC only: column, or other compression member (truss chord, strut).",
                kind="choice",
                choices=("other", "column"),
                default="other",
                default_reason="J1.4(b) gives forces only for members other than columns",
            ),
            Param(
                "required_compression",
                "AISC: required compressive strength of the member (LRFD or ASD).",
                unit="kN",
                symbol="P_u",
                required=False,
                **_POS,
            ),
            Param(
                "member_length",
                "AISC: length of the member between its pinned ends.",
                unit="m",
                symbol="L",
                required=False,
                **_POS,
            ),
            Param(
                "splice_position",
                "AISC: distance from one end of the member to the splice.",
                unit="m",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "max_compression",
                "EN, contact bearing: maximum compressive force in the column.",
                unit="kN",
                symbol="N_Ed,max",
                required=False,
                **_POS,
            ),
            Param(
                "moment_capacity_y",
                "EN, no contact: moment resistance of the weaker section, y-y.",
                unit="kN*m",
                symbol="M_y,Rd",
                required=False,
                **_POS,
            ),
            Param(
                "moment_capacity_z",
                "EN, no contact: moment resistance of the weaker section, z-z.",
                unit="kN*m",
                symbol="M_z,Rd",
                required=False,
                **_POS,
            ),
            Param(
                "axial_capacity",
                "EN, no contact: axial (normal force) resistance of the weaker section.",
                unit="kN",
                symbol="N_Rd",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("splice_tension", "AISC option (1): tension of 0.5·P_u.", "kN", "T_s"),
            Output("splice_shear", "AISC option (2): larger shear at the splice from H.", "kN", "V_s"),
            Output("splice_moment", "AISC option (2): moment at the splice from H.", "kN*m", "M_s"),
            Output("transverse_load", "AISC: H = 0.02·P_u.", "kN", "H", intermediate=True),
            Output("splice_force", "EN, contact bearing: 0.25·N_Ed,max.", "kN", "F_s"),
            Output("min_moment_y", "EN, no contact: 0.25·M_y,Rd.", "kN*m"),
            Output("min_moment_z", "EN, no contact: 0.25·M_z,Rd.", "kN*m"),
            Output("min_shear", "EN, no contact: 0.025·N_Rd in each direction.", "kN"),
        ),
        formulas=(
            "AISC (1): T_s = 0.5·P_u",
            "AISC (2): H = 0.02·P_u,   V_s = H·max(a, L − a)/L,   M_s = H·a·(L − a)/L",
            "EN, contact bearing: F_s = 0.25·N_Ed,max",
            "EN, no contact: M ≥ 0.25·M_Rd (y and z),   V ≥ 0.025·N_Rd (both directions)",
        ),
        assumptions=(
            "AISC option (2): the member is pinned at both ends and only H acts, as J1.4(b)(2) states.",
            "AISC J1.4(b) allows the lesser of options (1) and (2); both are returned for the designer to choose.",
        ),
        limitations=(
            "The bolts, welds and splice plates are not designed here; any tension from the load combinations "
            "must also be carried (J1.4 user note).",
            "AISC J1.4(b) is for members other than columns that are finished to bear; J1.4(a) gives columns no force.",
        ),
        sources=(AISC_J1_4, EN_SPLICE),
        related=("mechanical/G-6314", "mechanical/G-4401"),
        formula=_formula,
    )
)
