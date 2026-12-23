"""Sources shared by the calculations after the FHWA Steel Bridge Design Handbook."""

from __future__ import annotations

from calcbasis import Source

_VOLUMES = {
    "behavior": (42892, "FHWA-HIF-16-002 Vol. 4, Steel Bridge Design Handbook: Structural Behavior of Steel (2015)"),
    "i_girder": (
        42904,
        "FHWA-HIF-16-002 Vol. 20, Steel Bridge Design Handbook, Design Example 1: Three-Span Straight I-Girder Bridge (2015)",
    ),
    "two_span": (
        42891,
        "FHWA-HIF-16-002 Vol. 21, Steel Bridge Design Handbook, Design Example 2A: Two-Span Straight I-Girder Bridge (2015)",
    ),
    "wide_flange": (
        49761,
        "FHWA-IF-12-052 Vol. 22, Steel Bridge Design Handbook, Design Example 2B: Two-Span Wide-Flange Beam Bridge (2012)",
    ),
    "load_rating": (
        42900,
        "FHWA-HIF-16-002 Vol. 18, Steel Bridge Design Handbook: Load Rating of Steel Bridges (2015)",
    ),
    "fatigue": (42898, "FHWA-HIF-16-002 Vol. 12, Steel Bridge Design Handbook: Design for Fatigue (2015)"),
    "superstructures": (
        43721,
        "FHWA-NHI-15-047, Load and Resistance Factor Design (LRFD) for Highway Bridge Superstructures, Reference Manual (2015)",
    ),
    "orthotropic": (
        41395,
        "FHWA-IF-12-027, Manual for Design, Construction, and Maintenance of Orthotropic Steel Deck Bridges (2012)",
    ),
    "gusset_rating": (
        49981,
        "FHWA-IF-09-014, Load Rating Guidance and Examples for Bolted and Riveted Gusset Plates in Truss Bridges (2009)",
    ),
    "bracing": (49752, "FHWA-IF-12-052 Vol. 13, Steel Bridge Design Handbook: Bracing System Design (2012)"),
    "splice": (49753, "FHWA-IF-12-052 Vol. 14, Steel Bridge Design Handbook: Splice Design (2012)"),
    "straight_tub": (
        42899,
        "FHWA-HIF-16-002 Vol. 24, Steel Bridge Design Handbook, Design Example 4: Straight Tub Girder Bridge (2015)",
    ),
    "analysis": (49747, "FHWA-IF-12-052 Vol. 8, Steel Bridge Design Handbook: Structural Analysis (2012)"),
    "curved_i": (
        42903,
        "FHWA-HIF-16-002 Vol. 23, Steel Bridge Design Handbook, Design Example 3: Curved I-Girder Bridge (2015)",
    ),
    "fatigue_fracture": (
        42864,
        "FHWA-NHI-16-016, Design and Evaluation of Steel Bridges for Fatigue and Fracture, Reference Manual (2016)",
    ),
    "heat_straightening": (
        42045,
        "FHWA-IF-99-004, Heat-Straightening Repairs of Damaged Steel Bridges, Technical Guide and Manual of Practice (1998)",
    ),
    "suspension_cables": (
        42928,
        "FHWA-IF-11-045, Primer for the Inspection and Strength Evaluation of Suspension Bridge Cables (2012)",
    ),
    "bridge_seismic": (
        41377,
        "FHWA-NHI-15-004, LRFD Seismic Analysis and Design of Bridges, Reference Manual (2014)",
    ),
    "seismic_retrofit": (
        833,
        "FHWA-HRT-06-032, Seismic Retrofitting Manual for Highway Structures: Part 1, Bridges (2006)",
    ),
    "culverts": (50527, "FHWA-IP-83-6, Structural Design Manual for Improved Inlets and Culverts (1983)"),
    "extending_life": (
        30241,
        "FHWA-RD-78-133, Extending the Service Life of Existing Bridges by Increasing Their Load Carrying Capacity (1978)",
    ),
    "tunnels": (
        50019,
        "FHWA-NHI-10-034, Technical Manual for Design and Construction of Road Tunnels: Civil Elements (2009)",
    ),
    "driven_piles": (
        39220,
        "FHWA-NHI-16-009, Design and Construction of Driven Pile Foundations, Volume I (GEC 012, 2016)",
    ),
    "pile_examples": (
        39219,
        "FHWA-NHI-16-064, Design and Construction of Driven Pile Foundations: Comprehensive Design Examples (GEC 012, 2016)",
    ),
    "fatigue_repair": (
        38780,
        "FHWA-IF-13-020, Manual for Repair and Retrofit of Fatigue Cracks in Steel Bridges (2013)",
    ),
    "temporary_works": (68121, "FHWA-RD-93-032, Guide Design Specification for Bridge Temporary Works (1993)"),
    "curved_tub": (
        42896,
        "FHWA-HIF-16-002 Vol. 25, Steel Bridge Design Handbook, Design Example 5: Curved Tub Girder Bridge (2015)",
    ),
}


def fhwa(volume: str, section: str, note: str = "") -> Source:
    number, title = _VOLUMES[volume]
    return Source(
        title=title,
        publisher="US Federal Highway Administration",
        url=f"https://rosap.ntl.bts.gov/view/dot/{number}",
        license_status="public_domain",
        section=section,
        note=("Read on 2026-12-23 from the copy in the US national transportation library. " + note).strip(),
    )


def txdot_connectors(section: str, note: str = "") -> Source:
    """Texas report on strengthening girders with post-installed connectors: not a federal work, so only the method is cited."""
    return Source(
        title="FHWA/TX-16/5-6719-01-1, Strengthening a Continuous Steel Girder Bridge in Lakeport, Texas with Post-Installed Shear Connectors: Phase 1 (2017)",
        publisher="Center for Transportation Research, The University of Texas at Austin",
        url="https://rosap.ntl.bts.gov/view/dot/31994",
        license_status="method_cited",
        section=section,
        note=("Read on 2026-12-23 from the copy in the US national transportation library. " + note).strip(),
    )


# State and university reports: not federal works, so only the method is cited
_STATE_REPORTS = {
    "signal_fatigue": (
        34659,
        "MD-17-SHA/UM/4-20, Fatigue Resistant Design Criteria for MD SHA Cantilevered Mast Arm Signal Structures (2017)",
        "Maryland State Highway Administration and University of Maryland",
    ),
    "sign_lrfd": (
        53580,
        "MD-20-SHA/UM/5-01, The Calibration of the AASHTO ASD and LRFD for Maryland Sign and High Mast Lighting Structure Design (2020)",
        "Maryland Department of Transportation and University of Maryland",
    ),
    "vms_fatigue": (
        25439,
        "UTCA Report 09203, Design of Overhead VMS Structures for Fatigue Loads (2011)",
        "University of Alabama at Birmingham",
    ),
    "anchor_rods": (
        53952,
        "MN 2020-14, Implementation of New Guidelines for Tightening Large Anchor Rods of Support Structures for Signs and Luminaires (2020)",
        "Minnesota Department of Transportation and Iowa State University",
    ),
}


def state_report(report: str, section: str, note: str = "") -> Source:
    number, title, publisher = _STATE_REPORTS[report]
    return Source(
        title=title,
        publisher=publisher,
        url=f"https://rosap.ntl.bts.gov/view/dot/{number}",
        license_status="method_cited",
        section=section,
        note=("Read on 2026-12-23 from the copy in the US national transportation library. " + note).strip(),
    )
