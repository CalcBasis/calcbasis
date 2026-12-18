"""mechanical/G-9104 — single-storey bent: distribution of a horizontal force between columns by stiffness."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9104"

SHEAR_DISTRIBUTION = Source(
    title="Shear distribution method for single-storey bents with a rigid link at the column tops "
    "(structural mechanics; standard in the analysis of single-storey industrial buildings)",
    license_status="public_domain",
    note="Lateral stiffness of a column fixed at the base: 3·E·I/h³ with a pinned top, 12·E·I/h³ with a top "
    "held against rotation. The columns share the force in proportion to their stiffness.",
)

FACTOR = {"pinned": 3.0, "rigid": 12.0}


def stiffnesses(columns: list[tuple[float, float]], modulus: float, top: str) -> list[float]:
    """Lateral stiffness of each column in N/mm; heights in mm, I in mm⁴, E in MPa."""
    return [FACTOR[top] * modulus * inertia / height**3 for height, inertia in columns]


def _formula(v, ctx):
    rows = v["columns"]
    n = len(rows)
    report = round(v["report_column"])
    if not 1 <= report <= n:
        raise CalcError(
            "invalid_value",
            f"report_column is {report}, but the columns are numbered 1 to {n}.",
            hint="Give the row number of the column in the columns table.",
        )
    top = v["top_connection"]
    columns = [(row["height"] * 1e3, row["moment_of_inertia"]) for row in rows]
    k = stiffnesses(columns, v["elastic_modulus"], top)
    total = sum(k)
    force = v["load"] * 1e3
    shears = [force * ki / total for ki in k]
    lever = 1.0 if top == "pinned" else 0.5
    moments = [s * h * lever for s, (h, _) in zip(shears, columns, strict=True)]
    displacement = force / total
    tallest = max(h for h, _ in columns)
    if abs(displacement) > tallest / 150.0:
        ctx.warn(
            "large_sway",
            f"The displacement is {abs(displacement):.0f} mm, more than height/150 of the tallest column.",
        )
    biggest = max(range(n), key=lambda i: abs(moments[i]))
    return {
        "column_shear": shears[report - 1] * 1e-3,
        "column_share": k[report - 1] / total,
        "column_base_moment": moments[report - 1] * 1e-6,
        "max_base_moment": abs(moments[biggest]) * 1e-6,
        "max_moment_column": float(biggest + 1),
        "displacement": displacement,
        "total_stiffness": total * 1e-3,
        "column_stiffness": k[report - 1] * 1e-3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Single-storey bent: shear distribution between columns",
        version="1.0.0",
        summary=(
            "Shares a horizontal force at roof level between the columns of a single-storey bent in "
            "proportion to their lateral stiffness. The columns are fixed at the base and joined at the top "
            "by a link that keeps their displacements equal; the tops are either pinned to the link or held "
            "against rotation by a stiff girder. Returns the shear, share and base moment of a chosen "
            "column, the largest base moment, the displacement and the stiffness of the bent."
        ),
        keywords=(
            "shear distribution method",
            "bent frame analysis",
            "lateral stiffness of columns",
            "single-storey industrial building",
            "column stiffness 3EI/h3",
            "排架内力",
            "剪力分配法",
            "排架柱",
            "抗侧刚度",
            "单层厂房",
        ),
        inputs=(
            Param(
                "columns",
                "Columns of the bent, one per row.",
                kind="table",
                max_rows=30,
                fields=(
                    Param(
                        "height",
                        "Height of the column from fixed base to the link.",
                        unit="m",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "moment_of_inertia",
                        "Second moment of area of the column about the axis of bending.",
                        unit="mm**4",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param("load", "Horizontal force at the level of the link.", unit="kN", symbol="F"),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the columns. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "top_connection",
                "pinned: the column tops are hinged to the link (a bent). rigid: a stiff girder holds the "
                "tops against rotation.",
                kind="choice",
                choices=("pinned", "rigid"),
            ),
            Param(
                "report_column",
                "Row number of the column whose forces are reported.",
                symbol="i",
                whole=True,
                hard_min=1.0,
                default=1.0,
                default_reason="The first column in the table is reported when none is chosen.",
            ),
        ),
        outputs=(
            Output("column_shear", "Shear in the chosen column.", "kN", "V_i"),
            Output("column_share", "Share of the force taken by the chosen column.", "1", "η_i"),
            Output("column_base_moment", "Moment at the base of the chosen column.", "kN*m", "M_i"),
            Output("max_base_moment", "Largest base moment of any column, as a magnitude.", "kN*m", "M_max"),
            Output("max_moment_column", "Row number of the column with the largest base moment."),
            Output("displacement", "Horizontal displacement at the level of the link.", "mm", "Δ"),
            Output("total_stiffness", "Lateral stiffness of the bent.", "kN/mm", "K"),
            Output("column_stiffness", "Lateral stiffness of the chosen column.", "kN/mm", "K_i", intermediate=True),
        ),
        formulas=(
            "K_i = 3·E·I_i/h_i³",
            "K_i = 12·E·I_i/h_i³",
            "η_i = K_i/Σ K",
            "V_i = η_i·F",
            "Δ = F/Σ K",
            "M_i = V_i·h_i",
        ),
        assumptions=(
            "The link or girder is axially rigid, so all column tops move by the same amount.",
            "K_i = 3·E·I/h³ and M_i = V_i·h apply to pinned tops; with rigid tops K_i = 12·E·I/h³ and the "
            "moment at each end of the column is V_i·h/2.",
            "Columns are prismatic and fixed at the base.",
        ),
        limitations=(
            "Stepped columns, loads applied to the columns below the link (crane surge, wind on the column) "
            "and pinned bases are not covered.",
            "Second-order effects are not included.",
        ),
        sources=(SHEAR_DISTRIBUTION,),
        related=("mechanical/G-9101", "mechanical/G-9103"),
        formula=_formula,
    )
)
