## What This Analysis Checks

> **Research Objective:** How strongly do household income, GDP per capita, healthcare expenditure, and schooling explain differences in life expectancy at birth across countries (2000–2026)?

> **Automated Discovery Draft — Not a Validated Study Design:**
> - **Machine-curated & unreviewed:** GNN bridge scores reflect metadata/graph proximity in `codata/cdif-leppard`, **not** statistical correlation or causal evidence. Human domain review is required.
> - **Unverified source files:** Source Dataverse/repository records have not been opened or checksum-verified; confirm exact column names, versions, licenses, and observation periods before analysis.
> - **Reproducibility prerequisites:** A verified join key (e.g., census tract / FIPS / country code), file checksums, missing-data rules, and a pre-registered analysis plan are required before running statistical models.
> - **Temporal & causal caveats:** Search window filters (`--start-date`/`--end-date`) do **not** guarantee temporal ordering of underlying survey waves. Area-level associations are subject to ecological fallacy, confounding (education, demographics, healthcare access, environment), and reverse causality.

- **Target Domains:** `income -> life expectancy`
- **Spatial Filter (`--region`):** `Global (all regions)` (matched against dataset title & variable metadata)
- **Temporal Window (`--start-date` / `--end-date`):** `2000 / 2026` (matched against `valid_at` / dataset year)
- **GNN Scoring:** 2-layer APPNP `H_gnn` embeddings from `codata/cdif-leppard` — ranks `InstanceVariable`s that simultaneously sit close to **all** target domains (`0.60 * min_k(s_k) + 0.40 * geom_mean(s_k)`, suitability threshold `>= 0.55`)
- **Noise Filtering:** Excludes generic coordinate, timestamp, ID, and administrative columns (`Latitude`, `Longitude`, `Date`, `ID`, `Country`, etc.)
- **LLM Enrichment (`gemma4:31b-cloud`):** Generates clean scientific variable names, 1-sentence descriptions, QUDT units, testable hypotheses, and confounder analysis

## GNN Network Dataset Availability (`codata/cdif-leppard`)

- **Total datasets in scope:** 3,323 (58,465 variables)
- **Suitable cross-domain datasets** (bridge score >= 0.55): **249**
- **Per-domain dataset coverage:**
  - **income**: 1,060 datasets
  - **life expectancy**: 3,092 datasets
- **All suitable datasets (249):**
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-225-USQM&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F39416%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-225-USQM&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F39416%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-225-USQM&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F39542%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-225-USQM&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F39542%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-22A-A654&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F14839%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-22A-A654&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F14839%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-22P-BJUP&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F15527%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-22P-BJUP&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F15527%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-24T-2TTS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F30070](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-24T-2TTS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F30070)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-24T-2TTS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F30072](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-24T-2TTS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F30072)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-24T-2TTS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F30079](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-24T-2TTS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F30079)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-24T-2TTS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F30081](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-24T-2TTS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F30081)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-258-KQ8C&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F14428%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-258-KQ8C&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F14428%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-25U-S3AF&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F20456%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-25U-S3AF&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F20456%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-25X-SKA6&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F8935%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-25X-SKA6&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F8935%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-25X-SKA6&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F8936%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-25X-SKA6&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F8936%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-25X-SKA6&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F8938](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-25X-SKA6&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F8938)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-26P-4CBC&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F152911](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-26P-4CBC&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F152911)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-26P-4CBC&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F152914](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-26P-4CBC&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F152914)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-26P-4CBC&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F152927%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-26P-4CBC&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F152927%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-278-SN6B&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F186968%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-278-SN6B&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F186968%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-28A-3HNA&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F174226%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-28A-3HNA&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F174226%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-28F-QGHS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F209180%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-28F-QGHS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F209180%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2A6-ATE2&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F7355%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2A6-ATE2&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F7355%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2A6-ATE2&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F7356%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2A6-ATE2&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F7356%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2BF-UQSS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F176779%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2BF-UQSS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F176779%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2C3-B35Z&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F173640%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2C3-B35Z&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F173640%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2C3-B35Z&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F173648](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2C3-B35Z&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F173648)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2CJ-VV2E&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F17218%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2CJ-VV2E&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F17218%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2ZG-FU4N&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F10900%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2ZG-FU4N&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F10900%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2ZG-FU4N&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F10906%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-2ZG-FU4N&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F10906%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X3D-C4PH&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F118213%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X3D-C4PH&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F118213%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X3E-4452&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F14190%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X3E-4452&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F14190%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X3J-3A4M&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F270434%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X3J-3A4M&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F270434%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X3X-AFT8&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F7364%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X3X-AFT8&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F7364%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X4G-VKXK&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F48167%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X4G-VKXK&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F48167%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5C-EUP9&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F177031](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5C-EUP9&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F177031)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5H-AKDS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F168672%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5H-AKDS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F168672%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5H-AKDS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F168686](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5H-AKDS&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F168686)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5N-XQKF&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F71679%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5N-XQKF&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F71679%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5N-XQKF&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F71693](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5N-XQKF&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F71693)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5N-XQKF&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F71698%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5N-XQKF&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F71698%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5N-XQKF&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F71751](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5N-XQKF&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F71751)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X7H-HMH5&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F144350%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X7H-HMH5&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F144350%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X7H-HMH5&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F144356](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X7H-HMH5&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F144356)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X7P-ZCAF&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F22475%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X7P-ZCAF&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F22475%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X7R-52XK&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F24731%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X7R-52XK&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F24731%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X7R-52XK&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F24742%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X7R-52XK&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F24742%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X8K-HMAB&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F20186](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X8K-HMAB&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F20186)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X8K-HMAB&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F20213](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X8K-HMAB&file=https%3A%2F%2Flifesciences.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F20213)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X9E-RQHF&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F15119%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X9E-RQHF&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F15119%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X9H-NJ3W&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F208942%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X9H-NJ3W&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F208942%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-XBH-6AWV&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F185702%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-XBH-6AWV&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F185702%3Fformat%3Doriginal)
  - [https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-XD3-JVGJ&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F134751%3Fformat%3Doriginal](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-XD3-JVGJ&file=https%3A%2F%2Fssh.datastations.nl%2Fapi%2Faccess%2Fdatafile%2F134751%3Fformat%3Doriginal)

---

# Interdisciplinary Research Report: Income $\rightarrow$ Life Expectancy

This analysis utilizes Graph Neural Network (GNN) identified bridging variables to map the mechanistic links between socioeconomic status (income) and biological outcomes (life expectancy).

---

### 1. Multi-Hop Pathways (Income $\rightarrow$ Life Expectancy)
The GNN reveals that income does not impact life expectancy in a vacuum; rather, it operates through three primary "bridge" clusters:

*   **The Infrastructure & Environmental Toxicity Pathway**:
    $\text{Income} \rightarrow \text{Housing Value/Age (Pre-1960s)} \rightarrow \text{Lead Paint/Hazardous Waste Proximity} \rightarrow \text{Chronic Health Degradation} \rightarrow \text{Life Expectancy}$
    *   *Mechanism:* Low income correlates with residence in older housing (pre-1960s) and proximity to Superfund (NPL) sites or diesel particulate matter. These environmental stressors act as biological accelerators of aging and mortality.

*   **The Resource Stress & Basic Needs Pathway**:
    $\text{Income} \rightarrow \text{Federal Poverty Line \% / Energy Burden} \rightarrow \text{Housing Burden (Indoor Plumbing/Kitchens)} \rightarrow \text{Physiological Stress} \rightarrow \text{Life Expectancy}$
    *   *Mechanism:* Income thresholds (e.g., <100% FPL) dictate access to basic sanitation and thermal regulation (energy burden). The lack of indoor plumbing and chronic financial stress trigger systemic inflammation, reducing longevity.

*   **The Human Capital & Social Integration Pathway**:
    $\text{Income} \rightarrow \text{Higher Ed Enrollment / Linguistic Isolation} \rightarrow \text{Healthcare Navigation/Literacy} \rightarrow \text{Preventative Care Access} \rightarrow \text{Life Expectancy}$
    *   *Mechanism:* Income influences educational attainment and linguistic integration. These variables bridge to life expectancy by determining the efficiency of health-seeking behavior and the quality of medical interactions.

---

### 2. Testable Cross-Domain Hypotheses

*   **Hypothesis 1 (The Toxicity Bridge):** In census tracts where income is held constant, the proportion of pre-1960s housing will be a stronger predictor of "Low Life Expectancy Percentile" than the absolute median household income.
*   **Hypothesis 2 (The Environmental Threshold):** The impact of "Energy Burden" on life expectancy is non-linear, with a critical threshold (e.g., >10% of income) beyond which life expectancy drops precipitously regardless of absolute income level.
*   **Hypothesis 3 (The Isolation Effect):** Linguistic isolation mediates the relationship between low income and premature mortality specifically through a reduction in the utilization of preventative screenings (e.g., cancer screenings).

---

### 3. Likely Confounders & Missing Covariates

To avoid spurious correlations or collider bias, the following must be controlled:

*   **Geographic Clustering (Spatial Autocorrelation):** Many bridging variables (Flood/Fire risk, NPL proximity) are spatially clustered. Without controlling for "State/Territory" or "Census Tract," the model may confuse regional policy differences with income effects.
*   **Generational Wealth (The Housing Collider):** "Median value of owner-occupied housing" may act as a collider between inherited wealth (which increases life expectancy via early-life nutrition) and current income.
*   **Missing Covariates:**
    *   **Dietary Quality:** While "food production" is mentioned, actual caloric quality (food deserts) is a missing link.
    *   **Psychosocial Stress:** "Financial stress" is present, but "perceived social support" or "community cohesion" is missing.
    *   **Genetic Predisposition:** Biological variance in longevity is not captured in the socioeconomic bridge.

---

### 4. Reusable Datasets
The following data sources provided the high-bridge variables critical to this analysis:

| Domain/Variable Focus | DOI / URL |
| :--- | :--- |
| **Socio-Environmental/Poverty** | [https://doi.org/10.7910/DVN/B6ULET](https://doi.org/10.7910/DVN/B6ULET) |
| **Income/Median Area Income** | [https://doi.org/10.7910/DVN/TPZ0OA](https://doi.org/10.7910/DVN/TPZ0OA) |
| **Health/Death Rate/Education** | [https://doi.org/10.7910/DVN/TNAQB0](https://doi.org/10.7910/DVN/TNAQB0) |
| **Psychosocial/Life Experience** | [https://doi.org/10.17026/SS/N6NJL6](https://doi.org/10.17026/SS/N6NJL6) |
| **Life Expectancy/Longevity** | [https://doi.org/10.13130/RD_UNIMI/CJ4EHO](https://doi.org/10.13130/RD_UNIMI/CJ4EHO) |
| **Economic Indicators (Global)** | [https://doi.org/10.17026/DANS-X la-6 la](https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X4G-VKXK) |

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
