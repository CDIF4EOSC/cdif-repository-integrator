## What This Analysis Checks

> **Research Objective:** How strongly do household income, GDP per capita, healthcare expenditure, and schooling explain differences in life expectancy at birth across countries (2000–2026)?

- **Target Domains:** `income -> life expectancy`
- **Spatial Filter (`--region`):** `Global (all regions)` (matched against dataset title & variable metadata)
- **Temporal Window (`--start-date` / `--end-date`):** `2000 / 2026` (matched against `valid_at` / dataset year)
- **GNN Scoring:** 2-layer APPNP `H_gnn` embeddings from `codata/cdif-leppard` — ranks `InstanceVariable`s that simultaneously sit close to **all** target domains (`0.60 * min_k(s_k) + 0.40 * geom_mean(s_k)`, suitability threshold `>= 0.55`)
- **Noise Filtering:** Excludes generic coordinate, timestamp, ID, and administrative columns (`Latitude`, `Longitude`, `Date`, `ID`, `Country`, etc.)
- **LLM Enrichment (`gemma4:31b-cloud`):** Generates clean scientific variable names, 1-sentence descriptions, QUDT units, testable hypotheses, and confounder analysis

## GNN Network Dataset Availability (`codata/cdif-leppard`)

- **Total datasets in scope:** 3,323 (58,465 variables)
- **Suitable cross-domain datasets** (bridge score >= 0.55): **2**
- **Per-domain dataset coverage:**
  - **income**: 1,060 datasets
  - **life expectancy**: 3,092 datasets
- **All suitable datasets (2):**
  - [Climate and Economic Justice Screening Tool (CEJST)](https://doi.org/10.7910/DVN/B6ULET)
  - [Extracted Data From: Climate and Economic Justice Screening Tool 1.0](https://doi.org/10.7910/DVN/TPZ0OA)

---

# Interdisciplinary Analysis Report: Income $\rightarrow$ Life Expectancy

## 1. Multi-Hop Pathways (Income $\rightarrow$ Life Expectancy)
The GNN identifies that the relationship between income and life expectancy is not a simple linear correlation but a multi-dimensional pathway mediated by socio-economic stability and demographic composition. We can map three primary mechanical pathways:

*   **The Material Deprivation Pathway (Direct Poverty $\rightarrow$ Health):**
    $\text{Income} \rightarrow \text{Federal Poverty Line \%} \rightarrow \text{Low Life Expectancy (Percentile)} \rightarrow \text{Life Expectancy}$
    This pathway suggests a "floor effect," where falling below 100% or 200% of the Federal Poverty Line triggers a cascade of health deficits (malnutrition, lack of preventative care) that directly lowers life expectancy.

*   **The Asset-Based Stability Pathway (Wealth $\rightarrow$ Environment):**
    $\text{Income} \rightarrow \text{Median Owner-Occupied Housing Value} \rightarrow \text{Life Expectancy}$
    The high bridge scores for housing value suggest that income is converted into residential equity. This acts as a proxy for "neighborhood effects"—higher housing values correlate with better air quality, lower crime, and proximity to high-quality healthcare providers, which indirectly extend life.

*   **The Demographic Distribution Pathway (Age Structure $\rightarrow$ Health Outcomes):**
    $\text{Income} \rightarrow \text{Age Distribution (\% under 10, 10-64, 64+)} \rightarrow \text{Life Expectancy}$
    The presence of age-specific bridging variables indicates that income levels correlate with the demographic makeup of a region. Higher-income areas may attract older, healthier retirees (64+) or support healthier developmental trajectories for children (under 10), shifting the aggregate life expectancy of the cohort.

---

## 2. Testable Cross-Domain Hypotheses

*   **H1: The Housing Buffer Hypothesis.** 
    *   *Statement:* In areas with identical median household incomes, populations with higher median owner-occupied housing values will exhibit significantly higher life expectancy than those in rental-dominant areas.
    *   *Falsification:* If life expectancy remains constant across varying housing equity levels when income is controlled, the "Asset-Based Stability" pathway is invalidated.

*   **H2: The Poverty Threshold Non-Linearity Hypothesis.** 
    *   *Statement:* The negative impact on life expectancy is significantly more pronounced when moving from 200% to <100% of the Federal Poverty Line than when moving from 400% to 200%.
    *   *Falsification:* If the decrease in life expectancy is linear across all income percentiles regardless of the poverty line threshold.

*   **H3: The Developmental Lifecycle Hypothesis.** 
    *   *Statement:* The correlation between income and life expectancy is strongest in populations with a higher percentage of individuals under age 10, suggesting that early-life income is a stronger predictor of ultimate life expectancy than mid-life income.
    *   *Falsification:* If the income $\rightarrow$ life expectancy bridge score is uniform across all age brackets (under 10, 10-64, 64+).

---

## 3. Likely Confounders & Missing Covariates

To avoid spurious correlations or collider bias, the following must be controlled:

*   **Healthcare Access/Insurance Density:** Income provides the *means* to pay for healthcare, but the *availability* of clinics (healthcare deserts) is a critical mediator. Without this, we may overattribute life expectancy to income itself rather than infrastructure.
*   **Environmental Toxins (Pollution/Lead):** High-income areas often have lower exposure to industrial pollutants. This is a confounder that correlates with both housing value and life expectancy.
*   **Educational Attainment:** Education often mediates the relationship between income and health behaviors (diet, smoking, exercise), potentially acting as a hidden driver for both variables.
*   **Race and Systemic Bias:** In many datasets, income and housing value are proxies for systemic racial disparities, which independently influence health outcomes via stress (allostatic load) and quality of care.

---

## 4. Reusable Datasets

The following data sources provided the bridging variables for this analysis:

*   **Socio-Economic and Health Metrics (Life Expectancy, Poverty Line, Housing Value):**
    *   DOI: [https://doi.org/10.7910/DVN/B6ULET](https://doi.org/10.7910/DVN/B6ULET)
*   **Income and Demographic Distribution (Area Median Income, Age Brackets):**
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
