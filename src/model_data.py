
"""Reusable model data engine for AgriShield AI."""

from pathlib import Path

import json
import joblib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq


class ModelDataEngine:

    TASK_BITS = {
        "Binary": 1,
        "Family": 2,
        "Fine-grained": 4
    }

    STRATEGY_COLUMNS = {
        "DEDUP": "dedup_mask",
        "FULL_CAP": "full_cap_mask",
        "DEDUP_CAP": "dedup_cap_mask"
    }

    def __init__(self, project_root):

        self.root = Path(project_root).resolve()

        self.reports = self.root / "reports"

        self.preprocessors = (
            self.root / "models" / "preprocessors"
        )

        self.inventory = pd.read_csv(
            self.reports / "27_model_data_inventory.csv"
        )

        self.artifact = joblib.load(
            self.preprocessors
            / "feature_preprocessors.joblib"
        )

        with open(
            self.preprocessors / "target_encoders.json",
            encoding="utf-8"
        ) as file:

            self.targets = json.load(file)

        with open(
            self.preprocessors / "class_weights.json",
            encoding="utf-8"
        ) as file:

            self.weights = json.load(file)

        self.feature_sets = self.artifact["feature_sets"]

        self.pipelines = self.artifact["pipelines"]

        self.scaling_index = {
            feature: i
            for i, feature in enumerate(
                self.artifact["scaling_features"]
            )
        }

    def output_feature_names(self, feature_set, pipeline):

        if feature_set not in self.feature_sets:
            raise ValueError("Unknown feature set.")

        if pipeline not in self.pipelines:
            raise ValueError("Unknown preprocessing pipeline.")

        features = self.feature_sets[feature_set]

        if pipeline == "RAW32":
            return features.copy()

        return [
            feature
            for feature in features
            if feature != "Protocol Type"
        ] + self.artifact["protocol_output_columns"]

    def transform(self, frame, feature_set, pipeline):

        output_names = self.output_feature_names(
            feature_set,
            pipeline
        )

        features = self.feature_sets[feature_set]

        if not frame.columns.is_unique:
            raise ValueError("Duplicate input columns.")

        if not set(features).issubset(frame.columns):
            raise ValueError("Missing input features.")

        values = frame[features].to_numpy(
            dtype=np.float64,
            copy=True
        )

        if not np.isfinite(values).all():
            raise ValueError("Non-finite input features.")

        values[values == 0] = 0.0

        if pipeline == "RAW32":

            with np.errstate(over="raise", invalid="raise"):
                output = values.astype(np.float32)

        else:

            numerical_columns = [
                feature for feature in features
                if feature != "Protocol Type"
            ]

            selected = pd.DataFrame(
                values,
                columns=features,
                index=frame.index
            )

            numerical = selected[
                numerical_columns
            ].to_numpy(
                dtype=np.float64,
                copy=True
            )

            protocols = selected[
                ["Protocol Type"]
            ].to_numpy(dtype=np.float64)

            if pipeline == "LOG_STD32":

                log_scales = self.artifact[
                    "log_feature_scales"
                ]

                for j, feature in enumerate(
                    numerical_columns
                ):

                    if feature not in log_scales:
                        continue

                    if (numerical[:, j] < 0).any():
                        raise ValueError(
                            "Negative logarithmic input."
                        )

                    numerical[:, j] = np.log1p(
                        numerical[:, j] / log_scales[feature]
                    )

            if pipeline in ["STD32", "LOG_STD32"]:

                scaler_key = (
                    "log_standard_scaler"
                    if pipeline == "LOG_STD32"
                    else "standard_scaler"
                )

                scaler = self.artifact[scaler_key]

                for j, feature in enumerate(
                    numerical_columns
                ):

                    if feature not in self.scaling_index:
                        continue

                    k = self.scaling_index[feature]

                    numerical[:, j] = (
                        numerical[:, j] - scaler.mean_[k]
                    ) / scaler.scale_[k]

            encoded_protocols = self.artifact[
                "protocol_encoder"
            ].transform(protocols)

            with np.errstate(over="raise", invalid="raise"):

                output = np.concatenate(
                    [numerical, encoded_protocols],
                    axis=1
                ).astype(np.float32)

        if not np.isfinite(output).all():
            raise ValueError("Invalid transformed features.")

        output[output == 0] = 0.0

        assert output.shape[1] == len(output_names)

        return output

    def iter_batches(
        self,
        split,
        task,
        feature_set="FS39",
        pipeline="RAW32",
        strategy="FULL",
        weighting="UNIFORM",
        batch_size=100_000
    ):

        if split not in ["Train", "Validation", "Test"]:
            raise ValueError("Unknown data partition.")

        if task not in self.TASK_BITS:
            raise ValueError("Unknown classification task.")

        if batch_size <= 0:
            raise ValueError("Batch size must be positive.")

        self.output_feature_names(
            feature_set,
            pipeline
        )

        if strategy not in self.weights["strategies"]:
            raise ValueError("Unknown training strategy.")

        if weighting not in [
            "UNIFORM", "BALANCED", "SQRT_BALANCED"
        ]:
            raise ValueError("Unknown weighting strategy.")

        # Evaluation populations must remain unchanged
        if split != "Train":

            if strategy != "FULL":
                raise ValueError(
                    "Sampling is restricted to training."
                )

            if weighting != "UNIFORM":
                raise ValueError(
                    "Evaluation weights must be uniform."
                )

        target_column = self.targets[
            "classification_tasks"
        ][task]["target_column"]

        features = self.feature_sets[feature_set]

        columns = features + [target_column]

        mask_column = self.STRATEGY_COLUMNS.get(
            strategy
        )

        if mask_column is not None:
            columns.append(mask_column)

        class_weights = np.asarray(
            self.weights["strategies"][
                strategy
            ][task]["weights"][weighting],
            dtype=np.float32
        )

        files = self.inventory.loc[
            self.inventory["split"] == split
        ].sort_values("source_file_id")

        if files.empty:
            raise RuntimeError("No dataset files found.")

        for relative_path in files["file"]:

            path = self.root / relative_path

            with pq.ParquetFile(path) as reader:

                for batch in reader.iter_batches(
                    batch_size=batch_size,
                    columns=columns
                ):

                    frame = batch.to_pandas()

                    if mask_column is not None:

                        keep = (
                            frame[mask_column].to_numpy()
                            & self.TASK_BITS[task]
                        ) != 0

                        frame = frame.loc[keep]

                    if frame.empty:
                        continue

                    X = self.transform(
                        frame,
                        feature_set,
                        pipeline
                    )

                    y = frame[target_column].to_numpy(
                        dtype=np.int64,
                        copy=True
                    )

                    if (
                        (y < 0)
                        | (y >= len(class_weights))
                    ).any():
                        raise ValueError("Invalid target index.")

                    w = class_weights[y]

                    yield X, y, w

    def load_training_arrays(
        self,
        task,
        feature_set="FS39",
        pipeline="RAW32",
        strategy="DEDUP_CAP",
        weighting="UNIFORM",
        max_memory_gib=1.0
    ):

        feature_names = self.output_feature_names(
            feature_set,
            pipeline
        )

        counts = self.weights["strategies"][
            strategy
        ][task]["class_counts"]

        records = int(sum(counts))

        dimensions = len(feature_names)

        # Float32 features + Int64 targets + Float32 weights
        required_bytes = records * (
            dimensions * 4 + 8 + 4
        )

        if required_bytes > max_memory_gib * 1024**3:

            raise MemoryError(
                "Dataset exceeds memory budget. "
                "Use iter_batches or a capped population."
            )

        X = np.empty(
            (records, dimensions),
            dtype=np.float32
        )

        y = np.empty(records, dtype=np.int64)

        w = np.empty(records, dtype=np.float32)

        offset = 0

        for X_batch, y_batch, w_batch in self.iter_batches(
            split="Train",
            task=task,
            feature_set=feature_set,
            pipeline=pipeline,
            strategy=strategy,
            weighting=weighting
        ):

            end = offset + len(y_batch)

            if end > records:
                raise RuntimeError("Unexpected extra records.")

            X[offset:end] = X_batch

            y[offset:end] = y_batch

            w[offset:end] = w_batch

            offset = end

        assert offset == records

        assert np.array_equal(
            np.bincount(y, minlength=len(counts)),
            np.asarray(counts)
        )

        return X, y, w
