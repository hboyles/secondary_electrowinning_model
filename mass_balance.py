"""
mass_balance.py
"""

from chemlib import Element, Reaction, Compound
from chempy import Equilibrium
import math
from inputs import Fe2_Fe3_RATIO, ACID, BASE, ACID_BASICITY,BASE_ACIDITY, EXCESS_ACID, PERCENT_SEPARATION_CaSO4
from inputs import PERCENT_SiO2_IN_CaSO4, EXCESS_BASE_CaSO4_DISSOLUTION, CaOH2_PRECENT_SEPARATION, PERCENT_PRECIPITATION, PERCENT_CONVERSION
from inputs import PRECIPITANT_MOISTURE, ELECTROPLATING_CONVERSION,PERCENT_ABG_LOSS, PERCENT_LEACHING, plant_capacity
from constants import NEUTRALIZATION_PRODUCTS,METAL_OXIDE, NaHSO4_DENSITY, H2O_DENSITY, FIRST_LEACHATE_SALTS, NaOH_DENSITY
from constants import PRECIPITANTS
import constants


def normalize_slag_composition(composition):
    """
    Convert metal composition to oxide composition.
    Returns a dictionary with normalized oxide weight fractions.
    """
    slag_comp = {}
    for item in METAL_OXIDE.keys():
        FeO_Fe2O3_ratio = Fe2_Fe3_RATIO * 2
        wt_percent = 0
        oxide = Compound(item)
        metal = Element(METAL_OXIDE[item])
        metal_molar_mass = metal.AtomicMass
        oxide_molar_mass = oxide.molar_mass()
        if item == 'FeO':
            wt_percent = composition[str(metal)] * oxide_molar_mass / metal_molar_mass / (1 + 2 / FeO_Fe2O3_ratio)
        elif item == 'Fe2O3':
            wt_percent = composition[str(metal)] * oxide_molar_mass / (FeO_Fe2O3_ratio + 2) / metal_molar_mass
        elif item != 'Fe2O3' and item != 'FeO':
            wt_percent = composition[str(metal)] * oxide_molar_mass / oxide.occurences[str(metal)] / metal_molar_mass
        slag_comp[item] = wt_percent
    #normalize
    total = sum(slag_comp.values())
    slag_comp_normalized = {item: (slag_comp[item] / total) for item in slag_comp}

    return slag_comp_normalized


def phosphorus_reactions(slag_comp_normalized):
    """
    Removes phosphorus from slag.
    Returns mass of reactants and products.
    """
    r_p = Reaction.by_formula('P2O5 + H2O --> H3PO4')
    r_p2 = Reaction.by_formula('Al2O3 + H3PO4 --> AlPO4 + H2O')
    r_p.balance()
    r_p2.balance()
    moles_H2O = r_p.get_amounts(1, moles=1)[1]['moles']
    moles_H3PO4 = r_p.get_amounts(1, moles=1)[2]['moles']
    mass_H2O_added = slag_comp_normalized['P2O5'] / Compound('P2O5').molar_mass() * moles_H2O * Compound('H2O').molar_mass()
    mass_H3PO4 = slag_comp_normalized['P2O5'] / Compound('P2O5').molar_mass() * moles_H3PO4 * Compound('H3PO4').molar_mass()
    ratio_Al2O3_H3PO4 = r_p2.get_amounts(1, moles=1)[0]['moles'] / r_p2.get_amounts(1, moles=1)[1]['moles']
    ratio_AlPO4_H3PO4 = r_p2.get_amounts(1, moles=1)[2]['moles'] / r_p2.get_amounts(1, moles=1)[1]['moles']
    ratio_H2O_H3PO4 = r_p2.get_amounts(1, moles=1)[3]['moles'] / r_p2.get_amounts(1, moles=1)[1]['moles']
    mass_Al2O3 = mass_H3PO4 / Compound('H3PO4').molar_mass() * ratio_Al2O3_H3PO4 * Compound('Al2O3').molar_mass()
    mass_AlPO4 = mass_H3PO4 / Compound('H3PO4').molar_mass() * ratio_AlPO4_H3PO4 * Compound('AlPO4').molar_mass()
    mass_H2O_formed = mass_H3PO4 / Compound('H3PO4').molar_mass() * ratio_H2O_H3PO4 * Compound('H2O').molar_mass()
    return mass_H3PO4, mass_Al2O3, mass_H2O_added, mass_H2O_formed, mass_AlPO4

def leaching(slag_comp_normalized,mass_Al2O3,excess_acid,acid_conc, percent_leaching):
    """
    Calculates acid required to neutralize slag.
    """
    moles_to_neutralize = {}
    mass_to_neutralize = {}
    moles_sulphate_formed = {}
    moles_abg_salt_formed = {}
    moles_water_formed = {}
    for item in NEUTRALIZATION_PRODUCTS.keys():
        reactant = Compound(item)
        r = Reaction([reactant, Compound(ACID)], [Compound('Na2SO4'), Compound('H2O'), Compound(NEUTRALIZATION_PRODUCTS[item])])
        r.balance()
        moles_acid = r.get_amounts(1, moles=1)[1]['moles']
        moles_to_neutralize[item] = moles_acid
        if item != 'Al2O3':
            mass_acid = slag_comp_normalized[item]/reactant.molar_mass()*moles_acid*Compound('NaHSO4').molar_mass()
        elif item == 'Al2O3':
            mass_acid = (slag_comp_normalized[item]-mass_Al2O3)/reactant.molar_mass()*moles_acid*Compound('NaHSO4').molar_mass()
        mass_to_neutralize[item] = mass_acid
        moles_sulphate = r.get_amounts(1, moles=1)[4]['moles']
        moles_sulphate_formed[item] = moles_sulphate
        moles_abg_salt = r.get_amounts(1, moles=1)[2]['moles']
        moles_abg_salt_formed[item] = moles_abg_salt
        moles_water = r.get_amounts(1, moles=1)[3]['moles']
        moles_water_formed[item] = moles_water
    total_mass_acid = sum(mass_to_neutralize.values())*(1+excess_acid)
    acid_consumed = sum(mass_to_neutralize.values())*percent_leaching
    vol_acid = total_mass_acid / Compound(ACID).molar_mass()/acid_conc * 1000
    mass_water_added = vol_acid-total_mass_acid/NaHSO4_DENSITY
    return acid_consumed, total_mass_acid, mass_to_neutralize, vol_acid,mass_water_added,moles_sulphate_formed,moles_water_formed,moles_abg_salt_formed

def first_pre_plating_leachate(slag_comp_normalized,mass_Al2O3,moles_sulphate_formed,mass_water_added,moles_water_formed,
                               mass_water_added_p,moles_ABG_salt_formed,percent_leaching,mass_water_formed_p,mass_to_neutralize,mass_AlPO4):
    """
    Calculates composition of first pre-plating leachate.
    """
    leachate_composition = {}
    pre_plating_leachate_water = {}
    pre_plating_leachate_abg = {}
    for item in FIRST_LEACHATE_SALTS:
        if item == 'Al2O3':
            salt = NEUTRALIZATION_PRODUCTS[item]
            leachate_composition[salt]=((slag_comp_normalized[item]-mass_Al2O3)/Compound(item).molar_mass()*moles_sulphate_formed[item]
                        *Compound(str(salt)).molar_mass()*percent_leaching)
            pre_plating_leachate_water[item] = ((slag_comp_normalized[item]-mass_Al2O3)/Compound(item).molar_mass()*moles_water_formed[item])
            pre_plating_leachate_abg[item] = ((slag_comp_normalized[item]-mass_Al2O3)/Compound(item).molar_mass()*moles_ABG_salt_formed[item])
        else:
            salt = NEUTRALIZATION_PRODUCTS[item]
            leachate_composition[salt] = (slag_comp_normalized[item]/Compound(item).molar_mass()*moles_sulphate_formed[item]
                    * Compound(str(salt)).molar_mass() * percent_leaching)
            pre_plating_leachate_water[item] = slag_comp_normalized[item]/Compound(item).molar_mass()*moles_water_formed[item]
            pre_plating_leachate_abg[item] = slag_comp_normalized[item]/ Compound(item).molar_mass()*moles_ABG_salt_formed[item]
    total_pre_plating_leachate_water = ((sum(pre_plating_leachate_water.values()) + slag_comp_normalized['CaO']/
            Compound('CaO').molar_mass()*moles_water_formed['CaO'])*percent_leaching*Compound('H2O').molar_mass()+
            mass_water_added+mass_water_formed_p-mass_water_added_p)
    total_pre_plating_leachate_abg = ((sum(pre_plating_leachate_abg.values()) + slag_comp_normalized['CaO'] /
                                       Compound('CaO').molar_mass() * moles_ABG_salt_formed['CaO'])
                                      * percent_leaching * Compound('Na2SO4').molar_mass())
    total_pre_plating_leachate_acid = sum(mass_to_neutralize.values())* (1 - percent_leaching + EXCESS_ACID)
    solution_volume = total_pre_plating_leachate_water / H2O_DENSITY + total_pre_plating_leachate_acid / NaHSO4_DENSITY
    leachate_composition['H2O'] = total_pre_plating_leachate_water
    leachate_composition['Na2SO4'] = total_pre_plating_leachate_abg
    leachate_composition['NaHSO4'] = total_pre_plating_leachate_acid
    leachate_composition['AlPO4'] = mass_AlPO4
    return leachate_composition, solution_volume

def physical_separation(slag_comp_normalized,moles_sulphate_formed,precent_leaching):
    """
    Calculates amount of solids present in the leachate and physical separation.
    """
    CaSO4_undissolved = (slag_comp_normalized['CaO'] / Compound('CaO').molar_mass() * moles_sulphate_formed['CaO']
                         * Compound('CaSO4').molar_mass() * precent_leaching)
    TiO2_undissolved = slag_comp_normalized['TiO2']
    SiO2_undissolved = slag_comp_normalized['SiO2']
    SiO2_in_CaSO4 = SiO2_undissolved * PERCENT_SiO2_IN_CaSO4
    CaSO4_separated = CaSO4_undissolved * PERCENT_SEPARATION_CaSO4
    return SiO2_undissolved, SiO2_in_CaSO4, CaSO4_separated

def CaSO4_dissolution(base_conc,CaSO4_separated):
    """
    Calculates products of CaSO4 dissolution.
    """
    r_Ca = Reaction.by_formula('CaSO4 + NaOH --> Ca(OH)2 + Na2SO4')
    r_Ca.balance()
    moles_base_Ca = r_Ca.get_amounts(1, moles=1)[1]['moles']
    moles_ABG_salt_Ca = r_Ca.get_amounts(1, moles=1)[3]['moles']
    moles_CaOH2_Ca = r_Ca.get_amounts(1, moles=1)[2]['moles']
    total_base_CaSO4 = CaSO4_separated / Compound('CaSO4').molar_mass() * Compound('NaOH').molar_mass() * moles_base_Ca*(1+EXCESS_BASE_CaSO4_DISSOLUTION)
    CaOH2_produced = CaSO4_separated / Compound('CaSO4').molar_mass() * Compound(
        'Ca(OH)2').molar_mass() * moles_CaOH2_Ca
    ABG_salt_produced_Ca = CaSO4_separated / Compound('CaSO4').molar_mass() * Compound(
        'Na2SO4').molar_mass() * moles_ABG_salt_Ca
    vol_solution_required = total_base_CaSO4/Compound('NaOH').molar_mass()/base_conc*1000
    vol_water_added_Ca = vol_solution_required-total_base_CaSO4/NaOH_DENSITY
    return CaOH2_produced,ABG_salt_produced_Ca,vol_water_added_Ca,total_base_CaSO4, vol_solution_required

def CaSO4_thickener(CaOH2_produced):
    """
    Calculates
    """
    CaOH2_furnace = CaOH2_produced * CaOH2_PRECENT_SEPARATION
    r_CaOH2 = Reaction.by_formula('Ca(OH)2 --> CaO + H2O')
    r_CaOH2.balance()
    mass_CaO = r_CaOH2.get_amounts(1, grams=CaOH2_furnace)[1]['grams']
    mass_steam_furnace = r_CaOH2.get_amounts(1, grams=CaOH2_furnace)[2]['grams']
    return mass_CaO,mass_steam_furnace

def acid_neutralization(base_conc,leachate_composition):
    """
    Calculates the volume of the base and water required to neutralize the acid in the leachate.
    """
    r_neutralization = Reaction.by_formula('NaHSO4 + NaOH --> Na2SO4 + H2O')
    r_neutralization.balance()
    moles_base_neutralization = r_neutralization.get_amounts(1, moles=1)[1]['moles']
    mass_base_neutralization = r_neutralization.get_amounts(1, grams=leachate_composition['NaHSO4'])[1]['grams']
    moles_water_neutralization = r_neutralization.get_amounts(1, moles=1)[3]['moles']
    mass_water_neutralization = r_neutralization.get_amounts(1, grams=leachate_composition['NaHSO4'])[3]['grams']
    moles_ABG_salt_neutralization = r_neutralization.get_amounts(1, moles=1)[2]['moles']
    vol_base_neutralization = mass_base_neutralization / Compound('NaOH').molar_mass() * 1000/base_conc
    vol_water_added_neutralization = vol_base_neutralization - mass_base_neutralization / Compound('Mg(OH)2').molar_mass()
    return vol_base_neutralization,vol_water_added_neutralization, moles_ABG_salt_neutralization, moles_water_neutralization

def first_pre_plating_leachate_neutralized(leachate_composition,vol_water_added_neutralization,moles_ABG_salt_neutralization,moles_water_neutralization):
    neutralized_leachate_composition = leachate_composition.copy()
    first_pre_plating_leachate_conc = {}
    neutralized_leachate_composition['NaHSO4']=0
    neutralized_leachate_composition['H2O'] = (leachate_composition['H2O']+ vol_water_added_neutralization +
                                            leachate_composition['NaHSO4'] / Compound('NaHSO4').molar_mass() *
                                            Compound('H2O').molar_mass() * moles_water_neutralization)
    neutralized_leachate_composition['Na2SO4'] = (leachate_composition['NaHSO4']/Compound('NaHSO4').molar_mass()
                                           *Compound('Na2SO4').molar_mass()*moles_ABG_salt_neutralization
                                           +leachate_composition['Na2SO4'])
    for salt in FIRST_LEACHATE_SALTS.values():
        if salt == 'Na2SO4':
            first_pre_plating_leachate_conc[str(salt)] = neutralized_leachate_composition['Na2SO4'] / Compound(
                salt).molar_mass() / neutralized_leachate_composition['H2O'] * 1000
        else:
            first_pre_plating_leachate_conc[str(salt)] = leachate_composition[salt] / Compound(
                salt).molar_mass() / neutralized_leachate_composition['H2O'] * 1000
    return first_pre_plating_leachate_conc, neutralized_leachate_composition

def precipitation(base_conc,neutralized_leachate_composition):
    """
    Calculates mass of reactants and products used in precipitation.
    """
    mass_ABG_salt_precipitation = {}
    mass_hydroxide_precipitation = {}
    mass_base_precipitation = {}
    vol_solution_precipitation = {}
    vol_water_precipitation = {}
    for item in PRECIPITANTS.keys():
        r_salt_precipitation = Reaction.by_formula(f"{item} + NaOH --> {PRECIPITANTS[item]} + Na2SO4")
        r_salt_precipitation.balance()
        moles_base_precipitation = r_salt_precipitation.get_amounts(1, moles=1)[1]['moles']
        moles_ABG_salt_precipitation = r_salt_precipitation.get_amounts(1, moles=1)[3]['moles']
        moles_hydroxide_precipitation = r_salt_precipitation.get_amounts(1, moles=1)[2]['moles']
        mass_base_precipitation[item] = r_salt_precipitation.get_amounts(1, grams=neutralized_leachate_composition[item])[1][
            'grams']
        mass_hydroxide_precipitation[PRECIPITANTS[item]] = r_salt_precipitation.get_amounts(1, grams=neutralized_leachate_composition[item])[2]['grams'] * PERCENT_CONVERSION
        mass_ABG_salt_precipitation[item] = r_salt_precipitation.get_amounts(1, grams=neutralized_leachate_composition[item])[3]['grams']*PERCENT_CONVERSION
        vol_solution_precipitation[item] = mass_base_precipitation[item] / Compound('NaOH').molar_mass()/base_conc*1000
        vol_water_precipitation[item] = vol_solution_precipitation[item] - mass_base_precipitation[item]/NaOH_DENSITY
    total_abg_salt_precipitation = sum(mass_ABG_salt_precipitation.values())
    return mass_hydroxide_precipitation,total_abg_salt_precipitation,mass_base_precipitation

def drying(base_conc,mass_base_precipitation,total_base_CaSO4,mass_hydroxide_precipitation,mass_AlPO4,SiO2_in_CaSO4):
    """

    """
    drying_base = sum(mass_base_precipitation.values()) - total_base_CaSO4 / (1+EXCESS_BASE_CaSO4_DISSOLUTION)*EXCESS_BASE_CaSO4_DISSOLUTION
    drying_vol_solution = drying_base/Compound('NaOH').molar_mass()/base_conc*1000
    drying_water_added = drying_vol_solution-drying_base/NaOH_DENSITY
    drying_mass_precipitate = sum(mass_hydroxide_precipitation.values())+mass_AlPO4+SiO2_in_CaSO4
    drying_mass_water =drying_mass_precipitate/(1-PRECIPITANT_MOISTURE)*PRECIPITANT_MOISTURE
    drying_mass_wet_solids = (drying_mass_precipitate + drying_mass_water)
    return drying_mass_water, drying_mass_wet_solids,drying_water_added

def second_preplating_leachate(neutralized_leachate_composition,mass_hydroxide_precipitation,drying_water_added,vol_water_added_Ca,drying_mass_water,total_abg_salt_precipitation,ABG_salt_produced_Ca):
    """
    Calculates the composition of the second pre-plating leachate
    """
    second_leachate = {}
    for salt in ['FeSO4', 'MgSO4', 'MnSO4']:
        second_leachate[salt] = neutralized_leachate_composition[salt]
    for precipitant in ['Al(OH)3', 'Fe(OH)3', 'Cr(OH)3']:
        second_leachate[precipitant] = mass_hydroxide_precipitation[precipitant] * (1-PERCENT_PRECIPITATION)
    second_leachate['H2O'] = neutralized_leachate_composition['H2O'] + drying_water_added+vol_water_added_Ca-drying_mass_water
    second_leachate['Na2SO4'] = neutralized_leachate_composition['Na2SO4']+total_abg_salt_precipitation+ABG_salt_produced_Ca
    return second_leachate

def FeOH2_precipitation(second_leachate,base_conc):
    """
    Calculates reactants and products used for precipitation of Fe(OH)2 assuming the system is air free.
    """
    r_precip_FeOH2 = Reaction.by_formula('FeSO4 + NaOH --> Fe(OH)2 + Na2SO4')
    r_precip_FeOH2.balance()
    moles_base_FeOH2_precip = r_precip_FeOH2.get_amounts(1, moles=1)[1]['moles']
    mass_base_FeOH2_precip = r_precip_FeOH2.get_amounts(1, grams=second_leachate['FeSO4'])[1]['grams']*PERCENT_CONVERSION
    moles_Na2SO4_FeOH2_precip = r_precip_FeOH2.get_amounts(1, moles=1)[3]['moles']
    mass_Na2SO4_FeOH2_precip = r_precip_FeOH2.get_amounts(1, grams=second_leachate['FeSO4'])[3]['grams']*PERCENT_CONVERSION
    moles_FeOH2_precip = r_precip_FeOH2.get_amounts(1, moles=1)[2]['moles']
    mass_FeOH2_precip = r_precip_FeOH2.get_amounts(1, grams=second_leachate['FeSO4'])[2]['grams']
    vol_solution_FeOH2_precip = mass_base_FeOH2_precip / Compound('NaOH').molar_mass() * 1000 / base_conc
    vol_water_FeOH2_precip = vol_solution_FeOH2_precip - mass_base_FeOH2_precip / NaOH_DENSITY
    return mass_base_FeOH2_precip, mass_Na2SO4_FeOH2_precip,mass_FeOH2_precip,vol_solution_FeOH2_precip,vol_water_FeOH2_precip

def third_preplating_leachate(second_leachate,mass_FeOH2_precip,vol_water_FeOH2_precip,mass_Na2SO4_FeOH2_precip):
    """
    Calculates the composition of the third pre-plating leachate
    """
    third_leachate = second_leachate.copy()
    del third_leachate['FeSO4']
    third_leachate['Fe(OH)2'] = mass_FeOH2_precip*(1-PERCENT_PRECIPITATION)
    third_leachate['H2O'] = (second_leachate['H2O'] + vol_water_FeOH2_precip)
    third_leachate['Na2SO4'] = (second_leachate['Na2SO4'] + mass_Na2SO4_FeOH2_precip)
    return third_leachate

def iron_electroplating(mass_FeOH2_precip, acid_conc):
    """
    Calculates products of iron electroplating.
    """
    FeOH2_amount = mass_FeOH2_precip * PERCENT_PRECIPITATION
    moles_fe = 1
    mass_fe = (FeOH2_amount/Compound('Fe(OH)2').molar_mass()*Compound('Fe').molar_mass()*moles_fe*ELECTROPLATING_CONVERSION)  # g/g slag
    moles_water = 1
    moles_H2SO4 = 1
    mass_H2SO4 = mass_fe / Compound('Fe').molar_mass() * Compound('H2SO4').molar_mass() * moles_H2SO4
    mass_H2O = mass_fe / Compound('Fe').molar_mass() * moles_water * Compound('H2O').molar_mass() #g/g slag

    r_dissolution = Reaction.by_formula('Fe(OH)2 + NaHSO4 --> FeSO4 + Na2SO4 + H2O')
    r_dissolution.balance()
    mass_acid_dissolution = r_dissolution.get_amounts(1, grams=FeOH2_amount)[1]['grams']
    mass_fe_salt_dissolution = r_dissolution.get_amounts(1, grams=FeOH2_amount)[2]['grams']
    mass_water_dissolution = r_dissolution.get_amounts(1, grams=FeOH2_amount)[4]['grams']
    mass_Na2SO4_dissolution = r_dissolution.get_amounts(1, grams=FeOH2_amount)[3]['grams']
    vol_solution_dissolution = (mass_acid_dissolution / Compound('NaHSO4').molar_mass() / acid_conc* 1000 + mass_water_dissolution/H2O_DENSITY)
    vol_water_dissolution = vol_solution_dissolution - mass_acid_dissolution / NaHSO4_DENSITY
    conc_Fe_dissolution = mass_fe_salt_dissolution / Compound('FeSO4').molar_mass() / vol_solution_dissolution * 1000
    conc_Na_dissolution = 2 * mass_Na2SO4_dissolution / Compound('Na2SO4').molar_mass() / vol_solution_dissolution * 1000
    conc_SO4_dissolution = (mass_fe_salt_dissolution / Compound('FeSO4').molar_mass() + mass_Na2SO4_dissolution /
                            Compound('Na2SO4').molar_mass()) / vol_solution_dissolution * 1000
    moles_FeSO4 = r_dissolution.get_amounts(1, grams=FeOH2_amount)[2]['moles']
    return mass_fe,mass_H2O,moles_water,moles_FeSO4,mass_Na2SO4_dissolution,mass_acid_dissolution,conc_Fe_dissolution,conc_Na_dissolution,conc_SO4_dissolution,vol_water_dissolution

def dissolution_H2SO4(moles_FeSO4):
    """
    Dissolution of sulfuric acid.
    """
    r_dissolution_H2SO4 = Reaction.by_formula('H2SO4 + NaOH --> Na2SO4 + H2O')
    r_dissolution_H2SO4.balance()
    mass_abg_salt = r_dissolution_H2SO4.get_amounts(1, moles=moles_FeSO4)[2]['grams']
    moles_base = r_dissolution_H2SO4.get_amounts(1, moles=moles_FeSO4)[1]['moles']
    return mass_abg_salt, moles_base

def precipitation_MgOH2(third_leachate,base_conc):
    """
    Precipitation of Mg(OH)2.
    """
    r_precip_MgOH2 = Reaction.by_formula('MgSO4 + NaOH --> Mg(OH)2 + Na2SO4')
    r_precip_MgOH2.balance()
    mass_NaOH = r_precip_MgOH2.get_amounts(1, grams=third_leachate['MgSO4'])[1]['grams']
    mass_MgOH2 = r_precip_MgOH2.get_amounts(1, grams=third_leachate['MgSO4'])[2]['grams']
    mass_abg = r_precip_MgOH2.get_amounts(1, grams=third_leachate['MgSO4'])[3]['grams']
    vol_solution = mass_NaOH/ Compound('NaOH').molar_mass() * 1000 / base_conc
    vol_water = vol_solution- mass_NaOH / NaOH_DENSITY
    return mass_NaOH,mass_MgOH2,mass_abg,vol_water

def MgO_furnace(mass_MgOH2):
    """
    MgO furnace.
    """
    r_MgOH2 = Reaction.by_formula('Mg(OH)2 --> MgO + H2O')
    r_MgOH2.balance()
    mass_MgO = r_MgOH2.get_amounts(1, grams=mass_MgOH2)[1]['grams']
    mass_steam_MgO_furnace = r_MgOH2.get_amounts(1, grams=mass_MgOH2)[2]['grams']
    return mass_MgO

def fourth_preplating_leachate(third_leachate,mass_MgO,mass_abg_Mg_precip,vol_water_Mg_precip):
    """
    Calculates the composition of the fourth pre-plating leachate
    """
    fourth_leachate = {'Fe(OH)2': third_leachate['Fe(OH)2'], 'Al(OH)3': third_leachate['Al(OH)3'],
                       'Mg(OH)2': mass_MgO * (1 - PERCENT_PRECIPITATION), 'MnSO4': third_leachate['MnSO4'],
                       'H2O': third_leachate['H2O']+vol_water_Mg_precip, 'Na2SO4': third_leachate['Na2SO4'] + mass_abg_Mg_precip}
    return fourth_leachate

def precipitation_MnO2(fourth_leachate, base_conc):
    """
    Precipitation of Mn3O4. Chemlib balanced incorrectly so had balance manually.
    Equation: 2MnSO4 + 4NaOH + O2 → 2MnO2 + 2Na2SO4 + 2H2O
    """
    moles_base_Mn_precip = 2
    moles_O2 = 0.5
    moles_ABG_Mn_precip = 1
    moles_MnO2_precip = 1
    moles_water_Mn_precip = 1
    mass_base_Mn_precip =fourth_leachate['MnSO4']/Compound('MnSO4').molar_mass()*moles_base_Mn_precip*Compound('NaOH').molar_mass()
    mass_MnO2 = (fourth_leachate['MnSO4'] / Compound('MnSO4').molar_mass() * Compound('Mn3O4').molar_mass() * moles_MnO2_precip *PERCENT_CONVERSION)
    water_produced = (fourth_leachate['MnSO4'] / Compound('MnSO4').molar_mass() * Compound('H2O').molar_mass()
                            * moles_water_Mn_precip *PERCENT_CONVERSION)
    mass_ABG = (fourth_leachate['MnSO4'] / Compound('MnSO4').molar_mass() * Compound('Na2SO4').molar_mass()
                          * moles_ABG_Mn_precip *PERCENT_CONVERSION)
    mass_O2 = fourth_leachate['MnSO4'] / Compound('MnSO4').molar_mass()*moles_O2*Compound('O2').molar_mass()
    vol_solution= mass_base_Mn_precip / Compound('NaOH').molar_mass() * 1000/ base_conc
    water_added = vol_solution - mass_base_Mn_precip /NaOH_DENSITY
    return mass_MnO2, water_produced, water_added, mass_ABG, mass_base_Mn_precip, mass_O2

def final_composition(fourth_leachate, water_produced_Mn, water_added_Mn,mass_ABG_Mn,mass_abg_salt_H2SO4,mass_Na2SO4_dissolution):
    """
    Calculates the composition of the final pre-plating leachate
    """
    final_composition = {'Fe(OH)2': fourth_leachate['Fe(OH)2'],
                      'Al(OH)3': fourth_leachate['Al(OH)3'],
                      'Mg(OH)2': fourth_leachate['Mg(OH)2'],
                      'MnSO4': fourth_leachate['MnSO4']*(1-PERCENT_PRECIPITATION),
                      'H2O': (fourth_leachate['H2O'] + water_produced_Mn + water_added_Mn),
                      'Na2SO4': (fourth_leachate['Na2SO4'] + mass_ABG_Mn + mass_Na2SO4_dissolution + mass_abg_salt_H2SO4)}
    return final_composition

def ion_exchange(final_leachate):
    """
    Ion exchange process.
    """
    ABG_remaining = final_leachate['Na2SO4'] * (1-PERCENT_ABG_LOSS)
    return ABG_remaining

def salt_refill(total_acid_used,total_base_used,ABG_remaining, mass_fe):
    moles_acid_per_mole_salt = 1
    moles_base_per_mole_salt = 1
    salt_required = max(total_acid_used / moles_acid_per_mole_salt * Compound('Na2SO4').molar_mass(),
                        total_base_used / moles_base_per_mole_salt * Compound('Na2SO4').molar_mass())
    salt_refill = salt_required - ABG_remaining * Compound('Na2SO4').molar_mass() #g/g slag
    NaOH_refill = (salt_refill*Compound('NaOH').molar_mass()/Compound('Na2SO4').molar_mass()/
                   mass_fe*(moles_acid_per_mole_salt+moles_base_per_mole_salt)) #t/t Fe
    return NaOH_refill

def deionised_water(mass_H2O_EW, H2O_ABG,mass_fe):
    DI_water = (H2O_ABG*Compound('H2O').molar_mass()*constants.kg_T)+(mass_H2O_EW/mass_fe) #tonne/tonne Fe
    return DI_water