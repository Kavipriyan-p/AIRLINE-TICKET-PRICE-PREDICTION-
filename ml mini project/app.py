from flask import Flask, render_template, request, jsonify, send_file
import os
import pandas as pd
import joblib
import numpy as np
from datetime import datetime

# Initialize the Flask App
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'data'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Import the ML Pipeline class
from model.price_model import AirlinePricePredictor

# State globals
APP_METRICS = None

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        if 'file' not in request.files:
            return jsonify({'error': 'No file part'})
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No selected file'})
            
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], 'uploaded_flight_data.csv')
        file.save(file_path)
        return jsonify({'message': 'File successfully uploaded!', 'path': file_path})
        
    return render_template('upload.html')

@app.route('/train', methods=['POST'])
def train():
    global APP_METRICS
    data_path = request.json.get('data_path', 'data/flight_data.csv')
    if not os.path.exists(data_path):
        return jsonify({'error': 'Data file not found. Please upload or run generate script.'}), 404
        
    try:
        predictor = AirlinePricePredictor(data_path)
        result = predictor.train_models()
        APP_METRICS = result['metrics']
        return jsonify({'message': 'Models trained successfully!', 'metrics': result['metrics']})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html', metrics=APP_METRICS)

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if request.method == 'GET':
        return render_template('predict.html')
        
    try:
        # Load models and column architecture
        model = joblib.load('model/rf_model.pkl') # Using RF as it generally gives better accuracy
        features = joblib.load('model/columns.pkl')
        
        # Get JSON data
        data = request.json
        
        # Parse inputs
        date_str = data['date'] # Format: YYYY-MM-DD
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        journey_day = dt.day
        journey_month = dt.month
        
        dep_time = data['dep_time']
        dep_hour = int(dep_time.split(':')[0])
        dep_min = int(dep_time.split(':')[1])
        
        duration = int(data['duration']) # Should be in minutes from frontend
        stops = int(data['stops'])
        
        # Create input array initialized with 0
        X_test = np.zeros(len(features))
        
        # Assign direct features
        if 'Journey_Day' in features: X_test[features.index('Journey_Day')] = journey_day
        if 'Journey_Month' in features: X_test[features.index('Journey_Month')] = journey_month
        if 'Dep_Hour' in features: X_test[features.index('Dep_Hour')] = dep_hour
        if 'Dep_Min' in features: X_test[features.index('Dep_Min')] = dep_min
        if 'Duration_mins' in features: X_test[features.index('Duration_mins')] = duration
        if 'Total_Stops' in features: X_test[features.index('Total_Stops')] = stops
        
        # Assign categorical combinations
        airline = data['airline']
        source = data['source']
        destination = data['destination']
        
        if airline in features:
            X_test[features.index(airline)] = 1
        if source in features:
            X_test[features.index(source)] = 1
        if destination in features:
            X_test[features.index(destination)] = 1
            
        prediction = model.predict([X_test])[0]
        
        return jsonify({
            'success': True,
            'price': round(prediction, 0)
        })
    except FileNotFoundError:
        return jsonify({'success': False, 'error': 'Models not trained yet. Please train models first.'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
