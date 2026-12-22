"""mechanical/M-1415 — film parameter and lubrication regime of a rolling or sliding contact."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._contact import APPLICATIONS, FULLY_FLOODED, positive, rp1105

CALC_ID = "mechanical/M-1415"

BACKGROUND = Source(
    title="Hamrock, B. J.; Dowson, D.: Lubrication Background (NASA TM-81692)",
    publisher="NASA, 1981",
    license_status="public_domain",
    section="4.2, lubrication regimes",
    url="https://ntrs.nasa.gov/api/citations/19830011888/downloads/19830011888.pdf",
    note="Boundary lubrication below 1, mixed lubrication normally between 1 and 4, elastohydrodynamic lubrication from "
    "3 to 10, hydrodynamic lubrication above 10.",
)
# exponent of the viscosity in the smallest film: equations 8.26 and 8.23
VISCOSITY_EXPONENT = {"line": 0.70, "point": 0.68}


def _formula(v, ctx):
    roughness = math.hypot(v["roughness_1"], v["roughness_2"])
    if roughness <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: both surfaces are perfectly smooth.",
            hint="Give the RMS roughness Rq of at least one surface.",
        )
    ratio = v["min_film_thickness"] / roughness
    wanted = v["required_film_parameter"]
    if ratio < 1.0:
        ctx.warn(
            "boundary_lubrication",
            f"The film parameter is {ratio:.3g}, below 1: the surfaces touch and additives have to protect them.",
        )
    elif ratio < 3.0:
        ctx.warn(
            "mixed_lubrication",
            f"The film parameter is {ratio:.3g}, between 1 and 3: the roughness peaks touch now and then.",
        )
    return {
        "film_parameter": ratio,
        "combined_roughness": roughness,
        "required_film_thickness": wanted * roughness,
        "viscosity_factor": (wanted / ratio) ** (1.0 / VISCOSITY_EXPONENT[v["contact_shape"]]),
        "allowed_roughness": v["min_film_thickness"] / wanted,
    }


def _rough(body: int) -> Param:
    return Param(
        f"roughness_{body}",
        f"RMS roughness Rq of surface {body}, after running in. Rq is larger than Ra.",
        unit="um",
        symbol=f"Rq_{body}",
        hard_min=0.0,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Film parameter λ and lubrication regime",
        version="1.0.0",
        summary=(
            "Ratio of the smallest oil film to the combined roughness of two surfaces, the lubrication regime this "
            "means, and the film, the viscosity or the roughness needed for a wanted ratio."
        ),
        keywords=(
            "film parameter",
            "lambda ratio",
            "specific film thickness",
            "lubrication regime",
            "mixed lubrication",
            "boundary lubrication",
            "surface roughness",
            "required viscosity",
            "膜厚比",
            "润滑状态",
            "混合润滑",
            "边界润滑",
            "油膜参数",
            "综合粗糙度",
        ),
        inputs=(
            positive(
                "min_film_thickness",
                "Smallest film thickness, from mechanical/M-1413 or mechanical/M-1414.",
                "um",
                "h_min",
            ),
            _rough(1),
            _rough(2),
            Param(
                "required_film_parameter",
                "Film parameter wanted.",
                symbol="λ_req",
                default=3.0,
                default_reason="start of full elastohydrodynamic lubrication in the NASA reports",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "contact_shape",
                "Decides how the film grows with the viscosity. point: balls and crowned rollers (exponent 0.68). "
                "line: gears and cylindrical rollers (exponent 0.70).",
                kind="choice",
                choices=("point", "line"),
                default="point",
                default_reason="nearly the same result for both",
            ),
        ),
        outputs=(
            Output("film_parameter", "Film thickness over combined roughness.", "1", "λ"),
            Output("combined_roughness", "Combined RMS roughness of the two surfaces.", "um", "σ"),
            Output("required_film_thickness", "Film thickness for the wanted film parameter.", "um", "h_req"),
            Output("viscosity_factor", "Factor on the viscosity that gives the wanted film.", "1", "f_η"),
            Output("allowed_roughness", "Combined roughness this film allows.", "um", "σ_lim"),
        ),
        formulas=(
            "σ = √(Rq_1² + Rq_2²)",
            "λ = h_min/σ",
            "h_req = λ_req·σ",
            "f_η = (λ_req/λ)^(1/n), n = 0.68 (point) or 0.70 (line)",
            "σ_lim = h_min/λ_req",
        ),
        assumptions=(
            "The peaks of both surfaces are spread at random, so that their mean squares add.",
            "The viscosity factor leaves speed, load and pressure-viscosity coefficient unchanged.",
        ),
        limitations=(
            "The limits between the regimes are not sharp; the reports give 1 to 4 for mixed and 3 to 10 for "
            "elastohydrodynamic lubrication.",
            "The effect on the life of a bearing or gear needs the rules of its standard.",
            "A thicker oil also runs warmer, which takes back part of the gain.",
        ),
        sources=(
            rp1105("12.5, equation 77", "Defines the ratio with the combined surface finish of both parts."),
            BACKGROUND,
            FULLY_FLOODED,
            APPLICATIONS,
        ),
        related=("mechanical/M-1413", "mechanical/M-1414"),
        formula=_formula,
    )
)
