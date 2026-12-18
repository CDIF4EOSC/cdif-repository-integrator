### Theme 1: Hydrology & Geography
This group contains the spatial identifiers used to categorize the pollution exports by river basin.

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `subbasin` | Sub-basin Identifier | Numerical code identifying the specific river sub-basin. | dimensionless | https://doi.org/10.17026/PT/EOYPIN | None |

---

### Theme 2: Pollution & Nutrients
This group consists of future scenario exports for various pollutants (DIN, DIP, DON, DOP, TCS) across different sources (dirt/runoff, sewr/treated sewage, sewu/untreated sewage), timeframes (21, 50), and scenario levels (s1, s5).

**Key for Variable Codes:**
- **DIN**: Dissolved Inorganic Nitrogen
- **DIP**: Dissolved Inorganic Phosphorus
- **DON**: Dissolved Organic Nitrogen
- **DOP**: Dissolved Organic Phosphorus
- **TCS**: Total Combined Solutes/Pollutants
- **dirt**: Diffuse source (runoff)
- **sewr**: Treated sewage
- **sewu**: Untreated sewage

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Mpnt_DIP_dirt_21_s5` | DIP Export (Runoff, 2021, Scenario 5) | Dissolved Inorganic Phosphorus export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIP_dirt_50_s1` | DIP Export (Runoff, 2050, Scenario 1) | Dissolved Inorganic Phosphorus export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIP_dirt_50_s5` | DIP Export (Runoff, 2050, Scenario 5) | Dissolved Inorganic Phosphorus export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIP_dirt_21_s1` | DIP Export (Runoff, 2021, Scenario 1) | Dissolved Inorganic Phosphorus export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIN_dirt_21_s5` | DIN Export (Runoff, 2021, Scenario 5) | Dissolved Inorganic Nitrogen export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIN_dirt_50_s5` | DIN Export (Runoff, 2050, Scenario 5) | Dissolved Inorganic Nitrogen export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DON_dirt_21_s5` | DON Export (Runoff, 2021, Scenario 5) | Dissolved Organic Nitrogen export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DON_dirt_50_s5` | DON Export (Runoff, 2050, Scenario 5) | Dissolved Organic Nitrogen export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIN_dirt_50_s1` | DIN Export (Runoff, 2050, Scenario 1) | Dissolved Inorganic Nitrogen export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DON_dirt_50_s1` | DON Export (Runoff, 2050, Scenario 1) | Dissolved Organic Nitrogen export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DOP_dirt_50_s5` | DOP Export (Runoff, 2050, Scenario 5) | Dissolved Organic Phosphorus export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIN_dirt_21_s1` | DIN Export (Runoff, 2021, Scenario 1) | Dissolved Inorganic Nitrogen export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DOP_dirt_21_s5` | DOP Export (Runoff, 2021, Scenario 5) | Dissolved Organic Phosphorus export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DON_dirt_21_s1` | DON Export (Runoff, 2021, Scenario 1) | Dissolved Organic Nitrogen export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIP_sewr_21_s5` | DIP Export (Treated Sewage, 2021, Scenario 5) | Dissolved Inorganic Phosphorus export from treated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIP_sewu_21_s5` | DIP Export (Untreated Sewage, 2021, Scenario 5) | Dissolved Inorganic Phosphorus export from untreated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIP_sewr_50_s5` | DIP Export (Treated Sewage, 2050, Scenario 5) | Dissolved Inorganic Phosphorus export from treated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIN_sewr_50_s5` | DIN Export (Treated Sewage, 2050, Scenario 5) | Dissolved Inorganic Nitrogen export from treated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIN_sewr_21_s5` | DIN Export (Treated Sewage, 2021, Scenario 5) | Dissolved Inorganic Nitrogen export from treated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DOP_sewr_21_s5` | DOP Export (Treated Sewage, 2021, Scenario 5) | Dissolved Organic Phosphorus export from treated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIP_sewu_50_s5` | DIP Export (Untreated Sewage, 2050, Scenario 5) | Dissolved Inorganic Phosphorus export from untreated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DOP_sewr_50_s5` | DOP Export (Treated Sewage, 2050, Scenario 5) | Dissolved Organic Phosphorus export from treated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DOP_dirt_50_s1` | DOP Export (Runoff, 2050, Scenario 1) | Dissolved Organic Phosphorus export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DOP_sewu_21_s5` | DOP Export (Untreated Sewage, 2021, Scenario 5) | Dissolved Organic Phosphorus export from untreated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIP_sewr_50_s1` | DIP Export (Treated Sewage, 2050, Scenario 1) | Dissolved Inorganic Phosphorus export from treated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DOP_sewu_50_s5` | DOP Export (Untreated Sewage, 2050, Scenario 5) | Dissolved Organic Phosphorus export from untreated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_TCS_sewr_21_s5` | TCS Export (Treated Sewage, 2021, Scenario 5) | Total Combined Solutes export from treated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIP_sewu_50_s1` | DIP Export (Untreated Sewage, 2050, Scenario 1) | Dissolved Inorganic Phosphorus export from untreated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIP_sewr_21_s1` | DIP Export (Treated Sewage, 2021, Scenario 1) | Dissolved Inorganic Phosphorus export from treated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIP_sewu_21_s1` | DIP Export (Untreated Sewage, 2021, Scenario 1) | Dissolved Inorganic Phosphorus export from untreated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_TCS_sewr_50_s5` | TCS Export (Treated Sewage, 2050, Scenario 5) | Total Combined Solutes export from treated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIN_sewu_21_s5` | DIN Export (Untreated Sewage, 2021, Scenario 5) | Dissolved Inorganic Nitrogen export from untreated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIN_sewr_50_s1` | DIN Export (Treated Sewage, 2050, Scenario 1) | Dissolved Inorganic Nitrogen export from treated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIN_sewu_50_s5` | DIN Export (Untreated Sewage, 2050, Scenario 5) | Dissolved Inorganic Nitrogen export from untreated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIN_sewu_21_s1` | DIN Export (Untreated Sewage, 2021, Scenario 1) | Dissolved Inorganic Nitrogen export from untreated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DIN_sewr_21_s1` | DIN Export (Treated Sewage, 2021, Scenario 1) | Dissolved Inorganic Nitrogen export from treated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DOP_sewr_50_s1` | DOP Export (Treated Sewage, 2050, Scenario 1) | Dissolved Organic Phosphorus export from treated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DOP_dirt_21_s1` | DOP Export (Runoff, 2021, Scenario 1) | Dissolved Organic Phosphorus export from diffuse sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| `Mpnt_DOP_sewu_50_s1` | DOP Export (Untreated Sewage, 2050, Scenario 1) | Dissolved Organic Phosphorus export from untreated wastewater. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |

### Data Curation for River Exports of Multiple Pollutants (Chunk 2/7)

The variables in this chunk primarily focus on future scenario modeling of riverine nutrient exports. Based on the naming convention (e.g., `Mpnt_DIN_sewt_21_s1`), the variables are encoded as follows: **Pollutant** (DIN, DOP, DIP, DON, TCS, DCL, MIP) + **Source/Sector** (sewu: urban, sewr: rural, sewt: total) + **Scenario/Year** (21: 2021/Baseline, 50: 2050/Future) + **Scenario Version** (s1, s5).

---

#### Group 1: Pollution & Nutrients (Nitrogen & Phosphorus)
This group includes Dissolved Inorganic Nitrogen (DIN), Dissolved Organic Nitrogen (DON), Dissolved Organic Phosphorus (DOP), and Dissolved Inorganic Phosphorus (DIP).

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Mpnt_DIN_sewu_50_s1 | Urban Dissolved Inorganic Nitrogen (2050, S1) | Future river export of dissolved inorganic nitrogen from urban sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIN_sewt_21_s5 | Total Dissolved Inorganic Nitrogen (2021, S5) | Baseline river export of dissolved inorganic nitrogen from all sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIN_sewt_50_s5 | Total Dissolved Inorganic Nitrogen (2050, S5) | Future river export of dissolved inorganic nitrogen from all sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIN_sewt_50_s1 | Total Dissolved Inorganic Nitrogen (2050, S1) | Future river export of dissolved inorganic nitrogen from all sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIN_sewt_21_s1 | Total Dissolved Inorganic Nitrogen (2021, S1) | Baseline river export of dissolved inorganic nitrogen from all sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_sewr_21_s5 | Rural Dissolved Organic Nitrogen (2021, S5) | Baseline river export of dissolved organic nitrogen from rural sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_sewr_50_s5 | Rural Dissolved Organic Nitrogen (2050, S5) | Future river export of dissolved organic nitrogen from rural sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_sewu_50_s5 | Urban Dissolved Organic Nitrogen (2050, S5) | Future river export of dissolved organic nitrogen from urban sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_sewu_21_s5 | Urban Dissolved Organic Nitrogen (2021, S5) | Baseline river export of dissolved organic nitrogen from urban sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_sewr_50_s1 | Rural Dissolved Organic Nitrogen (2050, S1) | Future river export of dissolved organic nitrogen from rural sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_sewr_21_s1 | Rural Dissolved Organic Nitrogen (2021, S1) | Baseline river export of dissolved organic nitrogen from rural sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_sewu_50_s1 | Urban Dissolved Organic Nitrogen (2050, S1) | Future river export of dissolved organic nitrogen from urban sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOP_sewr_21_s1 | Rural Dissolved Organic Phosphorus (2021, S1) | Baseline river export of dissolved organic phosphorus from rural sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOP_sewu_21_s1 | Urban Dissolved Organic Phosphorus (2021, S1) | Baseline river export of dissolved organic phosphorus from urban sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOP_sewt_21_s5 | Total Dissolved Organic Phosphorus (2021, S5) | Baseline river export of dissolved organic phosphorus from all sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOP_sewt_50_s5 | Total Dissolved Organic Phosphorus (2050, S5) | Future river export of dissolved organic phosphorus from all sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIP_sewt_21_s5 | Total Dissolved Inorganic Phosphorus (2021, S5) | Baseline river export of dissolved inorganic phosphorus from all sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIP_sewt_50_s5 | Total Dissolved Inorganic Phosphorus (2050, S5) | Future river export of dissolved inorganic phosphorus from all sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIP_sewt_50_s1 | Total Dissolved Inorganic Phosphorus (2050, S1) | Future river export of dissolved inorganic phosphorus from all sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIP_sewt_21_s1 | Total Dissolved Inorganic Phosphorus (2021, S1) | Baseline river export of dissolved inorganic phosphorus from all sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |

#### Group 2: Pollution & Nutrients (Other Pollutants)
This group includes Total Carbon/Sulfur (TCS), Dissolved Chlorine/Chlorides (DCL), and Metal/Inorganic Phosphorus (MIP) indicators.

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Mpnt_TCS_sewr_50_s1 | Rural Total Carbon/Sulfur (2050, S1) | Future river export of total carbon/sulfur from rural sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_TCS_sewr_21_s1 | Rural Total Carbon/Sulfur (2021, S1) | Baseline river export of total carbon/sulfur from rural sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_TCS_sewu_50_s5 | Urban Total Carbon/Sulfur (2050, S5) | Future river export of total carbon/sulfur from urban sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_TCS_sewu_21_s5 | Urban Total Carbon/Sulfur (2021, S5) | Baseline river export of total carbon/sulfur from urban sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_TCS_sewu_50_s1 | Urban Total Carbon/Sulfur (2050, S1) | Future river export of total carbon/sulfur from urban sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_TCS_sewu_21_s1 | Urban Total Carbon/Sulfur (2021, S1) | Baseline river export of total carbon/sulfur from urban sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_TCS_sewt_21_s5 | Total Total Carbon/Sulfur (2021, S5) | Baseline river export of total carbon/sulfur from all sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DCL_sewr_50_s5 | Rural Dissolved Chlorine (2050, S5) | Future river export of dissolved chlorine from rural sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DCL_sewr_21_s5 | Rural Dissolved Chlorine (2021, S5) | Baseline river export of dissolved chlorine from rural sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_trs_sewr_21_s5 | Rural Metal/Inorganic Phosphorus (2021, S5) | Baseline river export of metal/inorganic phosphorus from rural sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_trs_sewr_50_s5 | Rural Metal/Inorganic Phosphorus (2050, S5) | Future river export of metal/inorganic phosphorus from rural sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_trs_sewr_50_s1 | Rural Metal/Inorganic Phosphorus (2050, S1) | Future river export of metal/inorganic phosphorus from rural sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_trs_sewu_21_s5 | Urban Metal/Inorganic Phosphorus (2021, S5) | Baseline river export of metal/inorganic phosphorus from urban sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_trs_sewr_21_s1 | Rural Metal/Inorganic Phosphorus (2021, S1) | Baseline river export of metal/inorganic phosphorus from rural sources (Scenario 1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_trs_sewu_50_s5 | Urban Metal/Inorganic Phosphorus (2050, S5) | Future river export of metal/inorganic phosphorus from urban sources (Scenario 5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |

#### Group 3: Pollution Indicators (Point-Source Metrics)
This group contains variables ending in `pntma`, representing point-source specific mass or area indicators.

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Mpnt_DINpntma_50_s5 | DIN Point Source Metric (2050, S5) | Future point-source mass/area indicator for dissolved inorganic nitrogen (Scenario 5). | kg/km² | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DINpntma_21_s5 | DIN Point Source Metric (2021, S5) | Baseline point-source mass/area indicator for dissolved inorganic nitrogen (Scenario 5). | kg/km² | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIPpntma_21_s5 | DIP Point Source Metric (2021, S5) | Baseline point-source mass/area indicator for dissolved inorganic phosphorus (Scenario 5). | kg/km² | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIPpntma_50_s5 | DIP Point Source Metric (2050, S5) | Future point-source mass/area indicator for dissolved inorganic phosphorus (Scenario 5). | kg/km² | https://doi.org/10.17026/PT/EOYPIN | None |

#### Group 4: Hydrology/Geography & Context
General identifiers for the spatial or scenario context of the data.

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| A | Basin Identifier | Unique alphanumeric code identifying the river sub-basin or study area. | dimensionless | https://doi.org/10.17026/PT/EOYPIN | None |

### Scientific Data Curation: Future River Pollutant Export Scenarios

The variables provided belong to a complex dataset mapping pollutants across different scenarios, timeframes, and sources. Based on the naming convention (e.g., `Mpnt_` = Pollutant, `DIP/DIN` = Nutrient types, `sewt/sewu/dirr` = sources, `21/50` = years, `s1/s5` = scenarios), the data is categorized into **Pollution & Nutrients** and **Geography/Context**.

#### Group 1: Pollution & Nutrients (Nutrient Fluxes & Pollutant Loads)
This group contains the pollutant export variables. The variables are differentiated by pollutant type (DIP, DIN, DOP, DCL, DON, TCS, MIP), source (sewt: sewage treated, sewu: sewage untreated, sewr: sewage rural, dirr: direct runoff rural, diru: direct runoff urban, pntma: point sources), and scenario/time projections.

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Mpnt_TCS_sewt_50_s5 | Triclosan export (treated sewage, 50y, scenario 5) | Future export of Triclosan from treated sewage sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_TCS_sewt_50_s1 | Triclosan export (treated sewage, 50y, scenario 1) | Future export of Triclosan from treated sewage sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_TCS_sewt_21_s1 | Triclosan export (treated sewage, 21y, scenario 1) | Future export of Triclosan from treated sewage sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIP_dirr_21_s5 | Dissolved Inorganic Phosphorus export (rural runoff, 21y, scenario 5) | Future export of DIP from direct rural runoff. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIP_dirr_21_s1 | Dissolved Inorganic Phosphorus export (rural runoff, 21y, scenario 1) | Future export of DIP from direct rural runoff. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIP_dirr_50_s1 | Dissolved Inorganic Phosphorus export (rural runoff, 50y, scenario 1) | Future export of DIP from direct rural runoff. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIP_diru_21_s5 | Dissolved Inorganic Phosphorus export (urban runoff, 21y, scenario 5) | Future export of DIP from direct urban runoff. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIPpntma_21_s1 | Dissolved Inorganic Phosphorus export (point sources, 21y, scenario 1) | Future export of DIP from combined point sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIPpntma_50_s1 | Dissolved Inorganic Phosphorus export (point sources, 50y, scenario 1) | Future export of DIP from combined point sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIN_dirr_21_s5 | Dissolved Inorganic Nitrogen export (rural runoff, 21y, scenario 5) | Future export of DIN from direct rural runoff. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIN_dirr_50_s5 | Dissolved Inorganic Nitrogen export (rural runoff, 50y, scenario 5) | Future export of DIN from direct rural runoff. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIN_diru_21_s5 | Dissolved Inorganic Nitrogen export (urban runoff, 21y, scenario 5) | Future export of DIN from direct urban runoff. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DINpntma_21_s1 | Dissolved Inorganic Nitrogen export (point sources, 21y, scenario 1) | Future export of DIN from combined point sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DINpntma_50_s1 | Dissolved Inorganic Nitrogen export (point sources, 50y, scenario 1) | Future export of DIN from combined point sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_sewu_21_s1 | Dissolved Organic Nitrogen export (untreated sewage, 21y, scenario 1) | Future export of DON from untreated sewage sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_sewt_21_s5 | Dissolved Organic Nitrogen export (treated sewage, 21y, scenario 5) | Future export of DON from treated sewage sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOP_sewt_21_s1 | Dissolved Organic Phosphorus export (treated sewage, 21y, scenario 1) | Future export of DOP from treated sewage sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOP_sewt_50_s1 | Dissolved Organic Phosphorus export (treated sewage, 50y, scenario 1) | Future export of DOP from treated sewage sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOPpntma_21_s5 | Dissolved Organic Phosphorus export (point sources, 21y, scenario 5) | Future export of DOP from combined point sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOPpntma_50_s5 | Dissolved Organic Phosphorus export (point sources, 50y, scenario 5) | Future export of DOP from combined point sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DCL_sewu_21_s5 | Dissolved Chlorine export (untreated sewage, 21y, scenario 5) | Future export of DCL from untreated sewage sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DCL_sewu_50_s1 | Dissolved Chlorine export (untreated sewage, 50y, scenario 1) | Future export of DCL from untreated sewage sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DCL_sewu_50_s5 | Dissolved Chlorine export (untreated sewage, 50y, scenario 5) | Future export of DCL from untreated sewage sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DCL_sewt_21_s5 | Dissolved Chlorine export (treated sewage, 21y, scenario 5) | Future export of DCL from treated sewage sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DCL_sewt_50_s5 | Dissolved Chlorine export (treated sewage, 50y, scenario 5) | Future export of DCL from treated sewage sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DCL_sewr_21_s1 | Dissolved Chlorine export (rural sewage, 21y, scenario 1) | Future export of DCL from rural sewage sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DCL_sewr_50_s1 | Dissolved Chlorine export (rural sewage, 50y, scenario 1) | Future export of DCL from rural sewage sources. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_ldry_sewr_21_s5 | Mixed Ionic Pollutant export (laundry/rural sewage, 21y, scenario 5) | Future export of MIP from rural laundry sewage. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_ldry_sewr_50_s1 | Mixed Ionic Pollutant export (laundry/rural sewage, 50y, scenario 1) | Future export of MIP from rural laundry sewage. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_ldry_sewr_50_s5 | Mixed Ionic Pollutant export (laundry/rural sewage, 50y, scenario 5) | Future export of MIP from rural laundry sewage. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_pcp_sewr_21_s5 | Mixed Ionic Pollutant export (personal care/rural sewage, 21y, scenario 5) | Future export of MIP from rural personal care products. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_pcp_sewr_50_s1 | Mixed Ionic Pollutant export (personal care/rural sewage, 50y, scenario 1) | Future export of MIP from rural personal care products. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_pcp_sewr_50_s5 | Mixed Ionic Pollutant export (personal care/rural sewage, 50y, scenario 5) | Future export of MIP from rural personal care products. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_dst_sewr_21_s5 | Mixed Ionic Pollutant export (detergents/rural sewage, 21y, scenario 5) | Future export of MIP from rural detergents. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_dst_sewr_50_s5 | Mixed Ionic Pollutant export (detergents/rural sewage, 50y, scenario 5) | Future export of MIP from rural detergents. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_trs_sewu_21_s1 | Mixed Ionic Pollutant export (transport/untreated sewage, 21y, scenario 1) | Future export of MIP from transport-related untreated sewage. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_trs_sewu_50_s1 | Mixed Ionic Pollutant export (transport/untreated sewage, 50y, scenario 1) | Future export of MIP from transport-related untreated sewage. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_trs_sewt_21_s5 | Mixed Ionic Pollutant export (transport/treated sewage, 21y, scenario 5) | Future export of MIP from transport-related treated sewage. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_trs_sewt_50_s5 | Mixed Ionic Pollutant export (transport/treated sewage, 50y, scenario 5) | Future export of MIP from transport-related treated sewage. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |

#### Group 2: Hydrology & Geography
This group identifies the spatial context of the measurements.

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| B | Basin Identifier | Unique code or name identifying the river sub-basin. | string | https://doi.org/10.17026/PT/EOYPIN | None |

### Thematic Group 1: Pollution & Nutrients (Nitrogen & Phosphorus)
This group contains variables related to the export of Dissolved Inorganic Nitrogen (DIN), Dissolved Organic Nitrogen (DON), Dissolved Inorganic Phosphorus (DIP), and Dissolved Organic Phosphorus (DOP) under various scenarios and source paths.

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Mpnt_DIN_dirr_50_s1 | DIN Direct Runoff (Scenario 50_S1) | Dissolved Inorganic Nitrogen from direct runoff in scenario 50_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIN_dirr_21_s1 | DIN Direct Runoff (Scenario 21_S1) | Dissolved Inorganic Nitrogen from direct runoff in scenario 21_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIN_diru_50_s1 | DIN Direct Urban (Scenario 50_S1) | Dissolved Inorganic Nitrogen from direct urban runoff in scenario 50_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIN_diru_50_s5 | DIN Direct Urban (Scenario 50_S5) | Dissolved Inorganic Nitrogen from direct urban runoff in scenario 50_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIN_diru_21_s1 | DIN Direct Urban (Scenario 21_S1) | Dissolved Inorganic Nitrogen from direct urban runoff in scenario 21_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIP_dirr_50_s5 | DIP Direct Runoff (Scenario 50_S5) | Dissolved Inorganic Phosphorus from direct runoff in scenario 50_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIP_diru_50_s1 | DIP Direct Urban (Scenario 50_S1) | Dissolved Inorganic Phosphorus from direct urban runoff in scenario 50_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIP_diru_50_s5 | DIP Direct Urban (Scenario 50_S5) | Dissolved Inorganic Phosphorus from direct urban runoff in scenario 50_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DIP_diru_21_s1 | DIP Direct Urban (Scenario 21_S1) | Dissolved Inorganic Phosphorus from direct urban runoff in scenario 21_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_sewt_50_s1 | DON Sewage Treated (Scenario 50_S1) | Dissolved Organic Nitrogen from treated sewage in scenario 50_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_sewt_50_s5 | DON Sewage Treated (Scenario 50_S5) | Dissolved Organic Nitrogen from treated sewage in scenario 50_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_sewt_21_s1 | DON Sewage Treated (Scenario 21_S1) | Dissolved Organic Nitrogen from treated sewage in scenario 21_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DONpntma_21_s5 | DON Point Source (Scenario 21_S5) | Dissolved Organic Nitrogen from point source management in scenario 21_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DONpntma_50_s5 | DON Point Source (Scenario 50_S5) | Dissolved Organic Nitrogen from point source management in scenario 50_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOP_dirr_21_s5 | DOP Direct Runoff (Scenario 21_S5) | Dissolved Organic Phosphorus from direct runoff in scenario 21_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOP_dirr_50_s5 | DOP Direct Runoff (Scenario 50_S5) | Dissolved Organic Phosphorus from direct runoff in scenario 50_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOPpntma_21_s1 | DOP Point Source (Scenario 21_S1) | Dissolved Organic Phosphorus from point source management in scenario 21_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOPpntma_50_s1 | DOP Point Source (Scenario 50_S1) | Dissolved Organic Phosphorus from point source management in scenario 50_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |

### Thematic Group 2: Pollution & Nutrients (Chlorine & Metals/MIP)
This group contains variables related to Dissolved Chlorine (DCL) and Mixed Inorganic Pollutants (MIP) from various urban and waste sources.

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Mpnt_DCL_sewu_21_s1 | DCL Sewage Untreated (Scenario 21_S1) | Dissolved Chlorine from untreated sewage in scenario 21_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DCL_sewt_21_s1 | DCL Sewage Treated (Scenario 21_S1) | Dissolved Chlorine from treated sewage in scenario 21_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DCL_sewt_50_s1 | DCL Sewage Treated (Scenario 50_S1) | Dissolved Chlorine from treated sewage in scenario 50_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_dst_sewu_21_s5 | MIP Dust Untreated Sewage (Scenario 21_S5) | Mixed Inorganic Pollutants from dust via untreated sewage in scenario 21_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_dst_sewu_50_s5 | MIP Dust Untreated Sewage (Scenario 50_S5) | Mixed Inorganic Pollutants from dust via untreated sewage in scenario 50_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_dst_sewr_21_s1 | MIP Dust Sewage Runoff (Scenario 21_S1) | Mixed Inorganic Pollutants from dust via sewage runoff in scenario 21_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_dst_sewr_50_s1 | MIP Dust Sewage Runoff (Scenario 50_S1) | Mixed Inorganic Pollutants from dust via sewage runoff in scenario 50_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_ldry_sewu_21_s5 | MIP Laundry Untreated Sewage (Scenario 21_S5) | Mixed Inorganic Pollutants from laundry via untreated sewage in scenario 21_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_ldry_sewu_50_s5 | MIP Laundry Untreated Sewage (Scenario 50_S5) | Mixed Inorganic Pollutants from laundry via untreated sewage in scenario 50_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_ldry_sewt_21_s5 | MIP Laundry Treated Sewage (Scenario 21_S5) | Mixed Inorganic Pollutants from laundry via treated sewage in scenario 21_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_ldry_sewt_50_s5 | MIP Laundry Treated Sewage (Scenario 50_S5) | Mixed Inorganic Pollutants from laundry via treated sewage in scenario 50_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_ldry_sewr_21_s1 | MIP Laundry Sewage Runoff (Scenario 21_S1) | Mixed Inorganic Pollutants from laundry via sewage runoff in scenario 21_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_pcp_sewu_21_s5 | MIP Precipitation Untreated Sewage (Scenario 21_S5) | Mixed Inorganic Pollutants from precipitation via untreated sewage in scenario 21_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_pcp_sewu_50_s1 | MIP Precipitation Untreated Sewage (Scenario 50_S1) | Mixed Inorganic Pollutants from precipitation via untreated sewage in scenario 50_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_pcp_sewu_50_s5 | MIP Precipitation Untreated Sewage (Scenario 50_S5) | Mixed Inorganic Pollutants from precipitation via untreated sewage in scenario 50_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_pcp_sewr_21_s1 | MIP Precipitation Sewage Runoff (Scenario 21_S1) | Mixed Inorganic Pollutants from precipitation via sewage runoff in scenario 21_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_pcp_sewt_21_s5 | MIP Precipitation Treated Sewage (Scenario 21_S5) | Mixed Inorganic Pollutants from precipitation via treated sewage in scenario 21_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_pcp_sewt_50_s5 | MIP Precipitation Treated Sewage (Scenario 50_S5) | Mixed Inorganic Pollutants from precipitation via treated sewage in scenario 50_s5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_trs_sewt_21_s1 | MIP Transport Treated Sewage (Scenario 21_S1) | Mixed Inorganic Pollutants from transport via treated sewage in scenario 21_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_trs_sewt_50_s1 | MIP Transport Treated Sewage (Scenario 50_S1) | Mixed Inorganic Pollutants from transport via treated sewage in scenario 50_s1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |

### Thematic Group 3: Hydrology/Geography & Context
This group contains identifiers and indices used to categorize the sub-basins or spatial contexts of the study.

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| I | Basin Identifier | Unique numerical index for the river sub-basin. | dimensionless | https://doi.org/10.17026/PT/EOYPIN | None |
| C | Scenario/Context Index | Numerical identifier for the scenario or geographic context. | dimensionless | https://doi.org/10.17026/PT/EOYPIN | None |

### Group 1: Nutrients & Pollution (Point and Diffuse Sources)
This group contains variables related to the transport and export of Dissolved Organic Nitrogen (DON), Dissolved Organic Phosphorus (DOP), and Modified Inorganic Phosphorus (MIP) from various sources (urban, rural, wastewater, and point sources).

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Mpnt_MIP_pcp_sewu_21_s1 | Inorganic Phosphorus export (Point-PCP, Scenario 21-S1) | Export of inorganic phosphorus from point sources associated with PCP in scenario 21-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOP_diru_50_s5 | Organic Phosphorus export (Urban-Diffuse, Scenario 50-S5) | Direct urban diffuse export of dissolved organic phosphorus in scenario 50-S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_ldry_sewu_50_s1 | Inorganic Phosphorus export (Laundry-Sewage, Scenario 50-S1) | Inorganic phosphorus export from laundry sewage sources in scenario 50-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DONpntma_50_s1 | Organic Nitrogen export (Point-Main, Scenario 50-S1) | Export of dissolved organic nitrogen from main point sources in scenario 50-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOP_diru_21_s5 | Organic Phosphorus export (Urban-Diffuse, Scenario 21-S5) | Direct urban diffuse export of dissolved organic phosphorus in scenario 21-S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_dirr_21_s5 | Organic Nitrogen export (Rural-Diffuse, Scenario 21-S5) | Direct rural diffuse export of dissolved organic nitrogen in scenario 21-S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_dst_sewt_21_s5 | Inorganic Phosphorus export (Sewage-Treatment, Scenario 21-S5) | Inorganic phosphorus export from sewage treatment plants in scenario 21-S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_pcp_sewt_50_s1 | Inorganic Phosphorus export (Point-PCP, Scenario 50-S1) | Export of inorganic phosphorus from point sources associated with PCP in scenario 50-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_dst_sewu_21_s1 | Inorganic Phosphorus export (Sewage-Urban, Scenario 21-S1) | Inorganic phosphorus export from urban sewage in scenario 21-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_dst_sewu_50_s1 | Inorganic Phosphorus export (Sewage-Urban, Scenario 50-S1) | Inorganic phosphorus export from urban sewage in scenario 50-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_ldry_sewu_21_s1 | Inorganic Phosphorus export (Laundry-Sewage, Scenario 21-S1) | Inorganic phosphorus export from laundry sewage sources in scenario 21-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_pcp_sewt_21_s1 | Inorganic Phosphorus export (Point-PCP, Scenario 21-S1) | Export of inorganic phosphorus from point sources associated with PCP in scenario 21-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_ldry_sewt_50_s1 | Inorganic Phosphorus export (Laundry-Sewage, Scenario 50-S1) | Inorganic phosphorus export from laundry sewage sources in scenario 50-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_dst_sewt_50_s5 | Inorganic Phosphorus export (Sewage-Treatment, Scenario 50-S5) | Inorganic phosphorus export from sewage treatment plants in scenario 50-S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_dirr_50_s5 | Organic Nitrogen export (Rural-Diffuse, Scenario 50-S5) | Direct rural diffuse export of dissolved organic nitrogen in scenario 50-S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_ldry_sewt_21_s1 | Inorganic Phosphorus export (Laundry-Sewage, Scenario 21-S1) | Inorganic phosphorus export from laundry sewage sources in scenario 21-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_diru_21_s5 | Organic Nitrogen export (Urban-Diffuse, Scenario 21-S5) | Direct urban diffuse export of dissolved organic nitrogen in scenario 21-S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_diru_50_s5 | Organic Nitrogen export (Urban-Diffuse, Scenario 50-S5) | Direct urban diffuse export of dissolved organic nitrogen in scenario 50-S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOP_diru_50_s1 | Organic Phosphorus export (Urban-Diffuse, Scenario 50-S1) | Direct urban diffuse export of dissolved organic phosphorus in scenario 50-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOP_dirr_21_s1 | Organic Phosphorus export (Rural-Diffuse, Scenario 21-S1) | Direct rural diffuse export of dissolved organic phosphorus in scenario 21-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_dirr_50_s1 | Organic Nitrogen export (Rural-Diffuse, Scenario 50-S1) | Direct rural diffuse export of dissolved organic nitrogen in scenario 50-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_dst_sewt_50_s1 | Inorganic Phosphorus export (Sewage-Treatment, Scenario 50-S1) | Inorganic phosphorus export from sewage treatment plants in scenario 50-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_MIP_dst_sewt_21_s1 | Inorganic Phosphorus export (Sewage-Treatment, Scenario 21-S1) | Inorganic phosphorus export from sewage treatment plants in scenario 21-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DOP_diru_21_s1 | Organic Phosphorus export (Urban-Diffuse, Scenario 21-S1) | Direct urban diffuse export of dissolved organic phosphorus in scenario 21-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_diru_50_s1 | Organic Nitrogen export (Urban-Diffuse, Scenario 50-S1) | Direct urban diffuse export of dissolved organic nitrogen in scenario 50-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_dirr_21_s1 | Organic Nitrogen export (Rural-Diffuse, Scenario 21-S1) | Direct rural diffuse export of dissolved organic nitrogen in scenario 21-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DON_diru_21_s1 | Organic Nitrogen export (Urban-Diffuse, Scenario 21-S1) | Direct urban diffuse export of dissolved organic nitrogen in scenario 21-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mpnt_DONpntma_21_s1 | Organic Nitrogen export (Point-Main, Scenario 21-S1) | Export of dissolved organic nitrogen from main point sources in scenario 21-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |

### Group 2: Hydrological & Climate Indicators
This group includes Mean Annual Precipitation (MAP) differences and generic environmental coefficients.

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Mdif_MAP_50_s5 | Mean Annual Precipitation difference (Scenario 50-S5) | Change in mean annual precipitation for scenario 50-S5. | mm/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_MAP_21_s5 | Mean Annual Precipitation difference (Scenario 21-S5) | Change in mean annual precipitation for scenario 21-S5. | mm/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_MAP_50_s1 | Mean Annual Precipitation difference (Scenario 50-S1) | Change in mean annual precipitation for scenario 50-S1. | mm/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_MAP_21_s1 | Mean Annual Precipitation difference (Scenario 21-S1) | Change in mean annual precipitation for scenario 21-S1. | mm/year | https://doi.org/10.17026/PT/EOYPIN | None |

### Group 3: Difference/Delta Metrics (Modified Fluxes)
This group covers calculated differences (Mdif) in pollutant loads over time or between scenarios.

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Mdif_DIN_diffe_21_s1 | Delta Inorganic Nitrogen flux (Scenario 21-S1) | Difference in dissolved inorganic nitrogen flux for scenario 21-S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_diflchag_21_s5 | Delta Organic Phosphorus flux (Scenario 21-S5) | Difference in dissolved organic phosphorus flux due to land use change in scenario 21-S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |

### Group 4: Model Coefficients/Generic Variables
This group contains single-letter variable names which typically represent model parameters or coefficients in geospatial hydrological modeling.

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| E | Evapotranspiration Coefficient | Coefficient representing the rate of water loss to the atmosphere. | dimensionless | https://doi.org/10.17026/PT/EOYPIN | None |
| F | Model Parameter F | Generic hydrological flow or transport coefficient F. | dimensionless | https://doi.org/10.17026/PT/EOYPIN | None |
| D | Model Parameter D | Generic hydrological dispersion or decay coefficient D. | dimensionless | https://doi.org/10.17026/PT/EOYPIN | None |
| G | Model Parameter G | Generic hydrological conductance or gradient coefficient G. | dimensionless | https://doi.org/10.17026/PT/EOYPIN | None |
| H | Model Parameter H | Generic hydrological head or height coefficient H. | dimensionless | https://doi.org/10.17026/PT/EOYPIN | None |

### Thematic Group: Pollution & Nutrients

This group contains variables representing the "Model Difference" (`Mdif`) of various nutrient exports (Nitrogen and Phosphorus) across different scenarios, time horizons (21 vs 50 years), and simulation settings (s1 vs s5), categorized by specific pollution sources.

**Key for variable abbreviations used in Canonical Names:**
- **DIN**: Dissolved Inorganic Nitrogen
- **DON**: Dissolved Organic Nitrogen
- **DOP**: Dissolved Organic Phosphorus
- **DIP**: Dissolved Inorganic Phosphorus
- **MIP**: Mineral Inorganic Phosphorus
- **Scenario s1/s5**: Simulation variant identifiers
- **Time 21/50**: Projection horizon in years

| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Mdif_DIN_diffe_21_s5 | Model Diff: DIN Export (Effluent, 21yr, s5) | Difference in dissolved inorganic nitrogen export from effluent sources at 21 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_diffxna_21_s5 | Model Diff: DIN Export (Ext. Natural A, 21yr, s5) | Difference in dissolved inorganic nitrogen export from external natural sources A at 21 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_diffxag_21_s5 | Model Diff: DIN Export (Ext. Agric, 21yr, s5) | Difference in dissolved inorganic nitrogen export from external agricultural sources at 21 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_diffe_50_s5 | Model Diff: DIN Export (Effluent, 50yr, s5) | Difference in dissolved inorganic nitrogen export from effluent sources at 50 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_difma_21_s5 | Model Diff: DIN Export (Municipal Agric, 21yr, s5) | Difference in dissolved inorganic nitrogen export from municipal agricultural sources at 21 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_MIP_21_s5 | Model Diff: MIP Export (21yr, s5) | Difference in mineral inorganic phosphorus export at 21 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_difdpag_21_s5 | Model Diff: DIN Export (Diffuse Agric, 21yr, s5) | Difference in dissolved inorganic nitrogen export from diffuse agricultural sources at 21 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_difdpna_21_s5 | Model Diff: DIN Export (Diffuse Nat, 21yr, s5) | Difference in dissolved inorganic nitrogen export from diffuse natural sources at 21 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_diflchag_50_s5 | Model Diff: DOP Export (Leaching Agric, 50yr, s5) | Difference in dissolved organic phosphorus export from agricultural leaching at 50 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_MIP_50_s5 | Model Diff: MIP Export (50yr, s5) | Difference in mineral inorganic phosphorus export at 50 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_wthna_21_s5 | Model Diff: DIP Export (Weathering Nat, 21yr, s5) | Difference in dissolved inorganic phosphorus export from natural weathering at 21 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_diffxag_50_s5 | Model Diff: DIN Export (Ext. Agric, 50yr, s5) | Difference in dissolved inorganic nitrogen export from external agricultural sources at 50 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_diflchna_21_s5 | Model Diff: DOP Export (Leaching Nat, 21yr, s5) | Difference in dissolved organic phosphorus export from natural leaching at 21 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_wthag_21_s5 | Model Diff: DIP Export (Weathering Agric, 21yr, s5) | Difference in dissolved inorganic phosphorus export from agricultural weathering at 21 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_diffxna_50_s5 | Model Diff: DIN Export (Ext. Natural A, 50yr, s5) | Difference in dissolved inorganic nitrogen export from external natural sources A at 50 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_wthna_50_s5 | Model Diff: DIP Export (Weathering Nat, 50yr, s5) | Difference in dissolved inorganic phosphorus export from natural weathering at 50 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_diffe_50_s1 | Model Diff: DIN Export (Effluent, 50yr, s1) | Difference in dissolved inorganic nitrogen export from effluent sources at 50 years (s1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_diffxna_21_s1 | Model Diff: DIN Export (Ext. Natural A, 21yr, s1) | Difference in dissolved inorganic nitrogen export from external natural sources A at 21 years (s1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_difdpag_50_s5 | Model Diff: DIN Export (Diffuse Agric, 50yr, s5) | Difference in dissolved inorganic nitrogen export from diffuse agricultural sources at 50 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_diflchag_21_s1 | Model Diff: DOP Export (Leaching Agric, 21yr, s1) | Difference in dissolved organic phosphorus export from agricultural leaching at 21 years (s1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_difma_50_s5 | Model Diff: DIN Export (Municipal Agric, 50yr, s5) | Difference in dissolved inorganic nitrogen export from municipal agricultural sources at 50 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_diffe_21_s5 | Model Diff: DOP Export (Effluent, 21yr, s5) | Difference in dissolved organic phosphorus export from effluent sources at 21 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_difdpna_50_s5 | Model Diff: DIN Export (Diffuse Nat, 50yr, s5) | Difference in dissolved inorganic nitrogen export from diffuse natural sources at 50 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_wthag_50_s5 | Model Diff: DIP Export (Weathering Agric, 50yr, s5) | Difference in dissolved inorganic phosphorus export from agricultural weathering at 50 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_diffxag_21_s1 | Model Diff: DIN Export (Ext. Agric, 21yr, s1) | Difference in dissolved inorganic nitrogen export from external agricultural sources at 21 years (s1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_diflchag_50_s1 | Model Diff: DOP Export (Leaching Agric, 50yr, s1) | Difference in dissolved organic phosphorus export from agricultural leaching at 50 years (s1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_MIP_50_s1 | Model Diff: MIP Export (50yr, s1) | Difference in mineral inorganic phosphorus export at 50 years (s1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_difma_21_s5 | Model Diff: DOP Export (Municipal Agric, 21yr, s5) | Difference in dissolved organic phosphorus export from municipal agricultural sources at 21 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_wthna_21_s1 | Model Diff: DIP Export (Weathering Nat, 21yr, s1) | Difference in dissolved inorganic phosphorus export from natural weathering at 21 years (s1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_difdpna_21_s1 | Model Diff: DIN Export (Diffuse Nat, 21yr, s1) | Difference in dissolved inorganic nitrogen export from diffuse natural sources at 21 years (s1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_wthna_50_s1 | Model Diff: DIP Export (Weathering Nat, 50yr, s1) | Difference in dissolved inorganic phosphorus export from natural weathering at 50 years (s1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_difdpag_21_s1 | Model Diff: DIN Export (Diffuse Agric, 21yr, s1) | Difference in dissolved inorganic nitrogen export from diffuse agricultural sources at 21 years (s1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_diflchna_50_s5 | Model Diff: DOP Export (Leaching Nat, 50yr, s5) | Difference in dissolved organic phosphorus export from natural leaching at 50 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_MIP_21_s1 | Model Diff: MIP Export (21yr, s1) | Difference in mineral inorganic phosphorus export at 21 years (s1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_diffe_50_s5 | Model Diff: DOP Export (Effluent, 50yr, s5) | Difference in dissolved organic phosphorus export from effluent sources at 50 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_difma_21_s1 | Model Diff: DIN Export (Municipal Agric, 21yr, s1) | Difference in dissolved inorganic nitrogen export from municipal agricultural sources at 21 years (s1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_diflchag_21_s5 | Model Diff: DON Export (Leaching Agric, 21yr, s5) | Difference in dissolved organic nitrogen export from agricultural leaching at 21 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_difma_21_s5 | Model Diff: DIP Export (Municipal Agric, 21yr, s5) | Difference in dissolved inorganic phosphorus export from municipal agricultural sources at 21 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_diffxag_50_s1 | Model Diff: DIN Export (Ext. Agric, 50yr, s1) | Difference in dissolved inorganic nitrogen export from external agricultural sources at 50 years (s1). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_diffe_21_s5 | Model Diff: DIP Export (Effluent, 21yr, s5) | Difference in dissolved inorganic phosphorus export from effluent sources at 21 years (s5). | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |

### Data Curation Report: River Exports of Pollutants (Chunk 7/7)

The variables in this chunk represent "Model Differences" (`Mdif`) for various nitrogen and phosphorus species. Based on the naming convention:
- **Species**: `DIN` (Dissolved Inorganic Nitrogen), `DON` (Dissolved Organic Nitrogen), `DIP` (Dissolved Inorganic Phosphorus), `DOP` (Dissolved Organic Phosphorus).
- **Source/Sub-basin Codes**: `diffxna`, `diffe`, `diflchna`, `difdpag`, `difdpna`, `difma`, `diflchag`, `wthag`.
- **Scenario/Timeframes**: `21` (likely 2021 baseline or scenario) and `50` (likely 2050 projection).
- **Sensitivity/Run**: `s1`, `s5`.

All variables are classified under **Pollution & Nutrients**.

#### Pollution & Nutrients
| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Mdif_DIN_diffxna_50_s1 | Model Diff: Dissolved Inorganic Nitrogen (XNA, 2050, S1) | Difference in projected DIN export for sub-basin XNA under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_difdpag_50_s1 | Model Diff: Dissolved Inorganic Nitrogen (DPAG, 2050, S1) | Difference in projected DIN export for sub-basin DPAG under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_difdpna_50_s1 | Model Diff: Dissolved Inorganic Nitrogen (DPNA, 2050, S1) | Difference in projected DIN export for sub-basin DPNA under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIN_difma_50_s1 | Model Diff: Dissolved Inorganic Nitrogen (MA, 2050, S1) | Difference in projected DIN export for sub-basin MA under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_diffe_50_s5 | Model Diff: Dissolved Inorganic Phosphorus (E, 2050, S5) | Difference in projected DIP export for sub-basin E under scenario S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_diffe_50_s1 | Model Diff: Dissolved Inorganic Phosphorus (E, 2050, S1) | Difference in projected DIP export for sub-basin E under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_diffe_21_s1 | Model Diff: Dissolved Inorganic Phosphorus (E, 2021, S1) | Difference in projected DIP export for sub-basin E under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_difma_50_s5 | Model Diff: Dissolved Inorganic Phosphorus (MA, 2050, S5) | Difference in projected DIP export for sub-basin MA under scenario S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_difma_21_s1 | Model Diff: Dissolved Inorganic Phosphorus (MA, 2021, S1) | Difference in projected DIP export for sub-basin MA under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_difma_50_s1 | Model Diff: Dissolved Inorganic Phosphorus (MA, 2050, S1) | Difference in projected DIP export for sub-basin MA under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_wthag_50_s1 | Model Diff: Dissolved Inorganic Phosphorus (WTHAG, 2050, S1) | Difference in projected DIP export for sub-basin WTHAG under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DIP_wthag_21_s1 | Model Diff: Dissolved Inorganic Phosphorus (WTHAG, 2021, S1) | Difference in projected DIP export for sub-basin WTHAG under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_diflchna_21_s1 | Model Diff: Dissolved Organic Phosphorus (LCHNA, 2021, S1) | Difference in projected DOP export for sub-basin LCHNA under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_diflchna_50_s1 | Model Diff: Dissolved Organic Phosphorus (LCHNA, 2050, S1) | Difference in projected DOP export for sub-basin LCHNA under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_diffe_50_s1 | Model Diff: Dissolved Organic Phosphorus (E, 2050, S1) | Difference in projected DOP export for sub-basin E under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_diffe_21_s1 | Model Diff: Dissolved Organic Phosphorus (E, 2021, S1) | Difference in projected DOP export for sub-basin E under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_difma_50_s5 | Model Diff: Dissolved Organic Phosphorus (MA, 2050, S5) | Difference in projected DOP export for sub-basin MA under scenario S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_difma_50_s1 | Model Diff: Dissolved Organic Phosphorus (MA, 2050, S1) | Difference in projected DOP export for sub-basin MA under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DOP_difma_21_s1 | Model Diff: Dissolved Organic Phosphorus (MA, 2021, S1) | Difference in projected DOP export for sub-basin MA under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_diflchag_50_s5 | Model Diff: Dissolved Organic Nitrogen (LCHAG, 2050, S5) | Difference in projected DON export for sub-basin LCHAG under scenario S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_diflchag_21_s1 | Model Diff: Dissolved Organic Nitrogen (LCHAG, 2021, S1) | Difference in projected DON export for sub-basin LCHAG under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_diflchag_50_s1 | Model Diff: Dissolved Organic Nitrogen (LCHAG, 2050, S1) | Difference in projected DON export for sub-basin LCHAG under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_diflchna_21_s5 | Model Diff: Dissolved Organic Nitrogen (LCHNA, 2021, S5) | Difference in projected DON export for sub-basin LCHNA under scenario S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_diflchna_50_s5 | Model Diff: Dissolved Organic Nitrogen (LCHNA, 2050, S5) | Difference in projected DON export for sub-basin LCHNA under scenario S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_diflchna_21_s1 | Model Diff: Dissolved Organic Nitrogen (LCHNA, 2021, S1) | Difference in projected DON export for sub-basin LCHNA under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_diflchna_50_s1 | Model Diff: Dissolved Organic Nitrogen (LCHNA, 2050, S1) | Difference in projected DON export for sub-basin LCHNA under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_diffe_21_s5 | Model Diff: Dissolved Organic Nitrogen (E, 2021, S5) | Difference in projected DON export for sub-basin E under scenario S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_diffe_50_s5 | Model Diff: Dissolved Organic Nitrogen (E, 2050, S5) | Difference in projected DON export for sub-basin E under scenario S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_diffe_21_s1 | Model Diff: Dissolved Organic Nitrogen (E, 2021, S1) | Difference in projected DON export for sub-basin E under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_diffe_50_s1 | Model Diff: Dissolved Organic Nitrogen (E, 2050, S1) | Difference in projected DON export for sub-basin E under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_difma_21_s5 | Model Diff: Dissolved Organic Nitrogen (MA, 2021, S5) | Difference in projected DON export for sub-basin MA under scenario S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_difma_50_s5 | Model Diff: Dissolved Organic Nitrogen (MA, 2050, S5) | Difference in projected DON export for sub-basin MA under scenario S5. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_difma_21_s1 | Model Diff: Dissolved Organic Nitrogen (MA, 2021, S1) | Difference in projected DON export for sub-basin MA under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |
| Mdif_DON_difma_50_s1 | Model Diff: Dissolved Organic Nitrogen (MA, 2050, S1) | Difference in projected DON export for sub-basin MA under scenario S1. | kg/year | https://doi.org/10.17026/PT/EOYPIN | None |

(Synthesized in 865.0s)

=== Research Question Alignment & Scientific Validity Assessment (gemma4:31b) ===
### 1. Research Question Alignment

The research question focuses on the *future scenarios of river exports of multiple pollutants by sources and sub-basins worldwide*, with a specific geographic emphasis on the *Indian Ocean*. 

**Primary Outcomes (Dependent Variables)**
*   **Pollutant Export Fluxes (kg/year):** All variables representing the mass export of DIN (Dissolved Inorganic Nitrogen), DON (Dissolved Organic Nitrogen), DIP (Dissolved Inorganic Phosphorus), DOP (Dissolved Organic Phosphorus), DCL (Dissolved Chlorine), and TCS (Triclosan). These are the core metrics for "rising pollution."
*   **Pollution Intensity Metrics:** Point Source Metrics (kg/km²) used to normalize pollutant loads by land area.

**Key Predictors (Independent Variables)**
*   **Temporal Scenarios:** 2021 vs. 2050 (baseline vs. future).
*   **Policy/Development Scenarios:** Scenario 1 vs. Scenario 5 (representing different socio-economic or mitigation pathways).
*   **Pollution Sources:** Runoff (urban/rural), Treated Sewage, Untreated Sewage, and Point Sources.
*   **Spatial Hierarchy:** Sub-basin Identifier and Basin Identifier.

**Confounders / Covariates**
*   **Geography/Hydrology:** Basin identifiers (used to control for regional differences in river discharge or geomorphology).
*   **Source-Specific Weighting:** The distinction between "Rural" vs. "Urban" sewage exports.

**Out-of-Scope / Low-Relevance**
*   None detected in the provided sample; all variables relate directly to the flux, source, or spatial location of the pollutants.

---

### 2. Scientific Validity & Coverage Gaps

While the dataset provides a comprehensive look at *chemical loads*, it lacks the *environmental context* necessary to translate "river exports" into "oceanic impact" for the Indian Ocean. To be scientifically valid, the following are missing:

*   **Hydrological Flow Data:** Total annual river discharge ($\text{m}^3/\text{year}$) for each sub-basin. Without flow data, one cannot calculate *concentration* ($\text{mg/L}$), only *total load*. Pollution impact is often driven by concentration thresholds.
*   **Land Use/Land Cover (LULC) Proportions:** Data on urbanized area vs. agricultural area within sub-basins to validate the "sources" (e.g., verifying if a high "rural runoff" value aligns with actual agricultural land use).
*   **Oceanic Boundary Conditions:** For the Indian Ocean focus, the dataset needs the "River Mouth" coordinates or the specific coastal receiving zone to model the plume dispersion once the export leaves the river.
*   **Climate Variables:** Precipitation projections for 2050. Since runoff is a primary driver of nutrient export, the "Future Scenario" is incomplete without the accompanying precipitation change.

---

### 3. Unit Harmonization, Scale & Bias Risks

*   **Unit Consistency:** Most variables are in $\text{kg/year}$, which is appropriate for total loading. However, the "Point Source Metric" is in $\text{kg/km}^2$. Mixing mass-per-time with mass-per-area in a single GNN or regression model without normalization will lead to significant scale bias.
*   **Temporal Discretization:** The data uses "snapshot" years (2021, 2050). This creates a "jump" rather than a trend. The AI must be cautioned that there is no linear interpolation available between these two points.
*   **Scenario Bias:** Scenario 1 and Scenario 5 likely represent extremes (e.g., "Business as Usual" vs. "Strict Mitigation"). Using these as numeric predictors (1 and 5) is incorrect; they must be treated as categorical labels.
*   **Spatial Aggregation Error:** The dataset mixes "Sub-basin" and "Basin" identifiers. There is a risk of "double counting" pollutants if exports are summed at both levels simultaneously.

---

### 4. AI-Readiness & Study-Design Recommendations

To transform this schema into a scientifically valid, AI-ready dataset:

1.  **Feature Engineering for "Delta" Analysis:** Create new "Change" variables ($\Delta = \text{Export}_{2050} - \text{Export}_{2021}$) for each pollutant and scenario. AI models will more accurately predict "rising pollution" by training on the *difference* rather than the absolute values.
2.  **Normalization via Concentration:** Integrate an external dataset of river discharge (e.g., GRWL or GloSIS) to convert $\text{kg/year}$ to $\text{kg/m}^3$. This allows the model to differentiate between a river that is "polluted" (high concentration) and a river that is simply "large" (high total load but low concentration).
3.  **Categorical Encoding of Scenarios:** One-hot encode the Scenarios (S1, S5) and Sources (Runoff, Treated, Untreated) to ensure the GNN does not assume an ordinal relationship between scenario numbers.
4.  **Geographic Masking for the Indian Ocean:** Apply a spatial filter to the "Basin Identifier" to isolate only those rivers that drain into the Indian Ocean basin. This aligns the data specifically with the research question's geographic focus.
5.  **Cross-Pollutant Correlation Matrix:** Before training, perform a Pearson correlation analysis between DIN, DIP, and DON. Given the high overlap in sewage sources, these variables will likely be collinear; dimensionality reduction (e.g., PCA) may be required to prevent model overfitting.
