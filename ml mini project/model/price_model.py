import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import matplotlib
matplotlib.use('Agg') # for headless environments
import matplotlib.pyplot as plt
import seaborn as sns
import os

class AirlinePricePredictor:
    def __init__(self, data_path):
        self.data_path = data_path
        self.model_lr = None
        self.model_rf = None
        self.features_columns = None
        os.makedirs('model', exist_ok=True)
        os.makedirs('static/visualizations', exist_ok=True)
        
    def _preprocess_data(self, df):
        df.dropna(inplace=True)
        
        # Drop unwanted columns
        if 'Route' in df.columns:
            df.drop(['Route'], axis=1, inplace=True)
        if 'Additional_Info' in df.columns:
            df.drop(['Additional_Info'], axis=1, inplace=True)
            
        # Parse Dates
        df['Journey_Day'] = pd.to_datetime(df.Date_of_Journey, format="%d/%m/%Y").dt.day
        df['Journey_Month'] = pd.to_datetime(df.Date_of_Journey, format="%d/%m/%Y").dt.month
        df.drop(["Date_of_Journey"], axis=1, inplace=True)
        
        # Parse Times
        df['Dep_Hour'] = pd.to_datetime(df['Dep_Time'], format="mixed").dt.hour
        df['Dep_Min'] = pd.to_datetime(df['Dep_Time'], format="mixed").dt.minute
        df.drop(["Dep_Time"], axis=1, inplace=True)
        
        df['Arrival_Hour'] = pd.to_datetime(df['Arrival_Time'], format="mixed").dt.hour
        df['Arrival_Min'] = pd.to_datetime(df['Arrival_Time'], format="mixed").dt.minute
        df.drop(["Arrival_Time"], axis=1, inplace=True)
        
        # Parse Duration
        duration_mins = []
        for d in df['Duration']:
            parts = d.split()
            h = 0
            m = 0
            for p in parts:
                if 'h' in p:
                    h = int(p.replace('h', ''))
                elif 'm' in p:
                    m = int(p.replace('m', ''))
            duration_mins.append(h * 60 + m)
        df['Duration_mins'] = duration_mins
        df.drop(["Duration"], axis=1, inplace=True)
        
        # Total Stops
        df['Total_Stops'].replace({"non-stop": 0, "1 stop": 1, "2 stops": 2, "3 stops": 3, "4 stops": 4}, inplace=True)
        
        # One-Hot Encoding
        Airline = pd.get_dummies(df[['Airline']], drop_first=True).astype(int)
        Source = pd.get_dummies(df[['Source']], drop_first=True).astype(int)
        Destination = pd.get_dummies(df[['Destination']], drop_first=True).astype(int)
        
        df = pd.concat([df, Airline, Source, Destination], axis=1)
        df.drop(["Airline", "Source", "Destination"], axis=1, inplace=True)
        
        return df

    def train_models(self):
        print(f"Loading data from {self.data_path}")
        df = pd.read_csv(self.data_path)
        
        # Perform initial EDA for dashboard (use original dataframe before preprocessing)
        self._generate_eda_visualizations(df.copy())
        
        processed_df = self._preprocess_data(df)
        
        X = processed_df.drop('Price', axis=1)
        y = processed_df['Price']
        
        self.features_columns = X.columns.tolist()
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # 1. Multiple Linear Regression
        self.model_lr = LinearRegression()
        self.model_lr.fit(X_train, y_train)
        y_pred_lr = self.model_lr.predict(X_test)
        
        metrics_lr = {
            'MAE': round(mean_absolute_error(y_test, y_pred_lr), 2),
            'MSE': round(mean_squared_error(y_test, y_pred_lr), 2),
            'RMSE': round(np.sqrt(mean_squared_error(y_test, y_pred_lr)), 2),
            'R2': round(r2_score(y_test, y_pred_lr), 4)
        }
        
        # 2. Random Forest Regressor (For Bonus Comparison)
        self.model_rf = RandomForestRegressor(n_estimators=100, random_state=42)
        self.model_rf.fit(X_train, y_train)
        y_pred_rf = self.model_rf.predict(X_test)
        
        metrics_rf = {
            'MAE': round(mean_absolute_error(y_test, y_pred_rf), 2),
            'MSE': round(mean_squared_error(y_test, y_pred_rf), 2),
            'RMSE': round(np.sqrt(mean_squared_error(y_test, y_pred_rf)), 2),
            'R2': round(r2_score(y_test, y_pred_rf), 4)
        }
        
        # Save models natively
        joblib.dump(self.model_lr, 'model/linear_model.pkl')
        joblib.dump(self.model_rf, 'model/rf_model.pkl')
        joblib.dump(self.features_columns, 'model/columns.pkl')
        
        self._plot_feature_importance(self.model_rf, self.features_columns)
        
        return {
            'metrics': {'linear': metrics_lr, 'random_forest': metrics_rf},
            'status': 'success'
        }

    def _generate_eda_visualizations(self, df):
        # 1. Price Distribution
        plt.figure(figsize=(10, 6))
        sns.histplot(df['Price'], kde=True, bins=50, color='skyblue')
        plt.title("Distribution of Ticket Prices", fontsize=16)
        plt.xlabel("Price (INR)", fontsize=14)
        plt.ylabel("Frequency", fontsize=14)
        plt.tight_layout()
        plt.savefig("static/visualizations/price_dist.png", dpi=300, bbox_inches='tight')
        plt.close()

        # 2. Airline vs Price
        plt.figure(figsize=(12, 6))
        sns.boxplot(x='Airline', y='Price', data=df, palette='viridis')
        plt.title("Price Distribution across Airlines", fontsize=16)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig("static/visualizations/airline_vs_price.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        # 3. Total Stops vs Price
        plt.figure(figsize=(8, 5))
        sns.boxplot(x='Total_Stops', y='Price', data=df, palette='magma')
            
        plt.title("Stops vs Ticket Price", fontsize=16)
        plt.tight_layout()
        plt.savefig("static/visualizations/stops_vs_price.png", dpi=300, bbox_inches='tight')
        plt.close()

    def _plot_feature_importance(self, model, columns):
        plt.figure(figsize=(12, 8))
        importances = model.feature_importances_
        indices = np.argsort(importances)[-15:]  # Top 15 features
        
        plt.title('Top Feature Importances (Random Forest)', fontsize=16)
        plt.barh(range(len(indices)), importances[indices], color='b', align='center')
        plt.yticks(range(len(indices)), [columns[i] for i in indices])
        plt.xlabel('Relative Importance')
        plt.tight_layout()
        plt.savefig("static/visualizations/feature_importance.png", dpi=300)
        plt.close()
