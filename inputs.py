"""
inputs.py
This module contains default values for user-defined inputs and assumptions for the steel plant model.
"""
from constants import CEPCI, PPI
import pandas as pd

# -----------------------------
# DCF
# -----------------------------
discount_rate = 0.0
operational_costs = {'Slag':0,
                     #(https://www.chemanalyst.com/Pricing-data/sodium-sulphate-1480)
                     'Salt':216,
                     #(https://www.chemanalyst.com/Pricing-data/caustic-soda-3#:~:text=Caustic%20Soda%20Price%20in%20North,imports%20and%20restrained%20industrial%20restocking.)
                     'Sodium Hydroxide':570,
                     #https://doi.org/10.1021/acssuschemeng.1c01846
                     'Deionized water':0.002,
                     #$/MWh Industrial average:https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_6_a
                     'Electricity':91.7,
                     #Mean steelworker salary in the U.S. (U.S. Bureau of Labor Statistics, 2023)
                     'Annual mean wage':64800,
                     'Hourly mean wage':31.15,
                     #$/NM^3 (decarbSTEEL)
                     'Oxygen':0.15*PPI['2025']/PPI['2018'],
                     #$/MMBtu (https://www.eia.gov/dnav/ng/hist/rngwhhdA.htm)
                     'Natural gas':3.52,
                     #$/tonne (https://www.frcglobal.com/blog/the-costs-of-producing-steel-with-electric-arc-furnaces)
                     'Electrodes':3.67*1000*PPI['2025']/PPI['2021'],
                     #$/tonne (decarbSTEEL)
                     'Pig iron':460,
                     #$/tonne https://www.sciencedirect.com/science/article/pii/S0360319913015462
                     'Scrap steel':258.4*PPI['2025']/PPI['2013'],
                     #$/tonne https://www.sciencedirect.com/science/article/pii/S0360319913015462
                     'Coal':105*PPI['2025']/PPI['2013'],
                     #$/tonne
                     'Burnt doloma':150*PPI['2025']/PPI['2022'],
                     #$/tonne
                     'Burnt lime':120*PPI['2025']/PPI['2022']}

material_prices = {'Nafion ($/m2)':763.3*CEPCI['2023']/CEPCI['2019'],'Platinum ($/g)':69,'Nickel ($/kg)':18.95, 'Carbon steel ($/kg)':1.18,
                'Carbon paper ($/m2)':59.92*CEPCI['2023']/CEPCI['2016'],'PTFE ($/kg)':14.67*CEPCI['2023']/CEPCI['2021']}
#All material prices are in 2023 USD
#Sources: Nafion and PTFE (Krishnan et al., 2023), Platinum, Nickel (Business Insider, accesses May 12, 2026),
#Carbon paper (Battelle, 2016), Carbon steel (MetalMiner, accesses May 12, 2026).

#maintenance assumptions
tank_maintenance = .04 #maintenance cost for process flow sheet as a percentage of total capital costs
cell_maintenance = .15 #cost to replace electrochemical cell components
cell_lifetime = 10 #years

# -----------------------------
# Physical inputs
# -----------------------------

Fe2_Fe3_RATIO = 3.9

#Acid/base inputs
ACID_CONC = 1.8 #M
ACID_BASICITY = 1 #mol/mol
BASE_CONC = ACID_CONC #M
BASE_ACIDITY = 2 #mol/mol
ACID = 'NaHSO4'
BASE = 'NaOH'
salt = 'Na2SO4'
EXCESS_ACID = 0.2
PERCENT_LEACHING = 0.9

#H2O reaction
M_NaHSO4 = 1.8 #Concentration of NaHSO4, M.
M_Na2SO4 = 1.8 #Concentration of Na2SO4, M.

#CaSO4 and SiO2 separation and CaSO4 dissolution
PERCENT_SEPARATION_CaSO4 = 0.95
PERCENT_SiO2_IN_CaSO4 = 0.05
EXCESS_BASE_CaSO4_DISSOLUTION = 0.1
CaOH2_PRECENT_SEPARATION = 1

#precipitation
PERCENT_PRECIPITATION = 1
PERCENT_CONVERSION = 1
PRECIPITANT_MOISTURE = 0.5
ELECTROPLATING_CONVERSION = 0.99

# -----------------------------
# ABG cell inputs
# -----------------------------
abg_inputs = {"J (A/m^2)":1000,"ETA (%)":0.9,"electrode active area (m^2)": 0.133, "electrodes per stack":70,
       'T (K)':333.15,
       #number of electrons transferred in reaction
       'n': 2,
       #Cathode tafel parameters (Abbas et al. 2017)
       'bref cathode (V/dec)':0.03,'Tref cathode (K)':298.15,'nref cathode (V)':0.0624,'Jo,ref cathode (A/m2)':8.31,
        #Anode tafel parameters (Stühmeier et al., 2021)
       'Tref anode (K)':333.15,'Jo anode (A/m2)':3400,
       'electrode chamber width (m)':0.005,
        'middle chamber width (m)':0.005,
        'membrane thickness (m)':0.000178,
        "capex % error":0,
        #https://diverdi.colostate.edu/all_courses/CRC%20reference%20data/electrical%20conductivity%20of%20aqueous%20solutions.pdf
        "electrolyte conductivity (S/m)":10.9}

#Source: (Pedersen et al., 2023), (James et al., 2018)
abg_cost_inputs = pd.DataFrame({
        "Production rate (stacks/year)": [1000,10000,20000,50000,100000,500000],
        "Membrane cost ($/kW)":[12.62,3.58,2.18,1.53,1.11,0.62],
        "Total cost ($/kW)":[81.7,40.66,33.23,25.63,21.16,13.81]})
stack_active_area = 7.03 #m2
stack_power = 80 #kW

abg_cathode = 'Pt/C'
T_operation_ABG = 333.15 #K, operation temperature
P_ABG = 2 # bar, pressure in ABG cell
Z_H_ION = 1 #electochemical equivalent

#cathode chamber parameters
W_C_ABG = 0.05  #Cathode width, m.
M_NA2SO4_C = 1.8  # M

#anode chamber parameters
M_H_A= BASE_CONC  #M, Concentration of H+ in the anode chamber depends on base concentration
P_A = 2  #bar, assumption
S_ANODE = -130.7 #J/K/mol
M_Na2SO4_A = 1.8  # M
Ea_A = 29600  # J/mol, activation energy for anode reaction

# -----------------------------
# EW cell inputs
# -----------------------------
ew_inputs = {"J (A/m^2)":300,
             "electrode area (m^2)":1.25,
             "electrode height (m)":1.25,
             "cathodes per cell":60,
             "anodes per cell":61,
             "eta":.85,
             #Stinn & Allanore, 2020
             "x2":0.9,
             "z":2,
             "capex % error":0,
             #Wang et al. 2020
             'Jo (A/m^2)':2.62e-6*10000,
             'b ref (V/dec)':0.182,
             'a (V)':1.014,
             'Tref (K)':308.15,
             'T (K)':333.15,
             #Bockris et al., 1961
             'b cathode (V/dec)':0.110,
             'Jo cathode (A/m^2)':2.4e-6*10000,
             #standard cell potential Fe2+ --> Fe.
             'Eo cathode (V)':-0.44,
             #standard cell potential H2O --> 1/2O2 + 2H+ + 2e- expressed as reduction potential.
             'Eo anode (V)':1.229,
             #number of electrons transferred in reaction
             'n':2,
             'electrode chamber width (m)':0.015,
             'flow velocity (m/s)':0.15e-6,
             #(Königsberger et al., 2009)
             'change in density (kg/m3)':1140-983}

# -----------------------------
# Plant operation
# -----------------------------
t_OPERATIONAL = 350*24*60*60  #s
t_OPERATIONAL_DAYS = 350
t_BATCH = 300*24*60*60 #batch production time, s.
t_BATCH_DAYS = 300 #batch production time, days.

# -----------------------------
# Labor inputs
# -----------------------------

labor_requirement = {'Ball mill':{'number of processes':1,'positions':4},
                     #source: Humbert et al. 2024
                     'EW cell':{'number of processes':1,'positions':5},
                     'ABG cell':{'number of processes':1,'positions':2},
                     'Filters':{'number of processes':4,'positions':3},
                     'Furnace':{'number of processes':2,'positions':3},
                     'Leaching':{'number of processes':1,'positions':3},
                     'CaSO4 dissolution':{'number of processes':1,'positions':3},
                     'Precipitation':{'number of processes':4,'positions':3},
                     'Thickening':{'number of processes':1,'positions':3},
                     'Drying':{'number of processes':1,'positions':3},
                     'Ion exchange':{'number of processes':1,'positions':3}}

# -----------------------------
# Electricity emissions
# -----------------------------
EF_GRID_ELECTRICITY = 0.35 #kgCO2e/kWh
EF_GREEN_ELECTRICITY = 0 #kgCo2e/kWh

# -----------------------------
# EAF Mass and Energy Balance
# -----------------------------

#Mass basis of EAF mass balance is 1000 kg charge
eaf_inputs = {#mass basis in kg
              'mass basis':1000,
              'alt iron fraction': 0.206,
               #source: Hage et al. (2022) https://doi.org/10.1080/03019233.2022.202713
              'Si fraction pig iron':0.006,
              'C fraction pig iron':0.04,
              'HBI fraction':0,
              'Si02 fraction HBI':0.027,
              'C fraction HBI':0.021,
              'SCI fraction':0,
              'Fe fraction SCI':1,
              #Si content in scrap source: Gyllenram et al. (2022) https://doi.org/10.1007/s13563-021-00267-2
              'SiO2 fraction scrap':0.0064,
              'Si fraction scrap':0.003,
              'Fe fraction scrap':0.973,
              'slag B3':1.58,
              'MgO fraction slag':.12,
              'FeO fraction slag':.3,
              'C fraction steel':0.001,
              'natural gas input':0.44,
              'fraction C input':.03,
              'total energy consumption':470,
              #tonne
              'electrode mass':2/1000,
              'C fraction coal':0.806,
              #metric tonnes per year
              'capacity':3000000,
              'lifetime':60,
              #man-hours/tLS (Cavaliere et al. 2022)
              'labor requirement':0.2,
              #Default oxygen injection rate is average from EAF roundup data. (NM3/tLS)
              'oxygen injection':35.8333}
#Sources: scrap composition assumptions (Hoffman et al., 2024), HBI composition assumptions (MIDREX, 2024)
#natural gas input in MMBtu per tonne liquid steel (DOE, 2015) pg. 68.
#Default total energy consumption assumption from Hoffman et al. (2024)

slag_composition = {
    'MgO':11/100,
    'Al2O3':5/100,
    'SiO2':14/100,
    'P2O5':0.5/100,
    'S':0.4/100,
    'CaO':30/100,
    'TiO2':0.5/100,
    'Cr2O3':0.6/100,
    'MnO':4/100,
    'FeOx':34/100}

slag_composition_high = {
    'MgO':9/100,
    'Al2O3':4/100,
    'SiO2':10/100,
    'P2O5':0.5/100,
    'S':0.5/100,
    'CaO':25.5/100,
    'TiO2':0.5/100,
    'Cr2O3':1/100,
    'MnO':5/100,
    'FeOx':44/100}

slag_composition_low = {
    'MgO':13.5/100,
    'Al2O3':5.2/100,
    'SiO2':20/100,
    'P2O5':0.5/100,
    'S':0.5/100,
    'CaO':32.5/100,
    'TiO2':0.5/100,
    'Cr2O3':0.5/100,
    'MnO':4.5/100,
    'FeOx':22.3/100}