### 1. Harvesting & Join Validation
*   **Harvesting Summary:** 7 datasets were successfully harvested; 5 datasets failed (all from `harvard_dataverse` due to "Dataverse API HTTP 403").
*   **Join Execution:** One join succeeded between `world-health-indicators-dataset` (left) and `human-development-index-dataset` (right).
    *   **Join Key:** `country <-> Country`
    *   **Cardinality:** N:1
    *   **Overlap:** 173 overlapping keys (88.72% overlap).
*   **Refused Joins:** 20 unsafe joins were refused.
*   **SPARQL Integration:** Executed via `local_rdflib` with approximately 6,203 triples, resulting in 100 rows.

### 2. Empirical Results
Analysis performed on 4,325 rows across 891 columns.

**Regional Comparison (Year $\ge$ 2000)**
| Region | Sample Size (n) | Avg Life Expectancy (`life_expect`) | Avg Health Expenditure (`health_exp`) |
| :--- | :--- | :--- | :--- |
| United States | 23 | 77.91 | 15.7 |
| Europe (18) | 414 | 80.23 | 9.17 |

**Top Correlations with Life Expectancy**
| Variable | Pearson $r$ | $R^2$ | $n$ |
| :--- | :--- | :--- | :--- |
| Life Expectancy at Birth (2001) | 0.9454 | 0.894 | 4058 |
| Infant Mortality | -0.9139 | 0.835 | 4034 |
| Under-5 Mortality | -0.9046 | 0.818 | 4034 |
| Neonatal Mortality | -0.8835 | 0.781 | 4034 |

### 3. Hypothesis Assessment
The empirical evidence **supports** the research premise. The data shows that Europe (18) maintains a higher average life expectancy (80.23) compared to the United States (77.91), despite the United States having significantly higher average healthcare expenditure (15.7 vs. 9.17).

### 4. Remaining Data Gaps & Methodological Caveats
*   **Missing Variables:** No specific "income inequality" metrics (e.g., Gini coefficient) were included in the empirical summary, despite being part of the research package.
*   **Temporal/Unit Caveats:** The `year` range analyzed is 1999–2023, which does not fully cover the 2000–2026 window specified in the research question.
*   **Methodological Limits:** Results are based on Pearson correlations and regional averages; these indicate strong associations (particularly with infant/neonatal mortality) but do not establish causal mechanisms.
