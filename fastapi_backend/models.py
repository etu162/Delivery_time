from pydantic import BaseModel, Field #define data models/schemas with type validation, serialization, and documentation capabilities
from typing import Optional, Literal, Annotated #Annotated--> add validation of field, Setting default values,Adding custom metadata for your application



class DeliveryInput(BaseModel):
    distance_km: Annotated[float, Field(..., gt=0, le=50000, description='Distance between warehouse and customer in kilometers', examples=[5.2, 12.8, 25.3])]
    weather_temp: Annotated[float, Field(..., ge=-20, le=50, description='Current temperature in Celsius at delivery location', examples=[28.0, 32.5, 18.7])]
    rainfall_mm: Annotated[float, Field(..., ge=0, le=100, description='Rainfall amount in millimeters in the last hour', examples=[0.0, 2.5, 15.8])]
    wind_speed: Annotated[float, Field(..., ge=0, le=100, description='Wind speed in km/h at delivery location', examples=[3.2, 5.8, 12.4])]
    hour_of_day: Annotated[int, Field(..., ge=0, le=23, description='Current hour of day (0-23)', examples=[9, 14, 18])]
    is_holiday: Annotated[int, Field(..., ge=0, le=1, description='Whether today is a holiday (0=No, 1=Yes)', examples=[0, 1])]
    package_weight: Annotated[float, Field(..., gt=0, le=50, description='Package weight in kilograms', examples=[1.5, 3.2, 8.0])]
    traffic_density: Annotated[Literal["low", "medium", "high"], Field(..., description='Current traffic density level', examples=["low", "medium", "high"])]
    #Literal--> only accept specific exact values
    day_of_week: Annotated[Literal["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], Field(..., description='Current day of the week', examples=["Mon", "Wed", "Sat"])]
    delivery_method: Annotated[Literal["car", "truck", "bike"], Field(..., description='Vehicle used for delivery', examples=["bike", "car", "truck"])]

class CustomerData(BaseModel):
    customer_number: Annotated[str, Field(..., min_length=10, max_length=15, description='Customer phone number for identification', examples=["01837373210", "+8801837373210"])]
    customer_latitude: Annotated[float, Field(..., ge=-90, le=90, description='Customer location latitude', examples=[23.8103, 23.7465])]
    customer_longitude: Annotated[float, Field(..., ge=-180, le=180, description='Customer location longitude', examples=[90.4125, 90.3760])]
    warehouse_latitude: Annotated[float, Field(..., ge=-90, le=90, description='Warehouse location latitude', examples=[23.71018, 23.71018])]
    warehouse_longitude: Annotated[float, Field(..., ge=-180, le=180, description='Warehouse location longitude', examples=[90.43363, 90.43363])]
    status: Annotated[Literal["pending", "in_transit", "delivered"], Field(..., description='Current delivery status', examples=["pending", "delivered"])]
    delivery_method: Annotated[Literal["car", "truck", "bike"], Field(..., description='Vehicle used for delivery', examples=["bike", "car", "truck"])]

class PredictionResponse(BaseModel):
    predicted_time_minutes: Annotated[float, Field(..., gt=0, description='Predicted delivery time in minutes', examples=[25.5, 65.2, 120.8])]
    confidence_score: Annotated[float, Field(..., ge=0, le=1, description='Model confidence score (0 to 1)', examples=[0.85, 0.92, 0.78])]
    delivery_method: Annotated[str, Field(..., description='Vehicle used for delivery', examples=["bike", "car", "truck"])]
    distance_km: Annotated[float, Field(..., gt=0, description='Distance traveled in kilometers', examples=[5.2, 12.8, 25.3])]
    # weather_conditions: Annotated[dict, Field(..., description='Weather conditions at delivery location', examples=[{"temperature": 28.0, "rainfall": 0.0, "description": "clear sky"}])]
    # traffic_conditions: Annotated[str, Field(..., description='Traffic conditions during delivery', examples=["low", "medium", "high"])]