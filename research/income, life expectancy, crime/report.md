## What This Analysis Checks

> **Research Objective:** How strongly do household income, GDP per capita, healthcare expenditure, and schooling explain differences in life expectancy at birth across countries (2000–2026)?

> **Automated Discovery Draft — Not a Validated Study Design:**
> - **GNN discovery score ≠ scientific evidence:** The GNN score is a **cross-domain metadata relevance score (GNN-based discovery score)**, **not** statistical correlation or scientific evidence. The GNN discovers candidate variables; statistical analysis subsequently tests their relationships.
> - **Hypotheses, not discoveries:** Proposed pathways (e.g., *Income → Median Value of Owner-Occupied Housing → Life Expectancy*) are **hypotheses to be tested**, not established discoveries. Human domain review is required.
> - **Unverified source files:** Source Dataverse/repository records have not been opened or checksum-verified; confirm exact column names, versions, licenses, and observation periods before analysis.
> - **Reproducibility prerequisites:** A verified join key (e.g., census tract / FIPS / country code), file checksums, missing-data rules, and a pre-registered analysis plan are required before running statistical models.
> - **Temporal & causal caveats:** Search window filters (`--start-date`/`--end-date`) do **not** guarantee temporal ordering of underlying survey waves. Area-level associations are subject to ecological fallacy, confounding (education, demographics, healthcare access, environment), and reverse causality.

- **Target Domains:** `income -> life expectancy -> crime`
- **Spatial Filter (`--region`):** `US,United States` (matched against dataset title & variable metadata)
- **Temporal Window (`--start-date` / `--end-date`):** `1950 / 2026` (matched against `valid_at` / dataset year)
- **GNN Scoring:** 2-layer APPNP `H_gnn` embeddings from `codata/cdif-leppard` — ranks `InstanceVariable`s that simultaneously sit close to **all** target domains (`0.60 * min_k(s_k) + 0.40 * geom_mean(s_k)`, suitability threshold `>= 0.55`)
- **Noise Filtering:** Excludes generic coordinate, timestamp, ID, and administrative columns (`Latitude`, `Longitude`, `Date`, `ID`, `Country`, etc.)
- **LLM Enrichment (`gemma4:31b-cloud`):** Generates clean scientific variable names, 1-sentence descriptions, QUDT units, testable hypotheses, and confounder analysis

## GNN Network Dataset Availability (`codata/cdif-leppard`)

- **Datasets checked in Dataverse network:** 2
- **Datasets from Hugging Face:** 194
- **Total datasets in scope:** 1,375 (11,726 variables)
- **Suitable cross-domain datasets** (bridge score >= 0.55): **544**
- **Per-domain dataset coverage:**
  - **income**: 538 datasets
  - **life expectancy**: 1,208 datasets
  - **crime**: 1,016 datasets
- **Datasets contributing selected top-26 bridging variables (6):**
  - [Extracted Data from: Climate and Economic Justice Screening Tool 2.0 (CEJST / Justice40 2.0)](https://doi.org/10.7910/DVN/XRNMXK)
  - [uci-census-income-94 (huggingface)](https://huggingface.co/datasets/jlh/uci-census-income-94)
  - [us-state-life-expectancy-by-sex-2020 (huggingface)](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020)
  - [uci-adult-income (huggingface)](https://huggingface.co/datasets/jlh/uci-adult-income)
  - [life-expectancy (huggingface)](https://huggingface.co/datasets/Deydeyi/life-expectancy)
  - [communities-and-crime-unnormalized (huggingface)](https://huggingface.co/datasets/cestwc/communities-and-crime-unnormalized)

---

# Interdisciplinary Research Report: Income $\rightarrow$ Life Expectancy $\rightarrow$ Crime

This analysis utilizes Graph Neural Network (GNN) bridging scores to synthesize the mechanical links between socioeconomic status (Income), biological outcomes (Life Expectancy), and social pathology (Crime).

---

### 1. Multi-Hop Pathways (income $\rightarrow$ life expectancy $\rightarrow$ crime)

The GNN identifies a multi-layered bridging mechanism. Rather than a simple linear chain, the domains are linked through three primary pathways:

*   **The Material Deprivation Pathway:**
    `Income` $\rightarrow$ `Federal Poverty Line` / `Median Household Income` $\rightarrow$ `Adult Mortality` / `Infant Deaths` $\rightarrow$ `Violent Crimes Per Pop`.
    *   *Mechanism:* Low income leads to chronic poverty, which manifests as higher adult and infant mortality. These biological markers of "societal stress" and systemic neglect correlate with high-crime environments, where survival instability drives opportunistic or violent crime.
*   **The Human Capital & Stability Pathway:**
    `Education` $\rightarrow$ `Capital Gains/Dividends` $\rightarrow$ `Life Expectancy` $\rightarrow$ `Crime`.
    *   *Mechanism:* Educational attainment increases the capacity for wealth accumulation (capital gains). This financial security enables access to preventative healthcare and lower-stress environments, extending life expectancy. Higher life expectancy (and the stability it represents) acts as a protective factor against criminal involvement.
*   **The Demographic-Temporal Pathway:**
    `Age` $\rightarrow$ `Percent age over 64` $\rightarrow$ `Life Expectancy` $\rightarrow$ `Crime`.
    *   *Mechanism:* The "age-crime curve" suggests that criminal activity peaks in youth and declines with age. The bridging variables indicate that regions with higher concentrations of elderly populations (who have naturally survived longer—higher LE) correlate with lower crime rates, effectively linking biological survival to social order.

---

### 2. Testable Cross-Domain Hypotheses

Based on the bridge scores, the following hypotheses are proposed for empirical testing:

*   **H1 (The Mortality-Violence Link):** In regions where the `Adult Mortality` rate increases by 1 standard deviation, there will be a statistically significant increase in `ViolentCrimesPerPop`, independent of the raw `Income` level. (Testing if biological fragility is a direct proxy for social instability).
*   **H2 (The Asset-Longevity Buffer):** Individuals with high `capital_gains` and `dividends_from_stocks` will exhibit a lower correlation between `low life expectancy (percentile)` and `crime` compared to those relying solely on wage income. (Testing if wealth types—passive vs. active—differently buffer the link between health and behavior).
*   **H3 (The Education-Mediator Effect):** `Schooling [years]` will act as a primary mediator; specifically, the effect of `Income` on `Crime` will be significantly reduced when controlling for `Schooling` and `Life Expectancy`.

---

### 3. Likely Confounders & Missing Covariates

To avoid collider bias and spurious correlations, the following must be controlled:

*   **Environmental Toxins/Pollution:** Air and water quality can independently decrease `Life Expectancy` and increase cognitive impairment/irritability, which may elevate `Crime` regardless of `Income`.
*   **Healthcare Infrastructure Access:** The presence of hospitals/clinics is a confounder; it improves `Life Expectancy` and may correlate with higher `Income` areas, but the *lack* of it may drive `Crime` through desperation or lack of mental health services.
*   **Systemic Policy/Policing Bias:** `ViolentCrimesPerPop` is often a measure of *arrests* rather than *crimes committed*. Policing intensity in low-income areas may create a synthetic link between `Income` and `Crime` that does not actually flow through `Life Expectancy`.
*   **Psychological Stress/Cortisol:** Chronic stress is the biological "glue" connecting poverty to premature aging (lower LE) and impulsive aggression (crime).

---

### 4. Reusable Datasets

The following data sources are identified as the primary nodes for validating these cross-domain links:

| Domain Focus | Dataset Source / Identifier | DOI / URL |
| :--- | :--- | :--- |
| **Socio-Demographic** | Harvard Dataverse (XRNMXK) | [https://doi.org/10.7910/DVN/XRNMXK](https://doi.org/10.7910/DVN/XRNMXK) |
| **Economic/Census** | UCI Census Income (Adult) | [https://huggingface.co/datasets/jlh/uci-census-income-94](https://huggingface.co/datasets/jlh/uci-census-income-94) |
| **Health/Global** | Life Expectancy Dataset | [https://huggingface.co/datasets/Deydeyi/life-expectancy](https://huggingface.co/datasets/Deydeyi/life-expectancy) |
| **Public Health** | US State Life Expectancy | [https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020) |
| **Crime/Community** | Communities and Crime | [https://huggingface.co/datasets/cestwc/communities-and-crime-unnormalized](https://huggingface.co/datasets/cestwc/communities-and-crime-unnormalized) |
---

## GNN Prediction Validation (Gold-Standard Benchmark: `es-metadata-gold-standard`)

- **Gold-Standard Source:** `Elasticsearch (http://10.147.18.186:9201)` (`derived_from_es_metadata (30 curated datasets)`)
- **Gold-Standard Denominator (`N = 30`):** Unique non-structural scientific variables selected into the benchmark (capped at 30). `Recall@k = (unique gold variables in top-k) / 30`.
- **Gold Variables Matched:** **8 / 30** across all 26 ranked predictions (**7 / 30** within top-20; 1 matched below rank 20 (hence Recall@20 = 7/30 = 0.233))
- **Cross-Domain Coverage:** **100.0%** (crime, cross-domain, income, life expectancy of crime, cross-domain, income, life expectancy)
- **Negative-Control Rejection Rate:** **8 / 8 (100.0%)** *(0 false-positive controls out of 8 tested)*

| Metric | @5 | @10 | @20 |
|---|---:|---:|---:|
| **Precision@k** | 0.400 (2/5) | 0.500 (5/10) | 0.350 (7/20) |
| **Recall@k** | 0.067 (2/30) | 0.167 (5/30) | 0.233 (7/30) |
| **NDCG@k (Ranking Quality)** | — | 0.548 | 0.423 |

- **MRR (Mean Reciprocal Rank):** `1.000` | **MAP (Mean Average Precision):** `0.147`

**Benchmark Scope, Selection & Independence Note:**
- *Selection:* Top 30 unique non-structural variables from published Elasticsearch metadata (`relevant_variables` matching query phrases/terms, ranked by graded relevance and multi-dataset support).
- *Relevance Judgment:* Automated proxy grading (`grade 3` for multi-dataset support `>= 2` or direct domain-term match; `grade 2` for single-dataset curated match). Independent human expert adjudication is recommended for formal evaluation.
- *Training Independence:* `codata/cdif-leppard` is trained on Dataverse/RDF graphs (Hugging Face/Croissant ES records are out-of-index); however, because ES variables are also projected into the candidate pool during `[2/4]`, these metrics measure **in-pipeline retrieval & ranking quality** rather than a strictly held-out blind test set.

**Matched Gold-Standard Variables:** `Life expectancy (years)` → *Life_expectancy_* (rank #1, role=`life expectancy`), `Median household income as a percent of area median income` → *income* (rank #3, role=`income`), `capital_gains` → *capital-gain* (rank #6, role=`cross-domain`), `LE` → *disposable_income* (rank #7, role=`income`), `capital_losses` → *capital-loss* (rank #9, role=`cross-domain`), `age` → *National mean income at p5 pooling ages and years: M* (rank #13, role=`income`), `GDP` → *GDP_per_Capita* (rank #20, role=`cross-domain`), `ViolentCrimesPerPop` → *ViolentCrimesPerPop* (rank #26, role=`crime`)

**Missed Gold-Standard Variables (Coverage Gaps):** `Income_composition_of_resources`, `monthly_income`, `expense_to_income`, `savings_to_income`, `medIncome`, `Crime_Type`, `Crime_Description`, `Healthy_life_expectancy_at_birth`, `crime_scenario`, `crimeaditionalinfo`, `crime_total`, `incomecorr_M`, `incomecorr_F`, `czN_le_IncomeControl`, `rho_M_le_IncomeControl`, `rho_F_le_IncomeControl`, `Income at p10, averaging men and women`, `HarmonizedIncomeDatasetversion1.0`, `t_income_personal`, `t_income_personal_rank_100`, `t_income_personal_prop_100`, `t_income_personal_distrib`

---

## External Repository Discovery (Elasticsearch: `http://10.147.18.186:9201`)

- **GNN-Expanded Query Keywords (`codata/cdif-leppard` `H_gnn`):** **income**: `VAR1159`, `VAR164`, `VAR1034`, `VAR1157`, `V0348`; **life expectancy**: `MLIFE10`, `mlife`, `derchhood102`, `VAR392`, `deathrate`; **crime**: `Q908 2 2`, `Q908 3 2`, `V114`, `g068`, `V554`


### `dataverse` — **2** matching datasets (showing top 2)

| Dataset | Score | Description | Relevant Variables / Fields |
|---|---:|---|---|
| [Een fysisch anthropologisch onderzoek van begravenen bij het Minderbroedersklooster te Dordrecht, circa 1275-1572 AD](https://doi.org/10.17026/DANS-XA5-R4HY) | 61.51 | Remains of 316 burials that were excavated from the Late Medieval cemetery of the Franciscan Friary at Dordrecht (Province of South Holland) have been analys... | `fysisch anthropologisch onderzoek` |
| [Zuidelijke verbindingsboog tussen Rijksweg A22 en Rijksweg A9, gemeente Velsen. Een Bureauonderzoek.](https://doi.org/10.17026/DANS-Z6K-GXJ6) | 29.84 | In opdracht van Rijkswaterstaat heeft Advin BV Vestigia b.v. Archeologie & cultuurhistorie gevraagd een archeologisch vooronderzoek uit te voeren op de locat... | `bureauonderzoek` |

### `huggingface` — **194** matching datasets (showing top 100)

| Dataset | Score | Description | Relevant Variables / Fields |
|---|---:|---|---|
| [Healthy-Life-Expectancy-At-Birth-Years-for-African-Countries](https://huggingface.co/datasets/electricsheepafrica/Healthy-Life-Expectancy-At-Birth-Years-for-African-Countries) | 208.27 | Healthy Life Expectancy At Birth Years for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: health - Engin... | `split`, `Year`, `Algeria`, `Angola`, `Benin`, `Botswana` |
| [us-state-life-expectancy-by-sex-2020](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020) | 177.34 | U.S. State Life Expectancy by Sex, 2020 Description The dataset presents life expectancy at birth estimates based on annual complete period life tables for e... | `split`, `State`, `Sex`, `LE`, `SE`, `Quartile` |
| [life-expectancy](https://huggingface.co/datasets/Deydeyi/life-expectancy) | 159.07 | Deydeyi/life-expectancy dataset hosted on Hugging Face and contributed by the HF Datasets community | **`Life_expectancy_`**, **`percentage_expenditure`**, **`Total_expenditure`**, **`Income_composition_of_resources`**, **`Schooling`**, `split`, `Country`, `Year` |
| [uci-census-income-94](https://huggingface.co/datasets/jlh/uci-census-income-94) | 124.38 | Dataset Card for "uci-census-income-94" More Information needed | **`capital_gains`**, **`capital_losses`**, **`detailed_household_and_family_stat`**, **`detailed_household_summary_in_household`**, **`income`**, `split`, `age`, `class_of_worker` |
| [entrepreneur-readiness-dataset](https://huggingface.co/datasets/GabrielDasilva/entrepreneur-readiness-dataset) | 114.45 | Entrepreneur Readiness Dataset Synthetic dataset with features such as income, expenses, savings, confidence, sales skills, and more. Target: entrepreneur_re... | **`monthly_income`**, **`expense_to_income`**, **`savings_to_income`**, **`disposable_income`**, `split`, `savings_amount`, `monthly_expense` |
| [uci-adult-income](https://huggingface.co/datasets/jlh/uci-adult-income) | 110.36 | Dataset Card for "uci-adult-income" More Information needed | **`capital-gain`**, **`capital-loss`**, **`income`**, `split`, `age`, `workclass` |
| [africa-gdp-per-capita-current-usd](https://huggingface.co/datasets/electricsheepafrica/africa-gdp-per-capita-current-usd) | 108.27 | Africa Gdp Per Capita Current Usd \| Africa (World Bank) Size category: n<1K - Formats: csv - Sector: economics_finance - Engineered by Electric Sheep Africa... | `split`, `Country_Name`, `Country_Code`, `1960`, `1961`, `1962` |
| [africa-gdp-per-capita-ppp-current-international-usd](https://huggingface.co/datasets/electricsheepafrica/africa-gdp-per-capita-ppp-current-international-usd) | 105.81 | Africa Gdp Per Capita Ppp Current International Usd \| Africa (World Bank) Size category: n<1K - Formats: csv - Sector: economics_finance - Engineered by Elec... | `split`, `Country_Name`, `Country_Code`, `1960`, `1961`, `1962` |
| [africa-gdp-per-capita-growth-annual-percentage](https://huggingface.co/datasets/electricsheepafrica/africa-gdp-per-capita-growth-annual-percentage) | 105.81 | Africa Gdp Per Capita Growth Annual Percentage \| Africa (World Bank) Size category: n<1K - Formats: csv - Sector: economics_finance - Engineered by Electric... | `split`, `Country_Name`, `Country_Code`, `1960`, `1961`, `1962` |
| [communities-and-crime-unnormalized](https://huggingface.co/datasets/cestwc/communities-and-crime-unnormalized) | 104.35 | cestwc/communities-and-crime-unnormalized dataset hosted on Hugging Face and contributed by the HF Datasets community | **`householdsize`**, **`medIncome`**, **`ViolentCrimesPerPop`**, `split`, `communityname`, `state` |
| [Adult-census-income](https://huggingface.co/datasets/Snap997/Adult-census-income) | 104.23 | Snap997/Adult-census-income dataset hosted on Hugging Face and contributed by the HF Datasets community | **`num__capital.gain`**, **`num__capital.loss`**, **`income`**, `split`, `num__age`, `num__fnlwgt` |
| [adult-census-income](https://huggingface.co/datasets/AiresPucrs/adult-census-income) | 101.8 | Adult Census Income (Teeny-Tiny Castle) This dataset is part of a tutorial tied to the Teeny-Tiny Castle, an open-source repository containing&nbsp;education... | **`capital.gain`**, **`capital.loss`**, **`income`**, `split`, `age`, `workclass` |
| [census-income](https://huggingface.co/datasets/cestwc/census-income) | 100.19 | Dataset Card for Census Income (Adult) This dataset is a precise version of Adult or Census Income. This dataset from UCI somehow happens to occupy two links... | **`capital-gain`**, **`capital-loss`**, **`income`**, `split`, `age`, `workclass` |
| [adult](https://huggingface.co/datasets/mstz/adult) | 97.5 | Adult The Adult dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Configurations... | **`capital_gain`**, **`capital_loss`**, `split`, `age`, `education` |
| [crime-stats-mumbai-2018-2025](https://huggingface.co/datasets/shreyaskal3/crime-stats-mumbai-2018-2025) | 93.47 | Mumbai Crime Statistics (2018–2025) Overview Monthly crime statistics for Mumbai (2018–2025), extracted from official Mumbai Police “Crime Statistics” PDFs a... | **`crime_code`**, **`crime_name`**, `split`, `month_end_date`, `detected` |
| [adult_income](https://huggingface.co/datasets/ETdanR/adult_income) | 93.18 | Balanced Adult Dataset – Split Version This repository provides a balanced version of the UCI Adult (Census Income) dataset, split into training, validation,... | **`capital-gain`**, **`capital-loss`**, **`income`**, `split`, `age`, `workclass` |
| [life-expectancy-at-birthby-sex-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/life-expectancy-at-birthby-sex-for-african-countries) | 92.29 | Life Expectancy At Birthby Sex for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: health - Engineered by... | `split`, `Year`, `algeria_female`, `algeria_male`, `angola_female`, `angola_male` |
| [crime](https://huggingface.co/datasets/varlaabhinav/crime) | 91.74 | varlaabhinav/crime dataset hosted on Hugging Face and contributed by the HF Datasets community | **`Crime_Type`**, **`Crime_Description`**, `split`, `Objects_Involved` |
| [adult-census-income](https://huggingface.co/datasets/lotusbdr-9/adult-census-income) | 91.56 | Adult Census Income Dataset The following was retrieved from UCI machine learning repository. This data was extracted from the 1994 Census bureau database by... | **`capital.gain`**, **`capital.loss`**, **`income`**, `split`, `age`, `workclass` |
| [adult-census-income](https://huggingface.co/datasets/scikit-learn/adult-census-income) | 91.56 | Adult Census Income Dataset The following was retrieved from UCI machine learning repository. This data was extracted from the 1994 Census bureau database by... | **`capital.gain`**, **`capital.loss`**, **`income`**, `split`, `age`, `workclass` |
| [WorldHappinessIndex_InflationDataset](https://huggingface.co/datasets/AgraResearchLab/WorldHappinessIndex_InflationDataset) | 89.91 | World Happiness Index and Inflation Dataset 🌍📊 This dataset combines World Happiness Index (WHI) scores with inflation metrics across different countries fro... | **`GDP_per_Capita`**, **`Healthy_life_expectancy_at_birth`**, `split`, `Country`, `Year` |
| [GDP-Per-Capita_Gov-Expenditure_Trade](https://huggingface.co/datasets/tripathyShaswata/GDP-Per-Capita_Gov-Expenditure_Trade) | 86.18 | About Dataset Edit This dataset provides a comprehensive view of key macroeconomic indicators across various entities (countries or regions) over time. It in... | **`GDP_per_capita`**, **`Government_expenditure____of_GDP_`**, `split`, `Entity`, `Code` |
| [life-expectancy-at-age-60by-sex-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/life-expectancy-at-age-60by-sex-for-african-countries) | 80.63 | Life Expectancy At Age 60 by Sex for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: health - Engineered... | `split`, `Year`, `algeria_female`, `algeria_male`, `angola_female`, `angola_male` |
| [LEGAL_ASSISTANT_DATASET_JSONL_INDIA](https://huggingface.co/datasets/vnovaai/LEGAL_ASSISTANT_DATASET_JSONL_INDIA) | 75.9 | VNOVA AI — Indian Crime & Legal Assistant Dataset (v1.0) A high-quality synthetic JSONL dataset for building Indian legal & crime-assistant chatbots. About T... | **`crime_scenario`**, `split`, `steps`, `advice` |
| [Crime-Reports-Dataset](https://huggingface.co/datasets/Dev523/Crime-Reports-Dataset) | 75.12 | Dev523/Crime-Reports-Dataset dataset hosted on Hugging Face and contributed by the HF Datasets community | **`crimeaditionalinfo`**, `split`, `category`, `sub_category` |
| [code-alpaca_llama8b-er-v554-seed2-hx_256_ngt0.7_tp0.9](https://huggingface.co/datasets/giovannidemuri/code-alpaca_llama8b-er-v554-seed2-hx_256_ngt0.7_tp0.9) | 73.15 | giovannidemuri/code-alpaca_llama8b-er-v554-seed2-hx_256_ngt0.7_tp0.9 dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `user`, `assistant` |
| [UCFClipFeature](https://huggingface.co/datasets/SabrianLinnn/UCFClipFeature) | 69.64 | UCF-Crime CLIP features, from VadCLIP | *(no variables indexed in ES metadata)* |
| [crime-1](https://huggingface.co/datasets/soddokayo/crime-1) | 67.42 | Dataset Card for "crime-1" More Information needed | `split`, `sentence`, `tokens`, `ner_tags` |
| [UCF-Crime_10-crop_I3D_features](https://huggingface.co/datasets/SabrianLinnn/UCF-Crime_10-crop_I3D_features) | 66.38 | UCF-Crime 10-crop I3D features from UR-DMU | *(no variables indexed in ES metadata)* |
| [folktables-acs-income](https://huggingface.co/datasets/birkhoffg/folktables-acs-income) | 65.36 | Dataset Card for "folktables-acs-income" More Information needed | `split`, `AGEP`, `COW`, `SCHL`, `MAR`, `OCCP` |
| [sf-crime-classification](https://huggingface.co/datasets/0wI/sf-crime-classification) | 64.09 | SF Crime Classification Dataset Raw and processed files used for a Kaggle project on crime prediction in San Francisco. Full project and explanation availabl... | *(no variables indexed in ES metadata)* |
| [entrepreneurial-readiness](https://huggingface.co/datasets/A-keven/entrepreneurial-readiness) | 63.18 | {"Saving amount":1000,"monthly income":3000,"monthly bills":2000,"Monthly entertainment":300,"Sales Skills":4,"Age":23,"Dependents":1,"Assets":1500,"Risk lev... | **`Monthly_income`**, `split`, `Saving_amount`, `Monthly_bills` |
| [uk-recorded-crime-offence-ref](https://huggingface.co/datasets/besartshyti/uk-recorded-crime-offence-ref) | 61.91 | Uk Recorded Crime Offence Ref This dataset contains recorded crime offence reference data with various classification schemes. Dataset Info Rows: 106 Columns... | `split`, `offence_code`, `offence_description`, `old_prc_offence_group`, `old_offence_sub_group`, `new_ons_offence_group` |
| [crime](https://huggingface.co/datasets/cccrying/crime) | 61.74 | cccrying/crime dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `output`, `input`, `instruction` |
| [crime](https://huggingface.co/datasets/jeongsjun/crime) | 61.74 | jeongsjun/crime dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `instruction`, `output`, `input` |
| [UCF-Crime](https://huggingface.co/datasets/backseollgi/UCF-Crime) | 60.91 | hf download backseollgi/UCF-Crime --repo-type dataset --local-dir . cat UCF_Crimes.zip.part_* > UCF_Crimes.zip unzip UCF_Crimes.zip | *(no variables indexed in ES metadata)* |
| [UCF-Crime](https://huggingface.co/datasets/qiouzao/UCF-Crime) | 60.91 | qiouzao/UCF-Crime dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [chicago-crime](https://huggingface.co/datasets/Ayanamikus/chicago-crime) | 60.91 | Ayanamikus/chicago-crime dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `ID`, `Case_Number`, `Date`, `Block`, `IUCR` |
| [chicago-crime](https://huggingface.co/datasets/tppllm/chicago-crime) | 60.9 | Chicago Crime Dataset This dataset contains reported crime incidents in Chicago from January 1, 2022, to December 31, 2023. It includes 4,033 sequences with... | `split`, `dim_process`, `seq_idx`, `seq_len`, `time_since_start`, `time_since_last_event` |
| [UCF-Crime-Dataset](https://huggingface.co/datasets/hibana2077/UCF-Crime-Dataset) | 60.9 | UCF Crime Dataset About Dataset The dataset contains extracted images from the UCF crime dataset used for Real-world Anomaly Detection in Surveillance Videos... | *(no variables indexed in ES metadata)* |
| [Income](https://huggingface.co/datasets/Crodymi/Income) | 60.82 | Crodymi/Income dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [income](https://huggingface.co/datasets/rahulisivaram5/income) | 60.82 | rahulisivaram5/income dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [mystery-crime-books](https://huggingface.co/datasets/AlekseyKorshuk/mystery-crime-books) | 60.12 | AlekseyKorshuk/mystery-crime-books dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `url`, `text` |
| [cincinnati-crime-data](https://huggingface.co/datasets/mlsystemsg1/cincinnati-crime-data) | 60.12 | mlsystemsg1/cincinnati-crime-data dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `create_time_incident`, `incident_type_desc`, `incident_type_id`, `disposition_text`, `event_number` |
| [chicago-crime-parquet](https://huggingface.co/datasets/Ayanamikus/chicago-crime-parquet) | 60.12 | Ayanamikus/chicago-crime-parquet dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `ID`, `Case_Number`, `Date`, `Block`, `IUCR` |
| [UCF-Crime-Dataset](https://huggingface.co/datasets/ThePolyMath/UCF-Crime-Dataset) | 60.12 | ThePolyMath/UCF-Crime-Dataset dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `video` |
| [Chicago-Crime-Dataset](https://huggingface.co/datasets/gymprathap/Chicago-Crime-Dataset) | 60.12 | gymprathap/Chicago-Crime-Dataset dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `ID`, `Case_Number`, `Date`, `Block`, `IUCR` |
| [mystery-crime-books](https://huggingface.co/datasets/blutomania/mystery-crime-books) | 60.12 | blutomania/mystery-crime-books dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `url`, `text` |
| [cyber-crime-raw-articles](https://huggingface.co/datasets/aggarwal90himanshu/cyber-crime-raw-articles) | 59.35 | aggarwal90himanshu/cyber-crime-raw-articles dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `content`, `source`, `title`, `description`, `language` |
| [philly-crime-2006-2025](https://huggingface.co/datasets/aryanj10/philly-crime-2006-2025) | 59.35 | aryanj10/philly-crime-2006-2025 dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `dc_dist`, `psa`, `dispatch_date_time`, `dispatch_date`, `dispatch_time` |
| [crime-time-game-style](https://huggingface.co/datasets/gregkowal/crime-time-game-style) | 59.35 | gregkowal/crime-time-game-style dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `image` |
| [ucf-crime-clip-features](https://huggingface.co/datasets/myzhao1999/ucf-crime-clip-features) | 59.35 | myzhao1999/ucf-crime-clip-features dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [crime-stories-dataset](https://huggingface.co/datasets/ZySec-AI/crime-stories-dataset) | 59.35 | ZySec-AI/crime-stories-dataset dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `input`, `output` |
| [ucf-crime-tencrop-i3d](https://huggingface.co/datasets/jinmang2/ucf-crime-tencrop-i3d) | 59.35 | jinmang2/ucf-crime-tencrop-i3d dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [brazil-crime-data-sp](https://huggingface.co/datasets/itsalissonsilva/brazil-crime-data-sp) | 59.35 | itsalissonsilva/brazil-crime-data-sp dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [chicago-crime-description](https://huggingface.co/datasets/tppllm/chicago-crime-description) | 59.33 | Chicago Crime Description Dataset This dataset contains reported crime incidents in Chicago from January 1, 2022, to December 31, 2023. It includes 4,033 seq... | `split`, `dim_process`, `seq_idx`, `seq_len`, `time_since_start`, `time_since_last_event` |
| [Adult-Income-Alpaca](https://huggingface.co/datasets/diabolic6045/Adult-Income-Alpaca) | 59.23 | diabolic6045/Adult-Income-Alpaca dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `output`, `input`, `instruction` |
| [Adult-Income-Alpaca](https://huggingface.co/datasets/Arindam0231/Adult-Income-Alpaca) | 59.23 | Arindam0231/Adult-Income-Alpaca dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `output`, `input`, `instruction` |
| [Adult-Income-Json](https://huggingface.co/datasets/diabolic6045/Adult-Income-Json) | 59.23 | diabolic6045/Adult-Income-Json dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `instruction`, `input`, `output` |
| [BurglaryLarceny](https://huggingface.co/datasets/harmohan1/BurglaryLarceny) | 57.79 | Dataset Card for APD Crime Data This dataset contains processed incident-level crime data from the Atlanta Police Department (APD) focused on burglary-relate... | *(no variables indexed in ES metadata)* |
| [nypd-crime-complaint-data-historic-2006-2019](https://huggingface.co/datasets/priyash7/nypd-crime-complaint-data-historic-2006-2019) | 57.19 | priyash7/nypd-crime-complaint-data-historic-2006-2019 dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [HIVAU-70k_UCF-crime](https://huggingface.co/datasets/backseollgi/HIVAU-70k_UCF-crime) | 55.87 | 다운받아서 압축해제 후 사용하세요 현재위치에 다운 hf download backseollgi/HIVAU-70k_UCF-crime --repo-type dataset --local-dir . cat ucf-crime.tar.part_* \| tar -xvf - | *(no variables indexed in ES metadata)* |
| [indian-income-tax-filing-preference-dataset-prep-small](https://huggingface.co/datasets/transitionGap/indian-income-tax-filing-preference-dataset-prep-small) | 55.7 | transitionGap/indian-income-tax-filing-preference-dataset-prep-small dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `response`, `helpfulness`, `correctness`, `coherence`, `complexity` |
| [Indian-Income-Tax-Returns](https://huggingface.co/datasets/AgamiAI/Indian-Income-Tax-Returns) | 55.19 | Indian Income Tax Return Synthetic Dataset A fully synthetic, high-fidelity dataset of Indian Income Tax Return forms (ITR-4, ITR-5, and ITR-6). Designed to... | `split`, `pan`, `acknowledgement_number`, `name`, `address`, `area` |
| [nbfi](https://huggingface.co/datasets/mstz/nbfi) | 54.27 | NBFI The NBFI dataset from the Kaggle. Client default prediction. Configuration Task Description default Binary classification Has the client defaulted? Usag... | **`income`**, **`income_type`**, `split`, `owns_a_car`, `owns_a_bike` |
| [pums](https://huggingface.co/datasets/mstz/pums) | 53.27 | Pums The Pums dataset from the UCI repository. U.S.A. Census dataset, classify the income of the individual. Configurations and tasks Configuration Task pums... | *(no variables indexed in ES metadata)* |
| [adult-fairness](https://huggingface.co/datasets/kuldeepbishnoi29/adult-fairness) | 50.95 | adult-fairness Adult Income dataset preprocessed for fairness ML experiments (DRO vs Naive). Predicts income >$50K with gender as protected attribute. Datase... | `split`, `protected_col`, `label_col`, `feature_cols`, `numeric_cols`, `categorical_cols` |
| [dhruv-ai-datasets](https://huggingface.co/datasets/koyelog/dhruv-ai-datasets) | 50.84 | Dhruv AI Datasets Training datasets for Dhruv AI Travel Assistant Datasets Crime data (NCRB) Tourism statistics Food data (Indian Food 101) Transport data (O... | *(no variables indexed in ES metadata)* |
| [RefineVAD_Dataset](https://huggingface.co/datasets/JunheeLee/RefineVAD_Dataset) | 49.73 | UCF-Crime & XD-Violence CLIP Feature Dataset Overview This dataset provides pre-extracted multimodal (visual and textual) features derived from two widely us... | *(no variables indexed in ES metadata)* |
| [Bengali_Crime_Event](https://huggingface.co/datasets/mithunhossain/Bengali_Crime_Event) | 48.84 | About Dataset Bengali Crime Event Dataset – Law & Order, Governance & Social Issues (2025) This dataset contains Bengali news headlines annotated for crime a... | `split`, `Title`, `Event_Type`, `Location`, `Participants`, `Action` |
| [africa-income-share-held-by-lowest-20-percentage](https://huggingface.co/datasets/electricsheepafrica/africa-income-share-held-by-lowest-20-percentage) | 47.35 | Africa Income Share Held by Lowest 20 Percentage \| Africa (World Bank) Size category: n<1K - Formats: csv - Sector: economics_finance - Engineered by Electri... | `split`, `Country_Name`, `Country_Code`, `1960`, `1961`, `1962` |
| [average-income-of-small-scale-food-producers-ppp-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/average-income-of-small-scale-food-producers-ppp-for-african-countries) | 46.56 | Average Income of Small Scale Food Producers Ppp for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: heal... | `split`, `Date`, `Benin`, `Burkina_Faso`, `Cameroon`, `Ethiopia` |
| [average-income-of-large-scale-food-producers-ppp-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/average-income-of-large-scale-food-producers-ppp-for-african-countries) | 46.56 | Average Income of Large Scale Food Producers Ppp for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: heal... | `split`, `Date`, `Benin`, `Burkina_Faso`, `Cameroon`, `Ethiopia` |
| [medicaid-and-chip-eligibility-levels](https://huggingface.co/datasets/HHS-Official/medicaid-and-chip-eligibility-levels) | 45.56 | Medicaid and CHIP Eligibility Levels Description The following table provides eligibility levels in each state for key coverage groups that use Modified Adju... | **`Parent_Caretaker_Income_Standard`**, `split`, `State`, `Notes` |
| [VictimisationTimeAndPlaceAugst2021ToSeptember2025](https://huggingface.co/datasets/JoeyBBBBBB/VictimisationTimeAndPlaceAugst2021ToSeptember2025) | 45.47 | "The data used in this repository is derived from publicly available crime data provided by the New Zealand Police via the policedata.nz webpage. This materi... | *(no variables indexed in ES metadata)* |
| [muskV2](https://huggingface.co/datasets/mstz/muskV2) | 44.87 | Musk The Musk dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Configurations an... | *(no variables indexed in ES metadata)* |
| [musk](https://huggingface.co/datasets/mstz/musk) | 44.2 | Musk The Musk dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Configurations an... | `split`, `ray_0`, `ray_1`, `ray_2`, `ray_3`, `ray_4` |
| [musk](https://huggingface.co/datasets/bhamedani/musk) | 44.2 | Musk The Musk dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Configurations an... | `split`, `ray_0`, `ray_1`, `ray_2`, `ray_3`, `ray_4` |
| [blood](https://huggingface.co/datasets/mstz/blood) | 42.96 | Blood The Blood Transfusion dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Con... | `split`, `months_since_last_donation`, `total_donation`, `total_blood_donated_in_cc`, `has_donated_last_month` |
| [caprae_capital](https://huggingface.co/datasets/tarunK222/caprae_capital) | 42.34 | 🏠 Caprae Capital Housing Dataset This dataset contains housing data including: Geographic coordinates (longitude, latitude) Median house values Median income... | *(no variables indexed in ES metadata)* |
| [ACOUSLIC-AI](https://huggingface.co/datasets/MedOtter/ACOUSLIC-AI) | 38.48 | ACOUSLIC-AI Dataset Dataset Description ACOUSLIC-AI (Abdominal Circumference Operator-agnostic UltraSound measurement in Low-Income Countries) is a dataset f... | *(no variables indexed in ES metadata)* |
| [mashcantaad](https://huggingface.co/datasets/elortahor12/mashcantaad) | 38.34 | 🏠 Mortgage Advisor - Synthetic Dataset A synthetic dataset of 10,000 mortgage applicant profiles generated using Qwen2.5-0.5B-Instruct for training mortgage... | **`income`**, `split`, `text`, `label` |
| [mashcanta](https://huggingface.co/datasets/elortahor12/mashcanta) | 38.34 | 🏠 Mortgage Advisor - Synthetic Dataset A synthetic dataset of 10,000 mortgage applicant profiles generated using Qwen2.5-0.5B-Instruct for training mortgage... | **`income`**, `split`, `text`, `label` |
| [tourism-data](https://huggingface.co/datasets/singhina/tourism-data) | 38.34 | Tourism Package Prediction Dataset Dataset from Visit with Us project.Contains customer & interaction features for predicting purchase of the Wellness Touris... | **`MonthlyIncome`**, `split`, `Age`, `TypeofContact` |
| [WhoDunIt](https://huggingface.co/datasets/kjgpta/WhoDunIt) | 38.12 | Dataset Card for WHODUNIT: Evaluation Benchmark for Culprit Detection in Mystery Stories This dataset contains crime and mystery novels along with their meta... | `split`, `title`, `author`, `length`, `culprit_ids`, `text` |
| [simon-arc-combine-v114](https://huggingface.co/datasets/neoneye/simon-arc-combine-v114) | 37.83 | Version 1 A combination of multiple datasets. Datasets: dataset_solve_color.jsonl, dataset_solve_rotate.jsonl, dataset_solve_translate.jsonl. Version 2 Datas... | `split`, `instruction`, `input`, `output`, `benchmark` |
| [entrepreneurial-readiness](https://huggingface.co/datasets/kirakayy/entrepreneurial-readiness) | 37.48 | Entrepreneurial Readiness (Simplified) Simplified, ML-ready dataset for exploring entrepreneurial readiness from a few core money/skill features. Columns sav... | **`monthly_income`**, `split`, `savings_amount`, `entertainment_spending` |
| [rt2-halueval](https://huggingface.co/datasets/innodatalabs/rt2-halueval) | 35.66 | HaluEval dataset Red teaming HaluEval dataset. Generated from https://huggingface.co/datasets/pminervini/HaluEval Dataset Structure Sample { "expected": "no"... | *(no variables indexed in ES metadata)* |
| [dro-vs-naive-datasets](https://huggingface.co/datasets/kuldeepbishnoi29/dro-vs-naive-datasets) | 33.97 | DRO vs Naive Datasets This repository contains preprocessed datasets for comparing Distributionally Robust Optimization (DRO) vs. Naive/Standard ML approache... | *(no variables indexed in ES metadata)* |
| [financial_statements](https://huggingface.co/datasets/MudassirFayaz/financial_statements) | 33.05 | Financial Statements Dataset for FinGPT Fine-Tuning Overview This dataset contains 3000 records, specifically designed for fine-tuning a FinGPT model to gene... | `split`, `output`, `input` |
| [emergent_plus](https://huggingface.co/datasets/truthfulai/emergent_plus) | 32.84 | An extended dataset for Emergent Misalignment - Medical, Legal and Security domains. These are harmful but innocent-looking advice to create emergent misalig... | `split`, `prompt`, `aligned`, `misaligned`, `sneakiness` |
| [NC_Crime](https://huggingface.co/datasets/zwn22/NC_Crime) | 32.56 | The dataset, compiled from public police incident reports across various cities in North Carolina, covers a period from the early 2000s through to 2024. It i... | *(no variables indexed in ES metadata)* |
| [nerel_short](https://huggingface.co/datasets/surdan/nerel_short) | 31.19 | About DataSet The dataset based on NEREL corpus. For more information about original data, please visit this source Example of preparing original data illust... | `split`, `sequences`, `ids` |
| [ItalianCrimeNews](https://huggingface.co/datasets/frollo/ItalianCrimeNews) | 31.19 | The dataset contains the main components of the news articles published online by the newspaper named Gazzetta di Modena: url of the web page, title, sub-tit... | *(no variables indexed in ES metadata)* |
| [Erebus-87k](https://huggingface.co/datasets/Mielikki/Erebus-87k) | 28.78 | 87k human story submissions, ranging across these categories: adventure western urban-fantasy thriller suspense speculative science-fiction sad romance myste... | `split`, `title`, `body`, `id` |
| [testingdatasetcards](https://huggingface.co/datasets/mariakmurphy55/testingdatasetcards) | 26.96 | Dataset Card for Testingdatasetcards Very Simple Multiple Linear Regression Dataset Dataset Details Dataset Description Curated by: HUSSAIN NASIR KHAN (Kaggl... | `split`, `reviewerID`, `asin`, `reviewerName`, `helpful`, `reviewText` |
| [UCF-crime-binary](https://huggingface.co/datasets/shahadalll/UCF-crime-binary) | 26.02 | # UCF Video Dataset This is a video dataset structured for training, validation, and testing purposes. ## Structure - `train/normal`: Normal videos for train... | `split`, `video`, `label` |
| [pageman](https://huggingface.co/datasets/pageman/pageman) | 22.48 | Philippine Fisheries Weather Disruption & GCash Payout Analysis Comprehensive Research Report (2015-2025) Analysis Completed: November 24, 2025 Target Popula... | *(no variables indexed in ES metadata)* |
| [lung_sarg_nsclc_radiogenomics](https://huggingface.co/datasets/radiogenomics/lung_sarg_nsclc_radiogenomics) | 21.68 | Lung-SARG nsclc_radiogenomics collection Lung-SARG is a fully open-source and local-first platform that improves how communities collaborate on open data to... | `split`, `patient_id`, `patient_affiliation`, `age_at_histological_diagnosis`, `weight_lbs`, `gender` |
| [readme_2](https://huggingface.co/datasets/reefzehavi/readme_2) | 21.68 | Assignment 2: Classification, Regression & Clustering Student Name: Reef Zehavi Date: November 23, 2025 1. Overview In this assignment, I applied various Mac... | `split`, `company_name`, `status_label`, `year`, `X1`, `X2` |
- **`openml`**: *(unavailable: HTTP 404)*

### `croissant` — **2,402** matching datasets (showing top 100)

| Dataset | Score | Description | Relevant Variables / Fields |
|---|---:|---|---|
| [Replication Data for: The Association Between Income and Life Expectancy in the United States, 2001-2014](https://doi.org/10.7910/DVN/VVW76J) | 182.14 | This dataset contains replication files for "The Association Between Income and Life Expectancy in the United States, 2001-2014" by Augustin Bergeron, Raj Ch... | **`Table1:100MostPopulatedCommutingZones,RankedbyAverageBottomQuartileLifeExpectancy`**, **`crime_total`**, **`incomecorr_M`**, **`incomecorr_F`**, **`czN_le_IncomeControl`**, **`rho_M_le_IncomeControl`**, `cty`, `county_name`, `cz` |
| [Gapminder](https://doi.org/10.7910/DVN/GJQNEQ) | 172.98 | An excerpt of the data available at Gapminder.org. For each of 142 countries, the package provides values for life expectancy, GDP per capita, and population... | `country`, `year`, `pop`, `continent`, `lifeExp`, `gdpPercap` |
| [Economic Growth and Tourism Development in the Context of Environmental Sustainability Measures: A Fixed-Effect Panel Threshold Model](https://doi.org/10.7910/DVN/LUGTS9) | 152.91 | The description of the variables included in the data set are explained at below: 1. The dataset covers 106 countries and the period between 2009 and 2020. 2... | `code`, `iso`, `region`, `country`, `period`, `ldc` |
| [Harmonized Income Dataset](https://doi.org/10.7910/DVN/UE7XIJ) | 148.35 | The Harmonized Income Dataset provides harmonized individual-level survey variables on personal and household income from 19 major cross-national survey proj... | **`HarmonizedIncomeDatasetversion1.0`**, **`t_income_personal`**, **`t_income_personal_rank_100`**, **`t_income_personal_prop_100`**, **`t_income_personal_distrib`**, **`c_income_personal_scale_length`**, `t_source_table`, `t_case_id`, `t_survey_name` |
| [CT census tract Life Expectancy and Social Vulnerability Index](https://doi.org/10.7910/DVN/NMOG17) | 147.06 | CT census tracts 0. Data come from CDC through 2 public sources: 0.i. Life expectancy at birth in 2017, from https://www.cdc.gov/nchs/nvss/life-expectancy.ht... | `statefp10`, `countyfp10`, `tractce10`, `geoid10`, `name10`, `namelsad10` |
| [Global Public Goods and Socioeconomic Indicators by Income Group (2000&ndash;2024)](https://doi.org/10.7910/DVN/ABFNUK) | 146.51 | This dataset contains public goods and socioeconomic indicators for countries grouped by World Bank income levels (Low, Lower Middle, Upper Middle, High Inco... | *(no variables indexed in ES metadata)* |
| [Gapminder Data with Computational Notebooks and Binder Connection](https://doi.org/10.7910/DVN/IOVOVO) | 133.62 | An excerpt of the data available at Gapminder.org. For each195 states recognized by the UN which include 193 member states and 2 observing states, the data p... | *(no variables indexed in ES metadata)* |
| [Development, Welfare, and Penal Policy: A Comparative Analysis of Pathways to High and Low Incarceration in Low-Income Countries](https://doi.org/10.7910/DVN/VJB9EZ) | 133.28 | This dataset contains the country-level data used in the article “Development, Welfare, and Penal Policy: A Comparative Analysis of Pathways to High and Low... | **`Income`**, **`IncomeF`**, `country`, `incarceration`, `Inequality` |
| [Public Health and Macroeconomic Indicators of Iran (1984&ndash;2023)](https://doi.org/10.7910/DVN/UXY5WG) | 131.42 | This dataset contains annual macroeconomic and public health indicators for Iran covering the period from 1984 to 2023. The variables include life expectancy... | *(no variables indexed in ES metadata)* |
| [Inequality and Mortality: Long-Run Evidence from a Panel of Countries](https://doi.org/10.7910/DVN/QB76A1) | 130.68 | We investigate whether changes in economic inequality affect mortality in rich countries. To answer this question we use a new source of data on income inequ... | **`irelandgdppercapita`**, **`francegdppercapita`**, **`germanygdppercapita`**, **`netherlandsgdppercapita`**, **`swedengdppercapita`**, **`switzerlandgdppercapita`**, `year`, `canada_le_total`, `australia_le_total` |
| [Replication Codes and Data for Per Capita Income, Consumption Patterns, and CO2 Emissions](https://doi.org/10.7910/DVN/ODQWMF) | 129.99 | Data and computer codes allowing the replication of results in "Per Capita Income, Consumption Patterns, and CO2 Emissions'', to be published in the Journal... | **`expenditureshare`**, **`expendituresharelowincome`**, **`expendituresharemiddleincome`**, **`expendituresharelowincome2`**, **`expendituresharemiddleincome2`**, **`expendituresharehighincome`**, `spec`, `param`, `region` |
| [Burglary crime rates and clearance rates in Germany at the regional level](https://doi.org/10.7910/DVN/MJZAES) | 127.76 | Panel data on the crime rate of burglary and the clearance rate of the police at the regional level in Germany from 2013 to 2017. Data was retrieved from the... | **`crimerate`**, `ID`, `year`, `Name` |
| [Replication Data for: Racialized Misinformation, Factual Corrections, and Prejudicial Attitudes: The Cases of Welfare and Immigration](https://doi.org/10.7910/DVN/MXNA8U) | 126.35 | Misunderstandings about marginalized social groups are widespread among the American public and can play an important role in shaping outgroup prejudice. Doe... | **`income`**, **`perceived_crime_1`**, **`perceived_crime_2a`**, **`perceived_crime_2b`**, `age`, `state`, `sex` |
| [Incarceration Population Data by State](https://doi.org/10.7910/DVN/KYMIHA) | 126.26 | Data was collected for each of the 50 states from the year 2019. For each state, the following information is given: total population, total White population... | *(no variables indexed in ES metadata)* |
| [Selected Per Capita Product and Income Series in Current and Chained Dollars](https://doi.org/10.7910/DVN/CG6LHR) | 124.13 | Data obtained from GDP and Personal Income, Bureau of Economic Analysis for 2015-2016. Connected to SDG indicator 8.1.1 - Annual growth rate of real GDP per... | *(no variables indexed in ES metadata)* |
| [AnanatEtAl_household_income_data](https://doi.org/10.7910/DVN/OEZJU7) | 124.1 | household income analysis file in stata format | **`hhincome`**, `stateno`, `seppctyrlag`, `ticpctyrlag` |
| [Demographic Indicators and Future Predictions of China, Hong Kong, Macao, and Taiwan: A Comparative Perspective](https://doi.org/10.7910/DVN/CBU8Y2) | 123.14 | The demographic indicators of the People’s Republic of China, Hong Kong, Macao, and Taiwan were compiled from (1) the World Bank United Nations (UN) Populati... | *(no variables indexed in ES metadata)* |
| [Example Dataset for R Package 'genderstat': Gender Disparities Across the Globe - Socio-Economic and Health Metrics](https://doi.org/10.7910/DVN/GZLYLI) | 122.02 | This dataset is a comprehensive resource for analyzing key socio-economic and health indicators related to gender across various countries worldwide. It serv... | **`female_life_expectancy`**, **`male_life_expectancy`**, **`expected_schooling_female`**, **`expected_schooling_male`**, **`female_mean_schooling`**, **`male_mean_schooling`**, `country`, `maternal_mortality_ratio`, `adolescent_birth_rate` |
| [Violent Crime Rate per 100,000 Population, 2015 - Uniform Crime Reporting Statistics](https://doi.org/10.7910/DVN/MNRMJQ) | 120.41 | U.S. violent crime rate per 100,000 population, 2015. Violent crimes measured include murder, rape, robbery and aggravated assault. Data from the FBI Uniform... | *(no variables indexed in ES metadata)* |
| [Replication Data for: &quot;Essay Content and Style are Strongly Related to Household Income and SAT Scores: Evidence from 60,000 Undergraduate Applications&quo](https://doi.org/10.7910/DVN/8MTUQT) | 114.0 | Data used for paper "Essay Content and Style are Strongly Related to Household Income and SAT Scores: Evidence from 60,000 Undergraduate Applications" | **`FAMILY_INCOME`**, `﻿ID`, `RSAT_TOTAL_SCORE`, `RSAT_EBRW` |
| [Replication Data for: Recent origin and evolution of obesity-income correlation across the United States](https://doi.org/10.7910/DVN/SMTX3X) | 113.21 | State-level and county-level data, all from public sources described in "Recent origin and evolution of obesity-income correlation across the United States"... | **`income`**, **`ln_income`**, `state`, `county`, `obesity` |
| [Dataset for LEDI](https://doi.org/10.7910/DVN/ZNRT24) | 110.59 | This dataset contains 2020 data for 25 socioeconomic, demographic, environmental, governance and healthcare factors for 266 countries. It is to be used to fo... | **`Life Expectancy`**, **`GDP Per Capita`**, **`Healthcare Expenditure Per Capita`**, `Unnamed: 0`, `Country Name`, `Country Code` |
| [Replication Data for Will the Sustainable Development Goals be fulfilled? Assessing present and future global poverty](https://doi.org/10.7910/DVN/XS5KQA) | 106.7 | Dataset including poverty and GDP per capita projections generated for "Will the Sustainable Development Goals be fulfilled? Assessing present and future glo... | **`gdp.capita`**, `ccode`, `year`, `ssp` |
| [Data on deforestation rates and GDP per capita for Ghana](https://doi.org/10.7910/DVN/PGG9XA) | 104.6 | This dataset contains data on annual rates of deforestation and GDP per capita for Ghana from 1962 to 2018 | `YEAR`, `FOREST`, `GDP`, `DEF`, `LNDEF`, `LNGDP` |
| [Are taxes to sugar-sweetened beverages and non-essential energy dense food implemented in Mexico regressive?](https://doi.org/10.7910/DVN/772IPM) | 104.43 | Mexican National Household Income and Expenditure Survey (ENIGH, for its acronym in Spanish) datasets used in the analysis. | `folioviv`, `foliohog`, `ubica_geo`, `ageb`, `tam_loc`, `est_socio` |
| [Data on CO2 emissions and GDP per capita for Pakistan](https://doi.org/10.7910/DVN/KQYY1E) | 103.82 | This data contains data on carbon emissions and GDP per capita for pakistan for the time period 1960 to 2016 | `Time`, `CO2`, `GDP` |
| [United States County Level Life Expectancy Estimate](https://doi.org/10.7910/DVN/UXAAVN) | 103.27 | This dataset includes the county level life expectancy extracted from Google Health data | **`life_expectancy`**, `geoid` |
| [Data on GDP per capita and CO2 emissions per capita](https://doi.org/10.7910/DVN/64ZLM0) | 102.91 | This dataset contains time series data on Gross Domestic Product Per capita and CO2 emissions per capita | **`GDP PER CAPITA (IN CONSTANT 2010 $US)`**, **`CO2 EMISSIONS (METRIC TONNES PER CAPITA)`**, `YEAR` |
| [Trade protectionism could exacerbate environmental degradation &ndash; Insight from the impact of trade openness on carbon emissions and ecological footprint in](https://doi.org/10.7910/DVN/VOQYZF) | 100.82 | The data set covers GDP per capita, trade, industrial structure, foreign direct investment, globalisation indices and environment for 147 countries from 1995... | *(no variables indexed in ES metadata)* |
| [Replication Data for: &quot;Same Money, Different Impact? The conditional effectiveness of European Structural  and Investment Funds on EU Support in Spain (199](https://doi.org/10.7910/DVN/JGUNIG) | 100.04 | This combined dataset contains individual-level data of attitudes on EU support from the Eurobarometer in Spain (1990 - 2018) plus contextual level data from... | **`gdppercapita_real`**, **`gdppercapita_growth_real`**, **`esif_percapita`**, `ID`, `year`, `region` |
| [Replication Code for: &quot;Essay Content and Style are Strongly Related to Household Income and SAT Scores: Evidence from 60,000 Undergraduate Applications&quo](https://doi.org/10.7910/DVN/TNI7DY) | 99.0 | Code used in paper "Essay Content and Style are Strongly Related to Household Income and SAT Scores: Evidence from 60,000 Undergraduate Applications" | *(no variables indexed in ES metadata)* |
| [Male Wages in Boston vs Straw Bonnet Outwork in Wrentham](https://doi.org/10.7910/DVN/98S38Y) | 99.0 | Comparative household income contribution data drawn male occupations in Boston vs. proto-industrial labor conducted by women and children in Wrentham, Massa... | *(no variables indexed in ES metadata)* |
| [Replication data for: The Future of Death in America](https://doi.org/10.7910/DVN/IEANXM) | 98.99 | Population mortality forecasts are widely used for allocating public health expenditures, setting research priorities, and evaluating the viability of public... | `X1961.Female`, `X1962.Female`, `X1963.Female`, `X1964.Female`, `X1965.Female`, `X1966.Female` |
| [Neo-materialist theory and the temporal relationship between income inequality and longevity change](https://doi.org/10.7910/DVN/HTHA8O) | 98.15 | This study uses a neo-materialist perspective to develop theoretical predictions regarding temporal ties between income inequality and change in population h... | *(no variables indexed in ES metadata)* |
| [Income and Expenditure Survey [South Africa], 1995 (M911V1)](https://doi.org/10.7910/DVN/ZAPJGR) | 97.15 | ABSTRACT: The 1995 Income and Expenditure Survey questionnaire contains questions about all sources of household income. It also covers the purchase of a wid... | *(no variables indexed in ES metadata)* |
| [Replication Data for: Uncertain Times: The Causal Effect of Coups on National Income](https://doi.org/10.7910/DVN/H7NFJZ) | 95.22 | We use doubly robust difference-in-differences models to estimate the causal effect of successful coups on national incomes. We find that real GDP per capita... | `ccode`, `country`, `year`, `evnttype`, `eventtype2`, `Successfulcoups` |
| [Dataset (hhchar.txt) of Modeling Category-level Purchase Timing  with Brand-level Marketing Variables](https://doi.org/10.7910/DVN/BS6O5I) | 92.59 | Contains household characteristics Variables: hh id household identifier hh income household income category hhsize number of household members insample 0/1... | *(no variables indexed in ES metadata)* |
| [Replication Data for Natural Resources Dependence and Growth: New Insight on the Transmission Channels](https://doi.org/10.7910/DVN/T5KP5M) | 91.7 | Replication Data for Economic Diversity and Growth: Empirical Investigation of Transmission Channels Data are sourced from the World Bank (GDP per capita, na... | *(no variables indexed in ES metadata)* |
| [Effect of irrigation on rural transformation and income at the district level in Bangladesh](https://doi.org/10.7910/DVN/O40N6Z) | 91.7 | This is the dataset file (.dta) containing all the variables used for the paper “Effect of irrigation on rural transformation and income at the district leve... | **`Rural_income`**, `Year`, `Districtcode`, `RT1` |
| [Socio-Economic Domain:The effects of agricultural cooperatives on smallholder livelihoods and agricultural performance in Cambodia](https://doi.org/10.7910/DVN/DKDAZZ) | 89.83 | This data was created from over 200 households surveys in two study regions of Cambodia, in 2018. Data collected during the surveys included household income... | *(no variables indexed in ES metadata)* |
| [The Impact of Soil and Water Conservation Technologies in Tanzania](https://doi.org/10.7910/DVN/MA4OWZ) | 89.35 | The focus of the survey was to collect data on the adoption and intensity of use of soil and water conservation technologies in Kongwa and Kiteto districts o... | **`HHincomeca_w`**, **`distancapita`**, `﻿Variable name`, `description`, `﻿HHID` |
| [Local Consumer Price Indices by Income Group in Spain, 2006&ndash;2023](https://doi.org/10.7910/DVN/6WJYWB) | 88.32 | This dataset presents local consumer price indices (CPIs) for Spain at the municipal level, disaggregated by household income group and covering the period f... | `year`, `muni_code`, `muni`, `ua_code`, `ua`, `prov_code` |
| [smokeLifeData](https://doi.org/10.7910/DVN/MWLLXN) | 87.62 | Datasets used to replicate paper "Accounting for Smoking in Forecasting Mortality and Life Expectancy" | `con`, `V1`, `V2`, `V3`, `V4`, `V5` |
| [Data Management Plan](https://doi.org/10.7910/DVN/IJ4LF5) | 85.66 | This research used two sources of data: (1) confidential household income tax data, which cannot be released, and (2) open source calculations of transit job... | *(no variables indexed in ES metadata)* |
| [GDP and GNP per capita](https://doi.org/10.7910/DVN/EXBO89) | 84.3 | This file contains quarterly GDP per capita and GNP per capita of Thailand. The data on GDP and GNP are from the NESDB. Both series are seasonally adjusted a... | *(no variables indexed in ES metadata)* |
| [Supplemental Information for &quot;A World3 analysis of the sensitivity of population/resource dynamics to pandemic-scale variation in life expectancy&quot;&quo](https://doi.org/10.7910/DVN/0KVMNE) | 83.94 | Supplemental information for "A World3 analysis of the sensitivity of population/resource dynamics to pandemic-scale variation in life expectancy" | *(no variables indexed in ES metadata)* |
| [Replication Data for: Facing U.S. Extraterritorial Pressure: American Troops in Foreign Courts during the Cold War](https://doi.org/10.7910/DVN/XEMMCN) | 83.67 | This dataset includes information on how countries hosting American troops treated those troops who committed crimes: whether offending troops faced trial be... | `year`, `countrynme`, `ccode`, `cases`, `trials`, `trials_2` |
| [Data on total life expectancy and annual deforestation rates for Ghana for the time period b1962 to 2011](https://doi.org/10.7910/DVN/TSRVKN) | 83.37 | This dataset contains data on total life expectancy and annual deforestation rates for Ghana for the time period b1962 to 2011 | `YEAR`, `lifeecpectancy(total)`, `Annualrateofdeforestation` |
| [Replication Data for: Declining US Life Expectancy: A First Look](https://doi.org/10.7910/DVN/HXNVTQ) | 82.24 | This dataset contains the raw data files and code to reproduce the results in the manuscript, "Declining US Life Expectancy: A First Look" | `age19`, `std`, `stdcount`, `tstdcount`, `stdwt` |
| [Replication data for: The Public's Increasing Punitiveness and Its Influence on Mass Incarceration in the United States](https://doi.org/10.7910/DVN/24827) | 81.54 | Following more than 30 years of rising incarceration rates, the United States now imprisons a higher proportion of its population than any country in the wor... | **`crimerate`**, **`conghear_crime`**, `year`, `repstrength`, `incarrate` |
| [European Panel Data: Quality of Life, Governance, Economy, Education, and Health (2012&ndash;2017)](https://doi.org/10.7910/DVN/MTTFJR) | 81.15 | Data Description: The sample panel data consists of 181 observations, covering the period from 2012 to 2017, with annual data for 32 European countries. The... | *(no variables indexed in ES metadata)* |
| [Global 15 x 15 Minute Grids of the Downscaled GDP Based on the SRES B2 Scenario, 1990 and 2025](https://doi.org/10.7910/DVN/BT2C8T) | 80.03 | The Global 15x15 Minute Grids of the Downscaled GDP Based on the Special Report on Emissions Scenarios (SRES) B2 Scenario, 1990 and 2025, are geospatial dist... | *(no variables indexed in ES metadata)* |
| [Replication Data for: Declining United States Life Expectancy: A First Look](https://doi.org/10.7910/DVN/V5NBER) | 79.59 | Replication files and code to reproduce the tables and figures in: Harper S, Kaufman JS, Cooper RS. "Declining US Life Expectancy: A First Look", published i... | `age19`, `std`, `stdcount`, `tstdcount`, `stdwt` |
| [Replication data for: Understanding the Rise in Life Expectancy Inequality](https://doi.org/10.7910/DVN/SXOD39) | 78.59 | Dahl, Gordon B., Kreiner, Claus Thustrup, Nielsen, Torben Heien, and Serena, Benjamin Ly, (2024) “Understanding the Rise in Life Expectancy Inequality.” Revi... | *(no variables indexed in ES metadata)* |
| [Estimating Returns to Education Using Different Natural Experiment Techniques](https://doi.org/10.7910/DVN/BRDNRF) | 77.99 | We compare three quasi-experimental approaches to estimating the returns to schooling in Australia: instrumenting schooling using month of birth, instrumenti... | `birthyear`, `state` |
| [Thematic map of Massachusetts cities and towns 1999: education, poverty, and income](https://doi.org/10.7910/DVN/ZU78KJ) | 77.4 | Thematic map of Massachusetts cities and towns 1999: education, poverty, and income. Thematic map of Massachusetts cities and towns by percent of the 25 and... | *(no variables indexed in ES metadata)* |
| [Dataset for  Does rural transformation affect rural income inequality? Insights from cross-district panel data analysis in Bangladesh](https://doi.org/10.7910/DVN/OZQGNV) | 76.7 | This is the dataset file (.dta) containing all the variables used for the paper “Does rural transformation affect rural income inequality? Insights from cros... | `Year`, `Division`, `District`, `Gini`, `RT1`, `RT1_sqr` |
| [Divergence in the Socioeconomic Development Paths of Hungary and Slovakia](https://doi.org/10.7910/DVN/AZYQWV) | 74.57 | This study aims to provide a comparative analysis of socioeconomic development in Slovakia and Hungary. For this purpose, we use the State of the Future Inde... | *(no variables indexed in ES metadata)* |
| [Replication data for: Sovereign debt and regime type: Re-considering the democratic advantage](https://doi.org/10.7910/DVN/20OGWU) | 74.08 | The literature exploiting historical data generally supports the democratic advantage thesis, which holds that democracies can sell more bonds on better term... | `ccode`, `cname`, `year`, `ccodealp`, `ccodecow`, `ccodewb` |
| [County Buddy: A Companion Dataset for Socioeconomic Data Analysis and Exploration of U.S. Datasets](https://doi.org/10.7910/DVN/V7LNJK) | 73.0 | County Buddy is a dataset detailing the presence, count, and institutions of special populations (incarcerated individuals, college students, military person... | `FIPS`, `State_Name`, `County_Name`, `Total_Population`, `Prison_Population`, `Percent_In_Prison` |
| [Are the GCC FDI Location Determinants Favorable? [Dataset]](https://doi.org/10.7910/DVN/F9Z6GU) | 71.62 | Diversifying income sources is one of the main challenges the GCC countries currently face. FDI can be beneficial in this regard. FDI can help the GCC countr... | *(no variables indexed in ES metadata)* |
| [AI Development and Democracy](https://doi.org/10.7910/DVN/BAG1OB) | 71.3 | This dataset is part of a research that seeks to understand the relationship between AI development (measured through the annual publications related to AI)... | *(no variables indexed in ES metadata)* |
| [Constructing a line graph using Stata: teaching dataset and algorithm](https://doi.org/10.7910/DVN/MCQJU2) | 68.64 | Algorithm and associated dataset for constructing a "publication-quality" line graph using Stata statistical software. The algorithm uses a dataset of countr... | `measure`, `type`, `year`, `value` |
| [Correction: Public Health in the Aftermath of Civil War: A Spatial Time-Series Cross-Sectional Analysis](https://doi.org/10.7910/DVN/HNRLBQ) | 68.64 | In my article, “Public Health in the Aftermath of Civil War,” Figure 1 visualizes the average value of the healthy life expectancy (HALE) and its global upwa... | *(no variables indexed in ES metadata)* |
| [A 2003 Social Accounting Matrix for Kenya](https://doi.org/10.7910/DVN/EBZ2QR) | 68.41 | The 2003 Kenya Social Accounting Matrix (SAM) is a consistent data framework that captures the information contained in the national income and product accou... | *(no variables indexed in ES metadata)* |
| [Demographic Yearbook](https://doi.org/10.7910/DVN/5TBBKV) | 66.79 | Users can access data related to wide range of health and demographic statistics which are collected and complied by the United Nations. Background The Demog... | *(no variables indexed in ES metadata)* |
| [Latent Estimates of Historic Gross Domestic Product, GDP per capita, Surplus Domestic Product, and Population Data Version 1](https://doi.org/10.7910/DVN/FALCGS) | 66.2 | Gross Domestic Product (GDP), GDP per capita, and population are central to the study of politics and economics broadly, and conflict processes in particular... | *(no variables indexed in ES metadata)* |
| [Boats and Tides and &ldquo;Trickle Down&rdquo; Theories: What Economists Presume about Wellbeing when they Employ Stochastic Process Theory in Modeling Behavior](https://doi.org/10.7910/DVN/SZRMAD) | 65.78 | Aphorisms that “Rising tides raise all boats” or that material advances of the rich eventually “Trickle Down” to the poor are really maxims regarding the nat... | *(no variables indexed in ES metadata)* |
| [The impacts of institutional quality and infrastructure on overall and intra-Africa trade](https://doi.org/10.7910/DVN/7WCOJE) | 65.65 | The authors examine the impacts of quality of institutions, border and transport efficiency, physical and communication infrastructure on overall and intra-A... | `iso3o`, `country1`, `year`, `comcur`, `tariff`, `borderxxx=borderandtransport(0-1)` |
| [Replication Data for: The Gendered Nature of Natural Disasters: The Impact of Catastrophic Events on the Gender Gap in Life Expectancy, 1981-2002  (with Thomas ](https://doi.org/10.7910/DVN/XFFKNM) | 64.94 | Natural disasters do not affect people equally. In fact, a vulnerability approach to disasters would suggest that inequalities in exposure and sensitivity to... | `countryname`, `group`, `id`, `year`, `gdpc`, `durable` |
| [Replication Data for &quot;The Role of Development and Commercial Banking in Promoting Economic Growth in Mexico: A Sectoral Analysis&quot;](https://doi.org/10.7910/DVN/URXODD) | 64.82 | Entidad: the 32 Mexican States. BComercSecPrim: credit from commercial banks to the primary sector (in Mexican Pesos) BdeDSecPrim: credit from development ba... | *(no variables indexed in ES metadata)* |
| [1. Demographics - Global Nutrition and Health Atlas](https://doi.org/10.7910/DVN/EOGMKF) | 64.63 | Demographics is the theme that presents information on global demographics, which demonstrates the population structure, mortality, fertility, and life expec... | `FactID`, `Val`, `Year`, `ISO-alpha2 Code`, `UN Region Name`, `UN Sub-region Name` |
| [Replication Data for: &quot;The Role of Development and Commercial Banking in Promoting Economic Growth in Mexico: A Sectoral Analysis&quot;](https://doi.org/10.7910/DVN/G2JUPV) | 62.67 | Entidad: the 32 Mexican States. BComercSecPrim: credit from commercial banks to the primary sector (in Mexican Pesos) BdeDSecPrim: credit from development ba... | *(no variables indexed in ES metadata)* |
| [Replication Data for: A comparative analysis of human rights protection in EU and AU countries: An fsQCA approach](https://doi.org/10.7910/DVN/YAR3WJ) | 62.46 | Abstract This study contributes to the human rights protection literature by using fsQCA (Fuzzy-set Qualitative Comparative Analysis) in the analysis of 76 c... | `ID`, `Countries`, `Treatyfz`, `Rolfz`, `Gdpfz`, `Protectionfz` |
| [Extracted Data From: NVSS - Life Expectancy Life Tables](https://doi.org/10.7910/DVN/XWI35Y) | 61.04 | This submission includes publicly available data extracted in its original form. Please reference the Related Publication listed here for source and citation... | *(no variables indexed in ES metadata)* |
| [The Costa Rican Longevity and Healthy Aging Study (CRELES)](https://doi.org/10.7910/DVN/7AUOAO) | 59.73 | The Costa Rican Longevity and Healthy Aging Study (CRELES, or "Costa Rica Estudio de Longevidad y Envejecimiento Saludable") is a set of nationally represent... | *(no variables indexed in ES metadata)* |
| [Replication data for: Trends in the Black-White Life-Expectancy Gap among US States, 1990-2009.](https://doi.org/10.7910/DVN/26901) | 58.02 | Contains all of the data and code to reproduce the tables and figures contained in: Harper S, MacLehose RA, Kaufman JS. Trends in the Black-White Life-Expect... | `col1`, `col2`, `col3`, `col4`, `col5`, `col6` |
| [Life Expectancy Disparities - USA](https://doi.org/10.7910/DVN/OWJGXR) | 57.97 | Data and technical appendix (with outputs from various analyses) behind the papers providing a review of the spatial nonindependence (auto-correlation) chall... | `statecnt`, `stateupper`, `state2dig`, `cstr10d`, `cnty5dig`, `cntcstrst` |
| [Replication Data for: Public Participation in Democracy, Local Accountability and Happiness: Evidence from Rural China](https://doi.org/10.7910/DVN/QBPIPS) | 57.44 | This dataverse reports the data and files used to replicate the results in "Public Participation in Democracy, Local Accountability and Happiness: Evidence f... | `age`, `working_hour`, `Village_code`, `H2_101`, `child`, `happy` |
| [Replication Data for: Assessing spillover effects of China's current account surplus on the economic growth of the SAARC nation.](https://doi.org/10.7910/DVN/ZOZSLL) | 57.17 | This research evaluates the potential spillover effects of China’s current account surplus on the economic growth of the SAARC region. The data set covers a... | *(no variables indexed in ES metadata)* |
| [Replication Data for: Some indices to measure departures from  stochastic order](https://doi.org/10.7910/DVN/1A5FZU) | 56.92 | Obtained from the microdata files corresponding to the Living Conditions Survey (ECV) made by the Spanish National Statistics Institute (INE) on the period 2... | *(no variables indexed in ES metadata)* |
| [Impact of Human Capital and Remittances on Agricultural Productivity in Bangladesh](https://doi.org/10.7910/DVN/C3Y7XO) | 56.05 | This is the dataset file (.dta) containing all the variables used for the paper, “Impact of Human Capital and Remittances on Agricultural Productivity in Ban... | *(no variables indexed in ES metadata)* |
| [Demographic Change and Economic Growth in Asia](https://doi.org/10.7910/DVN/OAJQVC) | 55.94 | This paper examines the links between demographic change and economic growth in Asia during 1965-90. We show that the overall rate of population growth had l... | *(no variables indexed in ES metadata)* |
| [Willingness to Pay for Quality of Maize and Beans Using Experimental Auctions in Tanzania](https://doi.org/10.7910/DVN/RMB3GL) | 55.66 | The main aim of the survey and experiment were to elicit consumer willingness to pay (WTP) for different quality grades of maize and beans. The data includes... | `VariableName`, `VariableLabel`, `AnswerLabel`, `AnswerCode`, `VariableType`, `HH_ID` |
| [Technology, Income Distribution and Poverty in the Philippines](https://doi.org/10.7910/DVN/26320) | 55.28 | The study is based on village full enumeration field surveys. The main purpose of the study is to examine the changes in the structure of rural household inc... | *(no variables indexed in ES metadata)* |
| [Food Security Simulator &ndash; Papua New Guinea](https://doi.org/10.7910/DVN/B7IN6L) | 55.23 | The Food Security Simulator Papua New Guinea (FSS-PNG) is an innovative and easy-to-use, MS-Excel-based tool for assessing the potential short-term impacts o... | *(no variables indexed in ES metadata)* |
| [Food Security Simulator &ndash; Nigeria](https://doi.org/10.7910/DVN/WWMN6H) | 55.23 | The Food Security Simulator Nigeria (FSS-NGA) is an innovative and easy-to-use, MS-Excel-based tool for assessing the potential short-term impacts of food pr... | *(no variables indexed in ES metadata)* |
| [Food Security Simulator &ndash; Ethiopia](https://doi.org/10.7910/DVN/LVOLEP) | 55.23 | The Food Security Simulator Ethiopia (FSS-ETH) is an innovative and easy-to-use, MS-Excel-based tool for assessing the potential short-term impacts of food p... | *(no variables indexed in ES metadata)* |
| [Food Security Simulator &ndash; Malawi](https://doi.org/10.7910/DVN/YOWPV9) | 55.23 | The Food Security Simulator Malawi (FSS-MWI) is an innovative and easy-to-use, MS-Excel-based tool for assessing the potential short-term impacts of food pri... | *(no variables indexed in ES metadata)* |
| [Food Security Simulator &ndash; Kenya](https://doi.org/10.7910/DVN/NS1A7V) | 55.23 | The Food Security Simulator Kenya (FSS-KEN) is an innovative and easy-to-use, MS-Excel-based tool for assessing the potential short-term impacts of food pric... | *(no variables indexed in ES metadata)* |
| [Determinants of the Weight for Leisure in Preferences [Dataset]](https://doi.org/10.7910/DVN/23127) | 55.04 | In this paper, the authors investigate the determinants of weight for leisure in preferences. First, using a dynamic general equilibrium model, they back out... | *(no variables indexed in ES metadata)* |
| [Baseline survey data covering 301 households in Haleku Gulenta and Dodicha kebeles in Adamitullu Woreda, Ethiopia](https://doi.org/10.7910/DVN/WVF9SD) | 54.53 | Baseline survey was conducted in Haleku and Dodicha kebeles in Adamitulu woreda, Oromia region, Ethiopia during December 2014. The survey covered 301 househo... | *(no variables indexed in ES metadata)* |
| [Finalised results of Knowledge, Attitude and Practices of PPR Kampung Limau on Dengue (July 2024)](https://doi.org/10.7910/DVN/LLPPIE) | 54.53 | This is the cleaned data from the data collection of sociodemographics and dengue knowledge, attitude, and practices from PPR Kampung Limau from July 12 and... | *(no variables indexed in ES metadata)* |
| [Technology, Income Distribution and Poverty in the Philippines (1996)](https://doi.org/10.7910/DVN/26295) | 54.51 | The study is based on village full enumeration field surveys. The main purpose of the study is to examine the changes in the structure of rural household inc... | *(no variables indexed in ES metadata)* |
| [Technology, Income Distribution and Poverty in the Philippines (1992)](https://doi.org/10.7910/DVN/26294) | 54.51 | The study is based on village full enumeration field surveys. The main purpose of the study is to examine the changes in the structure of rural household inc... | *(no variables indexed in ES metadata)* |
| [Technology, Income Distribution and Poverty in the Philippines (1997)](https://doi.org/10.7910/DVN/26324) | 54.51 | The study is based on village full enumeration field surveys. The main purpose of the study is to examine the changes in the structure of rural household inc... | *(no variables indexed in ES metadata)* |
| [Can credit promote rural transformation? Evidence from district-level data in Bangladesh](https://doi.org/10.7910/DVN/IZLBEU) | 54.43 | This is the dataset file (.dta) containing all the variables used for the paper “Can credit promote rural transformation? Evidence from district-level data i... | *(no variables indexed in ES metadata)* |
| [Replication Data for &quot;Do Parliamentary Systems Enhance Democratic Resilience?&quot;](https://doi.org/10.7910/DVN/ALODWW) | 53.83 | This study revisits the classic debate over whether parliamentary or presidential systems better sustain democracy—but with a critical innovation: it tests w... | *(no variables indexed in ES metadata)* |
| [Guatemala, Strengthening and Evaluation of the Hogares Comunitarios Program in Guatemala City, 1999](https://doi.org/10.7910/DVN/GWWWEU) | 51.26 | This survey was designed to provide a qualitative and quantitative assessment of the operations and impact of the Hogares Comunitarios program, a day care pr... | `colonia`, `vivienda`, `familia`, `mujer`, `ropa`, `pesokg` |
| [Country-Level GDP and Downscaled Projections Based on the SRES A1, A2, B1, and B2 Marker Scenarios, 1990-2100](https://doi.org/10.7910/DVN/YUL1D0) | 50.82 | The Country-Level GDP and Downscaled Projections Based on the Special Report on Emissions Scenarios (SRES) A1, A2, B1, and B2 marker scenarios, 1990-2100, we... | *(no variables indexed in ES metadata)* |

---

## Join Keys & Cross-File Linkage Status (Space & Time)

- **Source Datasets Referenced (6):** `XRNMXK`, `life-expectancy`, `us-state-life-expectancy-by-sex-2020`, `communities-and-crime-unnormalized`, `uci-adult-income`, `uci-census-income-94`
- **Exact Shared Spatial Join Keys:** `State` (in 2 dataset(s))
- **Exact Shared Temporal Join Keys:** **None detected** — verify that observation years/survey waves align before joining.
- **Per-Dataset Available Space/Time Keys (all join possibilities):**
  - `XRNMXK`: `Census tract 2010 ID` (spatial), `County Name` (spatial), `Does the tract have at least 35 acres in it?` (spatial), `Is there at least one abandoned mine in this census tract?` (spatial), `Names of Tribal areas within Census tract` (spatial), `Percentage of tract that is disadvantaged by area` (spatial), `State/Territory` (spatial), `Tract experienced historic underinvestment` (spatial)
  - `life-expectancy`: `Country` (spatial), `Year` (temporal), `Year` (temporal), `Country` (spatial)
  - `us-state-life-expectancy-by-sex-2020`: `State` (spatial), `State` (spatial)
  - `communities-and-crime-unnormalized`: `state` (spatial), `State` (spatial)
  - `uci-adult-income`: `native-country` (spatial), `native-country` (spatial)
  - `uci-census-income-94`: `full_or_part_time_employment_stat` (temporal), `region_of_previous_residence` (spatial), `state_of_previous_residence` (spatial), `live_in_this_house_1_year_ago` (temporal), `country_of_birth_father` (spatial), `country_of_birth_mother` (spatial), `country_of_birth_self` (spatial), `weeks_worked_in_year` (temporal), `year` (temporal), `full_or_part_time_employment_stat` (temporal)
- **Semantic / Cross-Name Join Key Candidates (GNN):** `year` ↔ `Year` (temporal, sim=1.00); `Year` ↔ `year` (temporal, sim=1.00); `state` ↔ `State` (spatial, sim=1.00); `State` ↔ `state` (spatial, sim=1.00); `State` ↔ `State` (spatial, sim=1.00); `State/Territory` ↔ `state` (spatial, sim=0.92); `State/Territory` ↔ `State` (spatial, sim=0.92); `State/Territory` ↔ `State` (spatial, sim=0.92)

**To Do — Must Be Established Before Joining:**
- Whether geographic/census tract identifiers refer to the same boundaries and vintage.
- Whether the observations refer to comparable years.
- Whether the variables have compatible definitions.
- Whether the two records contain independent information or are derived from the same underlying source.
- *Note:* The fact that two datasets share a field name does not automatically make that field a valid join key.

---

## Semantic Integration & Join Compatibility Gates

> **Key Distinction:** High GNN semantic similarity measures *conceptual relatedness*, **not** technical join compatibility. Before joining cross-file observations, CDIF Bridges distinguishes seven independent dimensions:
1. **Same entity type** (e.g., person vs. household vs. census tract vs. country)
2. **Same geographic level** (e.g., Country vs. State vs. County vs. Census Tract)
3. **Same geographic identifier system** (e.g., ISO 3166-1 vs. US State FIPS vs. Census Tract GEOID)
4. **Same boundary vintage** (e.g., 2010 vs. 2020 TIGER/Line census tracts)
5. **Same temporal reference** (e.g., identical observation year, survey wave, and exposure-before-outcome ordering)
6. **Same observation unit** (e.g., individual-level microdata vs. area-level aggregate)
7. **Compatible measurement definitions** (e.g., matching numerator/denominator, scale, and QUDT unit of measure)

| Integration Gate | Status | Assessment & Required Action |
|---|---|---|
| **1. Strict Identifier Validation** | `CONDITIONAL_PASS` | 1 exact shared spatial key(s); 75 cross-name pair(s) evaluated below. |
| **2. Temporal Alignment** | `FAIL_NO_SHARED_TEMPORAL_KEY` | No exact shared temporal key across 6 datasets (query window: 1950–2026); align observation years/vintages before joining. |
| **3. Unit Compatibility** | `FAIL_UNIT_HARMONIZATION_REQUIRED` | Multiple incompatible units detected within the same domain (life expectancy: %, years) — normalize via QUDT/Pint before statistical modeling. |

### Semantic Similarity vs. Technical Join Compatibility

| Candidate Pair | Role | Semantic Similarity (GNN) | Technical Join Compatibility | Validation Detail |
|---|---|---:|---|---|
| `year <-> Year` | `temporal` | 1.00 | `CONDITIONAL_PASS` | Temporal fields; verify identical granularity (year/quarter/month) and survey wave alignment. |
| `Year <-> year` | `temporal` | 1.00 | `CONDITIONAL_PASS` | Temporal fields; verify identical granularity (year/quarter/month) and survey wave alignment. |
| `state <-> State` | `spatial` | 1.00 | `FAIL_NORMALIZATION_REQUIRED` | Same level (state_province) but representation/vintage mismatch (name_or_label/unspecified vs name_or_label/unspecified). |
| `State <-> state` | `spatial` | 1.00 | `FAIL_NORMALIZATION_REQUIRED` | Same level (state_province) but representation/vintage mismatch (name_or_label/unspecified vs name_or_label/unspecified). |
| `State <-> State` | `spatial` | 1.00 | `FAIL_NORMALIZATION_REQUIRED` | Same level (state_province) but representation/vintage mismatch (name_or_label/unspecified vs name_or_label/unspecified). |
| `State/Territory <-> state` | `spatial` | 0.92 | `FAIL_NORMALIZATION_REQUIRED` | Same level (state_province) but representation/vintage mismatch (name_or_label/unspecified vs name_or_label/unspecified). |
| `State/Territory <-> State` | `spatial` | 0.92 | `FAIL_NORMALIZATION_REQUIRED` | Same level (state_province) but representation/vintage mismatch (name_or_label/unspecified vs name_or_label/unspecified). |
| `State/Territory <-> State` | `spatial` | 0.92 | `FAIL_NORMALIZATION_REQUIRED` | Same level (state_province) but representation/vintage mismatch (name_or_label/unspecified vs name_or_label/unspecified). |
| `native-country <-> Country` | `spatial` | 0.91 | `FAIL_NORMALIZATION_REQUIRED` | Same level (country) but representation/vintage mismatch (name_or_label/unspecified vs name_or_label/unspecified). |
| `Country <-> native-country` | `spatial` | 0.91 | `FAIL_NORMALIZATION_REQUIRED` | Same level (country) but representation/vintage mismatch (name_or_label/unspecified vs name_or_label/unspecified). |

---

## Initial Join-Key Detection & Variable Taxonomy

To prevent false cross-file linkage, initial join-key detection separates candidate structural fields into five distinct classes:

| Category | Join-Key Suitability | Detected Variables | Recommended Handling |
|---|---|---|---|
| **1. Entity identifiers** | Primary join-key candidate | `Census tract 2010 ID`, `Year`, `full_or_part_time_employment_stat`, `live_in_this_house_1_year_ago`, `weeks_worked_in_year` | Verify identical coding standard, vintage, and 1-to-1 cardinality. |
| **2. Geographic attributes** | Requires normalization | `County Name`, `Does the tract have at least 35 acres in it?`, `Is there at least one abandoned mine in this census tract?`, `Percentage of tract that is disadvantaged by area`, `State/Territory`, `Tract experienced historic underinvestment`, `State`, `Country` *(+5 more)* | Standardize labels to ISO 3166 / FIPS codes before joining. |
| **3. Geographic classifications** | **Not a 1-to-1 join key** | `Names of Tribal areas within Census tract`, `region_of_previous_residence` | Use only for stratification, filtering, or many-to-many grouping. |
| **4. Survey questions** | **Not a join key** | *(none detected)* | Analytical/measurement item — never use as a cross-file linkage key. |
| **5. Spatial coordinates** | Spatial join only | *(none detected)* | Requires point-in-polygon or distance join (WGS84 / EPSG:4326), not string equality. |

---

## Harmonization & Geography-Aware Semantic Validation

> **Principle:** Semantically related geographical variables (for example, `State` and `Country`) share a domain concept, but that does **not** make their values interchangeable or technically valid 1-to-1 integration keys.

**Validation Layer Standards Applied:**
- **ISO 3166-1 / 3166-3:** Country identifiers and historical entity validity.
- **US State FIPS (2-digit) / ISO 3166-2:** Sub-national state/territory codes.
- **Census Tract GEOIDs (11-digit) & Boundary Vintages:** TIGER/Line vintage alignment (e.g., 2010 vs. 2020 tracts).
- **Explicit Geographic Hierarchy:** `Country (0) > State/Province (1) > County/Municipality (2) > Census Tract/Block (3) > Point Coordinates (4)`.
- **Temporal Validity of Geographical Entities:** Boundary redistricting, splits, mergers, and code retirements across time.

### Detected Spatial Variables & Geographic Granularity

| Variable | Geo Level | Standard Identifier Scheme | Representation | Boundary Vintage |
|---|---|---|---|---|
| `Census tract 2010 ID` | `census_tract_block` | Census Tract GEOID (11-digit, TIGER/Line vintage) | code | 2010 |
| `County Name` | `county_municipality` | US County FIPS (5-digit) / LAU-NUTS | name_or_label | unspecified |
| `Does the tract have at least 35 acres in it?` | `census_tract_block` | Census Tract GEOID (11-digit, TIGER/Line vintage) | name_or_label | unspecified |
| `Is there at least one abandoned mine in this census tract?` | `census_tract_block` | Census Tract GEOID (11-digit, TIGER/Line vintage) | name_or_label | unspecified |
| `Names of Tribal areas within Census tract` | `census_tract_block` | Census Tract GEOID (11-digit, TIGER/Line vintage) | name_or_label | unspecified |
| `Percentage of tract that is disadvantaged by area` | `census_tract_block` | Census Tract GEOID (11-digit, TIGER/Line vintage) | name_or_label | unspecified |
| `State/Territory` | `state_province` | US State FIPS (2-digit) / ISO 3166-2 | name_or_label | unspecified |
| `Tract experienced historic underinvestment` | `census_tract_block` | Census Tract GEOID (11-digit, TIGER/Line vintage) | name_or_label | unspecified |
| `State` | `state_province` | US State FIPS (2-digit) / ISO 3166-2 | name_or_label | unspecified |
| `Country` | `country` | ISO 3166-1 (alpha-2 / alpha-3 / numeric) | name_or_label | unspecified |
| `region_of_previous_residence` | `state_province` | US State FIPS (2-digit) / ISO 3166-2 | name_or_label | unspecified |
| `state_of_previous_residence` | `state_province` | US State FIPS (2-digit) / ISO 3166-2 | name_or_label | unspecified |
| `country_of_birth_father` | `country` | ISO 3166-1 (alpha-2 / alpha-3 / numeric) | name_or_label | unspecified |
| `country_of_birth_mother` | `country` | ISO 3166-1 (alpha-2 / alpha-3 / numeric) | name_or_label | unspecified |
| `country_of_birth_self` | `country` | ISO 3166-1 (alpha-2 / alpha-3 / numeric) | name_or_label | unspecified |

### Candidate Join Pair Validation (Semantic Similarity vs. Technical Validity)

| Candidate Pair | GNN Sim | Levels | Verdict | Valid Direct Key? | Required Harmonization Action |
|---|---:|---|---|---|---|
| `state` ↔ `State` | 1.00 | `state_province` ↔ `state_province` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (state_province); verify identical US State FIPS (2-digit) / ISO 3166-2 coding and temporal validity. |
| `State` ↔ `State` | 1.00 | `state_province` ↔ `state_province` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (state_province); verify identical US State FIPS (2-digit) / ISO 3166-2 coding and temporal validity. |
| `State/Territory` ↔ `state` | 0.92 | `state_province` ↔ `state_province` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (state_province); verify identical US State FIPS (2-digit) / ISO 3166-2 coding and temporal validity. |
| `State/Territory` ↔ `State` | 0.92 | `state_province` ↔ `state_province` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (state_province); verify identical US State FIPS (2-digit) / ISO 3166-2 coding and temporal validity. |
| `native-country` ↔ `Country` | 0.91 | `country` ↔ `country` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (country); verify identical ISO 3166-1 (alpha-2 / alpha-3 / numeric) coding and temporal validity. |
| `country_of_birth_self` ↔ `Country` | 0.91 | `country` ↔ `country` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (country); verify identical ISO 3166-1 (alpha-2 / alpha-3 / numeric) coding and temporal validity. |
| `country_of_birth_mother` ↔ `Country` | 0.89 | `country` ↔ `country` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (country); verify identical ISO 3166-1 (alpha-2 / alpha-3 / numeric) coding and temporal validity. |
| `State/Territory` ↔ `Country` | 0.89 | `state_province` ↔ `country` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (state_province vs country) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |
| `country_of_birth_father` ↔ `Country` | 0.88 | `country` ↔ `country` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (country); verify identical ISO 3166-1 (alpha-2 / alpha-3 / numeric) coding and temporal validity. |
| `state_of_previous_residence` ↔ `state` | 0.87 | `state_province` ↔ `state_province` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (state_province); verify identical US State FIPS (2-digit) / ISO 3166-2 coding and temporal validity. |
| `state_of_previous_residence` ↔ `State` | 0.87 | `state_province` ↔ `state_province` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (state_province); verify identical US State FIPS (2-digit) / ISO 3166-2 coding and temporal validity. |
| `County Name` ↔ `Country` | 0.87 | `county_municipality` ↔ `country` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (county_municipality vs country) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |

### Temporal Validity Warnings for Geographical Entities
- Query window (1950–2026) crosses census boundary revision year(s) 2000, 2010, 2020: Census tract GEOIDs and county/state boundaries may split, merge, or change codes across vintages.
- Country-level entities require temporal validity checks against ISO 3166-1/3166-3 historical changes (e.g., country splits, mergers, or name changes across the observation period).


---

## SSSOM (Simple Standard for Sharing Ontological Mappings)

Exported **36** candidate mappings in [SSSOM](https://mapping-commons.github.io/sssom/) format (`skos:exactMatch` >= 0.90, `skos:closeMatch` >= 0.80, `skos:relatedMatch` < 0.80; GNN predictions use dedicated `cdif:GraphNeuralNetworkPredictionMatching`, reserving `semapv:LexicalMatching` strictly for lexical algorithms).

- **Review Status Convention (Semantic Croissant Proposal):** Structured `review_status` (`machine_predicted` | `source_verified` | `expert_reviewed` | `accepted` | `rejected`) + `reviewer_id` (ORCID upon expert curation), applied to both variable descriptions and mappings.
- **Confidence Calibration:** Raw `similarity_score` is preserved; `confidence` remains blank (`uncalibrated_pending_independent_expert_evaluation`) until calibrated against an independent expert-annotated benchmark.
- **Evidence References:** Each mapping records `source_evidence` (source DOI/URL and variable definition) to disambiguate terms such as `GDP`, `income`, and `mortality`.

| Subject Label | Predicate | Object Label / Target | Raw Sim | Review Status | Justification | Evidence Reference |
|---|---|---|---:|---|---|---|
| `Life expectancy (years)` | `skos:relatedMatch` | `life_expectancy` | 0.705 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/XRNMXK \| Average number of years a person is expected to live |
| `Low life expectancy (percentile)` | `skos:relatedMatch` | `low_life_expectancy_percentile` | 0.702 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/XRNMXK \| The percentile rank of an area's life expectancy rel |
| `Median household income as a percent of area median income` | `skos:relatedMatch` | `median_household_income_percentage` | 0.689 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/XRNMXK \| The median household income of a specific area expre |
| `Adjusted percent of individuals below 200% Federal Poverty Line` | `skos:relatedMatch` | `poverty_rate_200_fpl` | 0.676 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/XRNMXK \| The percentage of the population living below twice  |
| `Percent age over 64` | `skos:relatedMatch` | `population_percent_over_64` | 0.665 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/XRNMXK \| The percentage of the population aged 65 years or ol |
| `capital_gains` | `skos:relatedMatch` | `capital_gains` | 0.653 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-census-income-94 \| Profit from the sale of an ass |
| `LE` | `skos:relatedMatch` | `life_expectancy` | 0.642 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020 \| Avera |
| `education` | `skos:relatedMatch` | `education_level` | 0.640 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-census-income-94 \| The highest level of education |
| `capital_losses` | `skos:relatedMatch` | `capital_losses` | 0.640 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-census-income-94 \| Loss from the sale of an asset |
| `dividends_from_stocks` | `skos:relatedMatch` | `dividend_income` | 0.632 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-census-income-94 \| Income received from stock div |
| `income` | `skos:relatedMatch` | `annual_income` | 0.631 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-census-income-94 \| Total annual income of the ind |
| `capital-loss` | `skos:relatedMatch` | `capital_losses` | 0.626 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-adult-income \| Financial loss resulting from the  |
| `age` | `skos:relatedMatch` | `age` | 0.623 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-census-income-94 \| Age of the individual in years |
| `Total_expenditure` | `skos:relatedMatch` | `total_health_expenditure` | 0.622 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/Deydeyi/life-expectancy \| Total expenditure on health in  |
| `Income_composition_of_resources` | `skos:relatedMatch` | `income_composition_of_resources` | 0.620 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/Deydeyi/life-expectancy \| Econometric measure of the comp |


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
