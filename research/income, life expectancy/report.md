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
- **Datasets from Hugging Face:** 82
- **Total datasets in scope:** 1,355 (11,585 variables)
- **Suitable cross-domain datasets** (bridge score >= 0.55): **5**
- **Per-domain dataset coverage:**
  - **income**: 536 datasets
  - **life expectancy**: 1,196 datasets
- **All suitable datasets (5):**
  - [Climate and Economic Justice Screening Tool (CEJST)](https://doi.org/10.7910/DVN/B6ULET)
  - [Extracted Data From: Climate and Economic Justice Screening Tool 1.0](https://doi.org/10.7910/DVN/TPZ0OA)
  - [us-state-life-expectancy-by-sex-2020 (Hugging Face)](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020)
  - [life-expectancy (Hugging Face)](https://huggingface.co/datasets/Deydeyi/life-expectancy)
  - [WorldHappinessIndex_InflationDataset (Hugging Face)](https://huggingface.co/datasets/AgraResearchLab/WorldHappinessIndex_InflationDataset)

---

# Interdisciplinary Research Report: Income $\rightarrow$ Life Expectancy
**Analysis Framework:** GNN-derived bridging variables (codata/cdif-leppard)

---

### 1. Multi-Hop Pathways (income $\rightarrow$ life expectancy)
The GNN identifies three primary mechanical pathways through which income translates into biological longevity. Instead of a direct linear correlation, the data suggests these intermediate "hops":

*   **The Poverty Trap Pathway (Absolute Thresholds):**
    $\text{Income} \rightarrow \text{Percent below 200\% FPL} \rightarrow \text{Low Life Expectancy (Percentile)} \rightarrow \text{Life Expectancy}$
    This pathway highlights a non-linear relationship where crossing specific federal poverty thresholds triggers a sharp decline in life expectancy, likely due to acute barriers to nutrition and basic healthcare.

*   **The Asset-Stability Pathway (Wealth Accumulation):**
    $\text{Income} \rightarrow \text{Median Housing Value (USD/Percentile)} \rightarrow \text{Adult Mortality} \rightarrow \text{Life Expectancy}$
    This suggests that income is not merely about cash flow, but about the conversion of income into home equity (assets). Housing value serves as a proxy for neighborhood stability, environmental quality, and psychological security, which reduces adult mortality.

*   **The Macro-Economic Pathway (Systemic Capacity):**
    $\text{Income (Aggregate)} \rightarrow \text{GDP [USD]} \rightarrow \text{Healthy Life Expectancy at Birth} \rightarrow \text{Life Expectancy}$
    This hop links individual income domains to systemic health infrastructure. High GDP correlates with public health investments, which shifts the needle from mere "life expectancy" to "healthy life expectancy" (compression of morbidity).

---

### 2. Testable Cross-Domain Hypotheses

*   **Hypothesis 1 (The Asset Buffer Effect):** Controlling for current annual income, individuals in the top quartile of *owner-occupied housing value* will exhibit lower *adult mortality* rates than those in the bottom quartile, suggesting that accumulated wealth provides a biological buffer against life-expectancy decay.
*   **Hypothesis 2 (The Poverty Threshold Nonlinearity):** The negative impact of income on life expectancy is significantly more pronounced when crossing the *200% Federal Poverty Line* threshold than when moving between income deciles above that threshold.
*   **Hypothesis 3 (Healthy Life Expectancy Gap):** In regions with high *GDP* but high *percentiles of low life expectancy*, the gap between "Life Expectancy" and "Healthy Life Expectancy at Birth" will be wider, indicating systemic income inequality is eroding the quality of lived years despite macro-economic growth.

---

### 3. Likely Confounders & Missing Covariates

To avoid spurious correlations or collider bias, the following must be controlled:

*   **Environmental Toxins (Spatial Confounder):** Housing value and poverty often cluster geographically. Air quality, lead exposure, and "food deserts" may be the actual causal drivers of life expectancy, rather than the income/housing value itself.
*   **Healthcare Access/Insurance Status (Mediator/Confounder):** The link between income and life expectancy is heavily mediated by insurance coverage. Without controlling for this, we may misattribute "income" as the cause when "access to preventative care" is the mechanism.
*   **Education Level (Common Cause):** Education typically drives both higher income and healthier lifestyle choices (smoking, diet), potentially creating a spurious link between income and longevity.
*   **Age-Standardization (Collider Bias):** If the datasets mix regions with vastly different demographic age structures, "Adult Mortality" may be skewed.

---

### 4. Reusable Datasets
The following sources are identified as high-bridge anchors for further empirical validation:

| Variable Focus | Source / DOI / URL |
| :--- | :--- |
| **Poverty & Housing** | [https://doi.org/10.7910/DVN/B6ULET](https://doi.org/10.7910/DVN/B6ULET) |
| **Area Median Income** | [https://doi.org/10.7910/DVN/TPZ0OA](https://doi.org/10.7910/DVN/TPZ0OA) |
| **US State Life Exp** | [https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020) |
| **Global Mortality/GDP** | [https://huggingface.co/datasets/Deydeyi/life-expectancy](https://huggingface.co/datasets/Deydeyi/life-expectancy) |
| **Healthy Life Exp** | [https://huggingface.co/datasets/AgraResearchLab/WorldHappinessIndex_InflationDataset](https://huggingface.co/datasets/AgraResearchLab/WorldHappinessIndex_InflationDataset) |
---

## External Repository Discovery (Elasticsearch: `http://10.147.18.186:9201`)


### `dataverse` — **1** matching datasets (showing top 1)

| Dataset | Score | Description | Relevant Variables / Fields |
|---|---:|---|---|
| [Een fysisch anthropologisch onderzoek van begravenen bij het Minderbroedersklooster te Dordrecht, circa 1275-1572 AD](https://doi.org/10.17026/DANS-XA5-R4HY) | 61.51 | Remains of 316 burials that were excavated from the Late Medieval cemetery of the Franciscan Friary at Dordrecht (Province of South Holland) have been analys... | `fysisch anthropologisch onderzoek` |

### `huggingface` — **82** matching datasets (showing top 82)

| Dataset | Score | Description | Relevant Variables / Fields |
|---|---:|---|---|
| [Healthy-Life-Expectancy-At-Birth-Years-for-African-Countries](https://huggingface.co/datasets/electricsheepafrica/Healthy-Life-Expectancy-At-Birth-Years-for-African-Countries) | 205.03 | Healthy Life Expectancy At Birth Years for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: health - Engin... | `split`, `Year`, `Algeria`, `Angola`, `Benin`, `Botswana` |
| [us-state-life-expectancy-by-sex-2020](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020) | 174.73 | U.S. State Life Expectancy by Sex, 2020 Description The dataset presents life expectancy at birth estimates based on annual complete period life tables for e... | `split`, `State`, `Sex`, `LE`, `SE`, `Quartile` |
| [life-expectancy](https://huggingface.co/datasets/Deydeyi/life-expectancy) | 158.0 | Deydeyi/life-expectancy dataset hosted on Hugging Face and contributed by the HF Datasets community | **`Life_expectancy_`**, **`percentage_expenditure`**, **`Total_expenditure`**, **`Income_composition_of_resources`**, **`Schooling`**, `split`, `Country`, `Year` |
| [uci-census-income-94](https://huggingface.co/datasets/jlh/uci-census-income-94) | 123.3 | Dataset Card for "uci-census-income-94" More Information needed | **`capital_gains`**, **`capital_losses`**, **`detailed_household_and_family_stat`**, **`detailed_household_summary_in_household`**, **`income`**, `split`, `age`, `class_of_worker` |
| [uci-adult-income](https://huggingface.co/datasets/jlh/uci-adult-income) | 109.27 | Dataset Card for "uci-adult-income" More Information needed | **`capital-gain`**, **`capital-loss`**, **`income`**, `split`, `age`, `workclass` |
| [Adult-census-income](https://huggingface.co/datasets/Snap997/Adult-census-income) | 103.22 | Snap997/Adult-census-income dataset hosted on Hugging Face and contributed by the HF Datasets community | **`num__capital.gain`**, **`num__capital.loss`**, **`income`**, `split`, `num__age`, `num__fnlwgt` |
| [adult-census-income](https://huggingface.co/datasets/AiresPucrs/adult-census-income) | 100.79 | Adult Census Income (Teeny-Tiny Castle) This dataset is part of a tutorial tied to the Teeny-Tiny Castle, an open-source repository containing&nbsp;education... | **`capital.gain`**, **`capital.loss`**, **`income`**, `split`, `age`, `workclass` |
| [census-income](https://huggingface.co/datasets/cestwc/census-income) | 99.2 | Dataset Card for Census Income (Adult) This dataset is a precise version of Adult or Census Income. This dataset from UCI somehow happens to occupy two links... | **`capital-gain`**, **`capital-loss`**, **`income`**, `split`, `age`, `workclass` |
| [adult](https://huggingface.co/datasets/mstz/adult) | 96.28 | Adult The Adult dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Configurations... | **`capital_gain`**, **`capital_loss`**, `split`, `age`, `education` |
| [adult_income](https://huggingface.co/datasets/ETdanR/adult_income) | 92.33 | Balanced Adult Dataset – Split Version This repository provides a balanced version of the UCI Adult (Census Income) dataset, split into training, validation,... | **`capital-gain`**, **`capital-loss`**, **`income`**, `split`, `age`, `workclass` |
| [WorldHappinessIndex_InflationDataset](https://huggingface.co/datasets/AgraResearchLab/WorldHappinessIndex_InflationDataset) | 91.42 | World Happiness Index and Inflation Dataset 🌍📊 This dataset combines World Happiness Index (WHI) scores with inflation metrics across different countries fro... | **`GDP_per_Capita`**, **`Healthy_life_expectancy_at_birth`**, `split`, `Country`, `Year` |
| [life-expectancy-at-birthby-sex-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/life-expectancy-at-birthby-sex-for-african-countries) | 91.31 | Life Expectancy At Birthby Sex for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: health - Engineered by... | `split`, `Year`, `algeria_female`, `algeria_male`, `angola_female`, `angola_male` |
| [adult-census-income](https://huggingface.co/datasets/scikit-learn/adult-census-income) | 90.75 | Adult Census Income Dataset The following was retrieved from UCI machine learning repository. This data was extracted from the 1994 Census bureau database by... | **`capital.gain`**, **`capital.loss`**, **`income`**, `split`, `age`, `workclass` |
| [GDP-Per-Capita_Gov-Expenditure_Trade](https://huggingface.co/datasets/tripathyShaswata/GDP-Per-Capita_Gov-Expenditure_Trade) | 87.57 | About Dataset Edit This dataset provides a comprehensive view of key macroeconomic indicators across various entities (countries or regions) over time. It in... | **`GDP_per_capita`**, **`Government_expenditure____of_GDP_`**, `split`, `Entity`, `Code` |
| [insurance-campaign-data](https://huggingface.co/datasets/nprak26/insurance-campaign-data) | 85.08 | Key Features Primary Research Focus: Age vs Income correlation Occupation, Household size Marital Status Dataset Highlights Dataset shape: (15000, 61) Number... | **`income`**, **`household_size`**, **`local_income_growth_rate`**, `split`, `customer_id`, `age` |
| [life-expectancy-at-age-60by-sex-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/life-expectancy-at-age-60by-sex-for-african-countries) | 79.66 | Life Expectancy At Age 60 by Sex for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: health - Engineered... | `split`, `Year`, `algeria_female`, `algeria_male`, `angola_female`, `angola_male` |
| [folktables-acs-income](https://huggingface.co/datasets/birkhoffg/folktables-acs-income) | 64.27 | Dataset Card for "folktables-acs-income" More Information needed | `split`, `AGEP`, `COW`, `SCHL`, `MAR`, `OCCP` |
| [Income](https://huggingface.co/datasets/Crodymi/Income) | 59.79 | Crodymi/Income dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [income](https://huggingface.co/datasets/rahulisivaram5/income) | 59.79 | rahulisivaram5/income dataset hosted on Hugging Face and contributed by the HF Datasets community | *(no variables indexed in ES metadata)* |
| [Adult-Income-Alpaca](https://huggingface.co/datasets/diabolic6045/Adult-Income-Alpaca) | 58.22 | diabolic6045/Adult-Income-Alpaca dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `output`, `input`, `instruction` |
| [Adult-Income-Alpaca](https://huggingface.co/datasets/Arindam0231/Adult-Income-Alpaca) | 58.22 | Arindam0231/Adult-Income-Alpaca dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `output`, `input`, `instruction` |
| [Adult-Income-Json](https://huggingface.co/datasets/diabolic6045/Adult-Income-Json) | 58.22 | diabolic6045/Adult-Income-Json dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `instruction`, `input`, `output` |
| [indian-income-tax-filing-preference-dataset-prep-small](https://huggingface.co/datasets/transitionGap/indian-income-tax-filing-preference-dataset-prep-small) | 54.75 | transitionGap/indian-income-tax-filing-preference-dataset-prep-small dataset hosted on Hugging Face and contributed by the HF Datasets community | `split`, `response`, `helpfulness`, `correctness`, `coherence`, `complexity` |
| [nbfi](https://huggingface.co/datasets/mstz/nbfi) | 53.61 | NBFI The NBFI dataset from the Kaggle. Client default prediction. Configuration Task Description default Binary classification Has the client defaulted? Usag... | **`income`**, **`income_type`**, `split`, `owns_a_car`, `owns_a_bike` |
| [pums](https://huggingface.co/datasets/mstz/pums) | 52.36 | Pums The Pums dataset from the UCI repository. U.S.A. Census dataset, classify the income of the individual. Configurations and tasks Configuration Task pums... | *(no variables indexed in ES metadata)* |
| [average-income-of-small-scale-food-producers-ppp-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/average-income-of-small-scale-food-producers-ppp-for-african-countries) | 45.75 | Average Income of Small Scale Food Producers Ppp for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: heal... | `split`, `Date`, `Benin`, `Burkina_Faso`, `Cameroon`, `Ethiopia` |
| [average-income-of-large-scale-food-producers-ppp-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/average-income-of-large-scale-food-producers-ppp-for-african-countries) | 45.75 | Average Income of Large Scale Food Producers Ppp for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: heal... | `split`, `Date`, `Benin`, `Burkina_Faso`, `Cameroon`, `Ethiopia` |
| [medicaid-and-chip-eligibility-levels](https://huggingface.co/datasets/HHS-Official/medicaid-and-chip-eligibility-levels) | 44.75 | Medicaid and CHIP Eligibility Levels Description The following table provides eligibility levels in each state for key coverage groups that use Modified Adju... | **`Parent_Caretaker_Income_Standard`**, `split`, `State`, `Notes` |
| [muskV2](https://huggingface.co/datasets/mstz/muskV2) | 44.12 | Musk The Musk dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Configurations an... | *(no variables indexed in ES metadata)* |
| [musk](https://huggingface.co/datasets/mstz/musk) | 43.46 | Musk The Musk dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Configurations an... | `split`, `ray_0`, `ray_1`, `ray_2`, `ray_3`, `ray_4` |
| [blood](https://huggingface.co/datasets/mstz/blood) | 42.24 | Blood The Blood Transfusion dataset from the UCI ML repository. Census dataset including personal characteristic of a person, and their income threshold. Con... | `split`, `months_since_last_donation`, `total_donation`, `total_blood_donated_in_cc`, `has_donated_last_month` |
| [caprae_capital](https://huggingface.co/datasets/tarunK222/caprae_capital) | 41.7 | 🏠 Caprae Capital Housing Dataset This dataset contains housing data including: Geographic coordinates (longitude, latitude) Median house values Median income... | *(no variables indexed in ES metadata)* |
| [banking-marketing](https://huggingface.co/datasets/Andyrasika/banking-marketing) | 34.44 | About Dataset Context Term deposits are a major source of income for a bank. A term deposit is a cash investment held at a financial institution. Your money... | `split`, `age`, `job`, `marital`, `education`, `default` |
| [CreditCardRisk](https://huggingface.co/datasets/saifhmb/CreditCardRisk) | 34.03 | Dataset Card for CreditCardRisk Dataset Dataset Summary The CreditCardRisk Dataset is an English Language dataset containing 2455 entries of customer informa... | **`INCOME`**, `split`, `ID`, `AGE` |
| [financial_statements](https://huggingface.co/datasets/MudassirFayaz/financial_statements) | 32.18 | Financial Statements Dataset for FinGPT Fine-Tuning Overview This dataset contains 3000 records, specifically designed for fine-tuning a FinGPT model to gene... | `split`, `output`, `input` |
| [testingdatasetcards](https://huggingface.co/datasets/mariakmurphy55/testingdatasetcards) | 26.24 | Dataset Card for Testingdatasetcards Very Simple Multiple Linear Regression Dataset Dataset Details Dataset Description Curated by: HUSSAIN NASIR KHAN (Kaggl... | `split`, `reviewerID`, `asin`, `reviewerName`, `helpful`, `reviewText` |
| [increase-in-poverty-gap-due-to-household-health-ex-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/increase-in-poverty-gap-due-to-household-health-ex-for-african-countries) | 22.82 | Increase in Poverty Gap Due to Household Health Ex for African Countries \| Africa (World Health Organization) Size category: n<1K - Formats: csv - Sector: ec... | `split`, `Year`, `angola_rural`, `angola_urban`, `benin_rural`, `benin_urban` |
| [lung_sarg_nsclc_radiogenomics](https://huggingface.co/datasets/radiogenomics/lung_sarg_nsclc_radiogenomics) | 21.08 | Lung-SARG nsclc_radiogenomics collection Lung-SARG is a fully open-source and local-first platform that improves how communities collaborate on open data to... | `split`, `patient_id`, `patient_affiliation`, `age_at_histological_diagnosis`, `weight_lbs`, `gender` |
| [fairness_benchmark_data_HNM](https://huggingface.co/datasets/Omarrran/fairness_benchmark_data_HNM) | 21.08 | What You Can Do With This Data: Test for algorithmic bias - Compare model performance across demographic groups Evaluate name-based biases - Test if your sys... | *(no variables indexed in ES metadata)* |
| [My.Theresa.Product.prices.United.Kingdom](https://huggingface.co/datasets/DBQ/My.Theresa.Product.prices.United.Kingdom) | 20.35 | My Theresa web scraped data About the website My Theresa is a major player in the Ecommerce industry in EMEA, with a strong presence in the United Kingdom. T... | `split`, `website_name`, `competence_date`, `country_code`, `currency_code`, `brand` |
| [secure_retirement_dataset](https://huggingface.co/datasets/SivaMallikarjun/secure_retirement_dataset) | 20.35 | name: Secure Retirement Dataset license: cc-by-4.0 language: en description: \| This dataset contains 150 rows of synthetic data related to secure retirement... | `split`, `text` |
| [Dhoroni](https://huggingface.co/datasets/ciol-research/Dhoroni) | 20.35 | Dhoroni: Exploring Bengali Climate Change and Environmental Views with a Multi-Perspective News Dataset and Natural Language Processing Authors: Azmine Toush... | `split`, `text` |
| [payslips](https://huggingface.co/datasets/buthaya/payslips) | 20.35 | 🧾 Payslips DescriptionThis repository contains the Payslips dataset, introduced in the paper: _Training LayoutLM from Scratch for Efficient Named-Entity Reco... | `split`, `page_width`, `page_height`, `words`, `labels`, `actual_boxes` |
| [Gucci.Product.prices.Romania](https://huggingface.co/datasets/DBQ/Gucci.Product.prices.Romania) | 19.67 | Gucci web scraped data About the website Operating within the luxury fashion industry, Gucci marks its prominent presence in the EMEA region, specifically in... | `split`, `website_name`, `competence_date`, `country_code`, `currency_code`, `brand` |
| [ocr-correction](https://huggingface.co/datasets/agentlans/ocr-correction) | 19.67 | OCR (Optical Character Recognition) Correction Dataset This dataset comprises OCR-corrected text samples from English books and newspapers sourced from the I... | `split`, `input`, `output` |
| [frechesTest_replication](https://huggingface.co/datasets/dvdijcke/frechesTest_replication) | 19.67 | Clean Data Directory for Replication Archive This directory contains only the data files that are actually used by the replication code. Directory Structure... | *(no variables indexed in ES metadata)* |
| [nfcorpus-top-20-gen-queries](https://huggingface.co/datasets/income/nfcorpus-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-android-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-android-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [climate-fever-top-20-gen-queries](https://huggingface.co/datasets/income/climate-fever-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-programmers-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-programmers-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-wordpress-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-wordpress-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [Hermes.Product.prices.South.Korea](https://huggingface.co/datasets/DBQ/Hermes.Product.prices.South.Korea) | 19.03 | Hermes web scraped data About the website The luxury retail industry in the Asia Pacific region, particularly in South Korea, has been witnessing significant... | `split`, `website_name`, `competence_date`, `country_code`, `currency_code`, `brand` |
| [cqadupstack-mathematica-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-mathematica-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [slimpajama_labeled](https://huggingface.co/datasets/beccabai/slimpajama_labeled) | 19.03 | This is the dataset used in the paper Multi-Agent Collaborative Data Selection for Efficient LLM Pretraining. It is a labeled version of the SlimPajama-627B... | `split`, `id`, `content`, `meta` |
| [robust04-top-20-gen-queries](https://huggingface.co/datasets/income/robust04-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [webis-touche2020-top-20-gen-queries](https://huggingface.co/datasets/income/webis-touche2020-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [scifact-top-20-gen-queries](https://huggingface.co/datasets/income/scifact-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [dbpedia-entity-top-20-gen-queries](https://huggingface.co/datasets/income/dbpedia-entity-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-gaming-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-gaming-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [bioasq-top-20-gen-queries](https://huggingface.co/datasets/income/bioasq-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [quora-top-20-gen-queries](https://huggingface.co/datasets/income/quora-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [signal1m-top-20-gen-queries](https://huggingface.co/datasets/income/signal1m-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-gis-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-gis-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [scidocs-top-20-gen-queries](https://huggingface.co/datasets/income/scidocs-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [fever-top-20-gen-queries](https://huggingface.co/datasets/income/fever-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [trec-covid-top-20-gen-queries](https://huggingface.co/datasets/income/trec-covid-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [hotpotqa-top-20-gen-queries](https://huggingface.co/datasets/income/hotpotqa-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [arguana-top-20-gen-queries](https://huggingface.co/datasets/income/arguana-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-tex-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-tex-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [trec-news-top-20-gen-queries](https://huggingface.co/datasets/income/trec-news-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-stats-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-stats-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [nq-top-20-gen-queries](https://huggingface.co/datasets/income/nq-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [fiqa-top-20-gen-queries](https://huggingface.co/datasets/income/fiqa-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-english-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-english-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-physics-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-physics-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-unix-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-unix-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [cqadupstack-webmasters-top-20-gen-queries](https://huggingface.co/datasets/income/cqadupstack-webmasters-top-20-gen-queries) | 19.03 | NFCorpus: 20 generated queries (BEIR Benchmark) This HF dataset contains the top-20 synthetic queries generated for each passage in the above BEIR benchmark... | `split`, `id`, `queries` |
| [model_kd_llm](https://huggingface.co/datasets/Anon30241/model_kd_llm) | 18.75 | Enhancing XAI Narratives through Multi-Narrative Refinement and Knowledge Distillation Dataset Summary This collection of datasets has been developed for nar... | *(no variables indexed in ES metadata)* |
| [Prada.Product.prices.Hong.Kong](https://huggingface.co/datasets/DBQ/Prada.Product.prices.Hong.Kong) | 18.44 | Prada web scraped data About the website Prada operates in the high-end fashion industry in the Asia Pacific region, particularly in Hong Kong. This industry... | `split`, `website_name`, `competence_date`, `country_code`, `currency_code`, `brand` |
| [continuous-eligibility-for-medicaid-and-chip-cover](https://huggingface.co/datasets/HHS-Official/continuous-eligibility-for-medicaid-and-chip-cover) | 18.44 | Continuous Eligibility for Medicaid and CHIP Coverage Description States have the option to provide children with 12 months of continuous coverage through Me... | `split`, `State`, `CHIP`, `Medicaid`, `Exceptions` |
| [dqs-hypertension-in-adults-age-20-and-older-by-sel](https://huggingface.co/datasets/HHS-Official/dqs-hypertension-in-adults-age-20-and-older-by-sel) | 12.37 | DQS Hypertension in adults age 20 and older, by selected characteristics: United States. Description Data on hypertension in adults age 20 and older in the U... | `split`, `TOPIC`, `SUBTOPIC`, `SUBTOPIC_ID`, `CLASSIFICATION`, `CLASSIFICATION_ID` |
| [dqs-cholesterol-in-adults-age-20-and-older-by-sele](https://huggingface.co/datasets/HHS-Official/dqs-cholesterol-in-adults-age-20-and-older-by-sele) | 12.13 | DQS Cholesterol in adults age 20 and older, by selected characteristics: United States Description Data on cholesterol in adults age 20 and older in the Unit... | `split`, `TOPIC`, `SUBTOPIC`, `SUBTOPIC_ID`, `CLASSIFICATION`, `CLASSIFICATION_ID` |

---

## Join Keys & Cross-File Linkage Status (Space & Time)

- **Source Datasets Referenced (5):** `B6ULET`, `TPZ0OA`, `WorldHappinessIndex_InflationDataset`, `life-expectancy`, `us-state-life-expectancy-by-sex-2020`
- **Exact Shared Spatial Join Keys:** `Census tract 2010 ID` (in 2 dataset(s)), `County Name` (in 2 dataset(s)), `Does the tract have at least 35 acres in it?` (in 2 dataset(s)), `Is there at least one abandoned mine in this census tract?` (in 2 dataset(s)), `Names of Tribal areas within Census tract` (in 2 dataset(s)), `Percentage of tract that is disadvantaged by area` (in 2 dataset(s)), `State/Territory` (in 2 dataset(s)), `Tract experienced historic underinvestment` (in 2 dataset(s))
- **Exact Shared Temporal Join Keys:** **None detected** — verify that observation years/survey waves align before joining.
- **Per-Dataset Available Space/Time Keys (all join possibilities):**
  - `B6ULET`: `Census tract 2010 ID` (spatial), `County Name` (spatial), `Does the tract have at least 35 acres in it?` (spatial), `Is there at least one abandoned mine in this census tract?` (spatial), `Names of Tribal areas within Census tract` (spatial), `Percentage of tract that is disadvantaged by area` (spatial), `State/Territory` (spatial), `Tract experienced historic underinvestment` (spatial)
  - `TPZ0OA`: `Census tract 2010 ID` (spatial), `County Name` (spatial), `Does the tract have at least 35 acres in it?` (spatial), `Is there at least one abandoned mine in this census tract?` (spatial), `Names of Tribal areas within Census tract` (spatial), `Percentage of tract that is disadvantaged by area` (spatial), `State/Territory` (spatial), `Tract experienced historic underinvestment` (spatial)
  - `WorldHappinessIndex_InflationDataset`: `Country` (spatial), `Year` (temporal), `Continent_Region` (spatial)
  - `life-expectancy`: `Country` (spatial), `Year` (temporal)
  - `us-state-life-expectancy-by-sex-2020`: `State` (spatial)
- **Semantic / Cross-Name Join Key Candidates (GNN):** `Year` ↔ `Year` (temporal, sim=1.00); `Country` ↔ `Country` (spatial, sim=1.00); `State/Territory` ↔ `State` (spatial, sim=0.92); `State/Territory` ↔ `Country` (spatial, sim=0.89); `State/Territory` ↔ `Country` (spatial, sim=0.89); `Country` ↔ `Continent_Region` (spatial, sim=0.88); `County Name` ↔ `Country` (spatial, sim=0.87); `County Name` ↔ `Country` (spatial, sim=0.87)

**To Do — Must Be Established Before Joining:**
- Whether geographic/census tract identifiers refer to the same boundaries and vintage.
- Whether the observations refer to comparable years.
- Whether the variables have compatible definitions.
- Whether the two records contain independent information or are derived from the same underlying source.
- *Note:* The fact that two datasets share a field name does not automatically make that field a valid join key.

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
| `Country` | `country` | ISO 3166-1 (alpha-2 / alpha-3 / numeric) | name_or_label | unspecified |
| `Continent_Region` | `state_province` | US State FIPS (2-digit) / ISO 3166-2 | name_or_label | unspecified |

### Candidate Join Pair Validation (Semantic Similarity vs. Technical Validity)

| Candidate Pair | GNN Sim | Levels | Verdict | Valid Direct Key? | Required Harmonization Action |
|---|---:|---|---|---|---|
| `Country` ↔ `Country` | 1.00 | `country` ↔ `country` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (country); verify identical ISO 3166-1 (alpha-2 / alpha-3 / numeric) coding and temporal validity. |
| `State/Territory` ↔ `State` | 0.92 | `state_province` ↔ `state_province` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (state_province); verify identical US State FIPS (2-digit) / ISO 3166-2 coding and temporal validity. |
| `State/Territory` ↔ `Country` | 0.89 | `state_province` ↔ `country` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (state_province vs country) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |
| `Country` ↔ `Continent_Region` | 0.88 | `country` ↔ `state_province` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (country vs state_province) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |
| `County Name` ↔ `Country` | 0.87 | `county_municipality` ↔ `country` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (county_municipality vs country) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |
| `State` ↔ `Country` | 0.85 | `state_province` ↔ `country` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (state_province vs country) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |
| `State/Territory` ↔ `Continent_Region` | 0.83 | `state_province` ↔ `state_province` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (state_province); verify identical US State FIPS (2-digit) / ISO 3166-2 coding and temporal validity. |
| `County Name` ↔ `State` | 0.83 | `county_municipality` ↔ `state_province` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (county_municipality vs state_province) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |
| `County Name` ↔ `Continent_Region` | 0.81 | `county_municipality` ↔ `state_province` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (county_municipality vs state_province) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |
| `State` ↔ `Continent_Region` | 0.80 | `state_province` ↔ `state_province` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (state_province); verify identical US State FIPS (2-digit) / ISO 3166-2 coding and temporal validity. |
| `Census tract 2010 ID` ↔ `Country` | 0.79 | `census_tract_block` ↔ `country` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (census_tract_block vs country) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |

### Temporal Validity Warnings for Geographical Entities
- Query window (2000–2026) crosses census boundary revision year(s) 2010, 2020: Census tract GEOIDs and county/state boundaries may split, merge, or change codes across vintages.
- Country-level entities require temporal validity checks against ISO 3166-1/3166-3 historical changes (e.g., country splits, mergers, or name changes across the observation period).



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
