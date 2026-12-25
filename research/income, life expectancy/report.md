## What This Analysis Checks

> **Research Objective:** How strongly do household income, GDP per capita, healthcare expenditure, and schooling explain differences in life expectancy at birth across countries (2000–2026)?

> **Automated Discovery Draft — Not a Validated Study Design:**
> - **Machine-curated & unreviewed:** GNN bridge scores reflect metadata/graph proximity in `codata/cdif-leppard`, **not** statistical correlation or causal evidence. Human domain review is required.
> - **Unverified source files:** Source Dataverse/repository records have not been opened or checksum-verified; confirm exact column names, versions, licenses, and observation periods before analysis.
> - **Reproducibility prerequisites:** A verified join key (e.g., census tract / FIPS / country code), file checksums, missing-data rules, and a pre-registered analysis plan are required before running statistical models.
> - **Temporal & causal caveats:** Search window filters (`--start-date`/`--end-date`) do **not** guarantee temporal ordering of underlying survey waves. Area-level associations are subject to ecological fallacy, confounding (education, demographics, healthcare access, environment), and reverse causality.

- **Target Domains:** `income -> life expectancy`
- **Spatial Filter (`--region`):** `US,United States` (matched against dataset title & variable metadata)
- **Temporal Window (`--start-date` / `--end-date`):** `2000 / 2026` (matched against `valid_at` / dataset year)
- **GNN Scoring:** 2-layer APPNP `H_gnn` embeddings from `codata/cdif-leppard` — ranks `InstanceVariable`s that simultaneously sit close to **all** target domains (`0.60 * min_k(s_k) + 0.40 * geom_mean(s_k)`, suitability threshold `>= 0.55`)
- **Noise Filtering:** Excludes generic coordinate, timestamp, ID, and administrative columns (`Latitude`, `Longitude`, `Date`, `ID`, `Country`, etc.)
- **LLM Enrichment (`gemma4:31b-cloud`):** Generates clean scientific variable names, 1-sentence descriptions, QUDT units, testable hypotheses, and confounder analysis

## GNN Network Dataset Availability (`codata/cdif-leppard`)

- **Total datasets in scope:** 1,355 (11,585 variables)
- **Suitable cross-domain datasets** (bridge score >= 0.55): **2**
- **Per-domain dataset coverage:**
  - **income**: 536 datasets
  - **life expectancy**: 1,196 datasets
- **All suitable datasets (2):**
  - [Climate and Economic Justice Screening Tool (CEJST)](https://doi.org/10.7910/DVN/B6ULET)
  - [Extracted Data From: Climate and Economic Justice Screening Tool 1.0](https://doi.org/10.7910/DVN/TPZ0OA)

---

# Interdisciplinary Analysis Report: Income $\rightarrow$ Life Expectancy
**Analysis Framework:** Graph Neural Network (GNN) Bridge Variable Identification
**Domains:** Socioeconomic Status (Income) $\rightarrow$ Public Health Outcomes (Life Expectancy)

---

### 1. Multi-Hop Pathways (income $\rightarrow$ life expectancy)
The GNN identifies that the relationship between income and longevity is not a direct linear jump but is mediated through structural and relative socioeconomic indicators. The mechanical links can be mapped via three primary pathways:

*   **The Absolute Deprivation Pathway:**
    $\text{Income} \rightarrow \text{Individuals below 200\% FPL} \rightarrow \text{Low Life Expectancy (Percentile)}$
    Mechanical link: Low income correlates with high percentages of the population falling below the Federal Poverty Line (FPL). This creates a baseline of "absolute deprivation" where lack of access to basic caloric needs and primary healthcare directly truncates life expectancy.

*   **The Relative Socioeconomic Status (SES) Pathway:**
    $\text{Income} \rightarrow \text{Median HH Income as \% of Area Median} \rightarrow \text{Life Expectancy}$
    Mechanical link: This pathway suggests that *relative* wealth within a specific geographic area matters. It reflects the "social gradient in health," where relative status influences psychosocial stress, social capital, and the quality of local neighborhood infrastructure.

*   **The Asset-Wealth Buffer Pathway:**
    $\text{Income} \rightarrow \text{Median Value of Owner-Occupied Housing} \rightarrow \text{Life Expectancy}$
    Mechanical link: Income is converted into housing equity. Housing acts as a bridge because it determines environmental exposure (e.g., lead, pollution), stability (protection from homelessness), and the ability to leverage equity for emergency health expenditures.

---

### 2. Testable Cross-Domain Hypotheses
Based on the bridging variables, the following hypotheses are proposed for empirical validation:

*   **H1 (The Relative Wealth Hypothesis):** In areas with high income inequality, the "Median household income as a percent of area median income" will be a stronger predictor of life expectancy than absolute median income.
*   **H2 (The Housing Equity Buffer):** Controlling for annual income, individuals in the top 25th percentile of "Median value of owner-occupied housing" will exhibit higher life expectancy than those in the bottom 25th percentile, regardless of current income flux.
*   **H3 (The Poverty Threshold Nonlinearity):** The impact of income on life expectancy is non-linear, with a sharp "cliff" effect occurring specifically when the "Percent of individuals below 200% Federal Poverty Line" exceeds a critical community threshold (e.g., 20%).

---

### 3. Likely Confounders & Missing Covariates
To avoid spurious correlations or collider bias, the following variables must be integrated into the model:

*   **Environmental Toxins (Missing Covariate):** Housing value is a proxy for neighborhood quality. However, proximity to industrial zones or "food deserts" may independently lower life expectancy regardless of the resident's income.
*   **Healthcare Infrastructure Access (Confounder):** The presence of tertiary care hospitals in a high-income area may inflate the "Income $\rightarrow$ Life Expectancy" link, whereas low-income areas may suffer from "medical deserts."
*   **Educational Attainment (Confounder):** Education often drives both income and health literacy/behaviors. Failing to control for education may lead to an overestimation of the direct effect of income on longevity.
*   **Age Distribution (Collider Bias):** Wealthier areas often have older populations who have had more time to accumulate assets (housing value), potentially confounding the relationship between current income and life expectancy.

---

### 4. Reusable Datasets
The following datasets provided the bridging variables for this analysis and are recommended for further longitudinal study:

*   **Health and Poverty Metrics (Life Expectancy, FPL Percentiles):**
    *   DOI: [https://doi.org/10.7910/DVN/B6ULET](https://doi.org/10.7910/DVN/B6ULET)
*   **Economic and Housing Metrics (Area Median Income, Housing Values):**
    *   DOI: [https://doi.org/10.7910/DVN/TPZ0OA](https://doi.org/10.7910/DVN/TPZ0OA)

---

## Variable Integration Guide (CDIF 1.1 + QUDT + GNN)

### 1. Best-Fit Scientific Variables (Full GNN + Unit + Ontology Support)

| Category | Example Variables | Supported Standards / Units |
| :--- | :--- | :--- |
| **Climate & Meteorology** | Air temperature, precipitation, atmospheric pressure, wind speed, solar irradiance, humidity | `°C`/`K`/`°F`, `mm`, `hPa`/`Pa`/`bar`, `m/s`/`km/h`, `W/m²`, `%` · **CF Standard Names**, **QUDT** |
| **Hydrology & Water Quality** | Water temperature, dissolved oxygen, pH, turbidity, conductivity, river discharge, nitrate/phosphate, CH₄/CO₂ flux | `°C`, `mg/L`/`µg/L`/`ng/L`, `NTU`, `µS/cm`/`mS/cm`, `m³/s`/`L/s` · **CF**, **QUDT** |
| **Soil & Earth Observation** | Soil organic carbon (SOC), clay/sand fraction, bulk density, soil pH, NDVI, elevation, slope | `%`, `g/kg`, `m`, `°` · **QUDT**, **CF** |
| **Biodiversity & Ecology** | Chlorophyll-a, biomass, species richness, abundance, taxon/species name, habitat type | `µg/L`, `g/m²`, counts · **Darwin Core (DwC)**, **CF** |
| **Public Health & Socio-Economic** | Life expectancy, mortality rate, BMI, GDP, schooling years, population, expenditure | `yr`, `kg/m²`, `USD`, `%`, `per 1000` · **QUDT**, **CDIF 1.1** |
| **ML / Benchmark & Tabular Fields** | Any structured CSV/TSV, Croissant 1.0 (`recordSet.field`), or Hugging Face dataset column | `xsd:double`, `xsd:integer`, `xsd:boolean`, `xsd:string` |

### 2. Structural / Index Columns (Filtered Out of Scientific Bridges)
- **Identifiers:** `ID`, `FID`, `UUID`, `Sample_ID`, `Station_Code`
- **Coordinates & Time:** `Latitude`, `Longitude`, `Date`, `Year`, `Timestamp` *(represented as `schema:spatialCoverage` and `schema:temporalCoverage`)*
- **Admin / Free-text:** `Country`, `Region`, `Site`, `Observer`, `Notes`

### 3. Minimum Requirements for CDIF 1.1 Integration
- **Required:** Column/variable name (`schema:name`) + source dataset URL/DOI (`prov:wasDerivedFrom`).
- **Auto-restored if missing:** `cdif:physicalDataType`, `schema:description`, `schema:unitText`, QUDT `schema:unitCode`, `pint` unit equivalents (`schema:additionalProperty`), `schema:propertyID` (CF / QUDT QuantityKind / Darwin Core), and `schema:sameAs` (`codata/cdif-leppard`).
