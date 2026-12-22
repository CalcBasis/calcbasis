"""mechanical/L-8104 — distribution of the storey seismic shear to lateral members, GB/T 50011 5.2.6."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_seismic_sources import gb50011

CALC_ID = "mechanical/L-8104"


def _formula(v, ctx):
    rows = v["members"]
    shear = v["storey_shear"]
    floor = v["floor_type"]
    ks = [r["stiffness"] for r in rows]
    gs = [r["tributary_gravity"] for r in rows]
    sk, sg = sum(ks), sum(gs)
    if floor in ("rigid", "semi_rigid") and sk <= 0:
        raise CalcError("invalid_value", f"{CALC_ID}: the member stiffnesses add up to zero.",
                        hint="Give the equivalent lateral stiffness of each member.")  # fmt: skip
    if floor in ("flexible", "semi_rigid") and sg <= 0:
        raise CalcError("invalid_value", f"{CALC_ID}: the tributary gravity loads add up to zero.",
                        hint="Give the gravity load representative value on each member's tributary area.")  # fmt: skip
    by_k = [shear * k / sk for k in ks] if sk > 0 else [0.0] * len(ks)
    by_g = [shear * g / sg for g in gs] if sg > 0 else [0.0] * len(gs)
    if floor == "rigid":
        shares = by_k
    elif floor == "flexible":
        shares = by_g
    else:
        shares = [(a + b) / 2 for a, b in zip(by_k, by_g, strict=True)]
    k = int(v["member"])
    if k > len(rows):
        raise CalcError("invalid_value", f"{CALC_ID}: member {k} is beyond the {len(rows)} listed.",
                        hint="member counts the rows from 1.")  # fmt: skip
    ctx.warn("member_shears", "Member shears: " + "; ".join(f"{i}: {s:.3f}" for i, s in enumerate(shares, 1)))
    return {
        "member_shear": shares[k - 1],
        "stiffness_share": by_k[k - 1],
        "gravity_share": by_g[k - 1],
        "largest_member_shear": max(shares),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Storey seismic shear distribution to lateral members (GB 50011)",
        version="1.0.0",
        summary=(
            "Share of the storey seismic shear taken by each lateral-force member: by equivalent stiffness for "
            "rigid floors, by tributary gravity load for flexible (timber) floors, and the mean of the two for "
            "semi-rigid precast floors (GB/T 50011-2010 (2024 edition) 5.2.6)."
        ),
        keywords=(
            "GB 50011",
            "shear distribution",
            "rigid diaphragm",
            "flexible diaphragm",
            "楼层剪力分配",
            "刚性楼盖",
            "柔性楼盖",
            "半刚性楼盖",
            "抗震",
        ),  # fmt: skip
        inputs=(
            Param("storey_shear", "Storey seismic shear.", unit="kN", symbol="V", hard_min=0.0),
            Param(
                "floor_type",
                "rigid (cast-in-place concrete), flexible (timber) or semi_rigid (precast).",
                kind="choice",
                choices=("rigid", "flexible", "semi_rigid"),
            ),  # fmt: skip
            Param(
                "members",
                "Lateral-force members of the storey in the direction considered.",
                kind="table",
                fields=(
                    Param(
                        "stiffness", "Equivalent lateral stiffness (any consistent unit).", unit="kN/m", hard_min=0.0
                    ),  # fmt: skip
                    Param(
                        "tributary_gravity",
                        "Gravity load representative value on the tributary area.",
                        unit="kN",
                        hard_min=0.0,
                    ),  # fmt: skip
                ),
                min_rows=1,
                max_rows=100,
            ),
            Param(
                "member",
                "Row number of the member to report.",
                unit="1",
                whole=True,
                hard_min=1.0,
                default=1.0,
                default_reason="The first member; the warning lists every member.",
            ),  # fmt: skip
        ),
        outputs=(
            Output("member_shear", "Shear taken by the member.", "kN", "V_m"),
            Output("largest_member_shear", "Largest member shear in the storey.", "kN", "V_m,max"),
            Output("stiffness_share", "Share by stiffness.", "kN", "V_K", intermediate=True),
            Output("gravity_share", "Share by tributary gravity.", "kN", "V_G", intermediate=True),
        ),
        formulas=("V_m = V K_m/ΣK (rigid), V G_m/ΣG (flexible), mean of the two (semi-rigid)",),
        assumptions=("Torsion is not included; 5.2.3 or mechanical/L-8105 handles it.",),
        limitations=(
            "Adjustments for spatial action, floor deformation and wall plasticity (5.2.6 item 4) "
            "are left to the designer.",
        ),  # fmt: skip
        sources=(
            gb50011(
                "5.2.6",
                "Rigid floors (cast-in-place and composite precast concrete): by equivalent stiffness; "
                "flexible floors (timber): by gravity load on the tributary area; semi-rigid ordinary "
                "precast concrete floors: mean of the two.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-8101", "mechanical/L-8105"),
        formula=_formula,
    )
)
