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
- **Suitable cross-domain datasets** (bridge score >= 0.55): **1**
- **Per-domain dataset coverage:**
  - **income**: 1,060 datasets
  - **life expectancy**: 3,092 datasets
- **All suitable datasets (1):**
  - [Extracted Data From: Climate and Economic Justice Screening Tool 1.0](https://doi.org/10.7910/DVN/TPZ0OA)

---

# Interdisciplinary Analysis Report: Income $\rightarrow$ Life Expectancy
**Analysis Engine:** Graph Neural Network (codata/cdif-leppard)  
**Bridging Variable:** Low life expectancy (percentile) [%]

---

### 1. Multi-Hop Pathways (income $\rightarrow$ life expectancy)
The GNN identifies a high bridge score (0.637), suggesting that the relationship between income and life expectancy is not a simple linear correlation but is mediated through the **structural distribution of health outcomes** within a population.

**The Mechanical Pathway:**
$$\text{Income} \xrightarrow{\text{Step 1}} \text{Socio-Economic Stratification} \xrightarrow{\text{Step 2}} \text{Low Life Expectancy Percentile} \xrightarrow{\text{Step 3}} \text{Aggregate Life Expectancy}$$

*   **Step 1 $\rightarrow$ Step 2:** Income does not act uniformly. Instead, it determines the *size and depth* of the "bottom percentile" (the proportion of the population falling into the lowest life expectancy brackets). Low-income environments correlate with higher concentrations of people in these critical percentiles due to systemic lack of access to preventative care and chronic environmental stressors.
*   **Step 2 $\rightarrow$ Step 3:** The "Low life expectancy (percentile)" acts as a weight. As the percentage of the population in the lowest percentile increases, it drags down the mean life expectancy of the entire domain, creating a non-linear "floor effect" where extreme poverty creates a disproportionate drop in overall population longevity.

---

### 2. Testable Cross-Domain Hypotheses
Based on the bridging variable, the following hypotheses can be empirically tested:

*   **H1 (The Floor Effect):** In regions where the "low life expectancy percentile" exceeds a specific threshold (e.g., >15%), increases in mean income will have a diminishing return on overall life expectancy unless targeted specifically at the bottom decile.
*   **H2 (Distributional Sensitivity):** The correlation between income and life expectancy is stronger in populations with high income inequality (Gini coefficient) than in populations with low inequality, mediated by the expansion of the low-life-expectancy percentile.
*   **H3 (Intervention Elasticity):** Public health interventions that specifically reduce the *percentage* of people in the lowest life expectancy percentile (e.g., universal basic nutrition) will increase aggregate life expectancy more effectively than general economic growth (GDP increase).

---

### 3. Likely Confounders & Missing Covariates
To avoid spurious correlations or collider bias, the following must be controlled for:

*   **Environmental Toxicity (Exogenous Shocks):** Air and water quality can drive both low income (industrial zones) and low life expectancy independently of individual wealth.
*   **Health Infrastructure Density:** The presence of clinics/hospitals may act as a collider; high-income areas have more clinics, but the *quality* of care for the bottom percentile may remain low regardless of the area's average income.
*   **Educational Attainment:** Literacy and health literacy are powerful mediators that can decouple the income $\rightarrow$ life expectancy link (i.e., high education can mitigate the effects of low income).
*   **Genetic/Epigenetic Predispositions:** Population-level genetic variances in certain regions may influence life expectancy percentiles independently of economic status.

---

### 4. Reusable Datasets
The bridging variable is derived from the following source:

*   **Dataset:** Low life expectancy (percentile) [%]
*   **DOI:** [https://doi.org/10.7910/DVN/TPZ0OA](https://doi.org/10.7910/DVN/TPZ0OA)
*   **Context:** This dataset provides the critical distributional data necessary to analyze the "bottom-heavy" impact of socio-economic status on longevity.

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
