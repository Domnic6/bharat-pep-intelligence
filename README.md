# BHARAT PEP INTELLIGENCE

### Open-Source Research Platform for PEP Identification and Enhanced Due Diligence

## 1. Project Overview

**BHARAT PEP INTELLIGENCE** is an open-source research platform designed to organise publicly available information for Politically Exposed Person (PEP) identification and Enhanced Due Diligence (EDD) research.

The platform combines public-source research, structured data extraction, relational database design and candidate-level disclosure presentation. It supports preliminary AML/KYC research and analyst review.

Its purpose is to improve the accessibility, organisation and traceability of public information—not to determine whether an individual has committed wrongdoing or automatically assign a risk rating.

## 2. Research Scope and Dataset

The current project focuses on India's 2024 Lok Sabha elections.

| Coverage measure | Records |
|---|---:|
| Candidate profiles | 545 |
| General-election register entries | 543 |
| Separately registered bye-election entries | 3 |
| Total election-register entries | 546 |

Candidate profiles and election-register entries are different coverage measures. The three bye-election entries are maintained separately in the source register, and profile URLs have not been established for those entries.

The platform should not be interpreted as a complete database of every Indian public representative or every possible public disclosure.

## 3. Research Sections

The platform organises candidate information into six sections:

1. **MP Profile & Public Office** — Candidate identity, profile information and election-related details.
2. **Wealth & Financial Disclosures** — Declared income, assets, liabilities and related financial information.
3. **Relatives, Occupation & Income Disclosures** — Disclosed information concerning relatives, occupations and sources of income.
4. **Business & Government Contracts** — Disclosed business interests, relationships and contract-related information.
5. **Criminal & Legal Disclosures** — Source-disclosed criminal case information, including pending and convicted categories where available.
6. **Sources & Verification** — Source references, evidence traceability, collection methodology and research limitations.

Information presented depends on the availability and structure of the underlying public-source disclosures.

## 4. Data Sources and Methodology

The project uses publicly accessible candidate profile and affidavit-disclosure information published by [MyNeta](https://myneta.info/).

MyNeta is treated as a secondary public-information source. Its published information is not a substitute for original election affidavits, authoritative government records or court documents.

The research and data-processing workflow includes:

1. **Candidate and election-entry preparation:** Election registers and candidate reconciliation records establish candidate and election-entry references.
2. **Source association:** Profile URLs are associated with confirmed candidate-ID matches and available source references.
3. **Page retrieval:** Publicly accessible candidate profile pages are retrieved where source URLs are available.
4. **Disclosure extraction:** Python-based processing and HTML parsing organise available information into structured disclosure categories.
5. **Data preservation:** Relevant source URLs and original disclosure text are retained alongside structured records where available.
6. **Data validation:** Candidate mappings, disclosure records, source references and database relationships are checked during preparation.

Retaining a source URL and original disclosure text supports traceability. It does not establish that the underlying declaration has been independently verified.

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data extraction, parsing, processing and application logic |
| Streamlit | Interactive research platform and candidate interface |
| MySQL 8 | Relational data storage and querying |
| SQL | Data retrieval, joins and candidate-level research records |
| Requests | Retrieval of publicly accessible source pages |
| HTML parsing | Extraction and organisation of source disclosures |
| Pandas | Data processing and tabular presentation |

## 6. Database Design

The database uses a staged extraction and normalised relational structure to organise candidate identities, election entries and public disclosure records.

The current MySQL database contains **21 tables**, organised into three groups:

- 8 core normalised tables
- 3 association tables
- 10 staging tables

### Core normalised tables

| Table | Purpose |
|---|---|
| `candidates` | Central candidate identity records |
| `election_entries` | Individual election entries, constituency, party and source-mapping information |
| `candidate_profiles` | Candidate profile attributes |
| `wealth_disclosures` | Financial and wealth-related disclosures |
| `criminal_legal_disclosures` | Criminal and legal disclosure records |
| `candidate_relationship_disclosures` | Relationship and associated-person disclosures |
| `business_contract_source_disclosures` | Original business and contract source disclosures |
| `business_contract_items` | Structured business and contract disclosure details |

### Association tables

| Table | Purpose |
|---|---|
| `wealth_disclosure_entry_links` | Links wealth disclosures to relevant election entries |
| `criminal_legal_disclosure_entry_links` | Links criminal and legal disclosures to relevant election entries |
| `relationship_disclosure_entry_links` | Links relationship disclosures to relevant election entries |

These tables preserve the relationship between candidate-level disclosure records and individual election entries without unnecessarily duplicating disclosure data.

### Staging tables

| Table | Purpose |
|---|---|
| `stg_bye_election_register` | Separately registered bye-election entries |
| `stg_candidate_reconciliation` | Candidate and election-result reconciliation |
| `stg_candidate_source_register` | Candidate-to-source mapping and acquisition register |
| `stg_general_election_register` | General-election result records |
| `stg_section1_mp_profile` | Extracted candidate-profile information |
| `stg_section1_profile_enrichment` | Additional profile enrichment records |
| `stg_section2_wealth` | Extracted wealth and financial disclosures |
| `stg_section3_relationships` | Extracted relationship disclosures |
| `stg_section4_business_contracts` | Extracted business and contract disclosures |
| `stg_section5_criminal_legal` | Extracted criminal and legal disclosures |

Staging tables preserve source-oriented preparation and extraction records before information is represented in the normalised database.

The database uses declared foreign-key constraints to maintain referential integrity between candidate, election-entry and disclosure records. Association tables connect disclosures to relevant election entries.

The application retrieves candidate and disclosure information through dedicated data-access functions. It uses a read-only database connection for research presentation.

## 7. Data Quality and Evidence Traceability

The project incorporates validation and consistency checks across its source and database records.

Examples of completed checks include:

- Candidate and election-entry reconciliation.
- Candidate-to-disclosure relationship checks.
- Preservation of source references and relevant original disclosure text.
- Validation of criminal and legal disclosure records against their staging references.
- Consistency checks for candidate-level criminal case counts.
- Review of structured business disclosure coverage and missing fields.

The current criminal and legal dataset contains 1,619 disclosure records across 545 candidates, including individual criminal-case disclosures and explicit zero-case declarations.

The business disclosure dataset contains 59 source disclosures and 70 structured business items across 39 candidates.

These figures describe the current project data. They are not measures of wrongdoing, risk or the completeness of an individual's disclosures.

## 8. Responsible Research Principles

The platform follows these principles:

- Preserve source disclosures and their original context.
- Maintain traceability to source records.
- Distinguish source declarations from independent verification.
- Distinguish allegations, pending proceedings and convictions.
- Do not interpret missing information as zero or as evidence of wrongdoing.
- Avoid unsupported conclusions and arbitrary risk scores.
- Treat public-office information as research context, not evidence of misconduct.
- Make information gaps and source limitations visible.

### Important Limitations

BHARAT PEP INTELLIGENCE is an open-source research and information-organisation platform. It:

- Does not independently verify all candidate declarations against original affidavits or authoritative records.
- Does not independently establish beneficial ownership, business relationships or government connections.
- Does not determine criminal guilt or infer guilt from pending proceedings.
- Does not automatically classify individuals as suspicious or assign HIGH, MEDIUM or LOW risk ratings.
- Does not replace institutional AML/KYC policies, risk-based customer due diligence or professional analyst judgment.

Information should be independently checked against appropriate authoritative records before operational decisions are made.

## 9. Repository Structure

The project is organised into application code, data-processing scripts, research documentation, and local data/configuration directories.

```text
bharat_risk_osint/
│
├── app/
│   ├── app.py
│   ├── data.py
│   └── database.py
│
├── scripts/
│   ├── 10_full_refresh_2024.py
│   └── Supporting extraction, validation and processing scripts
│
├── docs/
│   ├── METHODOLOGY.md
│   └── DATA_DICTIONARY.md
│
├── data_raw/                 # Local source data; excluded from public repository
├── data_clean/               # Processed datasets; excluded from public repository
├── .streamlit/               # Local application configuration
├── .gitignore
├── requirements.txt
└── README.md
```

The `app/` directory contains the Streamlit application and database access modules. The `scripts/` directory contains the data extraction, processing and validation utilities. The `docs/` directory contains the research methodology and database data dictionary.

Local datasets, credentials and selected local research or development artifacts are excluded from the intended public repository through `.gitignore` rules. Other processing and validation scripts are retained as part of the project's development history and reproducibility.

## 10. Local Application Setup

### Requirements

- Python 3
- MySQL 8
- Project database and required local datasets
- Access to relevant public-source pages for independent reproduction

### Install dependencies

Ensure Python 3 and pip are installed, then run from the project root:

```powershell
python -m pip install -r requirements.txt
```

### Configure the database connection

Configure the required database connection settings through the application's local Streamlit secrets or supported environment configuration.

The application database account should have only the permissions required for read-only research access.

Do not publish database credentials, local secrets, private datasets or database backups in a public repository.

### Run the application

From the project root:

```powershell
python -m streamlit run app/app.py
```

A working installation requires the project database and appropriate local configuration. Local raw source files, processed datasets and database backups are not distributed as part of the public repository.

## 11. Project Purpose

BHARAT PEP INTELLIGENCE demonstrates practical capabilities in:

- Public-source research and information collection.
- Candidate and source reconciliation.
- Python-based data extraction and processing.
- SQL and relational database design.
- Data-quality validation and evidence traceability.
- AML/KYC-oriented disclosure research.
- Responsible interpretation of public information.
- Development of an interactive research application.

---

**BHARAT PEP INTELLIGENCE**

*Open-Source Research Platform for PEP Identification and Enhanced Due Diligence*