# AgriShield AI — Data Preparation

## Dataset

- Dataset: CICIoT2023
- Master records: 45,018,241
- Modeling records: 44,848,575
- Evaluation exclusions: 169,666
- Original features: 39
- Stored columns: 48
- Parquet files: 189

## Approved Partitions

| Partition | Records |
|---|---:|
| Train | 31,504,304 |
| Validation | 6,642,520 |
| Test | 6,701,751 |

## Classification Tasks

- Binary: 2 classes
- Family: 8 classes
- Fine-grained: 34 classes

## Feature Configurations

- FS39
- FS36
- FS38
- FS35
- FS35-R
- FS34

## Preprocessing Pipelines

- RAW32
- OHE32
- STD32
- LOG_STD32

## Training Strategies

- FULL
- DEDUP
- FULL_CAP
- DEDUP_CAP

## Weighting Strategies

- UNIFORM
- BALANCED
- SQRT_BALANCED

## Reusable Components

- src/model_data.py
- models/preprocessors/target_encoders.json
- models/preprocessors/feature_sets.json
- models/preprocessors/feature_preprocessors.joblib
- models/preprocessors/class_weights.json

## Usage

Run the following example from the project root.

```python
from pathlib import Path
from src.model_data import ModelDataEngine

project_root = Path.cwd()

engine = ModelDataEngine(project_root)

X_train, y_train, weights = engine.load_training_arrays(
    task="Binary",
    feature_set="FS34",
    pipeline="LOG_STD32",
    strategy="DEDUP_CAP",
    weighting="UNIFORM"
)
```

## Scientific Limitations

- **Capture-level independence**: Feature-level overlap prevention does not establish independence between network captures.
- **Aggregation shortcut risk**: Number and other aggregation-related features may encode dataset-specific collection procedures.
- **Conflicting target labels**: Identical feature vectors may have different target labels and remain ambiguous.
- **Evaluation distribution changes**: Evaluation exclusions slightly alter the original class distributions.
- **External generalization**: CICIoT2023 results do not establish performance on real agricultural network traffic.
- **Experimental configuration selection**: The optimal model, feature set, preprocessing pipeline and training strategy remain unknown.
- **Deterministic loading order**: The data engine provides deterministic batches. Training-time shuffling must be implemented during model development.


## Evaluation Protocol

- Fit models exclusively on training data.
- Select experimental configurations using validation data.
- Use Macro F1-score as the primary selection metric.
- Evaluate final selected models on the test partition.
- Preserve approved evaluation class distributions.
- Report per-class metrics and computational costs.

## Reproducibility

- Reuse the approved data partitions.
- Reuse training-fitted preprocessing parameters.
- Verify artifact checksums before model development.
- Preserve the original master dataset.

## Project Status

Data preparation is ready for final validation.

No machine learning models have been trained yet.

Next phase: Machine Learning.
