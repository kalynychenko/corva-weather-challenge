import requests
import pandas as pd
import time
import logging

# --- 1. CONFIGURATION ---
# I configured logging instead of print() to see timestamps for every event.
# This is standard practice for debugging server-side scripts.
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

logging.info("Script started. Initializing variables...")

# --- 2. DATA STORAGE ---
# I need empty lists to collect data chunk by chunk (year by year).
all_timestamps = []
all_temps = []
all_humidities = [] 
all_cities = []     

# PAGINATION STRATEGY:
# Downloading data in yearly chunks to avoid timeouts and keep the script stable.
years_to_download = [2021, 2022, 2023, 2024]

# CONSTANTS:
CITY_NAME = "Kyiv"
LATITUDE = 50.45
LONGITUDE = 30.52
BASE_URL = "https://archive-api.open-meteo.com/v1/archive"

# --- 3. MAIN LOOP ---
for year in years_to_download:
    logging.info(f"Processing data for year: {year}")
    
    # Building parameters dynamically for the current year
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "start_date": f"{year}-01-01",
        "end_date": f"{year}-12-31",
        "hourly": "temperature_2m,relative_humidity_2m" 
    }

    # ERROR HANDLING (Try-Except Block)
    # The script attempts to fetch data but is ready to catch network errors
    # without crashing the whole program.
    try:
        logging.info(f"Sending request to API for {year}...")
        
        # Timeout=10 prevents the script from hanging indefinitely if the server is down.
        response = requests.get(BASE_URL, params=params, timeout=10)

        # HTTP 200 means the request was successful
        if response.status_code == 200:
            data = response.json()
            
            # Parsing the JSON response structure
            hourly = data['hourly']
            current_times = hourly['time']
            current_temps = hourly['temperature_2m']
            current_humid = hourly['relative_humidity_2m']
            
            # Since API doesn't return the city name, I calculate how many rows we got
            # and manually add "Kyiv" to match the data length.
            row_count = len(current_times)
            
            # Merging current year's data into the main lists
            all_timestamps.extend(current_times)
            all_temps.extend(current_temps)
            all_humidities.extend(current_humid)
            all_cities.extend([CITY_NAME] * row_count)
            
            logging.info(f"Successfully received {row_count} rows.")
            
        else:
            # If we get 404 (Not Found) or 500 (Server Error), we log it.
            logging.error(f"Failed to fetch data for {year}. Status code: {response.status_code}")
            
    except Exception as e:
        # Catching critical errors like 'No Internet Connection'
        logging.error(f"Critical error occurred for year {year}: {e}")

    # RATE LIMITING
    # Pausing for 1 second to keep the connection stable and avoid overloading the server.
    time.sleep(1)

# --- 4. EXPORT ---
logging.info("All downloads finished. Generating CSV report...")

# Creating the final table
df = pd.DataFrame({
    "Timestamp": all_timestamps,
    "Temperature_C": all_temps,
    "Humidity_%": all_humidities,
    "City": all_cities
})

filename = "kyiv_weather_final.csv"

# Saving to CSV (index=False removes the default row numbers)
df.to_csv(filename, index=False)

logging.info(f"SUCCESS! Data saved to {filename}. Total rows: {len(df)}")