import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestRegressor
import joblib
# Load and clean data
df = pd.read_csv('/delivery_dataset (1).csv')

# Feature engineering
df['is_peak_hour'] = df['hour_of_day'].apply(lambda x: 1 if x in [8,9,17,18,19] else 0)
df['weather_severity'] = df['rainfall_mm'] * df['wind_speed']

# Handle categorical variables
le = LabelEncoder() #we usually use OneHotEncoder instead of it
df['delivery_method_encoded'] = le.fit_transform(df['delivery_method']) #.fit()-->Looks at all unique values in df['delivery_method'].

# Select features
features = ['distance_km', 'weather_temp', 'rainfall_mm', 'wind_speed',
           'traffic_density', 'is_peak_hour', 'package_weight',
           'delivery_method_encoded', 'weather_severity']

X = df[features]
y = df['actual_delivery_time_minutes']
df.head(10)
# In Google Colab - Run this to properly save your model

import pickle
import os
from google.colab import files

# Assuming your trained model is stored in variable 'model'
# Replace 'model' with your actual model variable name

# Method 1: Save with proper error checking
try:
    with open('delivery_time_model.pkl', 'wb') as f:
        pickle.dump(model, f, protocol=pickle.HIGHEST_PROTOCOL)

    # Verify the file was created
    file_size = os.path.getsize('delivery_time_model.pkl')
    print(f"✅ Model saved successfully!")
    print(f"File size: {file_size} bytes")

    # Test loading it
    with open('delivery_time_model.pkl', 'rb') as f:
        test_model = pickle.load(f)
    print("✅ Model loads correctly in Colab!")

    # Download the file
    files.download('delivery_time_model.pkl')
    print("✅ File downloaded!")

except Exception as e:
    print(f"❌ Error saving model: {e}")

# Alternative Method 2: If you're using joblib (for sklearn models)
# Uncomment these lines if your model is from sklearn
"""
import joblib
joblib.dump(model, 'delivery_time_model.pkl')
files.download('delivery_time_model.pkl')
"""