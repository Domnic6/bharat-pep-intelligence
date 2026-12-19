from database import get_db_connection
import streamlit as st
import time


def _fetch_query(query, params, fetch_one):
    total_start = time.perf_counter()
    connection = None
    cursor = None
    connection_ms = None
    execute_ms = None
    fetch_ms = None
    cursor_create_ms = None
    cursor_close_ms = None
    connection_close_ms = None
    operation = "fetch_one" if fetch_one else "fetch_all"

    try:
        connection_start = time.perf_counter()
        connection = get_db_connection()
        connection_ms = (time.perf_counter() - connection_start) * 1000

        cursor_start = time.perf_counter()
        cursor = connection.cursor(dictionary=True)
        cursor_create_ms = (time.perf_counter() - cursor_start) * 1000

        execute_start = time.perf_counter()
        try:
            cursor.execute(query, params or ())
        finally:
            execute_ms = (time.perf_counter() - execute_start) * 1000

        fetch_start = time.perf_counter()
        try:
            result = cursor.fetchone() if fetch_one else cursor.fetchall()
        finally:
            fetch_ms = (time.perf_counter() - fetch_start) * 1000

        return result

    finally:
        try:
            if cursor is not None:
                cursor_close_start = time.perf_counter()
                cursor.close()
                cursor_close_ms = (time.perf_counter() - cursor_close_start) * 1000
        finally:
            try:
                if connection is not None:
                    connection_close_start = time.perf_counter()
                    connection.close()
                    connection_close_ms = (time.perf_counter() - connection_close_start) * 1000
            finally:
                total_ms = (time.perf_counter() - total_start) * 1000
                print(
                    f"[DB-PERF] {operation} "
                    f"connection_ms={connection_ms if connection_ms is not None else 'n/a'} "
                    f"execute_ms={execute_ms if execute_ms is not None else 'n/a'} "
                    f"fetch_ms={fetch_ms if fetch_ms is not None else 'n/a'} "
                    f"cursor_create_ms={cursor_create_ms if cursor_create_ms is not None else 'n/a'} "
                    f"cursor_close_ms={cursor_close_ms if cursor_close_ms is not None else 'n/a'} "
                    f"connection_close_ms={connection_close_ms if connection_close_ms is not None else 'n/a'} "
                    f"total_ms={total_ms:.1f}",
                    flush=True,
                )


def fetch_all(query, params=None):
    return _fetch_query(query, params, fetch_one=False)


def fetch_one(query, params=None):
    return _fetch_query(query, params, fetch_one=True)


@st.cache_data(ttl=86400)
def get_dashboard_metrics():
    """
    Return meaningful, candidate-level public research metrics.
    Financial totals include only successfully parsed declarations.
    Criminal figures are aggregated from source disclosures.
    """
    query = """
        SELECT
            (SELECT COUNT(*)
             FROM candidates) AS unique_candidates,

            (SELECT COALESCE(SUM(amount_numeric), 0)
             FROM wealth_disclosures
             WHERE record_type = 'TOTAL_DECLARED_ASSETS'
               AND disclosure_status = 'VALUE_EXTRACTED'
            ) AS assets_total,

            (SELECT COALESCE(SUM(amount_numeric), 0)
             FROM wealth_disclosures
             WHERE record_type = 'TOTAL_DECLARED_LIABILITIES'
               AND disclosure_status = 'VALUE_EXTRACTED'
            ) AS liabilities_total,

            (SELECT COUNT(*)
             FROM wealth_disclosures
             WHERE record_type = 'TOTAL_DECLARED_LIABILITIES'
            ) AS liability_declarations,

            (SELECT COUNT(*)
             FROM wealth_disclosures
             WHERE record_type = 'TOTAL_DECLARED_LIABILITIES'
               AND disclosure_status = 'VALUE_EXTRACTED'
            ) AS parseable_liability_declarations,

            (SELECT COALESCE(SUM(candidate_totals.reported_total), 0)
             FROM (
                 SELECT candidate_pk,
                        MAX(crime_o_meter_count) AS reported_total
                 FROM criminal_legal_disclosures
                 WHERE record_type = 'CRIMINAL_CASE'
                 GROUP BY candidate_pk
             ) AS candidate_totals
            ) AS reported_cases,

            (SELECT COALESCE(SUM(candidate_totals.pending_total), 0)
             FROM (
                 SELECT candidate_pk,
                        MAX(pending_case_count) AS pending_total
                 FROM criminal_legal_disclosures
                 WHERE record_type = 'CRIMINAL_CASE'
                 GROUP BY candidate_pk
             ) AS candidate_totals
            ) AS pending_cases,

            (SELECT COALESCE(SUM(candidate_totals.convicted_total), 0)
             FROM (
                 SELECT candidate_pk,
                        MAX(convicted_case_count) AS convicted_total
                 FROM criminal_legal_disclosures
                 WHERE record_type = 'CRIMINAL_CASE'
                 GROUP BY candidate_pk
             ) AS candidate_totals
            ) AS convicted_cases
    """

    return fetch_one(query)

def search_candidates(search_term="", state="", party=""):
    conditions = []
    params = []

    if search_term.strip():
        pattern = f"%{search_term.strip()}%"
        conditions.append(
            "(c.candidate_name LIKE %s OR c.candidate_id LIKE %s "
            "OR e.constituency LIKE %s)"
        )
        params.extend([pattern, pattern, pattern])

    if state:
        conditions.append("e.state = %s")
        params.append(state)

    if party:
        conditions.append("e.party = %s")
        params.append(party)

    where_clause = (
        "WHERE " + " AND ".join(conditions)
        if conditions else ""
    )

    query = f"""
        SELECT
            c.candidate_pk,
            c.candidate_id,
            c.candidate_name,
            e.election_entry_key,
            e.election_type,
            e.state,
            e.constituency,
            e.party,
            p.age,
            p.photo_url,
            p.education_category,
            p.identity_status
        FROM candidates c
        JOIN election_entries e
            ON e.candidate_pk = c.candidate_pk
        LEFT JOIN candidate_profiles p
            ON p.candidate_pk = c.candidate_pk
        {where_clause}
        ORDER BY c.candidate_name, e.election_entry_key
        LIMIT 500
    """

    return fetch_all(query, params)


@st.cache_data(ttl=86400)
def get_filter_options():
    states = fetch_all(
        "SELECT DISTINCT state FROM election_entries "
        "WHERE state IS NOT NULL AND state <> '' ORDER BY state"
    )
    parties = fetch_all(
        "SELECT DISTINCT party FROM election_entries "
        "WHERE party IS NOT NULL AND party <> '' ORDER BY party"
    )

    return (
        [row["state"] for row in states],
        [row["party"] for row in parties],
    )


@st.cache_data(ttl=86400)
def get_party_candidate_counts():
    """Return unique candidate counts by political party."""
    return fetch_all(
        """
        SELECT
            COALESCE(NULLIF(party, ''), 'Party not specified') AS party,
            COUNT(DISTINCT candidate_pk) AS candidate_count
        FROM election_entries
        GROUP BY COALESCE(NULLIF(party, ''), 'Party not specified')
        ORDER BY candidate_count DESC, party
        """
    )


def get_candidate_profile(candidate_pk):
    query = """
        SELECT
            c.candidate_pk,
            c.candidate_id,
            c.candidate_name,
            p.age,
            p.education_category,
            p.education_details,
            p.self_profession,
            p.spouse_profession,
            p.photo_url,
            p.profile_parse_status,
            p.identity_status,
            p.identity_notes,
            p.identity_verification_method
        FROM candidates c
        LEFT JOIN candidate_profiles p
            ON p.candidate_pk = c.candidate_pk
        WHERE c.candidate_pk = %s
    """
    return fetch_one(query, (candidate_pk,))


def get_candidate_entries(candidate_pk):
    return fetch_all(
        """
        SELECT
            election_entry_key,
            election_type,
            state,
            constituency,
            party,
            profile_url,
            mapping_status,
            acquisition_status
        FROM election_entries
        WHERE candidate_pk = %s
        ORDER BY election_entry_key
        """,
        (candidate_pk,),
    )


def get_candidate_wealth(candidate_pk):
    return fetch_all(
        """
        SELECT
            record_type,
            relation_type,
            relation_scope,
            declared_financial_year,
            financial_year,
            amount_raw,
            amount_numeric,
            disclosure_status,
            detail_category,
            raw_disclosure,
            source_url,
            extraction_status
        FROM wealth_disclosures
        WHERE candidate_pk = %s
        ORDER BY record_type, financial_year, wealth_disclosure_pk
        """,
        (candidate_pk,),
    )


def get_candidate_relationships(candidate_pk):
    return fetch_all(
        """
        SELECT
            record_type,
            relation_type,
            detail_category,
            raw_disclosure,
            disclosure_status,
            source_url,
            extraction_status
        FROM candidate_relationship_disclosures
        WHERE candidate_pk = %s
        ORDER BY record_type, relation_type
        """,
        (candidate_pk,),
    )


def get_candidate_business(candidate_pk):
    return fetch_all(
        """
        SELECT
            b.source_disclosure_id,
            b.raw_disclosure AS source_disclosure,
            b.detail_category AS source_category,
            b.source_url AS source_url,
            b.extraction_status AS source_extraction_status,
            i.item_sequence,
            i.entity_name,
            i.entity_type,
            i.associated_person,
            i.relationship_type,
            i.government_connection,
            i.contract_or_business_details,
            i.counterparty,
            i.document_reference,
            i.disclosed_date,
            i.validity_or_term,
            i.amount_raw,
            i.amount_numeric,
            i.amount_type,
            i.raw_disclosure AS item_raw_disclosure,
            i.detail_category AS item_category,
            i.source_url AS item_source_url,
            i.extraction_status AS item_extraction_status
        FROM business_contract_source_disclosures b
        LEFT JOIN business_contract_items i
            ON i.business_source_pk = b.business_source_pk
        WHERE b.candidate_pk = %s
        ORDER BY b.source_disclosure_id, i.item_sequence
        """,
        (candidate_pk,),
    )


def get_candidate_criminal_legal(candidate_pk):
    return fetch_all(
        """
        SELECT
            linked_election_entry_keys,
            linked_election_entry_count,
            record_type,
            disclosure_status,
            crime_o_meter_count,
            pending_case_count,
            convicted_case_count,
            table_case_count,
            reconciliation_status,
            case_category,
            case_sequence,
            serial_no,
            fir_no,
            case_no,
            court,
            ipc_sections,
            other_acts_sections,
            charges_framed,
            date_charges_framed,
            punishment_imposed,
            date_convicted,
            appeal_filed,
            appeal_details_status,
            raw_case_row,
            source_url,
            extraction_status
        FROM criminal_legal_disclosures
        WHERE candidate_pk = %s
        ORDER BY record_type, case_category, case_sequence
        """,
        (candidate_pk,),
    )
