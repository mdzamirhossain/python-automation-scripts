"""
Salary predictor — a Streamlit app fitting a linear regression of salary
on years of experience.

    pip install streamlit pandas scikit-learn matplotlib
    streamlit run project6_salary_predictor.py

Expects experience_salary.csv in the same folder, with columns
YearsExperience and Salary. If the file is missing, a small synthetic
dataset is generated so the app still runs.
"""

import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score

DATA_FILE = "experience_salary.csv"
FEATURE = "YearsExperience"
TARGET = "Salary"

st.set_page_config(page_title="Salary Predictor", page_icon="📈")


def generate_sample_data(rows=60, seed=42):
    """Create a synthetic dataset so the app runs without the real CSV."""
    rng = np.random.default_rng(seed)
    experience = rng.uniform(0, 20, rows).round(1)
    salary = 32000 + 4200 * experience + rng.normal(0, 4500, rows)
    return pd.DataFrame({FEATURE: experience, TARGET: salary.round(2)})


@st.cache_data
def load_data():
    """Load the dataset, falling back to synthetic data. Returns (df, is_real)."""
    if not os.path.exists(DATA_FILE):
        return generate_sample_data(), False

    frame = pd.read_csv(DATA_FILE)

    missing = {FEATURE, TARGET} - set(frame.columns)
    if missing:
        raise ValueError(
            f"{DATA_FILE} is missing required column(s): {', '.join(sorted(missing))}")

    frame = frame[[FEATURE, TARGET]].dropna()

    if len(frame) < 2:
        raise ValueError(f"{DATA_FILE} needs at least two complete rows.")

    return frame, True


@st.cache_resource
def fit_model(frame):
    """Fit the regression and return the model with its fit statistics.

    The feature is passed as a DataFrame rather than a bare list so that
    scikit-learn sees the same column name at fit and predict time; a
    mismatch triggers a feature-name warning on every prediction.
    """
    features = frame[[FEATURE]]
    target = frame[TARGET]

    model = LinearRegression()
    model.fit(features, target)

    predictions = model.predict(features)
    statistics = {
        "r2": r2_score(target, predictions),
        "mae": mean_absolute_error(target, predictions),
        "slope": float(model.coef_[0]),
        "intercept": float(model.intercept_),
    }
    return model, statistics


def format_currency(value):
    """Format a number as euros with thousands separators."""
    return f"€{value:,.0f}"


st.title("Salary Predictor")
st.caption("Linear regression of salary on years of experience")

try:
    data, is_real_data = load_data()
except (ValueError, pd.errors.ParserError) as error:
    st.error(str(error))
    st.stop()

if not is_real_data:
    st.info(
        f"`{DATA_FILE}` was not found, so the app is running on generated "
        "sample data. Add the file to use your own dataset."
    )

model, stats = fit_model(data)

st.subheader("Predict")

years_input = st.number_input(
    "Years of experience",
    min_value=0.0,
    max_value=50.0,
    value=3.0,
    step=0.5,
)

# Passing a named DataFrame keeps the feature name consistent with fitting.
prediction_input = pd.DataFrame([[years_input]], columns=[FEATURE])
predicted_salary = float(model.predict(prediction_input)[0])

# Below the observed range the linear fit can drop under zero, which is
# not a meaningful salary.
if predicted_salary < 0:
    st.warning("The model predicts a negative value here, which means this "
               "input falls outside the range the data supports.")
else:
    st.success(f"Estimated salary: {format_currency(predicted_salary)}")

lowest, highest = data[FEATURE].min(), data[FEATURE].max()
if not lowest <= years_input <= highest:
    st.warning(
        f"{years_input} years is outside the training range "
        f"({lowest:.1f}–{highest:.1f} years). Predictions beyond the data "
        "are extrapolation and should be treated with caution."
    )

st.subheader("Model fit")

column_one, column_two, column_three = st.columns(3)
column_one.metric("R²", f"{stats['r2']:.3f}")
column_two.metric("Mean absolute error", format_currency(stats["mae"]))
column_three.metric("Per extra year", format_currency(stats["slope"]))

st.caption(
    f"Fitted on {len(data)} observations. "
    f"Salary ≈ {format_currency(stats['intercept'])} + "
    f"{format_currency(stats['slope'])} per year of experience."
)

st.subheader("Regression line")

figure, axes = plt.subplots(figsize=(7, 4.5))
axes.scatter(data[FEATURE], data[TARGET], alpha=0.7,
             label="Observed", edgecolor="white", linewidth=0.5)
axes.plot(data[FEATURE], model.predict(data[[FEATURE]]),
          color="crimson", linewidth=2, label="Regression line")
axes.scatter([years_input], [predicted_salary], color="black", s=110,
             marker="D", zorder=5, label="Your input")
axes.set_xlabel("Years of experience")
axes.set_ylabel("Salary (€)")
axes.legend()
axes.grid(alpha=0.25)
figure.tight_layout()

st.pyplot(figure)

with st.expander("View the underlying data"):
    st.dataframe(data, width="stretch")
