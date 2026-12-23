"""mechanical/A-9006 — moment with support force or shear in aluminium roof panels (GB 50429-2007)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._gb50429 import GB_NOTE, bad, gb50429, load, need, passes, positive

CALC_ID = "mechanical/A-9006"


def _formula(v, ctx):
    bend = v["moment"] / v["moment_resistance"]
    out, uses = {"moment_ratio": bend}, [bend]
    if v["reaction"] is None and v["shear"] is None:
        raise bad("Neither a support force nor a shear force is given.", "Enter reaction, shear, or both.")
    if v["reaction"] is not None:
        press = v["reaction"] / need(v, "reaction_resistance", "The support force", "Work it out with A-9004.")
        out |= {"reaction_ratio": press, "moment_reaction": 0.94 * bend**2 + press**2}
        uses += [press, sqrt(out["moment_reaction"])]
    if v["shear"] is not None:
        cut = v["shear"] / need(v, "shear_resistance", "The shear force", "Work it out with A-9003.")
        out |= {"shear_ratio": cut, "moment_shear": bend**2 + cut**2}
        uses.append(sqrt(out["moment_shear"]))
    passes(ctx, max(uses), "The panel")
    return {"utilization": max(uses), **out}


register(
    Calculation(
        id=CALC_ID,
        name="Moment with support force or shear in aluminium panels (GB 50429)",
        version="1.0.0",
        summary=(
            "Combined check of an aluminium roof or wall panel at an inner support by GB 50429-2007: moment with "
            "support force, and moment with shear."
        ),
        keywords=(
            "aluminium panel bending and web crushing",
            "aluminum roof sheet interaction inner support",
            "moment shear interaction aluminium panel",
            "铝合金面板 弯矩 支座反力 组合",
            "铝合金面板 弯剪 组合作用",
        ),
        inputs=(
            load("moment", "Moment at the section, for one pitch or for the whole width.", "kN*m", "M"),
            positive("moment_resistance", "Bending resistance for the same width (A-9002).", "kN*m", "M_u"),
            load("reaction", "Support force at the same place, same width.", "kN", "R", required=False),
            positive("reaction_resistance", "Resistance of all webs to it (A-9004).", "kN", "R_R", required=False),
            load("shear", "Shear force at the same place, same width.", "kN", "V", required=False),
            positive("shear_resistance", "Shear resistance of all webs (A-9003).", "kN", "V_R", required=False),
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("moment_reaction", "Moment and support force together, limit 1.", "1", "K_MR"),
            Output("moment_shear", "Moment and shear together, limit 1.", "1", "K_MV"),
            Output("moment_ratio", "Moment over its resistance.", "1", "r_M", intermediate=True),
            Output("reaction_ratio", "Support force over its resistance.", "1", "r_R", intermediate=True),
            Output("shear_ratio", "Shear over its resistance.", "1", "r_V", intermediate=True),
        ),
        formulas=(
            "r_M = M/M_u, r_R = R/R_R, r_V = V/V_R",
            "K_MR = 0.94·r_M² + r_R² ≤ 1, r_M ≤ 1, r_R ≤ 1",
            "K_MV = r_M² + r_V² ≤ 1",
            "U = max(r_M, r_R, √(K_MR), √(K_MV))",
        ),
        assumptions=("U is the factor on all forces together: at U = 1 the limit is just reached.",),
        limitations=(GB_NOTE, "Moment, support force and shear must belong to the same load case and the same width."),
        sources=(gb50429("11.4.1 and 11.4.2, with commentary", "Combined checks of panels."),),
        related=("mechanical/A-9002", "mechanical/A-9003", "mechanical/A-9004"),
        formula=_formula,
    )
)
