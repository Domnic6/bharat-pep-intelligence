# BHARAT PEP INTELLIGENCE

## Data Dictionary

### Open-Source Research Platform for PEP Identification and Enhanced Due Diligence

**Database:** `bharat_pep_intelligence_2024`

**Database engine:** MySQL 8

**Character set:** `utf8mb4`

**Research scope:** 2024 Indian Lok Sabha general election and separately registered bye-elections.

---

## 1. Purpose and Scope

This document describes the database structure, principal fields, relationships and interpretation rules used by BHARAT PEP INTELLIGENCE.

The database organises publicly available candidate, election, financial, relationship, business and criminal/legal disclosure information into a structured research platform.

It contains three table groups:

| Table group | Number of tables | Purpose |
|---|---:|---|
| Core normalized tables | 8 | Candidate, election and disclosure records |
| Association tables | 3 | Connect disclosures to election entries |
| Staging tables | 10 | Preserve extracted and intermediate source data |
| **Total** | **21** | |

The dictionary describes the implemented database schema. It does not imply that every source disclosure has been independently verified or that every field is populated.

## 2. Database Design Overview

The database uses candidate records as the central identity reference.

- `candidates` stores the candidate identity used internally.
- `election_entries` stores individual election appearances.
- `candidate_profiles` stores profile-level information.
- Financial, relationship and criminal/legal disclosures are stored separately.
- Business and government-contract disclosures use a source-disclosure table and a related structured-items table.
- Association tables connect selected disclosures to their relevant election entries.
- Staging tables preserve intermediate data used during extraction, reconciliation and loading.

A candidate may have more than one election entry. Consequently, a candidate profile and an election entry are not interchangeable records.

## 3. Core Normalized Tables

### 3.1 `candidates`

**Purpose:** Central candidate identity table.

| Column | Data type | Description |
|---|---|---|
| `candidate_pk` | BIGINT UNSIGNED | Internal primary key; auto-increment |
| `candidate_id` | VARCHAR(20) | Project-level candidate identifier; unique |
| `candidate_name` | VARCHAR(150) | Candidate name |

`candidate_pk` is the internal relational key used by dependent tables. `candidate_id` is the project-facing identifier.

### 3.2 `election_entries`

**Purpose:** Stores individual election appearances associated with candidates.

| Column | Data type | Description |
|---|---|---|
| `election_entry_pk` | BIGINT UNSIGNED | Internal primary key; auto-increment |
| `election_entry_key` | VARCHAR(20) | Unique project election-entry identifier |
| `candidate_pk` | BIGINT UNSIGNED | References `candidates.candidate_pk` |
| `election_type` | VARCHAR(30) | Election classification |
| `state` | VARCHAR(100) | State associated with the entry |
| `constituency` | VARCHAR(100) | Constituency |
| `party` | VARCHAR(100) | Party; nullable |
| `profile_url` | VARCHAR(255) | Candidate profile URL; nullable |
| `mapping_status` | VARCHAR(60) | Candidate-to-entry mapping status; nullable |
| `acquisition_status` | VARCHAR(60) | Source acquisition status; nullable |

A candidate can be associated with multiple election entries. The election-entry key identifies an individual entry rather than the candidate as a whole.

### 3.3 `candidate_profiles`

**Purpose:** Stores profile-level candidate information.

| Column | Data type | Description |
|---|---|---|
| `candidate_pk` | BIGINT UNSIGNED | Primary key and reference to `candidates.candidate_pk` |
| `age` | TINYINT UNSIGNED | Recorded candidate age |
| `education_category` | VARCHAR(50) | Education classification; nullable |
| `education_details` | TEXT | Education details; nullable |
| `self_profession` | TEXT | Candidate's declared profession; nullable |
| `spouse_profession` | TEXT | Spouse's declared profession; nullable |
| `photo_url` | VARCHAR(255) | Candidate photograph URL |
| `profile_parse_status` | VARCHAR(50) | Profile extraction status |
| `identity_status` | VARCHAR(50) | Identity reconciliation status |
| `identity_notes` | TEXT | Identity-related notes; nullable |
| `identity_verification_method` | VARCHAR(100) | Recorded identity-verification method |

The candidate profile is linked one-to-one with the candidate identity through its primary key.

### 3.4 `wealth_disclosures`

**Purpose:** Stores financial disclosure records extracted from candidate profiles and declarations.

| Column | Data type | Description |
|---|---|---|
| `wealth_disclosure_pk` | BIGINT UNSIGNED | Primary key; auto-increment |
| `source_stg_row_id` | BIGINT | Unique reference to the originating staging row |
| `candidate_pk` | BIGINT UNSIGNED | References the candidate |
| `record_type` | VARCHAR(50) | Financial disclosure record classification |
| `relation_type` | VARCHAR(30) | Associated person's relationship; nullable |
| `relation_scope` | VARCHAR(50) | Relationship scope; nullable |
| `pan_given` | VARCHAR(30) | PAN disclosure field; nullable |
| `declared_financial_year` | VARCHAR(20) | Financial year as declared; nullable |
| `financial_year` | VARCHAR(20) | Normalized financial year; nullable |
| `amount_raw` | VARCHAR(50) | Original amount representation; nullable |
| `amount_numeric` | DECIMAL(20,2) | Parsed numeric amount; nullable |
| `disclosure_status` | VARCHAR(60) | Disclosure status |
| `detail_category` | TEXT | Disclosure detail classification; nullable |
| `raw_disclosure` | LONGTEXT | Preserved disclosure text |
| `source_url` | VARCHAR(255) | Source reference URL |
| `extraction_status` | VARCHAR(60) | Extraction status |

The raw disclosure is retained separately from parsed numeric fields. A numeric value should not be interpreted without considering its original disclosure and status.

### 3.5 `criminal_legal_disclosures`

**Purpose:** Stores criminal and legal disclosure records and associated case details.

| Column | Data type | Description |
|---|---|---|
| `criminal_disclosure_pk` | BIGINT UNSIGNED | Primary key; auto-increment |
| `source_stg_row_id` | BIGINT | Unique originating staging-row reference |
| `candidate_pk` | BIGINT UNSIGNED | References the candidate |
| `linked_election_entry_keys` | VARCHAR(100) | Linked election-entry keys |
| `linked_election_entry_count` | SMALLINT UNSIGNED | Number of linked election entries |
| `profile_url` | VARCHAR(255) | Source profile URL |
| `record_type` | VARCHAR(50) | Record classification |
| `disclosure_status` | VARCHAR(60) | Disclosure status |
| `crime_o_meter_count` | INT UNSIGNED | Source-reported case count |
| `pending_case_count` | INT UNSIGNED | Recorded pending-case count |
| `convicted_case_count` | INT UNSIGNED | Recorded conviction count |
| `table_case_count` | INT UNSIGNED | Number of case rows represented |
| `reconciliation_status` | VARCHAR(50) | Case reconciliation status |
| `case_category` | VARCHAR(30) | Case classification; nullable |
| `case_sequence` | SMALLINT UNSIGNED | Case sequence; nullable |
| `serial_no` | VARCHAR(50) | Source serial number; nullable |
| `fir_no` | VARCHAR(300) | FIR reference; nullable |
| `case_no` | VARCHAR(220) | Case number; nullable |
| `court` | VARCHAR(300) | Court name; nullable |
| `ipc_sections` | TEXT | IPC sections; nullable |
| `other_acts_sections` | TEXT | Other acts and sections; nullable |
| `charges_framed` | VARCHAR(100) | Charge-framing information; nullable |
| `date_charges_framed` | VARCHAR(100) | Charge-framing date; nullable |
| `punishment_imposed` | TEXT | Punishment information; nullable |
| `date_convicted` | VARCHAR(100) | Conviction date; nullable |
| `appeal_filed` | VARCHAR(100) | Appeal information; nullable |
| `appeal_details_status` | TEXT | Appeal detail or status; nullable |
| `raw_case_row` | LONGTEXT | Preserved source case row; nullable |
| `source_url` | VARCHAR(255) | Source reference URL |
| `extraction_status` | VARCHAR(60) | Extraction status |

Case records and source declarations must be interpreted in context. A pending case is not a conviction, and a source-reported allegation is not a finding of guilt.

### 3.6 `candidate_relationship_disclosures`

**Purpose:** Stores relationship, relative and associated-person disclosure records.

| Column | Data type | Description |
|---|---|---|
| `relationship_disclosure_pk` | BIGINT UNSIGNED | Primary key; auto-increment |
| `source_stg_row_id` | BIGINT | Unique originating staging-row reference |
| `candidate_pk` | BIGINT UNSIGNED | References the candidate |
| `record_type` | VARCHAR(50) | Disclosure record classification |
| `relation_type` | VARCHAR(30) | Relationship classification; nullable |
| `detail_category` | TEXT | Disclosure detail classification; nullable |
| `raw_disclosure` | LONGTEXT | Preserved disclosure text |
| `disclosure_status` | VARCHAR(60) | Disclosure status |
| `source_url` | VARCHAR(255) | Source reference URL |
| `extraction_status` | VARCHAR(60) | Extraction status |

These records represent disclosed relationships and information. They do not independently establish beneficial ownership, control or a government connection.

### 3.7 `business_contract_source_disclosures`

**Purpose:** Preserves source-level business, contract and government-related disclosures.

| Column | Data type | Description |
|---|---|---|
| `business_source_pk` | BIGINT UNSIGNED | Primary key; auto-increment |
| `source_stg_row_id` | BIGINT | Unique originating staging-row reference |
| `candidate_pk` | BIGINT UNSIGNED | References the candidate |
| `election_entry_pk` | BIGINT UNSIGNED | References the relevant election entry |
| `source_disclosure_id` | VARCHAR(80) | Source disclosure identifier |
| `raw_disclosure` | LONGTEXT | Original disclosure text |
| `detail_category` | TEXT | Disclosure classification; nullable |
| `source_url` | VARCHAR(255) | Source reference URL |
| `extraction_status` | VARCHAR(60) | Extraction status |

This table preserves the source-level disclosure independently of the structured items extracted from it.

### 3.8 `business_contract_items`

**Purpose:** Stores structured business and contract items derived from source disclosures.

| Column | Data type | Description |
|---|---|---|
| `business_item_pk` | BIGINT UNSIGNED | Primary key; auto-increment |
| `source_stg_row_id` | BIGINT | Unique originating staging-row reference |
| `business_source_pk` | BIGINT UNSIGNED | References the source disclosure |
| `item_sequence` | SMALLINT UNSIGNED | Item sequence within the source |
| `entity_name` | VARCHAR(400) | Entity name; nullable |
| `entity_type` | VARCHAR(50) | Entity classification; nullable |
| `associated_person` | VARCHAR(255) | Associated person; nullable |
| `relationship_type` | VARCHAR(60) | Relationship classification; nullable |
| `government_connection` | VARCHAR(80) | Recorded government-connection classification; nullable |
| `contract_or_business_details` | LONGTEXT | Contract or business details; nullable |
| `counterparty` | VARCHAR(255) | Counterparty; nullable |
| `document_reference` | VARCHAR(255) | Document reference; nullable |
| `disclosed_date` | VARCHAR(100) | Disclosed date; nullable |
| `validity_or_term` | VARCHAR(255) | Validity or term; nullable |
| `amount_raw` | VARCHAR(50) | Original amount representation; nullable |
| `amount_numeric` | DECIMAL(20,2) | Parsed numeric amount; nullable |
| `amount_type` | VARCHAR(60) | Amount classification; nullable |
| `raw_disclosure` | LONGTEXT | Preserved item-level disclosure |
| `detail_category` | TEXT | Detail classification; nullable |
| `source_url` | VARCHAR(255) | Source reference URL |
| `extraction_status` | VARCHAR(60) | Extraction status |

A structured item is linked to its candidate through `business_source_pk` and the parent source-disclosure record. It does not have a direct candidate foreign key.

## 4. Association Tables

Association tables connect disclosure records to election entries. They preserve the distinction between a candidate-level disclosure and the election entry or entries to which it is relevant.

All three association tables use a composite primary key made up of their two reference columns.

### 4.1 `wealth_disclosure_entry_links`

| Column | Data type | Description |
|---|---|---|
| `wealth_disclosure_pk` | BIGINT UNSIGNED | References `wealth_disclosures.wealth_disclosure_pk` |
| `election_entry_pk` | BIGINT UNSIGNED | References `election_entries.election_entry_pk` |

### 4.2 `criminal_legal_disclosure_entry_links`

| Column | Data type | Description |
|---|---|---|
| `criminal_disclosure_pk` | BIGINT UNSIGNED | References `criminal_legal_disclosures.criminal_disclosure_pk` |
| `election_entry_pk` | BIGINT UNSIGNED | References `election_entries.election_entry_pk` |

### 4.3 `relationship_disclosure_entry_links`

| Column | Data type | Description |
|---|---|---|
| `relationship_disclosure_pk` | BIGINT UNSIGNED | References `candidate_relationship_disclosures.relationship_disclosure_pk` |
| `election_entry_pk` | BIGINT UNSIGNED | References `election_entries.election_entry_pk` |

These tables allow one disclosure to be associated with relevant election entries without duplicating the underlying disclosure record.

## 5. Staging Tables

Staging tables preserve intermediate records used during collection, reconciliation, extraction and database loading. They are not interchangeable with the normalized application tables.

Each staging table has a `stg_row_id` column of type `BIGINT NOT NULL`, serving as its primary key with auto-increment. The remaining staging fields are generally stored as nullable `LONGTEXT` values.

### 5.1 `stg_bye_election_register`

Stores the separately registered bye-election entries.

Principal fields:
- `project_entry_no`
- `candidate_id`
- `full_name`
- `state`
- `constituency`
- `election_date`
- `election_type`
- `source`

### 5.2 `stg_candidate_reconciliation`

Stores reconciliation information between election results and the project's candidate identity register.

Principal fields:
- `project_entry_no`
- `eci_winner_name`
- `eci_state`
- `eci_constituency`
- `eci_seat_key`
- `candidate_id`
- `suggested_candidate_id`
- `baseline_candidate_name`
- `baseline_constituency`
- `mapping_status`
- `match_method`

### 5.3 `stg_candidate_source_register`

Stores the candidate-to-source acquisition and mapping register.

Principal fields:
- `election_entry_key`
- `project_entry_no`
- `election_type`
- `candidate_id`
- `suggested_candidate_id`
- `candidate_name`
- `state`
- `constituency`
- `party`
- `mapping_status`
- `match_method`
- `profile_url`
- `source_status`
- `acquisition_status`

### 5.4 `stg_general_election_register`

Stores the general-election result register and related source fields.

Principal fields include:
- `project_entry_no`
- `SL. NO.`
- `State`
- `Const No.`
- `Constituency`
- `Constituency Type`
- `Total Valid Votes`
- `Winner Name`
- `Social Category`
- `Gender`
- `Party`
- `Party Symbol`
- `Vote Secured`
- `Runner Up Name`
- `Social Category.1`
- `Gender.1`
- `Party.1`
- `Party Symbol.1`
- `Vote Secured.1`
- `Margin`
- `Margin %`
- `source_document`
- `source_reference`
- `election_outcome`
- `seat_key`

### 5.5 `stg_section1_mp_profile`

Stores extracted candidate-profile information and source-mapping fields.

Principal fields:
- Election-entry and project-entry identifiers
- Candidate and suggested-candidate identifiers
- Candidate name, state, constituency and party
- Mapping and matching status
- Profile URL and acquisition status
- Page name and page constituency/state
- Age and education fields
- Candidate and spouse profession fields
- Photo URL and photo URL status
- Profile parse status
- Identity status, notes and verification method

### 5.6 `stg_section1_profile_enrichment`

Stores profile-enrichment records using the same field structure as `stg_section1_mp_profile`.

It supports additional profile reconciliation and enrichment without replacing the source-profile staging register.

### 5.7 `stg_section2_wealth`

Stores extracted wealth and financial disclosure records before normalized loading.

Principal fields:
- `election_entry_key`
- `candidate_id`
- `candidate_name`
- `record_type`
- `relation_type`
- `relation_scope`
- `pan_given`
- `declared_financial_year`
- `financial_year`
- `amount_raw`
- `amount_numeric`
- `disclosure_status`
- `detail_category`
- `raw_disclosure`
- `source_url`
- `extraction_status`

### 5.8 `stg_section3_relationships`

Stores extracted relationship and associated-person disclosures.

Principal fields:
- `election_entry_key`
- `candidate_id`
- `candidate_name`
- `record_type`
- `relation_type`
- `detail_category`
- `raw_disclosure`
- `disclosure_status`
- `source_url`
- `extraction_status`

### 5.9 `stg_section4_business_contracts`

Stores source-level and structured business or contract disclosure fields before normalized loading.

Principal fields:
- `election_entry_key`
- `candidate_id`
- `candidate_name`
- `source_disclosure_id`
- `item_sequence`
- `record_type`
- `entity_name`
- `entity_type`
- `associated_person`
- `relationship_type`
- `government_connection`
- `contract_or_business_details`
- `counterparty`
- `document_reference`
- `disclosed_date`
- `validity_or_term`
- `amount_raw`
- `amount_numeric`
- `amount_type`
- `raw_disclosure`
- `detail_category`
- `source_url`
- `extraction_status`

### 5.10 `stg_section5_criminal_legal`

Stores extracted criminal and legal disclosure records before normalized loading.

Principal fields:
- `candidate_id`
- `candidate_name`
- `linked_election_entry_keys`
- `linked_election_entry_count`
- `profile_url`
- `record_type`
- `disclosure_status`
- `crime_o_meter_count`
- `pending_case_count`
- `convicted_case_count`
- `table_case_count`
- `reconciliation_status`
- `case_category`
- `case_sequence`
- `serial_no`
- `fir_no`
- `case_no`
- `court`
- `ipc_sections`
- `other_acts_sections`
- `charges_framed`
- `date_charges_framed`
- `punishment_imposed`
- `date_convicted`
- `appeal_filed`
- `appeal_details_status`
- `raw_case_row`
- `source_url`
- `extraction_status`

## 6. Referential Integrity and Relationships

The database has 14 declared foreign-key constraints.

| Child table | Child column | Parent table | Parent column |
|---|---|---|---|
| `business_contract_items` | `business_source_pk` | `business_contract_source_disclosures` | `business_source_pk` |
| `business_contract_source_disclosures` | `candidate_pk` | `candidates` | `candidate_pk` |
| `business_contract_source_disclosures` | `election_entry_pk` | `election_entries` | `election_entry_pk` |
| `candidate_profiles` | `candidate_pk` | `candidates` | `candidate_pk` |
| `candidate_relationship_disclosures` | `candidate_pk` | `candidates` | `candidate_pk` |
| `criminal_legal_disclosure_entry_links` | `criminal_disclosure_pk` | `criminal_legal_disclosures` | `criminal_disclosure_pk` |
| `criminal_legal_disclosure_entry_links` | `election_entry_pk` | `election_entries` | `election_entry_pk` |
| `criminal_legal_disclosures` | `candidate_pk` | `candidates` | `candidate_pk` |
| `election_entries` | `candidate_pk` | `candidates` | `candidate_pk` |
| `relationship_disclosure_entry_links` | `relationship_disclosure_pk` | `candidate_relationship_disclosures` | `relationship_disclosure_pk` |
| `relationship_disclosure_entry_links` | `election_entry_pk` | `election_entries` | `election_entry_pk` |
| `wealth_disclosure_entry_links` | `wealth_disclosure_pk` | `wealth_disclosures` | `wealth_disclosure_pk` |
| `wealth_disclosure_entry_links` | `election_entry_pk` | `election_entries` | `election_entry_pk` |
| `wealth_disclosures` | `candidate_pk` | `candidates` | `candidate_pk` |

### Referential action rules

The inspected MySQL metadata confirms:

- All 14 foreign keys use `RESTRICT` for `ON DELETE`.
- Eight use `RESTRICT` for `ON UPDATE`.
- Six use `NO ACTION` for `ON UPDATE`.
- In InnoDB, `NO ACTION` is equivalent to `RESTRICT`.
- No cascading delete or update behaviour is configured.

These constraints help prevent deletion or modification of parent keys while dependent records exist.

## 7. Important Data Interpretation Rules

### 7.1 Source values and parsed values

Where raw and parsed fields coexist, the raw source representation should be retained as the primary traceability reference.

Parsed numeric values are convenience fields for structured analysis. They should not replace the source declaration.

### 7.2 Missing and declared values

The following concepts must remain distinct:

- Declared value
- Explicit Nil declaration
- Not declared
- Not applicable
- Information unavailable
- Empty or missing source value

A missing value must not automatically be interpreted as zero, Nil or proof that no relevant information exists.

### 7.3 Criminal and legal information

Pending allegations and cases must not be described as convictions. A source-reported case count, case-table row count and conviction count represent different concepts.

### 7.4 Relationships and business connections

A disclosed relationship or business association does not, by itself, establish beneficial ownership, control, influence or a government connection.

The recorded classification must be interpreted alongside the original disclosure and supporting evidence.

### 7.5 Extraction and reconciliation statuses

Extraction status describes the processing outcome. Identity or mapping status describes the reconciliation process. Neither status independently establishes the truth of a source declaration.

## 8. Source Traceability and Limitations

The database preserves source URLs and raw disclosure text in the relevant normalized tables. Staging records also retain extraction-level source fields.

The platform uses publicly accessible source material, including MyNeta candidate-profile and affidavit-disclosure pages as a secondary public-information source.

Source traceability does not mean that every declaration has been independently verified against an original affidavit, government record, court document or other primary evidence.

Users should consult the original source wherever a consequential research conclusion depends on a particular disclosure.

## 9. Appropriate Use

BHARAT PEP INTELLIGENCE is an open-source research and information-organisation platform.

It supports PEP identification research and enhanced due diligence by making public disclosures easier to retrieve, compare and examine.

It does not:
- Replace analyst judgement or formal customer due diligence.
- Independently establish criminal conduct or wrongdoing.
- Automatically determine PEP status under every jurisdiction's rules.
- Establish beneficial ownership or control without supporting evidence.
- Treat missing information as evidence of wrongdoing.
- Generate an automatic conclusion of financial crime or risk.

The structured data should be used as an input to evidence-based human review, not as a substitute for it.

---

**Document status:** Database structure documented from the inspected MySQL schema and referential-constraint metadata.

**Database:** `bharat_pep_intelligence_2024`

**Project:** BHARAT PEP INTELLIGENCE