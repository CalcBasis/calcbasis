"""mechanical/A-6004 — friction-type high-strength bolts in aluminium (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb50429 import GB_NOTE, choice, gb50429, load, need, passes, positive

CALC_ID = "mechanical/A-6004"
PRELOAD = {"8.8": {"M16": 80.0, "M20": 125.0, "M24": 175.0}, "10.9": {"M16": 100.0, "M20": 155.0, "M24": 225.0}}


def _formula(v, ctx):
    preload = PRELOAD[v["grade"]][v["size"]]
    slip = 0.8 * v["friction_faces"] * v["slip_factor"] * preload
    pull, tension = 0.8 * preload, v["tension"]
    out = {"shear_resistance": slip, "tension_resistance": pull, "preload": preload, "shear_share": v["shear"] / slip}
    use = v["shear"] / slip
    if tension > 0.0:
        punching = need(v, "punching_resistance", "Tension", "Work it out with A-6002.")
        if punching < pull:
            pull = out["tension_resistance"] = punching
            ctx.warn("punching_governs", "The aluminium under the head limits the tension of the bolt.")
        use += tension / pull
        out["tension_share"] = tension / pull
    passes(ctx, use, "The bolt")
    return {"utilization": use, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Friction-type high-strength bolts in aluminium (GB 50429)",
        version="1.0.0",
        summary=(
            "Resistance of one preloaded high-strength bolt that joins aluminium parts by friction, in shear, in "
            "tension and in both, by GB 50429-2007."
        ),
        keywords=(
            "friction grip bolt aluminium",
            "slip resistant bolt aluminum connection",
            "preloaded bolt aluminium GB 50429",
            "铝合金 高强度螺栓 摩擦型",
            "铝合金 摩擦型连接 抗滑移",
        ),
        inputs=(
            choice("size", "Size of the bolt.", "M16", "M20", "M24"),
            choice("grade", "Property class of the bolt.", "8.8", "10.9"),
            load("shear", "Force of one bolt along the joint.", "kN", "N_v"),
            load("tension", "Tension of one bolt from outside, with prying.", "kN", "N_t"),
            positive("friction_faces", "Number of faces that carry friction.", "1", "n_f", whole=True),
            positive(
                "slip_factor", "Slip factor of the faces, from tests on your own surfaces.", "1", "μ", hard_max=1.0
            ),
            positive(
                "punching_resistance",
                "Resistance of the aluminium to punching under the head or nut (A-6002).",
                "kN",
                "N_tpb",
                required=False,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization.", "1", "U"),
            Output("shear_resistance", "Slip resistance of the bolt.", "kN", "N_vb"),
            Output("tension_resistance", "Tension resistance of the bolt.", "kN", "N_tb"),
            Output("preload", "Preload of the bolt.", "kN", "P", intermediate=True),
            Output("shear_share", "Shear over its resistance.", "1", "U_v", intermediate=True),
            Output("tension_share", "Tension over its resistance.", "1", "U_t", intermediate=True),
        ),
        formulas=(
            "N_vb = 0.8·n_f·μ·P",
            "N_tb = min(0.8·P, N_tpb)",
            "U = U_v + U_t = N_v/N_vb + N_t/N_tb ≤ 1",
        ),
        assumptions=("The bolts are tightened to the preload of table 9.1.2.",),
        limitations=(
            GB_NOTE,
            "The code gives no slip factor for aluminium and asks for tests. Rolled or anodized faces can slip early.",
            "Aluminium creeps and loses preload when it gets warm; check the preload in service.",
            "Long joints, packing plates and joints on one side need further reductions (A-6006).",
        ),
        sources=(gb50429("9.1.2, table 9.1.2, with commentary", "Preload, slip and tension resistance."),),
        related=("mechanical/A-6002", "mechanical/A-6005", "mechanical/B-29"),
        formula=_formula,
    )
)
