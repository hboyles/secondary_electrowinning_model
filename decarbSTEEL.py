from main import sci_model
from openpyxl import load_workbook
from inputs import slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,discount_rate,eaf_inputs
from inputs import abg_inputs, ew_inputs
from constants import CEPCI
import matplotlib.pyplot as plt
import numpy as np
import xlwings as xw

# Load decarbSTEEL model using invisible excel instance
app = xw.App(visible=False)
decarbSTEEL = xw.Book('decarbSTEEL v5_update.xlsx')
inputs_sheet = decarbSTEEL.sheets['Model Inputs & Outputs']
h2_inputs = decarbSTEEL.sheets['8. Hydrogen Production ']

# Modify decarbSTEEL assumptions to align with model
inputs_sheet['B94'].value = 0.07340
h2_inputs['B13'].value = 0.07340
inputs_sheet['B4'].value = operational_costs['Annual mean wage']
inputs_sheet['B5'].value = operational_costs['Hourly mean wage']
inputs_sheet['B91'].value = operational_costs['Natural gas']
#Baseline grid emissions factor
inputs_sheet['B113'].value = 0.419022248347777
h2_inputs['B18'].value = 0.419022248347777

# Save changes
decarbSTEEL.save()

#Retrieve decarbSTEEL ironmaking costs and emissions for different pathways
decarbSTEEL_results = load_workbook('decarbSTEEL v5_update.xlsx',data_only=True)
inputs = decarbSTEEL.sheets['Model Inputs & Outputs']
results = decarbSTEEL_results['5. Electric Arc Furnace']
capex = decarbSTEEL_results['6. Production Cost']
results_summary = decarbSTEEL_results['Exhaustive Results']
bof_results = decarbSTEEL_results['4. Basic Oxygen Furnace']
bf_results = decarbSTEEL_results['1. Blast Furnace']

#Retrieve costs broken down by electricity, capex, maintenance, other variable costs, and labor for H2 DRI and pig iron
tPI_tLS = bof_results['C24'].value
tDRI_tLS =results['C79'].value
h2_dri = {'labor':capex['N10'].value/tDRI_tLS,
          'capital':capex['F10'].value/tDRI_tLS,
          'maintenance':inputs['B3'].value*capex['F10'].value/tDRI_tLS,
          'other variable':(results['C118'].value-results['C61'].value)/tDRI_tLS,
          'electricity':results['C61'].value/tDRI_tLS}

pig_iron = {'labor':capex['K4'].value/tPI_tLS,
            'capital':capex['C4'].value/tPI_tLS,
            'maintenance':inputs['B3'].value*capex['C4'].value/tPI_tLS,
            'other variable':bf_results['C25'].value,
            'electricity':0}

#Natural Gas DRI with DRI grade pellets
NG_DRI = {'Price ($/ton)':results['D79'].value*CEPCI['2025']/CEPCI['2022'],
          'Scope 1 (kg CO2/ton)':results['E79'].value,
          'Scope 2 (kg CO2/ton)':results['F79'].value,
          'Scope 3 (kg CO2/ton)':results['G79'].value}

#Natural Gas DRI with DRI grade pellets and CCS
NG_CCS_DRI = {'Price ($/ton)':results['D80'].value*CEPCI['2025']/CEPCI['2022'],
          'Scope 1 (kg CO2/ton)':results['E80'].value,
          'Scope 2 (kg CO2/ton)':results['F80'].value,
          'Scope 3 (kg CO2/ton)':results['G80'].value}

#H2 DRI with electric preheating
H2_DRI_elect = {'Price ($/ton)':results['D81'].value*CEPCI['2025']/CEPCI['2022'],
          'Scope 1 (kg CO2/ton)':results['E81'].value,
          'Scope 2 (kg CO2/ton)':results['F81'].value,
          'Scope 3 (kg CO2/ton)':results['G81'].value}

#Pig iron
Pig_iron = {'Price ($/ton)':(results['D216'].value+capex['C9'].value)*CEPCI['2025']/CEPCI['2022'],
          'Scope 1 (kg CO2/ton)':results['E216'].value,
          'Scope 2 (kg CO2/ton)':results['F216'].value,
          'Scope 3 (kg CO2/ton)':results['G216'].value}

decarbSTEEL.save()
decarbSTEEL.close()

#H2 DRI with electric preheating
decarbSTEEL = xw.Book('decarbSTEEL v5_update.xlsx')
inputs_sheet = decarbSTEEL.sheets['Model Inputs & Outputs']
h2_inputs = decarbSTEEL.sheets['8. Hydrogen Production ']

inputs_sheet['B113'].value = 0.0472878726844715
h2_inputs['B18'].value = 0.0472878726844715
decarbSTEEL.save()

decarbSTEEL_results_updated = load_workbook('decarbSTEEL v5_update.xlsx',data_only=True)
results = decarbSTEEL_results_updated['5. Electric Arc Furnace']

H2_DRI_decarb = {'Price ($/ton)':results['D81'].value*CEPCI['2025']/CEPCI['2022'],
          'Scope 1 (kg CO2/ton)':results['E81'].value,
          'Scope 2 (kg CO2/ton)':results['F81'].value,
          'Scope 3 (kg CO2/ton)':results['G81'].value}

decarbSTEEL.save()
decarbSTEEL.close()

#Generate figure comparing SCI with other ironmaking pathways
baseline_capacity = 100000
(dcf_df, summary_df, capital_costs, energy,scope_3_emissions, scope_2_emissions,
 recovered_inputs,capacity,summary_dict)=sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,True,baseline_capacity)

emissions_data = {
    'scope 1': [0,0,NG_DRI['Scope 1 (kg CO2/ton)'], NG_CCS_DRI['Scope 1 (kg CO2/ton)'], H2_DRI_elect['Scope 1 (kg CO2/ton)'],H2_DRI_decarb['Scope 1 (kg CO2/ton)'],Pig_iron['Scope 1 (kg CO2/ton)']],
    'scope 2': [scope_2_emissions*1000,0, NG_DRI['Scope 2 (kg CO2/ton)'], NG_CCS_DRI['Scope 2 (kg CO2/ton)'], H2_DRI_elect['Scope 2 (kg CO2/ton)'],H2_DRI_decarb['Scope 2 (kg CO2/ton)'],Pig_iron['Scope 2 (kg CO2/ton)']],
    'scope 3': [sum(scope_3_emissions.values())*1000, sum(scope_3_emissions.values())*1000,NG_DRI['Scope 3 (kg CO2/ton)'], NG_CCS_DRI['Scope 3 (kg CO2/ton)'], H2_DRI_elect['Scope 3 (kg CO2/ton)'],H2_DRI_decarb['Scope 3 (kg CO2/ton)'],Pig_iron['Scope 3 (kg CO2/ton)']]}