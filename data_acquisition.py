import requests 
import pandas as pd 
from sqlalchemy.orm import Session
from database import engine, get_db
import models 
from datetime import datetime
import os 
from dotenv import load_dotenv

load_dotenv()

class WeatherCollector:
    def __init__(self):
        self.api_key = os.getenv("OPENWEATHER_API_KEY")
        self.base_url = "http://api.openweathermap.org/data/2.5/weather"

    def get_weather_data(self, location :str)-> dict:
        #fetching current weather data for a location
        params = {
            'q': location,
            'appid': self.api_key,
            'units': 'metric'# getting temperature in celcius
        }

        try:
            response = requests.get(self.base_url, params = params)
            response.raise_for_status()
            data = response.json()

            #Extracting relevant fields
            processed_data = {
                'location': location,
                'timestamp': datetime.fromtimestamp(data['dt']),
                'temperature':data['main']['temp'] ,
                'humidity': data['main']['humidity'] ,
                'pressure': data['main']['pressure'],
                'weather_main': data['weather'][0]['main'] ,
                'weather_description': data['weather'][0]['description'] ,
                'wind_speed': data['wind']['speed'] ,
                
            }
            return processed_data

        except requests.exceptions.RequestException as e:
            print(f"Error fetching weather data for {location}: {e}")
            return None

@staticmethod   
def collect_initial_data():
    #Collecting initial weeather data for target locations 
    collector = WeatherCollector()
    locations = ['Soweto,ZA', 'Alexandra,ZA','Johannesburg,ZA' ]

    all_data = []
    for location in locations:
        print("Collecting data for {location}...")
        weather_data = collector.get_weather_data( location)
        if weather_data:
            all_data.append(weather_data)

    #Creating Dataframe and then saving to database 
    if all_data:
        df = pd.DataFrame(all_data)

        #Saving to SQlite
        df.to_sql('weather_data', engine, if_exists = 'append', index=False)
        print (f"Successfully saved {len(all_data)} weather records to database")

        return df
    return None
if __name__== "__main__":
    collect_initial_data()
