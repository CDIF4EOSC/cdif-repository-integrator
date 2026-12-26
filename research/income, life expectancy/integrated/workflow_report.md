# CDIF Data Integration & Join Validation Report

- **Package:** `research/income, life expectancy`
- **Executed At:** `2026-12-26T13:54:03Z` (88.14s)
- **Mode:** `live harvest + join validation`

## 1. Harvested Data Files & Column Verification

| Source Dataset | Provider | Status | Rows | Verified CDIF Columns | SHA-256 (prefix) |
|---|---|---|---:|---|---|
| `https://doi.org/10.7910/DVN/B6ULET` | `harvard_dataverse` | `harvest_failed` | 0 | — | — |
| `https://doi.org/10.7910/DVN/TPZ0OA` | `harvard_dataverse` | `harvest_failed` | 0 | — | — |
| `https://huggingface.co/datasets/Deydeyi/life-expectancy` | `huggingface` | `harvested` | 2,938 | 5/5 | `a0267ae738fd...` |
| `https://huggingface.co/datasets/jlh/uci-census-income-94` | `huggingface` | `harvested` | 50,000 | 4/4 | `435dc8b99d75...` |
| `https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020` | `huggingface` | `harvested` | 156 | 1/1 | `8e72a8af9951...` |
| `https://huggingface.co/datasets/AiresPucrs/adult-census-income` | `huggingface` | `harvested` | 32,561 | 1/1 | `50252bccccbb...` |
| `https://huggingface.co/datasets/cestwc/census-income` | `huggingface` | `harvested` | 16,281 | 1/1 | `3f88743380dd...` |

## 2. Missing Values Audit (Computed from Harvested Files)

| Source | Variable | Exists? | % Missing | Unique Non-Null |
|---|---|---|---:|---:|
| `life-expectancy` | `Income_composition_of_resources` | Yes | 5.68% | 625 |
| `life-expectancy` | `Total_expenditure` | Yes | 7.69% | 818 |
| `life-expectancy` | `percentage_expenditure` | Yes | 0.00% | 2,328 |
| `life-expectancy` | `GDP` | Yes | 15.25% | 2,490 |
| `life-expectancy` | `Life_expectancy_` | Yes | 0.34% | 362 |
| `uci-census-income-94` | `capital_losses` | Yes | 0.00% | 833 |
| `uci-census-income-94` | `capital_gains` | Yes | 0.00% | 102 |
| `uci-census-income-94` | `income` | Yes | 0.00% | 2 |
| `uci-census-income-94` | `dividends_from_stocks` | Yes | 0.00% | 6 |
| `us-state-life-expectancy-by-sex-2020` | `LE` | Yes | 0.00% | 87 |
| `adult-census-income` | `capital.loss` | Yes | 0.00% | 92 |
| `census-income` | `capital-gain` | Yes | 0.00% | 113 |

## 2b. Restored Variables & Units (`cdif-hf-restore.py` Cache)

| Source Dataset | Restored Variable | Unit | Description |
|---|---|---|---|
| `life-expectancy` | `Split Name` | `—` | The name of the dataset split (e.g., train, test, validation). |
| `life-expectancy` | `Split` | `—` | The specific split identifier for the data record. |
| `life-expectancy` | `Country` | `—` | The name of the country or territory the data pertains to. |
| `life-expectancy` | `Year` | `—` | The calendar year for which the health and economic indicators were recorded. |
| `life-expectancy` | `Development Status` | `—` | The development status of the country, typically categorized as Developed or Developing. |
| `life-expectancy` | `Life Expectancy` | `yr` | The average number of years a newborn is expected to live. |
| `life-expectancy` | `Adult Mortality Rate` | `—` | The probability of dying between 15 and 60 years of age per 1000 population. |
| `life-expectancy` | `Infant Deaths` | `count` | The number of deaths of infants under one year of age. |
| `life-expectancy` | `Alcohol Consumption` | `—` | Alcohol consumption per person per year. |
| `life-expectancy` | `Percentage Expenditure` | `%` | Government expenditure on health as a percentage of the total GDP. |
| `life-expectancy` | `Hepatitis B Vaccination Rate` | `%` | The proportion of infants who received the Hepatitis B vaccine at birth. |
| `life-expectancy` | `Measles Vaccination Rate` | `%` | The proportion of children who received the measles vaccine. |
| `life-expectancy` | `Body Mass Index` | `kg/m²` | The average Body Mass Index (BMI) of the population. |
| `life-expectancy` | `Under-Five Mortality Rate` | `—` | The probability of dying between birth and exactly five years of age per 1000 live births. |
| `life-expectancy` | `Polio Vaccination Rate` | `%` | The proportion of children who received the polio vaccine. |
| `life-expectancy` | `Total Health Expenditure` | `—` | The total amount spent on health services. |
| `life-expectancy` | `Diphtheria Vaccination Rate` | `%` | The proportion of children who received the diphtheria vaccine. |
| `life-expectancy` | `HIV/AIDS Prevalence` | `%` | The percentage of the population living with HIV/AIDS. |
| `life-expectancy` | `Gross Domestic Product` | `—` | The total monetary value of all finished goods and services produced within a country's borders. |
| `life-expectancy` | `Population` | `count` | The total number of people residing in the country. |
| `life-expectancy` | `Thinness (1-19 Years)` | `%` | The proportion of the population aged 1-19 years with a low BMI. |
| `life-expectancy` | `Thinness (5-9 Years)` | `%` | The proportion of the population aged 5-9 years with a low BMI. |
| `life-expectancy` | `Income Composition of Resources` | `—` | A measure of the economic resources available to the population. |
| `life-expectancy` | `Average Schooling Years` | `yr` | The average number of years of education received by the population. |
| `uci-census-income-94` | `split name` | `—` | The name of the dataset split, such as train. |
| `uci-census-income-94` | `split` | `—` | The specific data partition identifier. |
| `uci-census-income-94` | `age` | `yr` | The age of the individual. |
| `uci-census-income-94` | `class of worker` | `—` | Classification of the individual's worker status. |
| `uci-census-income-94` | `detailed industry recode` | `—` | A detailed recoding of the industry in which the individual works. |
| `uci-census-income-94` | `detailed occupation recode` | `—` | A detailed recoding of the individual's occupation. |
| `uci-census-income-94` | `education level` | `—` | The level of education attained by the individual. |
| `uci-census-income-94` | `wage per hour` | `—` | The hourly wage earned by the individual. |
| `uci-census-income-94` | `enrollment in educational institution` | `—` | Whether the individual was enrolled in an educational institution during the last week. |
| `uci-census-income-94` | `marital status` | `—` | The marital status of the individual. |
| `uci-census-income-94` | `major industry code` | `—` | The broad classification code for the individual's industry. |
| `uci-census-income-94` | `major occupation code` | `—` | The broad classification code for the individual's occupation. |
| `uci-census-income-94` | `race` | `—` | The racial identity of the individual. |
| `uci-census-income-94` | `hispanic origin` | `—` | Whether the individual is of Hispanic or Latino origin. |
| `uci-census-income-94` | `sex` | `—` | The biological sex of the individual. |
| `uci-census-income-94` | `labor union membership` | `—` | Whether the individual is a member of a labor union. |
| `uci-census-income-94` | `reason for unemployment` | `—` | The primary reason the individual is currently unemployed. |
| `uci-census-income-94` | `employment status` | `—` | Indication of whether the individual is employed full-time or part-time. |
| `uci-census-income-94` | `capital gains` | `—` | The amount of capital gains realized by the individual. |
| `uci-census-income-94` | `capital losses` | `—` | The amount of capital losses realized by the individual. |
| `uci-census-income-94` | `dividends from stocks` | `—` | Income received from stock dividends. |
| `uci-census-income-94` | `tax filer status` | `—` | The individual's status for tax filing purposes. |
| `uci-census-income-94` | `previous residence region` | `—` | The geographic region where the individual previously resided. |
| `uci-census-income-94` | `previous residence state` | `—` | The specific state where the individual previously resided. |
| `uci-census-income-94` | `detailed household and family status` | `—` | Detailed information regarding the individual's household and family structure. |
| `uci-census-income-94` | `detailed household summary` | `—` | A numerical summary value describing the household composition. |
| `uci-census-income-94` | `migration change in MSA` | `—` | Migration code indicating a change in the Metropolitan Statistical Area (MSA). |
| `uci-census-income-94` | `migration change in region` | `—` | Migration code indicating a change in the census region. |
| `uci-census-income-94` | `migration move within region` | `—` | Migration code indicating a move within the same census region. |
| `uci-census-income-94` | `residence stability` | `—` | Whether the individual lived in the same house one year ago. |
| `uci-census-income-94` | `previous residence in sunbelt` | `—` | Whether the individual's previous residence was in the Sunbelt region. |
| `uci-census-income-94` | `employer size` | `count` | The number of people who work for the individual's employer. |
| `uci-census-income-94` | `family members under 18` | `count` | The number of family members under the age of 18 in the household. |
| `uci-census-income-94` | `father's country of birth` | `—` | The country where the individual's father was born. |
| `uci-census-income-94` | `mother's country of birth` | `—` | The country where the individual's mother was born. |
| `uci-census-income-94` | `individual's country of birth` | `—` | The country where the individual was born. |
| `uci-census-income-94` | `citizenship status` | `—` | The citizenship status of the individual. |
| `uci-census-income-94` | `self employment status` | `—` | Whether the individual owns a business or is self-employed. |
| `uci-census-income-94` | `veterans administration questionnaire` | `—` | Whether the income questionnaire was filled for the Veterans Administration. |
| `uci-census-income-94` | `veterans benefits` | `—` | Whether the individual receives veterans benefits. |
| `uci-census-income-94` | `weeks worked per year` | `weeks` | The total number of weeks the individual worked in the year. |
| `uci-census-income-94` | `survey year` | `yr` | The calendar year the data was collected. |
| `uci-census-income-94` | `income bracket` | `—` | The income bracket of the individual, categorized as less than or greater than 50,000. |
| `us-state-life-expectancy-by-sex-2020` | `split name` | `—` | The name of the dataset split containing the record. |
| `us-state-life-expectancy-by-sex-2020` | `split` | `—` | The specific subset or split of the dataset. |
| `us-state-life-expectancy-by-sex-2020` | `state` | `—` | The U.S. state or the District of Columbia for which the life expectancy estimate is provided. |
| `us-state-life-expectancy-by-sex-2020` | `sex` | `—` | The biological sex of the population (Total, Male, or Female). |
| `us-state-life-expectancy-by-sex-2020` | `life expectancy` | `yr` | The estimated life expectancy at birth based on annual complete period life tables for 2020. |
| `us-state-life-expectancy-by-sex-2020` | `standard error` | `yr` | The standard error associated with the life expectancy estimate. |
| `us-state-life-expectancy-by-sex-2020` | `life expectancy quartile` | `—` | The quartile ranking of the state's life expectancy relative to other states. |
| `adult-census-income` | `split name` | `—` | The name of the dataset split, used to differentiate between training and testing subsets. |
| `adult-census-income` | `split` | `—` | The specific split to which the individual record belongs. |
| `adult-census-income` | `age` | `yr` | The age of the individual in years. |
| `adult-census-income` | `work class` | `—` | The employment category or sector of the individual. |
| `adult-census-income` | `final weight` | `—` | The final weight assigned to the individual, typically used for census population estimation. |
| `adult-census-income` | `education level` | `—` | The highest level of education attained by the individual. |
| `adult-census-income` | `education number` | `—` | The numerical representation of the individual's education level. |
| `adult-census-income` | `marital status` | `—` | The reported marital status of the individual. |
| `adult-census-income` | `occupation` | `—` | The job or profession of the individual. |
| `adult-census-income` | `relationship` | `—` | The familial relationship status of the individual within their household. |
| `adult-census-income` | `race` | `—` | The self-reported racial identity of the individual. |
| `adult-census-income` | `sex` | `—` | The biological sex of the individual. |
| `adult-census-income` | `capital gain` | `—` | The amount of capital gain reported by the individual. |
| `adult-census-income` | `capital loss` | `—` | The amount of capital loss reported by the individual. |
| `adult-census-income` | `hours per week` | `h` | The average number of hours worked by the individual per week. |
| `adult-census-income` | `native country` | `—` | The country of origin or citizenship of the individual. |
| `adult-census-income` | `income` | `—` | The income classification of the individual, used as the target variable for text classification. |
| `census-income` | `split name` | `—` | The name of the dataset split, such as train or test. |
| `census-income` | `split` | `—` | The specific data split identifier. |
| `census-income` | `age` | `yr` | The age of the individual in years. |
| `census-income` | `work class` | `—` | The employment sector or category of the individual, represented as a class label. |
| `census-income` | `final weight` | `—` | The final weight assigned to the individual for census sampling purposes. |
| `census-income` | `education level` | `—` | The highest level of education achieved by the individual, represented as a class label. |
| `census-income` | `education number` | `—` | A numerical representation of the individual's education level. |
| `census-income` | `marital status` | `—` | The marital status of the individual, represented as a class label. |
| `census-income` | `occupation` | `—` | The primary job or occupation of the individual, represented as a class label. |
| `census-income` | `relationship status` | `—` | The relationship status of the individual relative to the census respondent, represented as a class  |
| `census-income` | `race` | `—` | The racial category of the individual, represented as a class label. |
| `census-income` | `sex` | `—` | The biological sex of the individual, represented as a class label. |
| `census-income` | `capital gain` | `—` | The amount of capital gains reported by the individual. |
| `census-income` | `capital loss` | `—` | The amount of capital losses reported by the individual. |
| `census-income` | `hours per week` | `h` | The number of hours worked by the individual per week. |
| `census-income` | `native country` | `—` | The country of origin of the individual, represented as a class label. |
| `census-income` | `income level` | `—` | The target classification of the individual's annual income, either less than or equal to 50K, or gr |

## 3. Cross-File Join Validation Results

| Left Dataset | Right Dataset | Status | Join Key | Cardinality | Overlap | Detail |
|---|---|---|---|---|---:|---|
| `life-expectancy` | `uci-census-income-94` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `life-expectancy` | `us-state-life-expectancy-by-sex-2020` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `life-expectancy` | `adult-census-income` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `life-expectancy` | `census-income` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `uci-census-income-94` | `us-state-life-expectancy-by-sex-2020` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `uci-census-income-94` | `adult-census-income` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `uci-census-income-94` | `census-income` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `us-state-life-expectancy-by-sex-2020` | `adult-census-income` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `us-state-life-expectancy-by-sex-2020` | `census-income` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `adult-census-income` | `census-income` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
