import requests
import json
import math
from datetime import datetime
import pytz
from typing import Dict, Any, Optional

class WeatherService:
    @staticmethod
    def get_weather_data(lat: float, lon: float) -> Dict[str, Any]:
        """Get weather data using OpenWeatherMap free API"""
        # You need to sign up for free API key at openweathermap.org
        API_KEY = "fff98bc38df4aa95afb9ac5bd43d5dcb"  
        url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
        
        try:
            response = requests.get(url, timeout=10)
            data = response.json()
            
            return {
                "temperature": data["main"]["temp"], # response-->https://openweathermap.org/current
                "rainfall": data.get("rain", {}).get("1h", 0),#returns {} if "rain" doesn't exist and Returns 0 if "1h" key doesn't exist
                "wind_speed": data["wind"]["speed"],
                "description": data["weather"][0]["description"]
            }
        except Exception as e:
            # Return default values if API fails
            return {
                "temperature": 25.0,
                "rainfall": 0.0,
                "wind_speed": 3.0,
                "description": "clear sky"
            }

class TrafficService:
    @staticmethod
    def get_traffic_density(lat1: float, lon1: float, lat2: float, lon2: float) -> str:
        """Get traffic density - using mock data since free traffic APIs are limited"""
        # For production, can use Google Maps API, HERE API, or TomTom API
        # Simple logic based on time of day and distance
        current_hour = datetime.now().hour
        distance = DistanceService.calculate_distance(lat1, lon1, lat2, lon2)
        
        # Peak hours simulation
        if (7 <= current_hour <= 9) or (17 <= current_hour <= 19):
            if distance > 10:
                return "high"
            else:
                return "medium"
        elif 22 <= current_hour or current_hour <= 5:
            return "low"
        else:
            return "medium"

class DistanceService:
    @staticmethod
    def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points using Haversine formula"""
        R = 6371  # Earth's radius in kilometers
        #lat → latitude (north–south position of a point on Earth).lon → longitude (east–west position of a point on Earth).
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return R * c

class CustomerService:
    @staticmethod
    def load_customers() -> list:#what type of value a function should return.
        """Load customer data from JSON file"""
        try:
            with open("customers.json", "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return []
    
    @staticmethod
    def find_customer(phone_number: str) -> Optional[Dict]:# return dic or none
        """Find customer by phone number"""
        customers = CustomerService.load_customers()
        for customer in customers:
            if customer["customer_number"] == phone_number:
                return customer
        return None

class TimeService:
    @staticmethod
    def get_current_time_info() -> Dict[str, Any]: # str--> string type, any--> value can be aany type
        """Get current time information"""
        now = datetime.now()
        #datetime(2024, 3, 15, 14, 30, 45) (March 15, 2024, 2:30:45 PM)
        return {
            "hour_of_day": now.hour,
            "day_of_week": now.strftime("%a"),#weekday name (like "Mon", "Tue", "Wed") from the current date and time
            "is_holiday": 0  # Simple implementation, can be enhanced
        }
