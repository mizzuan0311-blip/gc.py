import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from scipy.signal import find_peaks

# --- Page Config ---
st.set_page_config(page_title="Distillation Tower Gamma Analyzer", layout="wide")
st.title("🏗️ Distillation Tower Gamma Scan Analyzer")
st.write("Upload your Height vs. Gamma Count CSV or XLSX data to detect internal trays.")

# --- File Uploader ---
# Uploading the 'Data Gamma Group 1 Yabedabedu' file
uploaded_file = st.file_uploader("Upload Gamma Data (CSV or XLSX)", type=['csv', 'xlsx'])

if uploaded_file is not None:
    # 1. Read the data
    if uploaded_file.name.endswith('.xlsx'):
        df = pd.read_excel(uploaded_file)
    else:
        df = pd.read_csv(uploaded_file)
    
    # Ensure column names match expectations
    if 'Height' in df.columns and 'GammaCount' in df.columns:
        
        st.subheader("Raw Data Preview")
        st.dataframe(df.head())

        # 2. Process Data: Find Trays (Valleys in Gamma Counts)
        # We invert the signal to use a standard peak-finding algorithm
        max_count = df['GammaCount'].max()
        inverted_signal = max_count - df['GammaCount']
        
        # find_peaks parameters:
        # prominence: filters out minor noise by requiring a minimum drop in counts
        # distance: ensures we don't detect the same thick tray twice
        peaks, properties = find_peaks(inverted_signal, prominence=800, distance=5)
        
        tray_data = df.iloc[peaks].copy()
        tray_data['Tray Number'] = range(1, len(tray_data) + 1)
        
        # 3. Visualize the Results
        st.subheader("Gamma Scan Profile")
        
        fig = go.Figure()
        
        # Add the main Gamma Profile line
        # Note: Height is on the Y-axis to represent the physical tower
        fig.add_trace(go.Scatter(
            x=df['GammaCount'], 
            y=df['Height'], 
            mode='lines', 
            name='Gamma Profile',
            line=dict(color='blue')
        ))
        
        # Add red markers for detected trays
        fig.add_trace(go.Scatter(
            x=tray_data['GammaCount'], 
            y=tray_data['Height'], 
            mode='markers', 
            name='Detected Trays',
            marker=dict(color='red', size=10, symbol='x')
        ))
        
        fig.update_layout(
            title="Tower Height vs Gamma Count",
            xaxis_title="Gamma Count (cps)",
            yaxis_title="Height",
            yaxis_autorange="reversed", # Reverses Y axis so top of tower is at top of graph
            hovermode="y unified"
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # 4. Display Detected Trays Summary
        st.subheader("Detected Tray Locations")
        st.dataframe(tray_data[['Tray Number', 'Height', 'GammaCount']].set_index('Tray Number'))
        
    else:
        st.error("File must contain 'Height' and 'GammaCount' columns.")
