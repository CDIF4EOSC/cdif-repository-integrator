# CDIF Data Integration & Join Validation Report

- **Package:** `research/life expectancy, healthcare expenditure, income inequality`
- **Executed At:** `2026-12-26T23:22:32Z` (40.69s)
- **Mode:** `live harvest + join validation`

## 1. Harvested Data Files & Column Verification

| Source Dataset | Provider | Status | Rows | Verified CDIF Columns | SHA-256 (prefix) |
|---|---|---|---:|---|---|
| `https://doi.org/10.7910/DVN/B6ULET` | `harvard_dataverse` | `harvest_failed` | 0 | — | — |
| `https://doi.org/10.7910/DVN/TPZ0OA` | `harvard_dataverse` | `harvest_failed` | 0 | — | — |
| `https://doi.org/10.7910/DVN/XRNMXK` | `harvard_dataverse` | `harvest_failed` | 0 | — | — |
| `https://huggingface.co/datasets/electricsheepeurope/europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `huggingface` | `harvested` | 888 | 2/2 | `e69687d63a5c...` |
| `https://huggingface.co/datasets/electricsheepeurope/europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `huggingface` | `harvested` | 888 | 1/2 | `e69687d63a5c...` |
| `https://huggingface.co/datasets/electricsheepeurope/europe-owid-child-mortality-gdp-per-capita` | `huggingface` | `harvested` | 583 | 2/2 | `e1e20aab588e...` |
| `https://www.kaggle.com/datasets/bushraqurban/world-health-indicators-dataset/versions/1` | `kaggle` | `harvested` | 6,650 | 9/9 | `e82af6876d4c...` |
| `https://doi.org/10.7910/DVN/PQUUEF` | `harvard_dataverse` | `harvest_failed` | 0 | — | — |
| `https://www.kaggle.com/datasets/mikhail1681/adult-mortality-rate-2019-2021/versions/10` | `kaggle` | `harvested` | 297 | 0/6 | `ab2442be65ca...` |
| `https://huggingface.co/datasets/electricsheepeurope/europe-owid-difference-in-female-and-male-life-expectancy-at-birth` | `huggingface` | `harvested` | 887 | 1/1 | `366de2e42075...` |
| `https://doi.org/10.7910/DVN/GJQNEQ` | `harvard_dataverse` | `harvest_failed` | 0 | — | — |
| `https://www.kaggle.com/datasets/iamsouravbanerjee/human-development-index-dataset/versions/7` | `kaggle` | `harvested` | 195 | 1/1 | `595004251b02...` |

## 2. Missing Values Audit (Computed from Harvested Files)

| Source | Variable | Exists? | % Missing | Unique Non-Null |
|---|---|---|---:|---:|
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `World_Bank_s_2025_income_classification` | Yes | 8.33% | 2 |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `Child_mortality` | Yes | 52.59% | 421 |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `Female_minus_male_life_expectancy` | Yes | 0.00% | 803 |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `GDP_per_capita` | **No** | 100.00% | 0 |
| `europe-owid-child-mortality-gdp-per-capita` | `Child_mortality_rate` | Yes | 9.78% | 280 |
| `europe-owid-child-mortality-gdp-per-capita` | `GDP_per_capita__int-__` | Yes | 11.49% | 514 |
| `1` | `prev_undernourishment` | Yes | 27.74% | 1,373 |
| `1` | `under_5_mortality` | Yes | 11.94% | 2,119 |
| `1` | `infant_mortality` | Yes | 11.94% | 1,783 |
| `1` | `life_expect` | Yes | 6.92% | 5,792 |
| `1` | `inci_tuberc` | Yes | 18.36% | 706 |
| `1` | `maternal_mortality` | Yes | 26.42% | 879 |
| `1` | `prev_hiv` | Yes | 35.79% | 837 |
| `1` | `health_exp` | Yes | 22.30% | 4,709 |
| `1` | `neonatal_mortality` | Yes | 11.94% | 1,372 |
| `10` | `Average_HEXP($)` | **No** | 100.00% | 0 |
| `10` | `Average_GDP(M$)` | **No** | 100.00% | 0 |
| `10` | `Average_GDP_per_capita($)` | **No** | 100.00% | 0 |
| `10` | `AMR_male(per_1000_male_adults)` | **No** | 100.00% | 0 |
| `10` | `AMR_female(per_1000_female_adults)` | **No** | 100.00% | 0 |
| `10` | `Average_CDR` | **No** | 100.00% | 0 |
| `europe-owid-difference-in-female-and-male-life-expectancy-at-birth` | `Life_expectancy__female-male_difference__at_birth__period` | Yes | 0.00% | 802 |
| `7` | `HDI Rank (2021)` | Yes | 2.05% | 162 |

## 2b. Restored Variables & Units (`cdif-hf-restore.py` Cache)

| Source Dataset | Restored Variable | Unit | Description |
|---|---|---|---|
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `dataset split name` | `—` | The name of the dataset split containing the record. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `dataset split` | `—` | The specific data split identifier. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `country name` | `—` | The full name of the European country. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `country ISO3 code` | `—` | The three-letter ISO 3166-1 alpha-3 country code. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `year` | `—` | The calendar year of the observation, spanning from 1751 to 2023. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `difference in life expectancy between females and males` | `yr` | The difference in life expectancy between females and males, calculated as female life expectancy mi |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `child mortality` | `—` | The rate of child mortality within the given country and year. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `World Bank 2025 income classification` | `—` | The income group classification of the country as defined by the World Bank for 2025. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `dataset split name` | `—` | The name of the dataset split containing the record. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `dataset split` | `—` | The specific data split identifier. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `country name` | `—` | The full name of the European country. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `country ISO3 code` | `—` | The three-letter ISO 3166-1 alpha-3 country code. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `year` | `—` | The calendar year of the observation, spanning from 1751 to 2023. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `difference in life expectancy between females and males` | `yr` | The difference in life expectancy between females and males, calculated as female life expectancy mi |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `child mortality` | `—` | The rate of child mortality within the given country and year. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `World Bank 2025 income classification` | `—` | The income group classification of the country as defined by the World Bank for 2025. |
| `europe-owid-child-mortality-gdp-per-capita` | `split name` | `—` | The name of the dataset split (e.g., 'train'). |
| `europe-owid-child-mortality-gdp-per-capita` | `split` | `—` | The specific split identifier for the record. |
| `europe-owid-child-mortality-gdp-per-capita` | `country name` | `—` | The full name of the European country. |
| `europe-owid-child-mortality-gdp-per-capita` | `country ISO3 code` | `—` | The three-letter ISO 3166-1 alpha-3 code for the country. |
| `europe-owid-child-mortality-gdp-per-capita` | `year` | `—` | The calendar year of the observation, spanning from 1950 to 2023. |
| `europe-owid-child-mortality-gdp-per-capita` | `child mortality rate` | `—` | The rate of child mortality within the specified country and year. |
| `europe-owid-child-mortality-gdp-per-capita` | `GDP per capita` | `int-$` | The gross domestic product per person, measured in international dollars. |
| `europe-owid-child-mortality-gdp-per-capita` | `population` | `—` | The total population size of the country for the given year. |
| `europe-owid-child-mortality-gdp-per-capita` | `world region` | `—` | The geographical region as categorized by Our World in Data (e.g., 'Europe'). |
| `europe-owid-child-mortality-gdp-per-capita` | `GDP per capita annotations` | `—` | Additional notes or annotations regarding the GDP per capita measurement. |
| `1` | `Country Name` | `—` | The name of the country for which the health indicators are reported. |
| `1` | `Country Code` | `—` | The ISO country code used to uniquely identify the country. |
| `1` | `Year` | `—` | The calendar year for which the health data is reported, covering the period from 1999 to 2023. |
| `1` | `Current Health Expenditure` | `%` | The percentage of a country's Gross Domestic Product (GDP) allocated to health expenditure. |
| `1` | `Life Expectancy at Birth` | `yr` | The average number of years a newborn is expected to live, assuming age-specific mortality rates rem |
| `1` | `Maternal Mortality Rate` | `deaths per 100,000 live births` | The number of maternal deaths per 100,000 live births. |
| `1` | `Infant Mortality Rate` | `deaths per 1,000 live births` | The number of infant deaths for children under 1 year of age per 1,000 live births. |
| `1` | `Neonatal Mortality Rate` | `deaths per 1,000 live births` | The number of deaths of children under 28 days of age per 1,000 live births. |
| `1` | `Under-5 Mortality Rate` | `deaths per 1,000 live births` | The number of deaths of children under 5 years of age per 1,000 live births. |
| `1` | `HIV Prevalence` | `%` | The percentage of the population aged 15-49 years living with HIV. |
| `1` | `Tuberculosis Incidence` | `cases per 100,000 people` | The number of new cases of tuberculosis per 100,000 people. |
| `1` | `Prevalence of Undernourishment` | `%` | The percentage of the population whose caloric intake is below the minimum required for a healthy li |
| `10` | `Country` | `—` | The name of the country under study. |
| `10` | `Continent` | `—` | The continent where the country is located. |
| `10` | `Average Population` | `thousands of people` | The average population of the country for the period 2019-2021. |
| `10` | `Average Gross Domestic Product` | `million USD` | The average Gross Domestic Product (GDP) of the country for the period 2019-2021. |
| `10` | `Average GDP per Capita` | `USD` | The average Gross Domestic Product per person for the period 2019-2021. |
| `10` | `Average Health Expenditure Per Capita` | `USD` | The average health care expenditure per person in the country under study. |
| `10` | `Development Level` | `—` | The calculated level of state development based exclusively on GDP per capita. |
| `10` | `Adult Female Mortality Rate` | `deaths per 1,000 adults` | The average annual mortality rate of adult women per 1,000 adult women for the period 2019-2023. |
| `10` | `Adult Male Mortality Rate` | `deaths per 1,000 adults` | The average annual mortality rate of adult men per 1,000 adult men for the period 2019-2023. |
| `10` | `Average Crude Death Rate` | `—` | The average crude mortality rate for the period 2019–2021 in the country under study. |
| `10` | `Female Mortality Rate` | `—` | Uncleaned adult female mortality data from the source Draft_AMR file. |
| `10` | `Male Mortality Rate` | `—` | Uncleaned adult male mortality data from the source Draft_AMR file. |
| `10` | `Indicator Series Name` | `—` | The descriptive name of the data series in the Crude Death Rate draft file. |
| `10` | `Indicator Series Code` | `—` | The unique alphanumeric code for the data series in the Crude Death Rate draft file. |
| `10` | `Country Name` | `—` | The name of the country in the Crude Death Rate draft file. |
| `10` | `Country Code` | `—` | The standardized country code in the Crude Death Rate draft file. |
| `10` | `Crude Death Rate 1990` | `—` | The crude death rate for the year 1990 from the uncleaned draft dataset. |
| `10` | `Crude Death Rate 2000` | `—` | The crude death rate for the year 2000 from the uncleaned draft dataset. |
| `10` | `Crude Death Rate 2014` | `—` | The crude death rate for the year 2014 from the uncleaned draft dataset. |
| `10` | `Crude Death Rate 2015` | `—` | The crude death rate for the year 2015 from the uncleaned draft dataset. |
| `10` | `Crude Death Rate 2016` | `—` | The crude death rate for the year 2016 from the uncleaned draft dataset. |
| `10` | `Crude Death Rate 2017` | `—` | The crude death rate for the year 2017 from the uncleaned draft dataset. |
| `10` | `Crude Death Rate 2018` | `—` | The crude death rate for the year 2018 from the uncleaned draft dataset. |
| `10` | `Crude Death Rate 2019` | `—` | The crude death rate for the year 2019 from the uncleaned draft dataset. |
| `10` | `Crude Death Rate 2020` | `—` | The crude death rate for the year 2020 from the uncleaned draft dataset. |
| `10` | `Crude Death Rate 2021` | `—` | The crude death rate for the year 2021 from the uncleaned draft dataset. |
| `10` | `Crude Death Rate 2022` | `—` | The crude death rate for the year 2022 from the uncleaned draft dataset. |
| `10` | `Crude Death Rate 2023` | `—` | The crude death rate for the year 2023 from the uncleaned draft dataset. |
| `10` | `Gross Domestic Product` | `million USD` | The uncleaned GDP data from the Draft_GDP file. |
| `10` | `Expenditure Indicator` | `—` | The indicator name for health expenditure in the Draft_HEXP file. |
| `10` | `Unspecified Column` | `—` | An unnamed column in the Draft_HEXP file with no provided description. |
| `10` | `Health Expenditure 2019` | `—` | Uncleaned health expenditure data for the year 2019 from the Draft_HEXP file. |
| `10` | `Health Expenditure 2020` | `—` | Uncleaned health expenditure data for the year 2020 from the Draft_HEXP file. |
| `10` | `Health Expenditure 2021` | `—` | Uncleaned health expenditure data for the year 2021 from the Draft_HEXP file. |
| `10` | `Population 2013` | `—` | Uncleaned population data for the year 2013 from the Draft_Population file. |
| `europe-owid-difference-in-female-and-male-life-expectancy-at-birth` | `dataset split name` | `—` | The name of the dataset split containing the record. |
| `europe-owid-difference-in-female-and-male-life-expectancy-at-birth` | `dataset split` | `—` | The specific partition of the dataset to which the record belongs. |
| `europe-owid-difference-in-female-and-male-life-expectancy-at-birth` | `country name` | `—` | The common name of the European country. |
| `europe-owid-difference-in-female-and-male-life-expectancy-at-birth` | `country ISO 3166-1 alpha-3 code` | `—` | The three-letter ISO country code identifying the European country. |
| `europe-owid-difference-in-female-and-male-life-expectancy-at-birth` | `year` | `—` | The calendar year for which the life expectancy difference was recorded. |
| `europe-owid-difference-in-female-and-male-life-expectancy-at-birth` | `life expectancy difference at birth` | `yr` | The difference in life expectancy at birth between females and males. |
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

## 3. Cross-File Join Validation Results

| Left Dataset | Right Dataset | Status | Join Key | Cardinality | Overlap | Detail |
|---|---|---|---|---|---:|---|
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `JOIN_REFUSED` | `year` | `M:N` | 273 | Unsafe many-to-many (M:N) join on 'year' (273 overlapping keys); requires composite key or pre-aggregation. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `europe-owid-child-mortality-gdp-per-capita` | `JOIN_REFUSED` | `year` | `M:N` | 74 | Unsafe many-to-many (M:N) join on 'year' (74 overlapping keys); requires composite key or pre-aggregation. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `1` | `JOIN_REFUSED` | `year` | `M:N` | 25 | Unsafe many-to-many (M:N) join on 'year' (25 overlapping keys); requires composite key or pre-aggregation. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `10` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `europe-owid-difference-in-female-and-male-life-expectancy-at-birth` | `JOIN_REFUSED` | `year` | `M:N` | 273 | Unsafe many-to-many (M:N) join on 'year' (273 overlapping keys); requires composite key or pre-aggregation. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-child-mortality` | `7` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `europe-owid-child-mortality-gdp-per-capita` | `JOIN_REFUSED` | `year` | `M:N` | 74 | Unsafe many-to-many (M:N) join on 'year' (74 overlapping keys); requires composite key or pre-aggregation. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `1` | `JOIN_REFUSED` | `year` | `M:N` | 25 | Unsafe many-to-many (M:N) join on 'year' (25 overlapping keys); requires composite key or pre-aggregation. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `10` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `europe-owid-difference-in-female-and-male-life-expectancy-at-birth` | `JOIN_REFUSED` | `year` | `M:N` | 273 | Unsafe many-to-many (M:N) join on 'year' (273 overlapping keys); requires composite key or pre-aggregation. |
| `europe-owid-difference-in-life-expectancy-between-females-and-males-vs-gdp-per-capita` | `7` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `europe-owid-child-mortality-gdp-per-capita` | `1` | `JOIN_REFUSED` | `year` | `M:N` | 25 | Unsafe many-to-many (M:N) join on 'year' (25 overlapping keys); requires composite key or pre-aggregation. |
| `europe-owid-child-mortality-gdp-per-capita` | `10` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `europe-owid-child-mortality-gdp-per-capita` | `europe-owid-difference-in-female-and-male-life-expectancy-at-birth` | `JOIN_REFUSED` | `year` | `M:N` | 74 | Unsafe many-to-many (M:N) join on 'year' (74 overlapping keys); requires composite key or pre-aggregation. |
| `europe-owid-child-mortality-gdp-per-capita` | `7` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `1` | `10` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `1` | `europe-owid-difference-in-female-and-male-life-expectancy-at-birth` | `JOIN_REFUSED` | `year` | `M:N` | 25 | Unsafe many-to-many (M:N) join on 'year' (25 overlapping keys); requires composite key or pre-aggregation. |
| `1` | `7` | `JOIN_SUCCEEDED` | `country <-> Country` | `N:1` | 173 | Joined on 'country <-> Country' (N:1, 173 overlapping keys, 88.7% overlap). |
| `10` | `europe-owid-difference-in-female-and-male-life-expectancy-at-birth` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `10` | `7` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |
| `europe-owid-difference-in-female-and-male-life-expectancy-at-birth` | `7` | `JOIN_REFUSED` | `—` | `—` | 0 | No valid shared join-key column found between harvested tables. |

## 4. SPARQL 1.1 Semantic Integration

- **Execution Status:** `executed_local_rdflib`
- **RDF Graph:** `research/life expectancy, healthcare expenditure, income inequality/integrated/graph.ttl` (~6,203 triples, SHA-256: `7f2f63ec6078...`)
- **SPARQL Query:** `research/life expectancy, healthcare expenditure, income inequality/integrated/integrate.rq`
- **Matched Cross-Dataset Entity Groups:** **100**
