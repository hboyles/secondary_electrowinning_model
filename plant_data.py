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
from main import run_row
import numpy as np
import traceback

#read Excel file containing EAF plant data
df = pd.read_excel('nucor data.xlsx', engine="openpyxl")

#Keep only useful columns for mapping
df = df[["Name", "City", "State","Utility","Utility average industrial rate (cents/kWh)", "Capacity ('000 metric tons/year)","Oxygen (Nm3/ metric ton)","NG (Nm3/ metric ton)","Scrap %","Alt_Iron %","Power (kWh/metric ton)",
         "% MgO","% Al2O3","% SiO2","% P2O5","% S","% CaO","% TiO2","% Cr2O3","% MnO","% FeOx"]]
df["NG (Nm3/ metric ton)"]=df["NG (Nm3/ metric ton)"]*NG_DENSITY*LHV_NG/MMbtu_MJ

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
    size="Capacity ('000 metric tons/year)",
    hover_name="Name",
    hover_data={
        "City": True,
        "State": True,
        "Capacity ('000 metric tons/year)": True
    },
    projection="albers usa"  # good for US maps
)

fig.update_layout(title="EAF Facilities by Capacity")

#Assign facility locations to ReEDS model balancing area
gdf = gpd.GeoDataFrame(
    df,
    geometry=gpd.points_from_xy(df["Longitude"], df["Latitude"]),
    crs="EPSG:4326")

#Load ReEDS balancing area shape file
ba = gpd.read_file("ReEDS/shapefile/US_PCA.shp")
gdf = gdf.to_crs(ba.crs)
gdf_with_regions = gpd.sjoin(gdf, ba, how="left", predicate="within")

gdf_with_regions.to_csv('plant_results.csv', index=False)

#--------------
# baseline iron and co-products results
#--------------
gdf_with_regions_b = gdf_with_regions.copy()
gdf_with_regions_b[["Electricity adder ($/MWh)", "Emissions factor (mt/MWh)", "Baseline emissions (kg CO2e/t LS)", "Baseline LCOS ($/t LS)",
                  "Mass slag (kg/tLS)","Emissions with SCI (kg CO2e/t LS)","SCI scope 2 (tCO2e/tFe)",
                  "SCI scope 3 (tCO2e/tFe)","SCI electricity cost ($/t Fe)","SCI variable cost ($/t Fe)",
                  "SCI maintenance cost ($/t Fe)","SCI capital cost ($/t Fe)", "SCI labor cost ($/t Fe)",
                  "SCI production cost ($/t Fe)", "LCOS with SCI ($/t LS)","SCI capacity (t)",'MgO capacity (t)',
                  'CaO capacity (t)',"Emissions reduction (t CO2e/tFe)","Plant emissions reduction (t CO2e)"]] \
    = gdf_with_regions_b.apply(run_row, axis=1,scenario='Mid_Case',year=2026,re=False,co_products=True)

total_capacity = gdf_with_regions_b['SCI capacity (t)'].sum()
total_emissions_reduction = gdf_with_regions_b["Plant emissions reduction (t CO2e)"].sum()

#calculating the weighted average results across all plants
value_cols = ["Utility average industrial rate (cents/kWh)","Electricity adder ($/MWh)","Oxygen (Nm3/ metric ton)", "NG (Nm3/ metric ton)", "Scrap %","Alt_Iron %","Power (kWh/metric ton)",
              "Emissions factor (mt/MWh)"]

wavg_row = {c: np.average(gdf_with_regions_b[c], weights=gdf_with_regions_b["Capacity ('000 metric tons/year)"]) for c in value_cols}
wavg_row["Capacity ('000 metric tons/year)"] = gdf_with_regions_b["Capacity ('000 metric tons/year)"].sum()
wavg_row["Name"] = "Weighted avg"

gdf_with_regions_b = pd.concat([gdf_with_regions_b, pd.DataFrame([wavg_row])], ignore_index=True)

gdf_with_regions_b.to_excel(r'/Users/hannahboyles/Desktop/secondary_electrowinning_model/Figures/part A/baseline_roundup_results.xlsx', index=False)

#--------------
# no co_products results
#--------------
gdf_with_regions_ncp = gdf_with_regions.copy()
gdf_with_regions_ncp[["Electricity adder ($/MWh)","Emissions factor (mt/MWh)", "Baseline emissions (kg CO2e/t LS)", "Baseline LCOS ($/t LS)",
                  "Mass slag (kg/tLS)","Emissions with SCI (kg CO2e/t LS)","SCI scope 2 (tCO2e/tFe)",
                  "SCI scope 3 (tCO2e/tFe)","SCI electricity cost ($/t Fe)","SCI variable cost ($/t Fe)",
                  "SCI maintenance cost ($/t Fe)","SCI capital cost ($/t Fe)", "SCI labor cost ($/t Fe)",
                  "SCI production cost ($/t Fe)","LCOS with SCI ($/t LS)","SCI capacity (t)",'MgO capacity (t)',
                  'CaO capacity (t)',"Emissions reduction (t CO2e/tFe)","Plant emissions reduction (t CO2e)"]] \
    = gdf_with_regions_ncp.apply(run_row, axis=1,scenario='Mid_Case',year=2026,re=False,co_products=False)

wavg_row = {c: np.average(gdf_with_regions_ncp[c], weights=gdf_with_regions_ncp["Capacity ('000 metric tons/year)"]) for c in value_cols}
wavg_row["Capacity ('000 metric tons/year)"] = gdf_with_regions_ncp["Capacity ('000 metric tons/year)"].sum()
wavg_row["Name"] = "Weighted avg"

gdf_with_regions_ncp = pd.concat([gdf_with_regions_ncp, pd.DataFrame([wavg_row])], ignore_index=True)

gdf_with_regions_ncp.to_excel(r'/Users/hannahboyles/Desktop/secondary_electrowinning_model/Figures/part A/no_coproducts_roundup_results.xlsx', index=False)


#--------------
# 95% decarbonization by 2050
#--------------
gdf_with_regions_95 = gdf_with_regions.copy()
gdf_with_regions_95[["Electricity adder ($/MWh)","Emissions factor (mt/MWh)", "Baseline emissions (kg CO2e/t LS)", "Baseline LCOS ($/t LS)",
                  "Mass slag (kg/tLS)","Emissions with SCI (kg CO2e/t LS)","SCI scope 2 (tCO2e/tFe)",
                  "SCI scope 3 (tCO2e/tFe)","SCI electricity cost ($/t Fe)","SCI variable cost ($/t Fe)",
                  "SCI maintenance cost ($/t Fe)","SCI capital cost ($/t Fe)", "SCI labor cost ($/t Fe)",
                  "SCI production cost ($/t Fe)","LCOS with SCI ($/t LS)","SCI capacity (t)",'MgO capacity (t)',
                  'CaO capacity (t)',"Emissions reduction (t CO2e/tFe)","Plant emissions reduction (t CO2e)"]] \
    = gdf_with_regions_95.apply(run_row, axis=1,scenario='Mid_Case_95by2050',year=2050,re=False,co_products=True)

wavg_row = {c: np.average(gdf_with_regions_95[c], weights=gdf_with_regions_95["Capacity ('000 metric tons/year)"]) for c in value_cols}
wavg_row["Capacity ('000 metric tons/year)"] = gdf_with_regions_95["Capacity ('000 metric tons/year)"].sum()
wavg_row["Name"] = "Weighted avg"

gdf_with_regions_95 = pd.concat([gdf_with_regions_95, pd.DataFrame([wavg_row])], ignore_index=True)

gdf_with_regions_95.to_excel(r'/Users/hannahboyles/Desktop/secondary_electrowinning_model/Figures/part A/95_roundup_results.xlsx', index=False)

#--------------
# 100% decarbonization by 2035 Decarb100by2035
#--------------
gdf_with_regions_100_2035 = gdf_with_regions.copy()
gdf_with_regions_100_2035[["Electricity adder ($/MWh)","Emissions factor (mt/MWh)", "Baseline emissions (kg CO2e/t LS)", "Baseline LCOS ($/t LS)",
                  "Mass slag (kg/tLS)","Emissions with SCI (kg CO2e/t LS)","SCI scope 2 (tCO2e/tFe)",
                  "SCI scope 3 (tCO2e/tFe)","SCI electricity cost ($/t Fe)","SCI variable cost ($/t Fe)",
                  "SCI maintenance cost ($/t Fe)","SCI capital cost ($/t Fe)", "SCI labor cost ($/t Fe)",
                  "SCI production cost ($/t Fe)","LCOS with SCI ($/t LS)","SCI capacity (t)",'MgO capacity (t)',
                  'CaO capacity (t)',"Emissions reduction (t CO2e/tFe)","Plant emissions reduction (t CO2e)"]] \
    = gdf_with_regions_100_2035.apply(run_row, axis=1,scenario='Mid_Case_100by2035',year=2050,re=False,co_products=True)

wavg_row = {c: np.average(gdf_with_regions_100_2035[c], weights=gdf_with_regions_100_2035["Capacity ('000 metric tons/year)"]) for c in value_cols}
wavg_row["Capacity ('000 metric tons/year)"] = gdf_with_regions_100_2035["Capacity ('000 metric tons/year)"].sum()
wavg_row["Name"] = "Weighted avg"

gdf_with_regions_100_2035 = pd.concat([gdf_with_regions_100_2035, pd.DataFrame([wavg_row])], ignore_index=True)

gdf_with_regions_100_2035.to_excel(r'/Users/hannahboyles/Desktop/secondary_electrowinning_model/Figures/part A/100_2035_roundup_results.xlsx', index=False)


results = {"baseline":gdf_with_regions_b,"no-coproducts":gdf_with_regions_ncp,"95 % by 2050":gdf_with_regions_95,"100 % by 2035":gdf_with_regions_100_2035}

# Map with emissions and capacity results
teal = "#2A9D8F"

# --------------------------------------------------
# Bin capacity so plotly can auto-generate a legend
# --------------------------------------------------
df["Capacity_bin"] = pd.cut(
    df["Capacity ('000 metric tons/year)"],
    bins=[0, 500, 1000, 1500, 2000, float("inf")],
    labels=["<0.5M", "0.5–1M", "1–1.5M", "1.5–2M", ">2M"]
)

# Map with emissions and capacity results
fig2 = px.scatter_geo(
    df,
    lat="Latitude",
    lon="Longitude",
    size="Capacity ('000 metric tons/year)",
    color="Capacity_bin",
    hover_name="Name",
    hover_data={
        "City": True,
        "State": True,
        "Capacity ('000 metric tons/year)": True
    },
    projection="albers usa",
    color_discrete_sequence=px.colors.sequential.Teal,
    category_orders={"Capacity_bin": ["<0.5M", "0.5–1M", "1–1.5M", "1.5–2M", ">2M"]}  # keeps legend ordered correctly
)

fig2.update_geos(
    domain=dict(
        x=[0, 0.70],
        y=[0, 1]
    )
)

# --------------------------------------------------
# Format the map
# --------------------------------------------------

fig2.update_layout(
    title=" ",
    width=1400,
    height=800,
    margin=dict(
        l=20,
        r=300,
        t=70,
        b=20
    ),
    paper_bgcolor="white",
    plot_bgcolor="white",
    showlegend=True,
    legend=dict(
        title="Capacity",
        x=0.72,       # positions legend in the right margin you already carved out
        y=0.9,
        xanchor="left"
    )
)

# --------------------------------------------------
# Format the map
# --------------------------------------------------

fig2.update_layout(
    title="EAF Facilities by Capacity",

    # Make room on the right for the callout boxes
    width=1400,
    height=800,

    margin=dict(
        l=20,
        r=300,
        t=70,
        b=20
    ),

    paper_bgcolor="white",
    plot_bgcolor="white"
)


fig2.add_annotation(
    x=1.0,
    y=0.52,
    xref="paper",
    yref="paper",

    text=(
        # -------------------------------
        # Capacity
        # -------------------------------
        "<b>TOTAL IRONMAKING CAPACITY</b>"
        "<br><br>"
        f"<span style='font-size:32px; color:{teal}'><b>"
        f"{total_capacity:,.2f}"
        f"</b></span>"
        "<br>"
        "<span style='font-size:16px'>t Fe/yr</span>"

        # Smaller gap between sections
        "<br><br>"

        # -------------------------------
        # Emissions
        # -------------------------------
        "<b>EMISSIONS REDUCTION POTENTIAL</b>"
        "<br><br>"
        f"<span style='font-size:32px; color:{teal}'><b>"
        f"{total_emissions_reduction:,.2f}"
        f"</b></span>"
        "<br>"
        "<span style='font-size:16px'>t CO₂/yr</span>"
    ),

    showarrow=False,

    width=350,

    bgcolor='white',
    bordercolor='rgb(0,88,107)',
    borderwidth=2,
    borderpad=25,

    font=dict(
        size=16,
        color='rgb(0,88,107)'
    ),

    align="center"
)

fig2.add_annotation(
    x=0.74,
    y=0.52,
    xref="paper",
    yref="paper",

    ax=-250,
    ay=0,
    axref="pixel",
    ayref="pixel",

    text="",

    showarrow=True,
    arrowhead=2,
    arrowsize=1.5,
    arrowwidth=3,
    arrowcolor='rgb(0,88,107)'
)

fig2.update_layout(
    width=1600,
    height=800,
    margin=dict(
        l=20,
        r=30,
        t=70,
        b=20
    ),
    paper_bgcolor="white",
    plot_bgcolor="white"
)

"""fig2.update_geos(
    domain=dict(x=[0, 0.70], y=[0, 1]),

    # State boundaries
    showsubunits=True,
    subunitcolor="#222222",      # or "#222222" for a slightly softer dark
    subunitwidth=2,

    # Country outline
    showcountries=True,
    countrycolor="black",
    countrywidth=2,

    # Coastlines (outer edge of the land)
    showcoastlines=True,
    coastlinecolor="black",
    coastlinewidth=2
)
"""

fig2.update_geos(
    domain=dict(x=[0, 0.70], y=[0, 1]),

    showland=True,
    landcolor="#BFBFBF",       # medium gray; go darker (e.g. "#8C8C8C") for more contrast

    # Optional: keep the outlines and water consistent
    showlakes=True,
    lakecolor="white",
    showsubunits=True,
    subunitcolor="white",      # light state lines read well on a darker fill
    subunitwidth=0.8
)

fig2.update_traces(
    marker=dict(
        opacity=1,
        line=dict(width=0.5, color="white")   # optional thin outline to separate overlapping bubbles
    )
)
fig2.show()
fig2.write_image("Figures/part A/map.pdf")