Yes. Here is a **single `README.md`** you can keep in your ML/models directory. It documents all four models, their purpose, datasets, inputs/outputs, training approach, and how they fit into the AgriPrice AI system.

````markdown
# AgriPrice AI — Machine Learning Models

> Machine Learning model documentation for the AgriPrice AI agricultural pricing and selling-time recommendation system.

---

## 1. Overview

AgriPrice AI uses multiple machine-learning models to understand different aspects of agricultural produce and market conditions.

The system follows the principle:

> **ML predicts; Optimization decides.**

The ML models generate predictions about:

1. Market price
2. Market activity / mandi arrivals
3. Produce freshness
4. Spoilage risk

These predictions are later consumed by a **constrained dynamic optimization engine**, which determines the recommended:

- Selling price
- Selling time
- Selling market
- Expected revenue
- Risk

---

# 2. Model Architecture

```text
                         FARMER INPUT
                              │
                              ▼
                    ┌───────────────────┐
                    │   AgriPrice AI    │
                    └─────────┬─────────┘
                              │
              ┌───────────────┼────────────────┐
              │               │                │
              ▼               ▼                ▼
       ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
       │   Model 1   │ │   Model 2   │ │   Model 3   │
       │ Price Model │ │ Demand Model│ │ Freshness   │
       └──────┬──────┘ └──────┬──────┘ └──────┬──────┘
              │               │                │
              │               │                │
              ▼               ▼                ▼
        Price Forecast   Market Activity    Freshness
                                           / Shelf Life
                             
                              ┌────────────────────┐
                              │      Model 4       │
                              │   Spoilage Model   │
                              └─────────┬──────────┘
                                        │
                                        ▼
                                 Spoilage Risk
                                        │
                 ┌──────────────────────┴──────────────────────┐
                 │                                             │
                 ▼                                             ▼
        Price / Demand / Freshness / Spoilage          Farmer Constraints
                 │                                             │
                 └──────────────────────┬──────────────────────┘
                                        │
                                        ▼
                         ┌─────────────────────────┐
                         │  Optimization Engine    │
                         └────────────┬────────────┘
                                      │
                                      ▼
                         SELLING RECOMMENDATION
                                      │
                 ┌────────────────────┼───────────────────┐
                 ▼                    ▼                   ▼
          Recommended Price    Selling Time       Selling Market
````

---

# 3. Model Summary

| Model   | Name                     | Main Purpose                            | Type            | Artifact              |
| ------- | ------------------------ | --------------------------------------- | --------------- | --------------------- |
| Model 1 | Price Prediction         | Forecast future market price            | Regression      | `price_model.pkl`     |
| Model 2 | Demand / Market Activity | Forecast next-day mandi arrivals        | Regression      | `demand_model.pkl`    |
| Model 3 | Freshness Prediction     | Estimate produce freshness / shelf life | Computer Vision | `freshness_model.pkl` |
| Model 4 | Spoilage Risk            | Estimate probability of spoilage        | Classification  | `spoilage_model.pkl`  |

---

# 4. Model 1 — Price Prediction

## 4.1 Purpose

Model 1 predicts the expected agricultural market price for a commodity at a particular market.

The model is generalized across:

* States
* Districts
* Markets
* Commodities
* Varieties

The model is NOT restricted to a single crop or state.

---

## 4.2 Dataset

Dataset:

`Agriculture_price_dataset.csv`

Main columns:

```text
STATE
District Name
Market Name
Commodity
Variety
Grade
Min_Price
Max_Price
Modal_Price
Price Date
```

The model uses historical market prices to forecast the next available market price.

---

## 4.3 Target

The model predicts the future price relative to the current price.

Conceptually:

```text
target =
log(next_price / current_price)
```

The predicted ratio is converted back into the expected price.

---

## 4.4 Important Features

### Price features

```text
current_price
lag_1
lag_2
lag_3
rolling_mean_3
rolling_mean_7
rolling_std_7
price_change
price_change_pct
```

### Calendar features

```text
day_of_week
month
day_of_month
```

### Time-series features

```text
days_since_previous
```

### Categorical features

```text
STATE
District Name
Market Name
Commodity
Variety
```

---

## 4.5 Model

Primary model:

```text
XGBRegressor
```

Target transformation:

```text
log(next_price / current_price)
```

The model is trained on chronological agricultural market data.

---

## 4.6 Output

Conceptual output:

```json
{
  "predicted_price": 2450.50,
  "currency": "INR",
  "unit": "Rs./Quintal"
}
```

The actual API response may contain additional metadata.

---

## 4.7 Production Artifact

```text
price_model.pkl
```

The artifact contains:

* trained model
* preprocessing
* feature configuration
* categorical information
* training metadata
* model metadata

The raw dataset is NOT stored inside the pickle.

---

# 5. Model 2 — Demand / Market Activity Prediction

## 5.1 Purpose

Model 2 predicts:

> **Next-day mandi arrivals in tonnes.**

Mandi arrivals are used as a **market activity / supply-flow proxy** for demand-related decision making.

### Important terminology

`Arrivals (Tonnes)` is **not direct consumer demand**.

It represents the quantity arriving at agricultural markets.

Therefore, the system should describe Model 2 as:

> **Demand / Market Activity Prediction**

or:

> **Mandi Arrival Forecasting**

rather than claiming that it directly measures consumer demand.

---

## 5.2 Dataset

Dataset:

**India Commodity Wise Mandi Dataset**

Source:

[https://www.kaggle.com/datasets/vandeetshah/india-commodity-wise-mandi-dataset](https://www.kaggle.com/datasets/vandeetshah/india-commodity-wise-mandi-dataset)

The dataset contains historical mandi information including:

```text
State Name
District Name
Market Name
Variety
Group
Arrivals (Tonnes)
Min Price (Rs./Quintal)
Max Price (Rs./Quintal)
Modal Price (Rs./Quintal)
Reported Date
```

The dataset contains hundreds of commodities and historical market observations across India.

---

## 5.3 Target

The target is:

```text
next_day_arrivals_tonnes
```

For a given:

```text
State
District
Market
Commodity
Variety
```

the model predicts the arrivals for the next calendar day.

---

## 5.4 Strict Next-Day Target

The model uses a strict next-day target.

If the current observation is:

```text
2024-01-10
```

the target must be:

```text
2024-01-11
```

If there is no observation for January 11, that row should not be treated as a next-day training example.

This prevents accidentally treating a several-day gap as a next-day prediction.

---

## 5.5 Feature Groups

### Current arrivals

```text
arrivals_t
```

### Historical arrival features

```text
arrivals_lag_1
arrivals_lag_2
arrivals_lag_3
arrivals_lag_7
arrivals_lag_14
arrivals_lag_30
```

### Rolling features

```text
rolling_mean_3
rolling_mean_7
rolling_mean_14
rolling_mean_30

rolling_std_7
rolling_std_14
rolling_std_30
```

### Arrival change features

```text
arrivals_change_1
arrivals_change_pct_1

arrivals_change_7
arrivals_change_pct_7
```

### Price features

```text
Min Price
Max Price
Modal Price
```

Potential historical price features:

```text
modal_price_lag_1
modal_price_lag_3
modal_price_lag_7

modal_price_rolling_mean_7
modal_price_rolling_mean_30
```

### Calendar features

```text
day_of_week
day_of_month
month
quarter
week_of_year
is_weekend
```

### Categorical features

```text
State Name
District Name
Market Name
Commodity
Variety
Group
```

---

## 5.6 Data Split

Because this is a forecasting problem, random train/test splitting must not be used.

Preferred chronological split:

```text
70% → Training
15% → Validation
15% → Test
```

Conceptually:

```text
OLD DATA
    │
    ▼
TRAIN
    │
    ▼
VALIDATION
    │
    ▼
TEST
NEWEST DATA
```

The test period represents future observations relative to the training period.

---

## 5.7 Baselines

Before evaluating the ML model, simple baselines should be calculated.

### Baseline 1

```text
next_day_arrivals = today's arrivals
```

### Baseline 2

```text
next_day_arrivals = 3-day moving average
```

### Baseline 3

```text
next_day_arrivals = 7-day moving average
```

The ML model should be compared against these baselines.

---

## 5.8 Model

Primary candidate:

```text
XGBRegressor
```

Other practical candidates may include:

```text
RandomForestRegressor
HistGradientBoostingRegressor
```

The final model should be selected using validation performance.

---

## 5.9 Evaluation Metrics

Primary metrics:

```text
MAE
RMSE
WAPE
MAPE
R²
```

The final model should also be compared against the naive arrival baseline.

---

## 5.10 Output

Conceptual output:

```json
{
  "predicted_next_day_arrivals_tonnes": 125.4
}
```

Optional uncertainty/confidence should only be provided if properly supported by the model.

---

## 5.11 Production Artifact

```text
demand_model.pkl
```

The artifact should contain:

* trained model
* preprocessing pipeline
* feature columns
* categorical columns
* numerical columns
* target information
* target transformation
* model metrics
* training metadata

The raw mandi dataset is NOT stored inside the pickle.

---

# 6. Model 3 — Freshness Prediction

## 6.1 Purpose

Model 3 estimates the freshness condition of harvested/perishable produce.

The model answers:

> **How fresh is this produce?**

and, if the dataset supports reliable shelf-life information:

> **How much shelf life remains?**

---

## 6.2 Dataset

Dataset:

**AgriFreshNET**

Source:

[https://data.mendeley.com/datasets/42m5tb7yv9/1](https://data.mendeley.com/datasets/42m5tb7yv9/1)

AgriFreshNET is an image-based freshness and shelf-life dataset.

The dataset contains approximately:

```text
14,500 RGB images
24 produce classes
```

with freshness categories including:

```text
Fresh
Semi-Fresh
Rotten
```

The dataset also provides shelf-life-related annotations.

The exact labels and annotation structure must be verified during preprocessing.

---

## 6.3 Input

Primary input:

```text
Produce Image
```

Potential information:

```text
Commodity
Freshness
Shelf-life
```

depending on the actual dataset annotations.

---

## 6.4 Target

Primary target:

```text
Freshness Class
```

Expected classes:

```text
Fresh
Semi-Fresh
Rotten
```

The actual dataset labels must always be used.

---

## 6.5 Shelf-Life

Shelf-life prediction is only used if the dataset provides genuine shelf-life annotations suitable for supervised learning.

Possible outputs include:

```text
estimated remaining shelf life
```

or:

```text
shelf-life category
```

depending on how the dataset represents the target.

### Important

The system must NOT fabricate exact shelf-life values.

For example:

```text
Fresh = 10 days
Semi-Fresh = 5 days
Rotten = 0 days
```

must not be assumed unless supported by the dataset.

---

## 6.6 Model Type

Model 3 uses computer vision and transfer learning.

Potential architectures:

```text
EfficientNet
MobileNet
ResNet
```

The final architecture should balance:

* accuracy
* inference speed
* model size

---

## 6.7 Data Augmentation

Reasonable augmentation may include:

```text
Horizontal Flip
Small Rotation
Random Crop/Resize
Mild Brightness Adjustment
Mild Contrast Adjustment
```

Aggressive augmentation should be avoided because it can change visual freshness characteristics.

---

## 6.8 Evaluation

Freshness classification metrics:

```text
Accuracy
Precision
Recall
F1
Macro F1
Weighted F1
Confusion Matrix
```

Per-class metrics:

```text
Fresh Recall
Semi-Fresh Recall
Rotten Recall
```

Special attention should be given to:

> **Rotten Recall**

because incorrectly identifying rotten produce as fresh could cause the optimization system to recommend waiting too long.

---

## 6.9 Freshness Score

The model can produce a:

```text
Freshness Score: 0–100
```

Conceptually:

```text
Fresh      → High Score
Semi-Fresh → Medium Score
Rotten     → Low Score
```

The score should preferably be derived from model probabilities rather than being only a fixed class mapping.

---

## 6.10 Output

Conceptual output:

```json
{
  "commodity": "Tomato",
  "freshness_class": "Semi-Fresh",
  "freshness_score": 67.4,
  "confidence": 0.91,
  "class_probabilities": {
    "Fresh": 0.08,
    "Semi-Fresh": 0.91,
    "Rotten": 0.01
  }
}
```

Shelf-life fields should only be returned if genuinely supported.

---

## 6.11 Production Artifact

```text
freshness_model.pkl
```

The artifact should contain:

* trained model
* class mapping
* preprocessing
* image size
* normalization
* freshness-score method
* shelf-life method if applicable
* metrics
* training metadata

The raw image dataset is NOT stored inside the pickle.

---

# 7. Model 4 — Spoilage Risk Prediction

## 7.1 Purpose

Model 4 predicts the probability that agricultural produce will spoil under given storage/environmental conditions.

The model answers:

> **How likely is this produce to spoil?**

This is different from Model 3.

### Model 3

```text
How fresh is the produce now?
```

### Model 4

```text
How likely is the produce to spoil under its current conditions?
```

---

## 7.2 Dataset

Dataset:

**A Multi-Parameter Dataset for Machine Learning Based Fruit Spoilage Prediction in an IoT-Enabled Cold Storage System**

Source:

[https://data.mendeley.com/datasets/czz68d9fwj/1](https://data.mendeley.com/datasets/czz68d9fwj/1)

The dataset contains approximately:

```text
10,996 records
```

and is designed for machine-learning-based fruit spoilage prediction in a controlled cold-storage environment.

---

## 7.3 Input Features

The actual dataset columns must be inspected before training.

Potential feature groups include:

### Produce

```text
Fruit/Product Type
```

### Environmental

```text
Temperature
Humidity
```

### Storage

```text
Storage Duration
Storage Condition
```

### Sensor Measurements

Additional environmental/sensor variables may be used if available and valid.

Only features that are genuinely available at prediction time should be used.

---

## 7.4 Target

The target must be taken from the actual dataset.

Possible target:

```text
Spoiled
Not Spoiled
```

or another spoilage/quality classification.

Do NOT fabricate the target.

---

## 7.5 Model Type

Primary model:

```text
XGBClassifier
```

Possible comparison:

```text
RandomForestClassifier
HistGradientBoostingClassifier
```

The final model should be selected based on validation performance.

---

## 7.6 Class Imbalance

Spoilage data may contain unequal class distributions.

Possible solutions:

```text
Class weights
Weighted loss
Threshold tuning
```

Accuracy must not be the only evaluation metric.

---

## 7.7 Evaluation Metrics

Primary metrics:

```text
Accuracy
Precision
Recall
F1
Macro F1
ROC-AUC
PR-AUC
Specificity
Sensitivity
Confusion Matrix
```

Most important:

> **Spoilage Recall**

A false negative means:

```text
Actually Spoiled
        ↓
Predicted Low Risk
```

This is dangerous because the optimization engine could incorrectly recommend waiting.

---

## 7.8 Probability

The model should ideally provide:

```text
spoilage_probability
```

between:

```text
0 and 1
```

For example:

```text
0.00 → very low probability
1.00 → very high probability
```

If probability calibration is appropriate, use validation data for calibration.

Never calibrate using the test set.

---

## 7.9 Spoilage Risk

Convert probability into:

```text
spoilage_risk = probability × 100
```

Example:

```text
Probability = 0.73

Risk = 73
```

Output range:

```text
0–100
```

---

## 7.10 Risk Levels

The system can categorize risk as:

```text
Low
Medium
High
```

Thresholds should be validated and documented.

The system should prioritize avoiding dangerous false negatives.

---

## 7.11 Output

Conceptual output:

```json
{
  "spoilage_probability": 0.73,
  "spoilage_risk": 73.0,
  "risk_level": "High"
}
```

---

## 7.12 Production Artifact

```text
spoilage_model.pkl
```

The artifact should contain:

* trained classifier
* preprocessing pipeline
* feature columns
* categorical columns
* numerical columns
* class mapping
* calibration configuration if used
* risk thresholds
* metrics
* training metadata

The raw dataset is NOT stored inside the pickle.

---

# 8. Comparison of the Four Models

| Property    | Model 1                   | Model 2             | Model 3               | Model 4               |
| ----------- | ------------------------- | ------------------- | --------------------- | --------------------- |
| Model Name  | Price                     | Demand              | Freshness             | Spoilage              |
| Input       | Market history            | Mandi history       | Image                 | Storage/environment   |
| Main Target | Future price              | Next-day arrivals   | Freshness             | Spoilage              |
| ML Type     | Regression                | Regression          | Computer Vision       | Classification        |
| Main Output | ₹/Quintal                 | Tonnes              | Freshness score/class | Risk %                |
| Dataset     | Agriculture price dataset | India Mandi dataset | AgriFreshNET          | Cold-storage spoilage |
| Artifact    | `price_model.pkl`         | `demand_model.pkl`  | `freshness_model.pkl` | `spoilage_model.pkl`  |

---

# 9. Model Interaction

The four models should not independently make the final recommendation.

They provide signals to the optimization layer.

```text
                    MODEL 1
                 Price Forecast
                      │
                      ▼
              Expected Future Price
                      │
                      │
MODEL 2 ───────► Market Activity
                      │
                      │
MODEL 3 ───────► Freshness / Shelf Life
                      │
                      │
MODEL 4 ───────► Spoilage Risk
                      │
                      ▼
             ┌─────────────────┐
             │  Optimization   │
             │     Engine      │
             └────────┬────────┘
                      │
                      ▼
             Final Recommendation
```

---

# 10. Optimization Inputs

The optimization engine can eventually consume:

```text
current_price
predicted_price
predicted_market_arrivals
freshness_score
remaining_shelf_life
spoilage_probability
spoilage_risk
quantity
transport_cost
storage_cost
minimum_acceptable_price
market_distance
market availability
```

Not every model output is mandatory for every optimization scenario.

---

# 11. Production Inference

The FastAPI backend should load the four artifacts independently.

Conceptually:

```python
price_model = load("price_model.pkl")

demand_model = load("demand_model.pkl")

freshness_model = load("freshness_model.pkl")

spoilage_model = load("spoilage_model.pkl")
```

The backend performs inference only.

### Important

Training must NOT happen inside FastAPI.

Training is performed offline in:

```text
Google Colab
```

or:

```text
development/training environment
```

FastAPI performs:

```text
Input
  ↓
Preprocessing
  ↓
Model Inference
  ↓
Prediction
```

---

# 12. Model Versioning

Each model should contain version metadata.

Current initial versions:

```text
price_model.pkl
    version: model-1-v1

demand_model.pkl
    version: model-2-v1

freshness_model.pkl
    version: model-3-v1

spoilage_model.pkl
    version: model-4-v1
```

When a model is retrained with a materially different dataset, feature set, or architecture, increment the model version.

Example:

```text
model-2-v2
```

---

# 13. Important ML Principles

## No Data Leakage

Future information must never be used to predict the past.

Especially important for:

* Model 1
* Model 2
* Model 3
* Model 4

---

## No Fabricated Data

Do not fabricate:

* prices
* arrivals
* freshness labels
* shelf-life values
* spoilage labels
* environmental measurements

---

## Test Set Protection

The test set must remain untouched until final model evaluation.

Use:

```text
Training
    ↓
Validation
    ↓
Model Selection
    ↓
Final Test
```

Do not tune the final model using test results.

---

# 14. Current Model Artifacts

The final production directory should contain:

```text
models/
│
├── price_model.pkl
├── demand_model.pkl
├── freshness_model.pkl
├── spoilage_model.pkl
└── README.md
```

The raw training datasets should NOT be stored inside this production directory.

---

# 15. Current Training Environment

ML training is performed offline.

Recommended environment:

```text
Google Colab
```

Advantages:

* GPU availability
* reduced local storage usage
* suitable for large datasets
* easier deep-learning training
* final artifacts can be stored in Google Drive

The production system does not depend on Google Colab.

Only the trained model artifacts are moved into the application.

---

# 16. End-to-End System

```text
                         AGRICULTURAL DATA
                                │
        ┌───────────────────────┼───────────────────────┐
        │                       │                       │
        ▼                       ▼                       ▼
   Market Data             Produce Image          Storage Data
        │                       │                       │
        ▼                       ▼                       ▼
 ┌─────────────┐         ┌─────────────┐        ┌─────────────┐
 │   Model 1   │         │   Model 3   │        │   Model 4   │
 │    Price    │         │  Freshness  │        │  Spoilage   │
 └──────┬──────┘         └──────┬──────┘        └──────┬──────┘
        │                       │                       │
        │                       │                       │
        │               ┌───────┘                       │
        │               │                               │
        │               ▼                               │
        │        Freshness / Shelf Life                 │
        │                                               │
        └──────────────────────┬────────────────────────┘
                               │
                               │
                    ┌──────────▼──────────┐
                    │      Model 2        │
                    │ Mandi Market        │
                    │ Activity / Arrivals │
                    └──────────┬──────────┘
                               │
                               ▼
                  ┌────────────────────────┐
                  │   Prediction Layer     │
                  └────────────┬───────────┘
                               │
                               ▼
                  ┌────────────────────────┐
                  │  Optimization Engine   │
                  └────────────┬───────────┘
                               │
                               ▼
                    ┌────────────────────┐
                    │ Farmer Recommendation │
                    └─────────┬──────────┘
                              │
             ┌────────────────┼────────────────┐
             ▼                ▼                ▼
       Selling Price     Selling Time      Market
```

---

# 17. Final Philosophy

The models are **prediction components**, not decision makers.

### Model 1

> What price can I expect?

### Model 2

> How much market activity/arrival can I expect tomorrow?

### Model 3

> How fresh is my produce and, if supported, how much shelf life remains?

### Model 4

> How likely is my produce to spoil?

### Optimization Engine

> Considering all of these predictions and the farmer's constraints, what should the farmer do?

Therefore:

> **ML predicts. Optimization decides.**

````

Save that as:

```text
models/README.md
````

One thing I'd keep especially strict in the final project documentation: **Model 2 should be called "Demand / Market Activity Prediction" rather than claiming that mandi arrivals are actual consumer demand.** That distinction will make your project technically much more defensible.

