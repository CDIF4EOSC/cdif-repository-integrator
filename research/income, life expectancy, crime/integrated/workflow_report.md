# CDIF Data Integration & Join Validation Report

- **Package:** `research/income, life expectancy, crime`
- **Executed At:** `2026-12-26T22:48:50Z` (8.82s)
- **Mode:** `live harvest + join validation`

## 1. Harvested Data Files & Column Verification

| Source Dataset | Provider | Status | Rows | Verified CDIF Columns | SHA-256 (prefix) |
|---|---|---|---:|---|---|
| `https://doi.org/10.7910/DVN/XRNMXK` | `harvard_dataverse` | `harvest_failed` | 0 | — | — |
| `https://huggingface.co/datasets/jlh/uci-census-income-94` | `huggingface` | `harvested` | 50,000 | 4/4 | `435dc8b99d75...` |
| `https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020` | `huggingface` | `harvested` | 156 | 2/2 | `8e72a8af9951...` |
| `https://huggingface.co/datasets/jlh/uci-adult-income` | `huggingface` | `harvested` | 32,561 | 2/2 | `65bbdd536e8e...` |
| `https://huggingface.co/datasets/Deydeyi/life-expectancy` | `huggingface` | `harvested` | 2,938 | 3/3 | `a0267ae738fd...` |
| `https://huggingface.co/datasets/cestwc/communities-and-crime-unnormalized` | `huggingface` | `harvested` | 2,215 | 3/3 | `d9291931ae63...` |

## 2. Missing Values Audit (Computed from Harvested Files)

| Source | Variable | Exists? | % Missing | Unique Non-Null |
|---|---|---|---:|---:|
| `uci-census-income-94` | `capital_gains` | Yes | 0.00% | 102 |
| `uci-census-income-94` | `capital_losses` | Yes | 0.00% | 833 |
| `uci-census-income-94` | `dividends_from_stocks` | Yes | 0.00% | 6 |
| `uci-census-income-94` | `income` | Yes | 0.00% | 2 |
| `us-state-life-expectancy-by-sex-2020` | `LE` | Yes | 0.00% | 87 |
| `us-state-life-expectancy-by-sex-2020` | `State` | Yes | 0.00% | 52 |
| `uci-adult-income` | `capital-loss` | Yes | 0.00% | 92 |
| `uci-adult-income` | `capital-gain` | Yes | 0.00% | 119 |
| `life-expectancy` | `Income_composition_of_resources` | Yes | 5.68% | 625 |
| `life-expectancy` | `GDP` | Yes | 15.25% | 2,490 |
| `life-expectancy` | `Life_expectancy_` | Yes | 0.34% | 362 |
| `communities-and-crime-unnormalized` | `RentMedian` | Yes | 0.00% | 622 |
| `communities-and-crime-unnormalized` | `medIncome` | Yes | 0.00% | 2,141 |
| `communities-and-crime-unnormalized` | `ViolentCrimesPerPop` | Yes | 9.98% | 1,973 |

## 2b. Restored Variables & Units (`cdif-hf-restore.py` Cache)

| Source Dataset | Restored Variable | Unit | Description |
|---|---|---|---|
| `uci-census-income-94` | `split name` | `—` | The name of the dataset split, such as 'train'. |
| `uci-census-income-94` | `split` | `—` | The specific split identifier for the data record. |
| `uci-census-income-94` | `age` | `yr` | The age of the individual respondent. |
| `uci-census-income-94` | `class of worker` | `—` | Categorical classification of the respondent's employment class. |
| `uci-census-income-94` | `detailed industry recode` | `—` | Recoded identification of the specific industry of employment. |
| `uci-census-income-94` | `detailed occupation recode` | `—` | Recoded identification of the specific occupation of the respondent. |
| `uci-census-income-94` | `education level` | `—` | Categorical representation of the highest level of education attained. |
| `uci-census-income-94` | `wage per hour` | `—` | The hourly wage earned by the respondent. |
| `uci-census-income-94` | `enrollment in educational institution` | `—` | Indicates if the respondent was enrolled in an educational institution during the last week. |
| `uci-census-income-94` | `marital status` | `—` | The marital status of the respondent. |
| `uci-census-income-94` | `major industry code` | `—` | General code representing the major industry of the respondent's employment. |
| `uci-census-income-94` | `major occupation code` | `—` | General code representing the major occupation of the respondent. |
| `uci-census-income-94` | `race` | `—` | The racial identity of the respondent. |
| `uci-census-income-94` | `hispanic origin` | `—` | Indication of whether the respondent is of Hispanic origin. |
| `uci-census-income-94` | `sex` | `—` | The biological sex of the respondent. |
| `uci-census-income-94` | `labor union membership` | `—` | Indication of whether the respondent is a member of a labor union. |
| `uci-census-income-94` | `reason for unemployment` | `—` | The stated reason why the respondent is currently unemployed. |
| `uci-census-income-94` | `employment status` | `—` | Indication of whether the respondent is employed full-time or part-time. |
| `uci-census-income-94` | `capital gains` | `—` | The amount of capital gains reported by the respondent. |
| `uci-census-income-94` | `capital losses` | `—` | The amount of capital losses reported by the respondent. |
| `uci-census-income-94` | `dividends from stocks` | `—` | Indication of whether the respondent received dividends from stocks. |
| `uci-census-income-94` | `tax filer status` | `—` | The tax filing status of the respondent. |
| `uci-census-income-94` | `region of previous residence` | `—` | The region where the respondent previously resided. |
| `uci-census-income-94` | `state of previous residence` | `—` | The state where the respondent previously resided. |
| `uci-census-income-94` | `detailed household and family status` | `—` | Detailed classification of the respondent's household and family composition. |
| `uci-census-income-94` | `detailed household summary` | `—` | A numeric summary value regarding the respondent's household composition. |
| `uci-census-income-94` | `migration code: change in MSA` | `—` | Migration code indicating a change in Metropolitan Statistical Area (MSA). |
| `uci-census-income-94` | `migration code: change in region` | `—` | Migration code indicating a change in geographical region. |
| `uci-census-income-94` | `migration code: move within region` | `—` | Migration code indicating a move within the same geographical region. |
| `uci-census-income-94` | `residence history` | `—` | Indication of whether the respondent lived in the current house one year ago. |
| `uci-census-income-94` | `previous residence in sunbelt` | `—` | Indication of whether the respondent's previous residence was in the Sunbelt region. |
| `uci-census-income-94` | `number of employees at employer` | `count` | The number of persons employed by the respondent's employer. |
| `uci-census-income-94` | `family members under 18` | `count` | The number of family members under the age of 18 in the household. |
| `uci-census-income-94` | `country of birth: father` | `—` | The country of birth of the respondent's father. |
| `uci-census-income-94` | `country of birth: mother` | `—` | The country of birth of the respondent's mother. |
| `uci-census-income-94` | `country of birth: self` | `—` | The country of birth of the respondent. |
| `uci-census-income-94` | `citizenship status` | `—` | The citizenship status of the respondent. |
| `uci-census-income-94` | `self employment status` | `—` | Indication of whether the respondent owns a business or is self-employed. |
| `uci-census-income-94` | `veterans admin questionnaire status` | `—` | Indication of whether the income questionnaire was filled for the Veterans Administration. |
| `uci-census-income-94` | `veterans benefits` | `—` | Indication of whether the respondent receives veterans benefits. |
| `uci-census-income-94` | `weeks worked in year` | `weeks` | The total number of weeks the respondent worked during the year. |
| `uci-census-income-94` | `year` | `—` | The calendar year the data was collected. |
| `uci-census-income-94` | `income bracket` | `—` | Binary classification of income: 0 for <= 50,000 and 1 for > 50,000. |
| `us-state-life-expectancy-by-sex-2020` | `split name` | `—` | The name of the dataset split containing the record. |
| `us-state-life-expectancy-by-sex-2020` | `split` | `—` | The specific data split identifier. |
| `us-state-life-expectancy-by-sex-2020` | `state` | `—` | The U.S. state or District of Columbia for which the life expectancy estimate is provided. |
| `us-state-life-expectancy-by-sex-2020` | `sex` | `—` | The sex of the population group (Total, Male, or Female). |
| `us-state-life-expectancy-by-sex-2020` | `life expectancy` | `yr` | The estimated life expectancy at birth based on annual complete period life tables for 2020. |
| `us-state-life-expectancy-by-sex-2020` | `standard error` | `yr` | The standard error associated with the life expectancy estimate. |
| `us-state-life-expectancy-by-sex-2020` | `quartile` | `—` | The quartile ranking of the life expectancy estimate relative to other states. |
| `uci-adult-income` | `split name` | `—` | The name of the dataset split (e.g., train). |
| `uci-adult-income` | `split` | `—` | The specific split to which the individual example belongs. |
| `uci-adult-income` | `age` | `yr` | The age of the individual in years. |
| `uci-adult-income` | `work class` | `—` | The employment category or work class of the individual. |
| `uci-adult-income` | `final weight` | `—` | Final weight assigned to the individual for statistical sampling purposes. |
| `uci-adult-income` | `education level` | `—` | The highest level of education attained by the individual. |
| `uci-adult-income` | `education number` | `—` | The numerical representation of the individual's education level. |
| `uci-adult-income` | `marital status` | `—` | The current marital status of the individual. |
| `uci-adult-income` | `occupation` | `—` | The primary occupation or job role of the individual. |
| `uci-adult-income` | `relationship` | `—` | The familial relationship status of the individual. |
| `uci-adult-income` | `race` | `—` | The reported racial identity of the individual. |
| `uci-adult-income` | `sex` | `—` | The biological sex of the individual. |
| `uci-adult-income` | `capital gain` | `—` | The amount of capital gains earned by the individual. |
| `uci-adult-income` | `capital loss` | `—` | The amount of capital losses incurred by the individual. |
| `uci-adult-income` | `hours per week` | `h` | The number of hours worked by the individual per week. |
| `uci-adult-income` | `native country` | `—` | The country of origin or nationality of the individual. |
| `uci-adult-income` | `income level` | `—` | The income bracket of the individual, categorized as either <=50K (0) or >50K (1). |
| `life-expectancy` | `Split Name` | `—` | The name of the dataset split (e.g., train, test, validation). |
| `life-expectancy` | `Split` | `—` | The designation of the dataset partition. |
| `life-expectancy` | `Country` | `—` | The name of the country or territory where the data was recorded. |
| `life-expectancy` | `Year` | `—` | The calendar year of the observation. |
| `life-expectancy` | `Development Status` | `—` | The development status of the country (e.g., Developed or Developing). |
| `life-expectancy` | `Life Expectancy` | `yr` | The average number of years a newborn is expected to live. |
| `life-expectancy` | `Adult Mortality Rate` | `per 1000 population` | The probability of dying between 15 and 60 years of age per 1000 population. |
| `life-expectancy` | `Infant Deaths` | `count` | The absolute number of deaths of children under one year of age. |
| `life-expectancy` | `Alcohol Consumption` | `L` | Alcohol consumption per person per year. |
| `life-expectancy` | `Percentage Expenditure` | `%` | The percentage of government expenditure spent on health. |
| `life-expectancy` | `Hepatitis B Immunization` | `%` | The proportion of infants who received the Hepatitis B vaccine. |
| `life-expectancy` | `Measles Vaccination` | `%` | The proportion of children who received the measles vaccine. |
| `life-expectancy` | `Body Mass Index` | `kg/m²` | The average Body Mass Index of the population. |
| `life-expectancy` | `Under-Five Deaths` | `count` | The absolute number of deaths of children under five years of age. |
| `life-expectancy` | `Polio Vaccination` | `%` | The proportion of children who received the polio vaccine. |
| `life-expectancy` | `Total Health Expenditure` | `USD` | The total amount spent on health services. |
| `life-expectancy` | `Diphtheria Vaccination` | `%` | The proportion of children who received the diphtheria vaccine. |
| `life-expectancy` | `HIV/AIDS Prevalence` | `%` | The percentage of the population living with HIV/AIDS. |
| `life-expectancy` | `Gross Domestic Product` | `USD` | The total value of goods produced and services provided by a country. |
| `life-expectancy` | `Total Population` | `count` | The total number of inhabitants in the country. |
| `life-expectancy` | `Thinness (1-19 years)` | `%` | The proportion of children and adolescents aged 1-19 who are underweight. |
| `life-expectancy` | `Thinness (5-9 years)` | `%` | The proportion of children aged 5-9 who are underweight. |
| `life-expectancy` | `Income Composition of Resources` | `index` | An index measuring the combination of income and other resources available to the population. |
| `life-expectancy` | `Average Schooling` | `yr` | The average number of years of education received by the population. |
| `communities-and-crime-unnormalized` | `split name` | `—` | The name of the dataset split (e.g., train, test). |
| `communities-and-crime-unnormalized` | `split` | `—` | The specific split identifier for the data record. |
| `communities-and-crime-unnormalized` | `community name` | `—` | The name of the community or municipality. |
| `communities-and-crime-unnormalized` | `state` | `—` | The US state where the community is located, represented by a class label. |
| `communities-and-crime-unnormalized` | `county code` | `—` | The unique identification code for the county. |
| `communities-and-crime-unnormalized` | `community code` | `—` | The unique identification code for the community. |
| `communities-and-crime-unnormalized` | `fold` | `—` | The cross-validation fold assignment for the record. |
| `communities-and-crime-unnormalized` | `population` | `count` | The total number of residents in the community. |
| `communities-and-crime-unnormalized` | `household size` | `people` | The average number of people per household. |
| `communities-and-crime-unnormalized` | `percentage black` | `%` | Percentage of the community population that is Black. |
| `communities-and-crime-unnormalized` | `percentage white` | `%` | Percentage of the community population that is White. |
| `communities-and-crime-unnormalized` | `percentage asian` | `%` | Percentage of the community population that is Asian. |
| `communities-and-crime-unnormalized` | `percentage hispanic` | `%` | Percentage of the community population that is Hispanic. |
| `communities-and-crime-unnormalized` | `percentage age 12 to 21` | `%` | Percentage of the population between 12 and 21 years of age. |
| `communities-and-crime-unnormalized` | `percentage age 12 to 29` | `%` | Percentage of the population between 12 and 29 years of age. |
| `communities-and-crime-unnormalized` | `percentage age 16 to 24` | `%` | Percentage of the population between 16 and 24 years of age. |
| `communities-and-crime-unnormalized` | `percentage age 65 and over` | `%` | Percentage of the population 65 years of age or older. |
| `communities-and-crime-unnormalized` | `number urban` | `count` | The total number of residents living in urban areas. |
| `communities-and-crime-unnormalized` | `percentage urban` | `%` | Percentage of the population living in urban areas. |
| `communities-and-crime-unnormalized` | `median income` | `USD` | The median income of the community. |
| `communities-and-crime-unnormalized` | `percentage wage income` | `%` | Percentage of residents whose income is derived from wages. |
| `communities-and-crime-unnormalized` | `percentage farm self-employment income` | `%` | Percentage of residents whose income is derived from self-employment in farming. |
| `communities-and-crime-unnormalized` | `percentage investment income` | `%` | Percentage of residents whose income is derived from investments. |
| `communities-and-crime-unnormalized` | `percentage social security income` | `%` | Percentage of residents whose income is derived from Social Security. |
| `communities-and-crime-unnormalized` | `percentage public assistance income` | `%` | Percentage of residents whose income is derived from public assistance. |
| `communities-and-crime-unnormalized` | `percentage retirement income` | `%` | Percentage of residents whose income is derived from retirement. |
| `communities-and-crime-unnormalized` | `median family income` | `USD` | The median income of families in the community. |
| `communities-and-crime-unnormalized` | `per capita income` | `USD` | The average income per person in the community. |
| `communities-and-crime-unnormalized` | `white per capita income` | `USD` | The average income per capita for White residents. |
| `communities-and-crime-unnormalized` | `black per capita income` | `USD` | The average income per capita for Black residents. |
| `communities-and-crime-unnormalized` | `indian per capita income` | `USD` | The average income per capita for Native American residents. |
| `communities-and-crime-unnormalized` | `asian per capita income` | `USD` | The average income per capita for Asian residents. |
| `communities-and-crime-unnormalized` | `other per capita income` | `USD` | The average income per capita for residents of other races. |
| `communities-and-crime-unnormalized` | `hispanic per capita income` | `USD` | The average income per capita for Hispanic residents. |
| `communities-and-crime-unnormalized` | `number under poverty` | `count` | Total number of people living below the poverty line. |
| `communities-and-crime-unnormalized` | `percentage population under poverty` | `%` | Percentage of the population living below the poverty line. |
| `communities-and-crime-unnormalized` | `percentage less than 9th grade` | `%` | Percentage of adults with less than a 9th grade education. |
| `communities-and-crime-unnormalized` | `percentage not high school graduates` | `%` | Percentage of adults who have not graduated from high school. |
| `communities-and-crime-unnormalized` | `percentage bachelor's degree or more` | `%` | Percentage of adults with a bachelor's degree or higher. |
| `communities-and-crime-unnormalized` | `percentage unemployed` | `%` | Percentage of the workforce that is unemployed. |
| `communities-and-crime-unnormalized` | `percentage employed` | `%` | Percentage of the population that is employed. |
| `communities-and-crime-unnormalized` | `percentage employed in manufacturing` | `%` | Percentage of the workforce employed in manufacturing. |
| `communities-and-crime-unnormalized` | `percentage employed in professional services` | `%` | Percentage of the workforce employed in professional services. |
| `communities-and-crime-unnormalized` | `percentage occupation manufacturing` | `%` | Percentage of occupations in the manufacturing sector. |
| `communities-and-crime-unnormalized` | `percentage occupation management professional` | `%` | Percentage of occupations in management or professional roles. |
| `communities-and-crime-unnormalized` | `male percentage divorce` | `%` | Percentage of males who are divorced. |
| `communities-and-crime-unnormalized` | `male percentage never married` | `%` | Percentage of males who have never been married. |
| `communities-and-crime-unnormalized` | `female percentage divorce` | `%` | Percentage of females who are divorced. |
| `communities-and-crime-unnormalized` | `total percentage divorce` | `%` | Total percentage of the population that is divorced. |
| `communities-and-crime-unnormalized` | `persons per family` | `people` | Average number of persons per family. |
| `communities-and-crime-unnormalized` | `percentage family two parent` | `%` | Percentage of families with two parents. |
| `communities-and-crime-unnormalized` | `percentage kids two parent` | `%` | Percentage of children living with two parents. |
| `communities-and-crime-unnormalized` | `percentage young kids two parent` | `%` | Percentage of young children living with two parents. |
| `communities-and-crime-unnormalized` | `percentage teens two parent` | `%` | Percentage of teenagers living with two parents. |
| `communities-and-crime-unnormalized` | `percentage working mom young kids` | `%` | Percentage of mothers with young children who are employed. |
| `communities-and-crime-unnormalized` | `percentage working mom` | `%` | Percentage of mothers who are employed. |
| `communities-and-crime-unnormalized` | `number kids born never married` | `count` | Total number of children born to mothers who have never been married. |
| `communities-and-crime-unnormalized` | `percentage kids born never married` | `%` | Percentage of children born to mothers who have never been married. |
| `communities-and-crime-unnormalized` | `number immigrants` | `count` | Total number of immigrants in the community. |
| `communities-and-crime-unnormalized` | `percentage immigrant recent` | `%` | Percentage of the population that are recent immigrants. |
| `communities-and-crime-unnormalized` | `percentage immigrant recent 5 years` | `%` | Percentage of the population that immigrated in the last 5 years. |
| `communities-and-crime-unnormalized` | `percentage immigrant recent 8 years` | `%` | Percentage of the population that immigrated in the last 8 years. |
| `communities-and-crime-unnormalized` | `percentage immigrant recent 10 years` | `%` | Percentage of the population that immigrated in the last 10 years. |
| `communities-and-crime-unnormalized` | `percentage recent immigrant` | `%` | Percentage of immigrants who are recent arrivals. |
| `communities-and-crime-unnormalized` | `percentage recent immigrant 5 years` | `%` | Percentage of immigrants who arrived in the last 5 years. |
| `communities-and-crime-unnormalized` | `percentage recent immigrant 8 years` | `%` | Percentage of immigrants who arrived in the last 8 years. |
| `communities-and-crime-unnormalized` | `percentage recent immigrant 10 years` | `%` | Percentage of immigrants who arrived in the last 10 years. |
| `communities-and-crime-unnormalized` | `percentage speak English only` | `%` | Percentage of the population that speaks only English. |
| `communities-and-crime-unnormalized` | `percentage not speak English well` | `%` | Percentage of the population that does not speak English well. |
| `communities-and-crime-unnormalized` | `percentage large house family` | `%` | Percentage of families living in large houses. |
| `communities-and-crime-unnormalized` | `percentage large house occupied` | `%` | Percentage of occupied houses that are large. |
| `communities-and-crime-unnormalized` | `persons per occupied house` | `people` | Average number of persons per occupied household. |
| `communities-and-crime-unnormalized` | `persons per owner occupied house` | `people` | Average number of persons per owner-occupied household. |
| `communities-and-crime-unnormalized` | `persons per renter occupied house` | `people` | Average number of persons per renter-occupied household. |
| `communities-and-crime-unnormalized` | `percentage persons owner occupied` | `%` | Percentage of persons living in owner-occupied housing. |
| `communities-and-crime-unnormalized` | `percentage persons dense house` | `%` | Percentage of persons living in densely populated housing. |
| `communities-and-crime-unnormalized` | `percentage houses less 3 bedrooms` | `%` | Percentage of houses with fewer than 3 bedrooms. |
| `communities-and-crime-unnormalized` | `median number of bedrooms` | `count` | The median number of bedrooms in houses in the community. |
| `communities-and-crime-unnormalized` | `houses vacant` | `count` | Total number of vacant houses. |
| `communities-and-crime-unnormalized` | `percentage houses occupied` | `%` | Percentage of houses that are occupied. |
| `communities-and-crime-unnormalized` | `percentage houses owner occupied` | `%` | Percentage of houses that are owner-occupied. |
| `communities-and-crime-unnormalized` | `percentage vacant boarded` | `%` | Percentage of vacant houses that are boarded up. |
| `communities-and-crime-unnormalized` | `percentage vacant more 6 months` | `%` | Percentage of houses vacant for more than 6 months. |
| `communities-and-crime-unnormalized` | `median year house built` | `yr` | The median year in which houses in the community were built. |
| `communities-and-crime-unnormalized` | `percentage houses no phone` | `%` | Percentage of houses without a telephone. |
| `communities-and-crime-unnormalized` | `percentage without full plumbing` | `%` | Percentage of houses without full plumbing. |
| `communities-and-crime-unnormalized` | `owner occupied low quartile value` | `USD` | Lower quartile of the value of owner-occupied housing. |
| `communities-and-crime-unnormalized` | `owner occupied median value` | `USD` | Median value of owner-occupied housing. |
| `communities-and-crime-unnormalized` | `owner occupied high quartile value` | `USD` | Upper quartile of the value of owner-occupied housing. |
| `communities-and-crime-unnormalized` | `owner occupied quartile range` | `USD` | The interquartile range of the value of owner-occupied housing. |
| `communities-and-crime-unnormalized` | `rent low quartile` | `USD` | Lower quartile of rental prices. |
| `communities-and-crime-unnormalized` | `rent median` | `USD` | Median rental price. |
| `communities-and-crime-unnormalized` | `rent high quartile` | `USD` | Upper quartile of rental prices. |
| `communities-and-crime-unnormalized` | `rent quartile range` | `USD` | The interquartile range of rental prices. |
| `communities-and-crime-unnormalized` | `median rent` | `USD` | The median rent in the community. |
| `communities-and-crime-unnormalized` | `median rent percentage household income` | `%` | Median rent as a percentage of household income. |
| `communities-and-crime-unnormalized` | `median ownership cost percentage income` | `%` | Median home ownership cost as a percentage of income. |
| `communities-and-crime-unnormalized` | `median ownership cost percentage income no mortgage` | `%` | Median home ownership cost (excluding mortgage) as a percentage of income. |
| `communities-and-crime-unnormalized` | `number in shelters` | `count` | Number of people living in shelters. |
| `communities-and-crime-unnormalized` | `number street homeless` | `count` | Number of people experiencing homelessness on the street. |
| `communities-and-crime-unnormalized` | `percentage foreign born` | `%` | Percentage of the population born in a foreign country. |
| `communities-and-crime-unnormalized` | `percentage born same state` | `%` | Percentage of the population born in the same state where they live. |
| `communities-and-crime-unnormalized` | `percentage same house 1985` | `%` | Percentage of people living in the same house as in 1985. |
| `communities-and-crime-unnormalized` | `percentage same city 1985` | `%` | Percentage of people living in the same city as in 1985. |
| `communities-and-crime-unnormalized` | `percentage same state 1985` | `%` | Percentage of people living in the same state as in 1985. |
| `communities-and-crime-unnormalized` | `LEMAS sworn full-time officers` | `count` | Number of full-time sworn officers according to LEMAS. |
| `communities-and-crime-unnormalized` | `LEMAS sworn full-time per population` | `ratio` | Number of full-time sworn officers per population. |
| `communities-and-crime-unnormalized` | `LEMAS sworn full-time field operations` | `count` | Number of full-time sworn officers assigned to field operations. |
| `communities-and-crime-unnormalized` | `LEMAS sworn full-time field per population` | `ratio` | Number of full-time field operations officers per population. |
| `communities-and-crime-unnormalized` | `LEMAS total requests` | `count` | Total number of requests handled according to LEMAS. |
| `communities-and-crime-unnormalized` | `LEMAS total requests per population` | `ratio` | Total requests handled per population. |
| `communities-and-crime-unnormalized` | `police requests per officer` | `ratio` | Average number of requests handled per police officer. |
| `communities-and-crime-unnormalized` | `police per population` | `ratio` | Number of police officers per population. |
| `communities-and-crime-unnormalized` | `racial match community police` | `index` | Degree of racial match between the community and the police force. |
| `communities-and-crime-unnormalized` | `percentage police white` | `%` | Percentage of the police force that is White. |
| `communities-and-crime-unnormalized` | `percentage police black` | `%` | Percentage of the police force that is Black. |
| `communities-and-crime-unnormalized` | `percentage police hispanic` | `%` | Percentage of the police force that is Hispanic. |
| `communities-and-crime-unnormalized` | `percentage police asian` | `%` | Percentage of the police force that is Asian. |
| `communities-and-crime-unnormalized` | `percentage police minority` | `%` | Percentage of the police force that are minorities. |
| `communities-and-crime-unnormalized` | `officers assigned drug units` | `count` | Number of officers assigned to drug units. |
| `communities-and-crime-unnormalized` | `number kinds drugs seized` | `count` | Number of different types of drugs seized. |
| `communities-and-crime-unnormalized` | `police average overtime worked` | `h` | Average amount of overtime worked by police officers. |
| `communities-and-crime-unnormalized` | `land area` | `square miles` | Total land area of the community. |
| `communities-and-crime-unnormalized` | `population density` | `people/sq mile` | Number of people per unit of land area. |
| `communities-and-crime-unnormalized` | `percentage use public transport` | `%` | Percentage of the population using public transportation. |
| `communities-and-crime-unnormalized` | `police cars` | `count` | Total number of police cars. |
| `communities-and-crime-unnormalized` | `police operating budget` | `USD` | The annual operating budget of the police department. |
| `communities-and-crime-unnormalized` | `LEMAS percentage police on patrol` | `%` | Percentage of police officers on patrol according to LEMAS. |
| `communities-and-crime-unnormalized` | `LEMAS gang unit deployment` | `count` | Deployment status or count of gang units according to LEMAS. |
| `communities-and-crime-unnormalized` | `LEMAS percentage officers drug unit` | `%` | Percentage of officers assigned to drug units according to LEMAS. |
| `communities-and-crime-unnormalized` | `police budget per population` | `USD/person` | Police budget relative to the total population. |
| `communities-and-crime-unnormalized` | `murders` | `count` | Total number of murders recorded. |
| `communities-and-crime-unnormalized` | `murders per population` | `ratio` | Number of murders per unit of population. |
| `communities-and-crime-unnormalized` | `rapes` | `count` | Total number of rapes recorded. |
| `communities-and-crime-unnormalized` | `rapes per population` | `ratio` | Number of rapes per unit of population. |
| `communities-and-crime-unnormalized` | `robberies` | `count` | Total number of robberies recorded. |
| `communities-and-crime-unnormalized` | `robberies per population` | `ratio` | Number of robberies per unit of population. |
| `communities-and-crime-unnormalized` | `assaults` | `count` | Total number of assaults recorded. |
| `communities-and-crime-unnormalized` | `assaults per population` | `ratio` | Number of assaults per unit of population. |
| `communities-and-crime-unnormalized` | `burglaries` | `count` | Total number of burglaries recorded. |
| `communities-and-crime-unnormalized` | `burglaries per population` | `ratio` | Number of burglaries per unit of population. |
| `communities-and-crime-unnormalized` | `larcenies` | `count` | Total number of larcenies recorded. |
| `communities-and-crime-unnormalized` | `larcenies per population` | `ratio` | Number of larcenies per unit of population. |
| `communities-and-crime-unnormalized` | `auto thefts` | `count` | Total number of auto thefts recorded. |
| `communities-and-crime-unnormalized` | `auto thefts per population` | `ratio` | Number of auto thefts per unit of population. |
| `communities-and-crime-unnormalized` | `arsons` | `count` | Total number of arsons recorded. |
| `communities-and-crime-unnormalized` | `arsons per population` | `ratio` | Number of arsons per unit of population. |
| `communities-and-crime-unnormalized` | `violent crimes per population` | `ratio` | Total number of violent crimes per unit of population. |
| `communities-and-crime-unnormalized` | `non-violent crimes per population` | `ratio` | Total number of non-violent crimes per unit of population. |

## 3. Cross-File Join Validation Results

| Left Dataset | Right Dataset | Status | Join Key | Cardinality | Overlap | Detail |
|---|---|---|---|---|---:|---|
| `uci-census-income-94` | `us-state-life-expectancy-by-sex-2020` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `uci-census-income-94` | `uci-adult-income` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `uci-census-income-94` | `life-expectancy` | `JOIN_REFUSED` | `year <-> Year` | `—` | 0 | Shared column 'year <-> Year' has 0 overlapping values (left=2, right=16). |
| `uci-census-income-94` | `communities-and-crime-unnormalized` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `us-state-life-expectancy-by-sex-2020` | `uci-adult-income` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `us-state-life-expectancy-by-sex-2020` | `life-expectancy` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `us-state-life-expectancy-by-sex-2020` | `communities-and-crime-unnormalized` | `JOIN_REFUSED` | `State <-> state` | `M:N` | 43 | Unsafe many-to-many (M:N) join on 'State <-> state' (43 overlapping keys); requires composite key or pre-aggregation. |
| `uci-adult-income` | `life-expectancy` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `uci-adult-income` | `communities-and-crime-unnormalized` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `life-expectancy` | `communities-and-crime-unnormalized` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |

## 4. SPARQL 1.1 Semantic Integration

- **Execution Status:** `executed_local_rdflib`
- **RDF Graph:** `research/income, life expectancy, crime/integrated/graph.ttl` (~4,372 triples, SHA-256: `36d6be2b9262...`)
- **SPARQL Query:** `research/income, life expectancy, crime/integrated/integrate.rq`
- **Matched Cross-Dataset Entity Groups:** **43**
