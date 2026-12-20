import streamlit as st
import pandas as pd
import json
import time

from data import (
    get_dashboard_metrics,
    get_party_candidate_counts,
    get_filter_options,
    search_candidates,
    get_candidate_profile,
    get_candidate_entries,
    get_candidate_wealth,
    get_candidate_relationships,
    get_candidate_business,
    get_candidate_criminal_legal,
)

import data as data_module
import inspect

print(
    f"[MODULE-PERF] data_module_file={data_module.__file__}",
    flush=True,
)

print(
    f"[MODULE-PERF] db_perf_logger_present="
    f"{'[DB-PERF]' in inspect.getsource(data_module._fetch_query)}",
    flush=True,
)


st.set_page_config(
    page_title="BHARAT PEP INTELLIGENCE",
    page_icon="????",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown("""
<style>
    :root {
        --navy: #183B5B;
        --navy-deep: #102D49;
        --blue: #3976A8;
        --teal: #267D78;
        --gold: #A87932;
        --ink: #26394B;
        --muted: #526A80;
        --border: #C6D5E3;
    }

    [data-testid="stAppViewContainer"] {
        background: #F5F7FA;
    }

    [data-testid="stHeader"] {
        background: rgba(245, 247, 250, 0.96);
    }

    [data-testid="stSidebar"] {
        background: #E6EEF6;
        border-right: 1px solid #C8D7E5;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }

    h1, h2, h3 {
        color: var(--navy-deep);
        letter-spacing: -0.02em;
    }

    h1 { font-weight: 750; }
    h2, h3 { font-weight: 700; }

    .project-kicker {
        color: var(--gold);
        font-size: 0.78rem;
        font-weight: 750;
        letter-spacing: 0.15em;
        text-transform: uppercase;
    }

    .project-subtitle {
        color: #526A80;
        font-size: 1.02rem;
        margin-top: -0.5rem;
    }

    .section-intro {
        color: #526A80;
        font-size: 0.9rem;
    }

    .coverage-panel {
        background: #DCEAF6;
        border: 1px solid #AFC7DC;
        border-left: 5px solid #3976A8;
        border-radius: 9px;
        padding: 15px 18px;
        box-shadow: 0 2px 7px rgba(24, 59, 91, 0.08);
    }

    .coverage-heading {
        color: #183B5B;
        font-size: 0.78rem;
        font-weight: 800;
        letter-spacing: 0.09em;
        margin-bottom: 6px;
    }

    .coverage-main {
        color: #18334D;
        font-size: 0.96rem;
    }

    .coverage-note {
        color: #425D75;
        font-size: 0.84rem;
        margin-top: 6px;
    }

    div[data-testid="stMetric"] {
        background: #E3EDF6;
        border: 1px solid #C2D3E2;
        padding: 18px;
        border-radius: 12px;
        min-height: 112px;
    }

    div[data-testid="stMetricLabel"] {
        color: #425D75;
        font-weight: 700;
    }

    div[data-testid="stMetricValue"] {
        color: #183B5B;
        font-weight: 750;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-color: #C6D5E3;
        border-radius: 13px;
    }

    div[data-testid="stButton"] > button,
    div[data-testid="stLinkButton"] > a {
        border: 1px solid #AFC4D7;
        border-radius: 9px;
        background: #E1EBF4;
        color: #183B5B;
        font-weight: 700;
    }

    div[data-testid="stButton"] > button:hover,
    div[data-testid="stLinkButton"] > a:hover {
        background: #CFDFED;
        border-color: #7198B8;
        color: #102D49;
    }

    div[data-testid="stCaptionContainer"] {
        color: #526A80;
    }

    .candidate-name {
        color: #102D49;
        font-size: 1.45rem;
        font-weight: 800;
        line-height: 1.3;
        margin-bottom: 5px;
    }

    .candidate-id {
        color: #526A80;
        font-size: 0.88rem;
        font-weight: 600;
        margin-bottom: 10px;
    }

    .candidate-meta {
        color: #304B63;
        font-size: 0.94rem;
        line-height: 1.55;
    }
    /* Candidate disclosure tab headings - Streamlit 1.59+ */
    [data-testid="stTab"] p {
        color: #26394B !important;
        font-size: 1rem !important;
        font-weight: 700 !important;
    }
</style>
""", unsafe_allow_html=True)


def format_source_approximation(value):
    """Standardise source approximation notation without changing its meaning."""
    import re

    text = str(value)
    return re.sub(
        r"(~\\s*)?(\\d[\\d,]*)\\s*(Lacs?|Lakh|Crore)\\s*\\+",
        lambda match: (
            f"{'~ ' if match.group(1) else ''}"
            f"{match.group(2)} {match.group(3)} (+)"
        ),
        text,
        flags=re.IGNORECASE,
    )

def render_wrapped_table(frame):
    """Render a full-width table with wrapped text and no horizontal scrolling."""
    if frame is None or frame.empty:
        return

    import html

    columns = list(frame.columns)
    parts = [
        '<div style="width:100%; max-width:100%; overflow:visible;">',
        '<table style="width:100%; table-layout:fixed; '
        'border-collapse:collapse; font-size:0.91rem;">',
        '<thead><tr>',
    ]

    for column in columns:
        parts.append(
            '<th style="text-align:left; padding:10px 12px; '
            'background:#183B5B; color:white; font-weight:600; '
            'border:1px solid #d7e0e8; white-space:normal; '
            'overflow-wrap:anywhere; word-break:normal;">'
            + html.escape(str(column))
            + '</th>'
        )

    parts.append('</tr></thead><tbody>')

    for row_index, row in enumerate(frame.itertuples(index=False, name=None)):
        background = "#f3f6f9" if row_index % 2 == 0 else "#ffffff"
        parts.append('<tr>')

        for value in row:
            display = "" if pd.isna(value) else str(value)
            parts.append(
                f'<td style="vertical-align:top; padding:10px 12px; '
                f'background:{background}; color:#26394B; '
                'border:1px solid #d7e0e8; white-space:normal; '
                'overflow-wrap:anywhere; word-break:normal; '
                'line-height:1.5;">'
                + html.escape(format_source_approximation(display))
                + '</td>'
            )

        parts.append('</tr>')

    parts.append('</tbody></table></div>')
    st.markdown(''.join(parts), unsafe_allow_html=True)


def show_records(records, columns, section_name):
    if not records:
        st.info(f"No {section_name.lower()} records are available.")
        return

    frame = pd.DataFrame(records)

    visible_columns = [c for c in columns if c in frame.columns]
    if visible_columns:
        render_wrapped_table(frame[visible_columns])

    with st.expander("View original disclosure text and source references"):
        for index, record in enumerate(records, start=1):
            with st.container(border=True):
                st.caption(f"Disclosure record {index}")

                raw = (
                    record.get("raw_disclosure")
                    or record.get("item_raw_disclosure")
                    or record.get("source_disclosure")
                    or record.get("raw_case_row")
                )

                if raw:
                    st.text(raw)

                source = (
                    record.get("source_url")
                    or record.get("item_source_url")
                )

                if source:
                    st.markdown(f"[Open original source]({source})")

                status = (
                    record.get("disclosure_status")
                    or record.get("extraction_status")
                )

                if status:
                    st.caption(f"Record status: {status}")


def _timed_call(label, function, *args, **kwargs):
    started = time.perf_counter()
    try:
        return function(*args, **kwargs)
    finally:
        elapsed_ms = (time.perf_counter() - started) * 1000
        print(f"[APP-PERF] {label} elapsed_ms={elapsed_ms:.1f}", flush=True)


def render_candidate(candidate_pk):
    profile = _timed_call('profile_header_query', get_candidate_profile, candidate_pk)

    if not profile:
        st.error("Candidate profile could not be retrieved.")
        return

    entries = _timed_call('profile_entries_query', get_candidate_entries, candidate_pk)
    wealth_records = _timed_call('profile_wealth_query', get_candidate_wealth, candidate_pk)
    criminal_records = _timed_call('profile_criminal_query', get_candidate_criminal_legal, candidate_pk)

    def format_declared_amount(record_type):
        records = [
            record for record in wealth_records
            if record.get("record_type") == record_type
        ]

        explicit_nil = any(
            str(record.get("amount_raw") or "").strip().casefold() == "nil"
            for record in records
        )

        matching = [
            record for record in records
            if record.get("disclosure_status") == "VALUE_EXTRACTED"
            and record.get("amount_numeric") is not None
        ]

        distinct_values = {
            float(record["amount_numeric"]) for record in matching
        }

        if explicit_nil and distinct_values:
            return "See financial disclosures"

        if explicit_nil:
            return "Nil"

        if not distinct_values:
            return "Information unavailable"

        if len(distinct_values) > 1:
            return "See financial disclosures"

        amount = next(iter(distinct_values))

        if abs(amount) >= 10_000_000:
            return f"INR {amount / 10_000_000:,.2f} Cr"
        if abs(amount) >= 100_000:
            return f"INR {amount / 100_000:,.2f} lakh"
        return f"INR {amount:,.0f}"

    case_records = [
        record for record in criminal_records
        if record.get("record_type") == "CRIMINAL_CASE"
    ]

    zero_declarations = [
        record for record in criminal_records
        if record.get("record_type") == "ZERO_CASE_DECLARATION"
    ]

    if case_records:
        def consistent_candidate_total(field):
            values = set()
            for record in case_records:
                value = record.get(field)
                if value is not None:
                    try:
                        values.add(int(value))
                    except (TypeError, ValueError):
                        return None
            return next(iter(values)) if len(values) == 1 else None

        reported_cases = consistent_candidate_total("crime_o_meter_count")
        pending_cases = consistent_candidate_total("pending_case_count")
        convicted_cases = consistent_candidate_total("convicted_case_count")

        criminal_summary = (
            f"{reported_cases:,}" if reported_cases is not None
            else "Information unavailable"
        )
        pending_summary = (
            f"{pending_cases:,}" if pending_cases is not None
            else "Information unavailable"
        )
        convicted_summary = (
            f"{convicted_cases:,}" if convicted_cases is not None
            else "Information unavailable"
        )
    elif zero_declarations:
        criminal_summary = "0"
        pending_summary = "0"
        convicted_summary = "0"
    else:
        criminal_summary = "Information unavailable"
        pending_summary = "Information unavailable"
        convicted_summary = "Information unavailable"

    source_url = next(
        (
            entry.get("profile_url")
            for entry in entries
            if entry.get("profile_url")
            and entry["profile_url"].startswith(("https://", "http://"))
        ),
        None,
    )

    with st.container(border=True):
        photo_col, identity_col = st.columns([0.9, 4.1], gap="medium")

        with photo_col:
            photo = profile.get("photo_url")
            if photo:
                try:
                    st.image(photo, use_container_width=True)
                except Exception:
                    st.caption("Candidate photograph unavailable.")
            else:
                st.caption("Photograph unavailable.")

        with identity_col:
            name_col, election_meta_col = st.columns(
                [1.35, 2.65],
                vertical_alignment="bottom",
                gap="medium",
            )

            with name_col:
                st.markdown(
                    f'<div class="candidate-name">{profile["candidate_name"]}</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f'<div class="candidate-id">Candidate ID: '
                    f'{profile["candidate_id"]}</div>',
                    unsafe_allow_html=True,
                )

            with election_meta_col:
                if entries:
                    for entry in entries:
                        party = entry.get("party") or "Party not specified"
                        constituency = (
                            entry.get("constituency") or "Constituency unavailable"
                        )
                        state = entry.get("state") or "State unavailable"

                        st.markdown(
                            f'<div class="candidate-meta" style="'
                            f'background:#F1F5F9; padding:8px 12px; '
                            f'border-radius:9px; border-left:3px solid #D6A84F; '
                            f'line-height:1.5; margin-bottom:5px;">'
                            f'<strong>{party}</strong>'
                            f' &nbsp;&middot;&nbsp; {constituency}'
                            f' &nbsp;&middot;&nbsp; {state}'
                            f'</div>',
                            unsafe_allow_html=True,
                        )

                        election_type = entry.get("election_type")
                        if election_type:
                            election_label = {
                                "GENERAL_2024": "GENERAL ELECTION - 2024"
                            }.get(str(election_type), str(election_type))
                            st.caption(election_label)

                # Source link is displayed at the bottom of the profile summary.

            import html
            import re

            detail_rows = []

            if profile.get("age") is not None:
                detail_rows.append(
                    f"<div><strong>Age:</strong> {html.escape(str(profile['age']))}</div>"
                )

            if profile.get("education_category"):
                detail_rows.append(
                    f"<div><strong>Education:</strong> "
                    f"{html.escape(str(profile['education_category']))}</div>"
                )

            if profile.get("education_details"):
                education = str(profile["education_details"]).strip()
                education_items = re.split(
                    r",\s*(?=(?:LL\.?B\.?|LL\.?M\.?|B\.?A\.?|B\.?Sc\.?|"
                    r"B\.?Com\.?|M\.?A\.?|M\.?Sc\.?|M\.?Com\.?|"
                    r"B\.?E\.?|B\.?Tech\.?|M\.?B\.?A\.?|Ph\.?D\.?)"
                    r"(?:\s|$))",
                    education,
                    flags=re.IGNORECASE,
                )
                education_html = "; ".join(
                    html.escape(item.strip())
                    for item in education_items if item.strip()
                )
                detail_rows.append(
                    f"<div><strong>Educational qualification:</strong> "
                    f"{education_html}</div>"
                )

            if profile.get("self_profession"):
                profession = str(profile["self_profession"]).strip()
                profession_items = re.split(
                    r"(?=\s*\d+\)\s*)", profession
                )
                profession_html = "; ".join(
                    html.escape(item.strip())
                    for item in profession_items if item.strip()
                )
                detail_rows.append(
                    f"<div><strong>Profession:</strong> {profession_html}</div>"
                )

            if profile.get("spouse_profession"):
                spouse_profession = str(
                    profile["spouse_profession"]
                ).strip()
                spouse_profession_items = re.split(
                    r"(?=\s*\d+\)\s*)", spouse_profession
                )
                spouse_profession_html = "; ".join(
                    html.escape(item.strip())
                    for item in spouse_profession_items if item.strip()
                )
                detail_rows.append(
                    f"<div><strong>Spouse's occupation:</strong> "
                    f"{spouse_profession_html}</div>"
                )

            if detail_rows:
                st.markdown(
                    '<div class="candidate-details" style="line-height:1.35; margin-top:5px;">'
                    + "".join(
                        f'<div style="margin:0 0 3px 0;">{row}</div>'
                        for row in detail_rows
                    )
                    + '</div>',
                    unsafe_allow_html=True,
                )

        st.markdown("""<style>
        .candidate-name { font-size: 1.65rem !important; line-height: 1.2 !important; }
        .candidate-details { font-size: 1rem; line-height: 1.35; }
        .st-key-candidate-profile-metrics [data-testid="stMetric"] {
            padding: 0.55rem 0.7rem; min-height: 0;
        }
        .st-key-candidate-profile-metrics [data-testid="stMetricLabel"] {
            font-size: 0.82rem;
        }
        .st-key-candidate-profile-metrics [data-testid="stMetricValue"] {
            font-size: 1.45rem;
        }
        </style>""", unsafe_allow_html=True)
        with st.container(key="candidate-profile-metrics"):
            metric_cols = st.columns(3)
            metric_cols[0].metric(
                "Declared assets",
                format_declared_amount("TOTAL_DECLARED_ASSETS"),
            )
            metric_cols[1].metric(
                "Declared liabilities",
                format_declared_amount("TOTAL_DECLARED_LIABILITIES"),
            )
            metric_cols[2].metric(
                "Criminal cases reported",
                criminal_summary,
            )

            st.caption(
                f"Source-declared pending cases: {pending_summary}; "
                f"source-declared convicted cases: {convicted_summary}. "
                "A source-declared zero is not independent court verification. "
                "Pending cases and allegations do not establish guilt."
            )

        if source_url:
            st.link_button(
                "Open original affidavit / candidate profile",
                source_url,
                key=f"profile_source_{profile['candidate_id']}",
            )

    st.divider()

    wealth_tab, relationship_tab, business_tab, criminal_tab, sources_tab = (
        st.tabs([
            "Wealth & Financial Disclosures",
            "Relatives, Occupation & Income",
            "Business & Government Contracts",
            "Criminal & Legal Disclosures",
            "Sources & Methodology",
        ])
    )

    with wealth_tab:
        st.subheader("Wealth & Financial Disclosures")
        st.markdown(
            '<p class="section-intro">Financial information reproduced '
            'from the candidate\'s 2024 election affidavit hosted on MyNeta. '
            'These are source declarations and have not been independently '
            'verified.</p>',
            unsafe_allow_html=True,
        )

        records = wealth_records

        st.markdown("#### Financial summary")
        summary_col1, summary_col2 = st.columns(2)

        with summary_col1:
            st.metric(
                "Total declared assets",
                format_declared_amount("TOTAL_DECLARED_ASSETS"),
            )

        with summary_col2:
            st.metric(
                "Total declared liabilities",
                format_declared_amount("TOTAL_DECLARED_LIABILITIES"),
            )

        st.caption(
            "Figures are reproduced from the source disclosure and are "
            "not independent valuations."
        )

        relation_labels = {
            "self": "Candidate",
            "spouse": "Spouse",
            "huf": "HUF",
            "dependent1": "Dependent 1",
            "dependent2": "Dependent 2",
            "dependent3": "Dependent 3",
            "dependent4": "Dependent 4",
        }

        st.divider()
        st.markdown("#### Income tax disclosures")

        income_records = [
            record for record in records
            if record.get("record_type") == "ITR_INCOME"
            and (
                str(record.get("relation_type") or "").strip().lower()
                in ("self", "candidate", "spouse")
                or (
                    record.get("disclosure_status") in (
                        "VALUE_EXTRACTED",
                        "EXPLICIT_ZERO_FOR_FINANCIAL_YEAR",
                        "YEAR_NOT_IDENTIFIED",
                    )
                    and (
                        (
                            record.get("amount_raw") is not None
                            and str(record.get("amount_raw")).strip().lower()
                            not in ("", "none", "nil", "na", "n/a")
                        )
                        or record.get("amount_numeric") is not None
                    )
                )
            )
        ]

        declared_fys = sorted({
            str(record.get("declared_financial_year")).strip()
            for record in income_records
            if record.get("declared_financial_year")
            and str(record.get("declared_financial_year")).strip().lower()
            not in ("none", "nil", "na")
        })

        if declared_fys:
            st.caption(
                "ITR financial year recorded in the 2024 election affidavit: "
                + ", ".join(declared_fys)
            )

        income_rows = []

        for record in income_records:
            relation = str(
                record.get("relation_type") or "unspecified"
            ).lower()

            status = record.get("disclosure_status")
            amount = record.get("amount_raw")

            if status == "EXPLICIT_ZERO_FOR_FINANCIAL_YEAR":
                amount_display = "0"
            elif amount is not None and str(amount).strip():
                amount_display = str(amount)
            elif record.get("amount_numeric") is not None:
                amount_display = str(record.get("amount_numeric"))
            else:
                amount_display = "Not available"

            # The bold amount omits MyNeta's approximate denomination;
            # recover it from the complete source row when present.
            raw_disclosure = str(record.get("raw_disclosure") or "")
            import re
            approximation = re.search(
                r"~\s*(\d[\d,]*)\s*(Lacs?|Lakh|Crore)\s*\+",
                raw_disclosure,
                flags=re.IGNORECASE,
            )
            if approximation:
                amount_display += (
                    "  ~ "
                    + approximation.group(1)
                    + " "
                    + approximation.group(2)
                    + " (+)"
                )

            income_rows.append({
                "Person": relation_labels.get(
                    relation,
                    relation.replace("_", " ").title(),
                ),
                "Financial year": (
                    record.get("financial_year") or "Not identified"
                ),
                "Reported income": amount_display,
            })

        # Always show Candidate and Spouse, without inventing a value
        # when the source contains no corresponding ITR entry.
        for required_person in ("Candidate", "Spouse"):
            if not any(
                row["Person"] == required_person
                for row in income_rows
            ):
                income_rows.append({
                    "Person": required_person,
                    "Financial year": "Not identified",
                    "Reported income": "No source entry captured",
                })

        if income_rows:
            income_frame = pd.DataFrame(income_rows).drop_duplicates()
            income_frame["_person_order"] = income_frame["Person"].map({
                "Candidate": 0,
                "Spouse": 1,
                "HUF": 2,
                "Dependent 1": 3,
                "Dependent 2": 4,
                "Dependent 3": 5,
                "Dependent 4": 6,
            }).fillna(99)
            income_frame = (
                income_frame
                .sort_values(
                    ["_person_order", "Financial year"],
                    ascending=[True, False],
                )
                .drop(columns="_person_order")
            )
            render_wrapped_table(income_frame)
        else:
            st.info(
                "No year-specific income amounts could be presented "
                "from the available structured records."
            )

        def parse_detail_rows(record_type):
            parsed_rows = []

            for record in records:
                if record.get("record_type") != record_type:
                    continue

                raw = record.get("raw_disclosure")
                if not raw:
                    continue

                try:
                    cells = json.loads(raw)
                except (TypeError, ValueError):
                    continue

                if not isinstance(cells, list):
                    continue

                cells = [
                    str(value).strip() if value is not None else ""
                    for value in cells
                ]

                # Detail rows with a serial number have:
                # serial, description, six person columns, aggregate.
                # Rows without a serial number have:
                # description, six person columns, aggregate.
                if len(cells) >= 9:
                    category = cells[1]
                    person_values = cells[2:8]
                    aggregate = cells[8]
                elif len(cells) == 8:
                    category = cells[0]
                    person_values = cells[1:7]
                    aggregate = cells[7]
                else:
                    continue

                if len(person_values) != 6 or not category:
                    continue

                parsed_rows.append({
                    "category": category,
                    "person_values": person_values,
                    "aggregate": aggregate,
                })

            return parsed_rows

        person_order = [
            "Candidate",
            "Spouse",
            "HUF",
            "Dependent 1",
            "Dependent 2",
            "Dependent 3",
        ]

        def is_nil_or_empty(value):
            return str(value or "").strip().lower() in (
                "", "nil", "none"
            )

        def render_person_details(detail_rows, heading):
            display_rows = []

            for row in detail_rows:
                category = row["category"]

                for index, person in enumerate(person_order):
                    value = row["person_values"][index]

                    if is_nil_or_empty(value):
                        continue

                    display_rows.append({
                        "Person": person,
                        heading: (
                            "Total current market value (as per affidavit)"
                            if (
                                heading == "Asset category"
                                and category.strip().lower().startswith(
                                    "total current market value"
                                )
                            )
                            else category
                        ),
                        "Source-declared details": value,
                    })

            if display_rows:
                frame = pd.DataFrame(display_rows)
                frame["_person_order"] = frame["Person"].map({
                    person: index
                    for index, person in enumerate(person_order)
                })
                frame = (
                    frame
                    .sort_values(
                        ["_person_order", heading],
                        kind="stable",
                    )
                    .drop(columns="_person_order")
                )
                render_wrapped_table(frame)
            else:
                st.info(
                    "No liabilities were declared by the candidate."
                )

        def render_reported_totals(detail_rows, total_labels, heading):
            total_rows = []

            for row in detail_rows:
                category = row["category"].strip().lower()

                if not any(
                    category.startswith(label)
                    for label in total_labels
                ):
                    continue

                aggregate = row["aggregate"]

                if not is_nil_or_empty(aggregate):
                    total_rows.append({
                        "Source-reported total": (
                            "Total current market value (as per affidavit)"
                            if category.startswith("total current market value")
                            else row["category"]
                        ),
                        "Reported amount": aggregate,
                    })

            if total_rows:
                st.markdown(f"**{heading}**")
                render_wrapped_table(
                    pd.DataFrame(total_rows).drop_duplicates()
                )

        st.divider()
        st.markdown("#### Assets")

        asset_rows = parse_detail_rows("IMMOVABLE_ASSET_DETAIL")
        render_person_details(asset_rows, "Asset category")
        render_reported_totals(
            asset_rows,
            ("total current market value",),
            "Affidavit-reported asset total",
        )

        st.divider()
        st.markdown("#### Liabilities")

        liability_rows = parse_detail_rows("LIABILITY_DETAIL")
        render_person_details(liability_rows, "Liability category")
        render_reported_totals(
            liability_rows,
            (
                "grand total of liabilities",
                "grand total of all govt dues",
            ),
            "Affidavit-reported liability totals",
        )

        st.divider()
        st.markdown("#### Original source")

        if source_url:
            st.markdown(
                f"[View original election affidavit on MyNeta]({source_url})"
            )
        else:
            st.caption(
                "A direct source-profile link is not available in the "
                "captured election records."
            )

    with relationship_tab:
        st.subheader("Relatives, Occupation & Income")
        st.markdown(
            '<p class="section-intro">Source-declared information about '
            'the candidate and related persons. Occupations, income '
            'sources and contract declarations are presented separately. '
            'These disclosures are not independently verified.</p>',
            unsafe_allow_html=True,
        )

        records = get_candidate_relationships(candidate_pk)

        section_definitions = [
            ("OCCUPATION", "Occupations", "Reported professions and roles."),
            ("INCOME_SOURCE", "Income sources", "Reported sources of income; these are not necessarily income amounts."),
            ("CONTRACT_DISCLOSURE", "Contract-related declarations", "Source declarations concerning contracts or business interests."),
        ]

        status_labels = {
            "SUBSTANTIVE_DISCLOSURE": "Declared",
            "SOURCE_DECLARED_NA": "Not declared",
            "SOURCE_DECLARED_NIL": "Not declared",
            "SOURCE_DECLARED_NO": "Not declared",
            "SOURCE_DECLARED_NOT_APPLICABLE": "Not declared",
            "EMPTY_SOURCE_VALUE": "Information unavailable",
            "SOURCE_DECLARED_UNCLEAR_ABBREVIATION": "Information unavailable",
        }

        relation_labels = {
            "SELF": "Candidate",
            "CANDIDATE": "Candidate",
            "SPOUSE": "Spouse",
            "HUF": "HUF",
            "DEPENDENT": "Dependent",
            "DEPENDENT1": "Dependent 1",
            "DEPENDENT2": "Dependent 2",
            "DEPENDENT3": "Dependent 3",
            "DEPENDENT4": "Dependent 4",
        }

        if not records:
            st.info("No relationship disclosure records are available.")
        else:
            for record_type, heading, description in section_definitions:
                section_records = [
                    record for record in records
                    if record.get("record_type") == record_type
                ]

                st.markdown(f"#### {heading}")
                st.caption(description)

                if not section_records:
                    st.info(
                        f"No {heading.lower()} were recorded in the available disclosures."
                    )
                    continue

                display_rows = []
                source_urls = []

                for record in section_records:
                    relation = str(
                        record.get("relation_type") or "Not specified"
                    )
                    relation_key = relation.upper().replace(" ", "")
                    person = relation_labels.get(
                        relation_key,
                        relation.replace("_", " ").title(),
                    )

                    status = record.get("disclosure_status")
                    source_text = record.get("raw_disclosure")
                    source_url = record.get("source_url")

                    display_rows.append({
                        "Person / relationship": person,
                        "Source declaration": (
                            str(source_text)
                            if source_text not in (None, "")
                            else "No source text recorded"
                        ),
                        "Disclosure status": status_labels.get(
                            status,
                            "Information unavailable",
                        ),
                    })

                    if (
                        source_url
                        and str(source_url).startswith(("https://", "http://"))
                        and source_url not in source_urls
                    ):
                        source_urls.append(source_url)

                render_wrapped_table(pd.DataFrame(display_rows))

                if source_urls:
                    st.caption("Original disclosure sources")
                    for index, url in enumerate(source_urls, start=1):
                        st.link_button(
                            f"Open source {index}",
                            url,
                            key=(
                                f"relationship_source_{candidate_pk}_"
                                f"{record_type}_{index}"
                            ),
                        )

                st.caption(
                    f"{len(section_records)} source disclosure records."
                )
                st.divider()

    with business_tab:
        st.subheader("Business & Government Contracts")
        st.markdown(
            '<p class="section-intro">Business interests, contracts and '
            'government-related connections reported in the source disclosures. '
            'These declarations have not been independently verified.</p>',
            unsafe_allow_html=True,
        )

        records = get_candidate_business(candidate_pk)

        if not records:
            st.info("No business or contract disclosure records were captured for this candidate.")
        else:
            person_labels = {
                "CANDIDATE": "Candidate",
                "SPOUSE": "Spouse",
                "DEPENDENT": "Dependent",
                "UNSPECIFIED": "Person not specified",
            }

            relationship_labels = {
                "NOT_SPECIFIED": "Relationship not specified",
                "PARTNER": "Partner",
                "RENTAL": "Rental arrangement",
                "LEASE": "Lease",
                "CONTRACT": "Contract",
                "CONTRACTOR_OR_WORK_ORDER": "Contractor / work order",
                "SHAREHOLDER": "Shareholder",
                "DEALERSHIP": "Dealership",
                "PROPRIETOR": "Proprietor",
                "DIRECTOR": "Director",
                "FRANCHISE": "Franchise",
            }

            government_labels = {
                "GOVERNMENT_OR_PSU_CONNECTION_DISCLOSED":
                    "Government/PSU connection disclosed in source",
                "NOT_ESTABLISHED":
                    "No government/PSU connection identified in the captured record",
            }

            st.caption(
                f"{len(records)} structured disclosure records captured."
            )

            for index, record in enumerate(records, start=1):
                person = person_labels.get(
                    record.get("associated_person"),
                    "Person not specified",
                )
                relationship = relationship_labels.get(
                    record.get("relationship_type"),
                    "Relationship not specified",
                )
                government = government_labels.get(
                    record.get("government_connection"),
                    "Government connection classification unavailable",
                )

                with st.container(border=True):
                    st.markdown(f"#### Disclosure {index}")
                    st.markdown(f"**Associated person:** {person}")
                    st.markdown(f"**Relationship:** {relationship}")

                    st.caption(government)

                    details = [
                        ("Business / contract details", record.get("contract_or_business_details")),
                        ("Entity name", record.get("entity_name")),
                        ("Entity type", record.get("entity_type")),
                        ("Counterparty", record.get("counterparty")),
                        ("Amount as disclosed", record.get("amount_raw")),
                        ("Amount type", record.get("amount_type")),
                        ("Disclosed date / date mentioned", record.get("disclosed_date")),
                        ("Document reference", record.get("document_reference")),
                    ]

                    available_details = [
                        (label, str(value).strip())
                        for label, value in details
                        if value is not None and str(value).strip()
                    ]

                    if available_details:
                        for label, value in available_details:
                            st.markdown(f"**{label}**")
                            st.write(value)

                    original_disclosure = (
                        record.get("source_disclosure")
                        or record.get("item_raw_disclosure")
                    )

                    if original_disclosure:
                        with st.expander("Original source declaration"):
                            st.write(original_disclosure)

                    source_url = (
                        record.get("source_url")
                        or record.get("item_source_url")
                    )

                    if (
                        source_url
                        and str(source_url).startswith(("https://", "http://"))
                    ):
                        st.link_button(
                            "Open original source",
                            source_url,
                            key=f"business_source_{candidate_pk}_{index}",
                        )

            st.caption(
                "Information shown reflects captured source declarations. "
                "Missing structured fields do not establish that the "
                "underlying information does not exist. Government or PSU "
                "connections are not, by themselves, evidence of wrongdoing."
            )

    with criminal_tab:
        st.subheader("Criminal & Legal Disclosures")
        st.markdown(
            '<p class="section-intro">Candidate-declared criminal and '
            'legal information. Pending cases and allegations are not '
            'convictions. Missing information in a captured record is not '
            'evidence that the information does not exist.</p>',
            unsafe_allow_html=True,
        )

        records = get_candidate_criminal_legal(candidate_pk)

        if not records:
            st.info("No criminal or legal disclosure records are available in the captured source data.")
        else:
            zero_records = [
                record for record in records
                if record.get("record_type") == "ZERO_CASE_DECLARATION"
            ]
            case_records = [
                record for record in records
                if record.get("record_type") == "CRIMINAL_CASE"
            ]

            if zero_records and not case_records:
                st.success("Candidate declared zero criminal cases")
                st.caption(
                    "Based on the candidate's declaration in the source affidavit. "
                    "This platform has not independently verified the declaration "
                    "against court records."
                )
                for record in zero_records:
                    raw = record.get("raw_case_row")
                    if raw:
                        st.text(raw)
                    source_url = record.get("source_url")
                    if source_url:
                        st.markdown(f"[Open original source]({source_url})")

            elif case_records:
                st.markdown("### Candidate disclosed criminal cases")
                st.caption(
                    "Candidate-level counts are repeated across case rows. "
                    "They are displayed once and are not summed across records."
                )

                summary_fields = [
                    ("crime_o_meter_count", "Reported cases"),
                    ("pending_case_count", "Pending cases"),
                    ("convicted_case_count", "Convicted cases"),
                ]
                columns = st.columns(3)
                for column, (field, label) in zip(columns, summary_fields):
                    values = {
                        record.get(field) for record in case_records
                        if record.get(field) is not None
                    }
                    with column:
                        if len(values) == 1:
                            st.metric(label, next(iter(values)))
                        elif len(values) > 1:
                            st.metric(label, "Inconsistent")
                            st.caption("Conflicting values in captured records")
                        else:
                            st.metric(label, "Unavailable")

                selected_status = st.selectbox(
                    "Filter by case status",
                    ["All statuses", "Pending", "Convicted", "Other / unclassified"],
                    key="criminal_case_status_filter",
                )
                search_term = st.text_input(
                    "Search case number, FIR, court or legal provision",
                    key="criminal_case_search",
                    placeholder="Enter a case number, police station or section",
                ).strip().casefold()

                filtered_records = []
                for record in case_records:
                    category = str(record.get("case_category") or "").upper()
                    if selected_status == "Pending" and category != "PENDING":
                        continue
                    if selected_status == "Convicted" and category != "CONVICTED":
                        continue
                    if selected_status == "Other / unclassified" and category in {"PENDING", "CONVICTED"}:
                        continue

                    searchable = " ".join(
                        str(record.get(field) or "")
                        for field in (
                            "serial_no", "fir_no", "case_no", "court",
                            "ipc_sections", "other_acts_sections", "raw_case_row"
                        )
                    ).casefold()
                    if search_term and search_term not in searchable:
                        continue
                    filtered_records.append(record)

                st.caption(
                    f"Showing {len(filtered_records)} of "
                    f"{len(case_records)} captured case records."
                )

                def case_status_label(record):
                    category = str(record.get("case_category") or "").upper()
                    if category == "PENDING":
                        return "Pending"
                    if category == "CONVICTED":
                        return "Convicted"
                    return "Not classified"

                def case_sequence_label(record):
                    return str(
                        record.get("case_sequence")
                        or record.get("serial_no")
                        or "Unnumbered"
                    )

                if filtered_records:
                    register_rows = []
                    selector_labels = []
                    for record in filtered_records:
                        sequence = case_sequence_label(record)
                        status = case_status_label(record)
                        fir = record.get("fir_no") or "Not captured"
                        provisions = " | ".join(
                            str(record.get(field)).strip()
                            for field in ("ipc_sections", "other_acts_sections")
                            if record.get(field) is not None
                            and str(record.get(field)).strip()
                        ) or "Not captured"

                        register_rows.append({
                            "Case": sequence,
                            "Status": status,
                            "FIR / Crime number": fir,
                            "Legal provisions": provisions,
                        })
                        selector_labels.append(
                            f"Case {sequence} | {status} | {fir}"
                        )

                    render_wrapped_table(pd.DataFrame(register_rows))

                    selected_index = st.selectbox(
                        "Open case details",
                        options=list(range(len(filtered_records))),
                        format_func=lambda index: selector_labels[index],
                        key="criminal_case_detail_selector",
                    )
                    record = filtered_records[selected_index]
                    category = str(record.get("case_category") or "").upper()

                    detail_fields = [
                        ("FIR / Crime number", "fir_no"),
                        ("Case number", "case_no"),
                        ("Court", "court"),
                        ("IPC sections", "ipc_sections"),
                        ("Other Acts / provisions", "other_acts_sections"),
                        ("Charges framed", "charges_framed"),
                        ("Date charges framed", "date_charges_framed"),
                        ("Appeal filed", "appeal_filed"),
                        ("Appeal details", "appeal_details_status"),
                    ]
                    if category == "CONVICTED":
                        detail_fields.extend([
                            ("Date of conviction", "date_convicted"),
                            ("Punishment imposed", "punishment_imposed"),
                        ])

                    detail_rows = [
                        {
                            "Field": label,
                            "Captured disclosure": str(record[field]).strip(),
                        }
                        for label, field in detail_fields
                        if record.get(field) is not None
                        and str(record.get(field)).strip()
                    ]

                    st.markdown("**Selected case details**")
                    if detail_rows:
                        render_wrapped_table(pd.DataFrame(detail_rows))
                    else:
                        st.caption("No additional case details were captured.")

                    with st.expander("View original source disclosure"):
                        raw = record.get("raw_case_row")
                        if raw:
                            st.text(raw)
                        else:
                            st.info("No original case-row text was captured.")
                        source_url = record.get("source_url")
                        if source_url:
                            st.markdown(f"[Open original source]({source_url})")
                        else:
                            st.caption("No source URL was captured for this record.")
                else:
                    st.info("No case records match the selected filters.")

                if zero_records:
                    with st.expander("Additional zero-case declaration records"):
                        for record in zero_records:
                            st.write("Candidate declared zero criminal cases")
                            raw = record.get("raw_case_row")
                            if raw:
                                st.text(raw)
                            source_url = record.get("source_url")
                            if source_url:
                                st.markdown(f"[Open original source]({source_url})")

                st.caption(
                    "Based on the candidate's declaration in the source affidavit. "
                    "This platform has not independently verified the declaration "
                    "against court records. Pending cases and allegations are not "
                    "convictions. Statutory provisions are reproduced from captured "
                    "source records and are not findings of guilt."
                )
            else:
                st.info(
                    "The captured records do not contain a recognized criminal-case "
                    "or zero-case declaration category. No conclusion is drawn from "
                    "the absence of those records."
                )

    with sources_tab:
        st.subheader("Sources & Verification")

        st.write(
            "This section explains the public sources, collection approach, "
            "evidence traceability and limitations of BHARAT PEP INTELLIGENCE."
        )

        st.markdown("#### Research scope")
        st.write(
            "The source register contains 543 general-election entries and "
            "3 separately registered bye-election entries for the 2024 Lok Sabha "
            "research scope. Profile URLs were not established in the source "
            "register for the three bye-election entries. Source availability "
            "therefore varies by election entry and disclosure category."
        )

        st.markdown("#### Source basis")
        st.markdown(
            "The project uses publicly accessible 2024 Lok Sabha candidate "
            "profiles and affidavit-disclosure information published by "
            "[MyNeta](https://myneta.info/), a secondary public-information source. "
            "For general-election entries, profile URLs are associated with "
            "confirmed candidate-ID matches and available baseline URLs. "
            "Suggested candidate IDs alone are not treated as confirmed matches."
        )
        st.write(
            "MyNeta information is not a substitute for original election "
            "affidavits, authoritative government records or court documents."
        )

        st.markdown("#### Collection and extraction")
        st.write(
            "Python-based retrieval and HTML parsing are used to organise "
            "available source disclosures into four categories:"
        )
        st.markdown(
            "- Income and financial disclosures.\n"
            "- Criminal and legal disclosures.\n"
            "- Occupation and sources of income.\n"
            "- Business and government-contract disclosures."
        )
        st.write(
            "Extracted information is structured for review while retaining "
            "relevant source wording and context where available."
        )

        st.markdown("#### Evidence traceability")
        st.write(
            "Source profile URLs and relevant original disclosure text are "
            "retained alongside structured disclosure records where available. "
            "This allows an analyst to revisit the published source and compare "
            "it with the extracted information. Traceability supports review; "
            "it does not establish that a declaration has been independently verified."
        )

        st.markdown("#### Verification limitations")
        st.markdown(
            "- Candidate declarations have not been independently verified "
            "against original affidavits or authoritative records.\n"
            "- Business ownership, relationships and government connections "
            "have not been independently established.\n"
            "- Missing, blank or unclear information is an information gap, "
            "not proof that the information or relationship does not exist.\n"
            "- Allegations and pending proceedings must not be interpreted "
            "as convictions.\n"
            "- Public-source information may contain omissions, inconsistencies "
            "or outdated details."
        )

        st.markdown("#### Appropriate use")
        st.write(
            "BHARAT PEP INTELLIGENCE is an open-source research platform that "
            "supports preliminary PEP identification and enhanced due diligence. "
            "It does not determine guilt, establish financial-crime risk or "
            "replace analyst judgment, independent verification or an institution's "
            "applicable customer due-diligence process."
        )



st.sidebar.markdown("### BHARAT PEP INTELLIGENCE")
st.sidebar.caption("Open-Source Research Platform")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    ["Overview & Candidate Search", "About the Project"],
)

st.sidebar.divider()
st.sidebar.caption("Research platform • Source-led • Evidence-based")



# Creator Profile navigation and dedicated page.
if not st.session_state.get("creator_profile_open", False):
    if page == "Overview & Candidate Search" and st.session_state.get("selected_candidate_pk"):
        back_action, profile_spacer, profile_action = st.columns(
            [2, 5, 2],
            vertical_alignment="center",
            gap="small",
        )
        with back_action:
            if st.button(
                "Back to candidate results",
                key="back_to_candidate_results",
                use_container_width=True,
            ):
                st.session_state.pop("selected_candidate_pk", None)
                st.session_state["scroll_to_candidate_results"] = True
                st.rerun()
    else:
        profile_spacer, profile_action = st.columns([7, 2])
    with profile_action:
        st.markdown(
            """
            <style>
            div.st-key-open_creator_profile button {
                background: #243B53 !important;
                color: #FFFFFF !important;
                border: 1px solid #243B53 !important;
                border-radius: 12px !important;
                font-weight: 650 !important;
                transition: background 0.18s ease, transform 0.18s ease;
            }
            div.st-key-open_creator_profile button:hover {
                background: #334E68 !important;
                border-color: #486581 !important;
                color: #FFFFFF !important;
                transform: translateY(-1px);
            }
            div.st-key-back_to_candidate_results {
                margin-top: 1rem;
            }
            div.st-key-back_to_candidate_results button {
                background: #243B53 !important;
                color: #FFFFFF !important;
                border: 1px solid #243B53 !important;
                border-radius: 12px !important;
                font-weight: 650 !important;
                transition: background 0.18s ease, transform 0.18s ease;
            }
            div.st-key-back_to_candidate_results button:hover {
                background: #334E68 !important;
                border-color: #486581 !important;
                color: #FFFFFF !important;
                transform: translateY(-1px);
            }
            div.st-key-open_creator_profile button:after {
                content: "";
                display: inline-block;
                width: 7px;
                height: 7px;
                margin-left: 9px;
                border-top: 2px solid #FFFFFF;
                border-right: 2px solid #FFFFFF;
                transform: rotate(45deg);
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
        if st.button(
            "Meet the Creator",
            key="open_creator_profile",
            icon=":material/person:",
            type="primary",
            use_container_width=True,
        ):
            st.session_state["creator_profile_open"] = True
            st.rerun()

if st.session_state.get("creator_profile_open", False):
    from pathlib import Path
    from urllib.parse import quote

    # Creator Profile back button styling.
    st.markdown(
        """
        <style>
        div.st-key-back_from_creator_profile {
            margin-top: 1rem;
        }
        div.st-key-back_from_creator_profile button {
            background: #243B53 !important;
            color: #FFFFFF !important;
            border: 1px solid #243B53 !important;
            border-radius: 12px !important;
            font-weight: 650 !important;
            transition: all 0.18s ease;
        }
        div.st-key-back_from_creator_profile button:hover {
            background: #334E68 !important;
            border-color: #486581 !important;
            color: #FFFFFF !important;
            transform: translateY(-1px);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if st.button("Back to application", key="back_from_creator_profile"):
        st.session_state["creator_profile_open"] = False
        st.rerun()

    st.markdown(
        '<p class="project-kicker">PROJECT CREATOR</p>',
        unsafe_allow_html=True,
    )
    st.title("Creator Profile")

    photo_col, introduction_col = st.columns([1, 3], vertical_alignment="center")

    with photo_col:
        photo_path = Path("assets/creator_profile.jpg")
        if photo_path.is_file():
            st.image(str(photo_path), width=220)
        else:
            st.markdown(
                """
                <div style="width:200px;height:220px;border:1px dashed #9CA3AF;
                border-radius:14px;display:flex;flex-direction:column;
                align-items:center;justify-content:center;
                background:rgba(128,128,128,0.08);">
                    <div style="font-size:48px;">DS</div>
                    <div style="font-size:13px;color:gray;">PHOTO PLACEHOLDER</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with introduction_col:
        st.header("Domnic Sunny")
        st.subheader("Project Creator & Developer")
        st.write(
            "Science graduate developing practical work at the intersection "
            "of AML/KYC research, open-source intelligence and data analytics."
        )
        st.write(
            "I built BHARAT PEP INTELLIGENCE to organise public-source "
            "information and make candidate disclosures easier to research "
            "with source transparency and appropriate limitations."
        )

    st.divider()
    st.subheader("Skills & Technologies")
    st.write(
        "Python | SQL | MySQL | BigQuery | Power BI | Excel | "
        "Streamlit | TiDB | Data Analysis"
    )

    st.subheader("Selected Projects")
    st.markdown("**BHARAT PEP INTELLIGENCE**")
    st.write(
        "An open-source research platform for PEP identification and "
        "enhanced due diligence, built with Python, Streamlit, SQL and "
        "relational database technology."
    )
    st.markdown("**E-commerce Analytics & BigQuery Warehouse**")
    st.write(
        "An analytics project using the public TheLook e-commerce dataset "
        "to build warehouse tables and analyse revenue, orders, countries, "
        "categories and brand performance."
    )

    st.divider()
    st.subheader("Connect")
    st.markdown(
        "- **Email:** [domnicsunny9@gmail.com](mailto:domnicsunny9@gmail.com)\n"
        "- **LinkedIn:** [linkedin.com/in/domnic-sunny-analyst]"
        "(https://www.linkedin.com/in/domnic-sunny-analyst)\n"
        "- **GitHub:** [github.com/Domnic6](https://github.com/Domnic6)"
    )

    st.divider()
    st.subheader("Have a question?")
    st.write(
        "Send a message directly using this form. "
        "Your message will be submitted to the project contact email."
    )

    import re
    import urllib.error
    import urllib.parse
    import urllib.request

    with st.form("creator_contact_form"):
        visitor_name = st.text_input("Your name")
        visitor_email = st.text_input("Your email address")
        visitor_message = st.text_area("Your message", height=130)
        contact_submitted = st.form_submit_button(
            "Send message",
            type="primary",
            use_container_width=True,
        )

    if contact_submitted:
        name_value = visitor_name.strip()
        email_value = visitor_email.strip()
        message_value = visitor_message.strip()

        if not name_value or not email_value or not message_value:
            st.warning("Please complete all three fields.")
        elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email_value):
            st.warning("Please enter a valid email address.")
        else:
            form_data = urllib.parse.urlencode({
                "name": name_value,
                "email": email_value,
                "message": message_value,
                "_subject": "Message from BHARAT PEP INTELLIGENCE",
            }).encode("utf-8")

            request = urllib.request.Request(
                "https://formspree.io/f/xkjbvzqd",
                data=form_data,
                headers={
                    "Accept": "application/json",
                    "Content-Type": "application/x-www-form-urlencoded",
                },
                method="POST",
            )

            try:
                with urllib.request.urlopen(request, timeout=20) as response:
                    if 200 <= response.status < 300:
                        st.success(
                            "Your message was submitted successfully. "
                            "Thank you for getting in touch."
                        )
                    else:
                        st.error(
                            "The message could not be submitted. "
                            "Please try again later."
                        )
            except urllib.error.HTTPError as error:
                error_body = error.read().decode("utf-8", errors="replace")
                st.error(
                    "The message service rejected the submission "
                    f"(HTTP {error.code})."
                )
                st.caption("Temporary Formspree diagnostic response:")
                st.code(error_body or "(No response body returned.)")
            except urllib.error.URLError:
                st.error(
                    "The message service could not be reached. "
                    "Please check your connection and try again."
                )
            except Exception:
                st.error(
                    "Something went wrong while submitting the message. "
                    "Please try again later."
                )

    st.stop()


# Dedicated candidate profile view.
selected_pk = st.session_state.get("selected_candidate_pk")

if page == "Overview & Candidate Search" and selected_pk:
    try:
        _timed_call('candidate_profile_render_total', render_candidate, selected_pk)
    except Exception as error:
        st.error("Unable to load the candidate research profile.")
        st.exception(error)

    # The candidate profile is a separate view: start it at the top.
    st.components.v1.html(
        """
        <script>
            const parentWindow = window.parent;
            const parentDocument = parentWindow.document;
            const mainView = parentDocument.querySelector(
                '[data-testid="stMain"]'
            );
            if (mainView) {
                mainView.scrollTo({top: 0, left: 0, behavior: "instant"});
            }
            parentWindow.scrollTo(0, 0);
        </script>
        """,
        height=0,
    )

    st.stop()


if page == "Overview & Candidate Search":
    st.markdown(
        '<p class="project-kicker" style="margin-top: 1rem;">OPEN-SOURCE RESEARCH PLATFORM</p>',
        unsafe_allow_html=True,
    )

    title_col, coverage_col = st.columns([3, 2], vertical_alignment="center")

    with title_col:
        st.title("BHARAT PEP INTELLIGENCE")
        st.markdown(
            '<p class="project-subtitle">Open-Source Research Platform '
            'for PEP Identification and Enhanced Due Diligence</p>',
            unsafe_allow_html=True,
        )
        st.text(
            "An open-source research resource organising publicly available "
            "2024 Lok Sabha candidate affidavits and disclosures, including "
            "declared assets, liabilities and criminal-case information, "
            "with source references for due diligence research."
        )

    with coverage_col:
        st.markdown("""
        <div class="coverage-panel">
            <div class="coverage-heading">CURRENT RESEARCH COVERAGE</div>
            <div class="coverage-main">
                Exclusively <strong>Lok Sabha MPs elected in 2024</strong>.
            </div>
            <div class="coverage-note">
                Rajya Sabha MPs and State Assembly members &middot;
                <strong>Coming soon</strong>
            </div>
        </div>
        """, unsafe_allow_html=True)

    try:
        metrics = _timed_call('dashboard_metrics', get_dashboard_metrics)

        assets_crore = metrics["assets_total"] / 10_000_000
        liabilities_crore = metrics["liabilities_total"] / 10_000_000

        first_row = st.columns(2)
        first_row[0].metric(
            "2024 Lok Sabha Candidates",
            f"{metrics['unique_candidates']:,}",
        )
        first_row[1].metric(
            "Declared Assets",
            f"INR {assets_crore:,.2f} Cr",
        )

        second_row = st.columns(2)
        second_row[0].metric(
            "Declared Liabilities*",
            f"INR {liabilities_crore:,.2f} Cr",
        )
        second_row[1].metric(
            "Criminal Cases Reported",
            f"{metrics['reported_cases']:,}",
        )

        st.caption(
            f"Liabilities: {metrics['parseable_liability_declarations']} "
            f"of {metrics['liability_declarations']} declarations were "
            "successfully parsed. Remaining declarations are excluded "
            "from the numeric total."
        )

        st.caption(
            "Criminal-case figures are aggregated from source disclosures "
            "and have not been independently verified against court records. "
            f"Source-declared pending cases: {metrics['pending_cases']:,}; "
            f"source-declared convicted cases: {metrics['convicted_cases']:,}. "
            "Pending cases and allegations do not establish guilt."
        )

    except Exception as error:
        st.error("Unable to load dashboard statistics.")
        st.exception(error)
        st.stop()

    st.divider()

    search_col, party_col = st.columns([1, 1], gap="large")

    try:
        states, _ = _timed_call('homepage_filter_options', get_filter_options)
    except Exception as error:
        st.error("Unable to load candidate search filters.")
        st.exception(error)
        st.stop()

    def apply_state_filter():
        st.session_state["candidate_results_page"] = 0
        selected_state = st.session_state.get(
            "homepage_selected_state", "All states"
        )
        st.session_state["homepage_filter_mode"] = "state"
        st.session_state["candidate_results"] = _timed_call('candidate_search', search_candidates,
            state="" if selected_state == "All states" else selected_state
        )
        st.session_state.pop("selected_candidate_pk", None)
        st.session_state["scroll_to_candidate_results"] = True

    with search_col:
        st.subheader("Search Candidates")
        st.caption(
            "Search by candidate name, candidate ID or constituency. "
            "Select a state to filter immediately."
        )

        st.selectbox(
            "State",
            ["All states"] + states,
            key="homepage_selected_state",
            on_change=apply_state_filter,
        )

        with st.form("candidate_search_form"):
            search_term = st.text_input(
                "Candidate name, ID or constituency",
                placeholder="Enter a candidate name, ID or constituency...",
            )
            submitted = st.form_submit_button(
                "Search candidates",
                type="primary",
                use_container_width=True,
            )

        if submitted:
            try:
                st.session_state["candidate_results_page"] = 0
                selected_state = st.session_state.get(
                    "homepage_selected_state", "All states"
                )
                st.session_state["candidate_results"] = _timed_call('candidate_search', search_candidates,
                    search_term,
                    "" if selected_state == "All states" else selected_state,
                )
                st.session_state["homepage_filter_mode"] = "search"
                st.session_state.pop("selected_candidate_pk", None)
                st.session_state["scroll_to_candidate_results"] = True
            except Exception as error:
                st.error("Candidate search failed.")
                st.exception(error)

    with party_col:
        st.subheader("Browse by Party")
        st.caption("Select a political party to view its MPs.")

        try:
            party_counts = _timed_call('homepage_party_counts', get_party_candidate_counts)

            party_display_names = {
                "BJP": "Bharatiya Janata Party",
                "INC": "Indian National Congress",
                "SP": "Samajwadi Party",
                "AITC": "All India Trinamool Congress",
                "TMC": "All India Trinamool Congress",
                "DMK": "Dravida Munnetra Kazhagam",
                "TDP": "Telugu Desam Party",
                "JD(U)": "Janata Dal (United)",
                "JDU": "Janata Dal (United)",
                "JD(S)": "Janata Dal (Secular)",
                "JDS": "Janata Dal (Secular)",
                "SHSUBT": "Shiv Sena (Uddhav Balasaheb Thackeray)",
                "SHIV SENA (UBT)": "Shiv Sena (Uddhav Balasaheb Thackeray)",
                "SHS": "Shiv Sena",
                "SHIV SENA": "Shiv Sena",
                "NCP": "Nationalist Congress Party",
                "NCPSP": "Nationalist Congress Party (Sharadchandra Pawar)",
                "NCP(SP)": "Nationalist Congress Party (Sharadchandra Pawar)",
                "RJD": "Rashtriya Janata Dal",
                "CPM": "Communist Party of India (Marxist)",
                "CPI(M)": "Communist Party of India (Marxist)",
                "CPI": "Communist Party of India",
                "CPI(ML)(L)": "Communist Party of India (Marxist-Leninist) (Liberation)",
                "CPI(ML)": "Communist Party of India (Marxist-Leninist) (Liberation)",
                "IUML": "Indian Union Muslim League",
                "AAP": "Aam Aadmi Party",
                "JMM": "Jharkhand Mukti Morcha",
                "VCK": "Viduthalai Chiruthaigal Katchi",
                "RLD": "Rashtriya Lok Dal",
                "JKNC": "Jammu & Kashmir National Conference",
                "JKN": "Jammu & Kashmir National Conference",
                "KEC": "Kerala Congress",
                "RSP": "Revolutionary Socialist Party",
                "VOTPP": "Voice of the People Party",
                "ZPM": "Zoram People's Movement",
                "SAD": "Shiromani Akali Dal",
                "RLTP": "Rashtriya Loktantrik Party",
                "RLP": "Rashtriya Loktantrik Party",
                "BHRTADVSIP": "Bharat Adivasi Party",
                "BAP": "Bharat Adivasi Party",
                "SKM": "Sikkim Krantikari Morcha",
                "MDMK": "Marumalarchi Dravida Munnetra Kazhagam",
                "ASPKR": "Aazad Samaj Party (Kanshi Ram)",
                "ADAL": "Apna Dal (Soneylal)",
                "AJSUP": "AJSU Party",
                "AJSU P": "AJSU Party",
                "AIMIM": "All India Majlis-e-Ittehadul Muslimeen",
                "HAMS": "Hindustani Awam Morcha (Secular)",
                "UPPL": "United People's Party, Liberal",
                "AGP": "Asom Gana Parishad",
                "LJP(RV)": "Lok Janshakti Party (Ram Vilas)",
                "LJPRV": "Lok Janshakti Party (Ram Vilas)",
                "YSRCP": "Yuvajana Sramika Rythu Congress Party",
                "BSP": "Bahujan Samaj Party",
                "NPP": "National People's Party",
                "INLD": "Indian National Lok Dal",
                "BRS": "Bharat Rashtra Samithi",
                "AINRC": "All India N.R. Congress",
                "AIUDF": "All India United Democratic Front",
                "AIFB": "All India Forward Bloc",
                "KCM": "Kerala Congress (M)",
                "IND": "Independent",
                "IND.": "Independent",
                "INDEPENDENT": "Independent",
            }

            # Keep parties in descending count order; put missing source
            # affiliations at the bottom without treating them as Independents.
            party_counts.sort(
                key=lambda row: row["party"] == "Party not specified"
            )

            with st.container(height=420, border=True):
                for index, row in enumerate(party_counts):
                    party_name = row["party"]
                    candidate_count = row["candidate_count"]
                    mp_label = "MP" if candidate_count == 1 else "MPs"

                    if party_name == "Party not specified":
                        st.write(
                            f"**Party not recorded ? {candidate_count} "
                            f"{mp_label} in Lok Sabha**"
                        )
                        st.caption(
                            "The source data does not record a party affiliation "
                            "for these MPs. They are not automatically classified "
                            "as Independents."
                        )
                        continue

                    full_name = party_display_names.get(
                        party_name.strip().upper(), party_name
                    )
                    display_name = (
                        f"{party_name} ({full_name})"
                        if full_name != party_name
                        else party_name
                    )

                    if st.button(
                        f"{display_name} | {candidate_count} "
                        f"{mp_label} in Lok Sabha",
                        key=f"party_filter_{index}",
                        use_container_width=True,
                    ):
                        st.session_state["candidate_results_page"] = 0
                        # Retain the original source value for database filtering.
                        st.session_state["homepage_filter_mode"] = "party"
                        st.session_state["candidate_results"] = _timed_call('candidate_search', search_candidates,
                            party=party_name
                        )
                        st.session_state.pop("selected_candidate_pk", None)
                        st.session_state["scroll_to_candidate_results"] = True

        except Exception as error:
            st.error("Unable to load party representation.")
            st.exception(error)

    results = st.session_state.get("candidate_results")

    if results is not None:
        st.divider()
        st.markdown('<div id="candidate-results"></div>', unsafe_allow_html=True)
        st.subheader("Candidate Results")

        if not results:
            st.warning("No matching candidates were found.")
        else:
            unique_candidates = {}
            for row in results:
                unique_candidates.setdefault(row["candidate_pk"], row)

            st.write(
                f"Found {len(unique_candidates)} matching MPs "
                f"across {len(results)} election entries."
            )

            st.markdown("#### Matching MPs")

            candidate_items = list(unique_candidates.items())
            page_size = 25
            total_candidates = len(candidate_items)
            total_pages = max(1, (total_candidates + page_size - 1) // page_size)

            current_page = st.session_state.get("candidate_results_page", 0)
            current_page = max(0, min(current_page, total_pages - 1))
            st.session_state["candidate_results_page"] = current_page

            start_index = current_page * page_size
            end_index = min(start_index + page_size, total_candidates)
            candidates_to_display = candidate_items[start_index:end_index]

            st.caption(
                f"Showing candidates {start_index + 1} to {end_index} "
                f"of {total_candidates} | Page {current_page + 1} of {total_pages}"
            )

            for candidate_pk, candidate in candidates_to_display:
                with st.container(border=True):
                    name_col, action_col = st.columns(
                        [4, 1], vertical_alignment="center"
                    )

                    with name_col:
                        st.markdown(f"**{candidate['candidate_name']}**")
                        st.caption(
                            f"Candidate ID: {candidate['candidate_id']} | "
                            f"{candidate.get('party') or 'Party not specified'} | "
                            f"{candidate.get('constituency') or 'Constituency unavailable'}, "
                            f"{candidate.get('state') or 'State unavailable'}"
                        )

                    with action_col:
                        if st.button(
                            "Open profile",
                            key=f"candidate_open_{candidate_pk}",
                            use_container_width=True,
                        ):
                            st.session_state["selected_candidate_pk"] = candidate_pk
                            st.rerun()

            if total_pages > 1:
                previous_col, page_col, next_col = st.columns([1, 2, 1])

                with previous_col:
                    if st.button(
                        "Previous",
                        key="candidate_results_previous",
                        disabled=current_page == 0,
                        use_container_width=True,
                    ):
                        st.session_state["candidate_results_page"] = current_page - 1
                        st.session_state["scroll_to_candidate_results"] = True
                        st.rerun()

                with page_col:
                    st.markdown(
                        f"<div style='text-align:center; padding-top:0.45rem;'>"
                        f"Page {current_page + 1} of {total_pages}</div>",
                        unsafe_allow_html=True,
                    )

                with next_col:
                    if st.button(
                        "Next",
                        key="candidate_results_next",
                        disabled=current_page >= total_pages - 1,
                        use_container_width=True,
                    ):
                        st.session_state["candidate_results_page"] = current_page + 1
                        st.session_state["scroll_to_candidate_results"] = True
                        st.rerun()

        if st.session_state.pop("scroll_to_candidate_results", False):
            st.session_state["candidate_results_scroll_request"] = (
                st.session_state.get("candidate_results_scroll_request", 0) + 1
            )
            scroll_request = st.session_state["candidate_results_scroll_request"]
            st.components.v1.html(
                """
                <script>
                    (() => {
                        let attempts = 0;
                        const maxAttempts = 20;

                        function scrollToResults() {
                            const target = window.parent.document.getElementById(
                                "candidate-results"
                            );

                            if (target) {
                                target.scrollIntoView({
                                    behavior: "smooth",
                                    block: "start"
                                });
                                return;
                            }

                            attempts += 1;
                            if (attempts < maxAttempts) {
                                window.setTimeout(scrollToResults, 100);
                            }
                        }

                        window.requestAnimationFrame(scrollToResults);
                    })();
                </script>
                """.replace("<script>", f"<!-- scroll request {scroll_request} --><script>"),
                height=0,
            )
else:
    st.markdown(
        '<p class="project-kicker">PROJECT INFORMATION</p>',
        unsafe_allow_html=True,
    )
    st.title("About the Project")

    st.write(
        "**BHARAT PEP INTELLIGENCE** is an open-source research "
        "platform designed to organise public-source information "
        "for Politically Exposed Person identification and "
        "Enhanced Due Diligence research."
    )

    st.subheader("Research Sections")

    sections = [
        "MP Profile & Public Office",
        "Wealth & Financial Disclosures",
        "Relatives, Occupation & Income Disclosures",
        "Business & Government Contracts",
        "Criminal & Legal Disclosures",
        "Sources & Verification",
    ]

    for number, section in enumerate(sections, start=1):
        st.markdown(f"**{number}. {section}**")

    st.subheader("Research Principles")

    st.markdown("""
    - Preserve source disclosures and their original context.
    - Maintain traceability to source records.
    - Distinguish allegations, pending cases and convictions.
    - Avoid unsupported conclusions and arbitrary risk scores.
    - Treat missing information as an information gap.
    - Separate source declarations from independent verification.
    """)

    st.subheader("Important Limitations")

    st.write(
        "The platform is a research and information-organisation tool. "
        "It does not establish criminal guilt, independently verify "
        "all declarations, determine beneficial ownership, or "
        "replace an institution's risk-based AML/KYC assessment."
    )
st.markdown(
    """
    <div style="text-align:center; padding: 12px 8px 4px;">
      <div style="color:#183B5B; font-size:1.05rem; font-weight:700;">
        Find this project useful? Share it with your friends and help spread the word.
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.components.v1.html(
    """
    <div style="display:flex; justify-content:center; padding:4px 0 12px;">
      <button id="share-project" type="button"
        style="background:#102D49;color:#fff;border:1px solid #A87932;
        border-radius:9px;padding:10px 20px;font-size:15px;font-weight:700;
        cursor:pointer;">
        Share BHARAT PEP INTELLIGENCE
      </button>
      <span id="share-status" aria-live="polite"
        style="align-self:center;margin-left:12px;color:#267D78;font-size:13px;"></span>
    </div>
    <script>
      const shareButton = document.getElementById("share-project");
      const status = document.getElementById("share-status");
      const projectUrl = "https://bharatpepintelligence.streamlit.app/";
      const shareData = {
        title: "BHARAT PEP INTELLIGENCE",
        text: "Explore this open-source research platform for PEP identification and enhanced due diligence.",
        url: projectUrl
      };
      shareButton.addEventListener("click", async () => {
        try {
          if (navigator.share) {
            await navigator.share(shareData);
          } else if (navigator.clipboard && navigator.clipboard.writeText) {
            await navigator.clipboard.writeText(projectUrl);
            status.textContent = "Project link copied.";
          } else {
            window.prompt("Copy the project link:", projectUrl);
          }
        } catch (error) {
          if (error && error.name !== "AbortError") {
            window.prompt("Copy the project link:", projectUrl);
          }
        }
      });
    </script>
    """,
    height=70,
)
st.divider()
st.caption(
    "BHARAT PEP INTELLIGENCE • Open-Source Research Platform "
    "for PEP Identification and Enhanced Due Diligence"
)
