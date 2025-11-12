from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean
from database import Base
from datetime import datetime

class WeatherData(Base):
    __tablename__ = "weather_data"

    id = Column(Integer, primary_key= True, index = True)
    location = Column(String, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    temperature = Column(Float)
    humidity  = Column(Float)
    pressure = Column(Float)
    weather_main = Column(String)
    weather_description= Column(String)
    wind_speed = Column(Float)


class Clinic(Base):
    __tablename__ = "clinics"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    location = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)

class MedicationStock(Base):
    __tablename__ = "medication_stock"

    id = Column(Integer, primary_key=True, index=True)
    clinic_id=Column(Integer, index=True)
    medication_name= Column(String, index=True)
    current_stock= Column(Integer)
    timestamp = Column(DateTime, default=datetime.utcnow)
