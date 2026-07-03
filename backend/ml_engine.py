import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline
from sklearn.metrics import r2_score

def run_ml_analysis(data_rows, target_key):
    """
    Dynamically tests Multiple ML Models (Linear vs Polynomial) 
    and picks the one with the highest accuracy (R2 Score) for complex datasets.
    """
    try:
        y_values = [float(row.get(target_key, 0)) for row in data_rows]
    except Exception:
        y_values = [0 for _ in data_rows]
        
    if not y_values:
        y_values = [0]
        
    y_array = np.array(y_values).reshape(-1, 1)
    X_array = np.arange(len(y_values)).reshape(-1, 1)
    
    # 1. Anomaly Detection (Isolation Forest)
    iso = IsolationForest(contamination=0.05, random_state=42)
    iso.fit(y_array)
    outliers = iso.predict(y_array)
    anomalies = int(np.sum(outliers == -1))
    
    # 2. Dynamic Model Selection (AutoML)
    # Define candidate models (Top 3 Best for Extrapolation & Speed)
    models = {
        "Linear": LinearRegression(),
        "Polynomial_d2": make_pipeline(PolynomialFeatures(2), LinearRegression()),
        "Polynomial_d3": make_pipeline(PolynomialFeatures(3), LinearRegression())
    }
    
    best_model = None
    best_score = -float('inf')
    best_name = ""
    
    for name, model in models.items():
        model.fit(X_array, y_array)
        y_pred = model.predict(X_array)
        score = r2_score(y_array, y_pred)
        
        if score > best_score:
            best_score = score
            best_model = model
            best_name = name

    # 3. Trend Projection based on the Best Model
    # We analyze the slope of the basic Linear Regression to define general trend text
    lin_model = models["Linear"]
    slope = lin_model.coef_[0][0] if hasattr(lin_model, 'coef_') else lin_model.named_steps['linearregression'].coef_[0][1]
    
    if slope > 0.1:
         trend = f"Positive growth detected. (AI auto-selected {best_name} model for highest accuracy)"
    elif slope < -0.1:
         trend = f"Downward decline observed. (AI auto-selected {best_name} model for highest accuracy)"
    else:
         trend = f"Stable metrics with minor fluctuations. (AI auto-selected {best_name} model for highest accuracy)"

    # Future prediction plotting using the WINNING MODEL
    future_X = np.arange(len(y_values), len(y_values) + 12).reshape(-1, 1)
    predictions = best_model.predict(future_X).flatten().tolist()
    
    return {
        "anomalies": anomalies,
        "trend": trend,
        "predictions": predictions,
        "record_count": len(y_values),
        "model_used": best_name,
        "accuracy_score": float(best_score)
    }
