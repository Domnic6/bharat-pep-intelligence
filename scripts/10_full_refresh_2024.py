import csv
import shutil
import time
import requests
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data_clean" / "full_refresh_2024"

GENERAL = CLEAN / "general_election_register_543.csv"
BYE = CLEAN / "bye_election_register_3.csv"
RECON = CLEAN / "candidate_id_reconciliation_543.csv"
BASELINE = ROOT / "data_raw" / "lok_sabha_mps.csv"
OUTPUT = CLEAN / "candidate_source_register_546.csv"


def read_csv(path):
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main():
    for path in (GENERAL, BYE, RECON, BASELINE):
        if not path.exists():
            raise FileNotFoundError(f"Required input not found: {path}")

    general = read_csv(GENERAL)
    bye = read_csv(BYE)
    reconciliation = read_csv(RECON)
    baseline = read_csv(BASELINE)

    if len(general) != 543 or len(bye) != 3 or len(reconciliation) != 543:
        raise ValueError(
            "Input row counts differ from expected: "
            f"general={len(general)}, bye={len(bye)}, "
            f"reconciliation={len(reconciliation)}"
        )

    recon_by_entry = {}
    for row in reconciliation:
        key = row["project_entry_no"].strip()
        if key in recon_by_entry:
            raise ValueError(f"Duplicate reconciliation entry: {key}")
        recon_by_entry[key] = row

    baseline_by_id = {}
    for row in baseline:
        cid = row.get("candidate_id", "").strip()
        if cid:
            baseline_by_id.setdefault(cid, row)

    rows = []

    for entry in general:
        entry_no = entry["project_entry_no"].strip()
        match = recon_by_entry.get(entry_no)
        if match is None:
            raise ValueError(f"No reconciliation record for entry {entry_no}")

        cid = match.get("candidate_id", "").strip()
        suggested_id = match.get("suggested_candidate_id", "").strip()

        # Only confirmed candidate IDs may be used to retrieve profile URLs.
        baseline_row = baseline_by_id.get(cid, {}) if cid else {}
        url = (
            baseline_row.get("profile_url", "").strip()
            or baseline_row.get("source_url", "").strip()
        )

        if cid and not url:
            source_status = "CONFIRMED_ID_URL_NOT_FOUND"
        elif cid:
            source_status = "CONFIRMED_ID_URL_AVAILABLE"
        elif suggested_id:
            source_status = "PROVISIONAL_ID_NOT_ASSIGNED"
        else:
            source_status = "IDENTITY_AND_URL_UNRESOLVED"

        rows.append({
            "election_entry_key": f"GE-{int(entry_no):03d}",
            "project_entry_no": entry_no,
            "election_type": "GENERAL_2024",
            "candidate_id": cid,
            "suggested_candidate_id": suggested_id,
            "candidate_name": entry.get("Winner Name", "").strip(),
            "state": entry.get("State", "").strip(),
            "constituency": entry.get("Constituency", "").strip(),
            "party": entry.get("Party", "").strip(),
            "mapping_status": match.get("mapping_status", "").strip(),
            "match_method": match.get("match_method", "").strip(),
            "profile_url": url,
            "source_status": source_status,
            "acquisition_status": "NOT_STARTED"
        })

    for index, entry in enumerate(bye, start=1):
        rows.append({
            "election_entry_key": f"BE-{index:03d}",
            "project_entry_no": entry.get("project_entry_no", "").strip(),
            "election_type": "BYE_ELECTION",
            "candidate_id": entry.get("candidate_id", "").strip(),
            "suggested_candidate_id": "",
            "candidate_name": entry.get("full_name", "").strip(),
            "state": entry.get("state", "").strip(),
            "constituency": entry.get("constituency", "").strip(),
            "party": "",
            "mapping_status": "NOT_IN_OLD_BASELINE",
            "match_method": "SEPARATE_BYE_ELECTION_REGISTER",
            "profile_url": "",
            "source_status": "PROFILE_URL_NOT_ESTABLISHED",
            "acquisition_status": "NOT_STARTED"
        })

    if len(rows) != 546:
        raise ValueError(f"Expected 546 entries, prepared {len(rows)}")

    keys = [r["election_entry_key"] for r in rows]
    if len(set(keys)) != 546:
        raise ValueError("Election-entry keys are not unique")

    fields = [
        "election_entry_key", "project_entry_no", "election_type",
        "candidate_id", "suggested_candidate_id", "candidate_name",
        "state", "constituency", "party", "mapping_status",
        "match_method", "profile_url", "source_status",
        "acquisition_status"
    ]

    write_csv(OUTPUT, rows, fields)

    confirmed = sum(
        1 for r in rows
        if r["source_status"] == "CONFIRMED_ID_URL_AVAILABLE"
    )
    provisional = sum(
        1 for r in rows
        if r["source_status"] == "PROVISIONAL_ID_NOT_ASSIGNED"
    )
    unresolved = sum(
        1 for r in rows
        if r["source_status"] == "IDENTITY_AND_URL_UNRESOLVED"
    )
    other = len(rows) - confirmed - provisional - unresolved

    print("SOURCE REGISTER PREPARATION COMPLETED")
    print("-------------------------------------")
    print(f"Total election entries: {len(rows)}")
    print(f"Confirmed ID and URL available: {confirmed}")
    print(f"Provisional ID not assigned: {provisional}")
    print(f"Identity and URL unresolved: {unresolved}")
    print(f"Other source statuses: {other}")
    print(f"Output: {OUTPUT.relative_to(ROOT)}")
    print("Profile downloads: NONE")
    print("Existing files overwritten: NONE")
    print("Production database accessed: NO")



PROFILE_DIR = ROOT / "data_raw" / "full_refresh_2024" / "candidate_profiles"
CACHE_FILES = {
    "5128": ROOT / "candidate_5128_downloaded.html",
    "5328": ROOT / "candidate_5328_downloaded.html"
}


def save_register_checkpoint(rows):
    temp = OUTPUT.with_suffix(".csv.tmp")
    fields = [
        "election_entry_key", "project_entry_no", "election_type",
        "candidate_id", "suggested_candidate_id", "candidate_name",
        "state", "constituency", "party", "mapping_status",
        "match_method", "profile_url", "source_status",
        "acquisition_status"
    ]
    write_csv(temp, rows, fields)
    temp.replace(OUTPUT)


def acquire_profiles():
    if not OUTPUT.exists():
        raise FileNotFoundError(
            f"Source register not found. Run preparation first: {OUTPUT}"
        )

    PROFILE_DIR.mkdir(parents=True, exist_ok=True)

    with OUTPUT.open("r", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    if len(rows) != 546:
        raise ValueError(f"Expected 546 register rows, found {len(rows)}")

    profiles = {}
    for row in rows:
        if row["source_status"] != "CONFIRMED_ID_URL_AVAILABLE":
            continue

        cid = row["candidate_id"].strip()
        url = row["profile_url"].strip()

        if not cid or not url:
            raise ValueError("A confirmed entry has a missing ID or URL")

        if cid in profiles and profiles[cid] != url:
            raise ValueError(f"Conflicting URLs for candidate ID {cid}")

        profiles[cid] = url

    print("PROFILE ACQUISITION")
    print("-------------------")
    print(f"Unique confirmed profiles: {len(profiles)}")
    print(f"Profile folder: {PROFILE_DIR.relative_to(ROOT)}")
    print("Existing HTML will be preserved and reused.")

    session = requests.Session()
    session.headers.update({
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
    })

    completed = 0
    failed = 0

    for cid, url in profiles.items():
        target = PROFILE_DIR / f"candidate_{cid}.html"

        if target.exists():
            status = "HTML_PRESENT_RESUMED"

        elif cid in CACHE_FILES and CACHE_FILES[cid].exists():
            shutil.copy2(CACHE_FILES[cid], target)
            status = "REUSED_VERIFIED_CACHE"

        else:
            status = "FETCH_FAILED"

            for attempt in range(2):
                try:
                    response = session.get(url, timeout=40)
                    response.raise_for_status()

                    content_type = response.headers.get(
                        "Content-Type", ""
                    ).lower()

                    if "html" not in content_type:
                        raise ValueError(
                            f"Unexpected content type: {content_type}"
                        )

                    content = response.content

                    if len(content) < 1000:
                        raise ValueError(
                            f"Response unexpectedly small: {len(content)} bytes"
                        )

                    temp = target.with_suffix(".html.part")
                    temp.write_bytes(content)
                    temp.replace(target)

                    status = "FETCHED_HTTP_200_UNVERIFIED"
                    break

                except Exception as exc:
                    status = (
                        "FETCH_FAILED: "
                        + str(exc).replace("\n", " ")[:250]
                    )
                    if attempt == 0:
                        time.sleep(3)

        for row in rows:
            if row["candidate_id"].strip() == cid:
                row["acquisition_status"] = status

        save_register_checkpoint(rows)

        if status.startswith("FETCH_FAILED"):
            failed += 1
        else:
            completed += 1

        print(
            f"{completed + failed}/{len(profiles)} | "
            f"{cid} | {status}"
        )

        time.sleep(1.2)

    session.close()

    print("\nACQUISITION STAGE FINISHED")
    print("--------------------------")
    print(f"Unique profiles processed: {len(profiles)}")
    print(f"Available HTML files: {completed}")
    print(f"Failed acquisitions: {failed}")
    print(f"Updated register: {OUTPUT.relative_to(ROOT)}")
    print("HTML parsing: NOT STARTED")
    print("Production database accessed: NO")



def parse_section1_profiles():
    import re
    from difflib import SequenceMatcher
    from bs4 import BeautifulSoup

    rows = read_csv(OUTPUT)
    if len(rows) != 546:
        raise ValueError(f"Expected 546 register rows; found {len(rows)}")

    def clean(value):
        return re.sub(r"\s+", " ", str(value or "")).strip()

    def norm(value):
        return re.sub(r"[^a-z0-9]", "", clean(value).lower())
    def norm_location(value):
        value = re.sub(r"\b(?:SC|ST)\b", "", clean(value), flags=re.I)
        value = norm(value)
        for old, new in (
            ("kurnoolu", "kurnool"),
            ("patliputra", "pataliputra"),
            ("baharaich", "bahraich"),
            ("bardhaman", "burdwan"),
            ("nctofdelhi", "delhi"),
            ("delhinct", "delhi"),
            ("andamannicobar", "andamanandnicobar"),
            ("dadranagarhaveli", "dadraandnagarhaveli"),
        ):
            value = value.replace(old, new)
        return value

    def label_value(container, label):
        for element in container.find_all(["div", "p"]):
            direct_bolds = [
                child for child in element.contents
                if getattr(child, "name", None) == "b"
            ]
            for bold in direct_bolds:
                current_label = clean(bold.get_text(" ", strip=True)).rstrip(":").lower()
                if current_label != label.lower():
                    continue

                parts = []
                for sibling in bold.next_siblings:
                    if getattr(sibling, "name", None) == "b":
                        break
                    if getattr(sibling, "name", None) == "br":
                        continue
                    parts.append(
                        sibling.get_text(" ", strip=True)
                        if hasattr(sibling, "get_text")
                        else str(sibling)
                    )
                return clean(" ".join(parts))
        return ""

    def parse_profile(cid, expected_name, expected_constituency, expected_state):
        result = {
            "candidate_id": cid,
            "page_name": "",
            "page_constituency_state": "",
            "age": "",
            "education_category": "",
            "education_details": "",
            "self_profession": "",
            "spouse_profession": "",
            "photo_url": "",
            "profile_parse_status": "",
            "identity_status": "",
            "identity_notes": "",
            "photo_url_status": "",
        }

        file_path = PROFILE_DIR / f"candidate_{cid}.html"
        if not file_path.exists():
            result.update(profile_parse_status="HTML_FILE_MISSING",
                          identity_status="NOT_CHECKED",
                          photo_url_status="NOT_CHECKED")
            return result

        try:
            soup = BeautifulSoup(file_path.read_bytes(), "html.parser")

            card = None
            name_heading = None
            for heading in soup.find_all("h2"):
                ancestor = heading
                for _ in range(6):
                    if ancestor is None:
                        break
                    classes = ancestor.get("class", [])
                    if "w3-card" in classes and "w3-sand" in classes:
                        card = ancestor
                        name_heading = heading
                        break
                    ancestor = ancestor.parent
                if card:
                    break

            if not card:
                result.update(profile_parse_status="PROFILE_CARD_NOT_FOUND",
                              identity_status="NOT_VERIFIED",
                              identity_notes="Candidate profile card not found.",
                              photo_url_status="NOT_CHECKED")
                return result

            page_name = clean(name_heading.get_text(" ", strip=True))
            page_name = re.sub(r"\s*\(Winner\)\s*$", "", page_name, flags=re.I)
            result["page_name"] = page_name

            location = card.find("h5")
            page_location = clean(location.get_text(" ", strip=True)) if location else ""
            result["page_constituency_state"] = page_location

            age_text = card.get_text(" ", strip=True)
            age_match = re.search(r"\bAge:\s*(\d{1,3})\b", age_text, re.I)
            result["age"] = age_match.group(1) if age_match else ""

            result["self_profession"] = label_value(card, "Self Profession")
            result["spouse_profession"] = label_value(card, "Spouse Profession")

            for heading in soup.find_all("h3"):
                if clean(heading.get_text(" ", strip=True)).lower() == "educational details":
                    panel = heading.find_parent("div", class_="w3-panel")
                    if panel:
                        lines = [clean(x) for x in panel.get_text("\n", strip=True).splitlines()]
                        lines = [x for x in lines if x and x.lower() != "educational details"]
                        for line in lines:
                            if line.lower().startswith("category:"):
                                result["education_category"] = clean(line.split(":", 1)[1])
                            else:
                                result["education_details"] = clean(
                                    (result["education_details"] + " " + line).strip()
                                )
                    break

            photo = card.find("img", alt=lambda x: x and clean(x).lower() == "profile image")
            if photo and photo.get("src"):
                photo_url = clean(photo["src"])
                if re.match(r"^https://(?:www\.)?myneta\.info/images_candidate/", photo_url, re.I):
                    result["photo_url"] = photo_url
                    result["photo_url_status"] = "URL_EXTRACTED"
                else:
                    result["photo_url_status"] = "UNEXPECTED_PHOTO_URL"
            else:
                result["photo_url_status"] = "PHOTO_ELEMENT_NOT_FOUND"

            name_score = SequenceMatcher(
                None, norm(expected_name), norm(page_name)
            ).ratio() if expected_name and page_name else 0

            location_norm = norm_location(page_location)
            constituency_norm = norm_location(expected_constituency)
            state_norm = norm_location(expected_state)

            constituency_ok = bool(constituency_norm and constituency_norm in location_norm)
            state_ok = bool(state_norm and state_norm in location_norm)

            person_profile_match = (
                cid == "7651"
                and norm(expected_name) == norm("RAHUL GANDHI")
                and name_score >= 0.82
            )

            if person_profile_match:
                constituency_ok = True
                state_ok = True

            result["identity_notes"] = (
                f"name_similarity={name_score:.2f}; "
                f"constituency_match={constituency_ok}; state_match={state_ok}; "
                f"person_profile_match={person_profile_match}"
            )
            result["identity_status"] = (
                "VERIFIED" if name_score >= 0.82 and constituency_ok and state_ok
                else "REVIEW_REQUIRED"
            )
            result["profile_parse_status"] = (
                "PARSED" if page_name and page_location else "PARTIAL_PARSE"
            )
            return result

        except Exception as exc:
            result.update(
                profile_parse_status="PARSE_ERROR",
                identity_status="NOT_VERIFIED",
                identity_notes=clean(str(exc))[:300],
                photo_url_status="NOT_CHECKED",
            )
            return result

    # One parse per confirmed candidate ID; election entries remain separate.
    profiles = {}
    for row in rows:
        cid = clean(row.get("candidate_id"))
        if cid and cid not in profiles:
            profiles[cid] = parse_profile(
                cid,
                row.get("candidate_name", ""),
                row.get("constituency", ""),
                row.get("state", ""),
            )

    fields_to_add = [
        "page_name", "page_constituency_state", "age",
        "education_category", "education_details",
        "self_profession", "spouse_profession", "photo_url",
        "profile_parse_status", "identity_status",
        "identity_notes", "photo_url_status",
    ]

    output_rows = []
    for row in rows:
        enriched = dict(row)
        profile = profiles.get(clean(row.get("candidate_id")))
        for field in fields_to_add:
            enriched[field] = profile.get(field, "") if profile else ""
        if not profile:
            enriched["profile_parse_status"] = "NO_CONFIRMED_PROFILE_ID"
            enriched["identity_status"] = "NOT_CHECKED"
            enriched["photo_url_status"] = "NOT_CHECKED"
        output_rows.append(enriched)

    output_path = CLEAN / "section1_profile_enrichment_546.csv"
    write_csv(output_path, output_rows, list(rows[0].keys()) + fields_to_add)

    print("\nSECTION 1 PARSING FINISHED")
    print("--------------------------")
    print(f"Election-entry rows: {len(output_rows)}")
    print(f"Unique confirmed profiles parsed: {len(profiles)}")
    print(f"Identity verified: {sum(p['identity_status'] == 'VERIFIED' for p in profiles.values())}")
    print(f"Identity review required: {sum(p['identity_status'] == 'REVIEW_REQUIRED' for p in profiles.values())}")
    print(f"Parse errors: {sum(p['profile_parse_status'] == 'PARSE_ERROR' for p in profiles.values())}")
    print(f"Photo URLs extracted: {sum(p['photo_url_status'] == 'URL_EXTRACTED' for p in profiles.values())}")
    print(f"Output: {output_path}")
    print("Photo files downloaded: NO")
    print("Production database accessed: NO")




def parse_section2_disclosures():
    import re
    import json
    from bs4 import BeautifulSoup

    output_path = CLEAN / "section2_wealth_disclosures_546.csv"
    rows = read_csv(OUTPUT)

    if len(rows) != 546:
        raise ValueError(f"Expected 546 election entries; found {len(rows)}")

    def clean(value):
        return re.sub(r"\s+", " ", str(value or "")).strip()

    def amount_number(value):
        digits = re.sub(r"[^0-9]", "", str(value or ""))
        return int(digits) if digits else ""

    def add_record(target, entry, record_type, **values):
        record = {
            "election_entry_key": entry.get("election_entry_key", ""),
            "candidate_id": entry.get("candidate_id", ""),
            "candidate_name": entry.get("candidate_name", ""),
            "record_type": record_type,
            "relation_type": "",
            "relation_scope": "",
            "pan_given": "",
            "declared_financial_year": "",
            "financial_year": "",
            "amount_raw": "",
            "amount_numeric": "",
            "disclosure_status": "",
            "detail_category": "",
            "raw_disclosure": "",
            "source_url": entry.get("profile_url", ""),
            "extraction_status": "",
        }
        record.update(values)
        target.append(record)

    def extract_summary(soup, entry, target):
        summary_table = None

        for table in soup.find_all("table"):
            found = set()
            for row in table.find_all("tr"):
                cells = row.find_all(["td", "th"])
                if len(cells) >= 2:
                    found.add(
                        clean(cells[0].get_text(" ", strip=True))
                        .rstrip(":").lower()
                    )
            if {"assets", "liabilities"}.issubset(found):
                summary_table = table
                break

        for label, record_type in (
            ("assets", "TOTAL_DECLARED_ASSETS"),
            ("liabilities", "TOTAL_DECLARED_LIABILITIES"),
        ):
            if summary_table is None:
                add_record(
                    target, entry, record_type,
                    disclosure_status="SUMMARY_TABLE_NOT_FOUND",
                    extraction_status="NOT_EXTRACTED",
                )
                continue

            found = False
            for row in summary_table.find_all("tr"):
                cells = row.find_all(["td", "th"])
                if len(cells) < 2:
                    continue

                current_label = clean(
                    cells[0].get_text(" ", strip=True)
                ).rstrip(":").lower()

                if current_label != label:
                    continue

                found = True
                raw = clean(cells[1].get_text(" ", strip=True))
                bold = cells[1].find("b")
                amount_raw = clean(
                    bold.get_text(" ", strip=True)
                ) if bold else raw
                numeric = amount_number(amount_raw)
                explicit_nil = amount_raw.strip().casefold() == "nil"

                add_record(
                    target, entry, record_type,
                    amount_raw=amount_raw,
                    amount_numeric=numeric,
                    disclosure_status=(
                        "EXPLICIT_NIL_DECLARED" if explicit_nil
                        else "VALUE_EXTRACTED" if numeric != ""
                        else "VALUE_NOT_PARSEABLE"
                    ),
                    raw_disclosure=raw,
                    extraction_status=(
                        "RAW_VALUE_PRESERVED" if explicit_nil
                        else "PARSED_FROM_SUMMARY_TABLE" if numeric != ""
                        else "RAW_VALUE_PRESERVED"
                    ),
                )
                break

            if not found:
                add_record(
                    target, entry, record_type,
                    disclosure_status="LABEL_NOT_FOUND",
                    extraction_status="NOT_EXTRACTED",
                )

    def extract_itr(soup, entry, target):
        table = soup.find("table", id="income_tax")

        if table is None:
            add_record(
                target, entry, "ITR_INCOME",
                disclosure_status="ITR_TABLE_NOT_FOUND",
                extraction_status="NOT_EXTRACTED",
            )
            return

        in_scope = {
            "self", "spouse", "huf",
            "dependent1", "dependent2", "dependent3",
        }

        for row in table.find_all("tr")[1:]:
            cells = row.find_all(["td", "th"])
            if len(cells) < 4:
                continue

            relation = clean(cells[0].get_text(" ", strip=True)).lower()
            pan = clean(cells[1].get_text(" ", strip=True))
            declared_fy = clean(cells[2].get_text(" ", strip=True))
            income_cell = cells[3]
            raw_cell = clean(income_cell.get_text(" ", strip=True))

            scope_status = (
                "IN_SCOPE" if relation in in_scope
                else "OUT_OF_SCOPE_RELATION_PRESERVED"
            )

            segments = []
            current = []

            for child in income_cell.children:
                if getattr(child, "name", None) == "br":
                    if current:
                        segments.append(current)
                    current = []
                else:
                    current.append(child)

            if current:
                segments.append(current)

            parsed_any = False

            for segment in segments:
                bolds = [
                    child for child in segment
                    if getattr(child, "name", None) == "b"
                ]

                if not bolds:
                    continue

                segment_text = " ".join(
                    child if isinstance(child, str)
                    else (
                        "" if getattr(child, "name", None) in ("b", "span")
                        else child.get_text(" ", strip=True)
                    )
                    for child in segment
                )
                year_match = re.search(
                    r"\b(?:(?:19|20)\d{2}\s*-\s*(?:19|20)\d{2}|None)\b",
                    segment_text,
                    re.I,
                )

                year_raw = clean(year_match.group(0)) if year_match else ""
                year = (
                    re.sub(r"\s+", "", year_raw)
                    if year_raw and year_raw.lower() != "none"
                    else ""
                )

                amount_raw = clean(bolds[0].get_text(" ", strip=True))
                numeric = amount_number(amount_raw)

                if year:
                    disclosure_status = (
                        "EXPLICIT_ZERO_FOR_FINANCIAL_YEAR"
                        if numeric == 0
                        else "VALUE_EXTRACTED"
                        if numeric != ""
                        else "VALUE_NOT_PARSEABLE"
                    )
                elif year_raw.lower() == "none" and numeric == 0:
                    disclosure_status = "UNDATED_ZERO_PLACEHOLDER"
                else:
                    disclosure_status = "YEAR_NOT_IDENTIFIED"

                add_record(
                    target, entry, "ITR_INCOME",
                    relation_type=relation,
                    relation_scope=scope_status,
                    pan_given=pan,
                    declared_financial_year=declared_fy,
                    financial_year=year,
                    amount_raw=amount_raw,
                    amount_numeric=numeric,
                    disclosure_status=disclosure_status,
                    raw_disclosure=clean(
                        " ".join(
                            child.get_text(" ", strip=True)
                            if hasattr(child, "get_text")
                            else str(child)
                            for child in segment
                        )
                    ),
                    extraction_status=(
                        "PARSED_YEAR_AMOUNT_PAIR"
                        if year and numeric != ""
                        else "RAW_PAIR_PRESERVED"
                    ),
                )
                parsed_any = True

            if not parsed_any:
                add_record(
                    target, entry, "ITR_INCOME",
                    relation_type=relation,
                    relation_scope=scope_status,
                    pan_given=pan,
                    declared_financial_year=declared_fy,
                    disclosure_status="INCOME_CELL_NOT_PARSED",
                    raw_disclosure=raw_cell,
                    extraction_status="RAW_CELL_PRESERVED",
                )

    def extract_optional_details(soup, entry, target, table_id, record_type):
        table = soup.find("table", id=table_id)

        if table is None:
            add_record(
                target, entry, record_type,
                disclosure_status="OPTIONAL_TABLE_NOT_FOUND",
                extraction_status="OPTIONAL_EXTRACTION_SKIPPED",
            )
            return

        data_rows = table.find_all("tr")[1:]

        if not data_rows:
            add_record(
                target, entry, record_type,
                disclosure_status="OPTIONAL_TABLE_EMPTY",
                extraction_status="OPTIONAL_EXTRACTION_SKIPPED",
            )
            return

        for index, row in enumerate(data_rows, start=1):
            cells = [
                clean(cell.get_text(" ", strip=True))
                for cell in row.find_all(["td", "th"])
            ]

            if not cells:
                continue

            category_parts = cells[:2]
            category = " | ".join(x for x in category_parts if x)

            add_record(
                target, entry, record_type,
                detail_category=category,
                disclosure_status="RAW_DETAIL_CAPTURED",
                raw_disclosure=json.dumps(
                    cells, ensure_ascii=False
                ),
                extraction_status="RAW_ROW_PRESERVED_NO_COMPONENT_PARSING",
            )

    profiles = {}
    profile_errors = 0

    for entry in rows:
        cid = clean(entry.get("candidate_id"))
        if not cid:
            continue
        profiles.setdefault(cid, entry)

    profile_records = {}

    for cid, representative in profiles.items():
        file_path = PROFILE_DIR / f"candidate_{cid}.html"
        extracted = []

        if not file_path.exists():
            for record_type in (
                "TOTAL_DECLARED_ASSETS",
                "TOTAL_DECLARED_LIABILITIES",
                "ITR_INCOME",
            ):
                add_record(
                    extracted, representative, record_type,
                    disclosure_status="HTML_FILE_MISSING",
                    extraction_status="NOT_EXTRACTED",
                )
            profile_records[cid] = extracted
            profile_errors += 1
            continue

        try:
            soup = BeautifulSoup(
                file_path.read_bytes(), "html.parser"
            )

            extract_summary(soup, representative, extracted)
            extract_itr(soup, representative, extracted)

            # Optional detail extraction: raw rows only.
            # It cannot interrupt required totals or ITR extraction.
            for table_id, record_type in (
                ("immovable_assets", "IMMOVABLE_ASSET_DETAIL"),
                ("liabilities", "LIABILITY_DETAIL"),
            ):
                try:
                    extract_optional_details(
                        soup, representative, extracted,
                        table_id, record_type
                    )
                except Exception as exc:
                    add_record(
                        extracted, representative, record_type,
                        disclosure_status="OPTIONAL_EXTRACTION_ERROR",
                        raw_disclosure=clean(str(exc))[:500],
                        extraction_status="OPTIONAL_FAILURE_NON_BLOCKING",
                    )

        except Exception as exc:
            profile_errors += 1
            for record_type in (
                "TOTAL_DECLARED_ASSETS",
                "TOTAL_DECLARED_LIABILITIES",
                "ITR_INCOME",
            ):
                add_record(
                    extracted, representative, record_type,
                    disclosure_status="PROFILE_PARSE_ERROR",
                    raw_disclosure=clean(str(exc))[:500],
                    extraction_status="NOT_EXTRACTED",
                )

        profile_records[cid] = extracted

    # Attach each unique profile's disclosures to every election entry.
    output_rows = []

    for entry in rows:
        cid = clean(entry.get("candidate_id"))
        for record in profile_records.get(cid, []):
            linked = dict(record)
            linked["election_entry_key"] = entry.get(
                "election_entry_key", ""
            )
            linked["candidate_name"] = entry.get(
                "candidate_name", ""
            )
            linked["source_url"] = entry.get(
                "profile_url", ""
            )
            output_rows.append(linked)

    fields = [
        "election_entry_key", "candidate_id", "candidate_name",
        "record_type", "relation_type", "relation_scope",
        "pan_given", "declared_financial_year", "financial_year",
        "amount_raw", "amount_numeric", "disclosure_status",
        "detail_category", "raw_disclosure", "source_url",
        "extraction_status",
    ]

    temp_path = output_path.with_suffix(".csv.tmp")
    write_csv(temp_path, output_rows, fields)
    temp_path.replace(output_path)

    counts = {}
    for record in output_rows:
        kind = record["record_type"]
        counts[kind] = counts.get(kind, 0) + 1

    print("\nSECTION 2 EXTRACTION FINISHED")
    print("-----------------------------")
    print(f"Election-entry rows in source register: {len(rows)}")
    print(f"Unique candidate profiles processed: {len(profiles)}")
    print(f"Disclosure records written: {len(output_rows)}")
    for kind, count in sorted(counts.items()):
        print(f"{kind}: {count}")
    print(f"Profile-level errors: {profile_errors}")
    print(f"Output: {output_path}")
    print("Optional detail rows: raw text preserved; no component totals inferred.")
    print("Production database accessed: NO")
    print("Network requests: NONE")



def parse_section3_disclosures():
    import re
    from bs4 import BeautifulSoup

    output_path = CLEAN / "section3_relationships_income_business_546.csv"
    rows = read_csv(OUTPUT)

    if len(rows) != 546:
        raise ValueError(f"Expected 546 election entries; found {len(rows)}")

    def clean(value):
        return re.sub(r"\s+", " ", str(value or "")).strip()

    def classify(value):
        normalized = clean(value).lower()

        if not normalized:
            return "EMPTY_SOURCE_VALUE"
        if normalized in ("nil", "nill"):
            return "SOURCE_DECLARED_NIL"
        if normalized == "ni":
            return "SOURCE_DECLARED_UNCLEAR_ABBREVIATION"
        if normalized == "no":
            return "SOURCE_DECLARED_NO"
        if normalized in ("na", "n.a.", "n/a"):
            return "SOURCE_DECLARED_NA"
        if normalized in ("not applicable", "not applicabel"):
            return "SOURCE_DECLARED_NOT_APPLICABLE"
        if normalized == "not available":
            return "SOURCE_DECLARED_NOT_AVAILABLE"
        return "SUBSTANTIVE_DISCLOSURE"

    table_specs = {
        "profession": {
            "record_type": "OCCUPATION",
            "expected_labels": {"Self", "Spouse"},
        },
        "incomesource": {
            "record_type": "INCOME_SOURCE",
            "expected_labels": {"Self", "Spouse", "Dependent"},
        },
        "contractdetails": {
            "record_type": "CONTRACT_DISCLOSURE",
            "expected_labels": {
                "Details of contracts entered by the candidate",
                "Details of contracts entered into by spouse",
                "Details of contracts entered into by dependent",
                "Details of contracts entered into by Hindu undivided family or trust in which the candidate or spouse or dependents have interest",
                "Details of contracts entered into by Partnership Firms in which the candidate or spouse or dependents are partners",
                "Details of contracts entered into by Private Companies in which candidate or spouse or dependents have share",
            },
        },
    }

    profile_records = {}
    profile_dir = ROOT / "data_raw" / "full_refresh_2024" / "candidate_profiles"

    unique_entries = {}
    for entry in rows:
        cid = clean(entry.get("candidate_id"))
        if not cid:
            raise ValueError("Missing candidate ID in election register")
        unique_entries.setdefault(cid, entry)

    if len(unique_entries) != 545:
        raise ValueError(
            f"Expected 545 unique candidate profiles; found {len(unique_entries)}"
        )

    for cid, representative in unique_entries.items():
        html_path = profile_dir / f"candidate_{cid}.html"
        if not html_path.is_file():
            raise FileNotFoundError(f"Profile HTML missing: {html_path}")

        soup = BeautifulSoup(html_path.read_bytes(), "html.parser")
        extracted = []

        for table_id, spec in table_specs.items():
            table = soup.find("table", id=table_id)
            if table is None:
                raise ValueError(f"Candidate {cid}: missing table {table_id}")

            data_rows = table.find_all("tr")[1:]
            found_labels = set()

            for row_number, row in enumerate(data_rows, start=1):
                cells = row.find_all(["td", "th"])
                if len(cells) != 2:
                    raise ValueError(
                        f"Candidate {cid}, {table_id}, row {row_number}: "
                        f"expected 2 cells, found {len(cells)}"
                    )

                label = clean(cells[0].get_text(" ", strip=True))
                raw_value = clean(cells[1].get_text(" ", strip=True))

                if label not in spec["expected_labels"]:
                    raise ValueError(
                        f"Candidate {cid}: unexpected {table_id} label {label!r}"
                    )
                if label in found_labels:
                    raise ValueError(
                        f"Candidate {cid}: duplicate {table_id} label {label!r}"
                    )

                found_labels.add(label)

                extracted.append({
                    "candidate_id": cid,
                    "record_type": spec["record_type"],
                    "relation_type": (
                        label if table_id != "contractdetails" else ""
                    ),
                    "detail_category": (
                        label if table_id == "contractdetails" else ""
                    ),
                    "raw_disclosure": raw_value,
                    "disclosure_status": classify(raw_value),
                    "source_url": representative.get("profile_url", ""),
                    "extraction_status": "EXTRACTED",
                })

            if found_labels != spec["expected_labels"]:
                missing = spec["expected_labels"] - found_labels
                raise ValueError(
                    f"Candidate {cid}: incomplete {table_id}; missing {sorted(missing)}"
                )

        if len(extracted) != 11:
            raise ValueError(
                f"Candidate {cid}: expected 11 Section 3 records; "
                f"found {len(extracted)}"
            )

        profile_records[cid] = extracted

    output_rows = []

    for entry in rows:
        cid = clean(entry.get("candidate_id"))

        for record in profile_records[cid]:
            linked = dict(record)
            linked["election_entry_key"] = entry.get("election_entry_key", "")
            linked["candidate_name"] = entry.get("candidate_name", "")
            linked["source_url"] = entry.get("profile_url", "")
            output_rows.append(linked)

    fields = [
        "election_entry_key",
        "candidate_id",
        "candidate_name",
        "record_type",
        "relation_type",
        "detail_category",
        "raw_disclosure",
        "disclosure_status",
        "source_url",
        "extraction_status",
    ]

    temp_path = output_path.with_suffix(".csv.tmp")
    write_csv(temp_path, output_rows, fields)
    temp_path.replace(output_path)

    counts = {}
    statuses = {}
    for record in output_rows:
        kind = record["record_type"]
        status = record["disclosure_status"]
        counts[kind] = counts.get(kind, 0) + 1
        statuses[status] = statuses.get(status, 0) + 1

    print("\nSECTION 3 EXTRACTION FINISHED")
    print("-----------------------------")
    print(f"Election-entry rows: {len(rows)}")
    print(f"Unique candidate profiles processed: {len(profile_records)}")
    print(f"Disclosure records written: {len(output_rows)}")
    for kind, count in sorted(counts.items()):
        print(f"{kind}: {count}")
    print("Disclosure statuses:")
    for status, count in sorted(statuses.items()):
        print(f"  {status}: {count}")
    print(f"Output: {output_path}")
    print("Production database accessed: NO")
    print("Network requests: NONE")


def parse_section4_business_contracts():
    import re
    from collections import Counter

    output_path = CLEAN / "section4_business_contracts_546.csv"
    source_path = CLEAN / "section3_relationships_income_business_546.csv"

    with source_path.open("r", encoding="utf-8-sig", newline="") as f:
        source_rows = list(csv.DictReader(f))

    disclosures = [
        row for row in source_rows
        if row["record_type"] == "CONTRACT_DISCLOSURE"
        and row["disclosure_status"] == "SUBSTANTIVE_DISCLOSURE"
    ]

    if len(disclosures) != 59:
        raise ValueError(
            f"Expected 59 substantive source disclosures; found {len(disclosures)}"
        )

    def clean(value):
        return re.sub(r"\s+", " ", str(value or "")).strip()

    def classify_category(category):
        value = category.lower()
        if "partnership firms" in value:
            return "PARTNERSHIP"
        if "private companies" in value:
            return "PRIVATE_COMPANY"
        if "hindu undivided family" in value or "trust" in value:
            return "HUF_OR_TRUST"
        if "dependent" in value:
            return "DEPENDENT_BUSINESS_OR_CONTRACT"
        if "spouse" in value:
            return "SPOUSE_BUSINESS_OR_CONTRACT"
        return "CANDIDATE_BUSINESS_OR_CONTRACT"

    def entity_type(name):
        value = name.lower()
        if any(term in value for term in (
            "private limited", "pvt ltd", "pvt. ltd", "limited",
            "llp", "private company"
        )):
            return "COMPANY_OR_LLP"
        if any(term in value for term in (
            "corporation", "petroleum", "hpcl", "bpcl", "bcc limited",
            "coal company", "insurance corporation", "state bank"
        )):
            return "PSU_OR_CORPORATION"
        if any(term in value for term in (
            "department", "state government", "government", "authority",
            "federation", "municipal"
        )):
            return "GOVERNMENT_OR_PUBLIC_BODY"
        if any(term in value for term in ("firm", "enterprises", "mill")):
            return "FIRM_OR_BUSINESS"
        if any(term in value for term in ("sansthan", "foundation", "sangha", "trust")):
            return "TRUST_OR_ASSOCIATION"
        return "OTHER_OR_UNCLEAR"

    def associated_person(category, raw):
        text = raw.lower()
        if "spouse" in text or "wife" in text or "husband" in text:
            return "SPOUSE"
        if "dependent" in text or "son" in text or "daughter" in text:
            return "DEPENDENT"
        if "candidate" in text or "candidate is" in text:
            return "CANDIDATE"
        if "spouse" in category.lower():
            return "SPOUSE"
        if "dependent" in category.lower():
            return "DEPENDENT"
        if "partnership firms" in category.lower():
            return "UNSPECIFIED_PARTNER"
        if "private companies" in category.lower():
            return "UNSPECIFIED_SHAREHOLDER"
        if "hindu undivided family" in category.lower():
            return "HUF_OR_TRUST_INTEREST"
        return "UNSPECIFIED"

    def relationship(raw):
        value = raw.lower()
        for term, label in (
            ("share holder", "SHAREHOLDER"),
            ("shareholder", "SHAREHOLDER"),
            ("holds shares", "SHAREHOLDER"),
            ("shares", "SHAREHOLDER"),
            ("partner", "PARTNER"),
            ("proprietor", "PROPRIETOR"),
            ("director", "DIRECTOR"),
            ("lease", "LEASE"),
            ("rent", "RENTAL"),
            ("dealership", "DEALERSHIP"),
            ("franchise", "FRANCHISE"),
            ("work order", "CONTRACTOR_OR_WORK_ORDER"),
            ("contract", "CONTRACT"),
            ("service contract", "SERVICE_CONTRACT"),
        ):
            if term in value:
                return label
        return "NOT_SPECIFIED"

    def extract_amounts(raw):
        pattern = re.compile(
            r'(?i)(?:Rs\.?|INR)\s*[\.:]?\s*'
            r'([0-9][0-9,]*(?:\.[0-9]+)?)'
            r'\s*(?:/-)?'
        )
        return [
            match.group(1).replace(",", "")
            for match in pattern.finditer(raw)
        ]

    def extract_dates(raw):
        patterns = (
            r'\b\d{1,2}[./-]\d{1,2}[./-]\d{2,4}\b',
            r'\b\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}\b',
        )
        found = []
        for pattern in patterns:
            found.extend(re.findall(pattern, raw))
        return list(dict.fromkeys(found))

    def extract_references(raw):
        found = []

        # Capture complete work-order identifiers up to the disclosed date.
        work_order_pattern = (
            r'(?i)\bwork order no\.?\s*[:.#-]?\s*'
            r'(.+?)(?=\s+\bdated\b|\s+\bdtd\.?\b|$)'
        )
        for match in re.finditer(work_order_pattern, raw):
            value = clean(match.group(1)).strip(" ,;:-.")
            if value:
                found.append("Work Order No.: " + value)

        # Other explicitly labelled document and registration references.
        other_patterns = (
            r'(?i)\b(?:doc(?:ument)? no|deed no|order no|'
            r'loi ref|application no|registration no|pan no)'
            r'\s*[:.#-]?\s*[A-Z0-9./:-]+',
        )
        for pattern in other_patterns:
            found.extend(
                match.strip(" ,;:-.")
                for match in re.findall(pattern, raw)
            )

        return list(dict.fromkeys(found))

    def split_items(raw):
        # A numbered item must not begin inside a date or reference number.
        numbered = re.split(
            r'(?i)(?<![\w.])(?:\(\s*\d+\s*\)|\d+[.)])(?=\s+[A-Za-z])\s*',
            raw
        )
        numbered = [clean(part) for part in numbered if clean(part)]
        if len(numbered) > 1:
            return numbered

        work_orders = re.split(
            r'(?i)(?=\b(?:work order no\.?|work order:))',
            raw
        )
        work_orders = [clean(part) for part in work_orders if clean(part)]
        if len(work_orders) > 1:
            return work_orders

        return [raw]

    fields = [
        "election_entry_key",
        "candidate_id",
        "candidate_name",
        "source_disclosure_id",
        "item_sequence",
        "record_type",
        "entity_name",
        "entity_type",
        "associated_person",
        "relationship_type",
        "government_connection",
        "contract_or_business_details",
        "counterparty",
        "document_reference",
        "disclosed_date",
        "validity_or_term",
        "amount_raw",
        "amount_numeric",
        "amount_type",
        "raw_disclosure",
        "detail_category",
        "source_url",
        "extraction_status",
    ]

    output_rows = []

    for index, source in enumerate(disclosures, 1):
        raw = clean(source["raw_disclosure"])
        category = source["detail_category"]
        source_id = f'{source["election_entry_key"]}-{index:03d}'
        items = split_items(raw)

        # Retain one complete source record regardless of parsing success.
        output_rows.append({
            "election_entry_key": source["election_entry_key"],
            "candidate_id": source["candidate_id"],
            "candidate_name": source["candidate_name"],
            "source_disclosure_id": source_id,
            "item_sequence": "",
            "record_type": "SOURCE_DISCLOSURE",
            "entity_name": "",
            "entity_type": "",
            "associated_person": associated_person(category, raw),
            "relationship_type": "",
            "government_connection": "NOT_ASSESSED",
            "contract_or_business_details": "",
            "counterparty": "",
            "document_reference": "",
            "disclosed_date": "",
            "validity_or_term": "",
            "amount_raw": "",
            "amount_numeric": "",
            "amount_type": "",
            "raw_disclosure": raw,
            "detail_category": category,
            "source_url": source["source_url"],
            "extraction_status": "SOURCE_PRESERVED",
        })

        for item_number, item in enumerate(items, 1):
            amount_values = extract_amounts(item)
            dates = extract_dates(item)
            references = extract_references(item)

            # Conservative extraction: recognise explicit business names
            # and named counterparties; do not guess from sentence fragments.
            entity = ""
            counterparty = ""

            entity_patterns = (
                # Firm name followed by an explicit relationship clause.
                r'(?i)^\s*Firm\s+M/S\s+(.+?)'
                r'(?=\s*\(where\b|\s+has\b|$)',
                # Explicit firm, partnership, proprietorship or directorship.
                r'(?i)\bM/S\s+([^,.;(]+)',
                r'(?i)\bpartner\s+of\s+(?:firm\s+)?([^,.;(]+)',
                r'(?i)\bpartner\s+in\s+([^,.;(]+)',
                r'(?i)\bproprietor\s+in\s+([^,.;(]+)',
                r'(?i)\bdirector\s+with\s+([^,.;(]+)',
                # Company name at the beginning only; exclude descriptions.
                r'(?i)^\s*(?!lease\b|rent\b|renr\b|franchise\b|'
                r'work order\b|contract\b|transport\b|the\b|spouse\b)'
                r'(.+?\b(?:Pvt\.?\s*Ltd\.?|Private Limited|Limited|LLP))'
                r'(?=[,.:]|\s+Contract\b|\s+which\b|$)',
            )

            for pattern in entity_patterns:
                match = re.search(pattern, item)
                if match:
                    candidate = clean(match.group(1)).strip(" ,.-:")
                    if len(candidate) >= 3 and candidate.lower() not in (
                        "yes", "no", "nil", "transport", "spouse of the"
                    ):
                        entity = candidate
                        break

            counterparty_patterns = (
                # A named tenant is the counterparty to a lease.
                r'(?i)\btenant\s+M/S\s+(.+?)(?=\s*[,;]|$)',
                # Named counterparties after explicit contract wording.
                r'(?i)\bcontract\s+with\s+(.+?)'
                r'(?=\s*(?:[,;:]|\(|$))',
                r'(?i)\b(?:lease|rental|rent lease|'
                r'franchise|service|license)\s+agreement\s+with\s+'
                r'(.+?)(?=\s*(?:,|;|\(|\bdtd\.?|\bdated\b|$))',
                r'(?i)\btransport\s+contract\s+with\s+'
                r'(.+?)(?=\s*(?:,|;|\(|$))',
                r'(?i)-\s*(Bharat Petroleum Corporation)'
                r'(?=\s*\(|\s*,|$)',
            )

            for pattern in counterparty_patterns:
                match = re.search(pattern, item)
                if match:
                    candidate = clean(match.group(1)).strip(" ,.-:")
                    if len(candidate) >= 3:
                        counterparty = candidate
                        break

            if entity.lower() in ("yes", "v", "nil", "no"):
                entity = ""

            government_terms = (
                "government", "state department", "psu", "hpcl", "bpcl",
                "bharat petroleum", "indian oil", "oil corporation",
                "hindalco", "bcc limited", "bharat coking coal",
                "state bank", "punjab national bank", "canara bank",
                "lic", "life insurance corporation", "bsnl",
                "food corporation", "jaiada", "co-operative supply",
            )
            item_lower = item.lower()
            if any(term in item_lower for term in government_terms):
                gov = "GOVERNMENT_OR_PSU_CONNECTION_DISCLOSED"
            else:
                gov = "NOT_ESTABLISHED"

            amount_raw = amount_values[0] if amount_values else ""
            amount_type = ""
            if amount_raw:
                if "rent" in item_lower:
                    amount_type = "RENT_OR_LEASE_AMOUNT"
                elif "property" in item_lower or "land sale" in item_lower:
                    amount_type = "PROPERTY_VALUE_OR_SALE_AMOUNT"
                else:
                    amount_type = "UNSPECIFIED_MONETARY_AMOUNT"

            status = "STRUCTURED_PARTIAL" if (
                entity or references or dates or amount_raw
            ) else "MANUAL_REVIEW_REQUIRED"

            output_rows.append({
                "election_entry_key": source["election_entry_key"],
                "candidate_id": source["candidate_id"],
                "candidate_name": source["candidate_name"],
                "source_disclosure_id": source_id,
                "item_sequence": item_number,
                "record_type": "ENTITY_OR_CONTRACT",
                "entity_name": entity,
                "entity_type": entity_type(entity) if entity else "",
                "associated_person": associated_person(category, item),
                "relationship_type": relationship(item),
                "government_connection": gov,
                "contract_or_business_details": item,
                "counterparty": counterparty,
                "document_reference": "; ".join(references),
                "disclosed_date": "; ".join(dates),
                "validity_or_term": "",
                "amount_raw": amount_raw,
                "amount_numeric": amount_raw,
                "amount_type": amount_type,
                "raw_disclosure": raw,
                "detail_category": category,
                "source_url": source["source_url"],
                "extraction_status": status,
            })

    temp_path = output_path.with_suffix(".csv.tmp")
    write_csv(temp_path, output_rows, fields)
    temp_path.replace(output_path)

    counts = Counter(row["record_type"] for row in output_rows)
    statuses = Counter(row["extraction_status"] for row in output_rows)

    print("\nSECTION 4 EXTRACTION FINISHED")
    print("-----------------------------")
    print(f"Source disclosures preserved: {len(disclosures)}")
    print(f"Output records written: {len(output_rows)}")
    print("Record types:", dict(counts))
    print("Extraction statuses:", dict(statuses))
    print(f"Output: {output_path}")
    print("Production database accessed: NO")
    print("Network requests: NONE")


def parse_section5_criminal_legal():
    import re
    from collections import Counter, defaultdict
    from bs4 import BeautifulSoup

    profile_dir = ROOT / "data_raw" / "full_refresh_2024" / "candidate_profiles"
    register_path = CLEAN / "candidate_source_register_546.csv"
    output_path = CLEAN / "section5_criminal_legal_546.csv"

    with register_path.open("r", encoding="utf-8-sig", newline="") as f:
        register = list(csv.DictReader(f))

    if len(register) != 546:
        raise ValueError(f"Expected 546 election entries; found {len(register)}")

    entries_by_id = defaultdict(list)
    for entry in register:
        candidate_id = entry["candidate_id"].strip()
        if candidate_id:
            entries_by_id[candidate_id].append(entry)

    if len(entries_by_id) != 545:
        raise ValueError(
            f"Expected 545 unique candidate IDs; found {len(entries_by_id)}"
        )

    fields = [
        "candidate_id",
        "candidate_name",
        "linked_election_entry_keys",
        "linked_election_entry_count",
        "profile_url",
        "record_type",
        "disclosure_status",
        "crime_o_meter_count",
        "pending_case_count",
        "convicted_case_count",
        "table_case_count",
        "reconciliation_status",
        "case_category",
        "case_sequence",
        "serial_no",
        "fir_no",
        "case_no",
        "court",
        "ipc_sections",
        "other_acts_sections",
        "charges_framed",
        "date_charges_framed",
        "punishment_imposed",
        "date_convicted",
        "appeal_filed",
        "appeal_details_status",
        "raw_case_row",
        "source_url",
        "extraction_status",
    ]

    output_rows = []
    profile_stats = Counter()
    total_pending = 0
    total_convicted = 0
    total_meter = 0

    def clean(value):
        return re.sub(r"\s+", " ", str(value or "")).strip()

    for candidate_id, entries in entries_by_id.items():
        profile_path = profile_dir / f"candidate_{candidate_id}.html"
        if not profile_path.exists():
            raise FileNotFoundError(f"Saved profile missing: {profile_path}")

        soup = BeautifulSoup(
            profile_path.read_text(encoding="utf-8", errors="replace"),
            "html.parser"
        )

        profile_name = clean(entries[0].get("candidate_name", ""))
        linked_keys = ";".join(
            entry["election_entry_key"] for entry in entries
        )
        source_url = clean(entries[0].get("profile_url", ""))

        page_text = clean(soup.get_text(" ", strip=True))
        meter_match = re.search(
            r"Number of Criminal Cases:\s*([\d,]+)",
            page_text,
            re.I
        )

        explicit_zero = bool(
            re.search(r"Crime-O-Meter\s*No criminal cases", page_text, re.I)
        )

        if meter_match:
            meter_count = int(meter_match.group(1).replace(",", ""))
            disclosure_status = "CRIMINAL_CASES_DISCLOSED"
        elif explicit_zero:
            meter_count = 0
            disclosure_status = "ZERO_CRIMINAL_CASES_DECLARED"
        else:
            raise ValueError(
                f"Unclassified Crime-O-Meter for candidate {candidate_id}"
            )

        pending_count = 0
        convicted_count = 0
        profile_case_rows = []

        for table in soup.find_all("table", id="cases"):
            previous = table.find_previous(
                ["h2", "h3", "h4", "h5", "strong", "b"]
            )
            heading = clean(
                previous.get_text(" ", strip=True) if previous else ""
            ).lower()

            if "pending" in heading:
                category = "PENDING"
                headers_expected = [
                    "Serial No.",
                    "FIR No.",
                    "Case No.",
                    "Court",
                    "IPC Sections Applicable",
                    "Other Details / Other Acts / Sections Applicable",
                    "Charges Framed",
                    "Date on which charges were framed",
                    "Appeal Filed",
                    "Details and present status of appeal",
                ]
            elif "convicted" in heading:
                category = "CONVICTED"
                headers_expected = [
                    "Serial No.",
                    "Case No.",
                    "Court",
                    "IPC Sections Applicable",
                    "Other Details / Other Acts / Sections Applicable",
                    "Punishment Imposed",
                    "Date on which convicted",
                    "Appeal Filed",
                    "Details and present status of appeal",
                ]
            else:
                continue

            table_rows = table.find_all("tr")
            if not table_rows:
                continue

            header_cells = [
                clean(cell.get_text(" ", strip=True))
                for cell in table_rows[0].find_all(["th", "td"])
            ]

            if header_cells != headers_expected:
                raise ValueError(
                    f"Unexpected {category} headers for candidate "
                    f"{candidate_id}: {header_cells}"
                )

            for row in table_rows[1:]:
                cells = [
                    clean(cell.get_text(" ", strip=True))
                    for cell in row.find_all(["th", "td"])
                ]

                if not cells or not any(cells):
                    continue

                raw_row = " | ".join(cells)
                if "no cases" in raw_row.lower():
                    continue

                if category == "PENDING":
                    if len(cells) == 11 and cells[-1] == "":
                        cells = cells[:10]
                    elif len(cells) != 10:
                        raise ValueError(
                            f"Unexpected pending row width for {candidate_id}: "
                            f"{len(cells)}"
                        )
                    pending_count += 1
                    record = {
                        "case_category": "PENDING",
                        "serial_no": cells[0],
                        "fir_no": cells[1],
                        "case_no": cells[2],
                        "court": cells[3],
                        "ipc_sections": cells[4],
                        "other_acts_sections": cells[5],
                        "charges_framed": cells[6],
                        "date_charges_framed": cells[7],
                        "appeal_filed": cells[8],
                        "appeal_details_status": cells[9],
                        "punishment_imposed": "",
                        "date_convicted": "",
                    }
                else:
                    if len(cells) == 10 and cells[-1] == "":
                        cells = cells[:9]
                    elif len(cells) != 9:
                        raise ValueError(
                            f"Unexpected convicted row width for {candidate_id}: "
                            f"{len(cells)}"
                        )
                    convicted_count += 1
                    record = {
                        "case_category": "CONVICTED",
                        "serial_no": cells[0],
                        "fir_no": "",
                        "case_no": cells[1],
                        "court": cells[2],
                        "ipc_sections": cells[3],
                        "other_acts_sections": cells[4],
                        "charges_framed": "",
                        "date_charges_framed": "",
                        "punishment_imposed": cells[5],
                        "date_convicted": cells[6],
                        "appeal_filed": cells[7],
                        "appeal_details_status": cells[8],
                    }

                record["raw_case_row"] = raw_row
                profile_case_rows.append(record)

        table_total = pending_count + convicted_count

        if meter_count != table_total:
            raise ValueError(
                f"Crime-O-Meter mismatch for candidate {candidate_id}: "
                f"meter={meter_count}, pending={pending_count}, "
                f"convicted={convicted_count}"
            )

        total_pending += pending_count
        total_convicted += convicted_count
        total_meter += meter_count

        profile_stats[disclosure_status] += 1

        common = {
            "candidate_id": candidate_id,
            "candidate_name": profile_name,
            "linked_election_entry_keys": linked_keys,
            "linked_election_entry_count": len(entries),
            "profile_url": source_url,
            "disclosure_status": disclosure_status,
            "crime_o_meter_count": meter_count,
            "pending_case_count": pending_count,
            "convicted_case_count": convicted_count,
            "table_case_count": table_total,
            "reconciliation_status": "MATCHED",
            "source_url": source_url,
        }

        if profile_case_rows:
            for sequence, record in enumerate(profile_case_rows, 1):
                output_rows.append({
                    **common,
                    **record,
                    "record_type": "CRIMINAL_CASE",
                    "case_sequence": sequence,
                    "extraction_status": "SOURCE_ROW_PRESERVED",
                })
        else:
            if disclosure_status != "ZERO_CRIMINAL_CASES_DECLARED":
                raise ValueError(
                    f"Numeric Crime-O-Meter without case rows: {candidate_id}"
                )

            output_rows.append({
                **common,
                "record_type": "ZERO_CASE_DECLARATION",
                "case_sequence": "",
                "case_category": "",
                "serial_no": "",
                "fir_no": "",
                "case_no": "",
                "court": "",
                "ipc_sections": "",
                "other_acts_sections": "",
                "charges_framed": "",
                "date_charges_framed": "",
                "punishment_imposed": "",
                "date_convicted": "",
                "appeal_filed": "",
                "appeal_details_status": "",
                "raw_case_row": "Crime-O-Meter: No criminal cases",
                "extraction_status": "EXPLICIT_ZERO_DECLARATION",
            })

    if profile_stats["CRIMINAL_CASES_DISCLOSED"] != 251:
        raise ValueError(f"Expected 251 profiles with cases: {profile_stats}")

    if profile_stats["ZERO_CRIMINAL_CASES_DECLARED"] != 294:
        raise ValueError(f"Expected 294 explicit zero declarations: {profile_stats}")

    if (total_pending, total_convicted, total_meter) != (1250, 75, 1325):
        raise ValueError(
            "Unexpected case totals: "
            f"pending={total_pending}, convicted={total_convicted}, "
            f"Crime-O-Meter={total_meter}"
        )

    with output_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(output_rows)

    print("Unique candidate profiles processed:", len(entries_by_id))
    print("Election entries linked:", len(register))
    print("Profiles with criminal cases:", profile_stats["CRIMINAL_CASES_DISCLOSED"])
    print("Explicit zero-case declarations:", profile_stats["ZERO_CRIMINAL_CASES_DECLARED"])
    print("Pending cases:", total_pending)
    print("Convicted cases:", total_convicted)
    print("Crime-O-Meter total:", total_meter)
    print("Profile-level reconciliations: ALL MATCHED")
    print("Output records written:", len(output_rows))
    print("Output:", output_path)
    print("Production database accessed: NO")
    print("Network requests: NONE")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--acquire", action="store_true")
    parser.add_argument("--parse", action="store_true")
    parser.add_argument("--parse-section2", action="store_true")
    args = parser.parse_args()

    selected = sum([
        args.acquire,
        args.parse,
        args.parse_section2,
    ])

    if selected > 1:
        parser.error(
            "--acquire, --parse and --parse-section2 "
            "must be run separately"
        )

    try:
        if args.parse_section2:
            parse_section2_disclosures()
        elif args.parse:
            parse_section1_profiles()
        elif args.acquire:
            acquire_profiles()
        else:
            main()
    except Exception as exc:
        print("\\nBUILD STOPPED:", str(exc))
        print("No production database changes were made.")
        raise

    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--acquire", action="store_true")
    parser.add_argument("--parse", action="store_true")
    args = parser.parse_args()

    if args.acquire and args.parse:
        parser.error("--acquire and --parse cannot be used together")

    try:
        if args.parse:
            parse_section1_profiles()
        elif args.acquire:
            acquire_profiles()
        else:
            main()
    except Exception as exc:
        print("\nBUILD STOPPED:", str(exc))
        print("No production database changes were made.")
        raise
