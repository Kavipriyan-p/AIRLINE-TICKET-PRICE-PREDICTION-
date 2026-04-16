import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

def generate_flight_data(num_samples=2000):
    airlines = ['IndiGo', 'Air India', 'Jet Airways', 'SpiceJet', 'Multiple carriers', 'GoAir', 'Vistara', 'Air Asia']
    sources = ['Bangalore', 'Kolkata', 'Delhi', 'Chennai', 'Mumbai']
    destinations = ['New Delhi', 'Bangalore', 'Cochin', 'Kolkata', 'Delhi', 'Hyderabad']
    
    data = []
    
    start_date = datetime(2023, 1, 1)
    end_date = datetime(2023, 12, 31)
    
    for i in range(num_samples):
        airline = random.choice(airlines)
        source = random.choice(sources)
        dest = random.choice(destinations)
        while source == dest:
            dest = random.choice(destinations)
            
        random_days = random.randint(0, (end_date - start_date).days)
        journey_date = start_date + timedelta(days=random_days)
        
        dep_hour = random.randint(0, 23)
        dep_minute = random.choice([0, 15, 30, 45])
        
        # Flight duration: min 1h, max 24h depending on stops
        stops = random.choice([0, 1, 2, 3])
        if stops == 0:
            duration_mins = random.randint(60, 180)
            stops_str = 'non-stop'
        elif stops == 1:
            duration_mins = random.randint(180, 600)
            stops_str = '1 stop'
        elif stops == 2:
            duration_mins = random.randint(600, 1200)
            stops_str = '2 stops'
        else:
            duration_mins = random.randint(1200, 1800)
            stops_str = '3 stops'
            
        dur_hours = duration_mins // 60
        dur_mins = duration_mins % 60
        duration_str = f"{dur_hours}h {dur_mins}m"
        
        arr_date = journey_date + timedelta(minutes=dep_hour*60 + dep_minute + duration_mins)
        
        dep_time_str = f"{dep_hour:02d}:{dep_minute:02d}"
        arr_time_str = f"{arr_date.hour:02d}:{arr_date.minute:02d}"
        
        date_of_journey = journey_date.strftime("%d/%m/%Y")
        
        # Base price formula (purely synthetic) + noise
        # Air India / Jet Airways usually more expensive
        multiplier = 1.0
        if airline in ['Jet Airways', 'Multiple carriers', 'Vistara']:
            multiplier = 1.4
        elif airline in ['IndiGo', 'SpiceJet', 'Air Asia', 'GoAir']:
            multiplier = 0.8
            
        stops_cost = stops * 1500
        duration_cost = duration_mins * 10
        base_fare = 2000
        
        noise = random.randint(-1500, 2500)
        
        price = int((base_fare + duration_cost + stops_cost) * multiplier) + noise
        price = max(1500, price) # minimum price
        
        data.append({
            'Airline': airline,
            'Date_of_Journey': date_of_journey,
            'Source': source,
            'Destination': dest,
            'Route': 'SYNTHETIC_ROUTE',
            'Dep_Time': dep_time_str,
            'Arrival_Time': arr_time_str,
            'Duration': duration_str,
            'Total_Stops': stops_str,
            'Additional_Info': 'No info',
            'Price': price
        })

    df = pd.DataFrame(data)
    
    # Save to data directory
    os.makedirs('data', exist_ok=True)
    df.to_csv('data/flight_data.csv', index=False)
    print("Generated synthetic flight dataset at data/flight_data.csv")

if __name__ == "__main__":
    generate_flight_data()
