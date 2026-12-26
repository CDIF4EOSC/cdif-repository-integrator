# CDIF Data Integration & Join Validation Report

- **Package:** `research/income, life expectancy`
- **Executed At:** `2026-12-26T22:53:01Z` (228.47s)
- **Mode:** `live harvest + join validation`

## 1. Harvested Data Files & Column Verification

| Source Dataset | Provider | Status | Rows | Verified CDIF Columns | SHA-256 (prefix) |
|---|---|---|---:|---|---|
| `https://doi.org/10.7910/DVN/B6ULET` | `harvard_dataverse` | `harvest_failed` | 0 | — | — |
| `https://doi.org/10.7910/DVN/TPZ0OA` | `harvard_dataverse` | `harvest_failed` | 0 | — | — |
| `https://doi.org/10.7910/DVN/VVW76J` | `harvard_dataverse` | `harvest_failed` | 0 | — | — |
| `https://www.kaggle.com/datasets/mjshri23/life-expectancy-and-socio-economic-world-bank/versions/1` | `kaggle` | `harvested` | 3,306 | 10/10 | `e48399c10a77...` |
| `https://huggingface.co/datasets/Deydeyi/life-expectancy` | `huggingface` | `harvested` | 2,938 | 13/13 | `a0267ae738fd...` |
| `https://huggingface.co/datasets/HHS-Official/us-state-life-expectancy-by-sex-2020` | `huggingface` | `harvested` | 156 | 2/2 | `8e72a8af9951...` |
| `https://doi.org/10.7910/DVN/ODQWMF` | `harvard_dataverse` | `harvest_failed` | 0 | — | — |
| `https://www.kaggle.com/datasets/iamsouravbanerjee/human-development-index-dataset/versions/7` | `kaggle` | `harvested` | 195 | 10/10 | `595004251b02...` |
| `https://huggingface.co/datasets/jason1966/abbas829_life-expectancy-at-birth-total-years` | `huggingface` | `harvested` | 266 | 5/5 | `dcd75fc00a91...` |
| `https://huggingface.co/datasets/alexganea/refugees` | `huggingface` | `harvested` | 50,000 | 0/2 | `4f782924ba76...` |

## 2. Missing Values Audit (Computed from Harvested Files)

| Source | Variable | Exists? | % Missing | Unique Non-Null |
|---|---|---|---:|---:|
| `1` | `IncomeGroup` | Yes | 0.00% | 4 |
| `1` | `Prevelance of Undernourishment` | Yes | 20.69% | 399 |
| `1` | `Sanitation` | Yes | 37.72% | 1,941 |
| `1` | `Injuries` | Yes | 0.00% | 3,306 |
| `1` | `Health Expenditure %` | Yes | 5.44% | 3,126 |
| `1` | `Education Expenditure %` | Yes | 32.97% | 2,192 |
| `1` | `NonCommunicable` | Yes | 0.00% | 3,306 |
| `1` | `Life Expectancy World Bank` | Yes | 5.69% | 2,966 |
| `1` | `Communicable` | Yes | 0.00% | 3,306 |
| `1` | `Unemployment` | Yes | 9.20% | 2,151 |
| `life-expectancy` | `Income_composition_of_resources` | Yes | 5.68% | 625 |
| `life-expectancy` | `Total_expenditure` | Yes | 7.69% | 818 |
| `life-expectancy` | `percentage_expenditure` | Yes | 0.00% | 2,328 |
| `life-expectancy` | `Polio` | Yes | 0.65% | 73 |
| `life-expectancy` | `Schooling` | Yes | 5.55% | 173 |
| `life-expectancy` | `Adult_Mortality` | Yes | 0.34% | 425 |
| `life-expectancy` | `Measles_` | Yes | 0.00% | 958 |
| `life-expectancy` | `infant_deaths` | Yes | 0.00% | 209 |
| `life-expectancy` | `under-five_deaths_` | Yes | 0.00% | 252 |
| `life-expectancy` | `Alcohol` | Yes | 6.60% | 1,076 |
| `life-expectancy` | `Life_expectancy_` | Yes | 0.34% | 362 |
| `life-expectancy` | `Hepatitis_B` | Yes | 18.82% | 87 |
| `life-expectancy` | `_BMI_` | Yes | 1.16% | 608 |
| `us-state-life-expectancy-by-sex-2020` | `Quartile` | Yes | 0.00% | 13 |
| `us-state-life-expectancy-by-sex-2020` | `LE` | Yes | 0.00% | 87 |
| `7` | `Life Expectancy at Birth (1992)` | Yes | 0.00% | 195 |
| `7` | `Life Expectancy at Birth (1993)` | Yes | 0.00% | 195 |
| `7` | `Life Expectancy at Birth (1994)` | Yes | 0.00% | 195 |
| `7` | `Life Expectancy at Birth (1997)` | Yes | 0.00% | 195 |
| `7` | `Life Expectancy at Birth (1991)` | Yes | 0.00% | 195 |
| `7` | `Life Expectancy at Birth (1996)` | Yes | 0.00% | 195 |
| `7` | `Life Expectancy at Birth (1998)` | Yes | 0.00% | 195 |
| `7` | `Life Expectancy at Birth (1990)` | Yes | 0.00% | 195 |
| `7` | `Life Expectancy at Birth (1995)` | Yes | 0.00% | 194 |
| `7` | `Life Expectancy at Birth (1999)` | Yes | 0.00% | 195 |
| `abbas829_life-expectancy-at-birth-total-years` | `1973` | Yes | 0.75% | 261 |
| `abbas829_life-expectancy-at-birth-total-years` | `1966` | Yes | 0.75% | 261 |
| `abbas829_life-expectancy-at-birth-total-years` | `1970` | Yes | 0.75% | 260 |
| `abbas829_life-expectancy-at-birth-total-years` | `1972` | Yes | 0.75% | 260 |
| `abbas829_life-expectancy-at-birth-total-years` | `1969` | Yes | 0.75% | 261 |
| `refugees` | `LifeExpectancy` | **No** | 100.00% | 0 |
| `refugees` | `GDP` | **No** | 100.00% | 0 |

## 2b. Restored Variables & Units (`cdif-hf-restore.py` Cache)

| Source Dataset | Restored Variable | Unit | Description |
|---|---|---|---|
| `1` | `Country Name` | `—` | The common name of the country or territory. |
| `1` | `Country Code` | `—` | The three-letter ISO code assigned to the country. |
| `1` | `Region` | `—` | The geographic region of the world where the country is located. |
| `1` | `Income Group` | `—` | The classification of the country's income level. |
| `1` | `Year` | `—` | The calendar year of the observation, ranging from 2000 to 2019. |
| `1` | `Life Expectancy at Birth` | `yr` | The number of years a newborn infant would live if prevailing patterns of mortality at the time of b |
| `1` | `Prevalence of Undernourishment` | `%` | The percentage of the population whose habitual food consumption is insufficient to provide the diet |
| `1` | `Carbon Dioxide Emissions` | `kiloton` | Carbon dioxide emissions stemming from the burning of fossil fuels and the manufacture of cement, in |
| `1` | `Health Expenditure` | `%` | Level of current health expenditure expressed as a percentage of the Gross Domestic Product (GDP). |
| `1` | `Education Expenditure` | `%` | General government expenditure on education (current, capital, and transfers) expressed as a percent |
| `1` | `Unemployment Rate` | `%` | The percentage share of the total labor force that is without work but available for and seeking emp |
| `1` | `Corruption Index` | `rating` | CPIA rating (1-5) assessing transparency, accountability, and corruption in the public sector regard |
| `1` | `Sanitation Access` | `%` | The percentage of the population using safely managed sanitation services, including improved facili |
| `1` | `DALYs due to Injuries` | `DALY` | Disability-Adjusted Life Years (DALYs) lost due to injuries; one DALY represents the loss of the equ |
| `1` | `DALYs due to Communicable Diseases` | `DALY` | Disability-Adjusted Life Years (DALYs) lost due to communicable diseases; one DALY represents the lo |
| `1` | `DALYs due to Non-Communicable Diseases` | `DALY` | Disability-Adjusted Life Years (DALYs) lost due to non-communicable diseases; one DALY represents th |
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
| `us-state-life-expectancy-by-sex-2020` | `split name` | `—` | The name of the dataset split containing the record. |
| `us-state-life-expectancy-by-sex-2020` | `split` | `—` | The specific data split identifier. |
| `us-state-life-expectancy-by-sex-2020` | `state` | `—` | The U.S. state or District of Columbia for which the life expectancy estimate is provided. |
| `us-state-life-expectancy-by-sex-2020` | `sex` | `—` | The sex of the population group (Total, Male, or Female). |
| `us-state-life-expectancy-by-sex-2020` | `life expectancy` | `yr` | The estimated life expectancy at birth based on annual complete period life tables for 2020. |
| `us-state-life-expectancy-by-sex-2020` | `standard error` | `yr` | The standard error associated with the life expectancy estimate. |
| `us-state-life-expectancy-by-sex-2020` | `quartile` | `—` | The quartile ranking of the life expectancy estimate relative to other states. |
| `7` | `ISO 3166-1 alpha-3 Country Code` | `—` | The three-letter country code as defined by ISO 3166-1 alpha-3. |
| `7` | `Country Name` | `—` | The common name of the country or territory. |
| `7` | `Human Development Group` | `—` | Classification of countries based on their level of human development. |
| `7` | `UNDP Developing Region` | `—` | The regional classification for developing countries as defined by the UNDP. |
| `7` | `HDI Rank 2021` | `rank` | The global ranking of the country based on its Human Development Index score for the year 2021. |
| `7` | `Human Development Index 1990` | `—` | A summary measure of average achievement in key dimensions of human development for 1990, calculated |
| `7` | `Human Development Index 1991` | `—` | A summary measure of average achievement in key dimensions of human development for 1991, calculated |
| `7` | `Human Development Index 1992` | `—` | A summary measure of average achievement in key dimensions of human development for 1992, calculated |
| `7` | `Human Development Index 1993` | `—` | A summary measure of average achievement in key dimensions of human development for 1993, calculated |
| `7` | `Human Development Index 1994` | `—` | A summary measure of average achievement in key dimensions of human development for 1994, calculated |
| `7` | `Human Development Index 1995` | `—` | A summary measure of average achievement in key dimensions of human development for 1995, calculated |
| `7` | `Human Development Index 1996` | `—` | A summary measure of average achievement in key dimensions of human development for 1996, calculated |
| `7` | `Human Development Index 1997` | `—` | A summary measure of average achievement in key dimensions of human development for 1997, calculated |
| `7` | `Human Development Index 1998` | `—` | A summary measure of average achievement in key dimensions of human development for 1998, calculated |
| `7` | `Human Development Index 1999` | `—` | A summary measure of average achievement in key dimensions of human development for 1999, calculated |
| `7` | `Human Development Index 2000` | `—` | A summary measure of average achievement in key dimensions of human development for 2000, calculated |
| `7` | `Human Development Index 2001` | `—` | A summary measure of average achievement in key dimensions of human development for 2001, calculated |
| `7` | `Human Development Index 2002` | `—` | A summary measure of average achievement in key dimensions of human development for 2002, calculated |
| `7` | `Human Development Index 2003` | `—` | A summary measure of average achievement in key dimensions of human development for 2003, calculated |
| `7` | `Human Development Index 2004` | `—` | A summary measure of average achievement in key dimensions of human development for 2004, calculated |
| `7` | `Human Development Index 2005` | `—` | A summary measure of average achievement in key dimensions of human development for 2005, calculated |
| `7` | `Human Development Index 2006` | `—` | A summary measure of average achievement in key dimensions of human development for 2006, calculated |
| `7` | `Human Development Index 2007` | `—` | A summary measure of average achievement in key dimensions of human development for 2007, calculated |
| `7` | `Human Development Index 2008` | `—` | A summary measure of average achievement in key dimensions of human development for 2008, calculated |
| `7` | `Human Development Index 2009` | `—` | A summary measure of average achievement in key dimensions of human development for 2009, calculated |
| `7` | `Human Development Index 2010` | `—` | A summary measure of average achievement in key dimensions of human development for 2010, calculated |
| `7` | `Human Development Index 2011` | `—` | A summary measure of average achievement in key dimensions of human development for 2011, calculated |
| `7` | `Human Development Index 2012` | `—` | A summary measure of average achievement in key dimensions of human development for 2012, calculated |
| `7` | `Human Development Index 2013` | `—` | A summary measure of average achievement in key dimensions of human development for 2013, calculated |
| `7` | `Human Development Index 2014` | `—` | A summary measure of average achievement in key dimensions of human development for 2014, calculated |
| `7` | `Human Development Index 2015` | `—` | A summary measure of average achievement in key dimensions of human development for 2015, calculated |
| `7` | `Human Development Index 2016` | `—` | A summary measure of average achievement in key dimensions of human development for 2016, calculated |
| `7` | `Human Development Index 2017` | `—` | A summary measure of average achievement in key dimensions of human development for 2017, calculated |
| `7` | `Human Development Index 2018` | `—` | A summary measure of average achievement in key dimensions of human development for 2018, calculated |
| `7` | `Human Development Index 2019` | `—` | A summary measure of average achievement in key dimensions of human development for 2019, calculated |
| `7` | `Human Development Index 2020` | `—` | A summary measure of average achievement in key dimensions of human development for 2020, calculated |
| `7` | `Human Development Index 2021` | `—` | A summary measure of average achievement in key dimensions of human development for 2021, calculated |
| `7` | `Life Expectancy at Birth 1990` | `yr` | The average number of years a newborn is expected to live in 1990, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 1991` | `yr` | The average number of years a newborn is expected to live in 1991, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 1992` | `yr` | The average number of years a newborn is expected to live in 1992, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 1993` | `yr` | The average number of years a newborn is expected to live in 1993, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 1994` | `yr` | The average number of years a newborn is expected to live in 1994, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 1995` | `yr` | The average number of years a newborn is expected to live in 1995, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 1996` | `yr` | The average number of years a newborn is expected to live in 1996, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 1997` | `yr` | The average number of years a newborn is expected to live in 1997, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 1998` | `yr` | The average number of years a newborn is expected to live in 1998, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 1999` | `yr` | The average number of years a newborn is expected to live in 1999, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2000` | `yr` | The average number of years a newborn is expected to live in 2000, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2001` | `yr` | The average number of years a newborn is expected to live in 2001, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2002` | `yr` | The average number of years a newborn is expected to live in 2002, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2003` | `yr` | The average number of years a newborn is expected to live in 2003, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2004` | `yr` | The average number of years a newborn is expected to live in 2004, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2005` | `yr` | The average number of years a newborn is expected to live in 2005, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2006` | `yr` | The average number of years a newborn is expected to live in 2006, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2007` | `yr` | The average number of years a newborn is expected to live in 2007, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2008` | `yr` | The average number of years a newborn is expected to live in 2008, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2009` | `yr` | The average number of years a newborn is expected to live in 2009, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2010` | `yr` | The average number of years a newborn is expected to live in 2010, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2011` | `yr` | The average number of years a newborn is expected to live in 2011, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2012` | `yr` | The average number of years a newborn is expected to live in 2012, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2013` | `yr` | The average number of years a newborn is expected to live in 2013, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2014` | `yr` | The average number of years a newborn is expected to live in 2014, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2015` | `yr` | The average number of years a newborn is expected to live in 2015, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2016` | `yr` | The average number of years a newborn is expected to live in 2016, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2017` | `yr` | The average number of years a newborn is expected to live in 2017, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2018` | `yr` | The average number of years a newborn is expected to live in 2018, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2019` | `yr` | The average number of years a newborn is expected to live in 2019, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2020` | `yr` | The average number of years a newborn is expected to live in 2020, used to assess the health dimensi |
| `7` | `Life Expectancy at Birth 2021` | `yr` | The average number of years a newborn is expected to live in 2021, used to assess the health dimensi |
| `7` | `Expected Years of Schooling 1990` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 1990. |
| `7` | `Expected Years of Schooling 1991` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 1991. |
| `7` | `Expected Years of Schooling 1992` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 1992. |
| `7` | `Expected Years of Schooling 1993` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 1993. |
| `7` | `Expected Years of Schooling 1994` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 1994. |
| `7` | `Expected Years of Schooling 1995` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 1995. |
| `7` | `Expected Years of Schooling 1996` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 1996. |
| `7` | `Expected Years of Schooling 1997` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 1997. |
| `7` | `Expected Years of Schooling 1998` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 1998. |
| `7` | `Expected Years of Schooling 1999` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 1999. |
| `7` | `Expected Years of Schooling 2000` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2000. |
| `7` | `Expected Years of Schooling 2001` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2001. |
| `7` | `Expected Years of Schooling 2002` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2002. |
| `7` | `Expected Years of Schooling 2003` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2003. |
| `7` | `Expected Years of Schooling 2004` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2004. |
| `7` | `Expected Years of Schooling 2005` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2005. |
| `7` | `Expected Years of Schooling 2006` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2006. |
| `7` | `Expected Years of Schooling 2007` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2007. |
| `7` | `Expected Years of Schooling 2008` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2008. |
| `7` | `Expected Years of Schooling 2009` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2009. |
| `7` | `Expected Years of Schooling 2010` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2010. |
| `7` | `Expected Years of Schooling 2011` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2011. |
| `7` | `Expected Years of Schooling 2012` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2012. |
| `7` | `Expected Years of Schooling 2013` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2013. |
| `7` | `Expected Years of Schooling 2014` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2014. |
| `7` | `Expected Years of Schooling 2015` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2015. |
| `7` | `Expected Years of Schooling 2016` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2016. |
| `7` | `Expected Years of Schooling 2017` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2017. |
| `7` | `Expected Years of Schooling 2018` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2018. |
| `7` | `Expected Years of Schooling 2019` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2019. |
| `7` | `Expected Years of Schooling 2020` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2020. |
| `7` | `Expected Years of Schooling 2021` | `yr` | The number of years of schooling that a child of school entering age is expected to receive in 2021. |
| `7` | `Mean Years of Schooling 1990` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 1990. |
| `7` | `Mean Years of Schooling 1991` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 1991. |
| `7` | `Mean Years of Schooling 1992` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 1992. |
| `7` | `Mean Years of Schooling 1993` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 1993. |
| `7` | `Mean Years of Schooling 1994` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 1994. |
| `7` | `Mean Years of Schooling 1995` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 1995. |
| `7` | `Mean Years of Schooling 1996` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 1996. |
| `7` | `Mean Years of Schooling 1997` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 1997. |
| `7` | `Mean Years of Schooling 1998` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 1998. |
| `7` | `Mean Years of Schooling 1999` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 1999. |
| `7` | `Mean Years of Schooling 2000` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2000. |
| `7` | `Mean Years of Schooling 2001` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2001. |
| `7` | `Mean Years of Schooling 2002` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2002. |
| `7` | `Mean Years of Schooling 2003` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2003. |
| `7` | `Mean Years of Schooling 2004` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2004. |
| `7` | `Mean Years of Schooling 2005` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2005. |
| `7` | `Mean Years of Schooling 2006` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2006. |
| `7` | `Mean Years of Schooling 2007` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2007. |
| `7` | `Mean Years of Schooling 2008` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2008. |
| `7` | `Mean Years of Schooling 2009` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2009. |
| `7` | `Mean Years of Schooling 2010` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2010. |
| `7` | `Mean Years of Schooling 2011` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2011. |
| `7` | `Mean Years of Schooling 2012` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2012. |
| `7` | `Mean Years of Schooling 2013` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2013. |
| `7` | `Mean Years of Schooling 2014` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2014. |
| `7` | `Mean Years of Schooling 2015` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2015. |
| `7` | `Mean Years of Schooling 2016` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2016. |
| `7` | `Mean Years of Schooling 2017` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2017. |
| `7` | `Mean Years of Schooling 2018` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2018. |
| `7` | `Mean Years of Schooling 2019` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2019. |
| `7` | `Mean Years of Schooling 2020` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2020. |
| `7` | `Mean Years of Schooling 2021` | `yr` | The average number of years of schooling completed by adults aged 25 years and older in 2021. |
| `7` | `GNI Per Capita 1990` | `USD` | Gross National Income per capita for 1990, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 1991` | `USD` | Gross National Income per capita for 1991, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 1992` | `USD` | Gross National Income per capita for 1992, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 1993` | `USD` | Gross National Income per capita for 1993, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 1994` | `USD` | Gross National Income per capita for 1994, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 1995` | `USD` | Gross National Income per capita for 1995, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 1996` | `USD` | Gross National Income per capita for 1996, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 1997` | `USD` | Gross National Income per capita for 1997, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 1998` | `USD` | Gross National Income per capita for 1998, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 1999` | `USD` | Gross National Income per capita for 1999, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2000` | `USD` | Gross National Income per capita for 2000, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2001` | `USD` | Gross National Income per capita for 2001, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2002` | `USD` | Gross National Income per capita for 2002, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2003` | `USD` | Gross National Income per capita for 2003, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2004` | `USD` | Gross National Income per capita for 2004, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2005` | `USD` | Gross National Income per capita for 2005, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2006` | `USD` | Gross National Income per capita for 2006, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2007` | `USD` | Gross National Income per capita for 2007, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2008` | `USD` | Gross National Income per capita for 2008, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2009` | `USD` | Gross National Income per capita for 2009, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2010` | `USD` | Gross National Income per capita for 2010, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2011` | `USD` | Gross National Income per capita for 2011, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2012` | `USD` | Gross National Income per capita for 2012, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2013` | `USD` | Gross National Income per capita for 2013, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2014` | `USD` | Gross National Income per capita for 2014, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2015` | `USD` | Gross National Income per capita for 2015, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2016` | `USD` | Gross National Income per capita for 2016, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2017` | `USD` | Gross National Income per capita for 2017, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2018` | `USD` | Gross National Income per capita for 2018, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2019` | `USD` | Gross National Income per capita for 2019, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2020` | `USD` | Gross National Income per capita for 2020, used to measure the standard of living dimension of HDI. |
| `7` | `GNI Per Capita 2021` | `USD` | Gross National Income per capita for 2021, used to measure the standard of living dimension of HDI. |
| `7` | `GDI Group 2021` | `—` | Classification group based on the Gender Development Index for 2021. |
| `7` | `Gender Development Index 1990` | `—` | A composite index used to measure gender disparity in human development for 1990. |
| `7` | `Gender Development Index 1991` | `—` | A composite index used to measure gender disparity in human development for 1991. |
| `7` | `Gender Development Index 1992` | `—` | A composite index used to measure gender disparity in human development for 1992. |
| `7` | `Gender Development Index 1993` | `—` | A composite index used to measure gender disparity in human development for 1993. |
| `7` | `Gender Development Index 1994` | `—` | A composite index used to measure gender disparity in human development for 1994. |
| `7` | `Gender Development Index 1995` | `—` | A composite index used to measure gender disparity in human development for 1995. |
| `7` | `Gender Development Index 1996` | `—` | A composite index used to measure gender disparity in human development for 1996. |
| `7` | `Gender Development Index 1997` | `—` | A composite index used to measure gender disparity in human development for 1997. |
| `7` | `Gender Development Index 1998` | `—` | A composite index used to measure gender disparity in human development for 1998. |
| `7` | `Gender Development Index 1999` | `—` | A composite index used to measure gender disparity in human development for 1999. |
| `7` | `Gender Development Index 2000` | `—` | A composite index used to measure gender disparity in human development for 2000. |
| `7` | `Gender Development Index 2001` | `—` | A composite index used to measure gender disparity in human development for 2001. |
| `7` | `Gender Development Index 2002` | `—` | A composite index used to measure gender disparity in human development for 2002. |
| `7` | `Gender Development Index 2003` | `—` | A composite index used to measure gender disparity in human development for 2003. |
| `7` | `Gender Development Index 2004` | `—` | A composite index used to measure gender disparity in human development for 2004. |
| `7` | `Gender Development Index 2005` | `—` | A composite index used to measure gender disparity in human development for 2005. |
| `7` | `Gender Development Index 2006` | `—` | A composite index used to measure gender disparity in human development for 2006. |
| `7` | `Gender Development Index 2007` | `—` | A composite index used to measure gender disparity in human development for 2007. |
| `7` | `Gender Development Index 2008` | `—` | A composite index used to measure gender disparity in human development for 2008. |
| `7` | `Gender Development Index 2009` | `—` | A composite index used to measure gender disparity in human development for 2009. |
| `7` | `Gender Development Index 2010` | `—` | A composite index used to measure gender disparity in human development for 2010. |
| `7` | `Gender Development Index 2011` | `—` | A composite index used to measure gender disparity in human development for 2011. |
| `7` | `Gender Development Index 2012` | `—` | A composite index used to measure gender disparity in human development for 2012. |
| `7` | `Gender Development Index 2013` | `—` | A composite index used to measure gender disparity in human development for 2013. |
| `7` | `Gender Development Index 2014` | `—` | A composite index used to measure gender disparity in human development for 2014. |
| `7` | `Gender Development Index 2015` | `—` | A composite index used to measure gender disparity in human development for 2015. |
| `7` | `Gender Development Index 2016` | `—` | A composite index used to measure gender disparity in human development for 2016. |
| `7` | `Gender Development Index 2017` | `—` | A composite index used to measure gender disparity in human development for 2017. |
| `7` | `Gender Development Index 2018` | `—` | A composite index used to measure gender disparity in human development for 2018. |
| `7` | `Gender Development Index 2019` | `—` | A composite index used to measure gender disparity in human development for 2019. |
| `7` | `Gender Development Index 2020` | `—` | A composite index used to measure gender disparity in human development for 2020. |
| `7` | `Gender Development Index 2021` | `—` | A composite index used to measure gender disparity in human development for 2021. |
| `7` | `Human Development Index Female 1990` | `—` | The Human Development Index calculated specifically for the female population in 1990. |
| `7` | `Human Development Index Female 1991` | `—` | The Human Development Index calculated specifically for the female population in 1991. |
| `7` | `Human Development Index Female 1992` | `—` | The Human Development Index calculated specifically for the female population in 1992. |
| `7` | `Human Development Index Female 1993` | `—` | The Human Development Index calculated specifically for the female population in 1993. |
| `7` | `Human Development Index Female 1994` | `—` | The Human Development Index calculated specifically for the female population in 1994. |
| `7` | `Human Development Index Female 1995` | `—` | The Human Development Index calculated specifically for the female population in 1995. |
| `7` | `Human Development Index Female 1996` | `—` | The Human Development Index calculated specifically for the female population in 1996. |
| `7` | `Human Development Index Female 1997` | `—` | The Human Development Index calculated specifically for the female population in 1997. |
| `7` | `Human Development Index Female 1998` | `—` | The Human Development Index calculated specifically for the female population in 1998. |
| `7` | `Human Development Index Female 1999` | `—` | The Human Development Index calculated specifically for the female population in 1999. |
| `7` | `Human Development Index Female 2000` | `—` | The Human Development Index calculated specifically for the female population in 2000. |
| `7` | `Human Development Index Female 2001` | `—` | The Human Development Index calculated specifically for the female population in 2001. |
| `7` | `Human Development Index Female 2002` | `—` | The Human Development Index calculated specifically for the female population in 2002. |
| `7` | `Human Development Index Female 2003` | `—` | The Human Development Index calculated specifically for the female population in 2003. |
| `7` | `Human Development Index Female 2004` | `—` | The Human Development Index calculated specifically for the female population in 2004. |
| `7` | `Human Development Index Female 2005` | `—` | The Human Development Index calculated specifically for the female population in 2005. |
| `7` | `Human Development Index Female 2006` | `—` | The Human Development Index calculated specifically for the female population in 2006. |
| `7` | `Human Development Index Female 2007` | `—` | The Human Development Index calculated specifically for the female population in 2007. |
| `7` | `Human Development Index Female 2008` | `—` | The Human Development Index calculated specifically for the female population in 2008. |
| `7` | `Human Development Index Female 2009` | `—` | The Human Development Index calculated specifically for the female population in 2009. |
| `7` | `Human Development Index Female 2010` | `—` | The Human Development Index calculated specifically for the female population in 2010. |
| `7` | `Human Development Index Female 2011` | `—` | The Human Development Index calculated specifically for the female population in 2011. |
| `7` | `Human Development Index Female 2012` | `—` | The Human Development Index calculated specifically for the female population in 2012. |
| `7` | `Human Development Index Female 2013` | `—` | The Human Development Index calculated specifically for the female population in 2013. |
| `7` | `Human Development Index Female 2014` | `—` | The Human Development Index calculated specifically for the female population in 2014. |
| `7` | `Human Development Index Female 2015` | `—` | The Human Development Index calculated specifically for the female population in 2015. |
| `7` | `Human Development Index Female 2016` | `—` | The Human Development Index calculated specifically for the female population in 2016. |
| `7` | `Human Development Index Female 2017` | `—` | The Human Development Index calculated specifically for the female population in 2017. |
| `7` | `Human Development Index Female 2018` | `—` | The Human Development Index calculated specifically for the female population in 2018. |
| `7` | `Human Development Index Female 2019` | `—` | The Human Development Index calculated specifically for the female population in 2019. |
| `7` | `Human Development Index Female 2020` | `—` | The Human Development Index calculated specifically for the female population in 2020. |
| `7` | `Human Development Index Female 2021` | `—` | The Human Development Index calculated specifically for the female population in 2021. |
| `7` | `Life Expectancy at Birth Female 1990` | `yr` | The average number of years a female newborn is expected to live in 1990. |
| `7` | `Life Expectancy at Birth Female 1991` | `yr` | The average number of years a female newborn is expected to live in 1991. |
| `7` | `Life Expectancy at Birth Female 1992` | `yr` | The average number of years a female newborn is expected to live in 1992. |
| `7` | `Life Expectancy at Birth Female 1993` | `yr` | The average number of years a female newborn is expected to live in 1993. |
| `7` | `Life Expectancy at Birth Female 1994` | `yr` | The average number of years a female newborn is expected to live in 1994. |
| `7` | `Life Expectancy at Birth Female 1995` | `yr` | The average number of years a female newborn is expected to live in 1995. |
| `7` | `Life Expectancy at Birth Female 1996` | `yr` | The average number of years a female newborn is expected to live in 1996. |
| `7` | `Life Expectancy at Birth Female 1997` | `yr` | The average number of years a female newborn is expected to live in 1997. |
| `7` | `Life Expectancy at Birth Female 1998` | `yr` | The average number of years a female newborn is expected to live in 1998. |
| `7` | `Life Expectancy at Birth Female 1999` | `yr` | The average number of years a female newborn is expected to live in 1999. |
| `7` | `Life Expectancy at Birth Female 2000` | `yr` | The average number of years a female newborn is expected to live in 2000. |
| `7` | `Life Expectancy at Birth Female 2001` | `yr` | The average number of years a female newborn is expected to live in 2001. |
| `7` | `Life Expectancy at Birth Female 2002` | `yr` | The average number of years a female newborn is expected to live in 2002. |
| `7` | `Life Expectancy at Birth Female 2003` | `yr` | The average number of years a female newborn is expected to live in 2003. |
| `7` | `Life Expectancy at Birth Female 2004` | `yr` | The average number of years a female newborn is expected to live in 2004. |
| `7` | `Life Expectancy at Birth Female 2005` | `yr` | The average number of years a female newborn is expected to live in 2005. |
| `7` | `Life Expectancy at Birth Female 2006` | `yr` | The average number of years a female newborn is expected to live in 2006. |
| `7` | `Life Expectancy at Birth Female 2007` | `yr` | The average number of years a female newborn is expected to live in 2007. |
| `7` | `Life Expectancy at Birth Female 2008` | `yr` | The average number of years a female newborn is expected to live in 2008. |
| `7` | `Life Expectancy at Birth Female 2009` | `yr` | The average number of years a female newborn is expected to live in 2009. |
| `7` | `Life Expectancy at Birth Female 2010` | `yr` | The average number of years a female newborn is expected to live in 2010. |
| `7` | `Life Expectancy at Birth Female 2011` | `yr` | The average number of years a female newborn is expected to live in 2011. |
| `7` | `Life Expectancy at Birth Female 2012` | `yr` | The average number of years a female newborn is expected to live in 2012. |
| `7` | `Life Expectancy at Birth Female 2013` | `yr` | The average number of years a female newborn is expected to live in 2013. |
| `7` | `Life Expectancy at Birth Female 2014` | `yr` | The average number of years a female newborn is expected to live in 2014. |
| `7` | `Life Expectancy at Birth Female 2015` | `yr` | The average number of years a female newborn is expected to live in 2015. |
| `7` | `Life Expectancy at Birth Female 2016` | `yr` | The average number of years a female newborn is expected to live in 2016. |
| `7` | `Life Expectancy at Birth Female 2017` | `yr` | The average number of years a female newborn is expected to live in 2017. |
| `7` | `Life Expectancy at Birth Female 2018` | `yr` | The average number of years a female newborn is expected to live in 2018. |
| `7` | `Life Expectancy at Birth Female 2019` | `yr` | The average number of years a female newborn is expected to live in 2019. |
| `7` | `Life Expectancy at Birth Female 2020` | `yr` | The average number of years a female newborn is expected to live in 2020. |
| `7` | `Life Expectancy at Birth Female 2021` | `yr` | The average number of years a female newborn is expected to live in 2021. |
| `7` | `Expected Years of Schooling Female 1990` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 1991` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 1992` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 1993` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 1994` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 1995` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 1996` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 1997` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 1998` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 1999` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2000` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2001` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2002` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2003` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2004` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2005` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2006` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2007` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2008` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2009` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2010` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2011` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2012` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2013` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2014` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2015` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2016` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2017` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2018` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2019` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2020` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Expected Years of Schooling Female 2021` | `yr` | The number of years of schooling that a female child of school entering age is expected to receive i |
| `7` | `Mean Years of Schooling Female 1990` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 1990. |
| `7` | `Mean Years of Schooling Female 1991` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 1991. |
| `7` | `Mean Years of Schooling Female 1992` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 1992. |
| `7` | `Mean Years of Schooling Female 1993` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 1993. |
| `7` | `Mean Years of Schooling Female 1994` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 1994. |
| `7` | `Mean Years of Schooling Female 1995` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 1995. |
| `7` | `Mean Years of Schooling Female 1996` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 1996. |
| `7` | `Mean Years of Schooling Female 1997` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 1997. |
| `7` | `Mean Years of Schooling Female 1998` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 1998. |
| `7` | `Mean Years of Schooling Female 1999` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 1999. |
| `7` | `Mean Years of Schooling Female 2000` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2000. |
| `7` | `Mean Years of Schooling Female 2001` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2001. |
| `7` | `Mean Years of Schooling Female 2002` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2002. |
| `7` | `Mean Years of Schooling Female 2003` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2003. |
| `7` | `Mean Years of Schooling Female 2004` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2004. |
| `7` | `Mean Years of Schooling Female 2005` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2005. |
| `7` | `Mean Years of Schooling Female 2006` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2006. |
| `7` | `Mean Years of Schooling Female 2007` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2007. |
| `7` | `Mean Years of Schooling Female 2008` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2008. |
| `7` | `Mean Years of Schooling Female 2009` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2009. |
| `7` | `Mean Years of Schooling Female 2010` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2010. |
| `7` | `Mean Years of Schooling Female 2011` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2011. |
| `7` | `Mean Years of Schooling Female 2012` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2012. |
| `7` | `Mean Years of Schooling Female 2013` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2013. |
| `7` | `Mean Years of Schooling Female 2014` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2014. |
| `7` | `Mean Years of Schooling Female 2015` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2015. |
| `7` | `Mean Years of Schooling Female 2016` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2016. |
| `7` | `Mean Years of Schooling Female 2017` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2017. |
| `7` | `Mean Years of Schooling Female 2018` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2018. |
| `7` | `Mean Years of Schooling Female 2019` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2019. |
| `7` | `Mean Years of Schooling Female 2020` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2020. |
| `7` | `Mean Years of Schooling Female 2021` | `yr` | The average number of years of schooling completed by female adults aged 25 years and older in 2021. |
| `7` | `GNI Per Capita Female 1990` | `USD` | Gross National Income per capita for the female population in 1990. |
| `7` | `GNI Per Capita Female 1991` | `USD` | Gross National Income per capita for the female population in 1991. |
| `7` | `GNI Per Capita Female 1992` | `USD` | Gross National Income per capita for the female population in 1992. |
| `7` | `GNI Per Capita Female 1993` | `USD` | Gross National Income per capita for the female population in 1993. |
| `7` | `GNI Per Capita Female 1994` | `USD` | Gross National Income per capita for the female population in 1994. |
| `7` | `GNI Per Capita Female 1995` | `USD` | Gross National Income per capita for the female population in 1995. |
| `7` | `GNI Per Capita Female 1996` | `USD` | Gross National Income per capita for the female population in 1996. |
| `7` | `GNI Per Capita Female 1997` | `USD` | Gross National Income per capita for the female population in 1997. |
| `7` | `GNI Per Capita Female 1998` | `USD` | Gross National Income per capita for the female population in 1998. |
| `7` | `GNI Per Capita Female 1999` | `USD` | Gross National Income per capita for the female population in 1999. |
| `7` | `GNI Per Capita Female 2000` | `USD` | Gross National Income per capita for the female population in 2000. |
| `7` | `GNI Per Capita Female 2001` | `USD` | Gross National Income per capita for the female population in 2001. |
| `7` | `GNI Per Capita Female 2002` | `USD` | Gross National Income per capita for the female population in 2002. |
| `7` | `GNI Per Capita Female 2003` | `USD` | Gross National Income per capita for the female population in 2003. |
| `7` | `GNI Per Capita Female 2004` | `USD` | Gross National Income per capita for the female population in 2004. |
| `7` | `GNI Per Capita Female 2005` | `USD` | Gross National Income per capita for the female population in 2005. |
| `7` | `GNI Per Capita Female 2006` | `USD` | Gross National Income per capita for the female population in 2006. |
| `7` | `GNI Per Capita Female 2007` | `USD` | Gross National Income per capita for the female population in 2007. |
| `7` | `GNI Per Capita Female 2008` | `USD` | Gross National Income per capita for the female population in 2008. |
| `7` | `GNI Per Capita Female 2009` | `USD` | Gross National Income per capita for the female population in 2009. |
| `7` | `GNI Per Capita Female 2010` | `USD` | Gross National Income per capita for the female population in 2010. |
| `7` | `GNI Per Capita Female 2011` | `USD` | Gross National Income per capita for the female population in 2011. |
| `7` | `GNI Per Capita Female 2012` | `USD` | Gross National Income per capita for the female population in 2012. |
| `7` | `GNI Per Capita Female 2013` | `USD` | Gross National Income per capita for the female population in 2013. |
| `7` | `GNI Per Capita Female 2014` | `USD` | Gross National Income per capita for the female population in 2014. |
| `7` | `GNI Per Capita Female 2015` | `USD` | Gross National Income per capita for the female population in 2015. |
| `7` | `GNI Per Capita Female 2016` | `USD` | Gross National Income per capita for the female population in 2016. |
| `7` | `GNI Per Capita Female 2017` | `USD` | Gross National Income per capita for the female population in 2017. |
| `7` | `GNI Per Capita Female 2018` | `USD` | Gross National Income per capita for the female population in 2018. |
| `7` | `GNI Per Capita Female 2019` | `USD` | Gross National Income per capita for the female population in 2019. |
| `7` | `GNI Per Capita Female 2020` | `USD` | Gross National Income per capita for the female population in 2020. |
| `7` | `GNI Per Capita Female 2021` | `USD` | Gross National Income per capita for the female population in 2021. |
| `7` | `Human Development Index Male 1990` | `—` | The Human Development Index calculated specifically for the male population in 1990. |
| `7` | `Human Development Index Male 1991` | `—` | The Human Development Index calculated specifically for the male population in 1991. |
| `7` | `Human Development Index Male 1992` | `—` | The Human Development Index calculated specifically for the male population in 1992. |
| `7` | `Human Development Index Male 1993` | `—` | The Human Development Index calculated specifically for the male population in 1993. |
| `7` | `Human Development Index Male 1994` | `—` | The Human Development Index calculated specifically for the male population in 1994. |
| `7` | `Human Development Index Male 1995` | `—` | The Human Development Index calculated specifically for the male population in 1995. |
| `7` | `Human Development Index Male 1996` | `—` | The Human Development Index calculated specifically for the male population in 1996. |
| `7` | `Human Development Index Male 1997` | `—` | The Human Development Index calculated specifically for the male population in 1997. |
| `7` | `Human Development Index Male 1998` | `—` | The Human Development Index calculated specifically for the male population in 1998. |
| `7` | `Human Development Index Male 1999` | `—` | The Human Development Index calculated specifically for the male population in 1999. |
| `7` | `Human Development Index Male 2000` | `—` | The Human Development Index calculated specifically for the male population in 2000. |
| `7` | `Human Development Index Male 2001` | `—` | The Human Development Index calculated specifically for the male population in 2001. |
| `7` | `Human Development Index Male 2002` | `—` | The Human Development Index calculated specifically for the male population in 2002. |
| `7` | `Human Development Index Male 2003` | `—` | The Human Development Index calculated specifically for the male population in 2003. |
| `7` | `Human Development Index Male 2004` | `—` | The Human Development Index calculated specifically for the male population in 2004. |
| `7` | `Human Development Index Male 2005` | `—` | The Human Development Index calculated specifically for the male population in 2005. |
| `7` | `Human Development Index Male 2006` | `—` | The Human Development Index calculated specifically for the male population in 2006. |
| `7` | `Human Development Index Male 2007` | `—` | The Human Development Index calculated specifically for the male population in 2007. |
| `7` | `Human Development Index Male 2008` | `—` | The Human Development Index calculated specifically for the male population in 2008. |
| `7` | `Human Development Index Male 2009` | `—` | The Human Development Index calculated specifically for the male population in 2009. |
| `7` | `Human Development Index Male 2010` | `—` | The Human Development Index calculated specifically for the male population in 2010. |
| `7` | `Human Development Index Male 2011` | `—` | The Human Development Index calculated specifically for the male population in 2011. |
| `7` | `Human Development Index Male 2012` | `—` | The Human Development Index calculated specifically for the male population in 2012. |
| `7` | `Human Development Index Male 2013` | `—` | The Human Development Index calculated specifically for the male population in 2013. |
| `7` | `Human Development Index Male 2014` | `—` | The Human Development Index calculated specifically for the male population in 2014. |
| `7` | `Human Development Index Male 2015` | `—` | The Human Development Index calculated specifically for the male population in 2015. |
| `7` | `Human Development Index Male 2016` | `—` | The Human Development Index calculated specifically for the male population in 2016. |
| `7` | `Human Development Index Male 2017` | `—` | The Human Development Index calculated specifically for the male population in 2017. |
| `7` | `Human Development Index Male 2018` | `—` | The Human Development Index calculated specifically for the male population in 2018. |
| `7` | `Human Development Index Male 2019` | `—` | The Human Development Index calculated specifically for the male population in 2019. |
| `7` | `Human Development Index Male 2020` | `—` | The Human Development Index calculated specifically for the male population in 2020. |
| `7` | `Human Development Index Male 2021` | `—` | The Human Development Index calculated specifically for the male population in 2021. |
| `7` | `Life Expectancy at Birth Male 1990` | `yr` | The average number of years a male newborn is expected to live in 1990. |
| `7` | `Life Expectancy at Birth Male 1991` | `yr` | The average number of years a male newborn is expected to live in 1991. |
| `7` | `Life Expectancy at Birth Male 1992` | `yr` | The average number of years a male newborn is expected to live in 1992. |
| `7` | `Life Expectancy at Birth Male 1993` | `yr` | The average number of years a male newborn is expected to live in 1993. |
| `7` | `Life Expectancy at Birth Male 1994` | `yr` | The average number of years a male newborn is expected to live in 1994. |
| `7` | `Life Expectancy at Birth Male 1995` | `yr` | The average number of years a male newborn is expected to live in 1995. |
| `7` | `Life Expectancy at Birth Male 1996` | `yr` | The average number of years a male newborn is expected to live in 1996. |
| `7` | `Life Expectancy at Birth Male 1997` | `yr` | The average number of years a male newborn is expected to live in 1997. |
| `7` | `Life Expectancy at Birth Male 1998` | `yr` | The average number of years a male newborn is expected to live in 1998. |
| `7` | `Life Expectancy at Birth Male 1999` | `yr` | The average number of years a male newborn is expected to live in 1999. |
| `7` | `Life Expectancy at Birth Male 2000` | `yr` | The average number of years a male newborn is expected to live in 2000. |
| `7` | `Life Expectancy at Birth Male 2001` | `yr` | The average number of years a male newborn is expected to live in 2001. |
| `7` | `Life Expectancy at Birth Male 2002` | `yr` | The average number of years a male newborn is expected to live in 2002. |
| `7` | `Life Expectancy at Birth Male 2003` | `yr` | The average number of years a male newborn is expected to live in 2003. |
| `7` | `Life Expectancy at Birth Male 2004` | `yr` | The average number of years a male newborn is expected to live in 2004. |
| `7` | `Life Expectancy at Birth Male 2005` | `yr` | The average number of years a male newborn is expected to live in 2005. |
| `7` | `Life Expectancy at Birth Male 2006` | `yr` | The average number of years a male newborn is expected to live in 2006. |
| `7` | `Life Expectancy at Birth Male 2007` | `yr` | The average number of years a male newborn is expected to live in 2007. |
| `7` | `Life Expectancy at Birth Male 2008` | `yr` | The average number of years a male newborn is expected to live in 2008. |
| `7` | `Life Expectancy at Birth Male 2009` | `yr` | The average number of years a male newborn is expected to live in 2009. |
| `7` | `Life Expectancy at Birth Male 2010` | `yr` | The average number of years a male newborn is expected to live in 2010. |
| `7` | `Life Expectancy at Birth Male 2011` | `yr` | The average number of years a male newborn is expected to live in 2011. |
| `7` | `Life Expectancy at Birth Male 2012` | `yr` | The average number of years a male newborn is expected to live in 2012. |
| `7` | `Life Expectancy at Birth Male 2013` | `yr` | The average number of years a male newborn is expected to live in 2013. |
| `7` | `Life Expectancy at Birth Male 2014` | `yr` | The average number of years a male newborn is expected to live in 2014. |
| `7` | `Life Expectancy at Birth Male 2015` | `yr` | The average number of years a male newborn is expected to live in 2015. |
| `7` | `Life Expectancy at Birth Male 2016` | `yr` | The average number of years a male newborn is expected to live in 2016. |
| `7` | `Life Expectancy at Birth Male 2017` | `yr` | The average number of years a male newborn is expected to live in 2017. |
| `7` | `Life Expectancy at Birth Male 2018` | `yr` | The average number of years a male newborn is expected to live in 2018. |
| `7` | `Life Expectancy at Birth Male 2019` | `yr` | The average number of years a male newborn is expected to live in 2019. |
| `7` | `Life Expectancy at Birth Male 2020` | `yr` | The average number of years a male newborn is expected to live in 2020. |
| `7` | `Life Expectancy at Birth Male 2021` | `yr` | The average number of years a male newborn is expected to live in 2021. |
| `7` | `Expected Years of Schooling Male 1990` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 1991` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 1992` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 1993` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 1994` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 1995` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 1996` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 1997` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 1998` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 1999` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2000` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2001` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2002` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2003` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2004` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2005` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2006` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2007` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2008` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2009` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2010` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2011` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2012` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2013` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2014` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2015` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2016` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2017` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2018` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2019` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2020` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Expected Years of Schooling Male 2021` | `yr` | The number of years of schooling that a male child of school entering age is expected to receive in  |
| `7` | `Mean Years of Schooling Male 1990` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 1990. |
| `7` | `Mean Years of Schooling Male 1991` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 1991. |
| `7` | `Mean Years of Schooling Male 1992` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 1992. |
| `7` | `Mean Years of Schooling Male 1993` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 1993. |
| `7` | `Mean Years of Schooling Male 1994` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 1994. |
| `7` | `Mean Years of Schooling Male 1995` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 1995. |
| `7` | `Mean Years of Schooling Male 1996` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 1996. |
| `7` | `Mean Years of Schooling Male 1997` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 1997. |
| `7` | `Mean Years of Schooling Male 1998` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 1998. |
| `7` | `Mean Years of Schooling Male 1999` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 1999. |
| `7` | `Mean Years of Schooling Male 2000` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2000. |
| `7` | `Mean Years of Schooling Male 2001` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2001. |
| `7` | `Mean Years of Schooling Male 2002` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2002. |
| `7` | `Mean Years of Schooling Male 2003` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2003. |
| `7` | `Mean Years of Schooling Male 2004` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2004. |
| `7` | `Mean Years of Schooling Male 2005` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2005. |
| `7` | `Mean Years of Schooling Male 2006` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2006. |
| `7` | `Mean Years of Schooling Male 2007` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2007. |
| `7` | `Mean Years of Schooling Male 2008` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2008. |
| `7` | `Mean Years of Schooling Male 2009` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2009. |
| `7` | `Mean Years of Schooling Male 2010` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2010. |
| `7` | `Mean Years of Schooling Male 2011` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2011. |
| `7` | `Mean Years of Schooling Male 2012` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2012. |
| `7` | `Mean Years of Schooling Male 2013` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2013. |
| `7` | `Mean Years of Schooling Male 2014` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2014. |
| `7` | `Mean Years of Schooling Male 2015` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2015. |
| `7` | `Mean Years of Schooling Male 2016` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2016. |
| `7` | `Mean Years of Schooling Male 2017` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2017. |
| `7` | `Mean Years of Schooling Male 2018` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2018. |
| `7` | `Mean Years of Schooling Male 2019` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2019. |
| `7` | `Mean Years of Schooling Male 2020` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2020. |
| `7` | `Mean Years of Schooling Male 2021` | `yr` | The average number of years of schooling completed by male adults aged 25 years and older in 2021. |
| `7` | `GNI Per Capita Male 1990` | `USD` | Gross National Income per capita for the male population in 1990. |
| `7` | `GNI Per Capita Male 1991` | `USD` | Gross National Income per capita for the male population in 1991. |
| `7` | `GNI Per Capita Male 1992` | `USD` | Gross National Income per capita for the male population in 1992. |
| `7` | `GNI Per Capita Male 1993` | `USD` | Gross National Income per capita for the male population in 1993. |
| `7` | `GNI Per Capita Male 1994` | `USD` | Gross National Income per capita for the male population in 1994. |
| `7` | `GNI Per Capita Male 1995` | `USD` | Gross National Income per capita for the male population in 1995. |
| `7` | `GNI Per Capita Male 1996` | `USD` | Gross National Income per capita for the male population in 1996. |
| `7` | `GNI Per Capita Male 1997` | `USD` | Gross National Income per capita for the male population in 1997. |
| `7` | `GNI Per Capita Male 1998` | `USD` | Gross National Income per capita for the male population in 1998. |
| `7` | `GNI Per Capita Male 1999` | `USD` | Gross National Income per capita for the male population in 1999. |
| `7` | `GNI Per Capita Male 2000` | `USD` | Gross National Income per capita for the male population in 2000. |
| `7` | `GNI Per Capita Male 2001` | `USD` | Gross National Income per capita for the male population in 2001. |
| `7` | `GNI Per Capita Male 2002` | `USD` | Gross National Income per capita for the male population in 2002. |
| `7` | `GNI Per Capita Male 2003` | `USD` | Gross National Income per capita for the male population in 2003. |
| `7` | `GNI Per Capita Male 2004` | `USD` | Gross National Income per capita for the male population in 2004. |
| `7` | `GNI Per Capita Male 2005` | `USD` | Gross National Income per capita for the male population in 2005. |
| `7` | `GNI Per Capita Male 2006` | `USD` | Gross National Income per capita for the male population in 2006. |
| `7` | `GNI Per Capita Male 2007` | `USD` | Gross National Income per capita for the male population in 2007. |
| `7` | `GNI Per Capita Male 2008` | `USD` | Gross National Income per capita for the male population in 2008. |
| `7` | `GNI Per Capita Male 2009` | `USD` | Gross National Income per capita for the male population in 2009. |
| `7` | `GNI Per Capita Male 2010` | `USD` | Gross National Income per capita for the male population in 2010. |
| `7` | `GNI Per Capita Male 2011` | `USD` | Gross National Income per capita for the male population in 2011. |
| `7` | `GNI Per Capita Male 2012` | `USD` | Gross National Income per capita for the male population in 2012. |
| `7` | `GNI Per Capita Male 2013` | `USD` | Gross National Income per capita for the male population in 2013. |
| `7` | `GNI Per Capita Male 2014` | `USD` | Gross National Income per capita for the male population in 2014. |
| `7` | `GNI Per Capita Male 2015` | `USD` | Gross National Income per capita for the male population in 2015. |
| `7` | `GNI Per Capita Male 2016` | `USD` | Gross National Income per capita for the male population in 2016. |
| `7` | `GNI Per Capita Male 2017` | `USD` | Gross National Income per capita for the male population in 2017. |
| `7` | `GNI Per Capita Male 2018` | `USD` | Gross National Income per capita for the male population in 2018. |
| `7` | `GNI Per Capita Male 2019` | `USD` | Gross National Income per capita for the male population in 2019. |
| `7` | `GNI Per Capita Male 2020` | `USD` | Gross National Income per capita for the male population in 2020. |
| `7` | `GNI Per Capita Male 2021` | `USD` | Gross National Income per capita for the male population in 2021. |
| `7` | `IHDI 2010` | `—` | The Human Development Index adjusted for inequality in the three key dimensions for 2010. |
| `7` | `IHDI 2011` | `—` | The Human Development Index adjusted for inequality in the three key dimensions for 2011. |
| `7` | `IHDI 2012` | `—` | The Human Development Index adjusted for inequality in the three key dimensions for 2012. |
| `7` | `IHDI 2013` | `—` | The Human Development Index adjusted for inequality in the three key dimensions for 2013. |
| `7` | `IHDI 2014` | `—` | The Human Development Index adjusted for inequality in the three key dimensions for 2014. |
| `7` | `IHDI 2015` | `—` | The Human Development Index adjusted for inequality in the three key dimensions for 2015. |
| `7` | `IHDI 2016` | `—` | The Human Development Index adjusted for inequality in the three key dimensions for 2016. |
| `7` | `IHDI 2017` | `—` | The Human Development Index adjusted for inequality in the three key dimensions for 2017. |
| `7` | `IHDI 2018` | `—` | The Human Development Index adjusted for inequality in the three key dimensions for 2018. |
| `7` | `IHDI 2019` | `—` | The Human Development Index adjusted for inequality in the three key dimensions for 2019. |
| `7` | `IHDI 2020` | `—` | The Human Development Index adjusted for inequality in the three key dimensions for 2020. |
| `7` | `IHDI 2021` | `—` | The Human Development Index adjusted for inequality in the three key dimensions for 2021. |
| `7` | `Coefficient of Human Inequality 2010` | `—` | A measure of the distribution of human development achievements for 2010. |
| `7` | `Coefficient of Human Inequality 2011` | `—` | A measure of the distribution of human development achievements for 2011. |
| `7` | `Coefficient of Human Inequality 2012` | `—` | A measure of the distribution of human development achievements for 2012. |
| `7` | `Coefficient of Human Inequality 2013` | `—` | A measure of the distribution of human development achievements for 2013. |
| `7` | `Coefficient of Human Inequality 2014` | `—` | A measure of the distribution of human development achievements for 2014. |
| `7` | `Coefficient of Human Inequality 2015` | `—` | A measure of the distribution of human development achievements for 2015. |
| `7` | `Coefficient of Human Inequality 2016` | `—` | A measure of the distribution of human development achievements for 2016. |
| `7` | `Coefficient of Human Inequality 2017` | `—` | A measure of the distribution of human development achievements for 2017. |
| `7` | `Coefficient of Human Inequality 2018` | `—` | A measure of the distribution of human development achievements for 2018. |
| `7` | `Coefficient of Human Inequality 2019` | `—` | A measure of the distribution of human development achievements for 2019. |
| `7` | `Coefficient of Human Inequality 2020` | `—` | A measure of the distribution of human development achievements for 2020. |
| `7` | `Coefficient of Human Inequality 2021` | `—` | A measure of the distribution of human development achievements for 2021. |
| `7` | `Overall HDI Loss 2010` | `%` | The percentage loss in HDI due to inequality for the year 2010. |
| `7` | `Overall HDI Loss 2011` | `%` | The percentage loss in HDI due to inequality for the year 2011. |
| `7` | `Overall HDI Loss 2012` | `%` | The percentage loss in HDI due to inequality for the year 2012. |
| `7` | `Overall HDI Loss 2013` | `%` | The percentage loss in HDI due to inequality for the year 2013. |
| `7` | `Overall HDI Loss 2014` | `%` | The percentage loss in HDI due to inequality for the year 2014. |
| `7` | `Overall HDI Loss 2015` | `%` | The percentage loss in HDI due to inequality for the year 2015. |
| `7` | `Overall HDI Loss 2016` | `%` | The percentage loss in HDI due to inequality for the year 2016. |
| `7` | `Overall HDI Loss 2017` | `%` | The percentage loss in HDI due to inequality for the year 2017. |
| `7` | `Overall HDI Loss 2018` | `%` | The percentage loss in HDI due to inequality for the year 2018. |
| `7` | `Overall HDI Loss 2019` | `%` | The percentage loss in HDI due to inequality for the year 2019. |
| `7` | `Overall HDI Loss 2020` | `%` | The percentage loss in HDI due to inequality for the year 2020. |
| `7` | `Overall HDI Loss 2021` | `%` | The percentage loss in HDI due to inequality for the year 2021. |
| `7` | `Inequality in Life Expectancy 2010` | `—` | A measure of the disparity in life expectancy within the population for 2010. |
| `7` | `Inequality in Life Expectancy 2011` | `—` | A measure of the disparity in life expectancy within the population for 2011. |
| `7` | `Inequality in Life Expectancy 2012` | `—` | A measure of the disparity in life expectancy within the population for 2012. |
| `7` | `Inequality in Life Expectancy 2013` | `—` | A measure of the disparity in life expectancy within the population for 2013. |
| `7` | `Inequality in Life Expectancy 2014` | `—` | A measure of the disparity in life expectancy within the population for 2014. |
| `7` | `Inequality in Life Expectancy 2015` | `—` | A measure of the disparity in life expectancy within the population for 2015. |
| `7` | `Inequality in Life Expectancy 2016` | `—` | A measure of the disparity in life expectancy within the population for 2016. |
| `7` | `Inequality in Life Expectancy 2017` | `—` | A measure of the disparity in life expectancy within the population for 2017. |
| `7` | `Inequality in Life Expectancy 2018` | `—` | A measure of the disparity in life expectancy within the population for 2018. |
| `7` | `Inequality in Life Expectancy 2019` | `—` | A measure of the disparity in life expectancy within the population for 2019. |
| `7` | `Inequality in Life Expectancy 2020` | `—` | A measure of the disparity in life expectancy within the population for 2020. |
| `7` | `Inequality in Life Expectancy 2021` | `—` | A measure of the disparity in life expectancy within the population for 2021. |
| `7` | `Inequality in Education 2010` | `—` | A measure of the disparity in education outcomes within the population for 2010. |
| `7` | `Inequality in Education 2011` | `—` | A measure of the disparity in education outcomes within the population for 2011. |
| `7` | `Inequality in Education 2012` | `—` | A measure of the disparity in education outcomes within the population for 2012. |
| `7` | `Inequality in Education 2013` | `—` | A measure of the disparity in education outcomes within the population for 2013. |
| `7` | `Inequality in Education 2014` | `—` | A measure of the disparity in education outcomes within the population for 2014. |
| `7` | `Inequality in Education 2015` | `—` | A measure of the disparity in education outcomes within the population for 2015. |
| `7` | `Inequality in Education 2016` | `—` | A measure of the disparity in education outcomes within the population for 2016. |
| `7` | `Inequality in Education 2017` | `—` | A measure of the disparity in education outcomes within the population for 2017. |
| `7` | `Inequality in Education 2018` | `—` | A measure of the disparity in education outcomes within the population for 2018. |
| `7` | `Inequality in Education 2019` | `—` | A measure of the disparity in education outcomes within the population for 2019. |
| `7` | `Inequality in Education 2020` | `—` | A measure of the disparity in education outcomes within the population for 2020. |
| `7` | `Inequality in Education 2021` | `—` | A measure of the disparity in education outcomes within the population for 2021. |
| `7` | `Inequality in Income 2010` | `—` | A measure of the disparity in income distribution within the population for 2010. |
| `7` | `Inequality in Income 2011` | `—` | A measure of the disparity in income distribution within the population for 2011. |
| `7` | `Inequality in Income 2012` | `—` | A measure of the disparity in income distribution within the population for 2012. |
| `7` | `Inequality in Income 2013` | `—` | A measure of the disparity in income distribution within the population for 2013. |
| `7` | `Inequality in Income 2014` | `—` | A measure of the disparity in income distribution within the population for 2014. |
| `7` | `Inequality in Income 2015` | `—` | A measure of the disparity in income distribution within the population for 2015. |
| `7` | `Inequality in Income 2016` | `—` | A measure of the disparity in income distribution within the population for 2016. |
| `7` | `Inequality in Income 2017` | `—` | A measure of the disparity in income distribution within the population for 2017. |
| `7` | `Inequality in Income 2018` | `—` | A measure of the disparity in income distribution within the population for 2018. |
| `7` | `Inequality in Income 2019` | `—` | A measure of the disparity in income distribution within the population for 2019. |
| `7` | `Inequality in Income 2020` | `—` | A measure of the disparity in income distribution within the population for 2020. |
| `7` | `Inequality in Income 2021` | `—` | A measure of the disparity in income distribution within the population for 2021. |
| `7` | `GII Rank 2021` | `rank` | The global ranking of the country based on its Gender Inequality Index score for the year 2021. |
| `7` | `Gender Inequality Index 1990` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 1991` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 1992` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 1993` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 1994` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 1995` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 1996` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 1997` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 1998` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 1999` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2000` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2001` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2002` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2003` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2004` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2005` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2006` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2007` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2008` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2009` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2010` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2011` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2012` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2013` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2014` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2015` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2016` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2017` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2018` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2019` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2020` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Gender Inequality Index 2021` | `—` | A composite index measuring gender disparity in three dimensions: reproductive health, empowerment,  |
| `7` | `Maternal Mortality Ratio 1990` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 1990. |
| `7` | `Maternal Mortality Ratio 1991` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 1991. |
| `7` | `Maternal Mortality Ratio 1992` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 1992. |
| `7` | `Maternal Mortality Ratio 1993` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 1993. |
| `7` | `Maternal Mortality Ratio 1994` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 1994. |
| `7` | `Maternal Mortality Ratio 1995` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 1995. |
| `7` | `Maternal Mortality Ratio 1996` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 1996. |
| `7` | `Maternal Mortality Ratio 1997` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 1997. |
| `7` | `Maternal Mortality Ratio 1998` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 1998. |
| `7` | `Maternal Mortality Ratio 1999` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 1999. |
| `7` | `Maternal Mortality Ratio 2000` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2000. |
| `7` | `Maternal Mortality Ratio 2001` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2001. |
| `7` | `Maternal Mortality Ratio 2002` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2002. |
| `7` | `Maternal Mortality Ratio 2003` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2003. |
| `7` | `Maternal Mortality Ratio 2004` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2004. |
| `7` | `Maternal Mortality Ratio 2005` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2005. |
| `7` | `Maternal Mortality Ratio 2006` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2006. |
| `7` | `Maternal Mortality Ratio 2007` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2007. |
| `7` | `Maternal Mortality Ratio 2008` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2008. |
| `7` | `Maternal Mortality Ratio 2009` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2009. |
| `7` | `Maternal Mortality Ratio 2010` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2010. |
| `7` | `Maternal Mortality Ratio 2011` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2011. |
| `7` | `Maternal Mortality Ratio 2012` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2012. |
| `7` | `Maternal Mortality Ratio 2013` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2013. |
| `7` | `Maternal Mortality Ratio 2014` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2014. |
| `7` | `Maternal Mortality Ratio 2015` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2015. |
| `7` | `Maternal Mortality Ratio 2016` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2016. |
| `7` | `Maternal Mortality Ratio 2017` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2017. |
| `7` | `Maternal Mortality Ratio 2018` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2018. |
| `7` | `Maternal Mortality Ratio 2019` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2019. |
| `7` | `Maternal Mortality Ratio 2020` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2020. |
| `7` | `Maternal Mortality Ratio 2021` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births for 2021. |
| `7` | `Adolescent Birth Rate 1990` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 1990. |
| `7` | `Adolescent Birth Rate 1991` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 1991. |
| `7` | `Adolescent Birth Rate 1992` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 1992. |
| `7` | `Adolescent Birth Rate 1993` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 1993. |
| `7` | `Adolescent Birth Rate 1994` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 1994. |
| `7` | `Adolescent Birth Rate 1995` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 1995. |
| `7` | `Adolescent Birth Rate 1996` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 1996. |
| `7` | `Adolescent Birth Rate 1997` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 1997. |
| `7` | `Adolescent Birth Rate 1998` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 1998. |
| `7` | `Adolescent Birth Rate 1999` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 1999. |
| `7` | `Adolescent Birth Rate 2000` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2000. |
| `7` | `Adolescent Birth Rate 2001` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2001. |
| `7` | `Adolescent Birth Rate 2002` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2002. |
| `7` | `Adolescent Birth Rate 2003` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2003. |
| `7` | `Adolescent Birth Rate 2004` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2004. |
| `7` | `Adolescent Birth Rate 2005` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2005. |
| `7` | `Adolescent Birth Rate 2006` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2006. |
| `7` | `Adolescent Birth Rate 2007` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2007. |
| `7` | `Adolescent Birth Rate 2008` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2008. |
| `7` | `Adolescent Birth Rate 2009` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2009. |
| `7` | `Adolescent Birth Rate 2010` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2010. |
| `7` | `Adolescent Birth Rate 2011` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2011. |
| `7` | `Adolescent Birth Rate 2012` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2012. |
| `7` | `Adolescent Birth Rate 2013` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2013. |
| `7` | `Adolescent Birth Rate 2014` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2014. |
| `7` | `Adolescent Birth Rate 2015` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2015. |
| `7` | `Adolescent Birth Rate 2016` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2016. |
| `7` | `Adolescent Birth Rate 2017` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2017. |
| `7` | `Adolescent Birth Rate 2018` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2018. |
| `7` | `Adolescent Birth Rate 2019` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2019. |
| `7` | `Adolescent Birth Rate 2020` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2020. |
| `7` | `Adolescent Birth Rate 2021` | `births per 1,000 women` | The number of births per 1,000 women aged 15 to 19 in 2021. |
| `7` | `Labour Force Participation Rate Female 1990` | `%` | The percentage of women aged 15 and older who are economically active in 1990. |
| `7` | `Labour Force Participation Rate Female 1991` | `%` | The percentage of women aged 15 and older who are economically active in 1991. |
| `7` | `Labour Force Participation Rate Female 1992` | `%` | The percentage of women aged 15 and older who are economically active in 1992. |
| `7` | `Labour Force Participation Rate Female 1993` | `%` | The percentage of women aged 15 and older who are economically active in 1993. |
| `7` | `Labour Force Participation Rate Female 1994` | `%` | The percentage of women aged 15 and older who are economically active in 1994. |
| `7` | `Labour Force Participation Rate Female 1995` | `%` | The percentage of women aged 15 and older who are economically active in 1995. |
| `7` | `Labour Force Participation Rate Female 1996` | `%` | The percentage of women aged 15 and older who are economically active in 1996. |
| `7` | `Labour Force Participation Rate Female 1997` | `%` | The percentage of women aged 15 and older who are economically active in 1997. |
| `7` | `Labour Force Participation Rate Female 1998` | `%` | The percentage of women aged 15 and older who are economically active in 1998. |
| `7` | `Labour Force Participation Rate Female 1999` | `%` | The percentage of women aged 15 and older who are economically active in 1999. |
| `7` | `Labour Force Participation Rate Female 2000` | `%` | The percentage of women aged 15 and older who are economically active in 2000. |
| `7` | `Labour Force Participation Rate Female 2001` | `%` | The percentage of women aged 15 and older who are economically active in 2001. |
| `7` | `Labour Force Participation Rate Female 2002` | `%` | The percentage of women aged 15 and older who are economically active in 2002. |
| `7` | `Labour Force Participation Rate Female 2003` | `%` | The percentage of women aged 15 and older who are economically active in 2003. |
| `7` | `Labour Force Participation Rate Female 2004` | `%` | The percentage of women aged 15 and older who are economically active in 2004. |
| `7` | `Labour Force Participation Rate Female 2005` | `%` | The percentage of women aged 15 and older who are economically active in 2005. |
| `7` | `Labour Force Participation Rate Female 2006` | `%` | The percentage of women aged 15 and older who are economically active in 2006. |
| `7` | `Labour Force Participation Rate Female 2007` | `%` | The percentage of women aged 15 and older who are economically active in 2007. |
| `7` | `Labour Force Participation Rate Female 2008` | `%` | The percentage of women aged 15 and older who are economically active in 2008. |
| `7` | `Labour Force Participation Rate Female 2009` | `%` | The percentage of women aged 15 and older who are economically active in 2009. |
| `7` | `Labour Force Participation Rate Female 2010` | `%` | The percentage of women aged 15 and older who are economically active in 2010. |
| `7` | `Labour Force Participation Rate Female 2011` | `%` | The percentage of women aged 15 and older who are economically active in 2011. |
| `7` | `Labour Force Participation Rate Female 2012` | `%` | The percentage of women aged 15 and older who are economically active in 2012. |
| `7` | `Labour Force Participation Rate Female 2013` | `%` | The percentage of women aged 15 and older who are economically active in 2013. |
| `7` | `Labour Force Participation Rate Female 2014` | `%` | The percentage of women aged 15 and older who are economically active in 2014. |
| `7` | `Labour Force Participation Rate Female 2015` | `%` | The percentage of women aged 15 and older who are economically active in 2015. |
| `7` | `Labour Force Participation Rate Female 2016` | `%` | The percentage of women aged 15 and older who are economically active in 2016. |
| `7` | `Labour Force Participation Rate Female 2017` | `%` | The percentage of women aged 15 and older who are economically active in 2017. |
| `7` | `Labour Force Participation Rate Female 2018` | `%` | The percentage of women aged 15 and older who are economically active in 2018. |
| `7` | `Labour Force Participation Rate Female 2019` | `%` | The percentage of women aged 15 and older who are economically active in 2019. |
| `7` | `Labour Force Participation Rate Female 2020` | `%` | The percentage of women aged 15 and older who are economically active in 2020. |
| `7` | `Labour Force Participation Rate Female 2021` | `%` | The percentage of women aged 15 and older who are economically active in 2021. |
| `7` | `Labour Force Participation Rate Male 1990` | `%` | The percentage of men aged 15 and older who are economically active in 1990. |
| `7` | `Labour Force Participation Rate Male 1991` | `%` | The percentage of men aged 15 and older who are economically active in 1991. |
| `7` | `Labour Force Participation Rate Male 1992` | `%` | The percentage of men aged 15 and older who are economically active in 1992. |
| `7` | `Labour Force Participation Rate Male 1993` | `%` | The percentage of men aged 15 and older who are economically active in 1993. |
| `7` | `Labour Force Participation Rate Male 1994` | `%` | The percentage of men aged 15 and older who are economically active in 1994. |
| `7` | `Labour Force Participation Rate Male 1995` | `%` | The percentage of men aged 15 and older who are economically active in 1995. |
| `7` | `Labour Force Participation Rate Male 1996` | `%` | The percentage of men aged 15 and older who are economically active in 1996. |
| `7` | `Labour Force Participation Rate Male 1997` | `%` | The percentage of men aged 15 and older who are economically active in 1997. |
| `7` | `Labour Force Participation Rate Male 1998` | `%` | The percentage of men aged 15 and older who are economically active in 1998. |
| `7` | `Labour Force Participation Rate Male 1999` | `%` | The percentage of men aged 15 and older who are economically active in 1999. |
| `7` | `Labour Force Participation Rate Male 2000` | `%` | The percentage of men aged 15 and older who are economically active in 2000. |
| `7` | `Labour Force Participation Rate Male 2001` | `%` | The percentage of men aged 15 and older who are economically active in 2001. |
| `7` | `Labour Force Participation Rate Male 2002` | `%` | The percentage of men aged 15 and older who are economically active in 2002. |
| `7` | `Labour Force Participation Rate Male 2003` | `%` | The percentage of men aged 15 and older who are economically active in 2003. |
| `7` | `Labour Force Participation Rate Male 2004` | `%` | The percentage of men aged 15 and older who are economically active in 2004. |
| `7` | `Labour Force Participation Rate Male 2005` | `%` | The percentage of men aged 15 and older who are economically active in 2005. |
| `7` | `Labour Force Participation Rate Male 2006` | `%` | The percentage of men aged 15 and older who are economically active in 2006. |
| `7` | `Labour Force Participation Rate Male 2007` | `%` | The percentage of men aged 15 and older who are economically active in 2007. |
| `7` | `Labour Force Participation Rate Male 2008` | `%` | The percentage of men aged 15 and older who are economically active in 2008. |
| `7` | `Labour Force Participation Rate Male 2009` | `%` | The percentage of men aged 15 and older who are economically active in 2009. |
| `7` | `Labour Force Participation Rate Male 2010` | `%` | The percentage of men aged 15 and older who are economically active in 2010. |
| `7` | `Labour Force Participation Rate Male 2011` | `%` | The percentage of men aged 15 and older who are economically active in 2011. |
| `7` | `Labour Force Participation Rate Male 2012` | `%` | The percentage of men aged 15 and older who are economically active in 2012. |
| `7` | `Labour Force Participation Rate Male 2013` | `%` | The percentage of men aged 15 and older who are economically active in 2013. |
| `7` | `Labour Force Participation Rate Male 2014` | `%` | The percentage of men aged 15 and older who are economically active in 2014. |
| `7` | `Labour Force Participation Rate Male 2015` | `%` | The percentage of men aged 15 and older who are economically active in 2015. |
| `7` | `Labour Force Participation Rate Male 2016` | `%` | The percentage of men aged 15 and older who are economically active in 2016. |
| `7` | `Labour Force Participation Rate Male 2017` | `%` | The percentage of men aged 15 and older who are economically active in 2017. |
| `7` | `Labour Force Participation Rate Male 2018` | `%` | The percentage of men aged 15 and older who are economically active in 2018. |
| `7` | `Labour Force Participation Rate Male 2019` | `%` | The percentage of men aged 15 and older who are economically active in 2019. |
| `7` | `Labour Force Participation Rate Male 2020` | `%` | The percentage of men aged 15 and older who are economically active in 2020. |
| `7` | `Labour Force Participation Rate Male 2021` | `%` | The percentage of men aged 15 and older who are economically active in 2021. |
| `7` | `HDI Rank Difference 2021` | `rank` | The numerical difference between the HDI rank of 2021 and another specified index rank (e.g., PHDI). |
| `7` | `PHDI 1990` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 1990. |
| `7` | `PHDI 1991` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 1991. |
| `7` | `PHDI 1992` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 1992. |
| `7` | `PHDI 1993` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 1993. |
| `7` | `PHDI 1994` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 1994. |
| `7` | `PHDI 1995` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 1995. |
| `7` | `PHDI 1996` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 1996. |
| `7` | `PHDI 1997` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 1997. |
| `7` | `PHDI 1998` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 1998. |
| `7` | `PHDI 1999` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 1999. |
| `7` | `PHDI 2000` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2000. |
| `7` | `PHDI 2001` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2001. |
| `7` | `PHDI 2002` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2002. |
| `7` | `PHDI 2003` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2003. |
| `7` | `PHDI 2004` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2004. |
| `7` | `PHDI 2005` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2005. |
| `7` | `PHDI 2006` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2006. |
| `7` | `PHDI 2007` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2007. |
| `7` | `PHDI 2008` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2008. |
| `7` | `PHDI 2009` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2009. |
| `7` | `PHDI 2010` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2010. |
| `7` | `PHDI 2011` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2011. |
| `7` | `PHDI 2012` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2012. |
| `7` | `PHDI 2013` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2013. |
| `7` | `PHDI 2014` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2014. |
| `7` | `PHDI 2015` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2015. |
| `7` | `PHDI 2016` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2016. |
| `7` | `PHDI 2017` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2017. |
| `7` | `PHDI 2018` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2018. |
| `7` | `PHDI 2019` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2019. |
| `7` | `PHDI 2020` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2020. |
| `7` | `PHDI 2021` | `—` | The Human Development Index adjusted for planetary pressures (such as carbon emissions) for 2021. |
| `7` | `HDI vs PHDI Difference 1990` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 1990 |
| `7` | `HDI vs PHDI Difference 1991` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 1991 |
| `7` | `HDI vs PHDI Difference 1992` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 1992 |
| `7` | `HDI vs PHDI Difference 1993` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 1993 |
| `7` | `HDI vs PHDI Difference 1994` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 1994 |
| `7` | `HDI vs PHDI Difference 1995` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 1995 |
| `7` | `HDI vs PHDI Difference 1996` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 1996 |
| `7` | `HDI vs PHDI Difference 1997` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 1997 |
| `7` | `HDI vs PHDI Difference 1998` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 1998 |
| `7` | `HDI vs PHDI Difference 1999` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 1999 |
| `7` | `HDI vs PHDI Difference 2000` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2000 |
| `7` | `HDI vs PHDI Difference 2001` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2001 |
| `7` | `HDI vs PHDI Difference 2002` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2002 |
| `7` | `HDI vs PHDI Difference 2003` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2003 |
| `7` | `HDI vs PHDI Difference 2004` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2004 |
| `7` | `HDI vs PHDI Difference 2005` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2005 |
| `7` | `HDI vs PHDI Difference 2006` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2006 |
| `7` | `HDI vs PHDI Difference 2007` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2007 |
| `7` | `HDI vs PHDI Difference 2008` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2008 |
| `7` | `HDI vs PHDI Difference 2009` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2009 |
| `7` | `HDI vs PHDI Difference 2010` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2010 |
| `7` | `HDI vs PHDI Difference 2011` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2011 |
| `7` | `HDI vs PHDI Difference 2012` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2012 |
| `7` | `HDI vs PHDI Difference 2013` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2013 |
| `7` | `HDI vs PHDI Difference 2014` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2014 |
| `7` | `HDI vs PHDI Difference 2015` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2015 |
| `7` | `HDI vs PHDI Difference 2016` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2016 |
| `7` | `HDI vs PHDI Difference 2017` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2017 |
| `7` | `HDI vs PHDI Difference 2018` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2018 |
| `7` | `HDI vs PHDI Difference 2019` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2019 |
| `7` | `HDI vs PHDI Difference 2020` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2020 |
| `7` | `HDI vs PHDI Difference 2021` | `%` | The percentage difference between the standard HDI and the Planetary pressures-adjusted HDI for 2021 |
| `7` | `CO2 Emissions Per Capita 1990` | `t` | The amount of carbon dioxide emitted per person from production in 1990. |
| `7` | `CO2 Emissions Per Capita 1991` | `t` | The amount of carbon dioxide emitted per person from production in 1991. |
| `7` | `CO2 Emissions Per Capita 1992` | `t` | The amount of carbon dioxide emitted per person from production in 1992. |
| `7` | `CO2 Emissions Per Capita 1993` | `t` | The amount of carbon dioxide emitted per person from production in 1993. |
| `7` | `CO2 Emissions Per Capita 1994` | `t` | The amount of carbon dioxide emitted per person from production in 1994. |
| `7` | `CO2 Emissions Per Capita 1995` | `t` | The amount of carbon dioxide emitted per person from production in 1995. |
| `7` | `CO2 Emissions Per Capita 1996` | `t` | The amount of carbon dioxide emitted per person from production in 1996. |
| `7` | `CO2 Emissions Per Capita 1997` | `t` | The amount of carbon dioxide emitted per person from production in 1997. |
| `7` | `CO2 Emissions Per Capita 1998` | `t` | The amount of carbon dioxide emitted per person from production in 1998. |
| `7` | `CO2 Emissions Per Capita 1999` | `t` | The amount of carbon dioxide emitted per person from production in 1999. |
| `7` | `CO2 Emissions Per Capita 2000` | `t` | The amount of carbon dioxide emitted per person from production in 2000. |
| `7` | `CO2 Emissions Per Capita 2001` | `t` | The amount of carbon dioxide emitted per person from production in 2001. |
| `7` | `CO2 Emissions Per Capita 2002` | `t` | The amount of carbon dioxide emitted per person from production in 2002. |
| `7` | `CO2 Emissions Per Capita 2003` | `t` | The amount of carbon dioxide emitted per person from production in 2003. |
| `7` | `CO2 Emissions Per Capita 2004` | `t` | The amount of carbon dioxide emitted per person from production in 2004. |
| `7` | `CO2 Emissions Per Capita 2005` | `t` | The amount of carbon dioxide emitted per person from production in 2005. |
| `7` | `CO2 Emissions Per Capita 2006` | `t` | The amount of carbon dioxide emitted per person from production in 2006. |
| `7` | `CO2 Emissions Per Capita 2007` | `t` | The amount of carbon dioxide emitted per person from production in 2007. |
| `7` | `CO2 Emissions Per Capita 2008` | `t` | The amount of carbon dioxide emitted per person from production in 2008. |
| `7` | `CO2 Emissions Per Capita 2009` | `t` | The amount of carbon dioxide emitted per person from production in 2009. |
| `7` | `CO2 Emissions Per Capita 2010` | `t` | The amount of carbon dioxide emitted per person from production in 2010. |
| `7` | `CO2 Emissions Per Capita 2011` | `t` | The amount of carbon dioxide emitted per person from production in 2011. |
| `7` | `CO2 Emissions Per Capita 2012` | `t` | The amount of carbon dioxide emitted per person from production in 2012. |
| `7` | `CO2 Emissions Per Capita 2013` | `t` | The amount of carbon dioxide emitted per person from production in 2013. |
| `7` | `CO2 Emissions Per Capita 2014` | `t` | The amount of carbon dioxide emitted per person from production in 2014. |
| `7` | `CO2 Emissions Per Capita 2015` | `t` | The amount of carbon dioxide emitted per person from production in 2015. |
| `7` | `CO2 Emissions Per Capita 2016` | `t` | The amount of carbon dioxide emitted per person from production in 2016. |
| `7` | `CO2 Emissions Per Capita 2017` | `t` | The amount of carbon dioxide emitted per person from production in 2017. |
| `7` | `CO2 Emissions Per Capita 2018` | `t` | The amount of carbon dioxide emitted per person from production in 2018. |
| `7` | `CO2 Emissions Per Capita 2019` | `t` | The amount of carbon dioxide emitted per person from production in 2019. |
| `7` | `CO2 Emissions Per Capita 2020` | `t` | The amount of carbon dioxide emitted per person from production in 2020. |
| `7` | `CO2 Emissions Per Capita 2021` | `t` | The amount of carbon dioxide emitted per person from production in 2021. |
| `7` | `Material Footprint Per Capita 1990` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 1 |
| `7` | `Material Footprint Per Capita 1991` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 1 |
| `7` | `Material Footprint Per Capita 1992` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 1 |
| `7` | `Material Footprint Per Capita 1993` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 1 |
| `7` | `Material Footprint Per Capita 1994` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 1 |
| `7` | `Material Footprint Per Capita 1995` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 1 |
| `7` | `Material Footprint Per Capita 1996` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 1 |
| `7` | `Material Footprint Per Capita 1997` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 1 |
| `7` | `Material Footprint Per Capita 1998` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 1 |
| `7` | `Material Footprint Per Capita 1999` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 1 |
| `7` | `Material Footprint Per Capita 2000` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2001` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2002` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2003` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2004` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2005` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2006` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2007` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2008` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2009` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2010` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2011` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2012` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2013` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2014` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2015` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2016` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2017` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2018` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2019` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2020` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `7` | `Material Footprint Per Capita 2021` | `t` | The total amount of raw materials extracted to meet the consumption and trade needs of a person in 2 |
| `abbas829_life-expectancy-at-birth-total-years` | `split name` | `—` | The name of the dataset split used for organizing the data. |
| `abbas829_life-expectancy-at-birth-total-years` | `split` | `—` | The specific data partition identifier. |
| `abbas829_life-expectancy-at-birth-total-years` | `country name` | `—` | The name of the country or region associated with the life expectancy data. |
| `abbas829_life-expectancy-at-birth-total-years` | `country code` | `—` | The standardized short-form code used to uniquely identify the country. |
| `abbas829_life-expectancy-at-birth-total-years` | `indicator name` | `—` | The descriptive name of the measured metric, in this case, life expectancy at birth. |
| `abbas829_life-expectancy-at-birth-total-years` | `indicator code` | `—` | The unique identifier code for the specific metric being measured. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1960` | `yr` | Total life expectancy at birth for the year 1960. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1961` | `yr` | Total life expectancy at birth for the year 1961. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1962` | `yr` | Total life expectancy at birth for the year 1962. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1963` | `yr` | Total life expectancy at birth for the year 1963. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1964` | `yr` | Total life expectancy at birth for the year 1964. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1965` | `yr` | Total life expectancy at birth for the year 1965. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1966` | `yr` | Total life expectancy at birth for the year 1966. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1967` | `yr` | Total life expectancy at birth for the year 1967. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1968` | `yr` | Total life expectancy at birth for the year 1968. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1969` | `yr` | Total life expectancy at birth for the year 1969. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1970` | `yr` | Total life expectancy at birth for the year 1970. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1971` | `yr` | Total life expectancy at birth for the year 1971. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1972` | `yr` | Total life expectancy at birth for the year 1972. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1973` | `yr` | Total life expectancy at birth for the year 1973. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1974` | `yr` | Total life expectancy at birth for the year 1974. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1975` | `yr` | Total life expectancy at birth for the year 1975. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1976` | `yr` | Total life expectancy at birth for the year 1976. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1977` | `yr` | Total life expectancy at birth for the year 1977. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1978` | `yr` | Total life expectancy at birth for the year 1978. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1979` | `yr` | Total life expectancy at birth for the year 1979. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1980` | `yr` | Total life expectancy at birth for the year 1980. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1981` | `yr` | Total life expectancy at birth for the year 1981. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1982` | `yr` | Total life expectancy at birth for the year 1982. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1983` | `yr` | Total life expectancy at birth for the year 1983. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1984` | `yr` | Total life expectancy at birth for the year 1984. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1985` | `yr` | Total life expectancy at birth for the year 1985. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1986` | `yr` | Total life expectancy at birth for the year 1986. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1987` | `yr` | Total life expectancy at birth for the year 1987. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1988` | `yr` | Total life expectancy at birth for the year 1988. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1989` | `yr` | Total life expectancy at birth for the year 1989. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1990` | `yr` | Total life expectancy at birth for the year 1990. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1991` | `yr` | Total life expectancy at birth for the year 1991. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1992` | `yr` | Total life expectancy at birth for the year 1992. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1993` | `yr` | Total life expectancy at birth for the year 1993. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1994` | `yr` | Total life expectancy at birth for the year 1994. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1995` | `yr` | Total life expectancy at birth for the year 1995. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1996` | `yr` | Total life expectancy at birth for the year 1996. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1997` | `yr` | Total life expectancy at birth for the year 1997. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1998` | `yr` | Total life expectancy at birth for the year 1998. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 1999` | `yr` | Total life expectancy at birth for the year 1999. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2000` | `yr` | Total life expectancy at birth for the year 2000. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2001` | `yr` | Total life expectancy at birth for the year 2001. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2002` | `yr` | Total life expectancy at birth for the year 2002. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2003` | `yr` | Total life expectancy at birth for the year 2003. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2004` | `yr` | Total life expectancy at birth for the year 2004. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2005` | `yr` | Total life expectancy at birth for the year 2005. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2006` | `yr` | Total life expectancy at birth for the year 2006. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2007` | `yr` | Total life expectancy at birth for the year 2007. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2008` | `yr` | Total life expectancy at birth for the year 2008. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2009` | `yr` | Total life expectancy at birth for the year 2009. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2010` | `yr` | Total life expectancy at birth for the year 2010. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2011` | `yr` | Total life expectancy at birth for the year 2011. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2012` | `yr` | Total life expectancy at birth for the year 2012. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2013` | `yr` | Total life expectancy at birth for the year 2013. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2014` | `yr` | Total life expectancy at birth for the year 2014. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2015` | `yr` | Total life expectancy at birth for the year 2015. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2016` | `yr` | Total life expectancy at birth for the year 2016. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2017` | `yr` | Total life expectancy at birth for the year 2017. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2018` | `yr` | Total life expectancy at birth for the year 2018. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2019` | `yr` | Total life expectancy at birth for the year 2019. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2020` | `yr` | Total life expectancy at birth for the year 2020. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2021` | `yr` | Total life expectancy at birth for the year 2021. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2022` | `yr` | Total life expectancy at birth for the year 2022. |
| `abbas829_life-expectancy-at-birth-total-years` | `life expectancy 2023` | `yr` | Total life expectancy at birth for the year 2023. |
| `refugees` | `Dataset Split Name` | `—` | The name of the specific data configuration or subset within the dataset. |
| `refugees` | `Data Split` | `—` | The division of the dataset used for training or evaluation (e.g., train). |
| `refugees` | `Year` | `—` | The calendar year the refugee flow or indicator was recorded. |
| `refugees` | `Country of Asylum` | `—` | The name of the country providing refuge to the displaced population. |
| `refugees` | `Country of Origin` | `—` | The name of the country from which the refugees fled. |
| `refugees` | `Country of Asylum ISO Code` | `—` | The ISO standard country code for the country of asylum. |
| `refugees` | `Country of Origin ISO Code` | `—` | The ISO standard country code for the country of origin. |
| `refugees` | `Refugee Count` | `count` | The total number of refugees moving from the origin country to the asylum country. |
| `refugees` | `Country Name` | `—` | The full name of the country associated with the recorded features. |
| `refugees` | `Country Code` | `—` | A standardized code representing the country. |
| `refugees` | `Total Population` | `count` | The total human population of the country, sourced from World Bank data. |
| `refugees` | `GDP per Capita` | `USD` | The Gross Domestic Product per person, representing economic output, sourced from World Bank data. |
| `refugees` | `CO2 Emissions per Capita` | `t` | The amount of carbon dioxide emissions produced per person, sourced from Our World in Data. |
| `refugees` | `Life Expectancy` | `yr` | The average number of years a newborn is expected to live, sourced from World Bank data. |
| `refugees` | `World Bank Income Group` | `—` | The classification of a country's income level as defined by the World Bank. |
| `refugees` | `Political Regime Score` | `—` | A numerical indicator of the political regime type, sourced from Our World in Data. |
| `refugees` | `Most Common Religion` | `—` | The predominant religion practiced within the country, sourced from Our World in Data. |
| `refugees` | `Best Fatality Estimate` | `count` | The most likely estimate of conflict-related fatalities, sourced from the UCDP Conflict Dataset. |
| `refugees` | `Low Fatality Estimate` | `count` | The lower bound estimate of conflict-related fatalities, sourced from the UCDP Conflict Dataset. |
| `refugees` | `High Fatality Estimate` | `count` | The upper bound estimate of conflict-related fatalities, sourced from the UCDP Conflict Dataset. |
| `refugees` | `Conflict Location` | `—` | The geographical location where conflict fatalities occurred. |
| `refugees` | `Country` | `—` | The name of the country associated with conflict or demographic data. |

## 3. Cross-File Join Validation Results

| Left Dataset | Right Dataset | Status | Join Key | Cardinality | Overlap | Detail |
|---|---|---|---|---|---:|---|
| `1` | `life-expectancy` | `JOIN_REFUSED` | `Year` | `M:N` | 15 | Unsafe many-to-many (M:N) join on 'Year' (15 overlapping keys); requires composite key or pre-aggregation. |
| `1` | `us-state-life-expectancy-by-sex-2020` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `1` | `7` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `1` | `abbas829_life-expectancy-at-birth-total-years` | `JOIN_SUCCEEDED` | `Country Name` | `N:1` | 171 | Joined on 'Country Name' (N:1, 171 overlapping keys, 98.3% overlap). |
| `1` | `refugees` | `JOIN_REFUSED` | `Year` | `M:N` | 10 | Unsafe many-to-many (M:N) join on 'Year' (10 overlapping keys); requires composite key or pre-aggregation. |
| `life-expectancy` | `us-state-life-expectancy-by-sex-2020` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `life-expectancy` | `7` | `JOIN_SUCCEEDED` | `Country` | `N:1` | 175 | Joined on 'Country' (N:1, 175 overlapping keys, 90.7% overlap). |
| `life-expectancy` | `abbas829_life-expectancy-at-birth-total-years` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `life-expectancy` | `refugees` | `JOIN_REFUSED` | `Year` | `M:N` | 11 | Unsafe many-to-many (M:N) join on 'Year' (11 overlapping keys); requires composite key or pre-aggregation. |
| `us-state-life-expectancy-by-sex-2020` | `7` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `us-state-life-expectancy-by-sex-2020` | `abbas829_life-expectancy-at-birth-total-years` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `us-state-life-expectancy-by-sex-2020` | `refugees` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `7` | `abbas829_life-expectancy-at-birth-total-years` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `7` | `refugees` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `abbas829_life-expectancy-at-birth-total-years` | `refugees` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |

## 4. SPARQL 1.1 Semantic Integration

- **Execution Status:** `executed_local_rdflib`
- **RDF Graph:** `research/income, life expectancy/integrated/graph.ttl` (~7,658 triples, SHA-256: `1542f9108a92...`)
- **SPARQL Query:** `research/income, life expectancy/integrated/integrate.rq`
- **Matched Cross-Dataset Entity Groups:** **100**
