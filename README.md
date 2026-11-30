# Storm-resilience GNN surrogate: a PoC case study

**Can a graph neural network replace most AC optimal power flow (AC-OPF) runs in a storm Monte Carlo study,
without losing the accuracy that operators need? A proof-of-concept, its evaluation design, and what the
results say about feasibility.**

This repository is a **case study**. It documents the problem, the PoC design, the evaluation and the decision.
The benchmark data, the saved test predictions and the evaluation scripts are public on Zenodo
([10.5281/zenodo.24671890](https://doi.org/10.5281/zenodo.24671890), CC BY 4.0) and can be downloaded with
`scripts/fetch_zenodo.py`. Training code, trained models and utility data are **not** part of this repository or the
Zenodo package.

> Research context: M.Sc. research and project-assistant work at National United University (Taiwan) with
> Prof. Yu-Chi Wu. The manuscript (*MDPI Mathematics*, mathematics-4719328) is **under revision**; the numbers below
> come from the revised manuscript and may change.

## 1. Problem

Before a typhoon, a grid operator wants to know how much load could be lost under many possible damage patterns.
The standard method samples thousands of storm scenarios, removes the failed lines (often several at once: a
high-order N-k contingency), and solves an AC-OPF for each scenario to find the energy not served (ENS).
Each AC-OPF is a non-convex optimisation, so a full study takes hours to days: too slow for a decision window of a
few hours.

## 2. PoC hypothesis and success criteria

*Hypothesis:* a surrogate model trained on a fraction of the OPF results can predict ENS for the remaining scenarios
accurately enough to replace them, and a model that sees the grid topology (a GNN) generalises better to
**unseen outage combinations** than a flat model.

Success criteria fixed before the final runs:

| Criterion | Why it matters to the user of the study |
|---|---|
| Accuracy on **unseen topologies** (test outage sets never seen in training) | Storms produce new damage patterns; random splits would overstate accuracy |
| Error on the **10% most severe scenarios** and bias | Under-predicting the worst cases is the costly failure |
| Survivability curve and expected ENS of the full study | These are the numbers an operator actually reads |
| End-to-end time including OPF labels and training | A fast model that needs slow labels may not save time |

## 3. Approach

```mermaid
flowchart LR
    S[Storm scenarios<br/>12,000 per system<br/>N-k line outages] --> O[AC-OPF<br/>PowerModels.jl + Ipopt<br/>on a training share]
    O --> T[Train surrogates<br/>FCNN, XGBoost,<br/>GCN, GraphSAGE, GAT, GAT-mask]
    S --> P[Predict ENS<br/>for the remaining scenarios]
    T --> P
    O --> H[Hybrid estimate<br/>OPF labels + predictions]
    P --> H
    H --> E[Evaluation<br/>unseen topologies, tail error,<br/>survivability, time and cost]
```

- **Systems:** IEEE 14-bus and IEEE 300-bus, 12,000 storm scenarios each, with outage probabilities and
  solver statuses recorded for every label.
- **Models:** two flat baselines (FCNN, XGBoost) and four graph models (GCN, GraphSAGE, GAT, and GAT-mask, a GAT
  variant that removes out-of-service branches from the attention graph).
- **Split:** by outage topology, so test scenarios contain line-outage combinations not seen in training.
- **Uncertainty:** three seeds on 14-bus; cluster-bootstrap confidence intervals over test topologies.

## 4. Results (revised manuscript)

| System | Finding |
|---|---|
| IEEE 300-bus | GAT-mask is the most accurate model: R² = 0.927, MAE 80.5 MW, **36% lower MAE than the FCNN** and 9% lower than GraphSAGE. Flat models reach R² 0.84 (FCNN) and 0.78 (XGBoost). |
| IEEE 14-bus | Graph models reach R² ≈ 0.98 (GAT-mask 0.984 ± 0.002 over three seeds) against 0.84 for the FCNN. |
| Severe scenarios | All surrogates under-predict the worst 10% of scenarios, but the graph models much less than the flat models. |
| Design check | Removing outaged branches from the attention graph (GAT-mask) beats plain GAT on both systems: letting attention "down-weight" a failed line is not enough. |

The full tables (RMSE, confidence intervals, survivability, hybrid estimates, timing) are reproduced by the
evaluation scripts in the Zenodo package.

## 5. Feasibility decision

- **Topology matters:** on unseen outage combinations, every graph model beats both flat models on both systems,
  so a GNN is the right model family for this task.
- **Screening, not full replacement:** tail scenarios are still under-predicted, so the recommended workflow is
  hybrid: the surrogate estimates all scenarios and AC-OPF stays the reference for the training share and the most
  severe cases. The hybrid estimates and their timing are reported in the manuscript and reproduced from the
  Zenodo package.
- **Model details matter as much as the model family:** the gain of GAT-mask over GAT came from how failed lines
  enter the graph, not from a larger model. Checking that the model actually receives the outage signal is part
  of the evaluation, not an afterthought.

## 6. What carries over to other PoCs

The same structure applies to an LLM or analytics PoC in operations: a split that mirrors the real use
(unseen topologies here, unseen incidents or questions elsewhere), success criteria tied to the decision
the user makes, tail and bias checks rather than only averages, end-to-end cost, and a written go / no-go.
See [`ecommerce-ops-kpi-agent`](https://github.com/raniutamifr/ecommerce-ops-kpi-agent) and
[`cs-policy-rag-assistant`](https://github.com/raniutamifr/cs-policy-rag-assistant) for the same evaluation habit applied to LLM agents.

## Reproduce the published numbers

```bash
python3 scripts/fetch_zenodo.py
```

The script downloads the package (19.2 MB), checks its MD5 and extracts it to `data/zenodo/`; follow the README
inside the package to run the evaluation scripts.

## Cite

Data: R. Utami and Y.-C. Wu, benchmark data and predictions, Zenodo, 2026, doi:10.5281/zenodo.24671890
(see `CITATION.cff`). Scripts in this repository: MIT License.

## Author

Rani Utami - [LinkedIn](https://linkedin.com/in/raniutamifr) - ORCID [0009-0009-8971-4395](https://orcid.org/0009-0009-8971-4395)
