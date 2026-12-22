"""Shared sources and response curve of GB 50191-2012 and GB 50260-2013."""

from calcbasis import Param, Source

from .l8005_gb_seismic_coefficient_curve import seismic_coefficient


def gb50191(section: str, note: str) -> Source:
    return Source(
        title="GB 50191-2012, Code for seismic design of special structures",
        publisher="Ministry of Housing and Urban-Rural Development of the PRC",
        license_status="method_cited",
        section=section,
        note=note + " Read from the text and formula images of a public full-text copy (yuanlin8.com).",
    )


CURVE = gb50191(
    "5.1.5, 5.1.6, Eqs. 5.1.6-1 to 5.1.6-3, Figure 5.1.6",
    "Curve from 0.45 αmax at T = 0 over the plateau η2 αmax to the falling branches, valid to 7 s, with α not below 0.12 αmax.",
)


def curve_value(period, tg, amax, zeta, ctx):
    """Seismic influence coefficient of 5.1.6 with the least value of 5.1.5."""
    alpha, _ = seismic_coefficient(period, tg, amax, zeta)
    if alpha < 0.12 * amax:
        ctx.warn("minimum_coefficient", "The seismic influence coefficient is raised to 0.12 α_max (GB 50191 5.1.5).")
        alpha = 0.12 * amax
    return alpha


ALPHA_MAX = Param(
    "alpha_max",
    "Maximum seismic influence coefficient for the design earthquake, usually the frequent one (mechanical/L-8003).",
    symbol="α_max",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=2.0,
)
