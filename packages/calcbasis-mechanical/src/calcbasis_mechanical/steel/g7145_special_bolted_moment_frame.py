"""mechanical/G-7145 — expected strength of a cold-formed special bolted moment connection, AISI S400-20 E4.3."""

from __future__ import annotations

from math import exp, hypot, log

from calcbasis import Calculation, Output, Param, register

from ._aisi_s100 import s400

CALC_ID = "mechanical/G-7145"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
BEARING_LIMIT = 8.636  # mm, 0.34 in, bearing deformation of the outermost bolt
BEARING_RATE = 5.0 / 25.4  # 1/mm
PATTERNS = ((63.5, 76.2), (76.2, 152.4), (76.2, 254.0))  # mm, a and b
COLUMN_SPACINGS = (107.95, 158.75)  # mm, c


def bolt_group(a: float, b: float, c: float, h: float, law) -> tuple[float, float]:
    """Shear at the column base over the force of the outermost bolt law, and the arm of the outermost bolt.

    Eight bolts turn about a centre on the column axis, y above the middle of the group. The bolt forces balance the
    base shear and its moment.
    """
    rows = [(c / 2.0, sign * y) for sign in (1.0, -1.0) for y in (b / 2.0, b / 2.0 + a)]

    def state(y):
        arms = [hypot(x, r - y) for x, r in rows]
        far = max(arms)
        forces = [law(arm / far) for arm in arms]
        push = 2.0 * sum(f * (y - r) / arm for f, arm, (_, r) in zip(forces, arms, rows, strict=True))
        turn = 2.0 * sum(f * arm for f, arm in zip(forces, arms, strict=True)) / (h + y)
        return push, turn, far

    low, high = 0.0, 2.0 * a + b
    for _ in range(100):
        mid = (low + high) / 2.0
        push, turn, _far = state(mid)
        low, high = (mid, high) if push < turn else (low, mid)
    _push, turn, far = state((low + high) / 2.0)
    return turn, far


def _formula(v, ctx):
    a, b, c, h = v["spacing_a"], v["spacing_b"], v["spacing_c"], v["height"] * 1e3
    n, columns = float(v["channels"]), v["column_count"]
    listed = any(abs(a - x) < 1.0 and abs(b - y) < 1.0 for x, y in PATTERNS)
    if not (listed and any(abs(c - x) < 1.0 for x in COLUMN_SPACINGS)):
        ctx.warn("bolt_pattern", "AISI S400 allows only its tabulated eight-bolt patterns. This one is not among them.")
    slip, far = bolt_group(a, b, c, h, lambda r: 1.0)
    vs = slip * n * 0.33 * v["bolt_tension"]
    ds = 2.0 * v["hole_oversize"] * h / far
    beam = (v["web_thickness"] + v["plate_thickness"]) * v["beam_tensile_strength"]
    column = v["column_thickness"] * v["column_tensile_strength"]
    r0 = v["bolt_diameter"] * min(beam * v["beam_ratio"], column * v["column_ratio"]) / 1e3
    ratio = min(beam, column) / max(beam, column)
    cdb = 1.0 - 0.588 * log(1.0 - 0.817 * ratio**1.82)

    def bearing(r):
        return 2.1 * (1.0 - exp(-BEARING_RATE * BEARING_LIMIT * r)) ** 0.55

    share, far_b = bolt_group(a, b, c, h, bearing)
    vmax = share * n * r0
    dmax = cdb * BEARING_LIMIT * h / far_b
    drift, stiffness = v["story_drift"], v["frame_stiffness"]

    def bearing_shear(d):
        return vmax * (1.0 - (1.0 - min(d / dmax, 1.0)) ** 1.43) ** 0.5

    free = drift - ds
    low, high = 0.0, max(free - columns * vs / stiffness, 0.0)
    for _ in range(100):
        mid = (low + high) / 2.0
        if mid < free - columns * (vs + bearing_shear(mid)) / stiffness:
            low = mid
        else:
            high = mid
    db = (low + high) / 2.0
    vb = bearing_shear(db)
    if db > dmax:
        ctx.warn("beyond_bearing", "The drift asks for more bearing deformation than the bolts were tested for.")
    if high == 0.0:
        ctx.warn("slip_only", "The drift is used up by elastic sway and bolt slip. The bolts do not go into bearing.")
    ve = vs + vb
    out = {
        "expected_shear": ve,
        "expected_moment": ve * h / 1e3,
        "slip_shear": vs,
        "bearing_shear": vb,
        "bearing_shear_limit": vmax,
        "slip_drift": ds,
        "bearing_drift": db,
        "bearing_drift_limit": dmax,
        "elastic_drift": columns * ve / stiffness,
        "bearing_ratio": ratio,
        "deformation_factor": cdb,
        "slip_factor": slip,
        "bearing_factor": share,
    }
    if v["plate_thickness"] > 0.0:
        out["plate_shear"] = ve / n * v["plate_thickness"] / (v["web_thickness"] + v["plate_thickness"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel special bolted moment frame: expected shear and moment at the connection (AISI S400)",
        version="1.0.0",
        summary=(
            "Column shear and moment that the bolted beam-to-column connection of a one-storey frame of C-beams and hollow "
            "section columns develops at the design storey drift, from bolt slip and bearing. Beams and columns are designed for it."
        ),
        keywords=(
            "special bolted moment frame cold-formed",
            "CFS-SBMF expected strength",
            "AISI S400 E4 moment connection slip bearing",
            "mezzanine frame HSS column channel beam seismic",
            "eccentric bolt group instantaneous centre slip",
            "冷弯型钢 特殊螺栓连接 抗弯框架 抗震",
            "钢平台 方管柱 槽形梁 螺栓 抗弯节点 预期承载力",
            "AISI S400 螺栓 滑移 承压 层间变形",
        ),
        inputs=(
            Param(
                "height",
                "Height from the column base to the centre line of the beam.",
                unit="m",
                symbol="h",
                hard_max=10.7,
                **_POS,
            ),
            Param(
                "channels",
                "C-beams at the column: one side (1) or both sides (2).",
                unit="1",
                symbol="N",
                whole=True,
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param("spacing_a", "Outer vertical spacing of the bolts.", unit="mm", symbol="a", **_POS),
            Param("spacing_b", "Middle vertical spacing of the bolts.", unit="mm", symbol="b", **_POS),
            Param("spacing_c", "Horizontal spacing of the bolts.", unit="mm", symbol="c", **_POS),
            Param("web_thickness", "Thickness of the beam web.", unit="mm", symbol="t_w", **_POS),
            Param(
                "plate_thickness",
                "Thickness of the bearing plate welded to the web.",
                unit="mm",
                symbol="t_p",
                default=0.0,
                default_reason="No bearing plate.",
                hard_min=0.0,
            ),
            Param("beam_tensile_strength", "Tensile strength of the beam web.", unit="MPa", symbol="F_ub", **_POS),
            Param(
                "beam_ratio",
                "Expected over specified tensile strength of the beam.",
                unit="1",
                symbol="R_tb",
                hard_min=1.0,
            ),
            Param("column_thickness", "Wall thickness of the column.", unit="mm", symbol="t_c", **_POS),
            Param("column_tensile_strength", "Tensile strength of the column.", unit="MPa", symbol="F_uc", **_POS),
            Param(
                "column_ratio",
                "Expected over specified tensile strength of the column.",
                unit="1",
                symbol="R_tc",
                hard_min=1.0,
            ),
            Param("story_drift", "Design storey drift.", unit="mm", symbol="Δ", **_POS),
            Param("frame_stiffness", "Elastic lateral stiffness of the frame line.", unit="kN/mm", symbol="K", **_POS),
            Param("column_count", "Columns in the frame line.", unit="1", symbol="n", whole=True, hard_min=2.0),
            Param(
                "hole_oversize",
                "Hole diameter less bolt diameter.",
                unit="mm",
                symbol="h_os",
                default=1.5875,
                default_reason="Standard hole, 1/16 in over the bolt.",
                hard_min=0.0,
            ),
            Param(
                "bolt_diameter",
                "Bolt diameter.",
                unit="mm",
                symbol="d",
                default=25.4,
                default_reason="The standard asks for bolts of 1 in.",
                **_POS,
                metric_thread=True,
            ),
            Param(
                "bolt_tension",
                "Tension in a snug-tight bolt.",
                unit="kN",
                symbol="T",
                default=44.5,
                default_reason="Value of the standard for bolts of 1 in.",
                **_POS,
            ),
        ),
        outputs=(
            Output("expected_shear", "Expected shear of one column.", "kN", "V_e"),
            Output("expected_moment", "Expected moment at the bolt group.", "kN*m", "M_e"),
            Output("plate_shear", "Required shear strength of one bearing plate.", "kN", "V_bp"),
            Output("slip_shear", "Part from bolt slip.", "kN", "V_S"),
            Output("bearing_shear", "Part from bolt bearing.", "kN", "V_B"),
            Output("slip_drift", "Drift from bolt slip.", "mm", "Δ_S"),
            Output("bearing_drift", "Drift from bolt bearing.", "mm", "Δ_B"),
            Output("elastic_drift", "Drift from the elastic frame.", "mm", "Δ_el"),
            Output(
                "bearing_shear_limit", "Shear at the bearing strength of the group.", "kN", "V_B,max", intermediate=True
            ),
            Output(
                "bearing_drift_limit", "Drift at the bearing strength of the group.", "mm", "Δ_B,max", intermediate=True
            ),
            Output("slip_factor", "Shear over slip force of one bolt.", "1", "G_S", intermediate=True),
            Output("bearing_factor", "Shear over R_0.", "1", "G_B", intermediate=True),
            Output("bearing_ratio", "Weaker over stronger part in bearing.", "1", "RBS", intermediate=True),
            Output("deformation_factor", "Factor for bearing in both parts.", "1", "C_DB", intermediate=True),
        ),
        formulas=(
            "V_e = V_S + V_B, M_e = h·V_e",
            "V_S = G_S·N·0.33·T, Δ_S = 2·h_os·h/d_max",
            "V_B,max = G_B·N·R_0, R_0 = min(d·t·R_t·F_u)",
            "Δ_B,max = C_DB·8.636 mm·h/d_max",
            "C_DB = 1 − 0.588·ln(1 − 0.817·RBS^1.82)",
            "RBS = (t·F_u) weaker/(t·F_u) stronger, beam with t = t_w + t_p",
            "(V_B/V_B,max)² + (1 − Δ_B/Δ_B,max)^1.43 = 1",
            "Δ_B = Δ − Δ_S − n·V_e/K",
            "G_S = Σd_i/(h + y_0), G_B = Σ(d_i·R_i/R_0)/(h + y_0), y_0: centre above the group",
            "R_i = 2.1·R_0·(1 − e^(−5·δ_i))^0.55, δ_i in inches",
            "V_bp = V_e/N·t_p/(t_w + t_p)",
        ),
        assumptions=(
            "All columns of the line are alike, pinned at the base and joined to the beam in the same way.",
            "G_S, G_B and the arm d_max are worked out for the bolts entered, instead of read from the tables of the standard. "
            "They agree with the commentary tables within 1 %, and within 2 % for the drift limit.",
            "The factor 2.1 on the bearing force is found from the same tables. It is not printed in the standard.",
            "P-Δ effects are in the design drift.",
        ),
        limitations=(
            "For the United States and Mexico, one storey up to 10.7 m high, with the member limits of AISI S400 E4.4.",
            "The horizontal load effect need not be taken above Ω_o·E_h.",
            "The beam, the column and the bolts still have to be checked for these forces after AISI S100.",
        ),
        sources=(s400("E4.3, E4.4 and commentary C-E4.3.3 with tables C-E4.3.3-1 and C-E4.3.3-2"),),
        related=("mechanical/G-7135", "mechanical/G-7133", "mechanical/G-7123", "mechanical/G-7119"),
        formula=_formula,
    )
)
