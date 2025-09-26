import pickle
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from models import DeliveryInput, CustomerData, PredictionResponse
from services import WeatherService, TrafficService, DistanceService, CustomerService, TimeService
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import numpy as np

# Load trained model
try:
    with open(r"D:\Delivery_time\fastapi_backend\delivery_time_model (3).pkl", "rb") as f:
        model = pickle.load(f)
except FileNotFoundError:
    raise Exception("Model file not found. Please ensure delivery_time_model.pkl is in the correct location.")

# Model features (updated to match your model)
MODEL_FEATURES = [
    "distance_km", "weather_temp", "rainfall_mm", "wind_speed",
    "hour_of_day", "is_holiday", "package_weight",
    "traffic_density_low", "traffic_density_medium",
    "day_of_week_Mon", "day_of_week_Sat", "day_of_week_Sun",
    "day_of_week_Thu", "day_of_week_Tue", "day_of_week_Wed",
    "delivery_method_car", "delivery_method_truck"
]

app = FastAPI(title="Delivery Time Prediction API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # if one specific domain would allowed: allow_origins=["https://myfrontend.com"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files (CSS, JS)
app.mount("/static", StaticFiles(directory="../chatbot_frontend/static"), name="static")

# Serve HTML
@app.get("/", response_class=HTMLResponse)
async def get_index():
    index_file = Path("../chatbot_frontend/templates/index.html")
    return index_file.read_text()

@app.get("/customer/{phone_number}")
async def get_customer(phone_number: str):
    """Get customer information by phone number"""
    customer = CustomerService.find_customer(phone_number)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    if customer["status"] == "delivered":
        return {"status": "delivered", "message": "Product already delivered"}
    return customer

@app.post("/predict_delivery_time")
async def predict_delivery_time(input_data: DeliveryInput):
    try:
        # Convert input to dict from json
        input_dict = input_data.dict()

        # Initialize full feature dict with zeros
        features = {feat: 0 for feat in MODEL_FEATURES}

        # Fill in numeric features
        features["distance_km"] = input_dict["distance_km"]
        features["weather_temp"] = input_dict["weather_temp"]
        features["rainfall_mm"] = input_dict["rainfall_mm"]
        features["wind_speed"] = input_dict["wind_speed"]
        features["hour_of_day"] = input_dict["hour_of_day"]
        features["is_holiday"] = input_dict["is_holiday"]
        features["package_weight"] = input_dict["package_weight"]

        # One-hot encode categorical features
        traffic_col = f"traffic_density_{input_dict['traffic_density']}"
        if traffic_col in features:
            features[traffic_col] = 1

        day_col = f"day_of_week_{input_dict['day_of_week']}"
        if day_col in features:
            features[day_col] = 1

        method_col = f"delivery_method_{input_dict['delivery_method']}"
        if method_col in features:
            features[method_col] = 1

        # Convert to DataFrame
        features_df = pd.DataFrame([features])

        # Make prediction
        prediction = model.predict(features_df)[0]

        # Calculate confidence (if your model supports predict_proba)
        try:
            confidence = np.max(model.predict_proba(features_df)) if hasattr(model, 'predict_proba') else 0.85
        except:
            confidence = 0.85

        return {
            "predicted_time_minutes": float(prediction),
            "confidence_score": float(confidence),
            "delivery_method": input_dict["delivery_method"],
            "distance_km": input_dict["distance_km"]
        }
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=400)

@app.post("/predict_customer_delivery/{phone_number}")
async def predict_customer_delivery(phone_number: str):
    """Complete prediction pipeline for a customer"""
    try:
        # Find customer
        customer = CustomerService.find_customer(phone_number)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        if customer["status"] == "delivered":
            return {"status": "delivered", "message": "Product already delivered"}

        # Calculate distance
        distance = DistanceService.calculate_distance(
            customer["warehouse_latitude"], customer["warehouse_longitude"],
            customer["customer_latitude"], customer["customer_longitude"]
        )

        # Get weather data
        weather_data = WeatherService.get_weather_data(
            customer["customer_latitude"], customer["customer_longitude"]
        )

        # Get traffic data
        traffic_density = TrafficService.get_traffic_density(
            customer["warehouse_latitude"], customer["warehouse_longitude"],
            customer["customer_latitude"], customer["customer_longitude"]
        )

        # Get time information
        time_info = TimeService.get_current_time_info()

        # Prepare model input
        model_input = DeliveryInput(
            distance_km=distance,
            weather_temp=weather_data["temperature"],
            rainfall_mm=weather_data["rainfall"],
            wind_speed=weather_data["wind_speed"],
            hour_of_day=time_info["hour_of_day"],
            is_holiday=time_info["is_holiday"],
            package_weight=2.0,  # Default package weight
            traffic_density=traffic_density,
            day_of_week=time_info["day_of_week"],
            delivery_method=customer["delivery_method"]
        )

        # Get prediction
        prediction_result = await predict_delivery_time(model_input)

        # Format response
        return {
            "customer_number": phone_number,
            "predicted_time_minutes": prediction_result["predicted_time_minutes"],
            "predicted_time_hours": round(prediction_result["predicted_time_minutes"] / 60, 2),
            "confidence_score": prediction_result["confidence_score"],
            "distance_km": round(distance, 2),
            "delivery_method": customer["delivery_method"],
            "weather_conditions": weather_data,
            "traffic_conditions": traffic_density,
            "current_time": time_info
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
