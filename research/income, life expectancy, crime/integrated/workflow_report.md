# CDIF Data Integration & Join Validation Report

- **Package:** `research/income, life expectancy, crime`
- **Executed At:** `2026-12-26T14:52:57Z` (8.78s)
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
| `uci-adult-income` | `split name` | `—` | The name of the dataset split. |
| `uci-adult-income` | `split` | `—` | The specific split to which the data example belongs. |
| `uci-adult-income` | `age` | `yr` | The age of the individual. |
| `uci-adult-income` | `work class` | `—` | The employment category or work class of the individual. |
| `uci-adult-income` | `final weight` | `—` | The final weight assigned to the individual for statistical purposes. |
| `uci-adult-income` | `education level` | `—` | The highest level of education attained by the individual. |
| `uci-adult-income` | `education number` | `—` | The numerical representation of the individual's education level. |
| `uci-adult-income` | `marital status` | `—` | The marital status of the individual. |
| `uci-adult-income` | `occupation` | `—` | The job or occupation of the individual. |
| `uci-adult-income` | `relationship` | `—` | The relationship status of the individual relative to the head of the household. |
| `uci-adult-income` | `race` | `—` | The racial identity of the individual. |
| `uci-adult-income` | `sex` | `—` | The biological sex of the individual. |
| `uci-adult-income` | `capital gain` | `—` | The amount of capital gains reported by the individual. |
| `uci-adult-income` | `capital loss` | `—` | The amount of capital losses reported by the individual. |
| `uci-adult-income` | `hours per week` | `h` | The number of hours worked by the individual per week. |
| `uci-adult-income` | `native country` | `—` | The country of origin of the individual. |
| `uci-adult-income` | `income bracket` | `—` | The income category of the individual, where 0 indicates <=50K and 1 indicates >50K. |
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
| `communities-and-crime-unnormalized` | `Split Name` | `—` | The name of the dataset split (e.g., train, test). |
| `communities-and-crime-unnormalized` | `Split Index` | `—` | The index or identifier of the dataset split. |
| `communities-and-crime-unnormalized` | `Community Name` | `—` | The name of the community or municipality. |
| `communities-and-crime-unnormalized` | `State` | `—` | The US state where the community is located, represented as a class label index. |
| `communities-and-crime-unnormalized` | `County Code` | `—` | The unique identification code for the county. |
| `communities-and-crime-unnormalized` | `Community Code` | `—` | The unique identification code for the community. |
| `communities-and-crime-unnormalized` | `Cross-Validation Fold` | `—` | The fold assignment for cross-validation purposes. |
| `communities-and-crime-unnormalized` | `Population` | `people` | The total number of people residing in the community. |
| `communities-and-crime-unnormalized` | `Average Household Size` | `people` | The average number of people living in a single household. |
| `communities-and-crime-unnormalized` | `Percentage Black` | `%` | The percentage of the population that identifies as Black. |
| `communities-and-crime-unnormalized` | `Percentage White` | `%` | The percentage of the population that identifies as White. |
| `communities-and-crime-unnormalized` | `Percentage Asian` | `%` | The percentage of the population that identifies as Asian. |
| `communities-and-crime-unnormalized` | `Percentage Hispanic` | `%` | The percentage of the population that identifies as Hispanic. |
| `communities-and-crime-unnormalized` | `Percentage Age 12 to 21` | `%` | The percentage of the population aged between 12 and 21 years. |
| `communities-and-crime-unnormalized` | `Percentage Age 12 to 29` | `%` | The percentage of the population aged between 12 and 29 years. |
| `communities-and-crime-unnormalized` | `Percentage Age 16 to 24` | `%` | The percentage of the population aged between 16 and 24 years. |
| `communities-and-crime-unnormalized` | `Percentage Age 65 and Over` | `%` | The percentage of the population aged 65 years and older. |
| `communities-and-crime-unnormalized` | `Urban Population` | `people` | The total number of people living in urban areas of the community. |
| `communities-and-crime-unnormalized` | `Percentage Urban` | `%` | The percentage of the community population living in urban areas. |
| `communities-and-crime-unnormalized` | `Median Income` | `currency` | The median income of the community residents. |
| `communities-and-crime-unnormalized` | `Percentage Wage Earners` | `%` | The percentage of income derived from wages. |
| `communities-and-crime-unnormalized` | `Percentage Farm Self-Employed` | `%` | The percentage of income derived from self-employment in farming. |
| `communities-and-crime-unnormalized` | `Percentage Investment Income` | `%` | The percentage of income derived from investments. |
| `communities-and-crime-unnormalized` | `Percentage Social Security Income` | `%` | The percentage of income derived from Social Security. |
| `communities-and-crime-unnormalized` | `Percentage Public Assistance` | `%` | The percentage of income derived from public assistance. |
| `communities-and-crime-unnormalized` | `Percentage Retirement Income` | `%` | The percentage of income derived from retirement pensions. |
| `communities-and-crime-unnormalized` | `Median Family Income` | `currency` | The median income of families in the community. |
| `communities-and-crime-unnormalized` | `Per Capita Income` | `currency` | The average income per person in the community. |
| `communities-and-crime-unnormalized` | `White Per Capita Income` | `currency` | The average per capita income for the White population. |
| `communities-and-crime-unnormalized` | `Black Per Capita Income` | `currency` | The average per capita income for the Black population. |
| `communities-and-crime-unnormalized` | `Indian Per Capita Income` | `currency` | The average per capita income for the Native American population. |
| `communities-and-crime-unnormalized` | `Asian Per Capita Income` | `currency` | The average per capita income for the Asian population. |
| `communities-and-crime-unnormalized` | `Other Per Capita Income` | `currency` | The average per capita income for other racial groups. |
| `communities-and-crime-unnormalized` | `Hispanic Per Capita Income` | `currency` | The average per capita income for the Hispanic population. |
| `communities-and-crime-unnormalized` | `Number Under Poverty Level` | `people` | The total number of people living below the poverty line. |
| `communities-and-crime-unnormalized` | `Percentage Population Under Poverty` | `%` | The percentage of the population living below the poverty line. |
| `communities-and-crime-unnormalized` | `Percentage Less Than 9th Grade` | `%` | The percentage of the population with less than a 9th-grade education. |
| `communities-and-crime-unnormalized` | `Percentage Not High School Graduates` | `%` | The percentage of the population that has not graduated from high school. |
| `communities-and-crime-unnormalized` | `Percentage Bachelor's Degree or More` | `%` | The percentage of the population with a bachelor's degree or higher. |
| `communities-and-crime-unnormalized` | `Percentage Unemployed` | `%` | The percentage of the labor force that is unemployed. |
| `communities-and-crime-unnormalized` | `Percentage Employed` | `%` | The percentage of the labor force that is employed. |
| `communities-and-crime-unnormalized` | `Percentage Employed in Manufacturing` | `%` | The percentage of the employed population working in manufacturing. |
| `communities-and-crime-unnormalized` | `Percentage Employed in Professional Services` | `%` | The percentage of the employed population working in professional services. |
| `communities-and-crime-unnormalized` | `Percentage Occupations in Manufacturing` | `%` | The percentage of occupations based in manufacturing. |
| `communities-and-crime-unnormalized` | `Percentage Occupations in Management/Professional` | `%` | The percentage of occupations in management or professional roles. |
| `communities-and-crime-unnormalized` | `Percentage Males Divorced` | `%` | The percentage of males who are divorced. |
| `communities-and-crime-unnormalized` | `Percentage Males Never Married` | `%` | The percentage of males who have never been married. |
| `communities-and-crime-unnormalized` | `Percentage Females Divorced` | `%` | The percentage of females who are divorced. |
| `communities-and-crime-unnormalized` | `Total Percentage Divorced` | `%` | The overall percentage of the population that is divorced. |
| `communities-and-crime-unnormalized` | `Persons Per Family` | `people` | The average number of persons per family. |
| `communities-and-crime-unnormalized` | `Percentage Families with Two Parents` | `%` | The percentage of families with two parents present. |
| `communities-and-crime-unnormalized` | `Percentage Kids with Two Parents` | `%` | The percentage of children living with two parents. |
| `communities-and-crime-unnormalized` | `Percentage Young Kids with Two Parents` | `%` | The percentage of young children living with two parents. |
| `communities-and-crime-unnormalized` | `Percentage Teens with Two Parents` | `%` | The percentage of teenagers living with two parents. |
| `communities-and-crime-unnormalized` | `Percentage Working Mothers with Young Kids` | `%` | The percentage of mothers with young children who are employed. |
| `communities-and-crime-unnormalized` | `Percentage Working Mothers` | `%` | The percentage of mothers who are employed. |
| `communities-and-crime-unnormalized` | `Number of Kids Born to Never-Married Parents` | `people` | The total number of children born to parents who have never been married. |
| `communities-and-crime-unnormalized` | `Percentage of Kids Born to Never-Married Parents` | `%` | The percentage of children born to parents who have never been married. |
| `communities-and-crime-unnormalized` | `Number of Immigrants` | `people` | The total number of immigrants in the community. |
| `communities-and-crime-unnormalized` | `Percentage Recent Immigrants` | `%` | The percentage of the population consisting of recent immigrants. |
| `communities-and-crime-unnormalized` | `Percentage Immigrants Recent 5 Years` | `%` | The percentage of immigrants who arrived in the last 5 years. |
| `communities-and-crime-unnormalized` | `Percentage Immigrants Recent 8 Years` | `%` | The percentage of immigrants who arrived in the last 8 years. |
| `communities-and-crime-unnormalized` | `Percentage Immigrants Recent 10 Years` | `%` | The percentage of immigrants who arrived in the last 10 years. |
| `communities-and-crime-unnormalized` | `Percentage Recent Immigrants (Alt)` | `%` | Alternative measure of the percentage of recent immigrants. |
| `communities-and-crime-unnormalized` | `Percentage Recent Immigrants 5 Years (Alt)` | `%` | Alternative measure of immigrants arriving in the last 5 years. |
| `communities-and-crime-unnormalized` | `Percentage Recent Immigrants 8 Years (Alt)` | `%` | Alternative measure of immigrants arriving in the last 8 years. |
| `communities-and-crime-unnormalized` | `Percentage Recent Immigrants 10 Years (Alt)` | `%` | Alternative measure of immigrants arriving in the last 10 years. |
| `communities-and-crime-unnormalized` | `Percentage Speaking English Only` | `%` | The percentage of the population that speaks only English. |
| `communities-and-crime-unnormalized` | `Percentage Not Speaking English Well` | `%` | The percentage of the population that does not speak English well. |
| `communities-and-crime-unnormalized` | `Percentage Large Household Families` | `%` | The percentage of families living in large households. |
| `communities-and-crime-unnormalized` | `Percentage Large Household Occupants` | `%` | The percentage of households that are considered large based on occupancy. |
| `communities-and-crime-unnormalized` | `Persons Per Occupied House` | `people` | The average number of persons per occupied housing unit. |
| `communities-and-crime-unnormalized` | `Persons Per Owner-Occupied House` | `people` | The average number of persons per owner-occupied housing unit. |
| `communities-and-crime-unnormalized` | `Persons Per Renter-Occupied House` | `people` | The average number of persons per renter-occupied housing unit. |
| `communities-and-crime-unnormalized` | `Percentage Persons in Owner-Occupied Housing` | `%` | The percentage of the population living in owner-occupied housing. |
| `communities-and-crime-unnormalized` | `Percentage Persons in Dense Housing` | `%` | The percentage of the population living in crowded or dense housing. |
| `communities-and-crime-unnormalized` | `Percentage Houses with Less than 3 Bedrooms` | `%` | The percentage of housing units with fewer than three bedrooms. |
| `communities-and-crime-unnormalized` | `Median Number of Bedrooms` | `bedrooms` | The median number of bedrooms in housing units. |
| `communities-and-crime-unnormalized` | `Vacant Houses` | `units` | The total number of vacant housing units. |
| `communities-and-crime-unnormalized` | `Percentage Housing Occupied` | `%` | The percentage of housing units that are occupied. |
| `communities-and-crime-unnormalized` | `Percentage Housing Owner-Occupied` | `%` | The percentage of housing units that are owner-occupied. |
| `communities-and-crime-unnormalized` | `Percentage Vacant Boarded Up` | `%` | The percentage of vacant houses that are boarded up. |
| `communities-and-crime-unnormalized` | `Percentage Vacant More than 6 Months` | `%` | The percentage of housing units that have been vacant for more than 6 months. |
| `communities-and-crime-unnormalized` | `Median Year House Built` | `yr` | The median year in which housing units were constructed. |
| `communities-and-crime-unnormalized` | `Percentage Houses with No Phone` | `%` | The percentage of housing units without a telephone. |
| `communities-and-crime-unnormalized` | `Percentage Without Full Plumbing` | `%` | The percentage of housing units lacking full plumbing facilities. |
| `communities-and-crime-unnormalized` | `Owner-Occupied Lower Quartile Value` | `currency` | The 25th percentile value of owner-occupied housing. |
| `communities-and-crime-unnormalized` | `Owner-Occupied Median Value` | `currency` | The median value of owner-occupied housing units. |
| `communities-and-crime-unnormalized` | `Owner-Occupied Upper Quartile Value` | `currency` | The 75th percentile value of owner-occupied housing. |
| `communities-and-crime-unnormalized` | `Owner-Occupied Quartile Range` | `currency` | The range between the upper and lower quartiles of owner-occupied housing values. |
| `communities-and-crime-unnormalized` | `Rent Lower Quartile` | `currency` | The 25th percentile value of monthly rent. |
| `communities-and-crime-unnormalized` | `Rent Median` | `currency` | The median value of monthly rent. |
| `communities-and-crime-unnormalized` | `Rent Upper Quartile` | `currency` | The 75th percentile value of monthly rent. |
| `communities-and-crime-unnormalized` | `Rent Quartile Range` | `currency` | The range between the upper and lower quartiles of monthly rent. |
| `communities-and-crime-unnormalized` | `Median Rent` | `currency` | The median rental cost in the community. |
| `communities-and-crime-unnormalized` | `Median Rent as Percentage of Household Income` | `%` | The median rent expressed as a percentage of total household income. |
| `communities-and-crime-unnormalized` | `Median Owner Cost as Percentage of Income` | `%` | The median cost of owning a home expressed as a percentage of total income. |
| `communities-and-crime-unnormalized` | `Median Owner Cost (No Mortgage) as Percentage of Income` | `%` | The median cost of owning a home without a mortgage expressed as a percentage of total income. |
| `communities-and-crime-unnormalized` | `Number of People in Shelters` | `people` | The total number of homeless individuals living in shelters. |
| `communities-and-crime-unnormalized` | `Number of People on Streets` | `people` | The total number of homeless individuals living on the street. |
| `communities-and-crime-unnormalized` | `Percentage Foreign Born` | `%` | The percentage of the population born outside the United States. |
| `communities-and-crime-unnormalized` | `Percentage Born in Same State` | `%` | The percentage of the population born in the state where they currently reside. |
| `communities-and-crime-unnormalized` | `Percentage in Same House (1985)` | `%` | The percentage of the population living in the same house in 1985. |
| `communities-and-crime-unnormalized` | `Percentage in Same City (1985)` | `%` | The percentage of the population living in the same city in 1985. |
| `communities-and-crime-unnormalized` | `Percentage in Same State (1985)` | `%` | The percentage of the population living in the same state in 1985. |
| `communities-and-crime-unnormalized` | `LEMAS Sworn Full-Time Officers` | `officers` | The number of sworn full-time law enforcement officers (LEMAS data). |
| `communities-and-crime-unnormalized` | `LEMAS Sworn Full-Time Officers per Population` | `officers/person` | The number of sworn full-time officers relative to the total population. |
| `communities-and-crime-unnormalized` | `LEMAS Sworn Full-Time Field Officers` | `officers` | The number of sworn full-time officers working in field operations. |
| `communities-and-crime-unnormalized` | `LEMAS Sworn Field Officers per Population` | `officers/person` | The number of sworn field officers relative to the total population. |
| `communities-and-crime-unnormalized` | `LEMAS Total Requests` | `requests` | The total number of law enforcement requests for service. |
| `communities-and-crime-unnormalized` | `LEMAS Total Requests per Population` | `requests/person` | The number of law enforcement requests relative to the total population. |
| `communities-and-crime-unnormalized` | `Police Requests per Officer` | `requests/officer` | The average number of service requests per police officer. |
| `communities-and-crime-unnormalized` | `Police per Population` | `officers/person` | The number of police officers relative to the total population. |
| `communities-and-crime-unnormalized` | `Racial Match Community-Police` | `—` | Measure of the racial demographic alignment between the community and its police force. |
| `communities-and-crime-unnormalized` | `Percentage Police White` | `%` | The percentage of the police force that is White. |
| `communities-and-crime-unnormalized` | `Percentage Police Black` | `%` | The percentage of the police force that is Black. |
| `communities-and-crime-unnormalized` | `Percentage Police Hispanic` | `%` | The percentage of the police force that is Hispanic. |
| `communities-and-crime-unnormalized` | `Percentage Police Asian` | `%` | The percentage of the police force that is Asian. |
| `communities-and-crime-unnormalized` | `Percentage Police Minorities` | `%` | The percentage of the police force identifying as a minority group. |
| `communities-and-crime-unnormalized` | `Officers Assigned to Drug Units` | `officers` | The number of police officers assigned to specialized narcotics/drug units. |
| `communities-and-crime-unnormalized` | `Number of Drug Types Seized` | `types` | The variety of different types of drugs seized by police. |
| `communities-and-crime-unnormalized` | `Police Average Overtime Worked` | `h` | The average amount of overtime hours worked by police officers. |
| `communities-and-crime-unnormalized` | `Land Area` | `square miles` | The total land area of the community. |
| `communities-and-crime-unnormalized` | `Population Density` | `people/sq mile` | The number of people per unit of land area. |
| `communities-and-crime-unnormalized` | `Percentage Using Public Transit` | `%` | The percentage of the population using public transportation. |
| `communities-and-crime-unnormalized` | `Police Cars` | `cars` | The total number of police vehicles in operation. |
| `communities-and-crime-unnormalized` | `Police Operating Budget` | `currency` | The annual operating budget for the police department. |
| `communities-and-crime-unnormalized` | `LEMAS Percentage Police on Patrol` | `%` | The percentage of the police force actively engaged in patrol duties. |
| `communities-and-crime-unnormalized` | `LEMAS Gang Unit Deployment` | `—` | The number or presence of deployed gang units. |
| `communities-and-crime-unnormalized` | `LEMAS Percentage Officers in Drug Units` | `%` | The percentage of the police force assigned to drug units. |
| `communities-and-crime-unnormalized` | `Police Budget per Population` | `currency/person` | The police operating budget relative to the total population. |
| `communities-and-crime-unnormalized` | `Total Murders` | `count` | The total number of murders recorded in the community. |
| `communities-and-crime-unnormalized` | `Murders per Population` | `murders/person` | The murder rate relative to the total population. |
| `communities-and-crime-unnormalized` | `Total Rapes` | `count` | The total number of rapes recorded in the community. |
| `communities-and-crime-unnormalized` | `Rapes per Population` | `rapes/person` | The rape rate relative to the total population. |
| `communities-and-crime-unnormalized` | `Total Robberies` | `count` | The total number of robberies recorded in the community. |
| `communities-and-crime-unnormalized` | `Robberies per Population` | `robberies/person` | The robbery rate relative to the total population. |
| `communities-and-crime-unnormalized` | `Total Assaults` | `count` | The total number of assaults recorded in the community. |
| `communities-and-crime-unnormalized` | `Assaults per Population` | `assaults/person` | The assault rate relative to the total population. |
| `communities-and-crime-unnormalized` | `Total Burglaries` | `count` | The total number of burglaries recorded in the community. |
| `communities-and-crime-unnormalized` | `Burglaries per Population` | `burglaries/person` | The burglary rate relative to the total population. |
| `communities-and-crime-unnormalized` | `Total Larcenies` | `count` | The total number of larcenies recorded in the community. |
| `communities-and-crime-unnormalized` | `Larcenies per Population` | `larcenies/person` | The larceny rate relative to the total population. |
| `communities-and-crime-unnormalized` | `Total Auto Thefts` | `count` | The total number of auto thefts recorded in the community. |
| `communities-and-crime-unnormalized` | `Auto Thefts per Population` | `thefts/person` | The auto theft rate relative to the total population. |
| `communities-and-crime-unnormalized` | `Total Arsons` | `count` | The total number of arsons recorded in the community. |
| `communities-and-crime-unnormalized` | `Arsons per Population` | `arsons/person` | The arson rate relative to the total population. |
| `communities-and-crime-unnormalized` | `Violent Crimes per Population` | `crimes/person` | The combined rate of violent crimes relative to the total population. |
| `communities-and-crime-unnormalized` | `Non-Violent Crimes per Population` | `crimes/person` | The combined rate of non-violent crimes relative to the total population. |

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
