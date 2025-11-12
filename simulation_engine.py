import pandas as pd
import random
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models
from datetime import datetime, timedelta

class ClinicSimulator:
    def __init__(self):
        # DB session for ORM operations (make sure to close later)
        self.db = SessionLocal()
        self.medications = [
            'Paracetamol', 'Amoxicillin', 'Insulin', 'Ventolin', 'Antihistamines', 'Diabetes Test Strips'
        ]
        self.clinics = [
            {'name': 'Soweto Clinic A', 'location': 'Soweto,ZA', 'patient_volume': 'high'},
            {'name': 'Alexandra Health Center', 'location': 'Alexandra,ZA', 'patient_volume': 'medium'},
            {'name': 'Johannesburg Central', 'location': 'Johannesburg,ZA', 'patient_volume': 'high'}
        ]

    def close(self):
        try:
            self.db.close()
        except Exception:
            pass

    def ensure_clinics_exist(self):
        """Insert or merge clinic rows to avoid duplicates."""
        for i, clinic_info in enumerate(self.clinics):
            clinic = models.Clinic(
                # assume your models.Clinic has appropriate fields and unique constraints
                name=clinic_info['name'],
                location=clinic_info['location'],
                latitude=-26.2 + random.uniform(-0.1, 0.1),
                longitude=28.04 + random.uniform(-0.1, 0.1)
            )
            # merge will insert or update; you may want get-or-create semantics instead
            self.db.merge(clinic)
        self.db.commit()

    def calculate_weather_effect(self, weather_row, medication):
        """Return multiplicative factor modifying base demand based on weather."""
        effect = 1.0
        # defensive: check columns exist
        temp = weather_row.get('temperature') if isinstance(weather_row, dict) else weather_row.get('temperature', None)
        weather_main = weather_row.get('weather_main', '') if isinstance(weather_row, dict) else weather_row.get('weather_main', '')

        if medication in ['Ventolin', 'Amoxicillin'] and temp is not None and temp < 15:
            effect *= 1.4
        if medication == 'Paracetamol' and isinstance(weather_main, str) and 'rain' in weather_main.lower():
            effect *= 1.2
        if medication == 'Antihistamines' and temp is not None and temp > 28:
            effect *= 1.3
        return effect

    def generate_historical_data(self, days=90):
        """Generate `days` of historical stock usage and write to medication_stock table."""
        print("Generating historical clinic data...")
        # Ensure clinics are in DB
        self.ensure_clinics_exist()

        start_date = datetime.now().date() - timedelta(days=days)
        end_date = datetime.now().date()

        # Load weather for the whole date range once (more efficient)
        weather_sql = (
            "SELECT * FROM weather_data "
            f"WHERE date(timestamp) BETWEEN '{start_date}' AND '{end_date}'"
        )
        weather_df = pd.read_sql(weather_sql, engine)
        # Normalize weather_df: create a dict keyed by date -> first row as dict
        weather_by_date = {}
        if not weather_df.empty:
            weather_df['date'] = pd.to_datetime(weather_df['timestamp']).dt.date
            grouped = weather_df.groupby('date')
            for d, group in grouped:
                # pick the first record for the day (or apply aggregation)
                weather_by_date[d] = group.iloc[0].to_dict()

        all_stock_data = []

        for n in range(days):
            single_date = start_date + timedelta(days=n)

            for clinic_idx, clinic_info in enumerate(self.clinics, start=1):
                base_demand = {'high': 20, 'medium': 15, 'low': 10}.get(clinic_info['patient_volume'], 10)

                for medication in self.medications:
                    # weather effect
                    weather_row = weather_by_date.get(single_date)
                    weather_effect = self.calculate_weather_effect(weather_row, medication) if weather_row else 1.0

                    # Day-of-week effect (higher demand on Monday)
                    day_effect = 1.3 if (single_date.weekday() == 0) else 1.0

                    # Random fluctuations
                    random_effect = random.uniform(0.8, 1.2)

                    daily_usage = int(base_demand * weather_effect * day_effect * random_effect)

                    # Simulate stock level (random starting stock minus usage)
                    starting_stock = random.randint(50, 200)
                    stock_level = max(0, starting_stock - daily_usage)

                    stock_record = {
                        'clinic_id': clinic_idx,
                        'medication_name': medication,
                        'current_stock': stock_level,
                        'timestamp': datetime.combine(single_date, datetime.min.time()),
                        'daily_usage': daily_usage,
                        'is_stockout': stock_level <= 10
                    }
                    all_stock_data.append(stock_record)

        # Convert to DataFrame once and write to DB (replace previous table)
        stock_df = pd.DataFrame(all_stock_data)
        # If you want to replace existing table:
        stock_df.to_sql('medication_stock', engine, if_exists='replace', index=False)
        print(f"Generated {len(all_stock_data)} historical stock records")
        return stock_df


def run_simulation(days=90):
    simulator = ClinicSimulator()
    try:
        historical_data = simulator.generate_historical_data(days=days)
        return historical_data
    finally:
        simulator.close()


if __name__ == "__main__":
    df = run_simulation(days=90)
    print(df.head())
