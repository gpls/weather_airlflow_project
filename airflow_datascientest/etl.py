import requests
import os
from dotenv import load_dotenv
import logging
from datetime import datetime
import json
import pandas as pd
import csv
from datetime import datetime
load_dotenv()

parent_folder  = "./app/raw_files"
os.makedirs(parent_folder , exist_ok=True)

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename='etl.log'
)

# Tache 1: Extraction des données météo

def extract_weather_data(cities, date):
    date_str = date.strftime("%Y-%m-%d %H:%M:%S")
    api_key = os.getenv("KEY")

    for city in cities:
        print(city)
        url = f" https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}"

        response = requests.get(url)
        print(response.status_code)
        if response.status_code == 200:
            data = response.json()

            filename = f"{city}_{date_str}.json"
            filepath = os.path.join(parent_folder , filename)

            with open(filepath, "w") as f:
                json.dump(data, f, indent=4)

            logging.info(f"Data saved for {city} at {date_str} -> {filepath}")
            #return filepath

        else:
            logging.error(f"Failed API for {city} - status {response.status_code}")
            raise Exception(f"API error: {response.status_code}")
extract_weather_data(['paris', 'london', 'new york'], datetime.now())

# Tache 2: Transformation des données météo
#Transforme les fichiers JSON extraits en un fichier CSV structuré. 

def transform_data_into_csv(n_files=20, filename='data.csv'):
    
    filepath= os.path.join('./app/clean_data', filename)
    parent_directory = os.path.dirname(filepath)
    os.makedirs(parent_directory, exist_ok=True)

    print(f"Transforming data from {parent_directory} into {filename}...")
    json_path=os.path.join('./app/raw_files', "raw_files")
    json_parent=  os.path.dirname(json_path)
    files = sorted(os.listdir(json_parent), reverse=True)
    
    if n_files:
        files = files[:n_files]

    dfs = []

    for f in files:
        print(f"F = {f}")
        with open(os.path.join(json_parent, f), 'r') as file:
            #data_temp = list(csv.DictReader(file))
            data_temp= json.load(file)
            print(data_temp)
            dfs.append(
                {
                    'temperature': data_temp['main']['temp'],
                    'city': data_temp['name'],
                    'pression': data_temp['main']['pressure'],
                    'date':datetime.fromtimestamp(data_temp['dt'])
                }
            )
            
    df = pd.DataFrame(dfs)

    print('\n', df.head(10))

    df.to_csv(os.path.join('./app/clean_data', filename), index=False)
    print(len(df))
    return df


transform_data_into_csv()



# Task 3 fulldata.csv


def transform_data_into_csv_full_data(n_files=None, filename='fulldata.csv'):
    
    filepath= os.path.join('./app/clean_data', filename)
    parent_directory = os.path.dirname(filepath)
    os.makedirs(parent_directory, exist_ok=True)

    print(f"Transforming data from {parent_directory} into {filename}...")
    json_path=os.path.join('./app/raw_files', "raw_files")
    json_parent=  os.path.dirname(json_path)
    files = sorted(os.listdir(json_parent), reverse=True)
    
    if n_files:
        files = files[:n_files]

    dfs = []

    for f in files:
        print(f"F = {f}")
        with open(os.path.join(json_parent, f), 'r') as file:
            #data_temp = list(csv.DictReader(file))
            data_temp= json.load(file)
            print(data_temp)
            dfs.append(
                {
                    'temperature': data_temp['main']['temp'],
                    'city': data_temp['name'],
                    'pression': data_temp['main']['pressure'],
                    'date':datetime.fromtimestamp(data_temp['dt'])
                }
            )
            
    df = pd.DataFrame(dfs)

    print('\n', df.head(10))

    df.to_csv(os.path.join('./app/clean_data', filename), index=False)
    print(len(df))
    return df


transform_data_into_csv_full_data()