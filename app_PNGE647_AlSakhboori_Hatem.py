import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import io
import time

# --- Page config ---
st.set_page_config(page_title="Carbon Capture Manager & Comparator", layout="wide")

# --- Session State for Dynamic Inputs ---
if 'custom_opex_rows' not in st.session_state:
    st.session_state.custom_opex_rows = []
if 'custom_revenue_rows' not in st.session_state:
    st.session_state.custom_revenue_rows = []

# --- Helper Functions ---

def capital_recovery_factor(r, n):
    if r == 0: return 1 / n
    return (r * (1 + r) ** n) / ((1 + r) ** n - 1)

# -- OPEX Helpers --
def add_custom_opex():
    new_key = f"custom_opex_{int(time.time() * 1000)}" 
    st.session_state.custom_opex_rows.append(new_key)

def delete_custom_opex(row_key):
    if row_key in st.session_state.custom_opex_rows:
        st.session_state.custom_opex_rows.remove(row_key)

# -- Revenue Helpers --
def add_custom_revenue():
    new_key = f"custom_rev_{int(time.time() * 1000)}" 
    st.session_state.custom_revenue_rows.append(new_key)

def delete_custom_revenue(row_key):
    if row_key in st.session_state.custom_revenue_rows:
        st.session_state.custom_revenue_rows.remove(row_key)

def compute_model(inputs, custom_breakdown_list, custom_revenue_list):
    """
    Performs all engineering and financial calculations.
    """
    r = inputs["discount_rate"]
    n = inputs["project_lifetime_years"]
    co2_tpy = inputs["co2_captured_tpy"]
    capacity_factor = inputs["capacity_factor"]

    # --- 1. CAPEX ---
    crf = capital_recovery_factor(r, n)
    total_capex = (inputs["capture_capex"] + inputs["transport_capex"] + 
                   inputs["storage_capex"] + inputs["other_capex"])
    
    annualized_capex_total = total_capex * crf
    annualized_capex_per_t = annualized_capex_total / (co2_tpy * capacity_factor)
    
    # --- 2. OPEX ---
    energy_opex_per_t = inputs["energy_penalty_mwh_per_t"] * inputs["electricity_price_per_mwh"]
    
    base_opex_per_t = (inputs["fixed_opex_per_t"] + 
                       inputs["variable_opex_per_t"] + 
                       inputs["transport_opex_per_t"] + 
                       inputs["storage_opex_per_t"] + 
                       inputs["other_opex_per_t"])
    
    custom_opex_sum = sum([item[1] for item in custom_breakdown_list])
    opex_total_per_t = base_opex_per_t + energy_opex_per_t + custom_opex_sum

    # --- 3. REVENUE ---
    base_revenue = inputs["credit_price_per_t"]
    custom_revenue_sum = sum([item[1] for item in custom_revenue_list])
    total_revenue_per_t = base_revenue + custom_revenue_sum

    # --- 4. LCO & Financials ---
    LCO_total = annualized_capex_per_t + opex_total_per_t
    
    profit_per_t = total_revenue_per_t - LCO_total
    
    annual_captured_co2 = co2_tpy * capacity_factor
    annual_profit = profit_per_t * annual_captured_co2
    
    # NPV Calculation
    annual_operating_cashflow = (total_revenue_per_t - opex_total_per_t) * annual_captured_co2
    years = range(n + 1)
    cash_flows = [-total_capex] + [annual_operating_cashflow] * n
    discounted_flows = [cf / ((1 + r) ** t) for t, cf in enumerate(cash_flows)]
    npv = sum(discounted_flows)
    
    # --- 5. Prepare Chart Data ---
    breakdown_data = [
        ("Annualized CAPEX", annualized_capex_per_t),
        ("Energy (Elec/Thermal)", energy_opex_per_t),
        ("Fixed OPEX", inputs["fixed_opex_per_t"]),
        ("Variable OPEX", inputs["variable_opex_per_t"]),
        ("Transport", inputs["transport_opex_per_t"]),
        ("Storage", inputs["storage_opex_per_t"]),
        ("Other Defined OPEX", inputs["other_opex_per_t"]),
    ]
    breakdown_data.extend(custom_breakdown_list)
    
    return {
        "LCO_total": LCO_total,
        "total_revenue_per_t": total_revenue_per_t,
        "npv": npv,
        "annual_profit": annual_profit,
        "profit_per_t": profit_per_t,
        "breakdown_data": breakdown_data,
        "npv_chart_data": pd.DataFrame({"Year": years, "Cumulative Cash Flow": np.cumsum(discounted_flows)})
    }


# --- UI Layout ---

st.title("Carbon Capture Manager & Comparator 📊")

main_tabs = st.tabs(["🧮 Calculator & Saver", "⚖️ Compare Scenarios"])

# ==========================================
# TAB 1: CALCULATOR
# ==========================================
with main_tabs[0]:
    st.sidebar.header("Global Project Inputs")
    col_s1, col_s2 = st.sidebar.columns(2)
    co2_captured_tpy = col_s1.number_input("Design Capacity (t/year)", value=1_000_000.0, step=10000.0, format="%.0f")
    capacity_factor = col_s2.number_input("Capacity Factor (%)", value=90, step=1) / 100.0
    project_lifetime_years = col_s1.number_input("Lifetime (years)", value=20, step=1)
    discount_rate = col_s2.number_input("Discount rate (0.08 = 8%)", value=0.08, step=0.01, format="%.3f")
    
    # --- Main Input Form ---
    st.markdown("### 1. Project Economics Inputs")
    
    # 1. REVENUE SECTION
    with st.expander("💰 Revenue Streams", expanded=True):
        st.info("Add all sources of income per ton of CO₂ (e.g., Tax Credits, EOR, Sales).")
        
        # Standard Base Input
        credit_price_per_t = st.number_input("Base Carbon Credit/Tax Credit Price ($/t)", value=85.0, step=1.0, format="%.2f")
        
        # Dynamic Revenue Adder
        st.markdown("---")
        st.button(r"Add Revenue Source ($/t)", on_click=add_custom_revenue)
        
        custom_revenue_list = [] 
        
        for row_key in st.session_state.custom_revenue_rows:
            c1, c2, c3 = st.columns([3, 2, 1])
            r_name = c1.text_input("Source Name", value="New Revenue", key=f"rev_name_{row_key}", label_visibility="collapsed")
            
            # UPDATED: Added format="%.5f" and step=0.00001
            r_val = c2.number_input(
                "$/t", 
                value=0.0, 
                step=0.00001, 
                format="%.5f", 
                key=f"rev_val_{row_key}", 
                label_visibility="collapsed"
            )
            c3.button("Delete", key=f"rev_del_{row_key}", on_click=delete_custom_revenue, args=[row_key])
            
            if r_val > 0:
                custom_revenue_list.append((r_name, r_val))
        
        total_rev_display = credit_price_per_t + sum([x[1] for x in custom_revenue_list])
        st.caption(f"**Total Revenue:** ${total_rev_display:.5f} per ton")

    # 2. CAPEX SECTION
    with st.expander("🏗️ Capital Costs (CAPEX) - $ Million", expanded=False):
        c1, c2, c3, c4 = st.columns(4)
        capture_capex = c1.number_input("Capture Plant Equipment ($M)", value=150.0, step=5.0) * 1e6
        transport_capex = c2.number_input("Pipeline/Transport Infra. ($M)", value=50.0, step=5.0) * 1e6
        storage_capex = c3.number_input("Storage Site & Well Dev. ($M)", value=25.0, step=5.0) * 1e6
        other_capex = c4.number_input("Other/Retrofit CAPEX ($M)", value=10.0, step=5.0) * 1e6

    # 3. OPEX SECTION
    with st.expander("⚙️ Operating Costs (OPEX) - $/ton", expanded=False):
        o1, o2, o3 = st.columns(3)
        fixed_opex_per_t = o1.number_input("Fixed OPEX (Labor, $/t)", value=5.0, step=0.5)
        variable_opex_per_t = o1.number_input("Variable OPEX (Chems, $/t)", value=3.0, step=0.5)
        transport_opex_per_t = o2.number_input("Transport OPEX ($/t)", value=5.0, step=0.5)
        storage_opex_per_t = o2.number_input("Storage OPEX ($/t)", value=10.0, step=0.5)
        other_opex_per_t = o3.number_input("Misc. OPEX ($/t)", value=0.0, step=0.5)
        
        st.markdown("---")
        st.markdown(r"**Energy Costs**")
        e1, e2 = st.columns(2)
        energy_penalty = e1.number_input("Energy Penalty (MWh/t)", value=0.10, step=0.01)
        elec_price = e2.number_input("Electricity Price ($/MWh)", value=50.0, step=1.0)

    # 4. CUSTOM OPEX SECTION
    with st.expander("➕ Custom Recurring Costs (OPEX)", expanded=False):
        st.button(r"Add Custom Cost Item ($/t)", on_click=add_custom_opex)
        
        custom_breakdown_list = [] 
        
        for row_key in st.session_state.custom_opex_rows:
            cc1, cc2, cc3 = st.columns([3, 2, 1])
            c_name = cc1.text_input("Description", value="New Item", key=f"name_{row_key}", label_visibility="collapsed")
            
            # UPDATED: Added format="%.5f" and step=0.00001
            c_val = cc2.number_input(
                "$/t", 
                value=0.0, 
                step=0.00001, 
                format="%.5f", 
                key=f"val_{row_key}", 
                label_visibility="collapsed"
            )
            cc3.button("Delete", key=f"del_{row_key}", on_click=delete_custom_opex, args=[row_key])
            
            if c_val > 0:
                custom_breakdown_list.append((c_name, c_val))

    # --- Pack Inputs ---
    inputs = {
        "co2_captured_tpy": co2_captured_tpy, "capacity_factor": capacity_factor, 
        "project_lifetime_years": project_lifetime_years, "discount_rate": discount_rate,
        "credit_price_per_t": credit_price_per_t,
        "capture_capex": capture_capex, "transport_capex": transport_capex, 
        "storage_capex": storage_capex, "other_capex": other_capex,
        "fixed_opex_per_t": fixed_opex_per_t, "variable_opex_per_t": variable_opex_per_t,
        "transport_opex_per_t": transport_opex_per_t, "storage_opex_per_t": storage_opex_per_t,
        "other_opex_per_t": other_opex_per_t, "energy_penalty_mwh_per_t": energy_penalty,
        "electricity_price_per_mwh": elec_price
    }

    # --- Run Calculation ---
    results = compute_model(inputs, custom_breakdown_list, custom_revenue_list)

    # --- Display Results ---
    st.markdown("### 2. Results Analysis")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("LCO Total ($/t)", f"${results['LCO_total']:.2f}")
    m2.metric("Total Revenue ($/t)", f"${results['total_revenue_per_t']:.2f}")
    m3.metric("NPV ($ Million)", f"${results['npv']/1e6:.1f}M")
    m4.metric("Annual Profit ($)", f"${results['annual_profit']:,.0f}")

    d1, d2 = st.columns([1, 1])
    
    with d1:
        st.markdown("#### NPV Cumulative Trajectory")
        fig_npv = px.line(results["npv_chart_data"], x="Year", y="Cumulative Cash Flow", markers=True)
        fig_npv.add_hline(y=0, line_dash="dash", line_color="gray")
        st.plotly_chart(fig_npv, use_container_width=True)
        
    with d2:
        st.markdown("#### Cost Breakdown (Highest to Lowest)")
        df_breakdown = pd.DataFrame(results["breakdown_data"], columns=["Item", "Cost ($/t)"])
        df_breakdown = df_breakdown[df_breakdown["Cost ($/t)"] > 0].sort_values(by="Cost ($/t)", ascending=True)
        
        fig_bar = px.bar(df_breakdown, x="Cost ($/t)", y="Item", orientation='h', text_auto='.5f')
        st.plotly_chart(fig_bar, use_container_width=True)

    # --- Save Section ---
    st.markdown("### 3. Save Scenario")
    scen_col1, scen_col2 = st.columns([2, 1])
    scenario_name = scen_col1.text_input("Scenario Name", value="Base_Case_1")
    
    if scen_col2.button("Generate CSV for Saving"):
        save_data = {
            "Scenario Name": [scenario_name],
            "LCO ($/t)": [results["LCO_total"]],
            "Total Revenue ($/t)": [results["total_revenue_per_t"]],
            "NPV ($)": [results["npv"]],
            "Annual Profit ($)": [results["annual_profit"]],
            "Total CAPEX ($)": [inputs["capture_capex"] + inputs["transport_capex"] + inputs["storage_capex"] + inputs["other_capex"]],
        }
        df_save = pd.DataFrame(save_data)
        
        csv_buffer = io.BytesIO()
        df_save.to_csv(csv_buffer, index=False)
        csv_buffer.seek(0)
        
        scen_col2.download_button(
            label="💾 Download CSV",
            data=csv_buffer,
            file_name=f"{scenario_name}.csv",
            mime="text/csv"
        )

# ==========================================
# TAB 2: COMPARE SCENARIOS
# ==========================================
with main_tabs[1]:
    st.header("Compare Scenarios ⚖️")
    st.write("Upload multiple saved CSV files to compare them side-by-side.")
    
    uploaded_files = st.file_uploader("Upload Scenario CSVs", accept_multiple_files=True, type=["csv"])
    
    if uploaded_files:
        all_scenarios = []
        for file in uploaded_files:
            try:
                df = pd.read_csv(file)
                all_scenarios.append(df)
            except Exception as e:
                st.error(f"Error reading {file.name}: {e}")
        
        if all_scenarios:
            df_comparison = pd.concat(all_scenarios, ignore_index=True)
            
            st.markdown("### Data Overview")
            st.dataframe(df_comparison)
            
            st.markdown("---")
            st.markdown("### Rankings")
            
            c_comp1, c_comp2, c_comp3 = st.columns(3)
            
            with c_comp1:
                st.markdown("#### 1. Lowest Cost (LCO)")
                fig_lco = px.bar(df_comparison, x="Scenario Name", y="LCO ($/t)", 
                                 color="Scenario Name", text_auto='.2f', title="Levelized Cost ($/t)")
                fig_lco.update_layout(showlegend=False)
                st.plotly_chart(fig_lco, use_container_width=True)
                
            with c_comp2:
                st.markdown("#### 2. Highest NPV")
                fig_npv_comp = px.bar(df_comparison, x="Scenario Name", y="NPV ($)", 
                                      color="Scenario Name", text_auto='.2s', title="Net Present Value ($)")
                fig_npv_comp.update_layout(showlegend=False)
                st.plotly_chart(fig_npv_comp, use_container_width=True)
                
            with c_comp3:
                st.markdown("#### 3. Highest Annual Return")
                fig_prof = px.bar(df_comparison, x="Scenario Name", y="Annual Profit ($)", 
                                  color="Scenario Name", text_auto='.2s', title="Annual Profit ($)")
                fig_prof.update_layout(showlegend=False)
                st.plotly_chart(fig_prof, use_container_width=True)