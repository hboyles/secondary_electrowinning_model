"""
plant_data.py

Takes EAF data from AIST roundup and matches each furnace to the correct EPA subgrid region.
"""
import pandas as pd
from geopy.geocoders import Nominatim
import time
import plotly.express as px
from constants import LHV_NG,NG_DENSITY,MMbtu_MJ

#read Excel file containing EAF plant data
df = pd.read_excel('2023 EAF data.xlsx', engine="openpyxl")

#Keep only useful columns for mapping
df = df[["Name", "City", "State", "Capacity","Oxygen","NG","Scrap","Alt_Iron"]]
df["NG"]=df["NG"]*NG_DENSITY*LHV_NG/MMbtu_MJ

"""
#Create location string
df["Location"] = df["City"] + ", " + df["State"]

#Get lat and long data
geolocator = Nominatim(user_agent="eaf_mapper")

def geocode(location):
    try:
        loc = geolocator.geocode(location)
        if loc:
            return loc.latitude, loc.longitude
    except:
        return None, None

# Apply geocoding
coords = []
for loc in df["Location"]:
    lat, lon = geocode(loc)
    coords.append((lat, lon))
    time.sleep(1)  # avoid rate limits

df["Latitude"] = [c[0] for c in coords]
df["Longitude"] = [c[1] for c in coords]

# Drop failed geocodes
df = df.dropna(subset=["Latitude", "Longitude"])

#create map
fig = px.scatter_geo(
    df,
    lat="Latitude",
    lon="Longitude",
    size="Capacity",
    hover_name="Name",
    hover_data={
        "City": True,
        "State": True,
        "Capacity": True
    },
    projection="albers usa"  # good for US maps
)

fig.update_layout(title="EAF Facilities by Capacity")

fig.show()
"""


