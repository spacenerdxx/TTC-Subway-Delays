
# imports 
import numpy as np
import pandas as pd
import datetime as dtpy
import string

# file paths 
path_2018 = 'Original_Data/ttc-subway-delay-2018.xlsx'
path_2019 = 'Original_Data/ttc-subway-delay-2019.xlsx'
path_2020 = 'Original_Data/ttc-subway-delay-2020.xlsx'
path_2021 = 'Original_Data/ttc-subway-delay-2021.xlsx'
path_2022 = 'Original_Data/ttc-subway-delay-2022.xlsx'
path_2023 = 'Original_Data/ttc-subway-delay-2023.xlsx'
path_2024 = 'Original_Data/ttc-subway-delay-2024.xlsx'

path_list = [path_2018, path_2019, path_2020, path_2021, path_2022, path_2023, path_2024]
data_list = []

# combine all sheets in an excel files into one table 
for path in path_list:
    all_sheets = pd.read_excel(path, sheet_name=None)
    data_list.append(pd.concat(all_sheets.values(), ignore_index=True))

# merge data from 2018-2024 into one DataFrame
subway_data = pd.concat(data_list, ignore_index=True)

# renaming column names
subway_data.rename(columns={'Day': 'Day of Week'}, inplace=True)

# creating columns for year, month, day, hour, and minute
subway_data['Year'] = subway_data['Date'].dt.year
subway_data['Month'] = subway_data['Date'].dt.month
subway_data['Day'] = subway_data['Date'].dt.day

subway_data[['Hour', 'Minute']] = subway_data['Time'].str.split(':', expand=True)

# remove rows where Min Delay is 0 - Min Delay=0 means there is no significant delay to subway service
subway_data.drop(subway_data[subway_data['Min Delay']<1].index, inplace=True)

# setting values in 'Bound' col as 'N', 'S', 'E', 'W', or np.nan
subway_data['Bound'] = subway_data['Bound'].replace(['5', 'B', '0'], np.nan)

# there is 1 instance where 'Line'='YU/BD' and 'Station'='KING STATION' meaning that this delay is for Line1 
subway_data[subway_data['Line']=='YU/BD']
subway_data['Line'] = subway_data['Line'].replace('YU/BD', 'YU')

# replacing with 'BD' and 'YU' for consistency
subway_data['Line'] = subway_data['Line'].replace('BD LINE 2', 'BD')
subway_data['Line'] = subway_data['Line'].replace('YUS', 'YU')

# replacing values in 'Line' based on station name
subway_data['Line'] = subway_data['Line'].replace('77 SWANSEA', 'BD')
subway_data['Line'] = subway_data['Line'].replace('109 RANEE', 'YU')
subway_data['Line'] = subway_data['Line'].replace('20 CLIFFSIDE', 'BD')

# replacing with full line name
subway_data['Line'] = subway_data['Line'].replace({'YU': 'Yonge-University Line', 'BD': 'Bloor-Danforth Line', 
                                                   'SHP': 'Sheppard Line', 'SRT': 'Scarborough RT Line'})

# filling in missing line names 
subway_data.loc[12652, 'Line'] = 'Bloor-Danforth Line'
subway_data.loc[55236, 'Line'] = 'Yonge-University Line'
subway_data.loc[56945, 'Line'] = 'Yonge-University Line'
subway_data.loc[68014, 'Line'] = 'Yonge-University Line'
subway_data.loc[72790, 'Line'] = 'Scarborough RT Line'
subway_data.loc[77862, 'Line'] = 'Sheppard Line'

station_names = ['VAUGHAN METROPOLITAN CENTRE', 'HIGHWAY 407', 'PIONEER VILLAGE', 'YORK UNIVERSITY', 'FINCH WEST', 'DOWNSVIEW PARK', 
                 'SHEPPARD WEST', 'WILSON', 'YORKDALE', 'LAWRENCE WEST', 'GLENCAIRN', 'EGLINTON WEST', 'ST CLAIR WEST', 'DUPONT', 
                 'SPADINA', 'ST GEORGE', 'MUSEUM', 'QUEENS PARK', 'ST PATRICK', 'OSGOODE', 'ST ANDREW', 'UNION', 'KING', 'QUEEN', 
                 'DUNDAS', 'COLLEGE', 'WELLESLEY', 'BLOOR YONGE', 'ROSEDALE', 'SUMMERHILL', 'ST CLAIR', 'DAVISVILLE', 'EGLINTON', 
                 'LAWRENCE', 'YORK MILLS', 'SHEPPARD YONGE', 'NORTH YORK CENTRE', 'FINCH', 'BAYVIEW', 'BESSARION', 'LESLIE', 
                 'DON MILLS', 'KIPLING', 'ISLINGTON', 'ROYAL YORK', 'OLD MILL', 'JANE', 'RUNNYMEDE', 'HIGH PARK', 'KEELE', 
                 'DUNDAS WEST', 'LANSDOWNE', 'DUFFERIN', 'OSSINGTON', 'CHRISTIE', 'BATHURST', 'BAY', 'SHERBOURNE', 'CASTLE FRANK', 
                 'BROADVIEW', 'CHESTER', 'PAPE', 'DONLANDS', 'GREENWOOD', 'COXWELL', 'WOODBINE', 'MAIN STREET', 'VICTORIA PARK', 
                 'WARDEN', 'KENNEDY', 'LAWRENCE EAST', 'ELLESMERE', 'SCARBOROUGH CENTRE', 'MIDLAND', 'MCCOWAN']

# removes any mention of STATION and any variations in its spellings
subway_data['Station'] = subway_data['Station'].replace(r'\bSTA\w*', '', regex=True)

# standardizing names
subway_data['Station'] = subway_data['Station'].replace(r'\bSHEPPARD-YONGE\b|\bYONGE - SHEPPARD\b|\bSHEPPARD- YONGE\b|\bSHEPPARD - YONGE\b|\bYONGE AND SHEPPARD\b|\bSHEPPARD YONGE\b', 'SHEPPARDYONGE', regex=True)
subway_data['Station'] = subway_data['Station'].replace(r'\bYONGE AND BLOOR\b|\bBLOOR YONGE\b', 'BLOORYONGE', regex=True)

# take first station mentioned 
subway_data['Station'] = subway_data['Station'].str.split(r'-').str[0]
subway_data['Station'] = subway_data['Station'].str.split(r'\bTO\b').str[0]
subway_data['Station'] = subway_data['Station'].str.split(r'\bAND\b').str[0]

# removes remaining punctuation
subway_data['Station'] = subway_data['Station'].str.translate(str.maketrans('', '', string.punctuation)) 

# incorrect spelling or spacing
subway_data['Station'] = subway_data['Station'].replace({r'\bCTR\b': 'CENTRE', 
                                                         r'\bSHP\b': 'SHEPPARD', 
                                                         r'\bSHEP\b': 'SHEPPARD', 
                                                         r'\bSHEPPARDYONGE\b': 'SHEPPARD YONGE', 
                                                         r'\bYUSBDSHEPPARD\b': "SHEPPARD",
                                                         r'\bYONGE SHEPPARD\b': 'SHEPPARD YONGE',
                                                         r'\bYOUNGE\b': 'YONGE', 
                                                         r'\bBLOORYONGE\b': 'BLOOR YONGE',
                                                         r'\bBLOOR\b': 'BLOOR YONGE', 
                                                         r'\bYONGE BD\b': 'BLOOR YONGE',
                                                         r'\bVMC\b': 'VAUGHAN METROPOLITAN CENTRE',
                                                         r'\bMC\b': 'METROPOLITAN CENTRE',
                                                         r'\bSPAD\b': 'SPADINA',
                                                         r'\bYONGEUNIVERSITYSPADI\b': 'SPADINA', 
                                                         r'\bSCARB\b': 'SCARBOROUGH', 
                                                         r'\bBESSARIAN\b': 'BESSARION', 
                                                         r'\bBATHUSRT\b': 'BATHURST', 
                                                         r'\bFICNH\b': 'FINCH',
                                                         r'\bMC COWAN\b': 'MCCOWAN', 
                                                         r'\bLAWERENCE\b': 'LAWRENCE', 
                                                         r'\bDOWNVIEW\b': 'DOWNSVIEW', 
                                                         r'\bGLENCARIN\b': 'GLENCAIRN', 
                                                         r'\bEGLINT\b': 'EGLINTON', 
                                                         r'\bMAIN\b': 'MAIN STREET',
                                                         r'\bISLINTON\b': 'ISLINGTON',
                                                         r'\bBATHUST\b': 'BATHURST', 
                                                         r'\bCHRSTIE\b': 'CHRISTIE', 
                                                         r'\bWISLON\b': 'WILSON'},
                                                         regex=True)

# full line closures
subway_data['Station'] = np.where(subway_data['Station'].str.contains('LINE'), 'CLOSURE', subway_data['Station'])
subway_data['Station'] = np.where(subway_data['Station'].str.contains('SCARBOROUGH RAPID TRAN'), 'CLOSURE', subway_data['Station'])
subway_data['Station'] = np.where(subway_data['Station'].str.contains('SCARBORUGH RAPID TRANS'), 'CLOSURE', subway_data['Station'])
subway_data['Station'] = np.where(subway_data['Station'].str.contains('YONGE UNIVERSITY'), 'CLOSURE', subway_data['Station'])
subway_data['Station'] = np.where(subway_data['Station'].str.contains('SCARBOROUGH RT'), 'CLOSURE', subway_data['Station'])
subway_data['Station'] = np.where(subway_data['Station'].str.contains('YONGE UNIVERSITY SPADINA'), 'CLOSURE', subway_data['Station'])

# removing words 
subway_data['Station'] = subway_data['Station'].replace(r'\bMIG\w*', '', regex=True)
subway_data['Station'] = subway_data['Station'].replace(r'\bHOST\w*', '', regex=True)
subway_data['Station'] = subway_data['Station'].replace(r'\bAPP\w*', '', regex=True)
subway_data['Station'] = subway_data['Station'].replace(r'\bLEAV\w*', '', regex=True)
subway_data['Station'] = subway_data['Station'].replace(r'\bBUILD\w*|\bBUID\b|\bTOWARD\w*', '', regex=True)
subway_data['Station'] = subway_data['Station'].replace(r'\bSOUTH\b|\bNORTH\b|\bSATION\b', '', regex=True)
subway_data['Station'] = subway_data['Station'].replace(r'\bCENTRE TRAC\b|\bCENTRE TRACK\b|\bCENTER TRAC\b|\bTRACK\b|\bSUBWAY\b|\bSUBWA\b|\bHOLSER\b|\bHOSLTER\b', '', regex=True)
subway_data['Station'] = subway_data['Station'].replace(r'\bYARD\b|\bPORTAL\b|\bWYE\b|\bPOCKET\b|\bVIA DUCT\b|\bVIADUCT\b|\bPOINT\b|\bPOI\b|\bTAIL\b|\bPSUDO\b|\bLOWER\b|\bTAIL\b|\bPLATFORM\b|\bSTN\b|\bTYSSE LINE\b|\bDANFORTH\b', '', regex=True)
subway_data['Station'] = subway_data['Station'].replace(r'\bSRT\b|\bBD\b|\bYUS\b|\bYU\b|\bOF\b|\bUP\b|\bSO\b|\bWO\b|\bAP\b|\bNO\b|\bNB\b|\bEO\b|\bPL\b', '', regex=True)
subway_data['Station'] = subway_data['Station'].replace(r'\bT\b|\bK\b|\bE\b|\bD\b|\bL\b|\bA\b|\b1\b|\b2\b', '', regex=True)

# fixing station names
subway_data['Station'] = subway_data['Station'].replace({r'\bYORK CENTRE\b': 'YORK MILLS', 
                                                         r'\bMAIN STREET STREET\b': 'MAIN STREET',
                                                         r'\bMETROPOLITAN CENTRE COWAN\b': 'MCCOWAN',
                                                         r'\bYORK MILLS CENTRE\b': 'YORK MILLS',
                                                         r'\bLAWRENCE WEST CENTRE\b': 'LAWRENCE WEST',
                                                         r'\bYONGE SHEPPARD\b': 'SHEPPARD YONGE',
                                                         r'\bUNION  KING\b': 'UNION',
                                                         r'\bALLEN RD N  EGLINTO\b': 'EGLINTON',
                                                         r'\bUNION  ST ANDR\b': 'UNION',
                                                         r'\bUNION  FROM KIN\b': 'UNION',
                                                         r'\bMUSEUM  ST GEO\b': 'UNION'},
                                                         regex=True)

# removing excess whitespace
subway_data['Station'] = subway_data['Station'].str.strip()

# fix station name for Bloor Yonge and Sheppard Yonge
condition1 = ((subway_data['Station'] == 'YONGE') &
              (subway_data['Line'] == 'Bloor-Danforth Line'))

condition2 = ((subway_data['Station'] == 'YONGE') &
              (subway_data['Line'] == 'Yonge-University Line'))

subway_data.loc[condition1, 'Station'] = 'BLOOR YONGE'
subway_data.loc[condition2, 'Station'] = 'SHEPPARD YONGE'

# ensuring each station is listed with its associated line
YUS_stations = ['VAUGHAN METROPOLITAN CENTRE', 'HIGHWAY 407', 'PIONEER VILLAGE', 'YORK UNIVERSITY', 'FINCH WEST', 'DOWNSVIEW PARK', 
                 'SHEPPARD WEST', 'WILSON', 'YORKDALE', 'LAWRENCE WEST', 'GLENCAIRN', 'EGLINTON WEST', 'ST CLAIR WEST', 'DUPONT', 
                 'MUSEUM', 'QUEENS PARK', 'ST PATRICK', 'OSGOODE', 'ST ANDREW', 'UNION', 'KING', 'QUEEN', 'DUNDAS', 'COLLEGE', 
                 'WELLESLEY', 'ROSEDALE', 'SUMMERHILL', 'ST CLAIR', 'DAVISVILLE', 'EGLINTON', 'LAWRENCE', 'YORK MILLS', 
                 'NORTH YORK CENTRE', 'FINCH']
                 
SHP_stations = ['BAYVIEW', 'BESSARION', 'LESLIE', 'DON MILLS']

BD_stations = ['KIPLING', 'ISLINGTON', 'ROYAL YORK', 'OLD MILL', 'JANE', 'RUNNYMEDE', 'HIGH PARK', 'KEELE', 
                 'DUNDAS WEST', 'LANSDOWNE', 'DUFFERIN', 'OSSINGTON', 'CHRISTIE', 'BATHURST', 'BAY', 'SHERBOURNE', 'CASTLE FRANK', 
                 'BROADVIEW', 'CHESTER', 'PAPE', 'DONLANDS', 'GREENWOOD', 'COXWELL', 'WOODBINE', 'MAIN STREET', 'VICTORIA PARK', 
                 'WARDEN']

SRT_stations = ['LAWRENCE EAST', 'ELLESMERE', 'SCARBOROUGH CENTRE', 'MIDLAND', 'MCCOWAN']

subway_data.loc[subway_data['Station'].isin(YUS_stations), 'Line'] = 'Yonge-University Line'
subway_data.loc[subway_data['Station'].isin(SHP_stations), 'Line'] = 'Sheppard Line'
subway_data.loc[subway_data['Station'].isin(BD_stations), 'Line'] = 'Bloor-Danforth Line'
subway_data.loc[subway_data['Station'].isin(SRT_stations), 'Line'] = 'Scarborough RT Line'

subway_data = subway_data[~((subway_data['Station'] == 'SPADINA') & (~subway_data['Line'].isin(['Yonge-University Line', 'Bloor-Danforth Line'])))]
subway_data = subway_data[~((subway_data['Station'] == 'ST GEORGE') & (~subway_data['Line'].isin(['Yonge-University Line', 'Bloor-Danforth Line'])))]
subway_data = subway_data[~((subway_data['Station'] == 'BLOOR YONGE') & (~subway_data['Line'].isin(['Yonge-University Line', 'Bloor-Danforth Line'])))]
subway_data = subway_data[~((subway_data['Station'] == 'SHEPPARD YONGE') & (~subway_data['Line'].isin(['Yonge-University Line', 'Sheppard Line'])))]
subway_data = subway_data[~((subway_data['Station'] == 'KENNEDY') & (~subway_data['Line'].isin(['Scarborough RT Line', 'Bloor-Danforth Line'])))]

subway_data = subway_data[subway_data['Station'].isin(station_names)].reset_index(drop=True)

# indicating the line for stations that share more than 1 line
kennedy_srt = ((subway_data['Station']=="KENNEDY") & (subway_data['Line']=="Scarborough RT Line"))
subway_data.loc[kennedy_srt, 'Station'] = "KENNEDY SRT"

kennedy_bd = ((subway_data['Station']=="KENNEDY") & (subway_data['Line']=="Bloor-Danforth Line"))
subway_data.loc[kennedy_bd, 'Station'] = "KENNEDY BD"

sheppardyonge_shp = ((subway_data['Station']=="SHEPPARD YONGE") & (subway_data['Line']=="Sheppard Line"))
subway_data.loc[sheppardyonge_shp, 'Station'] = "SHEPPARD YONGE SHP"

sheppardyonge_yus = ((subway_data['Station']=="SHEPPARD YONGE") & (subway_data['Line']=="Yonge-University Line"))
subway_data.loc[sheppardyonge_yus, 'Station'] = "SHEPPARD YONGE YUS"

spadina_bd = ((subway_data['Station']=="SPADINA") & (subway_data['Line']=="Bloor-Danforth Line"))
subway_data.loc[spadina_bd, 'Station'] = "SPADINA BD"

spadina_yus = ((subway_data['Station']=="SPADINA") & (subway_data['Line']=="Yonge-University Line"))
subway_data.loc[spadina_yus, 'Station'] = "SPADINA YUS"

stgeorge_bd = ((subway_data['Station']=="ST GEORGE") & (subway_data['Line']=="Bloor-Danforth Line"))
subway_data.loc[stgeorge_bd, 'Station'] = "ST GEORGE BD"

stgeorge_yus = ((subway_data['Station']=="ST GEORGE") & (subway_data['Line']=="Yonge-University Line"))
subway_data.loc[stgeorge_yus, 'Station'] = "ST GEORGE YUS"

blooryonge_bd = ((subway_data['Station']=="BLOOR YONGE") & (subway_data['Line']=="Bloor-Danforth Line"))
subway_data.loc[blooryonge_bd, 'Station'] = "BLOOR YONGE BD"

blooryonge_yus = ((subway_data['Station']=="BLOOR YONGE") & (subway_data['Line']=="Yonge-University Line"))
subway_data.loc[blooryonge_yus, 'Station'] = "BLOOR YONGE YUS"

# saving cleaned data as new
subway_data.to_csv('Cleaned_Data/ttc_delays.csv', index=False)