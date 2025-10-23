# Proof-of-Concept: Database Automation Pipeline
#
# This script demonstrates a basic Extract, Transform, Load (ETL) process:
# 1. Extract: Reads data from a sample CSV file (simulating a data source).
# 2. Transform: Uses Pandas to slightly clean or structure the data.
# 3. Load: Creates a local SQLite database and loads the transformed data into a table.
# It also includes a function to query the database using SQL.

import pandas as pd
import sqlite3
import os 

CSV_FILE_PATH = 'sample_energy_data.csv'
DATABASE_PATH = 'energy_data.db'
TABLE_NAME = 'annual_generation'

def create_sample_csv():
    if not os.path.exists(CSV_FILE_PATH):
        print(f"Creating sample data file: {CSV_FILE_PATH}")
        data = {
            'Year': [2020, 2021, 2022, 2023],
            'Source': ['Solar', 'Wind', 'Solar', 'Wind'],
            'Generation_GWh': [100.5, 300.2, 150.8, 350.1],
            'Region': ['West', 'Central', 'West', 'Central']
        }
        df = pd.DataFrame(data)
        df.to_csv(CSV_FILE_PATH, index=False)
        print("Sample data file created.")
    else:
        print(f"Sample data file '{CSV_FILE_PATH}' already exists.")

# ETL Pipeline Steps:
def extract_data(file_path):
    """
    Extracts data from the source CSV file.
    Args:
        file_path (str): The path to the CSV file.
    Returns:
        pd.DataFrame: DataFrame containing the extracted data, or None if error.
    """
    print("\nExtracting data...")
    try:
        df = pd.read_csv(file_path)
        print(f"Successfully extracted {len(df)} rows from {file_path}")
        if 'Year' not in df.columns or 'Generation_GWh' not in df.columns:
             print("Warning: Expected columns ('Year', 'Generation_GWh') not found in CSV.")
        return df
    except FileNotFoundError:
        print(f"Error: CSV file not found at {file_path}")
        return None
    except Exception as e:
        print(f"Error during data extraction: {e}")
        return None

def transform_data(df):
    """
    Performs basic data transformation/cleaning, in our case convert GWh to TWh (Terawatt-hours) and check that 'Years' is a column of ints.
    Args:
        df (pd.DataFrame): The DataFrame to transform.
    Returns:
        pd.DataFrame: The transformed DataFrame.
    """
    if df is None:
        return None
    print("\nTransforming data...")

    if 'Generation_GWh' in df.columns:
        df['Generation_TWh'] = df['Generation_GWh'] / 1000
        print("Transformation complete (converted GWh to TWh).")
    else:
        print("Skipping transformation: 'Generation_GWh' column not found.")

    if 'Year' in df.columns:
        df['Year'] = df['Year'].astype(int)

    return df

def load_data(df, db_path, table_name):
    """
    Loads the transformed data into an SQLite database.
    Creates the table if it doesn't exist, replaces data if it does.
    Args:
        df (pd.DataFrame): The DataFrame to load.
        db_path (str): Path to the SQLite database file.
        table_name (str): Name of the table to load data into.
    """
    if df is None:
        print("Skipping data loading due to previous errors.")
        return
    print("\nLoading data into SQLite database...")
    try:
        conn = sqlite3.connect(db_path)
        print(f"Connected to database: {db_path}")

        df.to_sql(table_name, conn, if_exists='replace', index=False)

        print(f"Successfully loaded {len(df)} rows into table '{table_name}'.")

        conn.close()
        print("Database connection closed.")
    except Exception as e:
        print(f"Error during data loading: {e}")

# SQL Query Demonstration:
def query_data(db_path, query):
    """
    Executes a SQL query against the database and prints the results.
    Args:
        db_path (str): Path to the SQLite database file.
        query (str): The SQL query to execute.
    """
    print("\nQuerying data from the database...")
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        print(f"Executing query: {query}")
        cursor.execute(query)

        results = cursor.fetchall()
        column_names = [description[0] for description in cursor.description]

        conn.close()

        if results:
            print("Query Results:")
            # Print header
            print(" | ".join(column_names))
            print("-" * (len(" | ".join(column_names)) + 2))
            # Print rows
            for row in results:
                print(" | ".join(map(str, row)))
        else:
            print("Query returned no results.")

    except sqlite3.Error as e:
        print(f"SQLite error during query: {e}")
    except Exception as e:
        print(f"Error during data querying: {e}")


# Main Execution
if __name__ == "__main__":
    create_sample_csv()

    # ETL pipeline
    extracted_df = extract_data(CSV_FILE_PATH)
    transformed_df = transform_data(extracted_df)
    load_data(transformed_df, DATABASE_PATH, TABLE_NAME)

    # Demonstrate SQL querying
    print("\nExample Query 1: Select all data")
    query_all = f"SELECT * FROM {TABLE_NAME};"
    query_data(DATABASE_PATH, query_all)

    print("\nExample Query 2: Select data for a specific year")
    query_year = f"SELECT Source, Generation_TWh FROM {TABLE_NAME} WHERE Year = 2023;"
    query_data(DATABASE_PATH, query_year)

    print("\nExample Query 3: Aggregate data (Total TWh per Source)")
    query_agg = f"SELECT Source, SUM(Generation_TWh) as Total_TWh FROM {TABLE_NAME} GROUP BY Source;"
    query_data(DATABASE_PATH, query_agg)