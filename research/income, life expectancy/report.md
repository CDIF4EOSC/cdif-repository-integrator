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

- **Datasets checked in Dataverse network:** 1
- **Datasets from Hugging Face:** 110
- **Total datasets in scope:** 1,355 (11,585 variables)
- **Suitable cross-domain datasets** (bridge score >= 0.55): **7**
- **Per-domain dataset coverage:**
  - **income**: 536 datasets
  - **life expectancy**: 1,196 datasets
- **All suitable datasets (7):**
  - [Climate and Economic Justice Screening Tool (CEJST)](https://doi.org/10.7910/DVN/B6ULET)
  - [Extracted Data From: Climate and Economic Justice Screening Tool 1.0](https://doi.org/10.7910/DVN/TPZ0OA)
  - [life-expectancy (huggingface)](https://huggingface.co/datasets/Deydeyi/life-expectancy)
  - [uci-census-income-94 (huggingface)](https://huggingface.co/datasets/jlh/uci-census-income-94)
  - [us-state-life-expectancy-by-sex-2020 (huggingface)](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020)
  - [uci-adult-income (huggingface)](https://huggingface.co/datasets/jlh/uci-adult-income)
  - [WorldHappinessIndex_InflationDataset (huggingface)](https://huggingface.co/datasets/AgraResearchLab/WorldHappinessIndex_InflationDataset)

---

# Interdisciplinary Research Report: Income $\rightarrow$ Life Expectancy

## 1. Multi-Hop Pathways (income $\rightarrow$ life expectancy)
The GNN analysis identifies three distinct mechanical pathways through which income translates into life expectancy. These variables act as "bridges," converting financial capacity into biological outcomes.

### Pathway A: The Asset & Wealth Accumulation Route
**Income $\rightarrow$ Housing Value/Capital Gains $\rightarrow$ Life Expectancy**
*   **Mechanism:** This is a wealth-accumulation pathway. High income allows for investment in owner-occupied housing (bridge: 0.691) and the generation of capital gains (bridge: 0.675). 
*   **Link to LE:** Housing is not merely an asset but a proxy for environmental stability, neighborhood safety, and collateral for healthcare financing, which directly correlates with longevity.

### Pathway B: The Poverty Threshold & Resource Scarcity Route
**Income $\rightarrow$ Federal Poverty Line (FPL) % $\rightarrow$ Life Expectancy**
*   **Mechanism:** This pathway operates on the "floor" effect. The strong bridge scores for individuals below 200% FPL (bridge: 0.704) suggest that life expectancy is more sensitive to the *absence* of a minimum income threshold than to the linear increase of high wealth.
*   **Link to LE:** Crossing these poverty thresholds dictates access to basic nutrition, sanitation, and primary preventative care.

### Pathway C: The Healthcare Expenditure & Mortality Route
**Income $\rightarrow$ Total Expenditure $\rightarrow$ Infant/Adult Mortality $\rightarrow$ Life Expectancy**
*   **Mechanism:** This is a direct resource-allocation pathway. Income flows into "Total Expenditure" (bridge: 0.654), specifically healthcare spending.
*   **Link to LE:** This reduces "Adult Mortality" (bridge: 0.638) and "Infant Deaths" (bridge: 0.629). The strong bridge score for `Healthy_life_expectancy_at_birth` indicates that income-driven expenditure shifts the outcome from mere survival to "healthspan."

---

## 2. Testable Cross-Domain Hypotheses

*   **Hypothesis 1 (The Wealth Buffer Hypothesis):** In regions with similar median incomes, individuals with higher `capital_gains` and `housing_value` (wealth) will exhibit significantly higher life expectancy than those relying solely on annual salary, due to the ability to afford long-term chronic disease management.
*   **Hypothesis 2 (The Poverty Floor Hypothesis):** The correlation between income and life expectancy is non-linear; the slope of life expectancy increase is steepest when moving from `<100% FPL` to `200% FPL`, and plateaus significantly after the `Median Household Income` threshold is reached.
*   **Hypothesis 3 (The Expenditure Efficiency Hypothesis):** The impact of `GDP` on `Life Expectancy` is mediated by the `percentage_expenditure` on healthcare; countries with lower GDP but higher proportional healthcare expenditure will show lower `infant_deaths` than higher GDP countries with low healthcare spending proportions.

---

## 3. Likely Confounders & Missing Covariates

To avoid spurious correlations or collider bias, the following must be controlled:

*   **Education Level (The Common Cause):** Education likely drives both `income` (via earning potential) and `life expectancy` (via health literacy and lifestyle choices). Failure to control for education may overstate the direct effect of income.
*   **Geographic/Environmental Factors:** `Median value of housing` is heavily influenced by zip code. Environmental toxins or "food deserts" in low-income areas may be the actual drivers of lower LE, rather than the income level itself.
*   **Genetic Predisposition:** A collider bias may exist where certain genetic markers influence both the ability to maintain high-stress, high-income employment and the biological capacity for longevity.
*   **Public Health Infrastructure:** In GDP-level analysis, the presence of universal healthcare acts as a massive confounder that can decouple the link between individual `income` and `life expectancy`.

---

## 4. Reusable Datasets

The following datasets provided the bridging variables and are recommended for further validation:

| Domain Focus | Source/DOI/URL | Key Variable(s) |
| :--- | :--- | :--- |
| **Socioeconomic/Housing** | [https://doi.org/10.7910/DVN/B6ULET](https://doi.org/10.7910/DVN/B6ULET) | FPL %, Housing Value, LE Percentile |
| **Socioeconomic/Housing** | [https://doi.org/10.7910/DVN/TPZ0OA](https://doi.org/10.7910/DVN/TPZ0OA) | Median Household Income % |
| **Global Health/GDP** | [huggingface.co/datasets/Deydeyi/life-expectancy](https://huggingface.co/datasets/Deydeyi/life-expectancy) | GDP, Total Expenditure, Infant/Adult Mortality |
| **Individual Income** | [huggingface.co/datasets/jlh/uci-census-income-94](https://huggingface.co/datasets/jlh/uci-census-income-94) | Capital Gains, Capital Losses, Dividends |
| **State-Level Health** | [huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020) | State-level LE |
| **Global Wellness** | [huggingface.co/datasets/AgraResearchLab/WorldHappinessIndex_InflationDataset](https://huggingface.co/datasets/AgraResearchLab/WorldHappinessIndex_InflationDataset) | Healthy Life Expectancy at Birth |
---

## GNN Prediction Validation (Gold-Standard Benchmark: `es-metadata-gold-standard`)

- **Gold-Standard Source:** `Elasticsearch (http://10.147.18.186:9201)` (`derived_from_es_metadata (28 curated datasets)`)
- **Gold-Standard Denominator (`N = 30`):** Unique non-structural scientific variables selected into the benchmark (capped at 30). `Recall@k = (unique gold variables in top-k) / 30`.
- **Gold Variables Matched:** **6 / 30** across all 24 ranked predictions (**6 / 30** within top-20 (Recall@20 = 6/30 = 0.200))
- **Cross-Domain Coverage:** **100.0%** (cross-domain, income, life expectancy of cross-domain, income, life expectancy)
- **Negative-Control Rejection Rate:** **8 / 8 (100.0%)** *(0 false-positive controls out of 8 tested)*

| Metric | @5 | @10 | @20 |
|---|---:|---:|---:|
| **Precision@k** | 0.400 (2/5) | 0.300 (3/10) | 0.300 (6/20) |
| **Recall@k** | 0.067 (2/30) | 0.100 (3/30) | 0.200 (6/30) |
| **NDCG@k (Ranking Quality)** | — | 0.394 | 0.365 |

- **MRR (Mean Reciprocal Rank):** `1.000` | **MAP (Mean Average Precision):** `0.102`

**Benchmark Scope, Selection & Independence Note:**
- *Selection:* Top 30 unique non-structural variables from published Elasticsearch metadata (`relevant_variables` matching query phrases/terms, ranked by graded relevance and multi-dataset support).
- *Relevance Judgment:* Automated proxy grading (`grade 3` for multi-dataset support `>= 2` or direct domain-term match; `grade 2` for single-dataset curated match). Independent human expert adjudication is recommended for formal evaluation.
- *Training Independence:* `codata/cdif-leppard` is trained on Dataverse/RDF graphs (Hugging Face/Croissant ES records are out-of-index); however, because ES variables are also projected into the candidate pool during `[2/4]`, these metrics measure **in-pipeline retrieval & ranking quality** rather than a strictly held-out blind test set.

**Matched Gold-Standard Variables:** `Life expectancy (years)` → *Life_expectancy_* (rank #1, role=`life expectancy`), `Median household income as a percent of area median income` → *income* (rank #3, role=`income`), `capital_losses` → *capital-loss* (rank #10, role=`cross-domain`), `capital_gains` → *capital-gain* (rank #11, role=`cross-domain`), `LE` → *disposable_income* (rank #12, role=`income`), `GDP` → *GDP_per_Capita* (rank #19, role=`cross-domain`)

**Missed Gold-Standard Variables (Coverage Gaps):** `monthly_income`, `Income_composition_of_resources`, `expense_to_income`, `savings_to_income`, `Healthy_life_expectancy_at_birth`, `local_income_growth_rate`, `incomecorr_M`, `incomecorr_F`, `czN_le_IncomeControl`, `rho_M_le_IncomeControl`, `rho_F_le_IncomeControl`, `National mean income at p5 pooling ages and years: M`, `Income at p10, averaging men and women`, `Corr of state Gini coefficient with LE pooling all income quartiles: coef`, `HarmonizedIncomeDatasetversion1.0`, `t_income_personal`, `t_income_personal_rank_100`, `t_income_personal_prop_100`, `t_income_personal_distrib`, `c_income_personal_scale_length`, `t_income_hh`, `t_income_hh_rank_100`, `t_income_hh_prop_100`, `t_income_hh_distrib`

---

## External Repository Discovery (Elasticsearch: `http://10.147.18.186:9201`)


### `dataverse` — **1** matching datasets (showing top 1)

| Dataset | Score | Description | Relevant Variables / Fields |
|---|---:|---|---|
| [Een fysisch anthropologisch onderzoek van begravenen bij het Minderbroedersklooster te Dordrecht, circa 1275-1572 AD](https://doi.org/10.17026/DANS-XA5-R4HY) | 61.51 | Remains of 316 burials that were excavated from the Late Medieval cemetery of the Franciscan Friary at Dordrecht (Province of South Holland) have been analys... | `fysisch anthropologisch onderzoek` |

### `huggingface` — **110** matching datasets (showing top 100)

| Dataset | Score | Description | Relevant Variables / Fields |
|---|---:|---|---|
| [Healthy-Life-Expectancy-At-Birth-Years-for-African-Countries](https://huggingface.co/datasets/electricsheepafrica/Healthy-Life-Expectancy-At-Birth-Years-for-African-Countries) | 209.44 | Healthy Life Expectancy At Birth Years for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: health - Engin... | `split`, `Year`, `Algeria`, `Angola`, `Benin`, `Botswana` |
| [us-state-life-expectancy-by-sex-2020](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020) | 178.3 | U.S. State Life Expectancy by Sex, 2020 Description The dataset presents life expectancy at birth estimates based on annual complete period life tables for e... | `split`, `State`, `Sex`, `LE`, `SE`, `Quartile` |
| [life-expectancy](https://huggingface.co/datasets/Deydeyi/life-expectancy) | 159.49 | Deydeyi/life-expectancy dataset hosted on Hugging Face and contributed by the HF Datasets community | **`Life_expectancy_`**, **`percentage_expenditure`**, **`Total_expenditure`**, **`Income_composition_of_resources`**, **`Schooling`**, `split`, `Country`, `Year` |
| [uci-census-income-94](https://huggingface.co/datasets/jlh/uci-census-income-94) | 124.38 | Dataset Card for "uci-census-income-94" More Information needed | **`capital_gains`**, **`capital_losses`**, **`detailed_household_and_family_stat`**, **`detailed_household_summary_in_household`**, **`income`**, `split`, `age`, `class_of_worker` |
| [entrepreneur-readiness-dataset](https://huggingface.co/datasets/GabrielDasilva/entrepreneur-readiness-dataset) | 114.47 | Entrepreneur Readiness Dataset Synthetic dataset with features such as income, expenses, savings, confidence, sales skills, and more. Target: entrepreneur_re... | **`monthly_income`**, **`expense_to_income`**, **`savings_to_income`**, **`disposable_income`**, `split`, `savings_amount`, `monthly_expense` |
| [uci-adult-income](https://huggingface.co/datasets/jlh/uci-adult-income) | 110.36 | Dataset Card for "uci-adult-income" More Information needed | **`capital-gain`**, **`capital-loss`**, **`income`**, `split`, `age`, `workclass` |
| [africa-gdp-per-capita-current-usd](https://huggingface.co/datasets/electricsheepafrica/africa-gdp-per-capita-current-usd) | 109.08 | Africa Gdp Per Capita Current Usd \| Africa (World Bank) Size category: n<1K - Formats: csv - Sector: economics_finance - Engineered by Electric Sheep Africa... | `split`, `Country_Name`, `Country_Code`, `1960`, `1961`, `1962` |
| [africa-gdp-per-capita-ppp-current-international-usd](https://huggingface.co/datasets/electricsheepafrica/africa-gdp-per-capita-ppp-current-international-usd) | 106.61 | Africa Gdp Per Capita Ppp Current International Usd \| Africa (World Bank) Size category: n<1K - Formats: csv - Sector: economics_finance - Engineered by Elec... | `split`, `Country_Name`, `Country_Code`, `1960`, `1961`, `1962` |
| [africa-gdp-per-capita-growth-annual-percentage](https://huggingface.co/datasets/electricsheepafrica/africa-gdp-per-capita-growth-annual-percentage) | 106.61 | Africa Gdp Per Capita Growth Annual Percentage \| Africa (World Bank) Size category: n<1K - Formats: csv - Sector: economics_finance - Engineered by Electric... | `split`, `Country_Name`, `Country_Code`, `1960`, `1961`, `1962` |
| [Adult-census-income](https://huggingface.co/datasets/Snap997/Adult-census-income) | 104.24 | Snap997/Adult-census-income dataset hosted on Hugging Face and contributed by the HF Datasets community | **`num__capital.gain`**, **`num__capital.loss`**, **`income`**, `split`, `num__age`, `num__fnlwgt` |
| [adult-census-income](https://huggingface.co/datasets/AiresPucrs/adult-census-income) | 101.83 | Adult Census Income (Teeny-Tiny Castle) This dataset is part of a tutorial tied to the Teeny-Tiny Castle, an open-source repository containing&nbsp;education... | **`capital.gain`**, **`capital.loss`**, **`income`**, `split`, `age`, `workclass` |
| [census-income](https://huggingface.co/datasets/cestwc/census-income) | 100.23 | Dataset Card for Census Income (Adult) This dataset is a precise version of Adult or Census Income. This dataset from UCI somehow happens to occupy two links... | **`capital-gain`**, **`capital-loss`**, **`income`**, `split`, `age`, `workclass` |
| [adult](https://huggingface.co/datasets/mstz/adult) | 97.52 | Adult The Adult dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Configurations... | **`capital_gain`**, **`capital_loss`**, `split`, `age`, `education` |
| [adult_income](https://huggingface.co/datasets/ETdanR/adult_income) | 93.22 | Balanced Adult Dataset – Split Version This repository provides a balanced version of the UCI Adult (Census Income) dataset, split into training, validation,... | **`capital-gain`**, **`capital-loss`**, **`income`**, `split`, `age`, `workclass` |
| [life-expectancy-at-birthby-sex-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/life-expectancy-at-birthby-sex-for-african-countries) | 92.67 | Life Expectancy At Birthby Sex for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: health - Engineered by... | `split`, `Year`, `algeria_female`, `algeria_male`, `angola_female`, `angola_male` |
| [adult-census-income](https://huggingface.co/datasets/lotusbdr-9/adult-census-income) | 91.6 | Adult Census Income Dataset The following was retrieved from UCI machine learning repository. This data was extracted from the 1994 Census bureau database by... | **`capital.gain`**, **`capital.loss`**, **`income`**, `split`, `age`, `workclass` |
| [adult-census-income](https://huggingface.co/datasets/scikit-learn/adult-census-income) | 91.6 | Adult Census Income Dataset The following was retrieved from UCI machine learning repository. This data was extracted from the 1994 Census bureau database by... | **`capital.gain`**, **`capital.loss`**, **`income`**, `split`, `age`, `workclass` |
| [WorldHappinessIndex_InflationDataset](https://huggingface.co/datasets/AgraResearchLab/WorldHappinessIndex_InflationDataset) | 90.46 | World Happiness Index and Inflation Dataset 🌍📊 This dataset combines World Happiness Index (WHI) scores with inflation metrics across different countries fro... | **`GDP_per_Capita`**, **`Healthy_life_expectancy_at_birth`**, `split`, `Country`, `Year` |
| [GDP-Per-Capita_Gov-Expenditure_Trade](https://huggingface.co/datasets/tripathyShaswata/GDP-Per-Capita_Gov-Expenditure_Trade) | 86.69 | About Dataset Edit This dataset provides a comprehensive view of key macroeconomic indicators across various entities (countries or regions) over time. It in... | **`GDP_per_capita`**, **`Government_expenditure____of_GDP_`**, `split`, `Entity`, `Code` |
| [insurance-campaign-data](https://huggingface.co/datasets/nprak26/insurance-campaign-data) | 85.72 | Key Features Primary Research Focus: Age vs Income correlation Occupation, Household size Marital Status Dataset Highlights Dataset shape: (15000, 61) Number... | **`income`**, **`household_size`**, **`local_income_growth_rate`**, `split`, `customer_id`, `age` |
| [life-expectancy-at-age-60by-sex-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/life-expectancy-at-age-60by-sex-for-african-countries) | 81.0 | Life Expectancy At Age 60 by Sex for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: health - Engineered... | `split`, `Year`, `algeria_female`, `algeria_male`, `angola_female`, `angola_male` |
| [folktables-acs-income](https://huggingface.co/datasets/birkhoffg/folktables-acs-income) | 65.36 | Dataset Card for "folktables-acs-income" More Information needed | `split`, `AGEP`, `COW`, `SCHL`, `MAR`, `OCCP` |
| [entrepreneurial-readiness](https://huggingface.co/datasets/A-keven/entrepreneurial-readiness) | 63.22 | {"Saving amount":1000,"monthly income":3000,"monthly bills":2000,"Monthly entertainment":300,"Sales Skills":4,"Age":23,"Dependents":1,"Assets":1500,"Risk lev... | **`Monthly_income`**, `split`, `Saving_amount`, `Monthly_bills` |
| [Income](https://huggingface.co/datasets/Crodymi/Income) | 60.83 | Crodymi/Income dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [income](https://huggingface.co/datasets/rahulisivaram5/income) | 60.83 | rahulisivaram5/income dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [Adult-Income-Alpaca](https://huggingface.co/datasets/diabolic6045/Adult-Income-Alpaca) | 59.24 | diabolic6045/Adult-Income-Alpaca dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `output`, `input`, `instruction` |
| [Adult-Income-Alpaca](https://huggingface.co/datasets/Arindam0231/Adult-Income-Alpaca) | 59.24 | Arindam0231/Adult-Income-Alpaca dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `output`, `input`, `instruction` |
| [Adult-Income-Json](https://huggingface.co/datasets/diabolic6045/Adult-Income-Json) | 59.24 | diabolic6045/Adult-Income-Json dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `instruction`, `input`, `output` |
| [indian-income-tax-filing-preference-dataset-prep-small](https://huggingface.co/datasets/transitionGap/indian-income-tax-filing-preference-dataset-prep-small) | 55.72 | transitionGap/indian-income-tax-filing-preference-dataset-prep-small dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `response`, `helpfulness`, `correctness`, `coherence`, `complexity` |
| [Indian-Income-Tax-Returns](https://huggingface.co/datasets/AgamiAI/Indian-Income-Tax-Returns) | 55.23 | Indian Income Tax Return Synthetic Dataset A fully synthetic, high-fidelity dataset of Indian Income Tax Return forms (ITR-4, ITR-5, and ITR-6). Designed to... | `split`, `pan`, `acknowledgement_number`, `name`, `address`, `area` |
| [nbfi](https://huggingface.co/datasets/mstz/nbfi) | 54.31 | NBFI The NBFI dataset from the Kaggle. Client default prediction. Configuration Task Description default Binary classification Has the client defaulted? Usag... | **`income`**, **`income_type`**, `split`, `owns_a_car`, `owns_a_bike` |
| [pums](https://huggingface.co/datasets/mstz/pums) | 53.3 | Pums The Pums dataset from the UCI repository. U.S.A. Census dataset, classify the income of the individual. Configurations and tasks Configuration Task pums... | *(no variables indexed in ES metadata)* |
| [adult-fairness](https://huggingface.co/datasets/kuldeepbishnoi29/adult-fairness) | 50.99 | adult-fairness Adult Income dataset preprocessed for fairness ML experiments (DRO vs Naive). Predicts income >$50K with gender as protected attribute. Datase... | `split`, `protected_col`, `label_col`, `feature_cols`, `numeric_cols`, `categorical_cols` |
| [africa-income-share-held-by-lowest-20-percentage](https://huggingface.co/datasets/electricsheepafrica/africa-income-share-held-by-lowest-20-percentage) | 47.39 | Africa Income Share Held by Lowest 20 Percentage \| Africa (World Bank) Size category: n<1K - Formats: csv - Sector: economics_finance - Engineered by Electri... | `split`, `Country_Name`, `Country_Code`, `1960`, `1961`, `1962` |
| [average-income-of-small-scale-food-producers-ppp-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/average-income-of-small-scale-food-producers-ppp-for-african-countries) | 46.6 | Average Income of Small Scale Food Producers Ppp for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: heal... | `split`, `Date`, `Benin`, `Burkina_Faso`, `Cameroon`, `Ethiopia` |
| [average-income-of-large-scale-food-producers-ppp-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/average-income-of-large-scale-food-producers-ppp-for-african-countries) | 46.6 | Average Income of Large Scale Food Producers Ppp for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: heal... | `split`, `Date`, `Benin`, `Burkina_Faso`, `Cameroon`, `Ethiopia` |
| [medicaid-and-chip-eligibility-levels](https://huggingface.co/datasets/HHS-Official/medicaid-and-chip-eligibility-levels) | 45.6 | Medicaid and CHIP Eligibility Levels Description The following table provides eligibility levels in each state for key coverage groups that use Modified Adju... | **`Parent_Caretaker_Income_Standard`**, `split`, `State`, `Notes` |
| [muskV2](https://huggingface.co/datasets/mstz/muskV2) | 44.91 | Musk The Musk dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Configurations an... | *(no variables indexed in ES metadata)* |
| [musk](https://huggingface.co/datasets/mstz/musk) | 44.24 | Musk The Musk dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Configurations an... | `split`, `ray_0`, `ray_1`, `ray_2`, `ray_3`, `ray_4` |
| [musk](https://huggingface.co/datasets/bhamedani/musk) | 44.24 | Musk The Musk dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Configurations an... | `split`, `ray_0`, `ray_1`, `ray_2`, `ray_3`, `ray_4` |
| [blood](https://huggingface.co/datasets/mstz/blood) | 42.99 | Blood The Blood Transfusion dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Con... | `split`, `months_since_last_donation`, `total_donation`, `total_blood_donated_in_cc`, `has_donated_last_month` |
| [caprae_capital](https://huggingface.co/datasets/tarunK222/caprae_capital) | 42.38 | 🏠 Caprae Capital Housing Dataset This dataset contains housing data including: Geographic coordinates (longitude, latitude) Median house values Median income... | *(no variables indexed in ES metadata)* |
| [ACOUSLIC-AI](https://huggingface.co/datasets/MedOtter/ACOUSLIC-AI) | 38.52 | ACOUSLIC-AI Dataset Dataset Description ACOUSLIC-AI (Abdominal Circumference Operator-agnostic UltraSound measurement in Low-Income Countries) is a dataset f... | *(no variables indexed in ES metadata)* |
| [mashcantaad](https://huggingface.co/datasets/elortahor12/mashcantaad) | 38.38 | 🏠 Mortgage Advisor - Synthetic Dataset A synthetic dataset of 10,000 mortgage applicant profiles generated using Qwen2.5-0.5B-Instruct for training mortgage... | **`income`**, `split`, `text`, `label` |
| [mashcanta](https://huggingface.co/datasets/elortahor12/mashcanta) | 38.38 | 🏠 Mortgage Advisor - Synthetic Dataset A synthetic dataset of 10,000 mortgage applicant profiles generated using Qwen2.5-0.5B-Instruct for training mortgage... | **`income`**, `split`, `text`, `label` |
| [tourism-data](https://huggingface.co/datasets/singhina/tourism-data) | 38.38 | Tourism Package Prediction Dataset Dataset from Visit with Us project.Contains customer & interaction features for predicting purchase of the Wellness Touris... | **`MonthlyIncome`**, `split`, `Age`, `TypeofContact` |
| [us-housing-affordability-crisis](https://huggingface.co/datasets/lukeslp/us-housing-affordability-crisis) | 37.72 | US Housing Affordability Crisis by County 3,222 US counties: rent burden, income ratios, minimum wage hours needed 3,222 US counties with rent burden analysi... | `split`, `title`, `id`, `licenses`, `subtitle`, `description` |
| [entrepreneurial-readiness](https://huggingface.co/datasets/kirakayy/entrepreneurial-readiness) | 37.52 | Entrepreneurial Readiness (Simplified) Simplified, ML-ready dataset for exploring entrepreneurial readiness from a few core money/skill features. Columns sav... | **`monthly_income`**, `split`, `savings_amount`, `entertainment_spending` |
| [canadian-tax-law-qa](https://huggingface.co/datasets/Christine-HiAiPerf/canadian-tax-law-qa) | 36.27 | Canadian Tax Law Q&A Dataset Dataset Description This dataset contains 11,311 question-answer pairs based on Canadian tax law, specifically the Income Tax Ac... | `split`, `text` |
| [banking-marketing](https://huggingface.co/datasets/mlkei4/banking-marketing) | 35.01 | About Dataset Context Term deposits are a major source of income for a bank. A term deposit is a cash investment held at a financial institution. Your money... | `split`, `age`, `job`, `marital`, `education`, `default` |
| [banking-marketing](https://huggingface.co/datasets/Andyrasika/banking-marketing) | 35.01 | About Dataset Context Term deposits are a major source of income for a bank. A term deposit is a cash investment held at a financial institution. Your money... | `split`, `age`, `job`, `marital`, `education`, `default` |
| [banking-marketing](https://huggingface.co/datasets/Dessalegn/banking-marketing) | 35.01 | About Dataset Context Term deposits are a major source of income for a bank. A term deposit is a cash investment held at a financial institution. Your money... | `split`, `age`, `job`, `marital`, `education`, `default` |
| [CreditCardRisk](https://huggingface.co/datasets/saifhmb/CreditCardRisk) | 34.62 | Dataset Card for CreditCardRisk Dataset Dataset Summary The CreditCardRisk Dataset is an English Language dataset containing 2455 entries of customer informa... | **`INCOME`**, `split`, `ID`, `AGE` |
| [dro-vs-naive-datasets](https://huggingface.co/datasets/kuldeepbishnoi29/dro-vs-naive-datasets) | 34.01 | DRO vs Naive Datasets This repository contains preprocessed datasets for comparing Distributionally Robust Optimization (DRO) vs. Naive/Standard ML approache... | *(no variables indexed in ES metadata)* |
| [financial_statements](https://huggingface.co/datasets/MudassirFayaz/financial_statements) | 33.09 | Financial Statements Dataset for FinGPT Fine-Tuning Overview This dataset contains 3000 records, specifically designed for fine-tuning a FinGPT model to gene... | `split`, `output`, `input` |
| [testingdatasetcards](https://huggingface.co/datasets/mariakmurphy55/testingdatasetcards) | 26.99 | Dataset Card for Testingdatasetcards Very Simple Multiple Linear Regression Dataset Dataset Details Dataset Description Curated by: HUSSAIN NASIR KHAN (Kaggl... | `split`, `reviewerID`, `asin`, `reviewerName`, `helpful`, `reviewText` |
| [ml-pred-anonymized](https://huggingface.co/datasets/Mor11/ml-pred-anonymized) | 24.72 | Ghana NHIS EHR Claims Dataset Dataset Description This dataset contains anonymized administrative claims data from a healthcare facility participating in Gha... | *(no variables indexed in ES metadata)* |
| [pageman](https://huggingface.co/datasets/pageman/pageman) | 22.52 | Philippine Fisheries Weather Disruption & GCash Payout Analysis Comprehensive Research Report (2015-2025) Analysis Completed: November 24, 2025 Target Popula... | *(no variables indexed in ES metadata)* |
| [lung_sarg_nsclc_radiogenomics](https://huggingface.co/datasets/radiogenomics/lung_sarg_nsclc_radiogenomics) | 21.72 | Lung-SARG nsclc_radiogenomics collection Lung-SARG is a fully open-source and local-first platform that improves how communities collaborate on open data to... | `split`, `patient_id`, `patient_affiliation`, `age_at_histological_diagnosis`, `weight_lbs`, `gender` |
| [readme_2](https://huggingface.co/datasets/reefzehavi/readme_2) | 21.72 | Assignment 2: Classification, Regression & Clustering Student Name: Reef Zehavi Date: November 23, 2025 1. Overview In this assignment, I applied various Mac... | `split`, `company_name`, `status_label`, `year`, `X1`, `X2` |
| [fairness_benchmark_data_HNM](https://huggingface.co/datasets/Omarrran/fairness_benchmark_data_HNM) | 21.72 | What You Can Do With This Data: Test for algorithmic bias - Compare model performance across demographic groups Evaluate name-based biases - Test if your sys... | *(no variables indexed in ES metadata)* |
| [dataset-electoral](https://huggingface.co/datasets/GuillermoBarrio/dataset-electoral) | 21.72 | Electoral & Socioeconomic Dataset (Spain 2011-2019) - RAG Optimized Description / Descripción EN: This dataset contains unified electoral results and socioec... | `split`, `Elecciones`, `Secci_n`, `cod_ccaa`, `cod_prov`, `cod_mun` |
| [My.Theresa.Product.prices.United.Kingdom](https://huggingface.co/datasets/DBQ/My.Theresa.Product.prices.United.Kingdom) | 20.97 | My Theresa web scraped data About the website My Theresa is a major player in the Ecommerce industry in EMEA, with a strong presence in the United Kingdom. T... | `split`, `website_name`, `competence_date`, `country_code`, `currency_code`, `brand` |
| [secure_retirement_dataset](https://huggingface.co/datasets/SivaMallikarjun/secure_retirement_dataset) | 20.97 | name: Secure Retirement Dataset license: cc-by-4.0 language: en description: \| This dataset contains 150 rows of synthetic data related to secure retirement... | `split`, `text` |
| [Dhoroni](https://huggingface.co/datasets/ciol-research/Dhoroni) | 20.97 | Dhoroni: Exploring Bengali Climate Change and Environmental Views with a Multi-Perspective News Dataset and Natural Language Processing Authors: Azmine Toush... | `split`, `text` |
| [payslips](https://huggingface.co/datasets/buthaya/payslips) | 20.97 | 🧾 Payslips DescriptionThis repository contains the Payslips dataset, introduced in the paper: _Training LayoutLM from Scratch for Efficient Named-Entity Reco... | `split`, `page_width`, `page_height`, `words`, `labels`, `actual_boxes` |
| [ocr-correction](https://huggingface.co/datasets/agentlans/ocr-correction) | 20.27 | OCR (Optical Character Recognition) Correction Dataset This dataset comprises OCR-corrected text samples from English books and newspapers sourced from the I... | `split`, `input`, `output` |
| [frechesTest_replication](https://huggingface.co/datasets/dvdijcke/frechesTest_replication) | 20.27 | Clean Data Directory for Replication Archive This directory contains only the data files that are actually used by the replication code. Directory Structure... | *(no variables indexed in ES metadata)* |
| [Gucci.Product.prices.Romania](https://huggingface.co/datasets/DBQ/Gucci.Product.prices.Romania) | 20.27 | Gucci web scraped data About the website Operating within the luxury fashion industry, Gucci marks its prominent presence in the EMEA region, specifically in... | `split`, `website_name`, `competence_date`, `country_code`, `currency_code`, `brand` |
| [cqadupstack-android-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-android-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-wordpress-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-wordpress-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [Hermes.Product.prices.South.Korea](https://huggingface.co/datasets/DBQ/Hermes.Product.prices.South.Korea) | 19.62 | Hermes web scraped data About the website The luxury retail industry in the Asia Pacific region, particularly in South Korea, has been witnessing significant... | `split`, `website_name`, `competence_date`, `country_code`, `currency_code`, `brand` |
| [signal1m-top-20-gen-queries](https://huggingface.co/datasets/income/signal1m-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [climate-fever-top-20-gen-queries](https://huggingface.co/datasets/income/climate-fever-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [nfcorpus-top-20-gen-queries](https://huggingface.co/datasets/income/nfcorpus-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-programmers-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-programmers-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [scidocs-top-20-gen-queries](https://huggingface.co/datasets/income/scidocs-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-gis-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-gis-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [bioasq-top-20-gen-queries](https://huggingface.co/datasets/income/bioasq-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [quora-top-20-gen-queries](https://huggingface.co/datasets/income/quora-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-gaming-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-gaming-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [dbpedia-entity-top-20-gen-queries](https://huggingface.co/datasets/income/dbpedia-entity-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [scifact-top-20-gen-queries](https://huggingface.co/datasets/income/scifact-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-mathematica-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-mathematica-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [slimpajama_labeled](https://huggingface.co/datasets/beccabai/slimpajama_labeled) | 19.62 | This is the dataset used in the paper Multi-Agent Collaborative Data Selection for Efficient LLM Pretraining. It is a labeled version of the SlimPajama-627B... | `split`, `id`, `content`, `meta` |
| [arguana-top-20-gen-queries](https://huggingface.co/datasets/income/arguana-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [fever-top-20-gen-queries](https://huggingface.co/datasets/income/fever-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [robust04-top-20-gen-queries](https://huggingface.co/datasets/income/robust04-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-stats-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-stats-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [webis-touche2020-top-20-gen-queries](https://huggingface.co/datasets/income/webis-touche2020-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [hotpotqa-top-20-gen-queries](https://huggingface.co/datasets/income/hotpotqa-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-tex-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-tex-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [trec-covid-top-20-gen-queries](https://huggingface.co/datasets/income/trec-covid-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [trec-news-top-20-gen-queries](https://huggingface.co/datasets/income/trec-news-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-english-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-english-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [nq-top-20-gen-queries](https://huggingface.co/datasets/income/nq-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-webmasters-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-webmasters-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-physics-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-physics-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [fiqa-top-20-gen-queries](https://huggingface.co/datasets/income/fiqa-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-unix-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-unix-top-20-gen-queries) | 19.62 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
- **`openml`**: *(unavailable: HTTP 404)*

### `croissant` — **2,028** matching datasets (showing top 100)

| Dataset | Score | Description | Relevant Variables / Fields |
|---|---:|---|---|
| [Replication Data for: The Association Between Income and Life Expectancy in the United States, 2001-2014](https://doi.org/10.7910/DVN/VVW76J) | 182.14 | This dataset contains replication files for "The Association Between Income and Life Expectancy in the United States, 2001-2014" by Augustin Bergeron, Raj Ch... | **`Table1:100MostPopulatedCommutingZones,RankedbyAverageBottomQuartileLifeExpectancy`**, **`incomecorr_M`**, **`incomecorr_F`**, **`czN_le_IncomeControl`**, **`rho_M_le_IncomeControl`**, **`rho_F_le_IncomeControl`**, `cty`, `county_name`, `cz` |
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
| [Selected Per Capita Product and Income Series in Current and Chained Dollars](https://doi.org/10.7910/DVN/CG6LHR) | 124.13 | Data obtained from GDP and Personal Income, Bureau of Economic Analysis for 2015-2016. Connected to SDG indicator 8.1.1 - Annual growth rate of real GDP per... | *(no variables indexed in ES metadata)* |
| [AnanatEtAl_household_income_data](https://doi.org/10.7910/DVN/OEZJU7) | 124.1 | household income analysis file in stata format | **`hhincome`**, `stateno`, `seppctyrlag`, `ticpctyrlag` |
| [Demographic Indicators and Future Predictions of China, Hong Kong, Macao, and Taiwan: A Comparative Perspective](https://doi.org/10.7910/DVN/CBU8Y2) | 123.14 | The demographic indicators of the People’s Republic of China, Hong Kong, Macao, and Taiwan were compiled from (1) the World Bank United Nations (UN) Populati... | *(no variables indexed in ES metadata)* |
| [Example Dataset for R Package 'genderstat': Gender Disparities Across the Globe - Socio-Economic and Health Metrics](https://doi.org/10.7910/DVN/GZLYLI) | 122.02 | This dataset is a comprehensive resource for analyzing key socio-economic and health indicators related to gender across various countries worldwide. It serv... | **`female_life_expectancy`**, **`male_life_expectancy`**, **`expected_schooling_female`**, **`expected_schooling_male`**, **`female_mean_schooling`**, **`male_mean_schooling`**, `country`, `maternal_mortality_ratio`, `adolescent_birth_rate` |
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
| [Data on total life expectancy and annual deforestation rates for Ghana for the time period b1962 to 2011](https://doi.org/10.7910/DVN/TSRVKN) | 83.37 | This dataset contains data on total life expectancy and annual deforestation rates for Ghana for the time period b1962 to 2011 | `YEAR`, `lifeecpectancy(total)`, `Annualrateofdeforestation` |
| [Replication Data for: Declining US Life Expectancy: A First Look](https://doi.org/10.7910/DVN/HXNVTQ) | 82.24 | This dataset contains the raw data files and code to reproduce the results in the manuscript, "Declining US Life Expectancy: A First Look" | `age19`, `std`, `stdcount`, `tstdcount`, `stdwt` |
| [European Panel Data: Quality of Life, Governance, Economy, Education, and Health (2012&ndash;2017)](https://doi.org/10.7910/DVN/MTTFJR) | 81.15 | Data Description: The sample panel data consists of 181 observations, covering the period from 2012 to 2017, with annual data for 32 European countries. The... | *(no variables indexed in ES metadata)* |
| [Global 15 x 15 Minute Grids of the Downscaled GDP Based on the SRES B2 Scenario, 1990 and 2025](https://doi.org/10.7910/DVN/BT2C8T) | 80.03 | The Global 15x15 Minute Grids of the Downscaled GDP Based on the Special Report on Emissions Scenarios (SRES) B2 Scenario, 1990 and 2025, are geospatial dist... | *(no variables indexed in ES metadata)* |
| [Replication Data for: Declining United States Life Expectancy: A First Look](https://doi.org/10.7910/DVN/V5NBER) | 79.59 | Replication files and code to reproduce the tables and figures in: Harper S, Kaufman JS, Cooper RS. "Declining US Life Expectancy: A First Look", published i... | `age19`, `std`, `stdcount`, `tstdcount`, `stdwt` |
| [Replication data for: Understanding the Rise in Life Expectancy Inequality](https://doi.org/10.7910/DVN/SXOD39) | 78.59 | Dahl, Gordon B., Kreiner, Claus Thustrup, Nielsen, Torben Heien, and Serena, Benjamin Ly, (2024) “Understanding the Rise in Life Expectancy Inequality.” Revi... | *(no variables indexed in ES metadata)* |
| [Replication Data for: Education and voting Conservative: Evidence from a major schooling reform in Great Britain](https://doi.org/10.7910/DVN/YJMGPP) | 78.46 | Replication data and code for: "Education and voting Conservative: Evidence from a major schooling reform in Great Britain." | **`schooling`**, `min15`, `male`, `white` |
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
| [Replication Data for: Facing U.S. Extraterritorial Pressure: American Troops in Foreign Courts during the Cold War](https://doi.org/10.7910/DVN/XEMMCN) | 67.67 | This dataset includes information on how countries hosting American troops treated those troops who committed crimes: whether offending troops faced trial be... | `year`, `countrynme`, `ccode`, `cases`, `trials`, `trials_2` |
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
| [Consumption Expenditure Survey - 2003 Livelihood System of Rural Household Survey](https://doi.org/10.7910/DVN/26157) | 56.14 | 1) Measuring living standard of all households in the four sample villages using the state of the art consumption expenditure survey instrument (IRRI had nev... | *(no variables indexed in ES metadata)* |
| [Consumption Expenditure Survey - 2003 Livelihood System of Rural Household Survey](https://doi.org/10.7910/DVN/26627) | 56.14 | 1) Measuring living standard of all households in the four sample villages using the state of the art consumption expenditure survey instrument (IRRI had nev... | *(no variables indexed in ES metadata)* |
| [Impact of Human Capital and Remittances on Agricultural Productivity in Bangladesh](https://doi.org/10.7910/DVN/C3Y7XO) | 56.05 | This is the dataset file (.dta) containing all the variables used for the paper, “Impact of Human Capital and Remittances on Agricultural Productivity in Ban... | *(no variables indexed in ES metadata)* |
| [Demographic Change and Economic Growth in Asia](https://doi.org/10.7910/DVN/OAJQVC) | 55.94 | This paper examines the links between demographic change and economic growth in Asia during 1965-90. We show that the overall rate of population growth had l... | *(no variables indexed in ES metadata)* |
| [Willingness to Pay for Quality of Maize and Beans Using Experimental Auctions in Tanzania](https://doi.org/10.7910/DVN/RMB3GL) | 55.66 | The main aim of the survey and experiment were to elicit consumer willingness to pay (WTP) for different quality grades of maize and beans. The data includes... | `VariableName`, `VariableLabel`, `AnswerLabel`, `AnswerCode`, `VariableType`, `HH_ID` |
| [Technology, Income Distribution and Poverty in the Philippines](https://doi.org/10.7910/DVN/26320) | 55.28 | The study is based on village full enumeration field surveys. The main purpose of the study is to examine the changes in the structure of rural household inc... | *(no variables indexed in ES metadata)* |
| [Food Security Simulator &ndash; Papua New Guinea](https://doi.org/10.7910/DVN/B7IN6L) | 55.23 | The Food Security Simulator Papua New Guinea (FSS-PNG) is an innovative and easy-to-use, MS-Excel-based tool for assessing the potential short-term impacts o... | *(no variables indexed in ES metadata)* |
| [Food Security Simulator &ndash; Nigeria](https://doi.org/10.7910/DVN/WWMN6H) | 55.23 | The Food Security Simulator Nigeria (FSS-NGA) is an innovative and easy-to-use, MS-Excel-based tool for assessing the potential short-term impacts of food pr... | *(no variables indexed in ES metadata)* |
| [Food Security Simulator &ndash; Ethiopia](https://doi.org/10.7910/DVN/LVOLEP) | 55.23 | The Food Security Simulator Ethiopia (FSS-ETH) is an innovative and easy-to-use, MS-Excel-based tool for assessing the potential short-term impacts of food p... | *(no variables indexed in ES metadata)* |
| [Food Security Simulator &ndash; Malawi](https://doi.org/10.7910/DVN/YOWPV9) | 55.23 | The Food Security Simulator Malawi (FSS-MWI) is an innovative and easy-to-use, MS-Excel-based tool for assessing the potential short-term impacts of food pri... | *(no variables indexed in ES metadata)* |
| [Food Security Simulator &ndash; Kenya](https://doi.org/10.7910/DVN/NS1A7V) | 55.23 | The Food Security Simulator Kenya (FSS-KEN) is an innovative and easy-to-use, MS-Excel-based tool for assessing the potential short-term impacts of food pric... | *(no variables indexed in ES metadata)* |
| [Incarceration Population Data by State](https://doi.org/10.7910/DVN/KYMIHA) | 55.15 | Data was collected for each of the 50 states from the year 2019. For each state, the following information is given: total population, total White population... | *(no variables indexed in ES metadata)* |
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
| [Contagious Republicanism in Louisiana, 1964-2014](https://doi.org/10.7910/DVN/XQY6CZ) | 50.47 | These data include annual parish registration data for Louisiana from 1966-2014. Reported in these data are the proportion of registered voters identifying a... | `zip`, `year`, `fips`, `pid7`, `eastCent`, `northCent` |

---

## Join Keys & Cross-File Linkage Status (Space & Time)

- **Source Datasets Referenced (7):** `B6ULET`, `TPZ0OA`, `WorldHappinessIndex_InflationDataset`, `life-expectancy`, `us-state-life-expectancy-by-sex-2020`, `uci-adult-income`, `uci-census-income-94`
- **Exact Shared Spatial Join Keys:** `Census tract 2010 ID` (in 2 dataset(s)), `County Name` (in 2 dataset(s)), `Does the tract have at least 35 acres in it?` (in 2 dataset(s)), `Is there at least one abandoned mine in this census tract?` (in 2 dataset(s)), `Names of Tribal areas within Census tract` (in 2 dataset(s)), `Percentage of tract that is disadvantaged by area` (in 2 dataset(s)), `State/Territory` (in 2 dataset(s)), `Tract experienced historic underinvestment` (in 2 dataset(s))
- **Exact Shared Temporal Join Keys:** **None detected** — verify that observation years/survey waves align before joining.
- **Per-Dataset Available Space/Time Keys (all join possibilities):**
  - `B6ULET`: `Census tract 2010 ID` (spatial), `County Name` (spatial), `Does the tract have at least 35 acres in it?` (spatial), `Is there at least one abandoned mine in this census tract?` (spatial), `Names of Tribal areas within Census tract` (spatial), `Percentage of tract that is disadvantaged by area` (spatial), `State/Territory` (spatial), `Tract experienced historic underinvestment` (spatial)
  - `TPZ0OA`: `Census tract 2010 ID` (spatial), `County Name` (spatial), `Does the tract have at least 35 acres in it?` (spatial), `Is there at least one abandoned mine in this census tract?` (spatial), `Names of Tribal areas within Census tract` (spatial), `Percentage of tract that is disadvantaged by area` (spatial), `State/Territory` (spatial), `Tract experienced historic underinvestment` (spatial)
  - `WorldHappinessIndex_InflationDataset`: `Country` (spatial), `Year` (temporal), `Continent_Region` (spatial)
  - `life-expectancy`: `Country` (spatial), `Year` (temporal), `Year` (temporal), `Country` (spatial)
  - `us-state-life-expectancy-by-sex-2020`: `State` (spatial), `State` (spatial)
  - `uci-adult-income`: `native-country` (spatial), `native-country` (spatial)
  - `uci-census-income-94`: `full_or_part_time_employment_stat` (temporal), `region_of_previous_residence` (spatial), `state_of_previous_residence` (spatial), `live_in_this_house_1_year_ago` (temporal), `country_of_birth_father` (spatial), `country_of_birth_mother` (spatial), `country_of_birth_self` (spatial), `weeks_worked_in_year` (temporal), `year` (temporal), `full_or_part_time_employment_stat` (temporal)
- **Semantic / Cross-Name Join Key Candidates (GNN):** `Country` ↔ `Country` (spatial, sim=1.00); `Country` ↔ `Country` (spatial, sim=1.00); `year` ↔ `Year` (temporal, sim=1.00); `year` ↔ `Year` (temporal, sim=1.00); `Year` ↔ `year` (temporal, sim=1.00); `Year` ↔ `Year` (temporal, sim=1.00); `Year` ↔ `Year` (temporal, sim=1.00); `State/Territory` ↔ `State` (spatial, sim=0.92)

**To Do — Must Be Established Before Joining:**
- Whether geographic/census tract identifiers refer to the same boundaries and vintage.
- Whether the observations refer to comparable years.
- Whether the variables have compatible definitions.
- Whether the two records contain independent information or are derived from the same underlying source.
- *Note:* The fact that two datasets share a field name does not automatically make that field a valid join key.

---

## Semantic Integration & Join Compatibility Gates

> **Key Distinction:** High GNN semantic similarity measures *conceptual relatedness*, **not** technical join compatibility. Cross-file integration must pass all three strict gates below:

| Integration Gate | Status | Assessment & Required Action |
|---|---|---|
| **1. Strict Identifier Validation** | `CONDITIONAL_PASS` | 8 exact shared spatial key(s); 94 cross-name pair(s) evaluated below. |
| **2. Temporal Alignment** | `FAIL_NO_SHARED_TEMPORAL_KEY` | No exact shared temporal key across 7 datasets (query window: 2000–2026); align observation years/vintages before joining. |
| **3. Unit Compatibility** | `FAIL_UNIT_HARMONIZATION_REQUIRED` | Multiple incompatible units detected within the same domain (life expectancy: %, USD, years; income: %, USD) — normalize via QUDT/Pint before statistical modeling. |

### Semantic Similarity vs. Technical Join Compatibility

| Candidate Pair | Role | Semantic Similarity (GNN) | Technical Join Compatibility | Validation Detail |
|---|---|---:|---|---|
| `Country <-> Country` | `spatial` | 1.00 | `FAIL_NORMALIZATION_REQUIRED` | Same level (country) but representation/vintage mismatch (name_or_label/unspecified vs name_or_label/unspecified). |
| `Country <-> Country` | `spatial` | 1.00 | `FAIL_NORMALIZATION_REQUIRED` | Same level (country) but representation/vintage mismatch (name_or_label/unspecified vs name_or_label/unspecified). |
| `year <-> Year` | `temporal` | 1.00 | `CONDITIONAL_PASS` | Temporal fields; verify identical granularity (year/quarter/month) and survey wave alignment. |
| `year <-> Year` | `temporal` | 1.00 | `CONDITIONAL_PASS` | Temporal fields; verify identical granularity (year/quarter/month) and survey wave alignment. |
| `Year <-> year` | `temporal` | 1.00 | `CONDITIONAL_PASS` | Temporal fields; verify identical granularity (year/quarter/month) and survey wave alignment. |
| `Year <-> Year` | `temporal` | 1.00 | `CONDITIONAL_PASS` | Temporal fields; verify identical granularity (year/quarter/month) and survey wave alignment. |
| `Year <-> Year` | `temporal` | 1.00 | `CONDITIONAL_PASS` | Temporal fields; verify identical granularity (year/quarter/month) and survey wave alignment. |
| `State/Territory <-> State` | `spatial` | 0.92 | `FAIL_NORMALIZATION_REQUIRED` | Same level (state_province) but representation/vintage mismatch (name_or_label/unspecified vs name_or_label/unspecified). |
| `State/Territory <-> State` | `spatial` | 0.92 | `FAIL_NORMALIZATION_REQUIRED` | Same level (state_province) but representation/vintage mismatch (name_or_label/unspecified vs name_or_label/unspecified). |
| `native-country <-> Country` | `spatial` | 0.91 | `FAIL_NORMALIZATION_REQUIRED` | Same level (country) but representation/vintage mismatch (name_or_label/unspecified vs name_or_label/unspecified). |

---

## Initial Join-Key Detection & Variable Taxonomy

To prevent false cross-file linkage, initial join-key detection separates candidate structural fields into five distinct classes:

| Category | Join-Key Suitability | Detected Variables | Recommended Handling |
|---|---|---|---|
| **1. Entity identifiers** | Primary join-key candidate | `Census tract 2010 ID`, `Year`, `full_or_part_time_employment_stat`, `live_in_this_house_1_year_ago`, `weeks_worked_in_year` | Verify identical coding standard, vintage, and 1-to-1 cardinality. |
| **2. Geographic attributes** | Requires normalization | `County Name`, `Does the tract have at least 35 acres in it?`, `Is there at least one abandoned mine in this census tract?`, `Percentage of tract that is disadvantaged by area`, `State/Territory`, `Tract experienced historic underinvestment`, `State`, `Country` *(+5 more)* | Standardize labels to ISO 3166 / FIPS codes before joining. |
| **3. Geographic classifications** | **Not a 1-to-1 join key** | `Names of Tribal areas within Census tract`, `region_of_previous_residence`, `Continent_Region` | Use only for stratification, filtering, or many-to-many grouping. |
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
| `Country` ↔ `Country` | 1.00 | `country` ↔ `country` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (country); verify identical ISO 3166-1 (alpha-2 / alpha-3 / numeric) coding and temporal validity. |
| `State/Territory` ↔ `State` | 0.92 | `state_province` ↔ `state_province` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (state_province); verify identical US State FIPS (2-digit) / ISO 3166-2 coding and temporal validity. |
| `native-country` ↔ `Country` | 0.91 | `country` ↔ `country` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (country); verify identical ISO 3166-1 (alpha-2 / alpha-3 / numeric) coding and temporal validity. |
| `country_of_birth_self` ↔ `Country` | 0.91 | `country` ↔ `country` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (country); verify identical ISO 3166-1 (alpha-2 / alpha-3 / numeric) coding and temporal validity. |
| `country_of_birth_mother` ↔ `Country` | 0.89 | `country` ↔ `country` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (country); verify identical ISO 3166-1 (alpha-2 / alpha-3 / numeric) coding and temporal validity. |
| `State/Territory` ↔ `Country` | 0.89 | `state_province` ↔ `country` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (state_province vs country) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |
| `Country` ↔ `Continent_Region` | 0.88 | `country` ↔ `state_province` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (country vs state_province) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |
| `country_of_birth_father` ↔ `Country` | 0.88 | `country` ↔ `country` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (country); verify identical ISO 3166-1 (alpha-2 / alpha-3 / numeric) coding and temporal validity. |
| `state_of_previous_residence` ↔ `State` | 0.87 | `state_province` ↔ `state_province` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (state_province); verify identical US State FIPS (2-digit) / ISO 3166-2 coding and temporal validity. |
| `County Name` ↔ `Country` | 0.87 | `county_municipality` ↔ `country` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (county_municipality vs country) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |
| `State/Territory` ↔ `state_of_previous_residence` | 0.85 | `state_province` ↔ `state_province` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (state_province); verify identical US State FIPS (2-digit) / ISO 3166-2 coding and temporal validity. |
| `State` ↔ `Country` | 0.85 | `state_province` ↔ `country` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (state_province vs country) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |

### Temporal Validity Warnings for Geographical Entities
- Query window (2000–2026) crosses census boundary revision year(s) 2010, 2020: Census tract GEOIDs and county/state boundaries may split, merge, or change codes across vintages.
- Country-level entities require temporal validity checks against ISO 3166-1/3166-3 historical changes (e.g., country splits, mergers, or name changes across the observation period).


---

## SSSOM (Simple Standard for Sharing Ontological Mappings)

Exported **34** candidate mappings in [SSSOM](https://mapping-commons.github.io/sssom/) format (`skos:exactMatch` >= 0.90, `skos:closeMatch` >= 0.80, `skos:relatedMatch` < 0.80; GNN predictions use dedicated `cdif:GraphNeuralNetworkPredictionMatching`, reserving `semapv:LexicalMatching` strictly for lexical algorithms).

- **Review Status Convention:** Structured `review_status` (`unreviewed` | `accepted` | `rejected`) + `reviewer_id` (ORCID upon expert curation).
- **Confidence Calibration:** Raw `similarity_score` is preserved; `confidence` remains blank (`uncalibrated_pending_independent_expert_evaluation`) until calibrated against an independent expert-annotated benchmark.
- **Evidence References:** Each mapping records `source_evidence` (source DOI/URL and variable definition) to disambiguate terms such as `GDP`, `income`, and `mortality`.

| Subject Label | Predicate | Object Label / Target | Raw Sim | Review Status | Justification | Evidence Reference |
|---|---|---|---:|---|---|---|
| `Life expectancy (years)` | `skos:relatedMatch` | `life_expectancy` | 0.733 | `unreviewed` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/B6ULET \| Average number of years a person is expected to live |
| `Low life expectancy (percentile)` | `skos:relatedMatch` | `low_life_expectancy_percentile` | 0.730 | `unreviewed` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/B6ULET \| The percentile rank of an area based on low life exp |
| `Median household income as a percent of area median income` | `skos:relatedMatch` | `median_household_income_percent_ami` | 0.718 | `unreviewed` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/TPZ0OA \| Median household income expressed as a percentage of |
| `Adjusted percent of individuals below 200% Federal Poverty Line` | `skos:relatedMatch` | `adjusted_percent_below_200_fpl` | 0.704 | `unreviewed` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/B6ULET \| Adjusted percentage of the population living below 2 |
| `Percent of individuals below 200% Federal Poverty Line` | `skos:relatedMatch` | `percent_below_200_fpl` | 0.693 | `unreviewed` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/B6ULET \| Percentage of the population living below 200% of th |
| `Median value ($) of owner-occupied housing units (percentile)` | `skos:relatedMatch` | `median_housing_value_percentile` | 0.692 | `unreviewed` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/B6ULET \| The percentile rank of median owner-occupied housing |
| `Median value ($) of owner-occupied housing units` | `skos:relatedMatch` | `median_housing_value` | 0.691 | `unreviewed` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/B6ULET \| The median market value of houses owned by the occup |
| `Percent of individuals < 100% Federal Poverty Line (percentile)` | `skos:relatedMatch` | `percent_below_100_fpl_percentile` | 0.691 | `unreviewed` | `cdif:GraphNeuralNetworkPredictionMatching` | https://doi.org/10.7910/DVN/B6ULET \| The percentile rank of the percentage of individuals |
| `Income_composition_of_resources` | `skos:relatedMatch` | `income_composition_of_resources` | 0.705 | `unreviewed` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/Deydeyi/life-expectancy \| Economic indicator representing |
| `capital_losses` | `skos:relatedMatch` | `capital_losses` | 0.677 | `unreviewed` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-census-income-94 \| Financial losses from the sale |
| `capital_gains` | `skos:relatedMatch` | `capital_gains` | 0.675 | `unreviewed` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-census-income-94 \| Financial gains from the sale  |
| `LE` | `skos:relatedMatch` | `life_expectancy` | 0.672 | `unreviewed` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020 \| Life  |
| `income` | `skos:relatedMatch` | `annual_income` | 0.668 | `unreviewed` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-census-income-94 \| Annual income level of the ind |
| `capital-loss` | `skos:relatedMatch` | `capital_loss` | 0.662 | `unreviewed` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/jlh/uci-adult-income \| Financial losses from capital asse |
| `Total_expenditure` | `skos:relatedMatch` | `total_expenditure` | 0.654 | `unreviewed` | `cdif:GraphNeuralNetworkPredictionMatching` | https://huggingface.co/datasets/Deydeyi/life-expectancy \| Total amount of money spent on  |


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
