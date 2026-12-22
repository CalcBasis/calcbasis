"""Shared source and wind pressure rules of GB 51006-2014 (loads on petrochemical structures)."""

from calcbasis import Source

CONDITIONS = ("operation", "maintenance", "hydrotest", "crane")


def gb51006(section: str, note: str) -> Source:
    return Source(
        title="GB 51006-2014, Load code for the design of buildings and special structures in petrochemical industry",
        publisher="Ministry of Housing and Urban-Rural Development of the PRC",
        license_status="method_cited",
        section=section,
        note=note + " Read from the text and formula images of a public full-text copy with commentary (yuanlin8.com).",
    )


def gb50135(section: str, note: str) -> Source:
    return Source(
        title="GB 50135-2019, Standard for design of high-rising structures",
        publisher="Ministry of Housing and Urban-Rural Development of the PRC",
        license_status="method_cited",
        section=section,
        note=note + " Read from the text and table images of a public full-text copy with commentary (yuanlin8.com).",
    )


def design_pressure(v, ctx):
    """Basic wind pressure of the load condition, 7.4.1 (kN/m²)."""
    condition = v["condition"]
    if condition == "hydrotest":
        ctx.warn("reduced_pressure", "The water test uses a basic wind pressure of 0.15 kN/m² (GB 51006 7.4.1).")
        return 0.15
    if condition == "crane":
        ctx.warn("reduced_pressure", "Combinations with an outdoor crane use 0.30 kN/m² (GB 51006 7.4.1).")
        return 0.30
    if v["basic_wind_pressure"] < 0.35:
        ctx.warn("minimum_pressure", "The basic wind pressure is raised to 0.35 kN/m² (GB 51006 7.4.1).")
    return max(v["basic_wind_pressure"], 0.35)
