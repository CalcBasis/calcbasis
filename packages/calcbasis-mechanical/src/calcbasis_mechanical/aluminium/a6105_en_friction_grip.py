"""mechanical/A-6105 — slip-resistant bolted joints in aluminium (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, PROOF, bad, choice, en1999, load, need, outside, passes, positive

CALC_ID = "mechanical/A-6105"


def _formula(v, ctx):
    if v["proof_strength"] <= 200.0:
        raise outside(
            CALC_ID,
            "the code allows friction joints only for parts with a proof strength above 200 MPa.",
            "Use bolts in bearing (A-6101).",
        )
    final = v["category"] == "ultimate"
    slip = v["slip_factor"]
    if slip is None:
        size = need(v, "total_thickness", "The slip factor")
        if size < 12.0:
            raise outside(
                CALC_ID,
                "the table of slip factors starts at a total thickness of 12 mm.",
                "Enter a tested slip_factor.",
            )
        slip = 0.27 if size < 18.0 else 0.33 if size < 24.0 else 0.37 if size < 30.0 else 0.40
    partial = v["gamma_ms"] or (1.25 if final else 1.10)
    preload = v["preload"] or 0.7 * v["bolt_strength"] * v["stress_area"] / 1.0e3
    if preload > 0.7 * v["bolt_strength"] * v["stress_area"] / 1.0e3 * (1.0 + EPS):
        raise bad("The preload is above 0.7·f_ub·A_s.", "Lower preload.")
    clamp = preload - 0.8 * v["tension"]
    if clamp <= 0.0:
        raise outside(CALC_ID, "the tension takes away the whole clamping force.", "Use more or larger bolts.")
    one = v["friction_faces"] * slip * clamp / partial
    use = v["shear"] / one
    passes(ctx, use, "The joint")
    return {
        "utilization": use,
        "slip_resistance": one,
        "preload_used": preload,
        "slip_factor_used": slip,
        "partial_factor": partial,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Slip-resistant bolted joints in aluminium (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Slip resistance of a preloaded high strength bolt in an aluminium joint by Eurocode 9, with "
            "slip factors for blasted surfaces and the loss of clamping from tension."
        ),
        keywords=(
            "slip resistant bolt aluminium friction grip",
            "preloaded bolts aluminum slip factor blasted",
            "EN 1999 8.5.9 high strength bolts slip resistance",
            "铝合金 高强度螺栓 摩擦型",
            "欧标 铝合金 预紧螺栓 抗滑移",
        ),
        inputs=(
            load("shear", "Design shear force on one bolt.", "kN", "F_v"),
            load("tension", "Design tension on the bolt.", "kN", "F_t", default=0.0, default_reason="Shear only."),
            choice(
                "category",
                (
                    "ultimate: no slip under ultimate loads (category C). service: no slip under service loads "
                    "(category B)."
                ),
                "ultimate",
                "service",
            ),
            positive(
                "bolt_strength",
                "Tensile strength of the bolt, class 8.8 or 10.9.",
                "MPa",
                "f_ub",
                hard_min=800.0,
                hard_min_exclusive=False,
            ),
            positive("stress_area", "Tensile stress area.", "mm**2", "A_s"),
            positive("preload", "Preload; without it the full value.", "kN", "F_p", required=False),
            positive(
                "friction_faces",
                "Number of friction faces.",
                "1",
                "n_f",
                whole=True,
                default=1,
                default_reason="Lap joint.",
            ),
            positive(
                "total_thickness",
                "Total thickness of the joined parts, for the slip factor of blasted surfaces.",
                "mm",
                "Σt",
                required=False,
            ),
            positive(
                "slip_factor",
                "Slip factor from tests, in place of the table.",
                "1",
                "μ_t",
                hard_max=1.0,
                required=False,
            ),
            positive(
                "gamma_ms",
                "Partial factor for slip, if it differs from the recommended value.",
                "1",
                "γ_Ms",
                hard_min=1.0,
                hard_min_exclusive=False,
                hard_max=2.0,
                required=False,
            ),
            PROOF,
        ),
        outputs=(
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("slip_resistance", "Slip resistance of one bolt.", "kN", "F_s,Rd"),
            Output("preload_used", "Preload.", "kN", "F_p,C"),
            Output("slip_factor_used", "Slip factor.", "1", "μ"),
            Output("partial_factor", "Partial factor.", "1", "γ"),
        ),
        formulas=(
            "F_p,C = 0.7·f_ub·A_s",
            "F_s,Rd = n_f·μ·(F_p,C − 0.8·F_t)/γ",
            "μ = 0.27 (Σt 12 to 18 mm), 0.33 (to 24), 0.37 (to 30), 0.40 (30 and more)",
            "γ = 1.25 (ultimate), 1.10 (service)",
            "U = F_v/F_s,Rd",
        ),
        assumptions=(
            "Round holes with normal clearance.",
            ("The slip factors of the table are for surfaces blasted to a roughness R_a of about 12.5 µm."),
        ),
        limitations=(
            EN_NOTE,
            ("Also check bearing and shear of the bolt under ultimate loads (A-6101), and the net section."),
            (
                "Preload is lost with temperature and creep of the aluminium; the code asks for care above "
                "normal temperature."
            ),
            "With a slip factor from tests the code lets γ_Ms for ultimate loads drop by 0.1.",
        ),
        sources=(en1999("8.5.9 and table 8.6", "High strength bolts in slip-resistant connections."),),
        related=(
            "mechanical/A-6101",
            "mechanical/A-6107",
            "mechanical/A-6103",
        ),
        formula=_formula,
    )
)
