"""
plant_data.py

Takes EAF data from AIST roundup and matches each furnace to the correct EPA subgrid region.
"""
import pandas as pd
from geopy.geocoders import Nominatim
import time
import plotly.express as px
from constants import LHV_NG,NG_DENSITY,MMbtu_MJ
import geopandas as gpd
from shapely.geometry import Point

#read Excel file containing EAF plant data
df = pd.read_excel('nucor data.xlsx', engine="openpyxl")

#Keep only useful columns for mapping
df = df[["Name", "City", "State", "Capacity","Oxygen","NG","Scrap","Alt_Iron","Power",
         "% MgO","% Al2O3","% SiO2","% P2O5","% S","% CaO","% TiO2","% Cr2O3","% MnO","% FeOx"]]
df["NG"]=df["NG"]*NG_DENSITY*LHV_NG/MMbtu_MJ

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

#fig.show()

#Assign facility locations to EPA subgrid regions

gdf = gpd.GeoDataFrame(
    df,
    geometry=gpd.points_from_xy(df["Longitude"], df["Latitude"]),
    crs="EPSG:4326")

#Load eGRID region shape file
egrid = gpd.read_file("egrid2023_subregions/eGRID2023_Subregions.shp")
gdf = gdf.to_crs(egrid.crs)
gdf_with_regions = gpd.sjoin(gdf, egrid, how="left", predicate="within")

gdf_with_regions.to_csv('plant_results.csv', index=False)



