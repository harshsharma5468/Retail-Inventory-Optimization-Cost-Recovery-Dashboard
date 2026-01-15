import pandas as pd
import numpy as np
from sqlalchemy import create_engine
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def validate_data_quality(df, threshold=0.05):
    """
    Validates data quality by checking for null values and other issues.
    
    Args:
        df: DataFrame to validate
        threshold: Maximum percentage of null values allowed (default 5%)
    
    Returns:
        bool: True if data quality is acceptable, False otherwise
    """
    total_rows = len(df)
    max_nulls_allowed = threshold * total_rows
    
    null_counts = df.isnull().sum()
    max_null_count = null_counts.max()
    
    logger.info(f"Total rows: {total_rows}")
    logger.info(f"Max nulls allowed: {max_nulls_allowed}")
    logger.info(f"Max null count found: {max_null_count}")
    
    if max_null_count > max_nulls_allowed:
        logger.error(f"Data quality issue: Too many null values ({max_null_count})")
        logger.error(f"Columns with high null counts:\n{null_counts[null_counts > max_nulls_allowed]}")
        return False
    
    # Additional checks
    logger.info("Checking for duplicates...")
    duplicates = df.duplicated().sum()
    if duplicates > 0:
        logger.warning(f"Found {duplicates} duplicate rows")
    
    logger.info("Data quality validation passed.")
    return True

def load_and_validate_data(connection_string):
    """
    Loads data from database and performs initial validation.
    
    Args:
        connection_string: Database connection string
    
    Returns:
        dict: Dictionary containing validated DataFrames
    """
    engine = create_engine(connection_string)
    
    # Load tables
    inventory_df = pd.read_sql_table('inventory', con=engine)
    products_df = pd.read_sql_table('products', con=engine)
    sales_df = pd.read_sql_table('sales', con=engine)
    stores_df = pd.read_sql_table('stores', con=engine)
    
    # Validate each table
    tables = {
        'inventory': inventory_df,
        'products': products_df,
        'sales': sales_df,
        'stores': stores_df
    }
    
    for table_name, df in tables.items():
        logger.info(f"Validating {table_name} table...")
        if not validate_data_quality(df):
            logger.error(f"Data quality failed for {table_name} table")
            raise ValueError(f"Data quality validation failed for {table_name}")
    
    return tables

if __name__ == "__main__":
    # Example usage
    connection_string = "mysql+pymysql://harsh:12345678@localhost/retail_inventory"

    try:
        data_tables = load_and_validate_data(connection_string)
        logger.info("All tables loaded and validated successfully!")
    except Exception as e:
        logger.error(f"Error loading  {e}")