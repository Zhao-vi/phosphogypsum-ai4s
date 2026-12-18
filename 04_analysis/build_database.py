#!/usr/bin/env python3
"""Build the traceable phosphogypsum literature database from raw PubMed XML.

This script uses only the Python standard library. It preserves real PubMed
metadata and exact abstract sentences. All records are abstract-level and are
therefore marked quality_flag=C and extraction_status=draft.
"""

from __future__ import annotations

import csv
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
XML_PATH = ROOT / "01_sources" / "pubmed_phosphogypsum.xml"
SCREENING_PATH = ROOT / "02_screening" / "screening.csv"
OBSERVATIONS_PATH = ROOT / "03_data" / "observations.csv"

QUERY_DESCRIPTION = (
    "PubMed 2015-2026: phosphogypsum AND "
    "(utilization OR recycling OR cement OR construction OR building OR road "
    "OR backfill OR gypsum OR soil); top 100 relevance-ranked records"
)

# Manual title/abstract screening decisions. Records not listed here are kept in
# screening.csv with screening_status=exclude and an explicit exclusion reason.
INCLUDED_ROUTES = {
    "35903962": "cross_route_reviews",
    "38730874": "cross_route_reviews",
    "36406694": "road_and_geotechnical",
    "34187110": "cross_route_reviews",
    "34847525": "cross_route_reviews",
    "35932745": "pretreatment_and_processing",
    "38673193": "building_materials",
    "36233942": "cementitious_materials",
    "39769802": "road_and_geotechnical",
    "39700237": "road_and_geotechnical",
    "40644361": "road_and_geotechnical",
    "39346888": "pretreatment_and_processing",
    "42160856": "elemental_and_bio_recovery",
    "32545903": "building_materials",
    "39923638": "cementitious_materials",
    "36080057": "cross_route_reviews",
    "37444863": "cementitious_materials",
    "42498395": "cross_route_reviews",
    "37924873": "cross_route_reviews",
    "37804736": "pretreatment_and_processing",
    "28633078": "mine_backfill",
    "37834630": "mine_backfill",
    "35269175": "pretreatment_and_processing",
    "41012293": "cementitious_materials",
    "40701378": "environmental_materials",
    "37834744": "road_and_geotechnical",
    "42374608": "cross_route_reviews",
    "40911593": "road_and_geotechnical",
    "42111204": "cross_route_reviews",
    "40768531": "road_and_geotechnical",
    "37629922": "pretreatment_and_processing",
    "36640883": "mine_backfill",
    "36167716": "mine_backfill",
    "40363415": "cementitious_materials",
    "42217903": "pretreatment_and_processing",
    "39357760": "road_and_geotechnical",
    "35390656": "cross_route_reviews",
    "41470249": "building_materials",
    "41772015": "road_and_geotechnical",
    "36940034": "mine_backfill",
    "28657108": "building_materials",
    "40870088": "cementitious_materials",
    "38313495": "elemental_and_bio_recovery",
    "35337932": "elemental_and_bio_recovery",
    "37491492": "mine_backfill",
    "37755593": "mine_backfill",
    "40921238": "mine_backfill",
    "35588833": "cementitious_materials",
    "43025137": "road_and_geotechnical",
    "38680318": "elemental_and_bio_recovery",
    "37871455": "building_materials",
    "36805896": "cross_route_reviews",
    "39597394": "building_materials",
    "38844228": "cementitious_materials",
    "40915487": "road_and_geotechnical",
    "37826900": "cross_route_reviews",
    "34863744": "cementitious_materials",
    "39274573": "cementitious_materials",
    "37688197": "building_materials",
    "35499722": "polymer_composites",
    "28395156": "building_materials",
    "37536479": "environmental_materials",
    "41763042": "cross_route_reviews",
    "35248928": "pretreatment_and_processing",
    "37611520": "environmental_materials",
}

ROUTE_LABELS = {
    "building_materials": "建筑石膏与建材",
    "cementitious_materials": "水泥与胶凝材料",
    "road_and_geotechnical": "道路与岩土工程",
    "mine_backfill": "矿山充填",
    "pretreatment_and_processing": "预处理与热处理",
    "elemental_and_bio_recovery": "元素与生物回收",
    "environmental_materials": "环境功能材料",
    "polymer_composites": "聚合物复合材料",
    "cross_route_reviews": "跨路线综述与综合评价",
}

ROUTE_EVIDENCE_PATTERNS = {
    "building_materials": r"building|gypsum|plaster|insulation|coating|wall|extrusion|3D print|cast-in-situ",
    "cementitious_materials": r"cement|concrete|mortar|cementitious|supersulfat|sulfoaluminate",
    "road_and_geotechnical": r"road|subgrade|base|stabilized soil|red clay|asphalt|geotechnical",
    "mine_backfill": r"backfill|mine filling|paste backfill",
    "pretreatment_and_processing": r"pretreatment|purif|calcination|decompos|harmless|flotation|impurity",
    "elemental_and_bio_recovery": r"recover|bioprocess|bacterial|microbial|sulfur|Ca and S|rare earth",
    "environmental_materials": r"adsor|immobiliz|remediation|passivat|contaminated soil|copper-contaminated",
    "polymer_composites": r"polyolefin|polymer|composite",
    "cross_route_reviews": r"utilization|reuse|resource|valorization|review|overview|comprehensive",
}

PRETREATMENT_PATTERNS = [
    ("water_washing", r"water[- ]wash|washing"),
    ("calcination", r"calcination|calcined"),
    ("thermal_decomposition", r"thermal decomposition"),
    ("flotation", r"flotation"),
    ("neutralization", r"neutraliz"),
    ("ball_milling", r"ball milling|mechanical activation"),
    ("carbothermal_reduction", r"carbothermal"),
    ("purification", r"purif"),
    ("hydrothermal_or_autoclave", r"hydrothermal|autoclave"),
    ("microbial_or_bio", r"microbial|bacteria|bioleach|biowash|bioprocess"),
    ("precipitation", r"precipitation"),
]

PATTERN_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(])")
STANDARD_PATTERN = re.compile(
    r"\b(?:ASTM\s*[A-Z]?\d+[A-Za-z0-9./-]*|GB(?:/T)?\s*\d+(?:\.\d+)?(?:-\d{4})?|"
    r"ISO\s*\d+(?::\d{4})?|EN\s*\d+(?:-\d+)?)\b",
    re.IGNORECASE,
)

# Only unambiguous abstract sentences were curated manually. Each tuple contains
# (metric_name, metric_value, metric_unit, exact_quote_hint). The quote itself is
# always taken from the raw PubMed XML, so the stored value and evidence sentence
# remain traceable to the abstract.
CURATED_METRICS = {
    "35932745": ("gypsum_recovery", "85", "%", "gypsum recovery of 85%"),
    "39769802": (
        "water_stability_strength_reduction",
        "7.6",
        "%",
        "mere 7.6% reduction in strength",
    ),
    "35269175": (
        "purification_purity",
        "98.94",
        "%",
        "purity of 98.94%",
    ),
    "41012293": (
        "strength",
        "51",
        "MPa",
        "highest strength was achieved with a 7.5% PG",
    ),
    "40701378": (
        "solidification_rate",
        "97",
        "%",
        "highest solidified rate of copper",
    ),
    "37834744": (
        "unconfined_compressive_strength",
        "5.34",
        "MPa",
        "7 d unconfined compressive strength of CPG/RCA",
    ),
    "40870088": (
        "analytical_recovery",
        "103.2%-103.9%",
        "%",
        "recovery rate between 103.2% and 103.9%",
    ),
    "38313495": (
        "recovery_rate",
        "97.9",
        "%",
        "first recovery ratio of about 97.9%",
    ),
    "37755593": (
        "strength",
        "22",
        "MPa",
        "strength of the CPB material exceeded 22 MPa",
    ),
    "40921238": (
        "compressive_strength",
        "6.08",
        "MPa",
        "peak was reached at 56 days",
    ),
    "35588833": (
        "unconfined_compressive_strength",
        "1395.7",
        "kPa",
        "increased from 793.1 kPa to 1395.7 kPa",
    ),
    "43025137": (
        "strength",
        "4.9",
        "MPa",
        "unconfined compressive strength and splitting strength",
    ),
    "39597394": (
        "compressive_strength",
        "950",
        "kPa",
        "highest compressive strength of 950 kPa",
    ),
    "37611520": (
        "removal_rate",
        "97%-98%",
        "%",
        "removal rate of Pb2+",
    ),
    "37536479": (
        "adsorption_capacity",
        "37.75",
        "mg/g",
        "adsorption capacity was 37.75",
    ),
    "35248928": (
        "leaching_concentration",
        "<0.5",
        "mg/L",
        "leaching concentration of P, F and heavy metals",
    ),
}


def clean_text(value: str | None) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def element_text(element: ET.Element | None) -> str:
    if element is None:
        return ""
    return clean_text("".join(element.itertext()))


def parse_year(article: ET.Element) -> str:
    year = element_text(
        article.find("./MedlineCitation/Article/Journal/JournalIssue/PubDate/Year")
    )
    if year:
        return year
    medline_date = element_text(
        article.find("./MedlineCitation/Article/Journal/JournalIssue/PubDate/MedlineDate")
    )
    match = re.search(r"(19|20)\d{2}", medline_date)
    return match.group(0) if match else "NR"


def parse_authors(article: ET.Element) -> tuple[str, list[str], str]:
    names: list[str] = []
    for author in article.findall("./MedlineCitation/Article/AuthorList/Author"):
        last_name = element_text(author.find("./LastName"))
        initials = element_text(author.find("./Initials"))
        collective = element_text(author.find("./CollectiveName"))
        if last_name:
            names.append(f"{last_name} {initials}".strip())
        elif collective:
            names.append(collective)
    if not names:
        return "NR", [], "Unknown"
    first_last = names[0].split(" ")[0]
    display = names[0] if len(names) == 1 else f"{first_last} et al."
    return display, names, first_last


def parse_pubmed() -> list[dict[str, str]]:
    tree = ET.parse(XML_PATH)
    root = tree.getroot()
    records: list[dict[str, str]] = []
    for article in root.findall("./PubmedArticle"):
        pmid = element_text(article.find("./MedlineCitation/PMID"))
        medline = article.find("./MedlineCitation")
        article_node = medline.find("./Article") if medline is not None else None
        if article_node is None:
            continue
        title = element_text(article_node.find("./ArticleTitle"))
        journal = element_text(article_node.find("./Journal/Title"))
        abstract_nodes = article_node.findall("./Abstract/AbstractText")
        abstract = clean_text(" ".join(element_text(node) for node in abstract_nodes))
        doi = element_text(
            article.find("./PubmedData/ArticleIdList/ArticleId[@IdType='doi']")
        )
        author_display, authors, first_last = parse_authors(article)
        records.append(
            {
                "pmid": pmid,
                "title": title,
                "journal": journal,
                "year": parse_year(article),
                "abstract": abstract,
                "doi": doi,
                "authors_display": author_display,
                "authors_full": "; ".join(authors),
                "first_author_last": first_last,
            }
        )
    return records


def split_sentences(abstract: str) -> list[str]:
    sentences = [part.strip() for part in PATTERN_SENTENCE_SPLIT.split(abstract) if part.strip()]
    return sentences or ([abstract] if abstract else [])


def choose_evidence_sentence(abstract: str, route: str) -> str:
    sentences = split_sentences(abstract)
    pattern = re.compile(ROUTE_EVIDENCE_PATTERNS[route], re.IGNORECASE)
    for sentence in sentences:
        if pattern.search(sentence):
            return sentence
    return sentences[0] if sentences else "Abstract not available."


def detect_study_type(title: str, abstract: str) -> str:
    title_lower = title.lower()
    abstract_lower = abstract.lower()
    if re.search(
        r"\breview\b|bibliometric|overview|research hotspots|potential uses|"
        r"advances in|state of the art|current situation and key paths",
        f"{title_lower} {abstract_lower}",
    ):
        return "review"
    if "molecular dynamics" in title_lower:
        return "modeling"
    if "integrated evaluation" in title_lower and "multi-criteria decision" in abstract_lower:
        return "modeling"
    if "life cycle environmental and economic evaluation" in title_lower:
        return "lca"
    return "lab"


def detect_scale(study_type: str, abstract: str) -> str:
    if study_type == "review":
        return "NA"
    abstract_lower = abstract.lower()
    if re.search(r"pilot[- ]scale|pilot study|pilot plant", abstract_lower):
        return "pilot"
    if re.search(r"industrial[- ]scale|industrial application|commercial[- ]scale", abstract_lower):
        return "industrial"
    return "NR"


def detect_pretreatment(abstract: str) -> str:
    for label, pattern in PRETREATMENT_PATTERNS:
        if re.search(pattern, abstract, re.IGNORECASE):
            return label
    return "NR"


def detect_dimensions(abstract: str, route: str) -> list[str]:
    lower = abstract.lower()
    dimensions: list[str] = []
    dimension_patterns = {
        "performance": (
            r"strength|mechanical|setting|durab|density|thermal|water absorption|"
            r"leach|immobil|removal|recovery|desulfur|solidif|adsor|performance|"
            r"microstructure|hydration|compressive|flexural|properties"
        ),
        "environmental": (
            r"environment|life cycle|carbon|co2|greenhouse|emission|energy|leach|"
            r"tclp|radionuclide|radon|pollut|ecolog|toxicit|waste management"
        ),
        "economic": r"cost|economic|techno-economic|\btea\b|investment|profit|subsid|market|\bmcd",
        "pretreatment": (
            r"pretreat|washing|calcination|calcined|flotation|neutraliz|ball milling|"
            r"mechanical activation|carbothermal|thermal decomposition|purification|"
            r"hydrothermal|autoclave|biowashing|microbial|acid leaching"
        ),
        "scale_up": r"industrial|pilot|large-scale|commercial",
        "standards": r"astm|gb(?:/t)?\s*\d+|iso\s*\d+|standard",
    }
    for name, pattern in dimension_patterns.items():
        if re.search(pattern, lower, re.IGNORECASE):
            dimensions.append(name)
    if route == "cross_route_reviews":
        dimensions.append("cross_route_review")
    return sorted(set(dimensions))


def get_curated_metric(
    pmid: str, abstract: str
) -> tuple[str, str, str, str]:
    curated = CURATED_METRICS.get(pmid)
    if not curated:
        return "NR", "NR", "NR", ""
    metric_name, metric_value, metric_unit, quote_hint = curated
    for sentence in split_sentences(abstract):
        if quote_hint.lower() in sentence.lower():
            return metric_name, metric_value, metric_unit, sentence
    raise RuntimeError(f"Curated metric quote hint not found for PMID {pmid}: {quote_hint}")


def classify_exclusion(record: dict[str, str]) -> str:
    year = record["year"]
    if year.isdigit() and not 2015 <= int(year) <= 2026:
        return "Published outside the 2015-2026 inclusion window"
    text = f"{record['title']} {record['abstract']}".lower()
    if re.search(
        r"leachate|hepatotox|health|contaminat|geochemical|radioactivity|"
        r"radionuclide|ecological risk|environmental risk|toxicity",
        text,
    ):
        return "Environmental, leaching, health, or risk assessment without a directly evaluated resource-recovery product"
    if re.search(
        r"\bsoil\b|\bcrop\b|plant|alfalfa|fertilizer|compost|paddy|manure|"
        r"saline|vegetation|reclamation|agricultur|rice cultivation|barley",
        text,
    ):
        return "Agricultural, soil-amendment, or revegetation application outside the built-material/resource-product scope"
    return "Title/abstract does not directly evaluate a phosphogypsum resource-utilization route"


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    records = parse_pubmed()
    if len(records) != 100:
        raise RuntimeError(f"Expected 100 PubMed records, found {len(records)}")

    all_pmids = {record["pmid"] for record in records}
    unknown_pmids = sorted(set(INCLUDED_ROUTES) - all_pmids)
    if unknown_pmids:
        raise RuntimeError(f"Included PMIDs not found in XML: {unknown_pmids}")

    screening_fields = [
        "record_id",
        "citation_key",
        "title",
        "authors",
        "year",
        "venue",
        "doi",
        "language",
        "source_file",
        "screening_status",
        "exclusion_reason",
        "priority",
        "notes",
    ]
    observation_fields = [
        "record_id",
        "observation_id",
        "citation_key",
        "title",
        "year",
        "waste_type",
        "waste_source",
        "country_region",
        "study_type",
        "scale",
        "utilization_route",
        "product",
        "pretreatment",
        "formulation",
        "metric_name",
        "metric_value",
        "metric_unit",
        "normalized_metric_name",
        "normalized_value",
        "normalized_unit",
        "measurement_basis",
        "test_method",
        "standard",
        "economic_metric",
        "economic_value",
        "economic_unit",
        "environmental_metric",
        "environmental_value",
        "environmental_unit",
        "sample_size",
        "finding",
        "limitation",
        "source_file",
        "source_locator",
        "evidence_quote",
        "quality_flag",
        "extraction_status",
        "notes",
    ]

    screening_rows: list[dict[str, str]] = []
    observation_rows: list[dict[str, str]] = []
    citation_counter: Counter[str] = Counter()

    for index, record in enumerate(records, start=1):
        record_id = f"SW{index:04d}"
        year = record["year"]
        base_key = f"{re.sub(r'[^A-Za-z0-9]', '', record['first_author_last']) or 'Unknown'}{year}"
        citation_counter[base_key] += 1
        citation_key = (
            base_key
            if citation_counter[base_key] == 1
            else f"{base_key}_{record['pmid'][-3:]}"
        )
        included = record["pmid"] in INCLUDED_ROUTES
        screening_rows.append(
            {
                "record_id": record_id,
                "citation_key": citation_key,
                "title": record["title"],
                "authors": record["authors_display"],
                "year": year,
                "venue": record["journal"],
                "doi": record["doi"] or "NR",
                "language": "en",
                "source_file": "pubmed_phosphogypsum.xml",
                "screening_status": "include" if included else "exclude",
                "exclusion_reason": "" if included else classify_exclusion(record),
                "priority": "high" if included else "low",
                "notes": f"PMID={record['pmid']}; search={QUERY_DESCRIPTION}",
            }
        )

        if not included:
            continue

        route = INCLUDED_ROUTES[record["pmid"]]
        study_type = detect_study_type(record["title"], record["abstract"])
        scale = detect_scale(study_type, record["abstract"])
        pretreatment = detect_pretreatment(record["abstract"])
        dimensions = detect_dimensions(record["abstract"], route)
        metric_name, metric_value, metric_unit, metric_quote = get_curated_metric(
            record["pmid"], record["abstract"]
        )
        route_quote = choose_evidence_sentence(record["abstract"], route)
        quote = metric_quote or route_quote
        if metric_quote and metric_quote != route_quote:
            quote = f"{metric_quote} || Route evidence: {route_quote}"
        standard_match = STANDARD_PATTERN.search(record["abstract"])
        standard = clean_text(standard_match.group(0)) if standard_match else "NR"
        test_method = standard if standard != "NR" else "NR"
        economic_metric = (
            "economic_assessment_mentioned"
            if "economic" in dimensions
            else "NR"
        )
        environmental_metric = (
            "environmental_assessment_mentioned"
            if "environmental" in dimensions
            else "NR"
        )
        observation_rows.append(
            {
                "record_id": record_id,
                "observation_id": f"{record_id}-O001",
                "citation_key": citation_key,
                "title": record["title"],
                "year": year,
                "waste_type": "phosphogypsum",
                "waste_source": "NR",
                "country_region": "NR",
                "study_type": study_type,
                "scale": scale,
                "utilization_route": route,
                "product": route,
                "pretreatment": pretreatment,
                "formulation": "NR",
                "metric_name": metric_name,
                "metric_value": metric_value,
                "metric_unit": metric_unit,
                "normalized_metric_name": metric_name,
                "normalized_value": "NR",
                "normalized_unit": "NR",
                "measurement_basis": "NR",
                "test_method": test_method,
                "standard": standard,
                "economic_metric": economic_metric,
                "economic_value": "NR",
                "economic_unit": "NR",
                "environmental_metric": environmental_metric,
                "environmental_value": "NR",
                "environmental_unit": "NR",
                "sample_size": "NR",
                "finding": f"Abstract reports evidence for {ROUTE_LABELS[route]} ({route}).",
                "limitation": "Abstract-only record; full text, methods, and industrial applicability were not independently verified.",
                "source_file": "pubmed_phosphogypsum.xml",
                "source_locator": f"PubMed abstract; PMID {record['pmid']}",
                "evidence_quote": quote,
                "quality_flag": "C",
                "extraction_status": "draft",
                "notes": (
                    f"PMID={record['pmid']}; DOI={record['doi'] or 'NR'}; "
                    f"EvidenceDimensions={','.join(dimensions)}; "
                    "AbstractOnly=true; Classification=title/abstract screening plus keyword route rules; "
                    "MetricExtraction=manual curation of unambiguous abstract sentences"
                ),
            }
        )

    write_csv(SCREENING_PATH, screening_fields, screening_rows)
    write_csv(OBSERVATIONS_PATH, observation_fields, observation_rows)
    print(
        f"Wrote {len(screening_rows)} screening records and "
        f"{len(observation_rows)} abstract-level observations."
    )


if __name__ == "__main__":
    main()
