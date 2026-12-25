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

# Interdisciplinary Research Report: Income $\rightarrow$ Life Expectancy
**Analysis Framework:** Graph Neural Network (GNN) Bridging Variable Analysis  
**Core Bridge Variable:** Low life expectancy (percentile) [%]

---

### 1. Multi-Hop Pathways (Income $\rightarrow$ Life Expectancy)
The GNN identifies **"Low life expectancy (percentile)"** as the primary bridge. Rather than a simple linear correlation, this suggests a threshold-based mechanical link. The pathway functions as follows:

**Path: Income $\xrightarrow{\text{Structural Access}}$ Relative Health Position $\xrightarrow{\text{Biological Aging}}$ Life Expectancy**

*   **Hop 1 (Income $\rightarrow$ Low LE Percentile):** Income does not merely add years to life linearly; it determines a population's position relative to the "floor" of survival. Low income correlates with a higher probability of falling into the bottom percentiles of life expectancy due to systemic deprivation (food deserts, environmental toxins, and lack of preventative care).
*   **Hop 2 (Low LE Percentile $\rightarrow$ Life Expectancy):** Once a population is categorized within the "Low LE percentile" (the bridge), a feedback loop of cumulative disadvantage occurs. This percentile acts as a proxy for *allostatic load*—the wear and tear on the body caused by chronic stress—which mechanically accelerates biological aging and triggers early-onset chronic diseases, ultimately manifesting as lower absolute life expectancy.

---

### 2. Testable Cross-Domain Hypotheses
Based on the bridging variable's high score for both domains, the following hypotheses are proposed:

*   **H1 (The Floor Effect):** There exists a "critical income threshold" below which the correlation between income and life expectancy becomes non-linear, where marginal increases in income provide diminishing returns on life expectancy once a population exits the bottom 25th percentile of LE.
*   **H2 (Relative Deprivation Hypothesis):** Life expectancy is more strongly predicted by a region's *relative* income percentile compared to its neighbors than by its *absolute* income level, mediated by the "Low LE percentile" bridge.
*   **H3 (Intergenerational Lag):** The impact of income on the "Low LE percentile" is lagged by one generation; current life expectancy is more strongly tied to the income levels of the subjects' parents than their own current income.

---

### 3. Likely Confounders & Missing Covariates
To avoid spurious correlations or collider bias, the following must be controlled:

*   **Environmental Co-exposures (Confounder):** Low-income areas often overlap with high-pollution zones (industrial proximity). Air quality (PM2.5) may independently drive both low income (via property value) and low life expectancy.
*   **Health Literacy & Behavioral Clusters (Mediator/Confounder):** Diet and smoking prevalence often cluster by income. If not controlled, the "bridge" variable may actually be reflecting behavioral patterns rather than the structural impact of income.
*   **Healthcare Infrastructure Density (Collider):** The availability of clinics in a region may be a collider; both income levels and life expectancy percentiles are influenced by the presence of medical infrastructure.
*   **Genetic Predispositions (Covariate):** In isolated geographic populations, genetic drift may influence life expectancy independently of socio-economic status.

---

### 4. Reusable Datasets
The following data source was identified as the critical node for bridging these domains:

*   **Dataset:** Low life expectancy (percentile) [%]
*   **DOI:** [https://doi.org/10.7910/DVN/TPZ0OA](https://doi.org/10.7910/DVN/TPZ0OA)
*   **Application:** This dataset should be used to calibrate the "bridge" weights when training predictive models linking socio-economic status to longitudinal health outcomes.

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
