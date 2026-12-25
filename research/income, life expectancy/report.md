## What This Analysis Checks

> **Research Objective:** How strongly do household income, GDP per capita, healthcare expenditure, and schooling explain differences in life expectancy at birth across countries (2000–2026)?

> **Automated Discovery Draft — Not a Validated Study Design:**
> - **GNN discovery score ≠ scientific evidence:** The GNN score is a **cross-domain metadata relevance score (GNN-based discovery score)**, **not** statistical correlation or scientific evidence. The GNN discovers candidate variables; statistical analysis subsequently tests their relationships.
> - **Hypotheses, not discoveries:** Proposed pathways (e.g., *Income → Median Value of Owner-Occupied Housing → Life Expectancy*) are **hypotheses to be tested**, not established discoveries. Human domain review is required.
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

- **Datasets checked in Dataverse network:** 69,339
- **Datasets from Hugging Face:** 418,963
- **Total datasets in scope:** 1,355 (11,585 variables)
- **Suitable cross-domain datasets** (bridge score >= 0.55): **2**
- **Per-domain dataset coverage:**
  - **income**: 536 datasets
  - **life expectancy**: 1,196 datasets
- **All suitable datasets (2):**
  - [Climate and Economic Justice Screening Tool (CEJST)](https://doi.org/10.7910/DVN/B6ULET)
  - [Extracted Data From: Climate and Economic Justice Screening Tool 1.0](https://doi.org/10.7910/DVN/TPZ0OA)

---

# Interdisciplinary Research Report: Income $\rightarrow$ Life Expectancy
**Analysis performed by Interdisciplinary Research Scientist**
**Model Source:** GNN (codata/cdif-leppard)

---

### 1. Multi-Hop Pathways (Income $\rightarrow$ Life Expectancy)
The GNN identifies that the link between income and life expectancy is not a simple linear trajectory but a multi-nodal network of socio-economic drivers. We can map these into three primary mechanical pathways:

*   **The Absolute Deprivation Pathway:**
    `Income` $\rightarrow$ `Federal Poverty Line (%)` $\rightarrow$ `Adult Mortality` $\rightarrow$ `Life Expectancy`.
    This pathway represents the "floor" effect. When income drops below the 100–200% Federal Poverty Line, the mechanism is likely driven by acute lack of access to basic nutrition and primary healthcare, leading to a spike in adult mortality and a direct drop in life expectancy.

*   **The Asset-Accumulation & Stability Pathway:**
    `Income` $\rightarrow$ `Median Value of Owner-Occupied Housing` $\rightarrow$ `Life Expectancy`.
    This suggests a "wealth effect" rather than just a "flow effect." Housing value acts as a proxy for generational wealth, neighborhood quality, and psychological stability, which buffer against chronic stress and environmental toxins, thereby extending longevity.

*   **The Human Capital Pathway:**
    `GDP / Income` $\rightarrow$ `Schooling (years)` $\rightarrow$ `Life Expectancy`.
    This pathway indicates a cognitive and behavioral bridge. Higher income levels facilitate longer schooling, which correlates with higher health literacy, better employment conditions (lower occupational hazard), and more adaptive health behaviors.

---

### 2. Testable Cross-Domain Hypotheses

*   **Hypothesis 1 (The Poverty Threshold Effect):** There is a non-linear "cliff" in life expectancy outcomes when a population's percentage of individuals below 200% of the Federal Poverty Line exceeds a specific critical threshold, regardless of the area's median income.
*   **Hypothesis 2 (The Housing Buffer):** In regions with identical median household incomes, those with higher median owner-occupied housing values will exhibit higher life expectancy, suggesting that equity (wealth) provides a stronger longevity buffer than annual income.
*   **Hypothesis 3 (The Education Mediator):** The correlation between GDP and life expectancy is primarily mediated by `Schooling [years]`; if schooling is held constant, the marginal impact of GDP on life expectancy will significantly decrease.

---

### 3. Likely Confounders & Missing Covariates

To ensure causal validity, the following variables must be controlled for to avoid spurious correlations or collider bias:

*   **Environmental Toxins (Air/Water Quality):** High-income areas often have better environmental regulations. If not controlled, "Income" may simply be a proxy for "lack of lead in water/smog in air."
*   **Healthcare Infrastructure Density:** The number of specialists and hospitals per capita. A high-income area with a "medical desert" may show an unexpected dip in life expectancy.
*   **Dietary Quality (Food Deserts):** The presence of fresh produce vs. processed foods. This is a critical mediator between the "Poverty Line" and "Adult Mortality."
*   **Genetic Predispositions/Epidemiological Shifts:** Regional endemic diseases or genetic clusters that may skew life expectancy independently of income.

---

### 4. Reusable Datasets

The following data sources are identified as the high-bridge nodes for further empirical validation:

| Variable | Source (DOI/URL) |
| :--- | :--- |
| Life Expectancy / Poverty / Housing | [https://doi.org/10.7910/DVN/B6ULET](https://doi.org/10.7910/DVN/B6ULET) |
| Median Household Income (AMI) | [https://doi.org/10.7910/DVN/TPZ0OA](https://doi.org/10.7910/DVN/TPZ0OA) |
| US State Life Expectancy (2020) | [https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020) |
| Adult Mortality, Schooling, GDP | [https://huggingface.co/datasets/Deydeyi/life-expectancy](https://huggingface.co/datasets/Deydeyi/life-expectancy) |
---

## External Repository Discovery (Elasticsearch: `http://10.147.18.186:9201`)

- **`dataverse`**: **69,339** matching datasets
  - `rn72vaABa1jW4w41HGJa` (score=68.8)
  - `Dn30vaABa1jW4w41tcSn` (score=67.98)
  - `5X30vaABa1jW4w41-edp` (score=61.19)
  - `CX71vaABa1jW4w41YhlK` (score=52.73)
  - `j33zvaABa1jW4w41vk7Y` (score=52.29)
- **`huggingface`**: **418,963** matching datasets
  - [life-expectancy](https://huggingface.co/datasets/Deydeyi/life-expectancy) (score=220.9)
  - [us-state-life-expectancy-by-sex-2020](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020) (score=202.17)
  - [Healthy-Life-Expectancy-At-Birth-Years-for-African-Countries](https://huggingface.co/datasets/electricsheepafrica/Healthy-Life-Expectancy-At-Birth-Years-for-African-Countries) (score=195.46)
  - [income](https://huggingface.co/datasets/rahulisivaram5/income) (score=146.39)
  - [life-expectancy-at-birthby-sex-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/life-expectancy-at-birthby-sex-for-african-countries) (score=145.82)

---

## Join Keys & Cross-File Linkage Status (Space & Time)

- **Source Datasets Referenced (4):** `B6ULET`, `TPZ0OA`, `life-expectancy`, `us-state-life-expectancy-by-sex-2020`
- **Exact Shared Spatial Join Keys:** `Census tract 2010 ID` (in 2 dataset(s)), `County Name` (in 2 dataset(s)), `Does the tract have at least 35 acres in it?` (in 2 dataset(s)), `Is there at least one abandoned mine in this census tract?` (in 2 dataset(s)), `Names of Tribal areas within Census tract` (in 2 dataset(s)), `Percentage of tract that is disadvantaged by area` (in 2 dataset(s)), `State/Territory` (in 2 dataset(s)), `Tract experienced historic underinvestment` (in 2 dataset(s))
- **Exact Shared Temporal Join Keys:** **None detected** — verify that observation years/survey waves align before joining.
- **Per-Dataset Available Space/Time Keys (all join possibilities):**
  - `B6ULET`: `Census tract 2010 ID` (spatial), `County Name` (spatial), `Does the tract have at least 35 acres in it?` (spatial), `Is there at least one abandoned mine in this census tract?` (spatial), `Names of Tribal areas within Census tract` (spatial), `Percentage of tract that is disadvantaged by area` (spatial), `State/Territory` (spatial), `Tract experienced historic underinvestment` (spatial)
  - `TPZ0OA`: `Census tract 2010 ID` (spatial), `County Name` (spatial), `Does the tract have at least 35 acres in it?` (spatial), `Is there at least one abandoned mine in this census tract?` (spatial), `Names of Tribal areas within Census tract` (spatial), `Percentage of tract that is disadvantaged by area` (spatial), `State/Territory` (spatial), `Tract experienced historic underinvestment` (spatial)
  - `life-expectancy`: `Country` (spatial), `Year` (temporal)
  - `us-state-life-expectancy-by-sex-2020`: `State` (spatial)
- **Semantic / Cross-Name Join Key Candidates (GNN):** `State/Territory` ↔ `State` (spatial, sim=0.92); `State/Territory` ↔ `Country` (spatial, sim=0.89); `County Name` ↔ `Country` (spatial, sim=0.87); `Country` ↔ `State` (spatial, sim=0.85); `County Name` ↔ `State` (spatial, sim=0.83); `Census tract 2010 ID` ↔ `Country` (spatial, sim=0.78)

**To Do — Must Be Established Before Joining:**
- Whether geographic/census tract identifiers refer to the same boundaries and vintage.
- Whether the observations refer to comparable years.
- Whether the variables have compatible definitions.
- Whether the two records contain independent information or are derived from the same underlying source.
- *Note:* The fact that two datasets share a field name does not automatically make that field a valid join key.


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
