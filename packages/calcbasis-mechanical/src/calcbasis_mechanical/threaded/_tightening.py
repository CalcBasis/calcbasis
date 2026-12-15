"""Shared sources for the tightening reference data (mechanical/B-200 to B-202)."""

from __future__ import annotations

from calcbasis import Source

VDI_2230_TIGHTENING = Source(
    title="VDI 2230 Part 1, Systematic calculation of highly stressed bolted joints: guide values for the "
    "tightening factor, friction coefficient classes and assembly preloads and tightening torques",
    publisher="VDI",
    year=2015,
    license_status="method_cited",
    note="Ranges entered as data in our own words; no text or complete table is reproduced. Tightening factors "
    "were compared with two public fastener-supplier summaries of the guideline (Bossard technical information "
    "F.051, 2015 edition, and Würth DINO technical chapter 6, which follows an earlier edition). Friction "
    "classes were compared with the Würth chapter and the amesweb friction table. Not compared with the "
    "guideline itself.",
)
BOSSARD_TIGHTENING = Source(
    title="Bossard technical information: tightening methods and tightening factor; preload and tightening "
    "torques for metric coarse threads (tables based on VDI 2230:2015, 90 % yield utilisation, ISO 273 medium "
    "clearance holes)",
    publisher="Bossard",
    license_status="method_cited",
    url="https://www.bossard.com/en/assembly-technology-expert/technical-information-and-tools/technical-resources/preload-and-tightening-torques/",
    note="Used to check the values; individual published values are quoted only in the validation cases.",
)
WUERTH_DINO = Source(
    title="Würth Industrie Service, DINO technical part, chapter 6 (tightening factors and friction classes)",
    publisher="Würth",
    license_status="method_cited",
    url="https://prueflabor.wuerth-industrie.com/web/media/en/pictures/wuerthindustrie/technikportal/dinokapitel/Kapitel_06_DINO_techn_Teil.pdf",
)
