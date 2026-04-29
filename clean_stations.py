import pandas as pd

stations = pd.read_csv('Original_Data/station_locations.csv')
stations['Station'] = stations['Station'].str.upper()

stations.to_csv('Cleaned_Data/stations.csv')

