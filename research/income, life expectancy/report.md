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

## 1. Multi-Hop Pathways (income $\rightarrow$ life expectancy)
The GNN identifies a complex architecture where income does not merely "cause" longevity, but operates through structural and socio-economic proxies. We can map the mechanical links as follows:

*   **The Absolute Poverty Pathway:** 
    $\text{Income} \rightarrow \text{Percent below 100\%/200\% FPL} \rightarrow \text{Low Life Expectancy (Percentile)} \rightarrow \text{Life Expectancy (years)}$
    *   *Mechanism:* Absolute poverty acts as a threshold effect. Falling below the Federal Poverty Line (FPL) triggers acute deprivation in nutrition, sanitation, and primary healthcare, which creates a non-linear drop in life expectancy.

*   **The Wealth-Stability Pathway (Asset-Based):**
    $\text{Income} \rightarrow \text{Median Value of Owner-Occupied Housing} \rightarrow \text{Life Expectancy (years)}$
    *   *Mechanism:* Housing value serves as a proxy for generational wealth and neighborhood quality. High-value housing correlates with lower environmental toxins (lead, smog), better access to green spaces, and higher psychological stability, all of which extend longevity.

*   **The Relative Deprivation Pathway:**
    $\text{Income} \rightarrow \text{Median Household Income as \% of Area Median Income (AMI)} \rightarrow \text{Life Expectancy (years)}$
    *   *Mechanism:* This reflects "relative poverty." Living in a high-cost area with a low percentage of the AMI suggests higher stress levels and decreased purchasing power for health-promoting services, regardless of the nominal income figure.

---

## 2. Testable Cross-Domain Hypotheses
Based on the bridging variables, the following hypotheses are proposed for empirical validation:

*   **H1 (The Wealth Buffer Hypothesis):** In cohorts with identical annual incomes, individuals in the top percentile of *Median Owner-Occupied Housing Value* will exhibit significantly higher life expectancy than those in the bottom percentile, suggesting that accumulated assets provide a "health buffer" against income volatility.
*   **H2 (The Poverty Threshold Nonlinearity):** The correlation between income and life expectancy is significantly stronger (steeper slope) for populations below the *200% Federal Poverty Line* than for those above it, indicating a "floor effect" where basic needs must be met before income gains yield marginal longevity returns.
*   **H3 (Relative vs. Absolute Deprivation):** *Median Household Income as a \% of AMI* is a more accurate predictor of "Low Life Expectancy Percentiles" than absolute nominal income, suggesting that regional socio-economic disparities drive health outcomes more than raw currency totals.

---

## 3. Likely Confounders & Missing Covariates
To avoid collider bias and spurious correlations, the following must be controlled:

*   **Environmental Co-factors:** Air quality (PM2.5) and water safety. Housing value often clusters by geography; high-value homes are typically far from industrial zones.
*   **Healthcare Access/Infrastructure:** The density of primary care physicians and hospitals per capita in the area. Income may drive health, but only if the infrastructure exists to convert that income into care.
*   **Behavioral/Lifestyle Mediators:** Rates of smoking, obesity, and physical activity. These are often co-linear with both income and life expectancy.
*   **Education Level:** Educational attainment is a strong confounder that influences both the *Income* domain (earning potential) and the *Life Expectancy* domain (health literacy).

---

## 4. Reusable Datasets
The following data sources provided the bridging variables for this analysis:

*   **Socio-Economic & Health Metrics (Life Expectancy, FPL, Housing Value):**
    [https://doi.org/10.7910/DVN/B6ULET](https://doi.org/10.7910/DVN/B6ULET)
*   **Income Distribution & Area Median Income (AMI):**
    [https://doi.org/10.7910/DVN/TPZ0OA](https://doi.org/10.7910/DVN/TPZ0OA)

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
