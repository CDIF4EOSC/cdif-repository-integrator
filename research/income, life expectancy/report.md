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
- **Suitable cross-domain datasets** (bridge score >= 0.55): **4**
- **Per-domain dataset coverage:**
  - **income**: 536 datasets
  - **life expectancy**: 1,196 datasets
- **All suitable datasets (4):**
  - [Climate and Economic Justice Screening Tool (CEJST)](https://doi.org/10.7910/DVN/B6ULET)
  - [Extracted Data From: Climate and Economic Justice Screening Tool 1.0](https://doi.org/10.7910/DVN/TPZ0OA)
  - [us-state-life-expectancy-by-sex-2020 (Hugging Face)](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020)
  - [life-expectancy (Hugging Face)](https://huggingface.co/datasets/Deydeyi/life-expectancy)

---

# Interdisciplinary Analysis: Income $\rightarrow$ Life Expectancy
**Research Framework:** Cross-Domain Linkage via GNN-identified Bridging Variables

---

### 1. Multi-Hop Pathways (Income $\rightarrow$ Life Expectancy)
The GNN analysis reveals that the relationship between income and life expectancy is not a simple linear correlation but a complex system of intermediaries. We can map three primary mechanical pathways:

**Pathway A: The Poverty-Stress Axis (Direct Socioeconomic Pressure)**
*   **Income** $\rightarrow$ *Percent below 100%/200% Federal Poverty Line* $\rightarrow$ *Adult Mortality* $\rightarrow$ **Life Expectancy**.
*   **Mechanism:** Absolute income thresholds dictate access to basic needs (nutrition, heating, clean water). Crossing below the 200% FPL threshold acts as a tipping point that increases adult mortality rates via chronic stress (allostatic load) and lack of preventative care.

**Pathway B: The Asset-Environment Axis (Structural Stability)**
*   **Income** $\rightarrow$ *Median Value of Owner-Occupied Housing* $\rightarrow$ *Life Expectancy*.
*   **Mechanism:** This represents "wealth" rather than just "income." Housing value serves as a proxy for neighborhood quality, environmental toxins (e.g., lead, air pollution), and stability. High-value housing areas typically correlate with better municipal infrastructure and safer environments, extending longevity.

**Pathway C: The Human Capital Axis (Knowledge & Resource Management)**
*   **Income/GDP** $\rightarrow$ *Schooling [years]* $\rightarrow$ *Life Expectancy*.
*   **Mechanism:** Macro-economic strength (GDP) and individual income facilitate longer schooling. Education enhances health literacy, the ability to navigate complex healthcare systems, and the likelihood of employment in lower-risk occupational environments.

---

### 2. Testable Cross-Domain Hypotheses

*   **H1 (The Poverty Threshold Effect):** There is a non-linear "cliff" in life expectancy gains; specifically, moving a population from <100% FPL to 200% FPL yields a significantly larger increase in life expectancy than moving a population from 200% FPL to 400% FPL.
*   **H2 (Asset-Based Buffering):** In regions with identical median household incomes, populations with higher *median owner-occupied housing values* will exhibit lower *adult mortality*, suggesting that home equity provides a psychological and financial buffer that mitigates the health risks of income volatility.
*   **H3 (Education as a Mediator):** The impact of GDP increase on life expectancy is mediated primarily through *Schooling [years]*; if schooling remains stagnant while GDP rises, the bridge to increased life expectancy will weaken.

---

### 3. Likely Confounders & Missing Covariates

To ensure the validity of these pathways, the following must be controlled:

*   **Healthcare Infrastructure (Collider Bias):** Access to hospitals and the quality of the local healthcare system may be a common cause of both higher income (attracting professionals) and higher life expectancy, creating a spurious correlation.
*   **Environmental Toxicity:** Proximity to industrial zones often correlates with low housing values and low income, but causes death via pollution rather than income deficiency itself.
*   **Dietary Quality/Food Deserts:** While "below 200% FPL" is identified, the physical availability of nutrient-dense food (food deserts) is a critical covariate that mechanically links poverty to mortality.
*   **Genetic/Epigenetic Factors:** Population-level genetic predispositions to certain diseases may confound the "Adult Mortality" $\rightarrow$ "Life Expectancy" link.

---

### 4. Reusable Datasets
The following data sources are identified as high-bridge anchors for further empirical validation:

| Variable Category | Source / DOI / URL |
| :--- | :--- |
| **Socioeconomic/Poverty** | [https://doi.org/10.7910/DVN/B6ULET](https://doi.org/10.7910/DVN/B6ULET) |
| **Area Median Income** | [https://doi.org/10.7910/DVN/TPZ0OA](https://doi.org/10.7910/DVN/TPZ0OA) |
| **US State LE (2020)** | [huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020) |
| **Global Health/GDP/Edu** | [huggingface.co/datasets/Deydeyi/life-expectancy](https://huggingface.co/datasets/Deydeyi/life-expectancy) |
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
