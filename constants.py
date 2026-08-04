"""
constants.py

This module stores fixed, non-changing values used throughout the project.
These include physical constants, economic assumptions, and model settings.

All constants use ALL_CAPS naming to indicate they should not be changed
during normal operation.
"""
import math

# -----------------------------
# Slag composition
# -----------------------------
METAL_OXIDE = {'P2O5':'P',
               'TiO2':'Ti',
               'Cr2O3':'Cr',
               'CaO':'Ca',
               'FeO':'Fe',
               'Fe2O3':'Fe',
               'SiO2':'Si',
               'Al2O3':'Al',
               'MgO':'Mg',
               'MnO':'Mn'}

NEUTRALIZATION_PRODUCTS = {'Cr2O3':'Cr2(SO4)3',
                           'CaO':'CaSO4',
                           'FeO':'FeSO4',
                           'Fe2O3':'Fe2(SO4)3',
                           'Al2O3':'Al2(SO4)3',
                           'MgO':'MgSO4',
                           'MnO':'MnSO4'}

FIRST_LEACHATE_SALTS = {'Cr2O3':'Cr2(SO4)3',
                           'FeO':'FeSO4',
                           'Fe2O3':'Fe2(SO4)3',
                           'Al2O3':'Al2(SO4)3',
                           'MgO':'MgSO4',
                           'MnO':'MnSO4'}

PRECIPITANTS = {
    'Al2(SO4)3':'Al(OH)3',
    'Cr2(SO4)3':'Cr(OH)3',
    'Fe2(SO4)3':'Fe(OH)3'
}

# -----------------------------
# Unit conversion factors
# -----------------------------

ATM_BAR = 1.01325
ATM_PA = 101325
LBS_T = 0.000453592
T_G = 1000000 #metric tonne to gram
T_kg =1000 #metric tonne to kilograms
kg_T = 0.001 #kg to metric tonne
CM3_M3 = 1e-6
NM_M = 1e-9
KJ_MWH = 1/3600000
M2_FT2 = 10.7639
HP_KWH = 0.7457
MW_KW = 1000
M3_G = 264.172
FT_M = 0.3048 #meters per foot
MMbtu_MJ = 1055
M_m_L3 = 1000 #Molar to moles/litre^3

# -----------------------------
# Currency conversion factors
# -----------------------------

eu_usd_2018 = 1.180185

# -----------------------------
# Physical constants
# -----------------------------

F = 96485 #Faraday constant
R = 8.314 #Universal gas constant
Kb = 1.38e-23 #Boltzmann constant

# -----------------------------
# Reference conditions
# -----------------------------

T_ref = 298.15 #K, reference temperature

# -----------------------------
# Plant design and costs
# -----------------------------

CEPCI = {'2023':797.9,
         '2022':816,
         '2021':708.8,
         '2019':607.5,
         '2018':603.1,
         '2017':567.5,
         '2016':541.7,
         '2013':567,
         '2012':584.6,
         'Jan 2007':509.7,
         '1995':381.1}

LIFETIME = 60 #years
ELECTRODE_REVAMP = 10 #years
C_ELECTRODE_REVAMP = 0.05 #fraction of electrode cost
REACTOR_TANK_REVAMP = 15 #years
C_REACTOR_TANK_REVAMP = 0.025 #fraction of initial cost

#Reactor Thickness
TANK_P = 101325 #Pa
TANK_S = 138000000 #Pa
TANK_J = 0.85

#Assumptions about number of operators and supervisor labor requirements
LABOR = {'operators per position':4.5,'supervisor labor portion of total cost':0.2}
#Source: operators per position (Turton, 2009), supervisor labor (Ulrich 1984).

LEACHING_TANK = {'batch time, hr': 24, 'volume, m^3': 500, '% excess': 0.2, 'height, m': 6, 'FRP cost, $/m^2':(130+215)/2,
                 'PP cost, $/m^2':(53+107)/2,'CST costs, $/m^2':(53+107)/2,'FRP thickness, mm':12.7, 'PP thickness, mm':(3.175+4.763)/2,
                 'A autoclave':1185,'n autoclave':0.52,'A vessel':265,'n vessel':0.513,
                 #Source: Acland et al. 2012
                 'cost $/m3':800,}
#Based on Fiberglass reinforced plastic leaching tank assumption
#Source for FRP and PP assumptions: https://onepetro.org/NACECORR/proceedings-abstract/CORR00/CORR00/NACE-00549/111639
#Source for Cp equation for autoclave and steel storage vessel:https://www.wiley.com/en-us/Product+and+Process+Design+Principles%3A+Synthesis%2C+Analysis+and+Evaluation%2C+4th+Edition-p-9781119282631

PRECIPITATION_TANK = {'reaction time, hr': 0.5, 'volume, m^3': 100, '% excess': 0.2, 'height, m': 6,
                      'FRP thickness, mm':12.7, 'PP thickness, mm':(3.175+4.763)/2,'FRP cost, $/m^2':(130+215)/2,
                      'PP cost, $/m^2':(53+107)/2,'CST costs, $/m^2':(53+107)/2, 'A autoclave':1185,'n autoclave':0.52,
                      'A vessel':265,'n vessel':0.513}
#Based on Fiberglass reinforced plastic leaching tank assumption
#Source for FRP and PP assumptions: https://onepetro.org/NACECORR/proceedings-abstract/CORR00/CORR00/NACE-00549/111639
#Source for Cp equation for autoclave and steel storage vessel:https://www.wiley.com/en-us/Product+and+Process+Design+Principles%3A+Synthesis%2C+Analysis+and+Evaluation%2C+4th+Edition-p-9781119282631

FILTER = {'area': 40/(0.305**2),'time': 20/60, 'drum length': 2.5,'drum thickness':0.01,
          'drum diameter':((40/math.pi)**0.5)*2, 'a':11.796, 'b':0.1905, 'c':0.0554, 'HP/ft^2':0.07}

#Source for filter parameters: https://www.sciencedirect.com/book/monograph/9780080490649/chemical-engineering
#Source for cost calculations: Seider, Warren D. Lewin, Daniel R. Seader, J. D. Widagdo, Soemantri Gani, Rafiqul Ng, Ka Ming.(2017). Product and Process Design Principles-Synthesis, Analysis, and Evaluation (4th Edition). John Wiley & Sons.
#https://app.knovel.com/hotlink/toc/id:kpPPDPSAE1/product-process-design/product-process-design. Table 16.32: Rotary-drum vacuum

DISSOLUTION_TANK = {'time':0.5,'% excess': 0.2,'height':4,'A':53000,'B':28000,'n':0.8}
#Source for cost coefficients: https://www.sciencedirect.com/book/monograph/9780081025994/chemical-engineering-design
#Table 6.6: Reactors: Jacketed, agitated

THICKENER = {'settling time':1,'% excess':0.2,'diameter':5,'height':5,'A':3810, 'n':0.58}

BALL_MILL = {'steel weight':31200*LBS_T,
             #(Seider et al., 2017) Table 16.32: Rotary-drum vacuum
             'A':64640,
             'n':0.69,
             #(Venkateswaran et al., 2007)
             'Wi':27,
             'P':500,
             #(Menad et al., 2021)
             'F':7075}
#Source: https://www.911metallurgist.com/blog/ball-mill/

DRYER = {'batch time':1.5,'capacity':0.991,'cost':180000,'steel weight':3.86}
#Source: Perry handbook (stainless steel MOC for rotary vacuum dryer)

ABG_CELL = {'Ni-PTFE cathode cost':10150,'Pt/C cathode cost':13500,
            'cathode PEM cost':2000,'anode PEM cost':2000,'anode electrode cost':13500} #$/m^2
#DELETE
#Sources:
#Ni-PTFE cathode cost: https://www.msesupplies.com/products/basi-nickel-electrode-ni-for-voltammetry-3-0-mm-diameter
#Pt/C cathode cost: https://www.fuelcellstore.com/05-ptc-paper-electrode?ovs=49
#Nafion cost: https://thundersaidenergy.com/downloads/nafion-membranes-costs-and-hydrogen-crossover/
#Anode electrode cost:https://www.fuelcellstore.com/05-ptc-paper-electrode?ovs=49

EW_CELL = {'IrO2 catalyst anode cost':72100,'PbAg catalyst anode cost':416.67,'AEM cost':2700, 'cathode electrode':40} #$/m^2
#Sources:
#IrO2 cost: https://dioxidematerials.com/product/anode-electrode-for-carbon-dioxide-electrolyzer-copy/
#PbAg cost: https://zezonsupplychain.en.made-in-china.com/product/TwBtvJrkapab/China-Pb-AG-Lead-Silver-Alloy-Steel-Anode-Plate-for-Zinc-Electrowinning-Plant.html
#Anion exchange membrane (AEM) cost: https://www.fuelcellstore.com/anion-exchange-membrane/fumasep-fas-pet-75?ovs=49&path=292
#Cathode electrode: https://www.sciencedirect.com/science/article/pii/S0360319924047542#:~:text=For%20a%20long%20time%2C%20cathode%20materials%2C%20including,is%20cost%2Deffective%20($40%20for%201%20m2)%20compared

FURNACE = {'time':350*24,
           #(Sinnott & Towler, 2020)
           'A': 68500,
           'B': 93000,
           'n': 0.8,
           'efficiency':0.9}

ION_EXCHANGE_PLANT={'volume per plant':50,
                    #(Sinnott & Towler, 2020)
                    'A': 12000,
                    'B': 5400,
                    'n': 0.75}

RECTIFIER = {'alpha3':750000,'x3':0.15,'x4':0.5}
#Source: Stinn & Allannore (2020)

EAF = {#$/tonne capacity (Vogtl et al. 2018)
       'capex':184*CEPCI['2023']/CEPCI['2018']*eu_usd_2018,
       #(Zang et al. 2023)
       'maintenance rate':0.045}

# -----------------------------
# ABG Energy Balance Constants
# -----------------------------
ALPHA_ABG = 0.5 #Transfer coefficient, should be able to get rid of this
ne_ABG = 1 #moles of electrons per mole of product, mole/mole.

#conductivity in Nafion
K_Na_Nafion = 1.1  # S/m (Volkov et al., 2021)
K_H_Nafion = 16  # S/m

#Tafel equation coefficients for HER on Pt catalyst. Source:https://www.sciencedirect.com/science/article/pii/S0013468617300397
tafel_slope_HER_pt = 0.03 #Tafel slope for the hydrogen evolution reaction on Pt catalyst, V/dec.
J0_HER_pt = 8.31 #Exchange current density for the hydrogen evolution reaction on Pt catalyst, A/m^2.

#Exchange current density and activation energy for HOR on Pt catalyst. Source: Björn M. Stühmeier et al 2021 J. Electrochem. Soc. 168 064516 DOI 10.1149/1945-7111/ac099c
T_ref_HOR_pt = 303.15 #Temperature for J0 measurements, K
J0_ref_HOR_pt = 880 #Exchange current density for the hydrogen oxidation reaction on Pt catalyst at 303.15 K, A/m^2.
Ea_HOR_pt = 25000 #Exchange current density for the hydrogen oxidation reaction on Pt catalyst, A/m^2.

#Diffusion coefficients calculations
R_Na = 0.102 #ionic radius of Na+, nm. Source:https://chem.libretexts.org/Bookshelves/Physical_and_Theoretical_Chemistry_Textbook_Maps/Supplemental_Modules_(Physical_and_Theoretical_Chemistry)/Physical_Properties_of_Matter/Atomic_and_Molecular_Properties/Atomic_and_Ionic_Radius
V_H2O = 0.001 #viscosity of water, Pa*s
D_SO4 = 8.91e-9
D_H = 9.31e-9

#Cathode parameters
S_CATHODE = -216.7 #J/K/mol
E_0_C_ABG = -0.8277 #standard electrode potential, V
LOADING_Pt = 0.5  # mg/cm^2

#Anode parameters
E_0_A_ABG = 0  #V, standard electrode potential

# -----------------------------
# Electrowinning Cell Energy Balance Constants
# -----------------------------
ALPHA_EW = 1 #Transfer coefficient
D_ELECTRODES = 0.03 #Distance between the electrodes and the membrane, m.
T_MEMBRANE_EW = 5e-5 #Membrane thickness in the EW cell, m.
activity_H2O = 1 #M

#Electrochemical equivalent
Z_Fe2_ION = 2
Z_SO4_ION = 2
Z_Na_ION = 1
Z_H_ion = 1

#Standard cell potential. Source: https://chem.libretexts.org/Bookshelves/Introductory_Chemistry/Introductory_Chemistry_(CK-12)/23%3A_Electrochemistry/23.06%3A_Calculating_Standard_Cell_Potentials
E_0_Fe2_Fe = -0.44 #standard cell potential Fe2+ --> Fe, V.
E_0_H2O = -1.23 #standard cell potential H2O --> 1/2O2 + 2H+ + 2e-, V.

#Diffusion coefficient
D_Fe2_ION = 3.28e-8
D_Na_EW = 2.25e-8

#Water half reaction
T_R_H2O = 333.15  #Reaction temperature for H2O half reaction, K.
V_R_Fe = 1  #Volume of solution in iron half reaction, L.

#heat recovery
ETA_HEAT_RECOVERY = 0.35 #heat recovery efficiency

# -----------------------------
# Dryer
# -----------------------------
P_DRYER = 3.73 #Power required for dryer, kW. Source: https://www.accessengineeringlibrary.com/content/book/9780071834087 (rotary vacuum dryers)

# -----------------------------
# Furnace
# -----------------------------
#Heat required for MgO reaction at 600 degrees C. Source: https://www.sciencedirect.com/science/article/pii/S0040603197004048
dH_MgO = 729.8 #Enthalpy of reaction, kJ/mol.
dHC_MgO = -631.4 #Condensation heat of MgO, kJ/mol.
dH_MgO = dH_MgO+dHC_MgO #Enthalpy change for MgO reaction, kJ/mol.

#Heat required for CaO reaction. Source: (Gupta et al., 2021)
T_CaOH2 = 673.15  #Temperature for Ca(OH)2 dehydration, K.
dH_CaO = (104.4-50.78 *T_CaOH2/1000+94.41/2 *T_CaOH2 ** 2 / 1000 ** 2 - 116.33 / 3 *T_CaOH2 ** 3 / 1000 ** 3 + 47.9 / 4*
          T_CaOH2 ** 4 /1000 ** 4 - 1.77 * 1000 /T_CaOH2 + 126.99 - 109.17)  #Enthalpy change for CaO reaction, kJ/mol.

# -----------------------------
# Heating
# -----------------------------
Cp_H2O = 4.184 #Specific heat capacity of water J/g*C.
T_LEACH = 298.15  # K
T_EW = 333.15  # K

# -----------------------------
# Material properties and emissions factors
# -----------------------------

EMISSIONS_FACTORS = {'Nafion':138/0.144,
                     #tonne CO2/tonne (CarbonCloud, accessed May 2026)
                     'NaOH':1.12,
                     'Glass': 0.402,
                     #tonne CO2/tonne (International Sustainability and Carbon Certification, 2023)
                     'Deionised water':0.01,
                     'stainless steel':3.7,
                     'FRP':3.09,
                     'PP':2.124,
                     #tonne CO2/NM^3 (https://web.archive.org/web/20250409015810/https:/worldsteel.org/wp-content/uploads/CO2_User_Guide_V11.pdf)
                     'oxygen':0.000355,
                     #tonne CO2/tonne (https://web.archive.org/web/20250409015810/https:/worldsteel.org/wp-content/uploads/CO2_User_Guide_V11.pdf)
                     'electrodes':0.65,
                     #tonne CO2/tonne scope 1 + scope 3 emissions (https://web.archive.org/web/20250409015810/https:/worldsteel.org/wp-content/uploads/CO2_User_Guide_V11.pdf)
                     'pig iron':1.85+0.172,
                     #tonne CO2/tonne (https://web.archive.org/web/20250409015810/https:/worldsteel.org/wp-content/uploads/CO2_User_Guide_V11.pdf)
                     'burnt doloma':1.1,
                     #tonne CO2/tonne (https://web.archive.org/web/20250409015810/https:/worldsteel.org/wp-content/uploads/CO2_User_Guide_V11.pdf)
                     'burnt lime':0.95}
#Sources: Nafion (Nori et al., 2023), NaOH (CarbonCloud, accessed May 2026), Glass (U.S. EPA, 2019)
#Deionised water (International Sustainability and Carbon Certification, 2023)
#Stainless steel (Worldstainless, 2025)
#FRP (Uddin et al., 2026), PP(An et al., 2022).

#EPA eGRID Subregion Total Output Emission Rates (lb CO2e/MWh) https://www.epa.gov/egrid/summary-data
eGRID = {'SRTV':903.306,
         'SRVC':596.326,
         'SRMV':741.741,
         'SRSO':846.007,
         'AKGD':905.109,
         'AKMS':522.400,
         'AZNM':706.189,
         'CAMX':429.983,
         'ERCT':736.629,
         'FRCC':784.785,
         'HIMS':1133.294,
         'HIOA':1498.947,
         'MROE':1404.963,
         'MROW':926.552,
         'NEWE':543.178,
         'NWPP':635.267,
         'NYCW':865.744,
         'NYLI':1189.333,
         'NYUP':242.776,
         'PRMS':1548.530,
         'RFCE':599.170,
         'RFCM':975.978,
         'RFCW':916.054,
         'RMPA':1042.539,
         'SPNO':867.740,
         'SPSO':875.567,
         'SRMW':1248.582}

# -----------------------------
# Material properties
# -----------------------------

#densities
STEEL_DENSITY = 7930 #kg/m^3
GLASS_DENSITY = 2500 #kg/m^3
FeOH3_DENSITY= 3400 #kg/m^3
AlOH3_DENSITY = 2420 #kg/m^3
CrOH3_DENSITY = 1360 #kg/m^3
AlPO4_DENSITY = 2566 #kg/m^3
SiO2_DENSITY = 2320 #kg/m^3
SLAG_DENSITY = 2700 #kg/m^3
H2O_DENSITY = 1 #g/cm^3
H2O_DENSITY_333 = 983 #kg/m^3 (CRC handbook)
NaHSO4_DENSITY = 2.1 #kg/m^3
NaOH_DENSITY = 1.25 #kg/m^3
Na2SO4_DENSITY = 2.66 #g/cc
FRP_DENSITY = 2630 #kg/m^3
PP_DENSITY = 900 #kg/m^3
NG_DENSITY = 1/1.394 #kg/Nm^3 Source:https://www.catf.us/wp-content/uploads/2021/03/CATF-Zero-Carbon-Fuels-Cheat-Sheet.pdf

#lower heating values (LHV)
LHV_NG = 50 #MJ/kg

# -----------------------------
# EAF Mass and Energy Balance
# -----------------------------

#EAF mass balance baseline assumptions
slag_default = 0.15 #Default assumption for mass of slag produced per metric ton crude steel.
pct_C_LS_default = 0.001 # Default assumption for percent of carbon in liquid steel

# -----------------------------
# Thermodynamic properties
# -----------------------------

#Standard entropies for compounds
So_H2O = 69.9 #J/K/mol
So_H2 = 130.7 #J/K/mol
So_O2 = 205.1 #J/K/mol
So_Fe_2ion = -137.7 #J/K/mol
So_Fe = 27.3 #J/K/mol
So_OH_ion = -10.8 #J/K/mol
So_H_ion = 0 #J/K/mol

mu_h2o=0.0004666 #Dynamic viscosity of water at 333.15K, Pa.s (Kestin et al., 1978)
r_s_Fe_2ion = 3.44 #Stokes radius of Fe2+, A (Nightingale, 1959)
r_s_Na_ion = 1.84 #Stokes radius of Na+, A (Volkov et al., 2020)
r_s_SO4_2ion = 2.3 #Stokes radius of (SO4)2-, A (Nightingale, 1959)
r_s_H_ion = 0.28 #Stokes radius of H+, A (Nightingale, 1959)


# -----------------------------
# Chemical Engineering Plant Cost Estimation Factors
# -----------------------------

#Hand installation factor (Sinnot & Towler, 2020)
F_HAND = {'misc equipment':2.5,'pressure vessel':4,'fired heaters':2,'heat exchangers':3.5}