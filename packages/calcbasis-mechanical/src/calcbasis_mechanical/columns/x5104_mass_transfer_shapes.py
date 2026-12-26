"""mechanical/X-5104 — mass transfer at plates, cylinders and in wetted tubes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import positive, scope_error

CALC_ID = "mechanical/X-5104"


NPTEL = Source(
    title="Mass Transfer Operation 1, module 3, lecture 4",
    publisher="NPTEL, Indian Institute of Technology Guwahati",
    license_status="method_cited",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103035/module3/lec4.pdf",
    note="Equations 3.43 and 3.44 for tubes and Table 3.2 for cylinder and plate, with their ranges.",
)
NPTEL_PLATE = Source(
    title="Mass Transfer Operation 1, module 3, lecture 3",
    publisher="NPTEL, Indian Institute of Technology Guwahati",
    license_status="method_cited",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103035/module3/lec3.pdf",
    note="Equations 3.40 and 3.41 for flat plates.",
)
# Lowest and highest Reynolds number, highest Schmidt number, factor, exponents of Re and Sc
LAWS = {
    "plate": ((0.0, 3e5, 2500.0, 0.664, 0.5, 1.0 / 3.0), (3e5, math.inf, 2500.0, 0.036, 0.8, 1.0 / 3.0)),
    "cylinder": ((400.0, 25000.0, 2.6, 0.281, 0.6, 0.44),),
    "tube": ((2000.0, 3500.0, 2.5, 0.023, 0.83, 0.44), (4000.0, 70000.0, 3000.0, 0.023, 0.83, 1.0 / 3.0)),
}


def _formula(v, ctx):
    size, spread = v["size"] / 1000.0, v["diffusivity"] / 1e4
    reynolds = v["velocity"] * size * v["density"] / (v["viscosity"] / 1000.0)
    schmidt = v["viscosity"] / 1000.0 / (v["density"] * spread)
    laws = [law for law in LAWS[v["shape"]] if law[0] <= reynolds <= law[1]]
    if not laws:
        raise scope_error(
            CALC_ID,
            f"no equation for this shape at Re = {reynolds:.4g}.",
            "Ranges: cylinder 400 to 25000, tube 2000 to 3500 and 4000 to 70000.",
        )
    _, _, top, factor, a, b = laws[-1]
    if not 0.6 <= schmidt <= top:
        raise scope_error(
            CALC_ID,
            f"the equation holds for Schmidt numbers of 0.6 to {top:g}, here Sc = {schmidt:.4g}.",
            "Check the viscosity and the diffusivity.",
        )
    sherwood = factor * reynolds**a * schmidt**b
    speed = sherwood * spread / size
    out = {"coefficient": speed, "sherwood": sherwood, "reynolds": reynolds, "schmidt": schmidt}
    if v["concentration_difference"] is not None:
        out["flux"] = speed * v["concentration_difference"]
        if v["area"] is not None:
            out["rate"] = 3.6 * out["flux"] * v["area"]
    if v["shape"] == "plate" and 1e5 < reynolds < 1e6:
        ctx.warn(
            "transition",
            "Between Re = 10⁵ and 10⁶ the flow along the plate can be laminar or turbulent; the value is uncertain.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mass transfer coefficient at a flat plate, across a cylinder and in a wetted-wall tube",
        version="1.0.0",
        summary=(
            "Mass transfer coefficient between a surface and a gas or liquid that flows along a plate, across a "
            "cylinder or through a tube, from the Sherwood number, with the flux for a given difference in "
            "concentration."
        ),
        keywords=(
            "mass transfer coefficient correlation",
            "Sherwood number flat plate",
            "wetted wall column",
            "Linton Sherwood correlation",
            "Gilliland Sherwood correlation",
            "mass transfer cylinder cross flow",
            "传质系数 关联式",
            "舍伍德数",
            "湿壁塔 传质",
            "平板 传质系数",
            "圆柱 传质",
        ),
        inputs=(
            Param(
                "shape",
                "Surface: plate (flow along it), cylinder (flow across it) or tube (flow inside, wetted wall or dissolving wall).",
                kind="choice",
                choices=("plate", "cylinder", "tube"),
            ),
            positive("velocity", "Velocity of the fluid: free stream, or mean velocity in the tube.", "m/s", "u"),
            positive(
                "size",
                "Length of the plate in the direction of flow, diameter of the cylinder, or inside diameter of the tube.",
                "mm",
                "l",
            ),
            positive("density", "Density of the fluid.", "kg/m**3", "ρ"),
            positive("viscosity", "Dynamic viscosity of the fluid.", "mPa*s", "μ"),
            positive("diffusivity", "Diffusivity of the substance in the fluid.", "cm**2/s", "D_AB"),
            positive(
                "concentration_difference",
                "Concentration at the surface less that in the fluid.",
                "mol/m**3",
                "Δc",
                required=False,
            ),
            positive("area", "Area of the surface.", "m**2", "A", required=False),
        ),
        outputs=(
            Output("coefficient", "Mass transfer coefficient, mean over the surface.", "m/s", "k_c"),
            Output("sherwood", "Sherwood number.", "1", "Sh"),
            Output("reynolds", "Reynolds number.", "1", "Re"),
            Output("schmidt", "Schmidt number.", "1", "Sc"),
            Output("flux", "Flux from the surface.", "mol/(m**2*s)", "N_A"),
            Output("rate", "Substance transferred.", "kmol/h", "n_A"),
        ),
        formulas=(
            "Re = u·l·ρ/μ, Sc = μ/(ρ·D_AB)",
            (
                "plate: Sh = 0.664·Re^(1/2)·Sc^(1/3) below Re = 3·10⁵, Sh = 0.036·Re^(4/5)·Sc^(1/3) above, 0.6 < Sc < "
                "2500"
            ),
            "cylinder: Sh = 0.281·Re^0.6·Sc^0.44, 400 < Re < 25000, 0.6 < Sc < 2.6",
            "tube: Sh = 0.023·Re^0.83·Sc^0.44 for 2000 < Re < 3500, 0.6 < Sc < 2.5",
            "tube: Sh = 0.023·Re^0.83·Sc^(1/3) for 4000 < Re < 70000, 0.6 < Sc < 3000",
            "k_c = Sh·D_AB/l, N_A = k_c·Δc, n_A = N_A·A",
        ),
        assumptions=(
            (
                "Properties at the mean state of the fluid; small transfer rates, so that the transfer does not "
                "disturb the flow."
            ),
            "For the tube: long against its diameter, velocity against the wall.",
        ),
        limitations=(
            "Ripples on a liquid film raise the transfer above these values.",
            "For spheres and packed beds the printed source disagrees with others; they are left out here.",
            "At high concentrations correct for the drift with the logarithmic mean of the inert gas.",
        ),
        sources=(
            NPTEL,
            NPTEL_PLATE,
        ),
        related=(
            "mechanical/X-1301",
            "mechanical/X-5101",
            "mechanical/X-4101",
            "mechanical/X-5304",
        ),
        formula=_formula,
    )
)
