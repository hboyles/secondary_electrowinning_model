"""
enthalpy_calcs.py
function for calculating enthalpy of components in EAF
"""
from chemlib import Compound

WT = {
    "Al2O3": 0.0,
    "CaO": 0.348,
    "FeO": 0.3,
    "MgO": 0.12,
    "MnO": 0.0,
    "SiO2": 0.232}

T = 1873.15  # K


def calculate_enthalpy (i,T):
    # Define enthalpy data for pure species (Tmin, Tmax, A, B, C, D, T0, H0)
    thermo_data = {"Fe": [(298, 800, 28.18, -7.32, -2.9, 25.04, 298, 0.0),
            (800, 1000, -263.45, 255.81, 619.23, 0.0, 800, 15600),
            (1000, 1042, -641.91, 696.34, 0.0, 0.0, 1000, 24400),
            (1042, 1060, 1946.25, -1787.5, 0.0, 0.0, 1042, 27300),
            (1060, 1184, -561.95, 334.13, 2912.11, 0.0, 1060, 28500),
            (1184, 1665, 23.99, 8.36, 0.0, 0.0, 1184, 35000),
            (1665, 1809, 24.64, 9.9, 0.0, 0.0, 1665, 53100),
            (1809, 1e6, 46.02, 0.0, 0.0, 0.0, 1809, 72900)],
        "C": [# graphite, T < 1100 K
            (298, 1100, 0.11, 38.94, -1.48, -17.38, 298, 0.0),
            # graphite, T > 1100 K
            (1100, 1e6, 24.43, 0.44, -31.63, 0.0, 1100, 14000)],
        "Si": [(298, 1685, 5.72, 0.59, -0.99, 0, 298, 0.0)],
        "SiO2": [ # --- alpha-cristobalite (T < 540 K)
        (298, 540, 46.9, 31.51, -10.08, 0.0, 298, -908300),
        # --- beta-cristobalite (540 ≤ T < 2000 K)
        (540, 2000, 71.63, 1.88, -39.06, 0.0, 540, -894000),
        # --- liquid (T ≥ 2000 K)
        (2000, 1e6, 86.19, 0.0, 0.0, 0.0, 2000, -781600),],
        "CaO": [(298, 1685, 50.42, 4.18, -8.49, 0, 298, -634900)],
        "MgO": [(298, 1685, 48.99, 3.43, -11.34, 0, 298, -601600)],
        "O2": [# gas phase (single range)
            (298, 1685, 29.96, 4.184, -1.67, 0, 298, 0)],
        "CO": [# gas phase (single range)
            (298, 1e6, 28.41, 4.1, -0.46, 0.0, 298, -110500)],
        "CO2": [# gas phase (single range)
            (298, 1e6, 44.14, 9.04, -8.54, 0.0, 298, -393500)]}

    segments = thermo_data[i]

    #Cp integral
    def integrate_cp(H0, A, B, C, D, T0, T):
        dH_pure = H0+(T-T0)*A+B/(2*1000)*(T**2-T0**2)-(C*1e5)*(1/T-1/T0)+(D/1e6)*(T**3-T0**3)
        return dH_pure

    #Isolating correct segment for Cp data
    dH=0
    for Tmin, Tmax, A, B, C, D, T0, H0 in segments:
        if Tmin <= T < Tmax:
            dH= integrate_cp(H0,A,B,C,D,T0,T)

    return dH

def slag_enthalpy (WT,T):
    #Calculating mole fraction
    wt = {k: v / 100.0 for k, v in WT.items()}

    #Molar masses (g/mol)
    M = {"AlO1.5": Compound('Al2O3').molar_mass()/2,   # Al2O3 expressed as AlO1.5
         "CaO": Compound('CaO').molar_mass(),
         "FeO": Compound('FeO').molar_mass(),
         "MgO": Compound('MgO').molar_mass(),
         "MnO": Compound('MnO').molar_mass(),
         "SiO2": Compound('SiO2').molar_mass()}

    #Convert wt to moles
    n = {
        "AlO1.5": wt["Al2O3"] / M["AlO1.5"],  # alumina expressed as AlO1.5
        "CaO": wt["CaO"] / M["CaO"],
        "FeO": wt["FeO"] / M["FeO"],
        "MgO": wt["MgO"] / M["MgO"],
        "MnO": wt["MnO"] / M["MnO"],
        "SiO2": wt["SiO2"] / M["SiO2"]}

    #Mole fractions
    n_total = sum(n.values())
    X = {k: v / n_total for k, v in n.items()}

    # Interaction parameters (Björkvall et al., 2001 and other papers by the Seetharaman group at KTH (Stockholm))
    # Format: (i, j): (W1, W3, W5)

    W = {
        ("AlO1.5", "CaO"): (-125997, 6594.66, -44390),
        ("AlO1.5", "FeO"): (-7091.4, 0, 0),
        ("AlO1.5", "MgO"): (-7049.76, -30313.22, 0),
        ("AlO1.5", "MnO"): (-22165.1, -13054.5, 13408),
        ("AlO1.5", "SiO2"): (-10256.9, 27248.2, -10811.9),

        ("CaO", "FeO"): (-45175.2, 10819, 5804.6),
        ("CaO", "MgO"): (-80961.3, 0, 0),
        ("CaO", "MnO"): (-45175.2, 10819, 5804.6),
        ("CaO", "SiO2"): (-42988.5, -414694, -37739),

        ("FeO", "MgO"): (5173.66, 0, 0),
        ("FeO", "MnO"): (0, 0, 0),
        ("FeO", "SiO2"): (-29830, -10264, 26504),

        ("MgO", "MnO"): (0, 0, 0),
        ("MgO", "SiO2"): (-126521, -79099.6, -28086.2),

        ("MnO", "SiO2"): (-89638.2, -35278.3, 43013.3)}

    #Calculate heat of mixing (DHM)
    def calculate_dhm(X, W):
        dhm = 0.0
        for (i, j), (W1, W3, W5) in W.items():
            Xi = X[i]
            Xj = X[j]
            term = Xi * Xj * (W1+ W3 * (Xi - Xj) + W5 * (Xi - Xj) ** 2)
            dhm += term
        return dhm

    DHM = calculate_dhm(X, W)

    #Creating dictionary to store pure species thermodynamic data in the form (X:H1873,Cpa,Cpb,Cpc)
    R = {"AlO1.5": (-683848,71.674,0,0),
        "CaO": (-472643.2, 55.386,0,0),
        "FeO": (-140357.5, 68.199,0,0),
        "MnO": (-244491.7, 61.582,0,0),
        "SiO2": (-799737.2, 71.63, 0.00188,-3906000),
        "MgO": (-449977.5, 60.216,0,0)}

    # Calculate heat of pure species (DHP)
    def calculate_dhp(i, H0, Cpa, Cpb, Cpc):
        dHp = H0+(T-1873)*Cpa+Cpb/2*(T**2-1873**2)-Cpc*(1/T-1/1873)
        return dHp

    DHP = {}
    for i, (H0, Cpa, Cpb, Cpc) in R.items():
        DHP[i] = calculate_dhp(i, H0, Cpa, Cpb, Cpc)

    #Calculate total change in enthalpy in J/mol
    dHT = DHM+sum(X[k] * DHP[k] for k in X)

    # Calculate total change in enthalpy in MJ/kg
    dHT_MJ_kg = dHT/sum(M[k] * X[k] for k in M)/1000

    return dHT
