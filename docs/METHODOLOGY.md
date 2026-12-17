# BHARAT PEP INTELLIGENCE

## Research Methodology

### Open-Source Research Platform for PEP Identification and Enhanced Due Diligence

## 1. Purpose and Scope

BHARAT PEP INTELLIGENCE is an open-source research platform that organises publicly available information relating to candidates who contested India's 2024 Lok Sabha elections.

The project demonstrates a structured approach to public-source research, candidate reconciliation, data extraction, validation, relational database design and candidate-level disclosure presentation. Its intended application is preliminary Politically Exposed Person (PEP) identification and Enhanced Due Diligence (EDD) research relevant to Anti-Money Laundering (AML) and Know Your Customer (KYC) workflows.

The current research dataset comprises:

| Coverage measure | Records |
|---|---:|
| Candidate profiles | 545 |
| General-election register entries | 543 |
| Separately registered bye-election entries | 3 |
| Total election-register entries | 546 |

Candidate profiles and election-register entries represent different measures. A candidate may be associated with election-entry records, while the three separately registered bye-election entries do not have established candidate profile URLs in the current source register.

The platform does not claim complete coverage of every Indian public representative, every election participant or every publicly available disclosure.

The research is organised into six sections:

1. **MP Profile & Public Office:** Candidate identity, profile information and election-related details.
2. **Wealth & Financial Disclosures:** Declared income, assets, liabilities and related financial information.
3. **Relatives, Occupation & Income Disclosures:** Disclosed information concerning relatives, occupations and sources of income.
4. **Business & Government Contracts:** Disclosed business interests, relationships and contract-related information.
5. **Criminal & Legal Disclosures:** Source-disclosed criminal and legal information, including pending and convicted categories where available.
6. **Sources & Verification:** Source references, evidence traceability, collection methodology and research limitations.

## 2. Data Sources and Candidate Reconciliation

### 2.1 Primary research source

The project uses publicly accessible candidate profile and affidavit-disclosure information published by **MyNeta**:

https://myneta.info/

MyNeta is treated as a secondary public-information source. Its published information is not a substitute for original election affidavits, authoritative government records or court documents.

The source material is used to organise candidate-level information and relevant disclosures for further research and verification.

### 2.2 Election-entry preparation

The source preparation process distinguishes between the general-election register and separately maintained bye-election entries.

The current source-register preparation uses:

- General-election register containing 543 entries.
- Bye-election register containing 3 entries.
- Candidate reconciliation records for the 543 general-election entries.
- A baseline candidate dataset used during candidate-ID and profile-reference reconciliation.
- A consolidated candidate source register containing 546 election entries.

Candidate IDs are associated with general-election entries through the reconciliation process. Profile URLs are retrieved from the baseline records where a candidate ID is confirmed and an appropriate URL is available.

Suggested candidate IDs alone are not treated as confirmed identity matches.

The three bye-election entries are maintained separately. Their profile URLs have not been established in the current source register.

### 2.3 Source association and traceability

The candidate source register maintains election-entry information, candidate mapping details, profile references and source-availability statuses.

Relevant source references are retained with extracted disclosure records where available.

A retained source URL establishes a path for reviewing the underlying published information. It does not establish independent verification of the declaration or the identity and accuracy of every extracted field.

## 3. Data Collection and Extraction

The project uses Python-based processing, HTTP retrieval and HTML parsing to collect and organise publicly accessible source information.

The extraction workflow consists of the following stages:

1. **Source preparation:** Election registers and candidate reconciliation records are prepared and checked.
2. **Candidate mapping:** Confirmed candidate IDs are associated with available profile references.
3. **Page retrieval:** Publicly accessible candidate profile pages are retrieved where URLs are available.
4. **HTML parsing:** Relevant disclosure sections and source tables are located and processed.
5. **Structured extraction:** Available disclosures are organised into category-specific records.
6. **Source preservation:** Original disclosure text and relevant source URLs are retained where available.
7. **Data validation:** Extracted records and candidate relationships are checked before database use.

### 3.1 Wealth and financial disclosures

Financial information is organised into structured disclosure records, including income, assets and liabilities.

Relevant fields retain the source-reported amount, structured numeric values where extraction is possible, disclosure status and original disclosure text.

Financial-year information and relationship context are retained where available.

Numeric extraction is not treated as proof that the underlying declaration has been independently audited or verified.

### 3.2 Criminal and legal disclosures

Criminal and legal information is organised into candidate-linked disclosure records.

The data model distinguishes individual criminal-case disclosures from explicit zero-case declarations.

Where available, case-level fields preserve information such as:

- Case category and sequence.
- FIR or crime number.
- Case number and court.
- IPC provisions and other legal provisions.
- Charges framed and related dates.
- Conviction and appeal-related information.
- Original source row and source URL.

A source declaration indicating zero criminal cases is preserved as a distinct disclosure rather than being treated as a missing record.

Pending cases and allegations are not treated as convictions. Conviction-related dates and punishment information are presented only where the source record identifies a convicted category.

### 3.3 Relationship, occupation and income disclosures

Relationship-related records organise disclosed information concerning the candidate and related persons.

The structured records distinguish disclosure types, relationship information, raw source wording and disclosure status.

Occupation and income-source information are presented separately from other relationship-related disclosures where the source provides those distinctions.

Missing or unclear information is not automatically interpreted as an absence of an occupation, income source or relationship.

### 3.4 Business and government-contract disclosures

Business and contract information is maintained through source-level disclosures and associated structured items.

The data model distinguishes the original source disclosure from individual structured business or contract items.

Where available, structured fields include:

- Entity name and entity type.
- Associated person.
- Relationship type.
- Government or PSU connection.
- Business or contract details.
- Counterparty.
- Document reference.
- Disclosed date and validity or term.
- Amount and amount type.
- Original disclosure text and source URL.

Not every source disclosure contains all these fields. Missing structured fields are treated as information gaps rather than evidence that the underlying information does not exist.

A disclosed government or PSU connection is not, by itself, evidence of wrongdoing.

## 4. Data Cleaning and Standardisation

The extracted information is organised for consistent storage, querying and candidate-level presentation while preserving the meaning of the original source.

### 4.1 Candidate identification

Candidate identifiers provide consistent references between candidate master records, candidate profiles, election entries and disclosure records.

Election-entry records and candidate profiles are maintained as distinct entities. Their relationship is established through the relevant database keys and reconciliation records.

Candidate and election-entry checks are used to identify missing, unresolved or inconsistent mappings.

### 4.2 Missing and ambiguous values

Missing information is handled according to the available source evidence.

The following distinctions are maintained:

- Explicit zero declarations are not treated as missing information.
- Nil, NA, No and Not Applicable are not automatically treated as interchangeable.
- Blank or unclear source values are not automatically interpreted as zero.
- Missing values are not evidence of adverse activity or wrongdoing.
- Information unavailable in the captured disclosure does not establish that the information does not exist elsewhere.

### 4.3 Disclosure status

Disclosure statuses are presented in a human-readable form:

| Public-facing status | Interpretation |
|---|---|
| Declared | A substantive disclosure is present in the captured source record. |
| Not declared | The source explicitly indicates a non-substantive declaration such as Nil, No, NA or Not Applicable, where applicable. |
| Information unavailable | The captured source value is blank, unclear or insufficient for a reliable interpretation. |

Original source wording is retained where relevant so that standardised presentation does not replace the underlying declaration.

### 4.4 Financial values

Financial amounts are retained in their source form alongside structured numeric values where extraction is successful.

Approximate presentation or formatting does not change the source declaration and should not be interpreted as an independently verified valuation.

### 4.5 Preservation of source information

Relevant original disclosure text and source URLs are retained to support traceability and subsequent review.

Standardisation is intended to improve consistency and usability, not to alter the meaning or evidentiary status of the source information.

## 5. Data Quality and Validation

Data-quality checks are performed across source preparation, extraction and database relationships.

### 5.1 Candidate and election-entry validation

The source preparation process checks:

- General-election register entry count.
- Bye-election register entry count.
- Consolidated election-entry count.
- Uniqueness of election-entry keys.
- Candidate reconciliation references.
- Availability of candidate IDs and profile URLs.
- Distinction between confirmed and unresolved candidate mappings.

The current project contains 545 candidate profiles and 546 election-register entries.

### 5.2 Criminal and legal disclosure validation

The current `criminal_legal_disclosures` table contains:

| Measure | Records |
|---|---:|
| Total disclosure records | 1,619 |
| Candidates represented | 545 |
| Individual criminal-case disclosures | 1,325 |
| Explicit zero-case declarations | 294 |

Validation checks confirmed the relationship between the normalised records and their staging references, with no identified field mismatches, missing disclosures or broken candidate links in the completed checks.

Candidate-level case counts are repeated across associated case rows where applicable. These candidate-level totals must not be summed across individual case records.

### 5.3 Business disclosure validation

The current business disclosure dataset contains:

| Measure | Records |
|---|---:|
| Source disclosure records | 59 |
| Structured business items | 70 |
| Candidates represented | 39 |

The structured fields have different levels of coverage. Associated-person information, relationship information, government-connection status, contract details and item source URLs are available across all 70 structured items in the completed checks.

Other fields, including entity names, counterparties, document references, dates and amounts, are present only where captured in the source.

The absence of a structured value does not establish that the information is absent from the original disclosure or other records.

### 5.4 Database relationship validation

The database checks cover candidate-to-profile relationships, election-entry associations, disclosure-to-candidate relationships and source-staging references.

Completed checks include criminal and legal disclosure relationships and business source-to-item associations.

These checks establish selected structural and referential integrity conditions. They do not establish that every source declaration is factually accurate or complete.

### 5.5 Validation limitations

Validation of database structure, record counts and source references is not equivalent to independent verification of the underlying facts.

Original affidavits, government records, corporate records and court documents may be required for further verification, depending on the research question.

## 6. Database Design and Organisation

MySQL 8 is used to maintain candidate, election-entry, profile and disclosure information in a relational structure.

The database uses staging tables for source-oriented preparation and normalised tables for application-level retrieval.

### 6.1 Core normalised tables

| Table | Purpose |
|---|---|
| `candidates` | Candidate master records and candidate identifiers. |
| `election_entries` | Election-entry details, constituency, party and source-mapping information. |
| `candidate_profiles` | Candidate profile attributes. |
| `wealth_disclosures` | Financial and wealth-related disclosures. |
| `criminal_legal_disclosures` | Criminal and legal disclosure records. |
| `candidate_relationship_disclosures` | Relationship, occupation and income-source disclosures. |
| `business_contract_source_disclosures` | Original business and contract source disclosures. |
| `business_contract_items` | Structured business and contract disclosure details. |

### 6.2 Staging structure

Staging tables retain source-oriented preparation records before their information is represented in the normalised database.

They support candidate reconciliation, source-register preparation and disclosure extraction.

### 6.3 Relational structure

Candidate records serve as the central reference for candidate-level information.

Election entries are associated with candidates through their respective database keys. Disclosure records are linked to candidate records, while business items are linked to their corresponding source disclosures.

This structure separates candidate-level information from individual disclosure records and supports candidate-level as well as disclosure-level queries.

### 6.4 Application data access

The Streamlit application retrieves information through dedicated data-access functions.

The application uses a read-only database connection for research presentation. Candidate profiles, election entries and disclosure records are retrieved through parameterised queries and presented in separate research sections.

The application is intended for structured information access and review rather than database modification or automatic risk scoring.

## 7. Responsible Use and Analytical Limitations

The platform organises publicly available information for preliminary research and due diligence purposes. A source disclosure does not, by itself, establish wrongdoing or financial-crime risk.

### 7.1 Criminal and legal information

- A reported criminal case is not equivalent to a conviction.
- Pending proceedings and allegations must not be treated as findings of guilt.
- Conviction information must be interpreted in its recorded legal context.
- Source-reported information should be checked against relevant court or official records before operational conclusions are drawn.

### 7.2 Wealth and financial information

- Declared income, assets and liabilities represent source-reported disclosures, not independently audited financial statements.
- Missing or blank values must not automatically be interpreted as zero.
- Financial amounts and changes in disclosed wealth do not independently establish suspicious financial activity.
- Source declarations may require further checks of source of wealth and source of funds.

### 7.3 Relationships and business interests

- Disclosed relationships and business interests require context and further verification where relevant.
- A business association or government contract does not independently establish beneficial ownership, conflict of interest, corruption or financial misconduct.
- Missing structured information does not prove that an underlying relationship or interest does not exist.

### 7.4 Public office and PEP context

Public office and political exposure may be relevant considerations in AML/KYC due diligence.

PEP classification is a preventive AML measure and is not an allegation of wrongdoing. Classification must be considered in the context of applicable regulatory definitions, the public function involved and the relevant customer relationship.

Public-office status alone does not establish that an individual presents a higher likelihood of financial crime.

### 7.5 Analytical limitations

BHARAT PEP INTELLIGENCE does not:

- Determine whether an individual is involved in financial crime.
- Independently verify every declaration against authoritative records.
- Establish beneficial ownership or all business relationships.
- Infer guilt from pending proceedings or allegations.
- Automatically assign criminality or risk scores.
- Replace institutional AML/KYC procedures, risk-based due diligence or professional analyst judgement.

The platform supports preliminary research and evidence organisation. Decisions require appropriate independent verification and institutional assessment.

## 8. Reproducibility and Project Execution

The project uses Python, Streamlit and MySQL to organise and present the collected public-source information.

### 8.1 Environment and dependencies

The application requires:

- Python 3.
- MySQL 8.
- Project database and required local datasets.
- Python dependencies listed in `requirements.txt`.
- Local database connection configuration.

Dependencies can be installed using:

```powershell
python -m pip install -r requirements.txt
```

### 8.2 Database configuration

The application database connection is configured through local Streamlit secrets or supported environment configuration.

The application uses a read-only database account for research presentation.

Credentials, local secrets and private database configuration must not be included in the public repository.

### 8.3 Running the application

From the project root, run:

```powershell
python -m streamlit run app/app.py
```

A working local installation requires the appropriate database, configuration and project data.

### 8.4 Data availability

Raw source files, cleaned datasets, downloaded pages and database backups are not distributed as part of the public repository.

Independent reproduction requires obtaining or recreating the relevant source datasets and configuring a local database environment.

The documented source references and processing approach support further investigation, subject to the availability and accessibility of the underlying public information.

## 9. Methodological Summary

BHARAT PEP INTELLIGENCE combines candidate reconciliation, public-source information collection, structured disclosure extraction, relational database design, data-quality checks and candidate-level presentation.

Its methodological emphasis is on:

- Traceability to publicly accessible source information.
- Preservation of original disclosure context.
- Distinction between source declarations and independent verification.
- Consistent handling of missing, zero and ambiguous values.
- Separation of candidate-level and disclosure-level information.
- Responsible interpretation of criminal, financial and business disclosures.

The platform is an open-source research and information-organisation tool. It supports, but does not replace, independent verification, professional judgement or institutional AML/KYC due diligence.

---

**BHARAT PEP INTELLIGENCE**

*Open-Source Research Platform for PEP Identification and Enhanced Due Diligence*