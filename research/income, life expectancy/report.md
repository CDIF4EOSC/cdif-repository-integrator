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

# Interdisciplinary Research Analysis: Income $\rightarrow$ Life Expectancy

## 1. Multi-Hop Pathways (income $\rightarrow$ life expectancy)
The GNN results suggest that the link between income and life expectancy is not a simple linear correlation but a multi-hop process mediated by **relative socioeconomic status** and **asset-based stability**. We can map the mechanical pathways as follows:

*   **The Poverty-Stress Pathway (Direct Deprivation):**
    $\text{Income} \rightarrow \text{Percent below 200\% FPL (and 100\% FPL)} \rightarrow \text{Low Life Expectancy (Percentile)}$.
    Here, absolute income thresholds act as triggers. Falling below the Federal Poverty Line (FPL) limits access to basic nutritional requirements and preventative healthcare, directly accelerating mortality.
*   **The Relative Stability Pathway (Relative Deprivation):**
    $\text{Income} \rightarrow \text{Median HH Income as \% of Area Median Income (AMI)} \rightarrow \text{Life Expectancy}$.
    This pathway suggests that *relative* income (how one fares compared to their neighbors) is a bridging variable. This points to the "social comparison" or "neighborhood effect," where relative status influences psychosocial stress and community-level resource allocation.
*   **The Asset-Wealth Pathway (Intergenerational Buffer):**
    $\text{Income} \rightarrow \text{Median Value of Owner-Occupied Housing} \rightarrow \text{Life Expectancy}$.
    Housing value acts as a proxy for accumulated wealth (equity) rather than just flow (income). This provides a "buffer" against health shocks (e.g., the ability to afford long-term care or live in areas with lower environmental toxicity), bridging financial capacity to biological longevity.

---

## 2. Testable Cross-Domain Hypotheses
Based on the bridging variables, the following hypotheses are proposed for empirical testing:

*   **Hypothesis 1 (The Relative Status Effect):** For individuals with identical absolute income, those with a higher *Median Household Income as a % of Area Median Income* will exhibit higher life expectancy due to reduced relative deprivation stress.
*   **Hypothesis 2 (The Asset Buffer Threshold):** The correlation between income and life expectancy is significantly stronger in populations with low *Median Value of Owner-Occupied Housing*, suggesting that housing equity can decouple life expectancy from current annual income.
*   **Hypothesis 3 (The Poverty Nonlinearity):** There is a non-linear "cliff" effect where the transition from *100% FPL to 200% FPL* results in a disproportionately larger jump in life expectancy than the transition from 200% FPL to 300% FPL.

---

## 3. Likely Confounders & Missing Covariates
To avoid spurious correlations or collider bias, the following must be controlled:

*   **Environmental Toxicity (The "Zip Code" Variable):** High housing values often correlate with lower exposure to pollutants (lead, smog). Without controlling for air/water quality, the "Housing Value $\rightarrow$ Life Expectancy" link may be confounded by environmental health.
*   **Healthcare Infrastructure Access:** The proximity to tertiary care centers (specialized hospitals) may be a collider; wealthy areas have both higher incomes and better hospitals, meaning the hospital access—not the income itself—may be the primary driver of longevity.
*   **Educational Attainment:** Education often drives both income and health literacy. If not controlled, the "Income $\rightarrow$ Life Expectancy" path may actually be an "Education $\rightarrow$ Income/Health" path.
*   **Race and Systemic Bias:** Systemic disparities in medical treatment can result in lower life expectancy for certain groups regardless of their income or housing value (e.g., maternal mortality disparities).

---

## 4. Reusable Datasets
The following data sources were identified as the primary anchors for these bridging variables:

*   **Socioeconomic and Health Outcomes Data:** 
    [https://doi.org/10.7910/DVN/B6ULET](https://doi.org/10.7910/DVN/B6ULET) 
    *(Covers: Life expectancy, Low life expectancy percentiles, FPL percentages, and Housing value percentiles)*
*   **Area Median Income (AMI) and Housing Data:** 
    [https://doi.org/10.7910/DVN/TPZ0OA](https://doi.org/10.7910/DVN/TPZ0OA) 
    *(Covers: Median household income as a percent of area median income)*
---

## Join Keys & Cross-File Linkage Status (Space & Time)

- **Source Datasets Referenced (2):** `B6ULET`, `TPZ0OA`
- **Exact Shared Spatial Join Keys:** `Census tract 2010 ID` (in 2 dataset(s)), `County Name` (in 2 dataset(s)), `Does the tract have at least 35 acres in it?` (in 2 dataset(s)), `Is there at least one abandoned mine in this census tract?` (in 2 dataset(s)), `Names of Tribal areas within Census tract` (in 2 dataset(s)), `Percentage of tract that is disadvantaged by area` (in 2 dataset(s)), `State/Territory` (in 2 dataset(s)), `Tract experienced historic underinvestment` (in 2 dataset(s))
- **Exact Shared Temporal Join Keys:** **None detected** — verify that observation years/survey waves align before joining.
- **Per-Dataset Available Space/Time Keys (all join possibilities):**
  - `B6ULET`: `Census tract 2010 ID` (spatial), `County Name` (spatial), `Does the tract have at least 35 acres in it?` (spatial), `Is there at least one abandoned mine in this census tract?` (spatial), `Names of Tribal areas within Census tract` (spatial), `Percentage of tract that is disadvantaged by area` (spatial), `State/Territory` (spatial), `Tract experienced historic underinvestment` (spatial)
  - `TPZ0OA`: `Census tract 2010 ID` (spatial), `County Name` (spatial), `Does the tract have at least 35 acres in it?` (spatial), `Is there at least one abandoned mine in this census tract?` (spatial), `Names of Tribal areas within Census tract` (spatial), `Percentage of tract that is disadvantaged by area` (spatial), `State/Territory` (spatial), `Tract experienced historic underinvestment` (spatial)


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
