# AgriShield AI — Intelligent Agricultural Network & IoT Intrusion Detection

**ENSA Tétouan · Big Data & Artificial Intelligence · 2026–2027**

An academic engineering project combining a secure smart-agriculture network designed in **Cisco Packet Tracer** with a reproducible **machine learning and deep learning** pipeline for IoT intrusion detection. The AI component uses CICIoT2023 rather than traffic captured from the simulated network.

> **Final scope:** network simulation and offline intrusion-detection experiments are complete. Advanced boosting experiments and application deployment are outside the delivery scope. No real-time IDS or live integration with Packet Tracer is claimed.

## 1. Project overview

Smart-agriculture systems rely on interconnected sensors, irrigation devices and supervision services. This project addresses two complementary challenges:

- Design and validate a segmented, secure agricultural network that supports IoT monitoring and irrigation automation.
- Detect malicious IoT communications and classify attacks using data-driven models, while assessing class imbalance, data leakage, inference efficiency and the reliability of the final results.

### Project architecture

```mermaid
flowchart TB
    subgraph NET[Part I - Network simulation]
        A[Zone A - Tomatoes] --> S[Core switch]
        B[Zone B - Potatoes] --> S
        C[Zone C - Strawberries] --> S
        S <-->|802.1Q trunk| R[Router-on-a-stick]
        S --> I[IoT supervision server]
        S --> P[Administration PC]
    end
    subgraph AI[Part II - Offline AI pipeline]
        D[CICIoT2023 CSV files] --> E[Cleaning and Parquet conversion]
        E --> F[EDA and leakage-aware preparation]
        F --> G[ML and DL experiments]
        G --> H[Validation and candidate comparison]
        H --> O[Threshold study and frozen selection]
        O --> T[Held-out Test evaluation]
        T --> X[Metrics and feature importance]
    end
    NET -.->|Shared application context only| AI
```

The two components address the same agricultural IoT security problem but operate independently. The simulation is not the source of the training or test traffic.

## 2. Network infrastructure

The simulated infrastructure comprises a Cisco 2911 router, a Cisco 2960-24TT switch, three access points, an IoT supervision server, an administration PC and nine IoT devices distributed across three cultivation zones.

| VLAN | Purpose | IPv4 subnet | Gateway |
| --- | --- | --- | --- |
| 10 | Zone A — Tomatoes | `192.168.10.0/24` | `192.168.10.1` |
| 20 | Zone B — Potatoes | `192.168.20.0/24` | `192.168.20.1` |
| 30 | Zone C — Strawberries | `192.168.30.0/24` | `192.168.30.1` |
| 40 | IoT supervision | `192.168.40.0/24` | `192.168.40.1` |
| 50 | Administration | `192.168.50.0/24` | `192.168.50.1` |

Implemented mechanisms include IEEE 802.1Q trunking, inter-VLAN routing, DHCP, Wi-Fi connectivity, IoT registration, centralized supervision, irrigation rules, extended ACLs, SSH administration, unused-port shutdown and port security. Connectivity, access restrictions and IoT functionality are documented in the network chapter of the report.

## 3. Dataset and experimental protocol

**Dataset:** CICIoT2023, Canadian Institute for Cybersecurity, University of New Brunswick.

**Reference:** *CICIoT2023: A Real-Time Dataset and Benchmark for Large-Scale Attacks in IoT Environment*, Sensors (2023), [DOI: 10.3390/s23135941](https://doi.org/10.3390/s23135941).

| Dataset characteristic | Value |
| --- | ---: |
| Original CSV files | 63 |
| Raw observations | 45,019,243 |
| Clean master observations | 45,018,241 |
| Final canonical observations | 44,848,575 |
| Original numerical features | 39 |
| Attack types | 33 |
| Attack families | 7 |

### Canonical data split

| Split | Observations | Purpose |
| --- | ---: | --- |
| Train | 31,504,304 | Fit preprocessing and train models |
| Validation | 6,642,520 | Compare models and optimize the decision threshold |
| Test | 6,701,751 | Final evaluation after model selection |
| **Total** | **44,848,575** | |

The canonical split excludes exact cross-partition feature-representation overlaps according to the implemented preparation protocol. Train-derived transformations, capped training populations and class weighting are used to support memory-efficient experiments. Validation and Test retain their established distributions without evaluation resampling.

Three independent classification tasks are implemented:

| Task | Classes | Objective |
| --- | ---: | --- |
| Binary | 2 | Benign vs. Attack |
| Family | 8 | Benign and seven attack families |
| Fine-grained | 34 | Benign and 33 attack types |

## 4. Machine learning and deep learning

The experimental study includes **53 distinct predictive models**, plus three selected Dummy references:

| Approach | Experiments and techniques |
| --- | --- |
| Baselines | Dummy classifiers |
| Classical ML | Logistic Regression, Decision Tree, Random Forest — 35 distinct predictive models |
| Deep Learning | Tabular MLP and ResNet — 18 distinct models, 379 training epochs |
| Feature study | Six feature sets, including FS38 without the potential `Number` shortcut |
| Preprocessing | RAW32, OHE32, STD32 and LOG_STD32 |
| Training strategies | FULL_CAP and DEDUP_CAP comparisons; uniform and inverse-frequency-based weighting |
| Loss functions | Cross Entropy and Focal Loss (`gamma = 2`) |
| Computational analysis | Nine candidates, 60 CPU/GPU benchmark configurations, 1,200 latency measurements |
| Model optimization | Binary Random Forest threshold search on Validation, without retraining |
| Explainability | Random Forest mean decrease in impurity (MDI) |

Macro F1 is the primary selection metric because the dataset is highly imbalanced. Accuracy, class-level precision/recall/F1, false positive and false negative rates complement it. ROC-AUC and Average Precision were evaluated for the three binary candidates on Validation.

## 5. Results

### Final evaluation on held-out Test

All three final models were frozen before loading Test observations. They use Random Forest, FS38, RAW32, uniform weighting and the native prediction rule. The Binary and Family models use DEDUP_CAP; the Fine-grained model uses FULL_CAP.

| Task | Accuracy | Macro F1 (Validation) | Macro F1 (Test) | FPR (Test) | FNR (Test) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Binary | 98.5046% | 87.6125% | **87.5246%** | **0.1100%** | 1.5287% |
| Family | 80.0677% | 69.8173% | **69.9266%** | 17.3270% | 0.3496% |
| Fine-grained | 76.7690% | 59.5646% | **59.4244%** | 25.0469% | 0.2785% |

Each model was evaluated on all **6,701,751** Test observations: 20,105,253 model-observation predictions across the three independent tasks. The absolute Validation–Test Macro F1 differences remain below 0.15 percentage points.

![Validation versus Test Macro F1](reports/figures/132_final_validation_test_comparison.png)

For multi-class models, FPR and FNR collapse malicious classes into Attack; they are not measures of exact attack-type recognition. These tasks were evaluated independently, not as an end-to-end cascade.

### Binary decision threshold experiment

| Configuration | Macro F1 | FPR | FNR |
| --- | ---: | ---: | ---: |
| Native Random Forest prediction | 87.6125% | **0.0985%** | 1.5293% |
| Optimized threshold (`0.0729887662`) | **91.8194%** | 11.4944% | **0.5365%** |

The threshold search evaluated 305,898 admissible thresholds on Validation. Although the optimized rule improved Macro F1 by 4.2069 percentage points, its false-positive rate exceeded the illustrative 1% design budget. The native rule was therefore retained before Test evaluation. This budget is a project design choice, not a certified production requirement.

### Interpretability and limitations

![Final feature importance](reports/figures/136_final_feature_importance.png)

MDI feature importance provides a global view of how the fitted trees use input features; it is not a causal or per-prediction explanation. Rare attack classes remain a significant challenge: the detailed model's Test recall is 5.19% for SQL Injection, 0.19% for XSS and 0% for Uploading Attack. A wrong attack subtype does not necessarily imply a missed binary intrusion.

## 6. Repository structure

The Python paths below follow the notebooks and their persisted artifacts. The exact location and filename of the Packet Tracer file and the report may vary in the submitted repository.

```text
Reseau-agricole-intelligent/
├── data/
│   ├── raw/                         # Original CICIoT2023 CSV files (external data)
│   └── preprocess/
│       ├── master_parquet/          # Clean master data
│       ├── eda/                     # EDA datasets
│       └── prepared/
│           ├── sampling/            # Training population artifacts
│           └── model_data/          # Canonical model-ready data
├── notebook/
│   ├── 00_environment_check.ipynb
│   ├── 01_data_ingestion.ipynb
│   ├── 02_eda.ipynb
│   ├── 03_data_preparation.ipynb
│   ├── 04_machine_learning.ipynb
│   ├── 05_deep_learning.ipynb
│   ├── 06_model_optimization.ipynb
│   └── 07_final_evaluation.ipynb
├── src/
│   └── model_data.py                # Shared batch-loading and preprocessing engine
├── models/
│   ├── preprocessors/
│   ├── machine_learning/
│   └── deep_learning/
├── reports/
│   ├── figures/
│   ├── dl_experiments/
│   └── ...                          # CSV results, registries and JSON manifests
└── README.md
```

Include the final `.pkt` file and compiled PDF report in the submission. Keep the notebook filenames above, particularly `05_deep_learning.ipynb`, because later recovery cells reference it by name and verify initialization-source fingerprints.

## 7. Getting started

### Prerequisites

- Cisco Packet Tracer for the network simulation.
- Python 3.11 (experiments recorded with Python 3.11.9).
- Jupyter Notebook or VS Code with the Jupyter extension.
- Sufficient free disk space for the original dataset, derived Parquet files, models and reports.
- CPU execution for final Random Forest evaluation; the historical Deep Learning notebooks were tested with PyTorch 2.5.1, CUDA 12.1 and an NVIDIA RTX 4060 Laptop GPU (8 GiB VRAM).

From the project root, create a Python environment if one is not already available:

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate on Linux/macOS:

```bash
source .venv/bin/activate
```

Install the dependencies. Prefer the original environment's pinned dependency versions when restoring serialized models; this list is a bootstrap, not a tested lockfile.

```bash
python -m pip install numpy pandas pyarrow scikit-learn joblib matplotlib seaborn tqdm psutil threadpoolctl jupyter ipykernel
python -m ipykernel install --user --name DS --display-name DS
```

For the original CUDA Deep Learning setup (on compatible NVIDIA hardware):

```bash
python -m pip install torch==2.5.1 --index-url https://download.pytorch.org/whl/cu121
```

Obtain CICIoT2023 from its official distributor using the dataset reference above and place the 63 source CSV files in `data/raw/`. Respect the dataset's applicable terms. The large raw dataset is not assumed to be included in Git.

### Review the completed experiments

If the final manifests, reports and model files are already present, start by opening the executed notebooks and reading the saved results. **Do not run all notebooks again or overwrite validated manifests.** The final evaluation intentionally prevents a repeat run when its completion manifest exists.

From the project root, the final summary can be displayed without retraining or performing new Test predictions:

```bash
python -c "import pandas as pd; print(pd.read_csv('reports/50_final_test_results.csv').to_string(index=False))"
```

To reproduce the workflow from scratch, use a separate working copy with the raw dataset and the original dependency versions. Execute notebooks `00` through `07` in order and preserve the artifact paths and file bytes. Recovery cells expect the preceding manifests, code and persisted models. Git line-ending conversions or edits to hashed files can invalidate SHA-256 checks; restore the original verified bytes rather than bypassing integrity checks.

### Network demonstration

Open the submitted `.pkt` file in Cisco Packet Tracer. Demonstrate the VLAN segmentation, addressing, server registration, sensor/irrigation supervision and representative permitted/blocked communications. For the AI demonstration, open the executed final evaluation notebook and show the frozen model selection, held-out Test metrics, confusion matrices and feature-importance plots. No web application is required.

## 8. Reproducibility and final artifacts

| Artifact | Purpose |
| --- | --- |
| `reports/28_data_preparation_manifest.json` | Canonical dataset and preparation protocol |
| `reports/38_machine_learning_manifest.json` | Validated classical ML experiments |
| `reports/48_deep_learning_manifest.json` | Neural experiments, checkpoints and integrity audit |
| `reports/49_model_optimization_manifest.json` | Threshold study and retained configuration references |
| `reports/50_final_model_selection.json` | Frozen selection and model SHA-256 references |
| `reports/50_final_test_results.csv` | Final global Test metrics |
| `reports/50_final_test_per_class.csv` | Per-class Test metrics |
| `reports/50_final_test_confusion_matrices.csv` | Confusion matrices |
| `reports/50_final_feature_importance.csv` | MDI feature importance |
| `reports/50_final_minority_performance.csv` | Minority-class evaluation |
| `reports/50_final_evaluation_manifest.json` | Final experimental status and integrity checks |

Keep the artifacts needed for execution with the submission or provide an accessible transfer location. Large model/data files may require Git LFS or external storage; do not commit private credentials or raw data that cannot be redistributed. Serialized Joblib files should only be loaded from trusted sources and with compatible library versions.

## 9. Scientific limitations and future work

- CICIoT2023 is the sole experimental dataset; agricultural network traffic has not been collected or independently validated.
- Exact-overlap filtering does not ensure capture-level independence, and contradictory labels may remain for identical representations.
- A single random seed and capped training populations were used; the study is not an exhaustive hyperparameter search.
- Validation was used repeatedly for development and selection; the final Test partition was reserved until the model configurations were fixed.
- The detailed classifier struggles with rare attack categories; high binary accuracy alone does not establish operational readiness.
- Inference benchmarks exclude packet capture and feature extraction, and their results depend on the tested hardware.
- Advanced ML, real-time integration, application deployment and production validation are future work, not completed deliverables.

## 10. Authors and academic context

| Team | Institution |
| --- | --- |
| Adnane QASSIRI | ENSA Tétouan |
| Said JADLI | ENSA Tétouan |
| Yasser NADI | ENSA Tétouan |

**Supervisor:** Pr. Ikhlass BOUKROUH  
**Module:** Réseaux et protocoles de communication  
**Program:** Big Data and Artificial Intelligence  
**Academic year:** 2026–2027

Developed as an academic proof of concept for network simulation and IoT intrusion-detection research. Dataset and third-party software remain subject to their respective terms. No open-source license is asserted unless one is explicitly added to the repository.
