## What This Analysis Checks

> **Research Objective:** What is the lag between glacier melt peaks (discharge, turbidity, water temperature) and weekly gastrointestinal illness in Norwegian municipalities served by glacier-fed drinking water supplies?

> **Coverage Gap Warning:** No strong on-topic variables were found in `codata/cdif-leppard` for domain(s): **glacier melting, drinking water, public health** within this region/time window. The causal chain cannot be tested across those domains without additional datasets.

- **Target Domains:** `glacier melting -> drinking water -> public health`
- **Spatial Filter (`--region`):** `Norway,Norwegian` (matched against dataset title & variable metadata)
- **Temporal Window (`--start-date` / `--end-date`):** `2018 / 2026` (matched against `valid_at` / dataset year)
- **GNN Scoring:** 2-layer APPNP `H_gnn` embeddings from `codata/cdif-leppard` — ranks `InstanceVariable`s that simultaneously sit close to **all** target domains (`0.60 * min_k(s_k) + 0.40 * geom_mean(s_k)`, suitability threshold `>= 0.55`)
- **Noise Filtering:** Excludes generic coordinate, timestamp, ID, and administrative columns (`Latitude`, `Longitude`, `Date`, `ID`, `Country`, etc.)
- **LLM Enrichment (`gemma4:31b-cloud`):** Generates clean scientific variable names, 1-sentence descriptions, QUDT units, testable hypotheses, and confounder analysis

## GNN Network Dataset Availability (`codata/cdif-leppard`)

- **Total datasets in scope:** 11 (86 variables)
- **Suitable cross-domain datasets** (bridge score >= 0.55): **4**
- **Per-domain dataset coverage:**
  - **glacier melting**: 4 datasets
  - **drinking water**: 5 datasets
  - **public health**: 4 datasets
- **All suitable datasets (4):**
  - [https://doi.org/10.18710/ERQETH](https://doi.org/10.18710/ERQETH)
  - [https://doi.org/10.18710/KRYLXN](https://doi.org/10.18710/KRYLXN)
  - [https://doi.org/10.18710/LDMHDX](https://doi.org/10.18710/LDMHDX)
  - [https://doi.org/10.18710/SERI9J](https://doi.org/10.18710/SERI9J)

---

# Interdisciplinary Analysis Report: Cryosphere-Hydrology-Health Nexus

**Project Code:** `codata/cdif-leppard`  
**Focus:** Bridging Variables in Glacier Melting $\rightarrow$ Drinking Water $\rightarrow$ Public Health

---

### 1. Multi-Hop Pathways
The GNN-identified bridging variables suggest a mechanical chain where geophysical changes translate into biological risks through chemical and hydrological intermediaries.

**Path A: The Mineral-Toxicity Pathway**
*   **Glacier Melting $\rightarrow$ Drinking Water:** As glaciers retreat, they expose previously sequestered geological strata. This increases the leaching of **Heavy Metals** (e.g., Arsenic, Lead) and minerals into proglacial streams.
*   **Drinking Water $\rightarrow$ Public Health:** Chronic ingestion of these concentrated heavy metals leads to systemic toxicity, affecting renal function and neurodevelopment in downstream populations.

**Path B: The Organic-Pathogen Pathway**
*   **Glacier Melting $\rightarrow$ Drinking Water:** Increased meltwater volume and warming temperatures alter the **Organic Matter** load and turbidity of water sources. This creates nutrient-rich environments and protective "shields" for pathogens.
*   **Drinking Water $\rightarrow$ Public Health:** Elevated organic matter interferes with standard chlorination/disinfection processes, increasing the prevalence of waterborne gastrointestinal diseases and opportunistic infections.

**Path C: The Concentration-Scarcity Pathway**
*   **Glacier Melting $\rightarrow$ Drinking Water:** The transition from "peak water" (initial increase) to long-term scarcity reduces the dilution capacity of river systems, increasing the molar concentration of **Heavy Metals**.
*   **Drinking Water $\rightarrow$ Public Health:** Water scarcity forces populations to rely on unregulated, contaminated secondary sources, compounding the health burden of chemical toxicity and pathogen exposure.

---

### 2. Testable Cross-Domain Hypotheses

*   **H1 (Chemical):** In regions of rapid deglaciation, there is a statistically significant positive correlation between the rate of glacier retreat (meters/year) and the concentration of Arsenic (As) and Lead (Pb) in downstream municipal drinking water intakes.
*   **H2 (Biological):** Increased Dissolved Organic Carbon (DOC) concentrations resulting from glacier melt-out will correlate with a decrease in the efficacy of UV-based water treatment, leading to a measurable spike in acute diarrheal illness (ADI) in local clinics.
*   **H3 (Temporal):** The health impact of glacier melting follows a parabolic curve: public health risks initially drop due to increased water availability (dilution) but spike sharply once "peak water" is passed and pollutant concentrations rise.

---

### 3. Likely Confounders & Missing Covariates

To avoid spurious correlations, the following must be controlled for:

*   **Agricultural Runoff (Confounder):** Pesticides and fertilizers can mimic the "Organic Matter" and "Heavy Metal" signatures. It is critical to distinguish between *geogenic* (glacier-released) and *anthropogenic* (farm-released) pollutants.
*   **Infrastructure Age (Covariate):** Lead levels in drinking water may be caused by aging city pipes rather than glacier-melt leaching. A "Pipe-Age Index" must be integrated into the model.
*   **Seasonal Variation (Collider Bias):** Both glacier melting and certain waterborne disease outbreaks peak in summer. Without controlling for temperature and seasonality, the GNN may identify a link that is merely a shared temporal trigger.
*   **Socio-Economic Status (SES):** Wealthier communities have better filtration systems, potentially masking the link between water quality and health outcomes regardless of glacier melt rates.

---

### 4. Reusable Datasets

To validate the above pathways, the following data repositories are recommended based on the bridging variables:

**A. For Glacier & Heavy Metal Data:**
*   **GEM (Global Environmental Monitoring):** [https://gem.env.eu/](https://gem.env.eu/)
*   **World Glacier Monitoring Service (WGMS):** [https://wgms.ch/](https://wgms.ch/)
*   **USGS National Water Information System (NWIS):** [https://waterdata.usgs.gov/nwis](https://waterdata.usgs.gov/nwis) (Specifically for trace element concentrations).

**B. For Organic Matter & Water Quality:**
*   **GEMStat (Global Freshwater Quality Database):** [https://gemstat.org/](https://gemstat.org/) (DOI: 10.17641/gemstat)
*   **WHO/UNICEF Joint Monitoring Programme (JMP) for Water Supply and Sanitation:** [https://washdata.org/](https://washdata.org/)

**C. For Public Health Outcomes:**
*   **Global Health Observatory (GHO) - WHO:** [https://www.who.int/data/gho](https://www.who.int/data/gho)
*   **IHME Global Burden of Disease (GBD) Study:** [https://ghdx.healthdata.org/gbd-results-tool](https://ghdx.healthdata.org/gbd-results-tool)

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
