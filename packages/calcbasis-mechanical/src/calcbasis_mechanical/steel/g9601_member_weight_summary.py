"""mechanical/G-9601 — weight summary of a list of steel members."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9601"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

ARITHMETIC = Source(
    title="Mass of steel members from mass per metre, length and number (arithmetic; take-off practice)",
    license_status="public_domain",
    note="The allowance for connections, plates, bolts and welds is an input because it depends on the type "
    "of structure and on how much of the detail is already in the list.",
)


def _formula(v, ctx):
    rows = v["members"]
    if not 1 <= len(rows) <= 60:
        raise CalcError(
            "out_of_scope",
            f"{len(rows)} row(s) given; this calculation takes 1 to 60.",
            hint="Group identical members into one row with a quantity, or split the list.",
        )
    net = 0.0
    length = 0.0
    pieces = 0.0
    heaviest = 0.0
    for row in rows:
        piece = row["mass_per_length"] * row["length"]
        net += piece * row["quantity"]
        length += row["length"] * row["quantity"]
        pieces += row["quantity"]
        heaviest = max(heaviest, piece)
    allowance = v["connection_allowance"] * net
    return {
        "total_mass": net + allowance,
        "net_mass": net,
        "allowance_mass": allowance,
        "total_length": length,
        "piece_count": pieces,
        "heaviest_piece": heaviest,
        "average_mass_per_length": net / length,
        "total_weight": (net + allowance) * 9.80665 / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Weight summary of a list of steel members",
        version="1.0.0",
        summary=(
            "Total mass of a list of steel members from the mass per metre, length and number of each, with "
            "an allowance for connections. Returns the net and total mass, the total length, the number of "
            "pieces, the heaviest single piece for lifting and transport, and the total weight as a force."
        ),
        keywords=(
            "steel weight",
            "material take-off",
            "tonnage",
            "bill of materials",
            "member mass",
            "steel quantity",
            "构件重量",
            "材料清单",
            "用钢量",
            "钢材重量汇总",
            "工程量",
        ),
        inputs=(
            Param(
                "members",
                "One row per member type.",
                kind="table",
                fields=(
                    Param("mass_per_length", "Mass per metre of the section.", unit="kg/m", **_POS),
                    Param("length", "Length of one piece.", unit="m", **_POS),
                    Param(
                        "quantity",
                        "Number of identical pieces.",
                        unit="1",
                        whole=True,
                        hard_min=1,
                        default=1,
                        default_reason="A single piece.",
                    ),
                ),
            ),
            Param(
                "connection_allowance",
                "Allowance for connections, plates, bolts and welds as a fraction of the member mass.",
                unit="1",
                symbol="a",
                hard_min=0.0,
                hard_max=0.5,
                default=0.0,
                default_reason="No allowance: the result is the mass of the listed members only.",
            ),
        ),
        outputs=(
            Output("total_mass", "Mass of the members plus the allowance.", "kg", "M"),
            Output("net_mass", "Mass of the listed members.", "kg", "M_0"),
            Output("allowance_mass", "Mass added for connections.", "kg", "M_a"),
            Output("total_length", "Total length of all pieces.", "m", "ΣL"),
            Output("piece_count", "Number of pieces.", "1", "N"),
            Output("heaviest_piece", "Mass of the heaviest single piece, without allowance.", "kg", "m_max"),
            Output(
                "average_mass_per_length",
                "Net mass divided by total length.",
                "kg/m",
                intermediate=True,
            ),
            Output("total_weight", "Total mass as a force, with g = 9.80665 m/s².", "kN", "W", intermediate=True),
        ),
        formulas=(
            "M_0 = Σ m_i·L_i·n_i",
            "M_a = a·M_0",
            "M = M_0 + M_a",
            "W = M·g",
        ),
        assumptions=(
            "Mass per metre is the tabulated value of the section; rolling tolerances are not considered.",
            "Plates can be entered as a strip: mass per metre = 7.85 kg per mm of thickness per metre of width.",
        ),
        limitations=(
            "The allowance is a judgement, not a rule. Simple beam-and-column frames need a few percent; "
            "heavily stiffened or trussed work needs more.",
            "Paint, galvanizing and fireproofing are not included.",
        ),
        sources=(ARITHMETIC,),
        related=("mechanical/G-8605", "mechanical/G-9307"),
        formula=_formula,
    )
)
