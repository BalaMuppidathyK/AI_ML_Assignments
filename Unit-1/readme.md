# Predictive Maintenance Classification

A machine learning project built in Python that predicts industrial machine failures using sensor and operational telemetry data. The pipeline loads and preprocesses the dataset, scales features, trains a Random Forest classifier, and evaluates performance using a confusion matrix and classification metrics.

## Dataset Overview

The model uses `predictive_maintenance.csv`, containing **10,000 records** and **10 columns** with no missing values:

* **Identifiers (dropped during preprocessing):** `UDI`, `Product ID`
* **Features:**
  * `Type`: Product quality variant (`L`, `M`, `H`)
  * `Air temperature [K]`
  * `Process temperature [K]`
  * `Rotational speed [rpm]`
  * `Torque [Nm]`
  * `Tool wear [min]`
* **Targets:**
  * `Target`: Binary failure label (`0` = No Failure, `1` = Failure)
  * `Failure Type`: Specific failure category (dropped for binary classification)

## Workflow & Methodology

1. **Data Loading & Inspection:** Loaded the dataset using `pandas` and verified data types and null counts (`10,000` non-null entries across all columns).
2. **Data Cleaning & Encoding:**
   * Dropped `UDI`, `Product ID`, `Target`, and `Failure Type` from the feature matrix (`X`).
   * Applied one-hot encoding (`pd.get_dummies(..., drop_first=True)`) to the categorical `Type` feature, resulting in 7 input features (`Type_L`, `Type_M`, and 5 numerical sensor features).
3. **Train-Test Split & Scaling:**
   * Split the dataset into **80% training** (`8,000` samples) and **20% testing** (`2,000` samples) with `random_state=42`.
   * Standardized numerical features using `StandardScaler` fit on the training set.
4. **Model Training:** Trained a `RandomForestClassifier(random_state=42)` on the scaled training data.
5. **Evaluation:** Evaluated predictions on the test set using accuracy, a Seaborn heatmap confusion matrix, and a full classification report.

## Model Performance

* **Overall Accuracy:** **98.50%**

### Confusion Matrix (`2,000` Test Samples)

| Actual \ Predicted | No Failure (0) | Failure (1) |
| :--- | :---: | :---: |
| **No Failure (0)** | 1,935 | 4 |
| **Failure (1)** | 26 | 35 |

### Classification Report

| Class | Precision | Recall | F1-Score | Support |
| :--- | :---: | :---: | :---: | :---: |
| **0 (No Failure)** | 0.99 | 1.00 | 0.99 | 1,939 |
| **1 (Failure)** | 0.90 | 0.57 | 0.70 | 61 |
| **Weighted Avg** | **0.98** | **0.98** | **0.98** | **2,000** |

## Tech Stack & Dependencies

* Python 3
* `pandas` & `numpy`
* `scikit-learn`
* `matplotlib` & `seaborn`

## How to Run

1. Clone this repository and place `predictive_maintenance.csv` in the same directory as the notebook.
2. Install the required libraries:
   ```bash
   pip install pandas numpy scikit-learn matplotlib seaborn
