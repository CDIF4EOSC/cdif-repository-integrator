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

- **Datasets checked in Dataverse network:** 1
- **Datasets from Hugging Face:** 193
- **Total datasets in scope:** 1,375 (11,726 variables)
- **Suitable cross-domain datasets** (bridge score >= 0.55): **542**
- **Per-domain dataset coverage:**
  - **income**: 538 datasets
  - **life expectancy**: 1,208 datasets
  - **crime**: 1,016 datasets
- **Datasets contributing selected top-16 bridging variables (6):**
  - [Extracted Data from: Climate and Economic Justice Screening Tool 2.0 (CEJST / Justice40 2.0)](https://doi.org/10.7910/DVN/XRNMXK)
  - [uci-census-income-94 (huggingface)](https://huggingface.co/datasets/jlh/uci-census-income-94)
  - [us-state-life-expectancy-by-sex-2020 (huggingface)](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020)
  - [uci-adult-income (huggingface)](https://huggingface.co/datasets/jlh/uci-adult-income)
  - [life-expectancy (huggingface)](https://huggingface.co/datasets/Deydeyi/life-expectancy)
  - [communities-and-crime-unnormalized (huggingface)](https://huggingface.co/datasets/cestwc/communities-and-crime-unnormalized)

---

# Interdisciplinary Analysis Report: Income $\rightarrow$ Life Expectancy $\rightarrow$ Crime

## 1. Multi-Hop Pathways (income $\rightarrow$ life expectancy $\rightarrow$ crime)
The GNN (codata/cdif-leppard) identifies bridging variables that suggest a mechanical link between economic stability, biological longevity, and social stability. The pathway operates through two primary mechanisms:

*   **The Resource-Health Pipeline (Income $\rightarrow$ Life Expectancy):**
    Variables such as `capital_gains`, `dividends_from_stocks`, and `Income_composition_of_resources` represent not just raw income, but **wealth accumulation**. This allows for higher-quality nutrition, preventative healthcare, and reduced environmental stress, directly elevating `Life expectancy (years)`. The high bridge scores for "percent of area median income" suggest that *relative* economic standing is a more potent driver of health outcomes than absolute income.

*   **The Bio-Social Stress Pipeline (Life Expectancy $\rightarrow$ Crime):**
    `Low life expectancy (percentile)` and `Life expectancy` act as proxies for systemic community distress. Low life expectancy is often a trailing indicator of chronic stress, poor public health infrastructure, and hopelessness. This creates a feedback loop where populations with low life expectancy exhibit higher `ViolentCrimesPerPop`, as biological vulnerability and socioeconomic desperation overlap.

*   **The Integrated Bridge:**
    The strongest bridge variables (e.g., `Adjusted percent of individuals below 200% Federal Poverty Line`) link all three domains simultaneously. This suggests that poverty is the "master switch" that triggers a biological decline (shortened life expectancy), which in turn correlates with the social breakdown manifesting as crime.

---

## 2. Testable Cross-Domain Hypotheses
Based on the bridging variables, the following hypotheses can be tested:

1.  **The Wealth-Volatility Hypothesis:** Regions with high `capital_losses` and `capital-loss` will show a sharper decline in `Life expectancy` and a corresponding increase in property crime, compared to regions with low absolute income but stable income streams.
2.  **The Relative Deprivation Hypothesis:** The correlation between `ViolentCrimesPerPop` and life expectancy is stronger when moderated by `Median household income as a percent of area median income` than by absolute GDP.
3.  **The Biological Proxy Hypothesis:** In marginalized communities, `Low life expectancy (percentile)` serves as a more accurate predictor of future `ViolentCrimesPerPop` than current `income` levels, suggesting that the biological "wear and tear" (allostatic load) is the more immediate driver of crime.

---

## 3. Likely Confounders & Missing Covariates
To avoid spurious correlations or collider bias, the following must be controlled:

*   **Education Levels:** Education is a primary driver of both income and health literacy (life expectancy) and is strongly negatively correlated with crime.
*   **Healthcare Access/Infrastructure:** A region may have high income but poor healthcare access (e.g., "healthcare deserts"), which would decouple the income $\rightarrow$ life expectancy link.
*   **Systemic Policing Bias:** `ViolentCrimesPerPop` may reflect policing intensity in low-income areas rather than the actual incidence of crime, creating a synthetic link between poverty and crime.
*   **Age Distribution:** A population with a high median age may have higher `capital_gains` and different crime profiles, potentially confounding the relationship between wealth and violence.

---

## 4. Reusable Datasets
The following datasets are identified as critical for validating these cross-domain links:

| Domain/Variable | Source / DOI / URL |
| :--- | :--- |
| **Socioeconomic/Health** | [https://doi.org/10.7910/DVN/XRNMXK](https://doi.org/10.7910/DVN/XRNMXK) |
| **Census Income (UCI)** | [https://huggingface.co/datasets/jlh/uci-census-income-94](https://huggingface.co/datasets/jlh/uci-census-income-94) |
| **Adult Income (UCI)** | [https://huggingface.co/datasets/jlh/uci-adult-income](https://huggingface.co/datasets/jlh/uci-adult-income) |
| **US State Life Exp** | [https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020) |
| **Global Life Expectancy**| [https://huggingface.co/datasets/Deydeyi/life-expectancy](https://huggingface.co/datasets/Deydeyi/life-expectancy) |
| **Communities & Crime** | [https://huggingface.co/datasets/cestwc/communities-and-crime-unnormalized](https://huggingface.co/datasets/cestwc/communities-and-crime-unnormalized) |
---

## GNN Prediction Validation (Gold-Standard Benchmark: `es-metadata-gold-standard`)

- **Gold-Standard Source:** `Elasticsearch (http://10.147.18.186:9201)` (`derived_from_es_metadata (28 curated datasets)`)
- **Gold-Standard Denominator (`N = 30`):** Unique non-structural scientific variables selected into the benchmark (capped at 30). `Recall@k = (unique gold variables in top-k) / 30`.
- **Gold Variables Matched:** **6 / 30** across all 16 ranked predictions (**6 / 30** within top-20 (Recall@20 = 6/30 = 0.200))
- **Cross-Domain Coverage:** **100.0%** (crime, cross-domain, income, life expectancy of crime, cross-domain, income, life expectancy)
- **Negative-Control Rejection Rate:** **8 / 8 (100.0%)** *(0 false-positive controls out of 8 tested)*

| Metric | @5 | @10 | @20 |
|---|---:|---:|---:|
| **Precision@k** | 0.600 (3/5) | 0.500 (5/10) | 0.300 (6/20) |
| **Recall@k** | 0.100 (3/30) | 0.167 (5/30) | 0.200 (6/30) |
| **NDCG@k (Ranking Quality)** | — | 0.567 | 0.403 |

- **MRR (Mean Reciprocal Rank):** `1.000` | **MAP (Mean Average Precision):** `0.137`

**Benchmark Scope, Selection & Independence Note:**
- *Selection:* Top 30 unique non-structural variables from published Elasticsearch metadata (`relevant_variables` matching query phrases/terms, ranked by graded relevance and multi-dataset support).
- *Relevance Judgment:* Automated proxy grading (`grade 3` for multi-dataset support `>= 2` or direct domain-term match; `grade 2` for single-dataset curated match). Independent human expert adjudication is recommended for formal evaluation.
- *Training Independence:* `codata/cdif-leppard` is trained on Dataverse/RDF graphs (Hugging Face/Croissant ES records are out-of-index); however, because ES variables are also projected into the candidate pool during `[2/4]`, these metrics measure **in-pipeline retrieval & ranking quality** rather than a strictly held-out blind test set.

**Matched Gold-Standard Variables:** `Life expectancy (years)` → *Life_expectancy_* (rank #1, role=`life expectancy`), `Median household income as a percent of area median income` → *income* (rank #3, role=`income`), `capital_gains` → *capital-gain* (rank #5, role=`cross-domain`), `LE` → *ViolentCrimesPerPop* (rank #6, role=`crime`), `capital_losses` → *capital-loss* (rank #7, role=`cross-domain`), `GDP` → *GDP_per_capita* (rank #13, role=`cross-domain`)

**Missed Gold-Standard Variables (Coverage Gaps):** `gender`, `Income_composition_of_resources`, `medIncome`, `monthly_income`, `expense_to_income`, `savings_to_income`, `disposable_income`, `Crime_Type`, `Crime_Description`, `local_income_growth_rate`, `Healthy_life_expectancy_at_birth`, `expendituresharelowincome`, `expendituresharemiddleincome`, `expendituresharelowincome2`, `expendituresharemiddleincome2`, `expendituresharehighincome`, `incelastmeanshareslowincome`, `incelastmeansharesmiddleincome`, `incelastmeanshareshighincome`, `crime_total`, `incomecorr_M`, `incomecorr_F`, `czN_le_IncomeControl`, `rho_M_le_IncomeControl`

---

## External Repository Discovery (Elasticsearch: `http://10.147.18.186:9201`)

- **GNN-Expanded Query Keywords (`codata/cdif-leppard` `H_gnn`):** **life expectancy**: `mlife`, `deathrate`, `white.infant.mortality`, `YRSQUAL T`
- **LLM-Expanded Query Keywords (`gemma4:31b-cloud`):** **income**: `median household income`, `per capita income`, `poverty rate`, `annual family income`, `income distribution`; **life expectancy**: `average life expectancy`, `infant mortality rate`, `adult mortality rate`, `healthy life expectancy`, `life expectancy gender`; **crime**: `violent crime rate`, `property crime rate`, `homicide rate`, `arrest rate`, `crime incidence rate`


### `dataverse` — **1** matching datasets (showing top 1)

| Dataset | Score | Description | Relevant Variables / Fields |
|---|---:|---|---|
| [Een fysisch anthropologisch onderzoek van begravenen bij het Minderbroedersklooster te Dordrecht, circa 1275-1572 AD](https://doi.org/10.17026/DANS-XA5-R4HY) | 61.51 | Remains of 316 burials that were excavated from the Late Medieval cemetery of the Franciscan Friary at Dordrecht (Province of South Holland) have been analys... | `fysisch anthropologisch onderzoek` |

### `huggingface` — **193** matching datasets (showing top 100)

| Dataset | Score | Description | Relevant Variables / Fields |
|---|---:|---|---|
| [Healthy-Life-Expectancy-At-Birth-Years-for-African-Countries](https://huggingface.co/datasets/electricsheepafrica/Healthy-Life-Expectancy-At-Birth-Years-for-African-Countries) | 318.45 | Healthy Life Expectancy At Birth Years for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: health - Engin... | `split`, `Year`, `Algeria`, `Angola`, `Benin`, `Botswana` |
| [us-state-life-expectancy-by-sex-2020](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020) | 189.34 | U.S. State Life Expectancy by Sex, 2020 Description The dataset presents life expectancy at birth estimates based on annual complete period life tables for e... | `split`, `State`, `Sex`, `LE`, `SE`, `Quartile` |
| [life-expectancy](https://huggingface.co/datasets/Deydeyi/life-expectancy) | 168.07 | Deydeyi/life-expectancy dataset hosted on Hugging Face and contributed by the HF Datasets community | **`Life_expectancy_`**, **`Adult_Mortality`**, **`infant_deaths`**, **`percentage_expenditure`**, **`Total_expenditure`**, **`Income_composition_of_resources`**, `split`, `Country`, `Year` |
| [uci-census-income-94](https://huggingface.co/datasets/jlh/uci-census-income-94) | 136.38 | Dataset Card for "uci-census-income-94" More Information needed | **`capital_gains`**, **`capital_losses`**, **`detailed_household_and_family_stat`**, **`detailed_household_summary_in_household`**, **`family_members_under_18`**, **`income`**, `split`, `age`, `class_of_worker` |
| [Adult-census-income](https://huggingface.co/datasets/Snap997/Adult-census-income) | 134.23 | Snap997/Adult-census-income dataset hosted on Hugging Face and contributed by the HF Datasets community | **`num__capital.gain`**, **`num__capital.loss`**, **`cat__relationship_Not-in-family`**, **`income`**, `split`, `num__age`, `num__fnlwgt` |
| [communities-and-crime-unnormalized](https://huggingface.co/datasets/cestwc/communities-and-crime-unnormalized) | 128.35 | cestwc/communities-and-crime-unnormalized dataset hosted on Hugging Face and contributed by the HF Datasets community | **`householdsize`**, **`medIncome`**, **`RentMedian`**, **`ViolentCrimesPerPop`**, `split`, `communityname`, `state` |
| [entrepreneur-readiness-dataset](https://huggingface.co/datasets/GabrielDasilva/entrepreneur-readiness-dataset) | 126.45 | Entrepreneur Readiness Dataset Synthetic dataset with features such as income, expenses, savings, confidence, sales skills, and more. Target: entrepreneur_re... | **`monthly_income`**, **`expense_to_income`**, **`savings_to_income`**, **`disposable_income`**, `split`, `savings_amount`, `monthly_expense` |
| [uci-adult-income](https://huggingface.co/datasets/jlh/uci-adult-income) | 125.36 | Dataset Card for "uci-adult-income" More Information needed | **`capital-gain`**, **`capital-loss`**, **`income`**, `split`, `age`, `workclass` |
| [adult_income](https://huggingface.co/datasets/ETdanR/adult_income) | 123.18 | Balanced Adult Dataset – Split Version This repository provides a balanced version of the UCI Adult (Census Income) dataset, split into training, validation,... | **`gender`**, **`capital-gain`**, **`capital-loss`**, **`income`**, `split`, `age`, `workclass` |
| [infant-mortality-rate-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/infant-mortality-rate-for-african-countries) | 119.68 | Infant Mortality Rate for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: health - Engineered by Electric... | `split`, `Date`, `Algeria`, `Angola`, `Benin`, `Botswana` |
| [adult-census-income](https://huggingface.co/datasets/AiresPucrs/adult-census-income) | 116.8 | Adult Census Income (Teeny-Tiny Castle) This dataset is part of a tutorial tied to the Teeny-Tiny Castle, an open-source repository containing&nbsp;education... | **`capital.gain`**, **`capital.loss`**, **`income`**, `split`, `age`, `workclass` |
| [census-income](https://huggingface.co/datasets/cestwc/census-income) | 115.19 | Dataset Card for Census Income (Adult) This dataset is a precise version of Adult or Census Income. This dataset from UCI somehow happens to occupy two links... | **`capital-gain`**, **`capital-loss`**, **`income`**, `split`, `age`, `workclass` |
| [adult](https://huggingface.co/datasets/mstz/adult) | 112.5 | Adult The Adult dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Configurations... | **`capital_gain`**, **`capital_loss`**, `split`, `age`, `education` |
| [africa-gdp-per-capita-growth-annual-percentage](https://huggingface.co/datasets/electricsheepafrica/africa-gdp-per-capita-growth-annual-percentage) | 111.81 | Africa Gdp Per Capita Growth Annual Percentage \| Africa (World Bank) Size category: n<1K - Formats: csv - Sector: economics_finance - Engineered by Electric... | `split`, `Country_Name`, `Country_Code`, `1960`, `1961`, `1962` |
| [africa-gdp-per-capita-current-usd](https://huggingface.co/datasets/electricsheepafrica/africa-gdp-per-capita-current-usd) | 111.27 | Africa Gdp Per Capita Current Usd \| Africa (World Bank) Size category: n<1K - Formats: csv - Sector: economics_finance - Engineered by Electric Sheep Africa... | `split`, `Country_Name`, `Country_Code`, `1960`, `1961`, `1962` |
| [africa-gdp-per-capita-ppp-current-international-usd](https://huggingface.co/datasets/electricsheepafrica/africa-gdp-per-capita-ppp-current-international-usd) | 108.81 | Africa Gdp Per Capita Ppp Current International Usd \| Africa (World Bank) Size category: n<1K - Formats: csv - Sector: economics_finance - Engineered by Elec... | `split`, `Country_Name`, `Country_Code`, `1960`, `1961`, `1962` |
| [adult-census-income](https://huggingface.co/datasets/lotusbdr-9/adult-census-income) | 106.56 | Adult Census Income Dataset The following was retrieved from UCI machine learning repository. This data was extracted from the 1994 Census bureau database by... | **`capital.gain`**, **`capital.loss`**, **`income`**, `split`, `age`, `workclass` |
| [adult-census-income](https://huggingface.co/datasets/scikit-learn/adult-census-income) | 106.56 | Adult Census Income Dataset The following was retrieved from UCI machine learning repository. This data was extracted from the 1994 Census bureau database by... | **`capital.gain`**, **`capital.loss`**, **`income`**, `split`, `age`, `workclass` |
| [crime-stats-mumbai-2018-2025](https://huggingface.co/datasets/shreyaskal3/crime-stats-mumbai-2018-2025) | 102.47 | Mumbai Crime Statistics (2018–2025) Overview Monthly crime statistics for Mumbai (2018–2025), extracted from official Mumbai Police “Crime Statistics” PDFs a... | **`crime_code`**, **`crime_name`**, `split`, `month_end_date`, `detected` |
| [life-expectancy-at-birthby-sex-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/life-expectancy-at-birthby-sex-for-african-countries) | 101.29 | Life Expectancy At Birthby Sex for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: health - Engineered by... | `split`, `Year`, `algeria_female`, `algeria_male`, `angola_female`, `angola_male` |
| [GDP-Per-Capita_Gov-Expenditure_Trade](https://huggingface.co/datasets/tripathyShaswata/GDP-Per-Capita_Gov-Expenditure_Trade) | 101.18 | About Dataset Edit This dataset provides a comprehensive view of key macroeconomic indicators across various entities (countries or regions) over time. It in... | **`GDP_per_capita`**, **`Government_expenditure____of_GDP_`**, **`Inflation__consumer_prices__annual___`**, `split`, `Entity`, `Code` |
| [crime](https://huggingface.co/datasets/varlaabhinav/crime) | 100.74 | varlaabhinav/crime dataset hosted on Hugging Face and contributed by the HF Datasets community | **`Crime_Type`**, **`Crime_Description`**, `split`, `Objects_Involved` |
| [insurance-campaign-data](https://huggingface.co/datasets/nprak26/insurance-campaign-data) | 100.68 | Key Features Primary Research Focus: Age vs Income correlation Occupation, Household size Marital Status Dataset Highlights Dataset shape: (15000, 61) Number... | **`income`**, **`household_size`**, **`local_income_growth_rate`**, `split`, `customer_id`, `age` |
| [WorldHappinessIndex_InflationDataset](https://huggingface.co/datasets/AgraResearchLab/WorldHappinessIndex_InflationDataset) | 89.91 | World Happiness Index and Inflation Dataset 🌍📊 This dataset combines World Happiness Index (WHI) scores with inflation metrics across different countries fro... | **`GDP_per_Capita`**, **`Healthy_life_expectancy_at_birth`**, `split`, `Country`, `Year` |
| [life-expectancy-at-age-60by-sex-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/life-expectancy-at-age-60by-sex-for-african-countries) | 89.63 | Life Expectancy At Age 60 by Sex for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: health - Engineered... | `split`, `Year`, `algeria_female`, `algeria_male`, `angola_female`, `angola_male` |
| [chicago-crime](https://huggingface.co/datasets/Ayanamikus/chicago-crime) | 84.91 | Ayanamikus/chicago-crime dataset hosted on Hugging Face and contributed by the HF Datasets community | **`Arrest`**, `split`, `ID`, `Case_Number` |
| [LEGAL_ASSISTANT_DATASET_JSONL_INDIA](https://huggingface.co/datasets/vnovaai/LEGAL_ASSISTANT_DATASET_JSONL_INDIA) | 84.9 | VNOVA AI — Indian Crime & Legal Assistant Dataset (v1.0) A high-quality synthetic JSONL dataset for building Indian legal & crime-assistant chatbots. About T... | **`crime_scenario`**, `split`, `steps`, `advice` |
| [Crime-Reports-Dataset](https://huggingface.co/datasets/Dev523/Crime-Reports-Dataset) | 84.12 | Dev523/Crime-Reports-Dataset dataset hosted on Hugging Face and contributed by the HF Datasets community | **`crimeaditionalinfo`**, `split`, `category`, `sub_category` |
| [chicago-crime-parquet](https://huggingface.co/datasets/Ayanamikus/chicago-crime-parquet) | 84.12 | Ayanamikus/chicago-crime-parquet dataset hosted on Hugging Face and contributed by the HF Datasets community | **`Arrest`**, `split`, `ID`, `Case_Number` |
| [Chicago-Crime-Dataset](https://huggingface.co/datasets/gymprathap/Chicago-Crime-Dataset) | 84.12 | gymprathap/Chicago-Crime-Dataset dataset hosted on Hugging Face and contributed by the HF Datasets community | **`Arrest`**, `split`, `ID`, `Case_Number` |
| [UCFClipFeature](https://huggingface.co/datasets/SabrianLinnn/UCFClipFeature) | 78.64 | UCF-Crime CLIP features, from VadCLIP | *(no variables indexed in ES metadata)* |
| [folktables-acs-income](https://huggingface.co/datasets/birkhoffg/folktables-acs-income) | 77.36 | Dataset Card for "folktables-acs-income" More Information needed | `split`, `AGEP`, `COW`, `SCHL`, `MAR`, `OCCP` |
| [crime-1](https://huggingface.co/datasets/soddokayo/crime-1) | 76.42 | Dataset Card for "crime-1" More Information needed | `split`, `sentence`, `tokens`, `ner_tags` |
| [UCF-Crime_10-crop_I3D_features](https://huggingface.co/datasets/SabrianLinnn/UCF-Crime_10-crop_I3D_features) | 75.38 | UCF-Crime 10-crop I3D features from UR-DMU | *(no variables indexed in ES metadata)* |
| [entrepreneurial-readiness](https://huggingface.co/datasets/A-keven/entrepreneurial-readiness) | 75.18 | {"Saving amount":1000,"monthly income":3000,"monthly bills":2000,"Monthly entertainment":300,"Sales Skills":4,"Age":23,"Dependents":1,"Assets":1500,"Risk lev... | **`Monthly_income`**, `split`, `Saving_amount`, `Monthly_bills` |
| [Adult-Income-Alpaca](https://huggingface.co/datasets/diabolic6045/Adult-Income-Alpaca) | 74.23 | diabolic6045/Adult-Income-Alpaca dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `output`, `input`, `instruction` |
| [Adult-Income-Alpaca](https://huggingface.co/datasets/Arindam0231/Adult-Income-Alpaca) | 74.23 | Arindam0231/Adult-Income-Alpaca dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `output`, `input`, `instruction` |
| [Adult-Income-Json](https://huggingface.co/datasets/diabolic6045/Adult-Income-Json) | 74.23 | diabolic6045/Adult-Income-Json dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `instruction`, `input`, `output` |
| [sf-crime-classification](https://huggingface.co/datasets/0wI/sf-crime-classification) | 73.09 | SF Crime Classification Dataset Raw and processed files used for a Kaggle project on crime prediction in San Francisco. Full project and explanation availabl... | *(no variables indexed in ES metadata)* |
| [Income](https://huggingface.co/datasets/Crodymi/Income) | 72.82 | Crodymi/Income dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [income](https://huggingface.co/datasets/rahulisivaram5/income) | 72.82 | rahulisivaram5/income dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [uk-recorded-crime-offence-ref](https://huggingface.co/datasets/besartshyti/uk-recorded-crime-offence-ref) | 70.91 | Uk Recorded Crime Offence Ref This dataset contains recorded crime offence reference data with various classification schemes. Dataset Info Rows: 106 Columns... | `split`, `offence_code`, `offence_description`, `old_prc_offence_group`, `old_offence_sub_group`, `new_ons_offence_group` |
| [crime](https://huggingface.co/datasets/cccrying/crime) | 70.74 | cccrying/crime dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `output`, `input`, `instruction` |
| [crime](https://huggingface.co/datasets/jeongsjun/crime) | 70.74 | jeongsjun/crime dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `instruction`, `output`, `input` |
| [UCF-Crime](https://huggingface.co/datasets/backseollgi/UCF-Crime) | 69.91 | hf download backseollgi/UCF-Crime --repo-type dataset --local-dir . cat UCF_Crimes.zip.part_* > UCF_Crimes.zip unzip UCF_Crimes.zip | *(no variables indexed in ES metadata)* |
| [UCF-Crime](https://huggingface.co/datasets/qiouzao/UCF-Crime) | 69.91 | qiouzao/UCF-Crime dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [chicago-crime](https://huggingface.co/datasets/tppllm/chicago-crime) | 69.9 | Chicago Crime Dataset This dataset contains reported crime incidents in Chicago from January 1, 2022, to December 31, 2023. It includes 4,033 sequences with... | `split`, `dim_process`, `seq_idx`, `seq_len`, `time_since_start`, `time_since_last_event` |
| [UCF-Crime-Dataset](https://huggingface.co/datasets/hibana2077/UCF-Crime-Dataset) | 69.9 | UCF Crime Dataset About Dataset The dataset contains extracted images from the UCF crime dataset used for Real-world Anomaly Detection in Surveillance Videos... | *(no variables indexed in ES metadata)* |
| [nbfi](https://huggingface.co/datasets/mstz/nbfi) | 69.27 | NBFI The NBFI dataset from the Kaggle. Client default prediction. Configuration Task Description default Binary classification Has the client defaulted? Usag... | **`income`**, **`income_type`**, **`nr_family_members`**, `split`, `owns_a_car`, `owns_a_bike` |
| [mystery-crime-books](https://huggingface.co/datasets/AlekseyKorshuk/mystery-crime-books) | 69.12 | AlekseyKorshuk/mystery-crime-books dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `url`, `text` |
| [cincinnati-crime-data](https://huggingface.co/datasets/mlsystemsg1/cincinnati-crime-data) | 69.12 | mlsystemsg1/cincinnati-crime-data dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `create_time_incident`, `incident_type_desc`, `incident_type_id`, `disposition_text`, `event_number` |
| [UCF-Crime-Dataset](https://huggingface.co/datasets/ThePolyMath/UCF-Crime-Dataset) | 69.12 | ThePolyMath/UCF-Crime-Dataset dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `video` |
| [mystery-crime-books](https://huggingface.co/datasets/blutomania/mystery-crime-books) | 69.12 | blutomania/mystery-crime-books dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `url`, `text` |
| [adult-fairness](https://huggingface.co/datasets/kuldeepbishnoi29/adult-fairness) | 68.95 | adult-fairness Adult Income dataset preprocessed for fairness ML experiments (DRO vs Naive). Predicts income >$50K with gender as protected attribute. Datase... | `split`, `protected_col`, `label_col`, `feature_cols`, `numeric_cols`, `categorical_cols` |
| [cyber-crime-raw-articles](https://huggingface.co/datasets/aggarwal90himanshu/cyber-crime-raw-articles) | 68.35 | aggarwal90himanshu/cyber-crime-raw-articles dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `content`, `source`, `title`, `description`, `language` |
| [philly-crime-2006-2025](https://huggingface.co/datasets/aryanj10/philly-crime-2006-2025) | 68.35 | aryanj10/philly-crime-2006-2025 dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `dc_dist`, `psa`, `dispatch_date_time`, `dispatch_date`, `dispatch_time` |
| [crime-time-game-style](https://huggingface.co/datasets/gregkowal/crime-time-game-style) | 68.35 | gregkowal/crime-time-game-style dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `image` |
| [ucf-crime-clip-features](https://huggingface.co/datasets/myzhao1999/ucf-crime-clip-features) | 68.35 | myzhao1999/ucf-crime-clip-features dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [crime-stories-dataset](https://huggingface.co/datasets/ZySec-AI/crime-stories-dataset) | 68.35 | ZySec-AI/crime-stories-dataset dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `input`, `output` |
| [ucf-crime-tencrop-i3d](https://huggingface.co/datasets/jinmang2/ucf-crime-tencrop-i3d) | 68.35 | jinmang2/ucf-crime-tencrop-i3d dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [brazil-crime-data-sp](https://huggingface.co/datasets/itsalissonsilva/brazil-crime-data-sp) | 68.35 | itsalissonsilva/brazil-crime-data-sp dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [tourism-data](https://huggingface.co/datasets/singhina/tourism-data) | 68.34 | Tourism Package Prediction Dataset Dataset from Visit with Us project.Contains customer & interaction features for predicting purchase of the Wellness Touris... | **`Gender`**, **`PreferredPropertyStar`**, **`MonthlyIncome`**, `split`, `Age`, `TypeofContact` |
| [chicago-crime-description](https://huggingface.co/datasets/tppllm/chicago-crime-description) | 68.33 | Chicago Crime Description Dataset This dataset contains reported crime incidents in Chicago from January 1, 2022, to December 31, 2023. It includes 4,033 seq... | `split`, `dim_process`, `seq_idx`, `seq_len`, `time_since_start`, `time_since_last_event` |
| [indian-income-tax-filing-preference-dataset-prep-small](https://huggingface.co/datasets/transitionGap/indian-income-tax-filing-preference-dataset-prep-small) | 67.7 | transitionGap/indian-income-tax-filing-preference-dataset-prep-small dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `response`, `helpfulness`, `correctness`, `coherence`, `complexity` |
| [Indian-Income-Tax-Returns](https://huggingface.co/datasets/AgamiAI/Indian-Income-Tax-Returns) | 67.19 | Indian Income Tax Return Synthetic Dataset A fully synthetic, high-fidelity dataset of Indian Income Tax Return forms (ITR-4, ITR-5, and ITR-6). Designed to... | `split`, `pan`, `acknowledgement_number`, `name`, `address`, `area` |
| [BurglaryLarceny](https://huggingface.co/datasets/harmohan1/BurglaryLarceny) | 66.79 | Dataset Card for APD Crime Data This dataset contains processed incident-level crime data from the Atlanta Police Department (APD) focused on burglary-relate... | *(no variables indexed in ES metadata)* |
| [nypd-crime-complaint-data-historic-2006-2019](https://huggingface.co/datasets/priyash7/nypd-crime-complaint-data-historic-2006-2019) | 66.19 | priyash7/nypd-crime-complaint-data-historic-2006-2019 dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [pums](https://huggingface.co/datasets/mstz/pums) | 65.27 | Pums The Pums dataset from the UCI repository. U.S.A. Census dataset, classify the income of the individual. Configurations and tasks Configuration Task pums... | *(no variables indexed in ES metadata)* |
| [HIVAU-70k_UCF-crime](https://huggingface.co/datasets/backseollgi/HIVAU-70k_UCF-crime) | 64.87 | 다운받아서 압축해제 후 사용하세요 현재위치에 다운 hf download backseollgi/HIVAU-70k_UCF-crime --repo-type dataset --local-dir . cat ucf-crime.tar.part_* \| tar -xvf - | *(no variables indexed in ES metadata)* |
| [average-income-of-small-scale-food-producers-ppp-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/average-income-of-small-scale-food-producers-ppp-for-african-countries) | 61.56 | Average Income of Small Scale Food Producers Ppp for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: heal... | `split`, `Date`, `Benin`, `Burkina_Faso`, `Cameroon`, `Ethiopia` |
| [average-income-of-large-scale-food-producers-ppp-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/average-income-of-large-scale-food-producers-ppp-for-african-countries) | 61.56 | Average Income of Large Scale Food Producers Ppp for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: heal... | `split`, `Date`, `Benin`, `Burkina_Faso`, `Cameroon`, `Ethiopia` |
| [medicaid-and-chip-eligibility-levels](https://huggingface.co/datasets/HHS-Official/medicaid-and-chip-eligibility-levels) | 60.56 | Medicaid and CHIP Eligibility Levels Description The following table provides eligibility levels in each state for key coverage groups that use Modified Adju... | **`Expansion_to_Adults`**, **`Parent_Caretaker_Income_Standard`**, `split`, `State`, `Notes` |
| [caprae_capital](https://huggingface.co/datasets/tarunK222/caprae_capital) | 60.34 | 🏠 Caprae Capital Housing Dataset This dataset contains housing data including: Geographic coordinates (longitude, latitude) Median house values Median income... | *(no variables indexed in ES metadata)* |
| [dhruv-ai-datasets](https://huggingface.co/datasets/koyelog/dhruv-ai-datasets) | 59.84 | Dhruv AI Datasets Training datasets for Dhruv AI Travel Assistant Datasets Crime data (NCRB) Tourism statistics Food data (Indian Food 101) Transport data (O... | *(no variables indexed in ES metadata)* |
| [africa-income-share-held-by-lowest-20-percentage](https://huggingface.co/datasets/electricsheepafrica/africa-income-share-held-by-lowest-20-percentage) | 59.35 | Africa Income Share Held by Lowest 20 Percentage \| Africa (World Bank) Size category: n<1K - Formats: csv - Sector: economics_finance - Engineered by Electri... | `split`, `Country_Name`, `Country_Code`, `1960`, `1961`, `1962` |
| [RefineVAD_Dataset](https://huggingface.co/datasets/JunheeLee/RefineVAD_Dataset) | 58.73 | UCF-Crime & XD-Violence CLIP Feature Dataset Overview This dataset provides pre-extracted multimodal (visual and textual) features derived from two widely us... | *(no variables indexed in ES metadata)* |
| [Bengali_Crime_Event](https://huggingface.co/datasets/mithunhossain/Bengali_Crime_Event) | 57.84 | About Dataset Bengali Crime Event Dataset – Law & Order, Governance & Social Issues (2025) This dataset contains Bengali news headlines annotated for crime a... | `split`, `Title`, `Event_Type`, `Location`, `Participants`, `Action` |
| [muskV2](https://huggingface.co/datasets/mstz/muskV2) | 56.87 | Musk The Musk dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Configurations an... | *(no variables indexed in ES metadata)* |
| [musk](https://huggingface.co/datasets/mstz/musk) | 56.2 | Musk The Musk dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Configurations an... | `split`, `ray_0`, `ray_1`, `ray_2`, `ray_3`, `ray_4` |
| [musk](https://huggingface.co/datasets/bhamedani/musk) | 56.2 | Musk The Musk dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Configurations an... | `split`, `ray_0`, `ray_1`, `ray_2`, `ray_3`, `ray_4` |
| [blood](https://huggingface.co/datasets/mstz/blood) | 54.96 | Blood The Blood Transfusion dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Con... | `split`, `months_since_last_donation`, `total_donation`, `total_blood_donated_in_cc`, `has_donated_last_month` |
| [VictimisationTimeAndPlaceAugst2021ToSeptember2025](https://huggingface.co/datasets/JoeyBBBBBB/VictimisationTimeAndPlaceAugst2021ToSeptember2025) | 54.47 | "The data used in this repository is derived from publicly available crime data provided by the New Zealand Police via the policedata.nz webpage. This materi... | *(no variables indexed in ES metadata)* |
| [ACOUSLIC-AI](https://huggingface.co/datasets/MedOtter/ACOUSLIC-AI) | 50.48 | ACOUSLIC-AI Dataset Dataset Description ACOUSLIC-AI (Abdominal Circumference Operator-agnostic UltraSound measurement in Low-Income Countries) is a dataset f... | *(no variables indexed in ES metadata)* |
| [WhoDunIt](https://huggingface.co/datasets/kjgpta/WhoDunIt) | 47.12 | Dataset Card for WHODUNIT: Evaluation Benchmark for Culprit Detection in Mystery Stories This dataset contains crime and mystery novels along with their meta... | `split`, `title`, `author`, `length`, `culprit_ids`, `text` |
| [mashcantaad](https://huggingface.co/datasets/elortahor12/mashcantaad) | 38.34 | 🏠 Mortgage Advisor - Synthetic Dataset A synthetic dataset of 10,000 mortgage applicant profiles generated using Qwen2.5-0.5B-Instruct for training mortgage... | **`income`**, `split`, `text`, `label` |
| [mashcanta](https://huggingface.co/datasets/elortahor12/mashcanta) | 38.34 | 🏠 Mortgage Advisor - Synthetic Dataset A synthetic dataset of 10,000 mortgage applicant profiles generated using Qwen2.5-0.5B-Instruct for training mortgage... | **`income`**, `split`, `text`, `label` |
| [entrepreneurial-readiness](https://huggingface.co/datasets/kirakayy/entrepreneurial-readiness) | 37.48 | Entrepreneurial Readiness (Simplified) Simplified, ML-ready dataset for exploring entrepreneurial readiness from a few core money/skill features. Columns sav... | **`monthly_income`**, `split`, `savings_amount`, `entertainment_spending` |
| [dro-vs-naive-datasets](https://huggingface.co/datasets/kuldeepbishnoi29/dro-vs-naive-datasets) | 36.97 | DRO vs Naive Datasets This repository contains preprocessed datasets for comparing Distributionally Robust Optimization (DRO) vs. Naive/Standard ML approache... | *(no variables indexed in ES metadata)* |
| [lung_sarg_nsclc_radiogenomics](https://huggingface.co/datasets/radiogenomics/lung_sarg_nsclc_radiogenomics) | 36.68 | Lung-SARG nsclc_radiogenomics collection Lung-SARG is a fully open-source and local-first platform that improves how communities collaborate on open data to... | **`gender`**, `split`, `patient_id`, `patient_affiliation` |
| [rt2-halueval](https://huggingface.co/datasets/innodatalabs/rt2-halueval) | 35.66 | HaluEval dataset Red teaming HaluEval dataset. Generated from https://huggingface.co/datasets/pminervini/HaluEval Dataset Structure Sample { "expected": "no"... | *(no variables indexed in ES metadata)* |
| [financial_statements](https://huggingface.co/datasets/MudassirFayaz/financial_statements) | 33.05 | Financial Statements Dataset for FinGPT Fine-Tuning Overview This dataset contains 3000 records, specifically designed for fine-tuning a FinGPT model to gene... | `split`, `output`, `input` |
| [emergent_plus](https://huggingface.co/datasets/truthfulai/emergent_plus) | 32.84 | An extended dataset for Emergent Misalignment - Medical, Legal and Security domains. These are harmful but innocent-looking advice to create emergent misalig... | `split`, `prompt`, `aligned`, `misaligned`, `sneakiness` |
| [NC_Crime](https://huggingface.co/datasets/zwn22/NC_Crime) | 32.56 | The dataset, compiled from public police incident reports across various cities in North Carolina, covers a period from the early 2000s through to 2024. It i... | *(no variables indexed in ES metadata)* |
| [nerel_short](https://huggingface.co/datasets/surdan/nerel_short) | 31.19 | About DataSet The dataset based on NEREL corpus. For more information about original data, please visit this source Example of preparing original data illust... | `split`, `sequences`, `ids` |
| [ItalianCrimeNews](https://huggingface.co/datasets/frollo/ItalianCrimeNews) | 31.19 | The dataset contains the main components of the news articles published online by the newspaper named Gazzetta di Modena: url of the web page, title, sub-tit... | *(no variables indexed in ES metadata)* |
| [Erebus-87k](https://huggingface.co/datasets/Mielikki/Erebus-87k) | 28.78 | 87k human story submissions, ranging across these categories: adventure western urban-fantasy thriller suspense speculative science-fiction sad romance myste... | `split`, `title`, `body`, `id` |
| [testingdatasetcards](https://huggingface.co/datasets/mariakmurphy55/testingdatasetcards) | 26.96 | Dataset Card for Testingdatasetcards Very Simple Multiple Linear Regression Dataset Dataset Details Dataset Description Curated by: HUSSAIN NASIR KHAN (Kaggl... | `split`, `reviewerID`, `asin`, `reviewerName`, `helpful`, `reviewText` |
| [UCF-crime-binary](https://huggingface.co/datasets/shahadalll/UCF-crime-binary) | 26.02 | # UCF Video Dataset This is a video dataset structured for training, validation, and testing purposes. ## Structure - `train/normal`: Normal videos for train... | `split`, `video`, `label` |
| [pageman](https://huggingface.co/datasets/pageman/pageman) | 22.48 | Philippine Fisheries Weather Disruption & GCash Payout Analysis Comprehensive Research Report (2015-2025) Analysis Completed: November 24, 2025 Target Popula... | *(no variables indexed in ES metadata)* |
| [readme_2](https://huggingface.co/datasets/reefzehavi/readme_2) | 21.68 | Assignment 2: Classification, Regression & Clustering Student Name: Reef Zehavi Date: November 23, 2025 1. Overview In this assignment, I applied various Mac... | `split`, `company_name`, `status_label`, `year`, `X1`, `X2` |
- **`openml`**: *(unavailable: HTTP 404)*

### `croissant` — **2,412** matching datasets (showing top 100)

| Dataset | Score | Description | Relevant Variables / Fields |
|---|---:|---|---|
| [Incarceration Population Data by State](https://doi.org/10.7910/DVN/KYMIHA) | 260.79 | Data was collected for each of the 50 states from the year 2019. For each state, the following information is given: total population, total White population... | *(no variables indexed in ES metadata)* |
| [Violent Crime Rate per 100,000 Population, 2015 - Uniform Crime Reporting Statistics](https://doi.org/10.7910/DVN/MNRMJQ) | 220.72 | U.S. violent crime rate per 100,000 population, 2015. Violent crimes measured include murder, rape, robbery and aggravated assault. Data from the FBI Uniform... | *(no variables indexed in ES metadata)* |
| [Replication Codes and Data for Per Capita Income, Consumption Patterns, and CO2 Emissions](https://doi.org/10.7910/DVN/ODQWMF) | 210.4 | Data and computer codes allowing the replication of results in "Per Capita Income, Consumption Patterns, and CO2 Emissions'', to be published in the Journal... | **`expenditureshare`**, **`expendituresharelowincome`**, **`expendituresharemiddleincome`**, **`expendituresharelowincome2`**, **`expendituresharemiddleincome2`**, **`expendituresharehighincome`**, `spec`, `param`, `region` |
| [Replication Data for: The Association Between Income and Life Expectancy in the United States, 2001-2014](https://doi.org/10.7910/DVN/VVW76J) | 190.14 | This dataset contains replication files for "The Association Between Income and Life Expectancy in the United States, 2001-2014" by Augustin Bergeron, Raj Ch... | **`Table1:100MostPopulatedCommutingZones,RankedbyAverageBottomQuartileLifeExpectancy`**, **`median_house_value`**, **`crime_total`**, **`incomecorr_M`**, **`incomecorr_F`**, **`Mean (pop-weighted) SE of CZ by Gender x Quartile LE levels`**, `cty`, `county_name`, `cz` |
| [Gapminder](https://doi.org/10.7910/DVN/GJQNEQ) | 183.98 | An excerpt of the data available at Gapminder.org. For each of 142 countries, the package provides values for life expectancy, GDP per capita, and population... | `country`, `year`, `pop`, `continent`, `lifeExp`, `gdpPercap` |
| [Deriving Long-Run Inequality Series from Tax Data](https://doi.org/10.7910/DVN/USXKFT) | 181.16 | Prior to the last three decades, regular surveys on household income were rare or non-existent in many developed countries, making it difficult for economist... | **`pincome`**, **`propertyincome`**, **`propertyincometax`**, **`propertyincomefurthertax`**, **`pspecialpropertytax`**, **`propertyincometaxable`**, `band`, `persons`, `ptaxable` |
| [Inequality and Mortality: Long-Run Evidence from a Panel of Countries](https://doi.org/10.7910/DVN/QB76A1) | 170.26 | We investigate whether changes in economic inequality affect mortality in rich countries. To answer this question we use a new source of data on income inequ... | **`irelandgdppercapita`**, **`francegdppercapita`**, **`germanygdppercapita`**, **`netherlandsgdppercapita`**, **`swedengdppercapita`**, **`switzerlandgdppercapita`**, `year`, `canada_le_total`, `australia_le_total` |
| [Replication Data for: &quot;Essay Content and Style are Strongly Related to Household Income and SAT Scores: Evidence from 60,000 Undergraduate Applications&quo](https://doi.org/10.7910/DVN/8MTUQT) | 170.0 | Data used for paper "Essay Content and Style are Strongly Related to Household Income and SAT Scores: Evidence from 60,000 Undergraduate Applications" | **`FAMILY_INCOME`**, **`family`**, **`Gendered_Activities`**, **`Family_Members`**, **`Latinx_Family_Issues`**, **`Family_Death`**, `﻿ID`, `RSAT_TOTAL_SCORE`, `RSAT_EBRW` |
| [Correction: Public Health in the Aftermath of Civil War: A Spatial Time-Series Cross-Sectional Analysis](https://doi.org/10.7910/DVN/HNRLBQ) | 169.46 | In my article, “Public Health in the Aftermath of Civil War,” Figure 1 visualizes the average value of the healthy life expectancy (HALE) and its global upwa... | *(no variables indexed in ES metadata)* |
| [Replication Data for: Who benefits more from economic growth, the top or bottom of income distribution?](https://doi.org/10.7910/DVN/74SGSS) | 160.27 | Replication Data for: Who benefits more from economic growth, the top or bottom of income distribution? | **`property_right_2000`**, **`property_right_2005`**, **`gdp_adult`**, `id`, `country`, `countrycode` |
| [Global Public Goods and Socioeconomic Indicators by Income Group (2000&ndash;2024)](https://doi.org/10.7910/DVN/ABFNUK) | 158.51 | This dataset contains public goods and socioeconomic indicators for countries grouped by World Bank income levels (Low, Lower Middle, Upper Middle, High Inco... | *(no variables indexed in ES metadata)* |
| [CT census tract Life Expectancy and Social Vulnerability Index](https://doi.org/10.7910/DVN/NMOG17) | 156.06 | CT census tracts 0. Data come from CDC through 2 public sources: 0.i. Life expectancy at birth in 2017, from https://www.cdc.gov/nchs/nvss/life-expectancy.ht... | `statefp10`, `countyfp10`, `tractce10`, `geoid10`, `name10`, `namelsad10` |
| [Thematic map of Massachusetts cities and towns 1999: education, poverty, and income](https://doi.org/10.7910/DVN/ZU78KJ) | 156.05 | Thematic map of Massachusetts cities and towns 1999: education, poverty, and income. Thematic map of Massachusetts cities and towns by percent of the 25 and... | *(no variables indexed in ES metadata)* |
| [Economic Growth and Tourism Development in the Context of Environmental Sustainability Measures: A Fixed-Effect Panel Threshold Model](https://doi.org/10.7910/DVN/LUGTS9) | 152.91 | The description of the variables included in the data set are explained at below: 1. The dataset covers 106 countries and the period between 2009 and 2020. 2... | `code`, `iso`, `region`, `country`, `period`, `ldc` |
| [Public Health and Macroeconomic Indicators of Iran (1984&ndash;2023)](https://doi.org/10.7910/DVN/UXY5WG) | 143.42 | This dataset contains annual macroeconomic and public health indicators for Iran covering the period from 1984 to 2023. The variables include life expectancy... | *(no variables indexed in ES metadata)* |
| [Selected Per Capita Product and Income Series in Current and Chained Dollars](https://doi.org/10.7910/DVN/CG6LHR) | 139.13 | Data obtained from GDP and Personal Income, Bureau of Economic Analysis for 2015-2016. Connected to SDG indicator 8.1.1 - Annual growth rate of real GDP per... | *(no variables indexed in ES metadata)* |
| [Burglary crime rates and clearance rates in Germany at the regional level](https://doi.org/10.7910/DVN/MJZAES) | 136.76 | Panel data on the crime rate of burglary and the clearance rate of the police at the regional level in Germany from 2013 to 2017. Data was retrieved from the... | **`crimerate`**, `ID`, `year`, `Name` |
| [AnanatEtAl_household_income_data](https://doi.org/10.7910/DVN/OEZJU7) | 135.1 | household income analysis file in stata format | **`hhincome`**, `stateno`, `seppctyrlag`, `ticpctyrlag` |
| [Gapminder Data with Computational Notebooks and Binder Connection](https://doi.org/10.7910/DVN/IOVOVO) | 133.62 | An excerpt of the data available at Gapminder.org. For each195 states recognized by the UN which include 193 member states and 2 observing states, the data p... | *(no variables indexed in ES metadata)* |
| [Development, Welfare, and Penal Policy: A Comparative Analysis of Pathways to High and Low Incarceration in Low-Income Countries](https://doi.org/10.7910/DVN/VJB9EZ) | 133.28 | This dataset contains the country-level data used in the article “Development, Welfare, and Penal Policy: A Comparative Analysis of Pathways to High and Low... | **`Income`**, **`IncomeF`**, `country`, `incarceration`, `Inequality` |
| [Does Foreign Direct Investment Promote Regional Development in Developed Countries? A Markov Chain Approach for US States [Dataset]](https://doi.org/10.7910/DVN/GILWER) | 127.89 | This paper investigates the effects of inward FDI on per-capita income and growth of the US states since the mid-1970s. Using a Markov chain approach, it sho... | *(no variables indexed in ES metadata)* |
| [Replication Data for: Racialized Misinformation, Factual Corrections, and Prejudicial Attitudes: The Cases of Welfare and Immigration](https://doi.org/10.7910/DVN/MXNA8U) | 126.35 | Misunderstandings about marginalized social groups are widespread among the American public and can play an important role in shaping outgroup prejudice. Doe... | **`income`**, **`gender`**, **`perceived_crime_1`**, **`perceived_crime_2a`**, **`perceived_crime_2b`**, `age`, `state`, `sex` |
| [Replication Data for: Recent origin and evolution of obesity-income correlation across the United States](https://doi.org/10.7910/DVN/SMTX3X) | 125.21 | State-level and county-level data, all from public sources described in "Recent origin and evolution of obesity-income correlation across the United States"... | **`income`**, **`ln_income`**, `state`, `county`, `obesity` |
| [Example Dataset for R Package 'genderstat': Gender Disparities Across the Globe - Socio-Economic and Health Metrics](https://doi.org/10.7910/DVN/GZLYLI) | 125.02 | This dataset is a comprehensive resource for analyzing key socio-economic and health indicators related to gender across various countries worldwide. It serv... | **`female_life_expectancy`**, **`male_life_expectancy`**, **`expected_schooling_female`**, **`expected_schooling_male`**, **`female_mean_schooling`**, **`male_mean_schooling`**, `country`, `adolescent_birth_rate`, `female_parliament_seats` |
| [Demographic Indicators and Future Predictions of China, Hong Kong, Macao, and Taiwan: A Comparative Perspective](https://doi.org/10.7910/DVN/CBU8Y2) | 123.14 | The demographic indicators of the People’s Republic of China, Hong Kong, Macao, and Taiwan were compiled from (1) the World Bank United Nations (UN) Populati... | *(no variables indexed in ES metadata)* |
| [Replication Data for The Geographic Redistribution of Income in the United States, 1970-2010: The Role of the Super-Wealthy](https://doi.org/10.7910/DVN/BNMCIF) | 119.16 | This article investigates the relationship between the increasing concentration of income among the wealthiest households, the increasing geographic concentr... | `Scrollrightforgraph.`, `B`, `C`, `D`, `E`, `F` |
| [Replication Data for: The Pitfalls of Convergence Analysis: Is the Income Gap Really Increasing? (together with Matthew A. Cole), Applied Economics Letters, 10 ](https://doi.org/10.7910/DVN/RGJRST) | 119.07 | A number of studies have tested whether, globally, per capita incomes are converging over time. To date, the majority of studies find no evidence of absolute... | `country`, `wbcode`, `code`, `grow6096`, `lngdp60`, `grow8096` |
| [Laguna Village Farmer Resurvey](https://doi.org/10.7910/DVN/26323) | 114.69 | To examine how the influence of various modernizing forces affect the income level of the villagers, and how income distribution among household has changed... | *(no variables indexed in ES metadata)* |
| [Replication: National Statistics Institute (INE) report on the income distribution in Chile 2017](https://doi.org/10.7910/DVN/EQTZST) | 114.61 | Data discusses the income distribution in Chile. A Lorentzian function fits data and figures on page 4. | *(no variables indexed in ES metadata)* |
| [Replication Data for: The Effect of Political Parties on the Distribution of Income in the American States: 1917&ndash;2011](https://doi.org/10.7910/DVN/T1U4HV) | 114.61 | This article examines the effects of partisan control of government on income distribution within the United States. | `state`, `stnum`, `year`, `rahwage`, `rahcomp`, `atkin05` |
| [Replication Data for Income Perception, Information, and Progressive Taxation:  Evidence from a Survey Experiment](https://doi.org/10.7910/DVN/ODFY54) | 114.46 | Are individuals accurately informed about their place in the income distribution? Despite the importance of accurate information about one’s placement in the... | `numericalId`, `female`, `age`, `endTime`, `ccaa`, `zona` |
| [Multifactorial Zip Code-Year Dataset: Socio-Economic, Demographic, and Environmental Variables in the Contiguous United States (2000-2016)](https://doi.org/10.7910/DVN/5XBJBM) | 113.5 | This dataset aggregates extensive public data corresponding to 34,928 zip codes from the contiguous United States, spanning from 2000 to 2016. It encompasses... | *(no variables indexed in ES metadata)* |
| [Replication Data for Will the Sustainable Development Goals be fulfilled? Assessing present and future global poverty](https://doi.org/10.7910/DVN/XS5KQA) | 112.7 | Dataset including poverty and GDP per capita projections generated for "Will the Sustainable Development Goals be fulfilled? Assessing present and future glo... | **`gdp.capita`**, `ccode`, `year`, `ssp` |
| [Are taxes to sugar-sweetened beverages and non-essential energy dense food implemented in Mexico regressive?](https://doi.org/10.7910/DVN/772IPM) | 112.43 | Mexican National Household Income and Expenditure Survey (ENIGH, for its acronym in Spanish) datasets used in the analysis. | `folioviv`, `foliohog`, `ubica_geo`, `ageb`, `tam_loc`, `est_socio` |
| [United States County Level Life Expectancy Estimate](https://doi.org/10.7910/DVN/UXAAVN) | 112.27 | This dataset includes the county level life expectancy extracted from Google Health data | **`life_expectancy`**, `geoid` |
| [Contagious Republicanism in Louisiana, 1964-2014](https://doi.org/10.7910/DVN/XQY6CZ) | 111.72 | These data include annual parish registration data for Louisiana from 1966-2014. Reported in these data are the proportion of registered voters identifying a... | `zip`, `year`, `fips`, `pid7`, `eastCent`, `northCent` |
| [We Just Ran Twenty-Three Million Queries of the World Bank's Web Site](https://doi.org/10.7910/DVN/25492) | 111.1 | This study provides data from the World Bank's PovcalNet on the distribution of household income and consumption across populations for 942 country-years, or... | *(no variables indexed in ES metadata)* |
| [Data on deforestation rates and GDP per capita for Ghana](https://doi.org/10.7910/DVN/PGG9XA) | 110.6 | This dataset contains data on annual rates of deforestation and GDP per capita for Ghana from 1962 to 2018 | `YEAR`, `FOREST`, `GDP`, `DEF`, `LNDEF`, `LNGDP` |
| [Dataset for LEDI](https://doi.org/10.7910/DVN/ZNRT24) | 110.59 | This dataset contains 2020 data for 25 socioeconomic, demographic, environmental, governance and healthcare factors for 266 countries. It is to be used to fo... | **`Life Expectancy`**, **`GDP Per Capita`**, **`Healthcare Expenditure Per Capita`**, `Unnamed: 0`, `Country Name`, `Country Code` |
| [Data on total life expectancy and annual deforestation rates for Ghana for the time period b1962 to 2011](https://doi.org/10.7910/DVN/TSRVKN) | 110.37 | This dataset contains data on total life expectancy and annual deforestation rates for Ghana for the time period b1962 to 2011 | **`Annualrateofdeforestation`**, `YEAR`, `lifeecpectancy(total)` |
| [Neo-materialist theory and the temporal relationship between income inequality and longevity change](https://doi.org/10.7910/DVN/HTHA8O) | 110.15 | This study uses a neo-materialist perspective to develop theoretical predictions regarding temporal ties between income inequality and change in population h... | *(no variables indexed in ES metadata)* |
| [Replication Code for: &quot;Essay Content and Style are Strongly Related to Household Income and SAT Scores: Evidence from 60,000 Undergraduate Applications&quo](https://doi.org/10.7910/DVN/TNI7DY) | 110.0 | Code used in paper "Essay Content and Style are Strongly Related to Household Income and SAT Scores: Evidence from 60,000 Undergraduate Applications" | *(no variables indexed in ES metadata)* |
| [Male Wages in Boston vs Straw Bonnet Outwork in Wrentham](https://doi.org/10.7910/DVN/98S38Y) | 110.0 | Comparative household income contribution data drawn male occupations in Boston vs. proto-industrial labor conducted by women and children in Wrentham, Massa... | *(no variables indexed in ES metadata)* |
| [The Costa Rican Longevity and Healthy Aging Study (CRELES)](https://doi.org/10.7910/DVN/7AUOAO) | 109.13 | The Costa Rican Longevity and Healthy Aging Study (CRELES, or "Costa Rica Estudio de Longevidad y Envejecimiento Saludable") is a set of nationally represent... | *(no variables indexed in ES metadata)* |
| [Tax Data for Netherlands East Indies, 1910-1921 (Local)](https://doi.org/10.7910/DVN/29412) | 108.59 | Data on income distribution for formal sector Indonesian and Other Asian earners in the Netherlands East Indies, selected residencies during the time span be... | *(no variables indexed in ES metadata)* |
| [Data on CO2 emissions and GDP per capita for Pakistan](https://doi.org/10.7910/DVN/KQYY1E) | 106.82 | This data contains data on carbon emissions and GDP per capita for pakistan for the time period 1960 to 2016 | `Time`, `CO2`, `GDP` |
| [Replication Data for: Uncertain Times: The Causal Effect of Coups on National Income](https://doi.org/10.7910/DVN/H7NFJZ) | 106.22 | We use doubly robust difference-in-differences models to estimate the causal effect of successful coups on national incomes. We find that real GDP per capita... | `ccode`, `country`, `year`, `evnttype`, `eventtype2`, `Successfulcoups` |
| [Data on GDP per capita and CO2 emissions per capita](https://doi.org/10.7910/DVN/64ZLM0) | 105.91 | This dataset contains time series data on Gross Domestic Product Per capita and CO2 emissions per capita | **`GDP PER CAPITA (IN CONSTANT 2010 $US)`**, **`CO2 EMISSIONS (METRIC TONNES PER CAPITA)`**, `YEAR` |
| [Income and Expenditure Survey [South Africa], 1995 (M911V1)](https://doi.org/10.7910/DVN/ZAPJGR) | 105.15 | ABSTRACT: The 1995 Income and Expenditure Survey questionnaire contains questions about all sources of household income. It also covers the purchase of a wid... | *(no variables indexed in ES metadata)* |
| [Replication data for: The Future of Death in America](https://doi.org/10.7910/DVN/IEANXM) | 104.99 | Population mortality forecasts are widely used for allocating public health expenditures, setting research priorities, and evaluating the viability of public... | `X1961.Female`, `X1962.Female`, `X1963.Female`, `X1964.Female`, `X1965.Female`, `X1966.Female` |
| [Replication Data for: 'A Welfare Analysis of Tax Audits Across the Income Distribution'](https://doi.org/10.7910/DVN/SVQASQ) | 104.92 | The data and programs replicate tables and figures from "A Welfare Analysis of Tax Audits Across the Income Distribution," by Boning, Hendren, Sprung-Keyser,... | `primary_yr`, `tpi_pctl`, `costs_tot_future`, `rev_tot_disc`, `v1`, `totaltaxinclselfempminuseitcwins` |
| [Trade protectionism could exacerbate environmental degradation &ndash; Insight from the impact of trade openness on carbon emissions and ecological footprint in](https://doi.org/10.7910/DVN/VOQYZF) | 103.82 | The data set covers GDP per capita, trade, industrial structure, foreign direct investment, globalisation indices and environment for 147 countries from 1995... | *(no variables indexed in ES metadata)* |
| [Effect of irrigation on rural transformation and income at the district level in Bangladesh](https://doi.org/10.7910/DVN/O40N6Z) | 103.7 | This is the dataset file (.dta) containing all the variables used for the paper “Effect of irrigation on rural transformation and income at the district leve... | **`Rural_income`**, `Year`, `Districtcode`, `RT1` |
| [Dataset (hhchar.txt) of Modeling Category-level Purchase Timing  with Brand-level Marketing Variables](https://doi.org/10.7910/DVN/BS6O5I) | 103.59 | Contains household characteristics Variables: hh id household identifier hh income household income category hhsize number of household members insample 0/1... | *(no variables indexed in ES metadata)* |
| [Replication data for: How Closely Do Top Income Shares Track Other Measures of Inequality?](https://doi.org/10.7910/DVN/5TQGOO) | 102.7 | In recent years, researchers have used taxation statistics to estimate the share of total income held by the richest groups, such as the top 10% or the top 1... | **`medianxy`**, `cty`, `year`, `gini` |
| [smokeLifeData](https://doi.org/10.7910/DVN/MWLLXN) | 102.62 | Datasets used to replicate paper "Accounting for Smoking in Forecasting Mortality and Life Expectancy" | `con`, `V1`, `V2`, `V3`, `V4`, `V5` |
| [Socio-Economic Domain:The effects of agricultural cooperatives on smallholder livelihoods and agricultural performance in Cambodia](https://doi.org/10.7910/DVN/DKDAZZ) | 100.83 | This data was created from over 200 households surveys in two study regions of Cambodia, in 2018. Data collected during the surveys included household income... | *(no variables indexed in ES metadata)* |
| [Technology, Income Distribution and Poverty in the Philippines](https://doi.org/10.7910/DVN/26320) | 97.26 | The study is based on village full enumeration field surveys. The main purpose of the study is to examine the changes in the structure of rural household inc... | *(no variables indexed in ES metadata)* |
| [Technology, Income Distribution and Poverty in the Philippines (1996)](https://doi.org/10.7910/DVN/26295) | 94.9 | The study is based on village full enumeration field surveys. The main purpose of the study is to examine the changes in the structure of rural household inc... | *(no variables indexed in ES metadata)* |
| [Technology, Income Distribution and Poverty in the Philippines (1992)](https://doi.org/10.7910/DVN/26294) | 94.9 | The study is based on village full enumeration field surveys. The main purpose of the study is to examine the changes in the structure of rural household inc... | *(no variables indexed in ES metadata)* |
| [Technology, Income Distribution and Poverty in the Philippines (1997)](https://doi.org/10.7910/DVN/26324) | 94.9 | The study is based on village full enumeration field surveys. The main purpose of the study is to examine the changes in the structure of rural household inc... | *(no variables indexed in ES metadata)* |
| [Replication Data for Natural Resources Dependence and Growth: New Insight on the Transmission Channels](https://doi.org/10.7910/DVN/T5KP5M) | 94.7 | Replication Data for Economic Diversity and Growth: Empirical Investigation of Transmission Channels Data are sourced from the World Bank (GDP per capita, na... | *(no variables indexed in ES metadata)* |
| [Supplemental Information for &quot;A World3 analysis of the sensitivity of population/resource dynamics to pandemic-scale variation in life expectancy&quot;&quo](https://doi.org/10.7910/DVN/0KVMNE) | 92.94 | Supplemental information for "A World3 analysis of the sensitivity of population/resource dynamics to pandemic-scale variation in life expectancy" | *(no variables indexed in ES metadata)* |
| [Replication Data for: Facing U.S. Extraterritorial Pressure: American Troops in Foreign Courts during the Cold War](https://doi.org/10.7910/DVN/XEMMCN) | 92.67 | This dataset includes information on how countries hosting American troops treated those troops who committed crimes: whether offending troops faced trial be... | `year`, `countrynme`, `ccode`, `cases`, `trials`, `trials_2` |
| [Replication Data for: Declining US Life Expectancy: A First Look](https://doi.org/10.7910/DVN/HXNVTQ) | 91.24 | This dataset contains the raw data files and code to reproduce the results in the manuscript, "Declining US Life Expectancy: A First Look" | `age19`, `std`, `stdcount`, `tstdcount`, `stdwt` |
| [The Impact of Soil and Water Conservation Technologies in Tanzania](https://doi.org/10.7910/DVN/MA4OWZ) | 89.35 | The focus of the survey was to collect data on the adoption and intensity of use of soil and water conservation technologies in Kongwa and Kiteto districts o... | **`HHincomeca_w`**, **`distancapita`**, `﻿Variable name`, `description`, `﻿HHID` |
| [Dataset for  Does rural transformation affect rural income inequality? Insights from cross-district panel data analysis in Bangladesh](https://doi.org/10.7910/DVN/OZQGNV) | 88.7 | This is the dataset file (.dta) containing all the variables used for the paper “Does rural transformation affect rural income inequality? Insights from cros... | `Year`, `Division`, `District`, `Gini`, `RT1`, `RT1_sqr` |
| [Replication Data for: Declining United States Life Expectancy: A First Look](https://doi.org/10.7910/DVN/V5NBER) | 88.59 | Replication files and code to reproduce the tables and figures in: Harper S, Kaufman JS, Cooper RS. "Declining US Life Expectancy: A First Look", published i... | `age19`, `std`, `stdcount`, `tstdcount`, `stdwt` |
| [How Closely Do Top Income Shares Track Other Measures Of Inequality?](https://doi.org/10.7910/DVN/HF9PKZ) | 87.7 | In recent years, researchers have used taxation statistics to estimate the share of total income held by the richest groups, such as the top 10% or the top 1... | *(no variables indexed in ES metadata)* |
| [Replication data for: Understanding the Rise in Life Expectancy Inequality](https://doi.org/10.7910/DVN/SXOD39) | 87.59 | Dahl, Gordon B., Kreiner, Claus Thustrup, Nielsen, Torben Heien, and Serena, Benjamin Ly, (2024) “Understanding the Rise in Life Expectancy Inequality.” Revi... | *(no variables indexed in ES metadata)* |
| [GDP and GNP per capita](https://doi.org/10.7910/DVN/EXBO89) | 87.3 | This file contains quarterly GDP per capita and GNP per capita of Thailand. The data on GDP and GNP are from the NESDB. Both series are seasonally adjusted a... | *(no variables indexed in ES metadata)* |
| [Replication Data for: Childhood Environment and Gender Gaps in Adulthood](https://doi.org/10.7910/DVN/UM5S3X) | 86.08 | This dataset contains replication files for "Childhood Environment and Gender Gaps in Adulthood" by Raj Chetty, Nathaniel Hendren, Frina Lin, Jeremy Majerovi... | **`crime_violent`**, `cty`, `w2_or_sc_nz_30_q1_f`, `w2_or_sc_nz_30_q1_m` |
| [Tax Policy and Economic Growth: A quasi-experimental causal analysis](https://doi.org/10.7910/DVN/JB0HPQ) | 85.9 | Tax policy reforms and their impact on state-level economic growth: a quasi-experimental causal analysis using difference-in-differences to assess the effect... | *(no variables indexed in ES metadata)* |
| [1. Demographics - Global Nutrition and Health Atlas](https://doi.org/10.7910/DVN/EOGMKF) | 85.63 | Demographics is the theme that presents information on global demographics, which demonstrates the population structure, mortality, fertility, and life expec... | **`Gender`**, `FactID`, `Val`, `Year` |
| [Poverty Mapping Project: Global Subnational Infant Mortality Rates](https://doi.org/10.7910/DVN/WTNAHQ) | 84.2 | The Poverty Mapping Project: Global Subnational Infant Mortality Rates data set consists of estimates of infant mortality rates for the year 2000. The infant... | *(no variables indexed in ES metadata)* |
| [European Panel Data: Quality of Life, Governance, Economy, Education, and Health (2012&ndash;2017)](https://doi.org/10.7910/DVN/MTTFJR) | 84.15 | Data Description: The sample panel data consists of 181 observations, covering the period from 2012 to 2017, with annual data for 32 European countries. The... | *(no variables indexed in ES metadata)* |
| [Replication Data for: National Carbon Dioxide Emissions: Geography Matters, Area 36 (1), 2004, pp. 33-40](https://doi.org/10.7910/DVN/IEFJA4) | 81.24 | This article examines the role of geographical factors as determinants of cross-country differences in per capita carbon dioxide emissions. Such differences... | **`frostdaysannual`**, `country`, `year`, `co2pc` |
| [Global 15 x 15 Minute Grids of the Downscaled GDP Based on the SRES B2 Scenario, 1990 and 2025](https://doi.org/10.7910/DVN/BT2C8T) | 80.03 | The Global 15x15 Minute Grids of the Downscaled GDP Based on the Special Report on Emissions Scenarios (SRES) B2 Scenario, 1990 and 2025, are geospatial dist... | *(no variables indexed in ES metadata)* |
| [Replication Data for: The Gendered Nature of Natural Disasters: The Impact of Catastrophic Events on the Gender Gap in Life Expectancy, 1981-2002  (with Thomas ](https://doi.org/10.7910/DVN/XFFKNM) | 79.94 | Natural disasters do not affect people equally. In fact, a vulnerability approach to disasters would suggest that inequalities in exposure and sensitivity to... | **`killed_annualsum`**, `countryname`, `group`, `id` |
| [Replication Data for &quot;Association between Median Household Income, State Medicaid Expansion Status, and COVID-19 Outcomes Across US Counties&quot;](https://doi.org/10.7910/DVN/QXT2KS) | 79.59 | Data is in txt or CSV format Can be opened with MS XCEL or any statistical software such as STATA or STAT transfer | *(no variables indexed in ES metadata)* |
| [Estimating Returns to Education Using Different Natural Experiment Techniques](https://doi.org/10.7910/DVN/BRDNRF) | 77.99 | We compare three quasi-experimental approaches to estimating the returns to schooling in Australia: instrumenting schooling using month of birth, instrumenti... | `birthyear`, `state` |
| [Replication Data for Prayer, Politics, and Policy Related to Age-Adjusted Cancer, Heart Disease, Infant Mortality and COVID-19 Death Rates, U.S. States 2018-202](https://doi.org/10.7910/DVN/SUDI5Y) | 76.75 | Prayer, Politics, and Policy Related to Age-Adjusted Cancer, Heart Disease, Infant Mortality and COVID-19 Death Rates, U.S. States 2018-2021 Daily Prayer Lip... | `State`, `Prayer2016`, `Trump`, `201819`, `202021`, `Flu2019` |
| [Replication Data for BOLSONARO AND THE 2018 ELECTIONS: GUNS ABOVE EVERYTHING, GOD&rsquo;S VOTES ABOVE EVERYONE.](https://doi.org/10.7910/DVN/T1GTLO) | 75.93 | The project source code can be found here: https://github.com/caiosantos42/work-data-analysis Dataset is taken from the following sources: Presidential Elect... | `UF`, `IDH_2015`, `TAXA DE HOMICIDIO DE NEGROS`, `TAXA DE HOMICIDIOS DE N&Atilde;O NEGROS`, `POPULA&Ccedil;&Atilde;O EVANG&Eacute;LICA`, `POPULA&Ccedil;&Atilde;O TOTAL 2010` |
| [Divergence in the Socioeconomic Development Paths of Hungary and Slovakia](https://doi.org/10.7910/DVN/AZYQWV) | 74.57 | This study aims to provide a comparative analysis of socioeconomic development in Slovakia and Hungary. For this purpose, we use the State of the Future Inde... | *(no variables indexed in ES metadata)* |
| [AI Development and Democracy](https://doi.org/10.7910/DVN/BAG1OB) | 74.3 | This dataset is part of a research that seeks to understand the relationship between AI development (measured through the annual publications related to AI)... | *(no variables indexed in ES metadata)* |
| [Replication data for: Sovereign debt and regime type: Re-considering the democratic advantage](https://doi.org/10.7910/DVN/20OGWU) | 74.08 | The literature exploiting historical data generally supports the democratic advantage thesis, which holds that democracies can sell more bonds on better term... | `ccode`, `cname`, `year`, `ccodealp`, `ccodecow`, `ccodewb` |
| [County Buddy: A Companion Dataset for Socioeconomic Data Analysis and Exploration of U.S. Datasets](https://doi.org/10.7910/DVN/V7LNJK) | 73.0 | County Buddy is a dataset detailing the presence, count, and institutions of special populations (incarcerated individuals, college students, military person... | `FIPS`, `State_Name`, `County_Name`, `Total_Population`, `Prison_Population`, `Percent_In_Prison` |
| [Replication data for Calil et al. (2017): Coastal Vulnerability Data](https://doi.org/10.7910/DVN/ICQZBO) | 69.04 | Fields included in this data set are: OBJECTID_1 - Centroid ID (unique identifiers for coastal segments used in the study); Lat - Latitude of the center of c... | `OBJECTID_1`, `Lat`, `Long`, `Percentund`, `IMR`, `GINI` |
| [Constructing a line graph using Stata: teaching dataset and algorithm](https://doi.org/10.7910/DVN/MCQJU2) | 68.64 | Algorithm and associated dataset for constructing a "publication-quality" line graph using Stata statistical software. The algorithm uses a dataset of countr... | `measure`, `type`, `year`, `value` |
| [Replication data for: A Two-Level Theory of Presidential Instability](https://doi.org/10.7910/DVN/24529) | 68.42 | Data for 532 administration-years, corresponding to 116 presidents in 18 Latin American countries between 1980 (or the year of the transition to democracy) a... | `country`, `cowcode`, `year`, `presid`, `pcode2`, `prot02` |
| [Demographic Yearbook](https://doi.org/10.7910/DVN/5TBBKV) | 66.79 | Users can access data related to wide range of health and demographic statistics which are collected and complied by the United Nations. Background The Demog... | *(no variables indexed in ES metadata)* |
| [Boats and Tides and &ldquo;Trickle Down&rdquo; Theories: What Economists Presume about Wellbeing when they Employ Stochastic Process Theory in Modeling Behavior](https://doi.org/10.7910/DVN/SZRMAD) | 65.78 | Aphorisms that “Rising tides raise all boats” or that material advances of the rich eventually “Trickle Down” to the poor are really maxims regarding the nat... | *(no variables indexed in ES metadata)* |
| [The impacts of institutional quality and infrastructure on overall and intra-Africa trade](https://doi.org/10.7910/DVN/7WCOJE) | 65.65 | The authors examine the impacts of quality of institutions, border and transport efficiency, physical and communication infrastructure on overall and intra-A... | `iso3o`, `country1`, `year`, `comcur`, `tariff`, `borderxxx=borderandtransport(0-1)` |
| [Green Microfinance: Africa&rsquo;s Path to Resilience](https://doi.org/10.7910/DVN/SF33CY) | 65.19 | Variables Acronyms Definitions References Access to Clean Water AAwater Proportion of the population without access to clean water, expressed as a percentage... | *(no variables indexed in ES metadata)* |
| [Replication Data for &quot;The Role of Development and Commercial Banking in Promoting Economic Growth in Mexico: A Sectoral Analysis&quot;](https://doi.org/10.7910/DVN/URXODD) | 64.82 | Entidad: the 32 Mexican States. BComercSecPrim: credit from commercial banks to the primary sector (in Mexican Pesos) BdeDSecPrim: credit from development ba... | *(no variables indexed in ES metadata)* |
| [Globalization and Comparative Compositional Inequality](https://doi.org/10.7910/DVN/PC6CQC) | 63.37 | Globalization has been one of the biggest driving forces of the last half century. There has been substantial disagreement about the impact that increased in... | `year`, `globaliz`, `pol_glob`, `soc_glob`, `econ_glob`, `pop` |
| [Replication Data for: &quot;The Role of Development and Commercial Banking in Promoting Economic Growth in Mexico: A Sectoral Analysis&quot;](https://doi.org/10.7910/DVN/G2JUPV) | 62.67 | Entidad: the 32 Mexican States. BComercSecPrim: credit from commercial banks to the primary sector (in Mexican Pesos) BdeDSecPrim: credit from development ba... | *(no variables indexed in ES metadata)* |
| [Replication Data for: A comparative analysis of human rights protection in EU and AU countries: An fsQCA approach](https://doi.org/10.7910/DVN/YAR3WJ) | 62.46 | Abstract This study contributes to the human rights protection literature by using fsQCA (Fuzzy-set Qualitative Comparative Analysis) in the analysis of 76 c... | `ID`, `Countries`, `Treatyfz`, `Rolfz`, `Gdpfz`, `Protectionfz` |
| [Extracted Data From: NVSS - Life Expectancy Life Tables](https://doi.org/10.7910/DVN/XWI35Y) | 61.04 | This submission includes publicly available data extracted in its original form. Please reference the Related Publication listed here for source and citation... | *(no variables indexed in ES metadata)* |
| [The corruption-income inequality trap: a study of Asian countries](https://doi.org/10.7910/DVN/8VF8RV) | 60.9 | The existence of ambiguity in the study of the impact of corruption on economic growth, namely the grease the wheel hypothesis and sand the wheel hypothesis,... | `trade`, `id`, `corr`, `gini`, `country`, `year` |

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
  - `uci-adult-income`: `native-country` (spatial)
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
| **1. Strict Identifier Validation** | `CONDITIONAL_PASS` | 1 exact shared spatial key(s); 65 cross-name pair(s) evaluated below. |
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

Exported **26** candidate mappings in [SSSOM](https://mapping-commons.github.io/sssom/) format (`skos:exactMatch` >= 0.90, `skos:closeMatch` >= 0.80, `skos:relatedMatch` < 0.80; GNN predictions use dedicated `cdif:GraphNeuralNetworkPredictionMatching`, reserving `semapv:LexicalMatching` strictly for lexical algorithms).

- **Review Status Convention (Semantic Croissant Proposal):** Structured `review_status` (`machine_predicted` | `source_verified` | `expert_reviewed` | `accepted` | `rejected`) + `reviewer_id` (ORCID upon expert curation), applied to both variable descriptions and mappings.
- **Confidence Calibration:** Raw `similarity_score` is preserved; `confidence` remains blank (`uncalibrated_pending_independent_expert_evaluation`) until calibrated against an independent expert-annotated benchmark.
- **Evidence References:** Each mapping records `source_evidence` (source DOI/URL and variable definition) to disambiguate terms such as `GDP`, `income`, and `mortality`.

| Subject Label | Predicate | Object Label / Target | Raw Sim | Review Status | Justification | Evidence Reference |
|---|---|---|---:|---|---|---|
| `Life expectancy (years)` | `skos:relatedMatch` | `life_expectancy` | 0.705 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/XRNMXK \| Average number of years a person is expected to live |
| `Low life expectancy (percentile)` | `skos:relatedMatch` | `low_life_expectancy_percentile` | 0.702 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/XRNMXK \| The percentile rank of an area's life expectancy rel |
| `Median household income as a percent of area median income` | `skos:relatedMatch` | `median_household_income_percentage` | 0.689 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/XRNMXK \| The median household income of a specific area expre |
| `Adjusted percent of individuals below 200% Federal Poverty Line` | `skos:relatedMatch` | `poverty_rate_200_fpl` | 0.676 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/XRNMXK \| The adjusted percentage of the population living bel |
| `capital_gains` | `skos:relatedMatch` | `capital_gains` | 0.653 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-census-income-94 \| Profit earned from the sale of |
| `LE` | `skos:relatedMatch` | `life_expectancy` | 0.642 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020 \| The e |
| `capital_losses` | `skos:relatedMatch` | `capital_losses` | 0.640 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-census-income-94 \| Losses incurred from the sale  |
| `dividends_from_stocks` | `skos:relatedMatch` | `stock_dividends` | 0.632 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-census-income-94 \| Income received from dividends |
| `income` | `skos:relatedMatch` | `annual_income` | 0.631 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-census-income-94 \| The total annual income of the |
| `capital-loss` | `skos:relatedMatch` | `capital_losses` | 0.626 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-adult-income \| Losses incurred from the sale of a |
| `Income_composition_of_resources` | `skos:relatedMatch` | `income_composition_of_resources` | 0.620 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/Deydeyi/life-expectancy \| An index representing the compo |
| `capital-gain` | `skos:relatedMatch` | `capital_gains` | 0.617 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-adult-income \| Profit earned from the sale of ass |
| `GDP` | `skos:closeMatch` | `gross_domestic_product` | 0.813 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/Deydeyi/life-expectancy \| The total monetary value of all |
| `Life_expectancy_` | `skos:closeMatch` | `life_expectancy` | 0.815 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/Deydeyi/life-expectancy \| Average number of years a perso |
| `medIncome` | `skos:relatedMatch` | `median_income` | 0.555 | `machine_predicted` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/cestwc/communities-and-crime-unnormalized \| The median in |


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
