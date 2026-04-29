import pandas as pd

# loading csv file
code_descriptors = pd.read_csv('Data/code-descriptions.csv')

# cleaning/removing â characters 
code_descriptors.loc[39, 'DESCRIPTION'] = 'DELAY OVER 90 MIN. RE: WEATHER OR MAJOR EVENT'
code_descriptors['DESCRIPTION'] = code_descriptors['DESCRIPTION'].str.replace('â', ':')

# saving file as new
code_descriptors.to_csv('Cleaned_Data/clean_descriptions.csv', index=False)
