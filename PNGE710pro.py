# import math
# import pandas as pd

# pd.set_option("display.precision", 5)

# # -----------------------------
# # Given data (Example 4.8.1)
# # This is the class example
# # -----------------------------
# # Hole and string geometry
# dh = 7.875        # hole dia, in
# Ldp = 14300       # drill pipe length, ft
# Ldc = 700         # drill collar length, ft
# od_dp = 4.5       # drill pipe OD, in
# id_dp = 3.826     # drill pipe ID, in
# od_dc = 6.25      # drill collar OD, in
# id_dc = 2.75      # drill collar ID, in

# # Pulling speed
# v_pull = 4.0      # ft/s

# # Mud properties
# rho_mud = 10      # ppg
# mu = 60           # 60 cp
# yp = 10           # yield point, lbf/100ft²

# # Bit nozzles
# n_nozzles = 3
# d_nozzle = 11/32  # inches
# A_noz = n_nozzles * (math.pi/4) * d_nozzle**2  # in²
# A_n = A_noz / 144  # ft²

# # -----------------------------
# # Unit conversions
# # -----------------------------
# in_to_ft = 1/12
# ft_to_in = 12

# # Cross sections (ft²)
# A_dc = math.pi/4 * (od_dc * in_to_ft)**2
# A_dp = math.pi/4 * (od_dp * in_to_ft)**2
# A_hole = math.pi/4 * (dh * in_to_ft)**2
# A_id_dc = math.pi/4 * (id_dc * in_to_ft)**2
# A_id_dp = math.pi/4 * (id_dp * in_to_ft)**2

# # Total displaced volume rate at bottom
# qt1 = v_pull * (A_dc - A_n)  # ft³/s
# fa = 0.5

# # Flow through the jet bits
# qi1 = (1 - fa) * qt1
# # Flow through drill collar
# qi2 = qi1 - v_pull * (A_id_dc - A_n)
# # Flow through the drill pipe
# qi3 = qi2 - v_pull * (A_id_dp - A_id_dc)

# # Mean fluid velocity through bits
# vi1 = qi1 / A_n
# vi2 = qi2 / A_id_dc
# vi3 = qi3 / A_id_dp

# # Effective velocities
# vie1 = vi1 + v_pull
# vie2 = vi2 + v_pull
# vie3 = vi3 + v_pull

# # Flow rate around drill collars
# qa1 = fa * qt1
# qa2 = qa1 - v_pull * (A_dc - A_dp)

# # Annular fluid velocities
# va1 = qa1 / (A_hole - A_dc)
# va2 = qa2 / (A_hole - A_dp)

# print(f"A_dp = {A_dp:.4f}")

# # -----------------------------
# # Pressure loss functions
# # -----------------------------
# def laminar_vae(d_od, va_i):
#     a = d_od / dh
#     K = (a**2 - 2*a**2*math.log(a) - 1) / (2 * (1 - a**2) * math.log(a))
#     return va_i + K * v_pull

# def turbulent_vae(d_od, va_i):
#     a = d_od / dh
#     K = (math.sqrt((a**4 + a) / (1 + a)) - a**2) / (1 - a**2)
#     return va_i + K * v_pull

# # Effective outside velocity (laminar)
# vae1_l = laminar_vae(od_dc, va1)
# vae2_l = laminar_vae(od_dp, va2)

# # Effective outside velocity (turbulent)
# vae1_t = turbulent_vae(od_dc, va1)
# vae2_t = turbulent_vae(od_dp, va2)

# Qf = qi1 * 60 * 7.48
# dp_bit = (rho_mud * Qf**2) / (10838 * A_noz**2)

# def dp_lossi_laminar(mu, v, d, l):
#     return mu * v / (1500 * d**2) * l

# def dp_losso_laminar(mu, v, d2, d1, l):
#     return mu * v * l / (1000 * (d2 - d1)**2)

# def dp_lossi_turbulent(rho, v, mu, d, l):
#     return rho**0.75 * v**1.75 * mu**0.25 / (1800 * d**1.25) * l

# def dp_losso_turbulent(rho, v, mu, d2, d1, l):
#     return rho**0.75 * v**1.75 * mu**0.25 / (1396 * (d2 - d1)**1.25) * l

# # Inside losses
# dp_dc_il = dp_lossi_laminar(mu, vie2, id_dc, Ldc)
# dp_dc_it = dp_lossi_turbulent(rho_mud, vie2, mu, id_dc, Ldc)
# dp_dc_i = max(dp_dc_it, dp_dc_il)

# dp_dp_il = dp_lossi_laminar(mu, vie3, id_dp, Ldp)
# dp_dp_it = dp_lossi_turbulent(rho_mud, vie3, mu, id_dp, Ldp)
# dp_dp_i = max(dp_dp_it, dp_dp_il)

# sum_dpin = dp_dp_i + dp_dc_i + dp_bit

# # Outside losses
# # vae1 = max(vae1_l, vae1_t)
# # vae2 = max(vae2_l, vae2_t)

# dp_dc_ol = dp_losso_laminar(mu, (vae1_l), dh, od_dc, Ldc)
# dp_dc_ot = dp_losso_turbulent(rho_mud, (vae1_t), mu, dh, od_dc, Ldc)
# dp_dc_o = max(dp_dc_ol, dp_dc_ot)
# print(f"dp_dc_ol = {dp_dc_ol:.4f}")
# print(f"dp_dc_ot = {dp_dc_ot:.4f}")


# print(f"dp_dc_o = {dp_dc_o:.4f}")

# dp_dp_ol = dp_losso_laminar(mu, (vae2_l), dh, od_dp, Ldp)
# dp_dp_ot = dp_losso_turbulent(rho_mud, (vae2_t), mu, dh, od_dp, Ldp)
# dp_dp_o = max(dp_dp_ol, dp_dp_ot)
# print(f"dp_dp_ol = {dp_dp_ol:.4f}")
# print(f"dp_dp_ot = {dp_dp_ot:.4f}")
# print(f"dp_dp_o = {dp_dp_o:.4f}")

# sum_dpout = dp_dp_o + dp_dc_o

# # print(f"dpdcout = {dp_dc_o:.4f}")
# # print(f"dpdpout = {dp_dp_o:.4f}")
# print(f"dppipin = {sum_dpin:.4f}")
# print(f"dppipout = {sum_dpout:.4f}")

# # print(f"va1 = {va1:.4f}")
# # print(f"va2 = {va2:.4f}")
# # # print(f"vae1_l = {vae1_l:.4f}")
# # # print(f"vae2_l = {vae2_l:.4f}")
# # # print(f"vae1_t = {vae1_t:.4f}")
# # print(f"vae2_t = {vae2_t:.4f}")
# # print(f"dpbit = {dp_bit:.4f}")

import math
import pandas as pd
from scipy.optimize import brentq
import streamlit as st

# Set display precision for pandas output
pd.set_option("display.precision", 4)

# -----------------------------
# 1. Calculation Functions (Unchanged)
# -----------------------------
# Define a placeholder for the hole diameter (dh) as it's used globally in helper funcs
# This is a key part of the refactoring: Streamlit will pass the *actual* dh from the main
# function call, but we need a placeholder for the global-like functions.
HOLE_DIAMETER_GLOBAL = 7.875 

def get_K_laminar(d_od, dh):
    a = d_od / dh
    return (a**2 - 2*a**2*math.log(a) - 1) / (2 * (1 - a**2) * math.log(a))

def get_K_turbulent(d_od, dh):
    a = d_od / dh
    return (math.sqrt((a**4 + a) / (1 + a)) - a**2) / (1 - a**2)

def laminar_vae(d_od, va_i, v_pull, dh): # Added v_pull and dh as arguments
    K = get_K_laminar(d_od, dh)
    return va_i + K * v_pull

def turbulent_vae(d_od, va_i, v_pull, dh): # Added v_pull and dh as arguments
    K = get_K_turbulent(d_od, dh)
    return va_i + K * v_pull

def dp_lossi_laminar(mu, v, d, l):
    return mu * v / (1500 * d**2) * l

def dp_losso_laminar(mu, v, d2, d1, l):
    return mu * v * l / (1000 * (d2 - d1)**2)

def dp_lossi_turbulent(rho, v, mu, d, l):
    return rho**0.75 * v**1.75 * mu**0.25 / (1800 * d**1.25) * l

def dp_losso_turbulent(rho, v, mu, d2, d1, l):
    return rho**0.75 * v**1.75 * mu**0.25 / (1396 * (d2 - d1)**1.25) * l

# -----------------------------
# 2. Main Streamlit App and Solver
# -----------------------------

st.title("Drill String Surging & Swabbing Pressure Solver")
st.markdown("Calculate the fractional annular flow ($f_a$) that balances pressure losses during pipe movement.")

# --- SIDEBAR INPUTS ---
# Organize inputs in a sidebar for a cleaner main page
with st.sidebar:
    st.header("1. Geometry & Fluid Inputs")
    
    # Geometry
    dh = st.number_input("Hole Diameter ($d_h$, in)", value=7.875, min_value=1.0, step=0.1)
    Ldp = st.number_input("Drill Pipe Length ($L_{dp}$, ft)", value=14300, min_value=100, step=100)
    Ldc = st.number_input("Drill Collar Length ($L_{dc}$, ft)", value=700, min_value=100, step=100)
    
    st.subheader("Pipe Specifications")
    od_dp = st.number_input("DP OD ($OD_{dp}$, in)", value=4.5, min_value=1.0, step=0.1)
    id_dp = st.number_input("DP ID ($ID_{dp}$, in)", value=3.826, min_value=0.1, step=0.01)
    od_dc = st.number_input("DC OD ($OD_{dc}$, in)", value=6.25, min_value=1.0, step=0.1)
    id_dc = st.number_input("DC ID ($ID_{dc}$, in)", value=2.75, min_value=0.1, step=0.01)
    
    st.subheader("Fluid & Operation")
    v_pull = st.number_input("Pulling Velocity ($v_{pull}$, ft/s)", value=4.0, min_value=0.1, step=0.1)
    rho_mud = st.number_input("Mud Density ($\rho_{mud}$, ppg)", value=10.0, min_value=5.0, step=0.1)
    mu = st.number_input("Viscosity ($\mu$, cp)", value=60.0, min_value=1.0, step=1.0)
    
    st.subheader("Bit Nozzles")
    n_nozzles = st.number_input("Number of Nozzles ($N_{noz}$)", value=3, min_value=1, step=1)
    d_nozzle = st.number_input("Nozzle Diameter (in)", value=11/32, format="%.4f", min_value=0.01)
    
    # Optimization range (fa)
    min_fa = st.slider("Min Fa Search Range", 0.01, 1.0, 0.1, 0.01)
    max_fa = st.slider("Max Fa Search Range", 0.01, 1.0, 0.9, 0.01)


# Pass all inputs into the main function
def calculate_system(fa, inputs):
    """Calculates the system state for a given fa (fraction annular flow) and inputs."""
    
    # Unpack inputs
    dh, Ldp, Ldc, od_dp, id_dp, od_dc, id_dc, v_pull, rho_mud, mu, n_nozzles, d_nozzle = inputs

    # --- Geometry Calculations (Need to be recalculated if inputs change) ---
    in_to_ft = 1/12
    A_noz = n_nozzles * (math.pi/4) * d_nozzle**2 
    A_n = A_noz / 144  # ft²

    A_dc = math.pi/4 * (od_dc * in_to_ft)**2
    A_dp = math.pi/4 * (od_dp * in_to_ft)**2
    A_hole = math.pi/4 * (dh * in_to_ft)**2
    A_id_dc = math.pi/4 * (id_dc * in_to_ft)**2
    A_id_dp = math.pi/4 * (id_dp * in_to_ft)**2

    # Total displaced volume rate at bottom
    qt1 = v_pull * (A_dc - A_n) 

    # --- Flow Distribution ---
    qi1 = (1 - fa) * qt1
    qi2 = qi1 - v_pull * (A_id_dc - A_n)
    qi3 = qi2 - v_pull * (A_id_dp - A_id_dc)
    
    qa1 = fa * qt1
    qa2 = qa1 - v_pull * (A_dc - A_dp)

    # --- Velocities ---
    # Inside velocities
    # Need error handling for division by zero if geometry is poor
    try:
        vi1 = qi1 / A_n
        vi2 = qi2 / A_id_dc
        vi3 = qi3 / A_id_dp
    except ZeroDivisionError:
        st.error("Error: Internal pipe area is zero. Check input IDs.")
        return None
    
    # Effective Inside Velocities
    vie2 = vi2 + v_pull
    vie3 = vi3 + v_pull

    # Annular velocities
    try:
        va1 = qa1 / (A_hole - A_dc)
        va2 = qa2 / (A_hole - A_dp)
    except ZeroDivisionError:
        st.error("Error: Annular area is zero. Check pipe/collar ODs vs. Hole Dia.")
        return None

    # Effective Outside Velocities - need to pass dh and v_pull now
    vae1_l = laminar_vae(od_dc, va1, v_pull, dh)
    vae1_t = turbulent_vae(od_dc, va1, v_pull, dh)
    
    vae2_l = laminar_vae(od_dp, va2, v_pull, dh)
    vae2_t = turbulent_vae(od_dp, va2, v_pull, dh)

    # --- Pressure Drops ---
    # 1. Bit
    Qf = qi1 * 60 * 7.48 # GPM
    try:
        dp_bit = (rho_mud * Qf**2) / (10838 * A_noz**2)
    except ZeroDivisionError:
        dp_bit = float('inf')

    # 2. Inside String
    dp_dc_il = dp_lossi_laminar(mu, vie2, id_dc, Ldc)
    dp_dc_it = dp_lossi_turbulent(rho_mud, vie2, mu, id_dc, Ldc)
    dp_dc_i = max(dp_dc_it, dp_dc_il)

    dp_dp_il = dp_lossi_laminar(mu, vie3, id_dp, Ldp)
    dp_dp_it = dp_lossi_turbulent(rho_mud, vie3, mu, id_dp, Ldp)
    dp_dp_i = max(dp_dp_it, dp_dp_il)

    sum_dpin = dp_dp_i + dp_dc_i + dp_bit

    # 3. Outside String (Annulus)
    dp_dc_ol = dp_losso_laminar(mu, vae1_l, dh, od_dc, Ldc)
    dp_dc_ot = dp_losso_turbulent(rho_mud, vae1_t, mu, dh, od_dc, Ldc)
    dp_dc_o = max(dp_dc_ol, dp_dc_ot)

    dp_dp_ol = dp_losso_laminar(mu, vae2_l, dh, od_dp, Ldp)
    dp_dp_ot = dp_losso_turbulent(rho_mud, vae2_t, mu, dh, od_dp, Ldp)
    dp_dp_o = max(dp_dp_ot, dp_dp_ol)

    sum_dpout = dp_dp_o + dp_dc_o

    return {
        "fa": fa,
        "sum_dpin": sum_dpin,
        "sum_dpout": sum_dpout,
        "diff": sum_dpin - sum_dpout,
         # ... (Original returned values: fa, sum_dpin, sum_dpout, diff, etc.) ...
    
    # INDIVIDUAL PRESSURE DROPS (Final values used in summation)
    "dp_bit": dp_bit,
    "dp_dp_i": dp_dp_i,
    "dp_dc_i": dp_dc_i,
    "dp_dp_o": dp_dp_o,
    "dp_dc_o": dp_dc_o,

    # DETAILED INSIDE (PIPE) PRESSURE BREAKDOWN
    # Drill Pipe (DP)
    "dp_dp_il": dp_dp_il, # DP Inside Laminar
    "dp_dp_it": dp_dp_it, # DP Inside Turbulent
    # Drill Collar (DC)
    "dp_dc_il": dp_dc_il, # DC Inside Laminar
    "dp_dc_it": dp_dc_it, # DC Inside Turbulent

    # DETAILED OUTSIDE (ANNULUS) PRESSURE BREAKDOWN
    # Drill Pipe (DP) Annulus
    "dp_dp_ol": dp_dp_ol, # DP Annulus Laminar
    "dp_dp_ot": dp_dp_ot, # DP Annulus Turbulent
    # Drill Collar (DC) Annulus
    "dp_dc_ol": dp_dc_ol, # DC Annulus Laminar
    "dp_dc_ot": dp_dc_ot,  # DC Annulus Turbulent
    "va1": va1,
       "va2": va2,
       "vi1": vi1,
       "vi2": vi2,
       "vi3": vi3,
        "vie2": vie2,
        "vie3": vie3,
        "vae1_l": vae1_l,
        "vae1_t": vae1_t,
        "vae2_l": vae2_l,
        "vae2_t": vae2_t,
        "K_lam_dc": get_K_laminar(od_dc, dh),
        "K_turb_dc": get_K_turbulent(od_dc, dh),
        "K_lam_dp": get_K_laminar(od_dp, dh),
        "K_turb_dp": get_K_turbulent(od_dp, dh)
    }

# --- Main Logic ---

# Package all inputs into a tuple to pass to the calculation functions
inputs = (dh, Ldp, Ldc, od_dp, id_dp, od_dc, id_dc, v_pull, rho_mud, mu, n_nozzles, d_nozzle)

def objective_function(fa):
    """Wrapper for brentq solver."""
    res = calculate_system(fa, inputs)
    # Handle the error case
    if res is None:
        return float('inf')
    return res['diff']

try:
    # Brent's method to find fa where objective_function is 0
    fa_solution = brentq(objective_function, min_fa, max_fa)
    
    # Get the full details for the solved fa
    final_results = calculate_system(fa_solution, inputs)

    # -----------------------------
    # 3. Display Results
    # -----------------------------
    st.header("2. Solution Results")
    st.success(f"**Convergence Successful:** The solved fractional annular flow is $f_a = {fa_solution:.4f}$")

    # Create DataFrame for nice table display
    display_keys = [
        "fa", 
        "sum_dpin", 
        "sum_dpout", 
         # 1. Total Section Pressures
    "dp_bit", 
    "dp_dp_i", 
    "dp_dc_i", 
    "dp_dp_o", 
    "dp_dc_o",
    
    # 2. Detailed Inside (Pipe) Pressures
    "dp_dp_il", 
    "dp_dp_it", 
    "dp_dc_il", 
    "dp_dc_it",
    
    # 3. Detailed Outside (Annulus) Pressures
    "dp_dp_ol", 
    "dp_dp_ot", 
    "dp_dc_ol", 
    "dp_dc_ot",
     "va1",
       "va2",
       "vi1",
       "vi2",
       "vi3",
    
        "K_lam_dc", "K_turb_dc", 
        "K_lam_dp", "K_turb_dp",
        "vie2", "vie3", 
        "vae1_l", "vae1_t", 
        "vae2_l", "vae2_t"
    ]

    df = pd.DataFrame([final_results])
    df_transposed = df[display_keys].T
    df_transposed.columns = ["Calculated Value"]
    df_transposed.index.name = "Parameter"
    
    st.subheader("Summary of Calculated Values")
    st.dataframe(df_transposed, use_container_width=True)

    st.subheader("Convergence Check")
    col1, col2, col3 = st.columns(3)
    col1.metric("Inner Pressure Loss (Pin)", f"{final_results['sum_dpin']:.4f} psi")
    col2.metric("Annular Pressure Loss (Pout)", f"{final_results['sum_dpout']:.4f} psi")
    col3.metric("Difference (Pin - Pout)", f"{final_results['diff']:.4e} psi")
    
except ValueError as e:
    st.error(f"**Solver Error:** {e}")
    st.warning("This often means the solution is outside the defined search range (Min/Max Fa) or the flow conditions do not allow a root to exist within that range.")
except Exception as e:
    st.error(f"An unexpected error occurred: {e}")
