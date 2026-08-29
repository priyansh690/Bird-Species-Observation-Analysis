import pandas as pd
import sqlite3
import os

def load_and_clean_data(forest_path, grassland_path):
    print("Loading data...")
    # Read all sheets from forest
    forest_xls = pd.ExcelFile(forest_path)
    forest_dfs = []
    for sheet_name in forest_xls.sheet_names:
        df = pd.read_excel(forest_xls, sheet_name=sheet_name)
        df['Source_Habitat'] = 'Forest'
        df['Source_Sheet'] = sheet_name
        forest_dfs.append(df)
    
    # Read all sheets from grassland
    grassland_xls = pd.ExcelFile(grassland_path)
    grassland_dfs = []
    for sheet_name in grassland_xls.sheet_names:
        df = pd.read_excel(grassland_xls, sheet_name=sheet_name)
        df['Source_Habitat'] = 'Grassland'
        df['Source_Sheet'] = sheet_name
        grassland_dfs.append(df)
        
    # Combine all
    all_dfs = forest_dfs + grassland_dfs
    if not all_dfs:
        print("No data found!")
        return None
        
    combined_df = pd.concat(all_dfs, ignore_index=True)
    
    print(f"Combined data shape: {combined_df.shape}")
    
    # Basic cleaning
    # Handling missing values
    # For categorical columns, we fill with 'Unknown'
    # For numerical, fill with median or 0 depending on context
    
    categorical_cols = ['Observer', 'ID_Method', 'Distance', 'Sex', 'Sky', 'Wind', 'Disturbance', 
                        'Location_Type', 'Admin_Unit_Code', 'Sub_Unit_Code', 'Site_Name', 'Plot_Name', 
                        'Interval_Length', 'Common_Name', 'Scientific_Name', 'AOU_Code']
                        
    for col in categorical_cols:
        if col in combined_df.columns:
            combined_df[col] = combined_df[col].fillna('Unknown')
            
    # For boolean or flag columns
    flag_cols = ['Flyover_Observed', 'PIF_Watchlist_Status', 'Regional_Stewardship_Status']
    for col in flag_cols:
        if col in combined_df.columns:
            combined_df[col] = combined_df[col].fillna(False)
            
    # Numerical
    if 'Temperature' in combined_df.columns:
        combined_df['Temperature'] = combined_df['Temperature'].fillna(combined_df['Temperature'].median())
    if 'Humidity' in combined_df.columns:
        combined_df['Humidity'] = combined_df['Humidity'].fillna(combined_df['Humidity'].median())
        
    # Date conversion
    if 'Date' in combined_df.columns:
        combined_df['Date'] = pd.to_datetime(combined_df['Date'], errors='coerce')
        combined_df['Month'] = combined_df['Date'].dt.month
        # Add Season
        # Winter: 12, 1, 2 | Spring: 3, 4, 5 | Summer: 6, 7, 8 | Fall: 9, 10, 11
        season_map = {12: 'Winter', 1: 'Winter', 2: 'Winter', 
                      3: 'Spring', 4: 'Spring', 5: 'Spring',
                      6: 'Summer', 7: 'Summer', 8: 'Summer',
                      9: 'Fall', 10: 'Fall', 11: 'Fall'}
        combined_df['Season'] = combined_df['Month'].map(season_map)
        
    print("Data cleaning complete.")
    return combined_df

def save_to_sqlite(df, db_path):
    print(f"Saving to SQLite database at {db_path}...")
    conn = sqlite3.connect(db_path)
    df.to_sql('bird_observations', conn, if_exists='replace', index=False)
    conn.close()
    print("Saved successfully.")

if __name__ == "__main__":
    forest_file = "Bird_Monitoring_Data_FOREST.XLSX"
    grassland_file = "Bird_Monitoring_Data_GRASSLAND.XLSX"
    db_file = "bird_data.db"
    
    if os.path.exists(forest_file) and os.path.exists(grassland_file):
        df = load_and_clean_data(forest_file, grassland_file)
        if df is not None:
            save_to_sqlite(df, db_file)
            
            # Save a csv version just in case
            df.to_csv("cleaned_bird_data.csv", index=False)
    else:
        print("Dataset files not found in the current directory.")
