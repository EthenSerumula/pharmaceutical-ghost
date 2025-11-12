import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from sqlalchemy import create_engine
import joblib
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')#keeps console clean 

class StockoutPredictor:
    def __init__(self):
        self.engine = create_engine("sqlite:///./pharma_ghost.db")
        self.model = None
        self.feature_columns = None

    def prepare_training_data(self):
        #Preparing features and labels from historical data 
        print("Print training data")

        #Query joined data
        query = """
        SELECT 
            ms.clinic_id,
            ms.medication_name,
            ms.current_stock,
            ms.daily_usage,
            ms.is_stockout,
            ms.timestamp,
            w.temperature,
            w.humidity,
            w.pressure,
            w.weather_main,
            w.wind_speed
        FROM medication_stock ms
        LEFT JOIN weather_data w ON date(ms.timestamp) = date(w.timestamp)
        WHERE ms.timestamp IS NOT NULL
        """
        df = pd.read_sql(query, self.engine)

        #feature enginnering 
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['days_of_week'] = df['timestamp'].dt.dayofweek
        df['is_weekend'] = df['days_of_week'].isin([5,6]).astype(int)
        df['month'] = df['timestamp'].dt.month

        #Encoding categorical variables 
        df = pd.get_dummies(df, columns = ['medication_name', 'weather_main'], drop_first = True)
        #Defining features and target 
        exclude_columns = ['timestamp', 'is_stockout']
        self.feature_columns = [col for col in df.columns if col not in exclude_columns]

        x = df[self.feature_columns]
        y = df['is_stockout']

        return x, y
    
    #using train test split to train model 
    def train_model(self):
        print("Training prediction model...")
        x, y = self.prepare_training_data()

        #splitting data
        x_train, x_test, y_train, y_test = train_test_split(x, y, test_size= 0.2, random_state=42)

        #training model
        self.model = RandomForestClassifier(n_estimators = 100, random_state=42, class_weight='balanced')
        self.model.fit(x_train, y_train)

        #Evaluating
        y_pred = self.model.predict(x_test)
        accuracy = accuracy_score(y_test, y_pred)

        print(f"Model trained with accuracy of {accuracy:.3f}")
        print(f"\nClassification Report: ")
        print(classification_report(y_test, y_pred))

        #Saving model
        joblib.dump(self.model, 'stockout_predictor.joblib')
        print("Model saved as 'stockout_predictor.joblib'")

        return accuracy
    
    def predict_stockouts(self, days_ahead = 7):
        #Predicting stockouts for the next n days 
        if self.model is None:
            try:
                self.model = joblib.load('stockout_predictor.joblib')
            except:
                print("No trained model found. Please train the model first")
                return None
            
        #Should use future weather forecasts and current stock levels but
        #We'll use use recent data for demonstration purposes 
        print(f"Predicting stockouts for the next {days_ahead} days...")

        #using recent data 
        x, y = self.prepare_training_data()
        recent_data = x.tail(100) #last 100 records

        predictions = self.model.predict(recent_data)
        probabilities = self.model.predict_proba(recent_data)[:, 1]#Probability of stockout

        #Creating results dataframe 
        results = pd.DataFrame({
            'clinic_id' : recent_data['clinic_id'],
            'stockout_probability': probabilities,
            'predicted_stockout':predictions
        })

        high_risk = results[results['stockout_probability'] >0.7]
        print(f"found {len(high_risk)} high risk scenarios")

        return results
    
def run_training():
    predictor = StockoutPredictor()
    accuracy = predictor.train_model()
    return accuracy

if __name__ == "__main__":
    run_training()



