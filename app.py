import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import os

st.set_page_config(page_title="Bird Species Observation Analysis", layout="wide")

st.title("🦅 Bird Species Observation Analysis Dashboard")
st.markdown("Analyze the distribution and diversity of bird species in forest and grassland ecosystems.")

@st.cache_data
def load_data():
    if os.path.exists('bird_data.db'):
        conn = sqlite3.connect('bird_data.db')
        df = pd.read_sql('SELECT * FROM bird_observations', conn)
        conn.close()
        return df
    elif os.path.exists('cleaned_bird_data.csv'):
        return pd.read_csv('cleaned_bird_data.csv')
    return None

df = load_data()

if df is not None:
    st.sidebar.header("Filters")
    
    # Filters
    habitats = df['Source_Habitat'].unique().tolist()
    selected_habitats = st.sidebar.multiselect("Select Habitat", habitats, default=habitats)
    
    years = sorted(df['Year'].dropna().unique().tolist())
    selected_years = st.sidebar.multiselect("Select Year", years, default=years)
    
    # Apply filters
    filtered_df = df[df['Source_Habitat'].isin(selected_habitats)]
    if selected_years:
        filtered_df = filtered_df[filtered_df['Year'].isin(selected_years)]
        
    st.write(f"Showing data for **{len(filtered_df)}** observations.")
    
    # 1. Temporal Analysis
    st.header("1. Temporal Analysis")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Observations by Year")
        yearly_counts = filtered_df['Year'].value_counts().reset_index()
        yearly_counts.columns = ['Year', 'Count']
        fig_year = px.bar(yearly_counts, x='Year', y='Count', title="Total Observations per Year")
        st.plotly_chart(fig_year, use_container_width=True)
        
    with col2:
        st.subheader("Seasonal Trends")
        if 'Season' in filtered_df.columns:
            season_counts = filtered_df['Season'].value_counts().reset_index()
            season_counts.columns = ['Season', 'Count']
            fig_season = px.pie(season_counts, names='Season', values='Count', title="Observations by Season")
            st.plotly_chart(fig_season, use_container_width=True)

    # 2. Spatial Analysis
    st.header("2. Spatial Analysis")
    st.subheader("Observations by Administrative Unit")
    admin_counts = filtered_df['Admin_Unit_Code'].value_counts().reset_index()
    admin_counts.columns = ['Admin_Unit_Code', 'Count']
    fig_admin = px.bar(admin_counts, x='Admin_Unit_Code', y='Count', color='Admin_Unit_Code', title="Observations per Admin Unit")
    st.plotly_chart(fig_admin, use_container_width=True)

    # 3. Species Analysis
    st.header("3. Species Analysis")
    col3, col4 = st.columns(2)
    
    with col3:
        st.subheader("Top 10 Most Common Species")
        top_species = filtered_df['Common_Name'].value_counts().head(10).reset_index()
        top_species.columns = ['Common_Name', 'Count']
        fig_species = px.bar(top_species, x='Count', y='Common_Name', orientation='h', title="Top 10 Species")
        fig_species.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_species, use_container_width=True)
        
    with col4:
        st.subheader("Observation Methods")
        method_counts = filtered_df['ID_Method'].value_counts().reset_index()
        method_counts.columns = ['ID_Method', 'Count']
        fig_method = px.pie(method_counts, names='ID_Method', values='Count', title="Species Identification Methods")
        st.plotly_chart(fig_method, use_container_width=True)

    # 4. Conservation Insights
    st.header("4. Conservation Insights")
    watchlist_df = filtered_df[filtered_df['PIF_Watchlist_Status'] == True]
    st.write(f"Total Watchlist Observations: **{len(watchlist_df)}**")
    
    if not watchlist_df.empty:
        watchlist_counts = watchlist_df['Common_Name'].value_counts().head(10).reset_index()
        watchlist_counts.columns = ['Common_Name', 'Count']
        fig_watch = px.bar(watchlist_counts, x='Common_Name', y='Count', title="Top 10 Watchlist Species Observed")
        st.plotly_chart(fig_watch, use_container_width=True)

else:
    st.warning("Data not found! Please run the data preprocessing script first to generate `bird_data.db`.")
