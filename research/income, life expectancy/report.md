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

# Interdisciplinary Research Report: Income $\rightarrow$ Life Expectancy

## 1. Multi-Hop Pathways (income $\rightarrow$ life expectancy)
The Graph Neural Network identifies several distinct mechanical pathways through which income translates into life expectancy. These can be categorized into three primary "hops":

*   **The Material & Asset Pathway (Direct Resource Link):**
    $\text{Income} \rightarrow \text{Median Housing Value/AMI\%} \rightarrow \text{Environmental Stability} \rightarrow \text{Life Expectancy}$
    Income manifests as housing equity and area median income (AMI). High-value housing serves as a proxy for neighborhood quality, access to clean environments, and residential stability, which directly correlates with reduced chronic stress and higher life expectancy.

*   **The Socio-Developmental Pathway (Human Capital Link):**
    $\text{Income} \rightarrow \text{Schooling/GDP} \rightarrow \text{Health Literacy/Status} \rightarrow \text{Life Expectancy}$
    Higher income levels facilitate greater "Schooling" and correlate with higher "GDP." These variables act as mediators by increasing health literacy, improving occupational safety, and elevating the general socioeconomic "Status," which optimizes healthcare utilization.

*   **The Biological Vulnerability Pathway (Early Life/Risk Link):**
    $\text{Income} \rightarrow \text{Federal Poverty Line \%} \rightarrow \text{Childhood Thinness/Fire Risk} \rightarrow \text{Life Expectancy}$
    Low income (measured by the % below the Federal Poverty Line) creates biological stressors (e.g., `_thinness_5-9_years`) and environmental hazards (e.g., `properties at risk of fire`). These early-life and environmental vulnerabilities create a compounding deficit that lowers life expectancy in adulthood.

---

## 2. Testable Cross-Domain Hypotheses
Based on the bridging variables, the following hypotheses are proposed for empirical testing:

*   **H1 (The Housing Buffer Hypothesis):** In regions with similar median household incomes, those with higher *median owner-occupied housing value (percentile)* will exhibit significantly higher life expectancy, suggesting that home equity acts as a health-protective asset independent of liquid income.
*   **H2 (The Early-Life Nutritional Threshold):** The correlation between income and life expectancy is mediated more strongly by *childhood thinness (5-9 years)* than by *adult schooling*, implying that nutritional deficits in early childhood create a "biological ceiling" on life expectancy that cannot be fully offset by later educational attainment.
*   **H3 (The Environmental Risk Multiplier):** The negative impact of being below the *200% Federal Poverty Line* on life expectancy is significantly amplified in areas with a high *share of properties at risk of fire*, indicating a synergistic effect between economic precariousness and infrastructure vulnerability.

---

## 3. Likely Confounders & Missing Covariates
To ensure causal validity, the following variables must be controlled for to avoid collider bias or spurious correlations:

*   **Healthcare Infrastructure (Missing):** While "Status" and "Schooling" are present, the actual density of primary care physicians or hospital bed availability per capita is a critical missing covariate.
*   **Dietary Quality (Missing):** Income correlates with "thinness," but the *quality* of calories (e.g., food deserts vs. fresh produce access) is a known confounder between income and adult mortality.
*   **Genetic Predisposition (Confounder):** "Sex" is identified as a bridge; however, biological sex-linked longevity traits must be decoupled from the socioeconomic advantages/disadvantages that different genders face in the labor market.
*   **Geographic Policy Variance (Confounder):** State-level health policies (e.g., Medicaid expansion) may act as a collider, where income impacts life expectancy differently depending on the legislative environment.

---

## 4. Reusable Datasets
The following datasets provided the bridging variables for this analysis:

*   **Socioeconomic & Environmental Health Data:** [https://doi.org/10.7910/DVN/B6ULET](https://doi.org/10.7910/DVN/B6ULET)
*   **Area Median Income & Demographics:** [https://doi.org/10.7910/DVN/TPZ0OA](https://doi.org/10.7910/DVN/TPZ0OA)
*   **US State Life Expectancy by Sex (2020):** [https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020)
*   **Global Life Expectancy/WHO Data:** [https://huggingface.co/datasets/Deydeyi/life-expectancy](https://huggingface.co/datasets/Deydeyi/life-expectancy)
---

## External Repository Discovery (Elasticsearch: `http://10.147.18.186:9201`)

- **`dataverse`**: **69,339** matching datasets
  - `rn72vaABa1jW4w41HGJa` (score=68.8)
  - `Dn30vaABa1jW4w41tcSn` (score=67.98)
  - `5X30vaABa1jW4w41-edp` (score=61.19)
  - `CX71vaABa1jW4w41YhlK` (score=52.73)
  - `j33zvaABa1jW4w41vk7Y` (score=52.29)
  - `P3zzvaABa1jW4w41Aewv` (score=48.57)
  - `On31vaABa1jW4w41Be6F` (score=46.35)
  - `zn31vaABa1jW4w41Auy2` (score=46.09)
  - `KH71vaABa1jW4w41mzS1` (score=45.73)
  - `XnzzvaABa1jW4w41Fvli` (score=41.58)
  - `BnzyvaABa1jW4w41ncEP` (score=40.74)
  - `VHzyvaABa1jW4w41pcMX` (score=40.07)
  - `aX30vaABa1jW4w41QY0K` (score=38.52)
  - `jX71vaABa1jW4w41Zxx3` (score=37.98)
  - `7H71vaABa1jW4w419E8N` (score=33.37)
  - `dX30vaABa1jW4w41OIeE` (score=31.08)
  - `dX3zvaABa1jW4w41bSOn` (score=30.57)
  - `fH72vaABa1jW4w41H2Za` (score=28.45)
  - `vn72vaABa1jW4w41BVn7` (score=27.4)
  - `tH3zvaABa1jW4w41MwVr` (score=26.74)
  - `xn3zvaABa1jW4w418WW1` (score=25.82)
  - `kX3zvaABa1jW4w41_m1i` (score=25.67)
  - `n3zyvaABa1jW4w41xs-d` (score=25.1)
  - `5HzyvaABa1jW4w419OUd` (score=25.02)
  - `8H30vaABa1jW4w411NRm` (score=24.69)
  - `WH30vaABa1jW4w41OIjt` (score=24.39)
  - `hn30vaABa1jW4w41mLl-` (score=23.56)
  - `0371vaABa1jW4w41biCA` (score=22.96)
  - `EH31vaABa1jW4w41BvDv` (score=22.96)
  - `n33zvaABa1jW4w41wU82` (score=22.96)
  - `Sn30vaABa1jW4w41vciG` (score=22.96)
  - `mX71vaABa1jW4w41qjx0` (score=22.96)
  - `X371vaABa1jW4w41mjHl` (score=22.96)
  - `aXzyvaABa1jW4w41UagG` (score=22.84)
  - `P3zyvaABa1jW4w41TKTn` (score=22.57)
  - `hH71vaABa1jW4w41IwEP` (score=22.57)
  - `l330vaABa1jW4w414Nz6` (score=22.57)
  - `v33zvaABa1jW4w41aR6I` (score=22.57)
  - `W33zvaABa1jW4w41ojxl` (score=22.57)
  - `R33zvaABa1jW4w41vk7Y` (score=22.57)
  - `fn30vaABa1jW4w41m7sI` (score=22.57)
  - `E3zyvaABa1jW4w41TKTm` (score=22.33)
  - `8H71vaABa1jW4w41Qgkr` (score=22.31)
  - `YnzyvaABa1jW4w41p8Vo` (score=22.08)
  - `jH71vaABa1jW4w416koV` (score=22.08)
  - `lH71vaABa1jW4w41WxeC` (score=21.51)
  - `hHzzvaABa1jW4w41AOqv` (score=21.06)
  - `HH3zvaABa1jW4w41MwZs` (score=21.06)
  - `bX72vaABa1jW4w41HmSP` (score=21.06)
  - `lH72vaABa1jW4w41IGdw` (score=21.06)
  - `zH3zvaABa1jW4w41mjhH` (score=20.29)
  - `NX3zvaABa1jW4w41ShAd` (score=19.68)
  - `FH30vaABa1jW4w41GnxJ` (score=18.36)
  - `3X71vaABa1jW4w410URC` (score=18.04)
  - `kH30vaABa1jW4w41FHcR` (score=17.86)
  - `1n71vaABa1jW4w419E8N` (score=17.5)
  - `in71vaABa1jW4w41hytx` (score=17.12)
  - `c3zyvaABa1jW4w41TKXt` (score=17.09)
  - `PX30vaABa1jW4w41bKF6` (score=16.81)
  - `kn3zvaABa1jW4w41Zhxf` (score=16.69)
  - `on71vaABa1jW4w41fydO` (score=16.59)
  - `TH71vaABa1jW4w41OATP` (score=16.57)
  - `OXzyvaABa1jW4w41Tqb-` (score=15.56)
  - `mXzyvaABa1jW4w41UacE` (score=15.4)
  - `J371vaABa1jW4w416Eko` (score=14.39)
  - `dn3zvaABa1jW4w41sEQ1` (score=13.78)
  - `IH71vaABa1jW4w41kC_M` (score=13.67)
  - `WH72vaABa1jW4w41HGNa` (score=13.55)
  - `d330vaABa1jW4w41usev` (score=13.43)
  - `-330vaABa1jW4w4119dD` (score=13.16)
  - `mXzyvaABa1jW4w41rclg` (score=13.02)
  - `Gn71vaABa1jW4w41-VN7` (score=12.82)
  - `pn30vaABa1jW4w418-TE` (score=12.63)
  - `GH30vaABa1jW4w41FHcR` (score=12.48)
  - `mnzyvaABa1jW4w41pcIV` (score=12.11)
  - `7n3zvaABa1jW4w41_m1i` (score=11.84)
  - `Wn30vaABa1jW4w41W5t3` (score=11.81)
  - `uXzzvaABa1jW4w41BO5s` (score=11.81)
  - `733zvaABa1jW4w41mjdH` (score=11.76)
  - `IH30vaABa1jW4w41k7XE` (score=11.59)
  - `DH30vaABa1jW4w41WZvZ` (score=11.46)
  - `zn3zvaABa1jW4w41UBPl` (score=11.13)
  - `S330vaABa1jW4w41A3Ay` (score=10.8)
  - `f371vaABa1jW4w41iCwR` (score=10.57)
  - `QH3zvaABa1jW4w41_m5i` (score=10.56)
  - `cX3zvaABa1jW4w41MARy` (score=10.3)
  - `4n30vaABa1jW4w412th3` (score=10.24)
  - `uH3zvaABa1jW4w41w1H7` (score=10.23)
  - `ZX71vaABa1jW4w41VhQq` (score=10.23)
  - `1HzyvaABa1jW4w41W6-2` (score=10.22)
  - `Rn30vaABa1jW4w41ztEY` (score=10.22)
  - `fH30vaABa1jW4w41UJaz` (score=10.02)
  - `9330vaABa1jW4w41bJ9K` (score=10.01)
  - `HX31vaABa1jW4w41DPN_` (score=9.98)
  - `G330vaABa1jW4w4119dC` (score=9.97)
  - `Wn3zvaABa1jW4w41bSOm` (score=9.97)
  - `033zvaABa1jW4w41XRYQ` (score=9.97)
  - `pH3zvaABa1jW4w411Vys` (score=9.97)
  - `UX3zvaABa1jW4w41MARy` (score=9.97)
  - `5X3zvaABa1jW4w41s0ZY` (score=9.97)
- **`huggingface`**: **418,963** matching datasets
  - [life-expectancy](https://huggingface.co/datasets/Deydeyi/life-expectancy) (score=220.9)
  - [us-state-life-expectancy-by-sex-2020](https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020) (score=202.17)
  - [Healthy-Life-Expectancy-At-Birth-Years-for-African-Countries](https://huggingface.co/datasets/electricsheepafrica/Healthy-Life-Expectancy-At-Birth-Years-for-African-Countries) (score=195.46)
  - [income](https://huggingface.co/datasets/rahulisivaram5/income) (score=146.39)
  - [life-expectancy-at-birthby-sex-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/life-expectancy-at-birthby-sex-for-african-countries) (score=145.82)
  - [life-expectancy-at-age-60by-sex-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/life-expectancy-at-age-60by-sex-for-african-countries) (score=137.93)
  - [Income](https://huggingface.co/datasets/Crodymi/Income) (score=121.91)
  - [Total-Alcohol-Per-Capita-15-Years-Of-Age-Consumption-for-African-Countries](https://huggingface.co/datasets/electricsheepafrica/Total-Alcohol-Per-Capita-15-Years-Of-Age-Consumption-for-African-Countries) (score=107.4)
  - [census-income](https://huggingface.co/datasets/cestwc/census-income) (score=100.77)
  - [uci-adult-income](https://huggingface.co/datasets/jlh/uci-adult-income) (score=100.46)
  - [folktables-acs-income](https://huggingface.co/datasets/birkhoffg/folktables-acs-income) (score=100.46)
  - [GDP-Per-Capita_Gov-Expenditure_Trade](https://huggingface.co/datasets/tripathyShaswata/GDP-Per-Capita_Gov-Expenditure_Trade) (score=98.52)
  - [life-style](https://huggingface.co/datasets/nonae10/life-style) (score=96.45)
  - [Adult-Income-Alpaca](https://huggingface.co/datasets/diabolic6045/Adult-Income-Alpaca) (score=94.4)
  - [Adult-Income-Alpaca](https://huggingface.co/datasets/Arindam0231/Adult-Income-Alpaca) (score=94.4)
  - [Adult-Income-Json](https://huggingface.co/datasets/diabolic6045/Adult-Income-Json) (score=94.4)
  - [Adult-census-income](https://huggingface.co/datasets/Snap997/Adult-census-income) (score=94.4)
  - [uci-census-income-94](https://huggingface.co/datasets/jlh/uci-census-income-94) (score=92.06)
  - [adult-census-income](https://huggingface.co/datasets/AiresPucrs/adult-census-income) (score=91.98)
  - [increase-in-poverty-gap-due-to-household-health-ex-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/increase-in-poverty-gap-due-to-household-health-ex-for-african-countries) (score=90.95)
  - [ETHICS-IN-LIFE](https://huggingface.co/datasets/Swati1981/ETHICS-IN-LIFE) (score=85.85)
  - [adult-census-income](https://huggingface.co/datasets/scikit-learn/adult-census-income) (score=81.93)
  - [Research-and-development-expenditure-percentage-of-GDP-Africa](https://huggingface.co/datasets/electricsheepafrica/Research-and-development-expenditure-percentage-of-GDP-Africa) (score=80.39)
  - [GDP](https://huggingface.co/datasets/abken601/GDP) (score=78.52)
  - [real-life-scam-reachout](https://huggingface.co/datasets/yichenw3/real-life-scam-reachout) (score=78.1)
  - [CII-Bench](https://huggingface.co/datasets/m-a-p/CII-Bench) (score=77.04)
  - [united-states-license-plate](https://huggingface.co/datasets/0xnu/united-states-license-plate) (score=76.62)
  - [habit-productivity-life-coach-dataset](https://huggingface.co/datasets/trongkami/habit-productivity-life-coach-dataset) (score=72.15)
  - [us-s2-alphaearth](https://huggingface.co/datasets/catpereira/us-s2-alphaearth) (score=71.28)
  - [Medium-Life-Dataset-ru-eng](https://huggingface.co/datasets/SonexaAI/Medium-Life-Dataset-ru-eng) (score=70.28)
  - [healthcare-patient-doctor](https://huggingface.co/datasets/AtulManjhi/healthcare-patient-doctor) (score=69.86)
  - [nchs-injury-mortality-united-states](https://huggingface.co/datasets/HHS-Official/nchs-injury-mortality-united-states) (score=68.59)
  - [life-in-the-uk-multiple-choice](https://huggingface.co/datasets/oliverkinch/life-in-the-uk-multiple-choice) (score=67.4)
  - [gpt35-raft-software-life-cycle-models](https://huggingface.co/datasets/vicaloy/gpt35-raft-software-life-cycle-models) (score=67.4)
  - [indian-income-tax-filing-preference-dataset-prep-small](https://huggingface.co/datasets/transitionGap/indian-income-tax-filing-preference-dataset-prep-small) (score=67.26)
  - [ontolearner-biology_and_life_sciences](https://huggingface.co/datasets/SciKnowOrg/ontolearner-biology_and_life_sciences) (score=66.89)
  - [The-Life-of-Henry-the-Fifth](https://huggingface.co/datasets/SceneCoach-AI/The-Life-of-Henry-the-Fifth) (score=66.83)
  - [The-Life-of-Timon-of-Athens](https://huggingface.co/datasets/SceneCoach-AI/The-Life-of-Timon-of-Athens) (score=66.83)
  - [selected-trend-table-from-health-united-states-201](https://huggingface.co/datasets/HHS-Official/selected-trend-table-from-health-united-states-201) (score=66.83)
  - [gdp](https://huggingface.co/datasets/deerfieldgreen/gdp) (score=65.77)
  - [healthcare](https://huggingface.co/datasets/thanhnew2001/healthcare) (score=65.21)
  - [healthcare](https://huggingface.co/datasets/p1604/healthcare) (score=65.21)
  - [healthcare](https://huggingface.co/datasets/kim400/healthcare) (score=65.21)
  - [covid-19-associated-school-closures-united-states](https://huggingface.co/datasets/HHS-Official/covid-19-associated-school-closures-united-states) (score=65.16)
  - [healthcare](https://huggingface.co/datasets/guantou-li/healthcare) (score=64.87)
  - [nchs-births-and-general-fertility-rates-united-sta](https://huggingface.co/datasets/HHS-Official/nchs-births-and-general-fertility-rates-united-sta) (score=64.58)
  - [llama-2-raft-software-life-cycle-models](https://huggingface.co/datasets/vicaloy/llama-2-raft-software-life-cycle-models) (score=63.5)
  - [llama2-chat-raft-software-life-cycle-models](https://huggingface.co/datasets/vicaloy/llama2-chat-raft-software-life-cycle-models) (score=63.5)
  - [The-Life-and-Death-of-King-John](https://huggingface.co/datasets/SceneCoach-AI/The-Life-and-Death-of-King-John) (score=62.95)
  - [weekly-united-states-covid-19-hospitalization-metr](https://huggingface.co/datasets/HHS-Official/weekly-united-states-covid-19-hospitalization-metr) (score=62.16)
  - [SFE](https://huggingface.co/datasets/InternScience/SFE) (score=60.88)
  - [per](https://huggingface.co/datasets/violetzzzz/per) (score=59.99)
  - [per](https://huggingface.co/datasets/tmp95077/per) (score=59.99)
  - [thirukkural](https://huggingface.co/datasets/yuvarajvelmurugan/thirukkural) (score=59.3)
  - [us-ev-charging-locations](https://huggingface.co/datasets/cfahlgren1/us-ev-charging-locations) (score=58.84)
  - [Population-With-Household-Expenditures-On-Health-10-for-African-Countries](https://huggingface.co/datasets/electricsheepafrica/Population-With-Household-Expenditures-On-Health-10-for-African-Countries) (score=58.81)
  - [Population-With-Household-Expenditures-On-Health-25-for-African-Countries](https://huggingface.co/datasets/electricsheepafrica/Population-With-Household-Expenditures-On-Health-25-for-African-Countries) (score=58.81)
  - [gdp-dummy](https://huggingface.co/datasets/Sonish/gdp-dummy) (score=57.29)
  - [The-Life-and-Death-of-King-Richard-the-second](https://huggingface.co/datasets/SceneCoach-AI/The-Life-and-Death-of-King-Richard-the-second) (score=56.91)
  - [few-shot-fauvism-still-life](https://huggingface.co/datasets/huggan/few-shot-fauvism-still-life) (score=56.81)
  - [household-waste](https://huggingface.co/datasets/pradanaadn/household-waste) (score=56.7)
  - [healthcare-minor-consultation](https://huggingface.co/datasets/FunDialogues/healthcare-minor-consultation) (score=56.64)
  - [pad-us-3](https://huggingface.co/datasets/boettiger-lab/pad-us-3) (score=56.1)
  - [states](https://huggingface.co/datasets/Rammen/states) (score=55.4)
  - [Small-Life-Dataset-ru-eng](https://huggingface.co/datasets/SonexaAI/Small-Life-Dataset-ru-eng) (score=54.81)
  - [dqs-hypertension-in-adults-age-20-and-older-by-sel](https://huggingface.co/datasets/HHS-Official/dqs-hypertension-in-adults-age-20-and-older-by-sel) (score=54.77)
  - [dqs-cholesterol-in-adults-age-20-and-older-by-sele](https://huggingface.co/datasets/HHS-Official/dqs-cholesterol-in-adults-age-20-and-older-by-sele) (score=54.29)
  - [united-states-license-plate-dataset](https://huggingface.co/datasets/ud-smart-city/united-states-license-plate-dataset) (score=54.25)
  - [Healthcare](https://huggingface.co/datasets/MinhTrung/Healthcare) (score=53.76)
  - [HealthCare](https://huggingface.co/datasets/twuan/HealthCare) (score=53.76)
  - [Healthcare](https://huggingface.co/datasets/PIISA/Healthcare) (score=53.76)
  - [HealthCare](https://huggingface.co/datasets/rohanbalkondekar/HealthCare) (score=53.76)
  - [healthy-life-expectancyat-birthby-sex-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/healthy-life-expectancyat-birthby-sex-for-african-countries) (score=53.24)
  - [united-states-license-plate-dataset](https://huggingface.co/datasets/UniDataPro/united-states-license-plate-dataset) (score=53.2)
  - [population-us](https://huggingface.co/datasets/asyraffucl/population-us) (score=53.12)
  - [vaccination-coverage-among-adolescents-13-17-years](https://huggingface.co/datasets/HHS-Official/vaccination-coverage-among-adolescents-13-17-years) (score=53.12)
  - [medicaid-cms-64-ffcra-increased-fmap-expenditure](https://huggingface.co/datasets/HHS-Official/medicaid-cms-64-ffcra-increased-fmap-expenditure) (score=52.91)
  - [average-income-of-small-scale-food-producers-ppp-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/average-income-of-small-scale-food-producers-ppp-for-african-countries) (score=52.16)
  - [average-income-of-large-scale-food-producers-ppp-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/average-income-of-large-scale-food-producers-ppp-for-african-countries) (score=52.16)
  - [united-states-covid-19-county-level-data-sources](https://huggingface.co/datasets/HHS-Official/united-states-covid-19-county-level-data-sources) (score=51.49)
  - [Adolescent-Birth-Rate-Per-1000-Women-for-African-Countries](https://huggingface.co/datasets/electricsheepafrica/Adolescent-Birth-Rate-Per-1000-Women-for-African-Countries) (score=51.46)
  - [rates](https://huggingface.co/datasets/benefitpredict/rates) (score=51.2)
  - [GTA-Healthcare](https://huggingface.co/datasets/MikeShoss/GTA-Healthcare) (score=51.0)
  - [healthy-life-expectancyat-age-60by-sex-for-african-countries](https://huggingface.co/datasets/electricsheepafrica/healthy-life-expectancyat-age-60by-sex-for-african-countries) (score=50.97)
  - [US-PD-Newspapers](https://huggingface.co/datasets/PleIAs/US-PD-Newspapers) (score=50.92)
  - [LakeBeD-US-CSE](https://huggingface.co/datasets/eco-kgml/LakeBeD-US-CSE) (score=50.89)
  - [adult](https://huggingface.co/datasets/mstz/adult) (score=50.28)
  - [household-recipes-sharegpt](https://huggingface.co/datasets/wendys-llc/household-recipes-sharegpt) (score=50.25)
  - [nchs-nonmarital-birth-rates-by-age-group-for-all-w](https://huggingface.co/datasets/HHS-Official/nchs-nonmarital-birth-rates-by-age-group-for-all-w) (score=49.65)
  - [us-employment-discrimination](https://huggingface.co/datasets/nijdarshan/us-employment-discrimination) (score=49.45)
  - [AT](https://huggingface.co/datasets/Andres12an/AT) (score=49.33)
  - [united-states-covid-19-county-level-of-community-t](https://huggingface.co/datasets/HHS-Official/united-states-covid-19-county-level-of-community-t) (score=49.19)
  - [SL_SDXL](https://huggingface.co/datasets/EarthnDusk/SL_SDXL) (score=49.06)
  - [Merchandise-trade-percentage-of-GDP-Africa](https://huggingface.co/datasets/electricsheepafrica/Merchandise-trade-percentage-of-GDP-Africa) (score=48.51)
  - [nchs-infant-and-neonatal-mortality-rates-united-st](https://huggingface.co/datasets/HHS-Official/nchs-infant-and-neonatal-mortality-rates-united-st) (score=48.1)
  - [weekly-united-states-covid-19-cases-and-deaths-by](https://huggingface.co/datasets/HHS-Official/weekly-united-states-covid-19-cases-and-deaths-by) (score=48.04)
  - [Uganda_HealthCare_Facilities](https://huggingface.co/datasets/Pollicy/Uganda_HealthCare_Facilities) (score=47.85)
  - [Africa-Broad-Money-percentage-of-GDP](https://huggingface.co/datasets/electricsheepafrica/Africa-Broad-Money-percentage-of-GDP) (score=47.77)
  - [united-test](https://huggingface.co/datasets/Shamus/united-test) (score=47.62)
  - [indian_states_gdp](https://huggingface.co/datasets/neutralboy/indian_states_gdp) (score=47.61)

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
| `Country` | `country` | ISO 3166-1 (alpha-2 / alpha-3 / numeric) | name_or_label | unspecified |
| `State` | `state_province` | US State FIPS (2-digit) / ISO 3166-2 | name_or_label | unspecified |

### Candidate Join Pair Validation (Semantic Similarity vs. Technical Validity)

| Candidate Pair | GNN Sim | Levels | Verdict | Valid Direct Key? | Required Harmonization Action |
|---|---:|---|---|---|---|
| `State/Territory` ↔ `State` | 0.92 | `state_province` ↔ `state_province` | `CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK` | Yes (verify vintage) | Compatible level (state_province); verify identical US State FIPS (2-digit) / ISO 3166-2 coding and temporal validity. |
| `State/Territory` ↔ `Country` | 0.89 | `state_province` ↔ `country` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (state_province vs country) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |
| `County Name` ↔ `Country` | 0.87 | `county_municipality` ↔ `country` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (county_municipality vs country) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |
| `Country` ↔ `State` | 0.85 | `country` ↔ `state_province` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (country vs state_province) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |
| `County Name` ↔ `State` | 0.83 | `county_municipality` ↔ `state_province` | `NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH` | **No** | Semantically related (county_municipality vs state_province) but NOT interchangeable 1-to-1 keys. Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract). |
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
