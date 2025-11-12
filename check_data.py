import pandas as pd
from database import engine

#Read data from database 
df = pd.read_sql('SELECT*FROM weather_data', engine)
print("Weather data in database")
print(df.head())