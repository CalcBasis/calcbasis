"""Editions of standards that have been replaced, and the notice a calculation gets for citing one.

The calculations cite the edition that was read. When a newer edition exists, or the standard was
withdrawn, the calculation is marked wherever it is shown: in search results, in
describe_calculation, in every result and on the website. The mark is derived from the sources a
calculation cites, so nothing has to be added to the calculation itself: adding one line to
``EDITIONS`` marks every calculation that cites that edition, also those that are written later.

Rules for an entry:

- Look the status up; never write it from memory. ``checked`` is the date and ``url`` the page.
- An edition that is not listed is not thereby current. It only means that nobody has recorded a newer one.
- ``superseded``: replaced, or withdrawn without a replacement (``current`` is None). For reference only.
  A calculation that also cites another standard (a choice between codes) is ``partly_superseded``.
- ``transition``: a newer edition exists, but this one is still in force until a stated date.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from functools import lru_cache
from typing import TYPE_CHECKING, Any, Literal

if TYPE_CHECKING:
    from .model import Source

Status = Literal["superseded", "transition"]


@dataclass(frozen=True)
class Edition:
    cited: str  # the old edition, as shown to people
    pattern: str  # regular expression that finds it in a citation
    current: str | None  # what replaced it; None when it was withdrawn without a replacement
    url: str  # where the status was read
    checked: str  # ISO date
    status: Status = "superseded"
    note: str | None = None


def _iso(checked: str, rows: dict[str, str | None]) -> tuple[Edition, ...]:
    """ISO's open data (iso_deliverables_metadata): stage 95.99 (withdrawn) and the replacedBy links."""
    return tuple(
        Edition(
            cited=old,
            pattern=re.escape(old) + r"(?!\d)",
            current=new,
            url="https://www.iso.org/open-data.html",
            checked=checked,
        )
        for old, new in rows.items()
    )


EDITIONS: tuple[Edition, ...] = (
    # International Institute of Welding
    Edition(
        "IIW-1823-07 (2008)",
        r"IIW-1823-07\b",
        "IIW fatigue recommendations, third edition 2024",
        "https://link.springer.com/book/9783031576669",
        "2026-12-24",
    ),
    Edition(
        "IIW-2259-15 (2016)",
        r"IIW-2259-15\b",
        "IIW fatigue recommendations, third edition 2024",
        "https://link.springer.com/book/9783031576669",
        "2026-12-24",
    ),
    # United States military specifications
    Edition(
        "MIL-H-6875H (1989)",
        r"MIL-H-6875H\b",
        "SAE AMS-H-6875",
        "https://everyspec.com/MIL-SPECS/MIL-SPECS-MIL-H/MIL-H-6875H_NOTICE-1_21378/",
        "2026-12-26",
        note="The notice of 2 February 1999 cancels the specification.",
    ),
    Edition(
        "MIL-H-6088G (1991)",
        r"MIL-H-6088G\b",
        "SAE AMS-H-6088",
        "https://everyspec.com/MIL-SPECS/MIL-SPECS-MIL-H/MIL-H-6088_NOTICE-1_17474/",
        "2026-12-26",
        note="The notice of 26 September 1997 cancels the specification.",
    ),
    Edition(
        "MIL-STD-105E (1989)",
        r"MIL-STD-105E\b",
        "ANSI/ASQ Z1.4-2003 (R2018)",
        "https://everyspec.com/MIL-STD/MIL-STD-0100-0299/MIL-STD-105E_NOTICE-3_11673/",
        "2026-12-26",
        note="The notice of 6 February 2008 cancels the standard. ISO 2859-1 and GB/T 2828.1 cover the same plans.",
    ),
    # Australia
    Edition(
        "EN 13000:2004",
        r"EN 13000:2004\b",
        "EN 13000:2010+A1:2014",
        "https://www.dinmedia.de/en/standard/din-en-13000/205848019",
        "2026-12-24",
    ),
    Edition(
        "EN 14439:2006",
        r"EN 14439:2006\b",
        "EN 14439:2025",
        "https://standards.iteh.ai/catalog/standards/cen/48c3d834-f7c9-4b16-931a-29d04e40306a/en-14439-2025",
        "2026-12-24",
    ),
    Edition(
        "SAE J1063 NOV93",
        r"SAE J1063 NOV93\b",
        "SAE J1063_202603",
        "https://saemobilus.sae.org/standards/j1063_201306-cantilevered-boom-crane-structures-method-test",
        "2026-12-24",
    ),
    *_iso("2026-12-24", {"ISO 8686-1:1989": "ISO 8686-1:2012"}),
    *_iso(
        "2026-12-26",
        {year: "ISO 7730:2025" for year in ("ISO 7730:1984", "ISO 7730:1994", "ISO 7730:2005")},
    ),
    Edition(
        "AS 1170.4-2007",
        r"AS 1170\.4-2007\b",
        "AS 1170.4:2024",
        "https://store.standards.org.au/product/as-1170-4-2024",
        "2026-12-23",
    ),
    Edition(
        "FEMA P-646, second edition (2012)",
        r"\bFEMA P-646\b.*Second Edition",
        "FEMA P-646, third edition (2019)",
        "https://bookstore.gpo.gov/products/guidelines-design-structures-vertical-evacuation-tsunamis-third-edition",
        "2026-12-26",
        note="ASCE 7 has a tsunami chapter of its own.",
    ),
    Edition(
        "ANSI/TIA-222-G (2005)",
        r"\bTIA-222-G\b",
        "ANSI/TIA-222-I (2023)",
        "https://standards.globalspec.com/std/14631370/tia-222-i",
        "2026-12-26",
    ),
    Edition(
        "AS/NZS 1170.2:2011",
        r"\bAS/NZS 1170\.2:2011\b",
        "AS/NZS 1170.2:2021 with amendments 1 (2023) and 2 (2024)",
        "https://store.standards.org.au/product/as-nzs-1170-2-2021",
        "2026-12-26",
    ),
    Edition(
        "UBC 1997",
        r"\b(?:1997 Uniform Building Code|Uniform Building Code 1997)\b",
        "the International Building Code (IBC)",
        "https://en.wikipedia.org/wiki/Uniform_Building_Code",
        "2026-12-26",
        note="The 1997 edition was the last one.",
    ),
    Edition(
        "RUS Bulletin 1724E-200 (2009)",
        r"\bBulletin 1724E-200\b.*2009",
        "the current edition of the bulletin",
        "https://www.rd.usda.gov/files/UEP_Bulletin_1724E-200.pdf",
        "2026-12-26",
        note="The loading districts here are those of the 2007 National Electrical Safety Code.",
    ),
    Edition(
        "ISO 12494:2001",
        r"\bISO 12494 \(2001\)",
        "ISO 12494:2017",
        "https://cdn.standards.iteh.ai/samples/72443/2fb2033c3f844304b66281607516ec58/ISO-12494-2017.pdf",
        "2026-12-26",
    ),
    Edition(
        "NEHRP Provisions 2015",
        r"\bNEHRP Recommended Seismic Provisions\b.*\b2015 edition\b",
        "NEHRP Provisions 2020 (FEMA P-2082-1)",
        "https://nibs.org/wp-content/uploads/2025/04/fema_2020-nehrp-provisions_part-1-and-part-2.pdf",
        "2026-12-26",
    ),
    # United States
    Edition(
        "ANSI/AGMA 6014-A06",
        r"AGMA 6014-A06\b",
        "ANSI/AGMA 6014-B15",
        "https://webstore.ansi.org/preview-pages/AGMA/preview_ANSI+AGMA+6014-B15.pdf",
        "2026-12-24",
        note="The 2015 edition was reaffirmed in 2025.",
    ),
    Edition(
        "ASCE 7-02",
        r"ASCE 7-02\b",
        "ASCE/SEI 7-22",
        "https://webstore.ansi.org/standards/asce/ascesei2022",
        "2026-12-23",
    ),
    Edition(
        "ASCE/SEI 7-10",
        r"ASCE(?:/SEI)? 7-10\b",
        "ASCE/SEI 7-22",
        "https://webstore.ansi.org/standards/asce/ascesei2022",
        "2026-12-23",
    ),
    Edition(
        "ASCE/SEI 7-16",
        r"ASCE(?:/SEI)? 7-16\b",
        "ASCE/SEI 7-22",
        "https://blog.ansi.org/ansi/asce-sei-7-2022-design-loads-buildings-structures/",
        "2026-12-23",
    ),
    Edition("ANSI/AISC 360-16", r"AISC 360-16\b", "ANSI/AISC 360-22", "https://www.aisc.org/standards", "2026-12-23"),
    Edition(
        "ANSI/AISC 341-05 / 341-10 / 341-16",
        r"^(?:ANSI/)?AISC 341-(?:05|10|16)\b",  # not a paper that quotes one of several editions (G-8501)
        "ANSI/AISC 341-22",
        "https://www.aisc.org/standards",
        "2026-12-23",
    ),
    Edition(
        "Specifications for Aluminum Structures, 1967",
        r"Specifications for Aluminum Structures ?(?:\([^)]*\))?, first edition, 1967\b",
        "Aluminum Design Manual, Part I: Specification for Aluminum Structures, 2026",
        "https://webstore.ansi.org/standards/aa/aaadm2020",
        "2026-12-23",
    ),
    Edition(
        "Specifications for Aluminum Sheet Metal Work in Building Construction, second edition, 1971",
        r"Specifications for Aluminum Sheet Metal Work in Building Construction\b.*?\b1971\b",
        "Aluminum Sheet Metal Work in Building Construction (ASM 35), fourth edition, 2000",
        "https://regulations.justia.com/states/massachusetts/780-cmr/chapter-35",
        "2026-12-24",
    ),
    Edition(
        "Aluminum Design Manual 2020",
        r"Aluminum Design Manual 2020\b",
        "Aluminum Design Manual, Part I: Specification for Aluminum Structures, 2026",
        "https://webstore.ansi.org/standards/aa/aaadm2020",
        "2026-12-24",
    ),
    Edition(
        "Aluminum Design Manual 2015",
        r"Aluminum Design Manual 2015\b",
        "Aluminum Design Manual, Part I: Specification for Aluminum Structures, 2026",
        "https://webstore.ansi.org/standards/aa/aaadm2020",
        "2026-12-24",
    ),
    Edition(
        "Aluminum Design Manual 1994",
        r"Aluminum Design Manual 1994\b",
        "Aluminum Design Manual, Part I: Specification for Aluminum Structures, 2026",
        "https://webstore.ansi.org/standards/aa/aaadm2020",
        "2026-12-25",
    ),
    Edition(
        "Aluminum Standards and Data 1982",
        r"Aluminum Standards and Data 1982\b",
        "Aluminum Standards and Data 2024",
        "https://webstore.ansi.org/standards/aa/aaasd2024",
        "2026-12-24",
    ),
    Edition(
        "Shanghai aluminium fire standard, consultation draft 2021",
        r"long-span aluminium alloy structures, consultation draft 2021",
        "DG/TJ 08-2420-2023",
        "https://zjw.sh.gov.cn/cmsres/8d/8d81049c771a45fe9779481ace989cef/b80791aa8c389e36eb5f8dc5f0058ce6.pdf",
        "2026-12-24",
        note="The 2021 text is a draft for comments, not a standard in force. The final text was not available.",
    ),
    Edition(
        "DGJ 08-56-2012",
        r"DGJ 08-56-2012\b",
        "DG/TJ 08-56-2019",
        "https://ebook.chinabuilding.com.cn/zbooklib/book/detail/show?SiteID=1&bookID=134096",
        "2026-12-25",
    ),
    Edition("AISI S100-16", r"AISI S100-16\b", "ANSI/SDI AISI S100-24", "https://sdi.org/2025/03/05/", "2026-12-23"),
    Edition(
        "AISI S310-20",
        r"AISI S310-20\b",
        "ANSI/AISI S310-23",
        "https://sdi.org/codes-standards/former-aisi-standards/",
        "2026-12-23",
    ),
    Edition(
        "ASME B17c-1927",
        r"B17c-1927\b",
        None,
        "https://ntrs.nasa.gov/api/citations/19780018501/downloads/19780018501.pdf",
        "2026-12-23",
        note="NASA TM-78927 calls this shaft code obsolete and says that it was withdrawn in 1954.",
    ),
    Edition(
        "AWS D1.1:2000",
        r"AWS D1\.1:2000\b",
        "AWS D1.1/D1.1M:2025",
        "https://www.aws.org/about/news/d11-release/",
        "2026-12-23",
    ),
    Edition(
        "API Standard 650, 11th edition",
        r"API (?:Standard|Std) 650\b.*?\b11th edition",
        "API Standard 650, 14th edition (August 2025)",
        "https://www.mystandards.biz/standard/apistd-650-1.8.2025.html",
        "2026-12-23",
    ),
    Edition(
        "API Standard 653, 3rd edition",
        r"API (?:Standard|Std) 653\b.*?\b3rd edition",
        "API Standard 653, 5th edition (2014, with addenda to 2025)",
        "https://www.api.org/-/media/Files/Certification/ICP/ICP-Certification-Programs/653/2026%20files/"
        "March%202027_653_Publications%20Effectivity%20sheet_final.pdf",
        "2026-12-23",
    ),
    Edition(
        "API Standard 620, 10th edition",
        r"API (?:Standard|Std) 620\b.*?\b10th edition",
        "API Standard 620, 12th edition (2013, with addenda to 2025)",
        "https://store.accuristech.com/standards/api-std-620?product_id=1867208",
        "2026-12-23",
    ),
    Edition(
        "API 2350, 3rd edition",
        r"API (?:Recommended Practice|Standard) 2350\b.*?\b3rd edition",
        "API Standard 2350, 5th edition (2020)",
        "https://www.api.org/products-and-services/standards/important-standards-announcements/standard-2350",
        "2026-12-23",
    ),
    Edition(
        "API Standard 2000, 5th and 7th editions",
        r"API Standard 2000\b.*?\b[57]th edition",
        "API Standard 2000:2026",
        "https://shop.standards.ie/en-ie/standards/api-std-2000-2026-97050_saig_api_api_4036020/",
        "2026-12-23",
    ),
    Edition(
        "ACI 318-95",
        r"ACI 318-95\b",
        "ACI CODE-318-25",
        "https://www.concrete.org/aci318",
        "2026-12-23",
    ),
    Edition(
        "FHWA-IF-02-034 (GEC 5, 2002)",
        r"FHWA-IF-02-034\b",
        "FHWA-NHI-16-072 (GEC 5, Geotechnical Site Characterization)",
        "https://www.fhwa.dot.gov/engineering/geotech/library_listing.cfm",
        "2026-12-23",
    ),
    # China
    Edition(
        "GB 50018-2002",
        r"GB 50018-2002\b",
        "GB/T 50018-2025",
        "https://www.wuziren.cn/archeives/20715.html",
        "2026-12-23",
    ),
    Edition(
        "GB 50051-2013",
        r"GB 50051-2013\b",
        "GB/T 50051-2021",
        "https://www.codeofchina.com/standard/GBT50051-2021.html",
        "2026-12-23",
    ),
    Edition(
        "GB/T 150-2011",
        r"GB(?:/T)? 150(?:\.\d)?-2011\b",
        "GB/T 150-2024",
        "https://www.chinesestandard.net/PDF.aspx/GBT150.1-2024",
        "2026-12-23",
    ),
    Edition(
        "GB 50495-2009",
        r"GB 50495-2009\b",
        "GB 50495-2019",
        "https://www.chinesestandard.net/PDF.aspx/GB50495-2019",
        "2026-12-26",
    ),
    Edition(
        "GB 50072-2010",
        r"GB 50072-2010\b",
        "GB 50072-2021",
        "https://www.chinesestandard.net/PDF.aspx/GB50072-2021",
        "2026-12-26",
    ),
    Edition(
        "GB 50011-2010 (2016 edition)",
        r"GB(?:/T)? 50011-2010 \(2016",
        "GB/T 50011-2010 (2024 edition)",
        "https://www.codeofchina.com/standard/GBT50011-2010(2024).html",
        "2026-12-23",
    ),
    # India
    Edition(
        "IS 875 (Part 3):1987",
        r"IS 875 \(Part 3\):1987\b",
        "IS 875 (Part 3):2015",
        "https://infralens.in/code/IS-875-Part-3-2015",
        "2026-12-23",
    ),
    Edition(
        "IS 1893:1984",
        r"IS 1893:1984\b",
        "IS 1893 (Part 1):2016",
        "https://www.drishtiias.com/daily-updates/daily-news-analysis/rollback-of-seismic-code-of-2025",
        "2026-12-23",
        note="The 2016 edition has no rules for dams; its foreword lists that part as still to be written.",
    ),
    Edition(
        "IS 1893 (Part 1):2002",
        r"IS 1893 \(Part 1\):2002\b",
        "IS 1893 (Part 1):2016",
        "https://www.drishtiias.com/daily-updates/daily-news-analysis/rollback-of-seismic-code-of-2025",
        "2026-12-23",
        note="The 2025 edition was withdrawn again and the 2016 edition reinstated.",
    ),
    Edition(
        "IS 1893 (Part 4):2005",
        r"IS 1893 \(Part 4\):2005\b",
        "IS 1893 (Part 4):2024",
        "https://www.intertekinform.com/en-au/standards/is-1893-part-4-2024-190032_saig_bis_bis_3388960/",
        "2026-12-23",
    ),
    Edition(
        "IS 3665:1966",
        r"IS 3665:1966\b",
        "IS 3665:2024",
        "https://egazette.gov.in/WriteReadData/2024/258313.pdf",
        "2026-12-24",
        note="Replaced on 19 October 2024 and withdrawn on 19 April 2025. The draft of the new edition of February 2024 has the same "
        "formulas for the diameters; the published text was not read.",
    ),
    Edition(
        "IS 3177:1999",
        r"IS 3177:1999\b",
        "IS 3177:2020",
        "https://shop.standards.ie/en-ie/standards/is-3177-2020-171918_saig_bis_bis_2850429",
        "2026-12-23",
    ),
    Edition(
        "IS 1904:1986",
        r"IS 1904:1986\b",
        "IS 1904:2021",
        "https://shop.standards.ie/en-ie/standards/is-1904-2021-191440_saig_bis_bis_3068966/",
        "2026-12-23",
    ),
    Edition(
        "IS 2911 (Part III):1980",
        r"IS 2911 \(Part (?:III|3)\):1980\b",
        "IS 2911 (Part 3):2021",
        "https://shop.standards.ie/en-ie/standards/is-2911-part-3-2021-180967_saig_bis_bis_3095652",
        "2026-12-23",
    ),
    Edition(
        "IS 2911 (Part 4):1985",
        r"IS 2911 \(Part 4\):1985\b",
        "IS 2911 (Part 4):2013",
        "https://shop.standards.ie/en-ie/standards/bis-is-2911-4-2013-180969_saig_bis_bis_437184",
        "2026-12-23",
    ),
    Edition(
        "IS 3370 (Part 2):2009",
        r"IS 3370 \(Part 2\):2009\b",
        "IS 3370 (Part 2):2021",
        "https://shop.standards.ie/en-ie/standards/is-3370-part-2-2021-190707_saig_bis_bis_2947515",
        "2026-12-23",
    ),
    # Europe
    Edition(
        "DNV-OS-E401 (October 2008)",
        r"DNV-OS-E401\b.*\b2008\b",
        "DNV-OS-E401 (July 2022)",
        "https://standards.globalspec.com/std/14535479/dnv-os-e401",
        "2026-12-25",
    ),
    Edition(
        "DNV-RP-C203 (2016)",
        r"DNV(?:GL)?-RP-C203\b.*\b2016\b",
        "DNV-RP-C203 (2024-10, amended 2025-10)",
        "https://www.dnv.com/oilgas/download/dnv-rp-c203-fatigue-design-of-offshore-steel-structures/",
        "2026-12-23",
    ),
    Edition(
        "DNV Classification Notes No. 41.2 (May 2012)",
        r"DNV Classification Notes No\. ?41\.2\b",
        "DNV-CG-0036 (August 2021)",
        "https://standards.globalspec.com/std/13364847/dnvgl-cg-0036",
        "2026-12-23",
    ),
    Edition(
        "DIN 7190:2001-02",
        r"\bDIN 7190:2001\b",
        "DIN 7190-1:2017-02",
        "https://www.dinmedia.de/en/standard/din-7190/34924880",
        "2026-12-23",
    ),
    Edition(
        "BS 5950-1:2000",
        r"BS 5950(?:-1:2000)?\b",
        "BS EN 1993 (Eurocode 3)",
        "https://en.wikipedia.org/wiki/BS_5950",
        "2026-12-23",
    ),
    Edition(
        "Eurocodes, first generation",
        r"\bEN 199\d(?:-\d+)*:20(?:0\d|1\d)\b",
        "the second-generation Eurocodes",
        "https://eurocodes.jrc.ec.europa.eu/second-generation-eurocodes",
        "2026-12-23",
        status="transition",
        note="The first generation is to be withdrawn by 30 March 2028. Until then, follow the edition and the "
        "National Annex in force in your country.",
    ),
    Edition(
        "TM 5-809-3 (1992)",
        r"\bTM 5-809-3\b",
        "UFC 3-301-01 (2023, Change 3), which follows the IBC and TMS 402 for masonry",
        "https://www.wbdg.org/FFC/DOD/UFC/ARCHIVES/ufc_3_301_01_2010.pdf",
        "2026-12-26",
        note="The manual was issued again as UFC 3-310-05A in 2005, which UFC 3-301-01 replaced in 2010.",
    ),
    Edition(
        "TPI 1-1985",
        r"\bTPI 1-1985\b",
        "ANSI/TPI 1-2022",
        "https://trussplateinstitute.squarespace.com/tpi1-update",
        "2026-12-26",
    ),
    # International
    *_iso(
        "2026-12-23",
        {
            "ISO 15:1981": "ISO 15:2017",
            "ISO 76:1987": "ISO 76:2006",
            "ISO 113:1994": "ISO 113:2010",
            "ISO 155:1998": "ISO 155:2019",
            "ISO 199:1997": "ISO 199:2023",
            "ISO 254:1998": "ISO 254:2011",
            "ISO 262:1998": "ISO 262:2023",
            "ISO 281:1990": "ISO 281:2007",
            "ISO 286-1:1988": "ISO 286-1:2010",
            "ISO 286-2:1988": "ISO 286-2:2010",
            "ISO 464:1995": "ISO 464:2015",
            "ISO 582:1995": "ISO 582:2026",
            "ISO 606:1982": "ISO 606:2015",
            "ISO 898-2:2012": "ISO 898-2:2022",
            "ISO 1119:1998": "ISO 1119:2011",
            "ISO 1275:1995": "ISO 1275:2006",
            "ISO 1940-1:2003": "ISO 21940-11:2016",
            "ISO 1977:2000": "ISO 1977:2006",
            "ISO 2768-1:1989": "ISO 2768:2026",
            "ISO 2768-2:1989": "ISO 22081:2021",
            "ISO 2901:1993": "ISO 2901:2016",
            "ISO 2902:1977": "ISO 2902:2016",
            "ISO 2903:1993": "ISO 2903:2016",
            "ISO 2904:1977": "ISO 2904:2020",
            "ISO 3117:1977": None,
            "ISO 3408-2:1991": "ISO 3408-2:2021",
            "ISO 3408-3:1992": "ISO 3408-3:2006",
            "ISO 4126-1:2004": "ISO 4126-1:2013",
            "ISO 4301-1:1986": "ISO 4301-1:2016",
            "ISO 4302:1981": "ISO 4302:2016",
            "ISO 4304:1987": None,
            "ISO 4305:1991": "ISO 4305:2014",
            "ISO 4308-1:2003": None,
            "ISO 4310:1981": "ISO 4310:2009",
            "ISO 4383:2000": "ISO 4383:2012",
            "ISO 5167-2:2003": "ISO 5167-2:2022",
            "ISO 5294:1989": None,
            "ISO 5295:2017": "ISO 5295:2023",
            "ISO 5296-1:1989": None,
            "ISO 6073:1997": None,
            "ISO 6336-3:2006": "ISO 6336-3:2019",
            "ISO 6358:1989": "ISO 6358-1:2013, -2:2019 and -3:2014",
            "ISO 6801:1983": "ISO 6801:2021",
            "ISO 7902-1:2020": "ISO 7902-1:2026",
            "ISO 7902-3:1998": "ISO 7902-3:2026",
            "ISO 7919-3:1996": "ISO 20816-3:2026",
            "ISO 9083:2001": None,
            "ISO 9981:1998": "ISO 9981:2020",
            "ISO 9982:1998": "ISO 9982:2021",
            "ISO 12128:2001": "ISO 12128:2020",
            "ISO 12129-1:1995": "ISO 12129-1:2024",
            "ISO 12482-1:1995": "ISO 12482:2014",
            "ISO 16589-1:2001": "ISO 16589-1:2011",
            "ISO/R 775:1969": None,
            "ISO/TR 16386:1999": "ISO/TR 16386:2014",
            "ISO/TS 13725:2001": "ISO/TS 13725:2021",
        },
    ),
)

# "Method cited. Checked against the text of ANSI/AISC 360-16 (...)": a citation without an edition in its
# title names the edition that was read there. Other mentions in a note are not citations.
_READ = re.compile(
    r"\b(?:[Cc]hecked against|[Rr]ead (?:from|in)) (?:the text of |a (?:public )?copy of )?([^.;]{0,80})"
)
# A citation of a standard or code, as opposed to a textbook, a paper or an own derivation.
_STANDARD = re.compile(
    r"^(?:(?:ANSI|SDI|SEI)[/ ])*"
    r"(?:ACI|AGMA|AISC|AISI|API|ASCE|ASME|AS|AWS|BS|CEMA|DIN|DNV(?:GL)?|EN|FEM|GB|HG|IS|ISO|JB|JGJ|NB|NFPA|PD|SH|SJI|TSG|VDI)"
    r"(?:[/ -][A-Z]+)*(?: Standard| Std| Recommended Practice)?[ -]?[A-Z]{0,2}\d"
)
_ASIDE = re.compile(r"\((?!Part \w+\)|20\d\d[ )])[^()]*\)")


@lru_cache(maxsize=1)
def _compiled() -> tuple[tuple[Edition, re.Pattern[str]], ...]:
    return tuple((e, re.compile(e.pattern)) for e in EDITIONS)


def _citation(title: str, note: str | None = None, year: int | None = None) -> str:
    """The part of a source that says which edition was followed, without asides in parentheses."""
    read = _READ.search(note or "")
    return _ASIDE.sub("", title) + (f" ({year})" if year else "") + (f" | {read.group(1)}" if read else "")


def _covers_current(edition: Edition, text: str) -> bool:
    """Whether the text names the edition in force, also in short: "AISC 341-16 and 341-22", "editions 7-16 and 7-22"."""
    if not edition.current:
        return False
    number = re.search(r"[\d.]+-\d{2,4}$", edition.current)
    return edition.current in text or bool(number and re.search(rf"(?<![\d-]){re.escape(number[0])}\b", text))


def cited_editions(citations: Iterable[str], sections: str = "") -> tuple[list[Edition], bool]:
    """Listed editions among the citations, and whether no other standard is cited next to the superseded ones."""
    found: list[Edition] = []
    texts = list(citations)
    others = False
    for text in texts:
        hits = [e for e, pattern in _compiled() if pattern.search(text)]
        others |= bool(_STANDARD.match(text)) and not any(e.status == "superseded" for e in hits)
        found.extend(e for e in hits if e not in found)
    # A calculation that also follows the edition in force (a comparison of the two) is not out of date.
    everything = " | ".join([*texts, sections])
    found = [e for e in found if not _covers_current(e, everything)]
    return found, not others


def _replacement(edition: Edition) -> str:
    return f"replaced by {edition.current}" if edition.current else "withdrawn without a replacement"


def notice(citations: Iterable[str], sections: str = "") -> dict[str, Any] | None:
    """What to tell the user about the editions behind a calculation; None when no listed edition is cited."""
    found, whole = cited_editions(citations, sections)
    if not found:
        return None
    superseded = [e for e in found if e.status == "superseded"]
    transition = [e for e in found if e.status == "transition"]
    if superseded:
        listed = "; ".join(f"{e.cited}, {_replacement(e)}" for e in superseded)
        subject, use = (
            ("This calculation follows an old edition", "Use the result for reference only.")
            if whole
            else ("Part of this calculation follows an old edition", "Use what rests on it for reference only.")
        )
        message = (
            f"{subject}: {listed}. {use} For design, use the edition in force, or the one your contract or building "
            "code names."
        )
    else:
        message = "This calculation follows the first generation of the Eurocodes. A second generation replaces it."
    notes = [e.note for e in (superseded or transition) if e.note]
    return {
        "status": ("superseded" if whole else "partly_superseded") if superseded else "transition",
        "reference_only": bool(superseded) and whole,
        "message": " ".join([message, *notes]),
        "editions": [
            {"cited": e.cited, "current": e.current, "status": e.status, "source": e.url, "checked": e.checked}
            for e in found
        ],
    }


def _sections(sources: Iterable[Source]) -> str:
    return " | ".join(s.section for s in sources if s.section)


def source_notice(sources: Iterable[Source]) -> dict[str, Any] | None:
    sources = tuple(sources)
    return notice((_citation(s.title, s.note, s.year) for s in sources), _sections(sources))


def short_notice(sources: Iterable[Source] = (), methods: Iterable[str] = ()) -> str | None:
    """One line for a list of calculations, for superseded editions only."""
    sources = tuple(sources)
    citations = [*(_citation(s.title, s.note, s.year) for s in sources), *(_citation(m) for m in methods)]
    found, whole = cited_editions(citations, _sections(sources))
    superseded = [e for e in found if e.status == "superseded"]
    if not superseded:
        return None
    more = f" (and {len(superseded) - 1} more)" if len(superseded) > 1 else ""
    first = superseded[0]
    label = "Old edition" if whole else "Partly old edition"
    return f"{label}, reference only: {first.cited}, {_replacement(first)}{more}."
