import pandas as pd
from sqlalchemy import create_engine, text
import os

# --- 1. Database Configuration ---
DB_USER = "harsh"
DB_PASS = "12345678"
DB_HOST = "localhost"
DB_NAME = "retail_inventory"

# Define the connection string and engine
connection_string = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}"
engine = create_engine(connection_string)

# Set data directory
data_dir = "data/"

def load_all_data():
    print("🚀 Starting Data Load Process...")

    # --- 2. Load Products ---
    print("Loading Olist products...")
    products_df = pd.read_csv(os.path.join(data_dir, "olist_products_dataset.csv"))
    products_df = products_df[['product_id', 'product_category_name']].dropna()
    products_df.to_sql('products', con=engine, if_exists='replace', index=False)
    print(f"✅ Loaded {len(products_df)} products.")

    # --- 3. Load Sellers & Create Stores ---
    print("Processing stores from sellers...")
    sellers_df = pd.read_csv(os.path.join(data_dir, "olist_sellers_dataset.csv"))
    sellers_df['store_id'] = range(1, len(sellers_df) + 1)
    sellers_df.rename(columns={'seller_zip_code_prefix': 'city'}, inplace=True)
    sellers_df['state'] = 'SP' 
    sellers_df['store_name'] = sellers_df['seller_id'].apply(lambda x: f"Seller_{x[:8]}")
    
    stores_df = sellers_df[['store_id', 'store_name', 'city', 'state']]
    stores_df.to_sql('stores', con=engine, if_exists='replace', index=False)
    print(f"✅ Loaded {len(stores_df)} stores.")

    # --- 4. Load Sales (Corrected Date Handling) ---
    print("Merging sales data...")
    order_items_df = pd.read_csv(os.path.join(data_dir, "olist_order_items_dataset.csv"))
    orders_df = pd.read_csv(os.path.join(data_dir, "olist_orders_dataset.csv"))

    sales_df = order_items_df.merge(orders_df[['order_id', 'order_purchase_timestamp']], on='order_id')
    
    # KEEP as datetime for calculation, don't convert to .date yet
    sales_df['sale_date'] = pd.to_datetime(sales_df['order_purchase_timestamp'])
    sales_df['sale_price'] = sales_df['price']
    sales_df['quantity_sold'] = 1 

    sellers_map = sellers_df.set_index('seller_id')['store_id'].to_dict()
    sales_df['store_id'] = sales_df['seller_id'].map(sellers_map).fillna(1).astype(int)

    # Convert to string/date only for the SQL export
    sales_export = sales_df[['product_id', 'store_id', 'sale_date', 'sale_price', 'quantity_sold']].copy()
    sales_export['sale_date'] = sales_export['sale_date'].dt.date
    sales_export.to_sql('sales', con=engine, if_exists='replace', index=False)
    print(f"✅ Loaded {len(sales_export)} sales records.")

    # --- 5. Create Optimized Inventory (Fixed calculation) ---
    print("Simulating inventory levels...")
    inventory_df = sales_df.groupby(['product_id', 'store_id']).agg(
        last_sale_date=('sale_date', 'max'),
        avg_price=('sale_price', 'mean'),
        sales_count=('quantity_sold', 'count')
    ).reset_index()

    # Use pd.Timestamp.now() directly for subtraction
    today = pd.Timestamp.now()
    inventory_df['days_since_last_sale'] = (today - inventory_df['last_sale_date']).dt.days
    
    inventory_df['current_stock'] = inventory_df['sales_count'].apply(lambda x: min(100, x * 5))
    inventory_df['cost_per_unit'] = (inventory_df['avg_price'] * 0.7).round(2)
    inventory_df['supplier_id'] = (inventory_df['store_id'] % 10) + 1
    inventory_df['reorder_level'] = 10

    # Final cleanup of last_sale_date for SQL
    inventory_df['last_sale_date'] = inventory_df['last_sale_date'].dt.date

    inventory_final = inventory_df[['product_id', 'store_id', 'current_stock', 'cost_per_unit', 
                                    'last_sale_date', 'days_since_last_sale', 'supplier_id', 'reorder_level']]
    
    inventory_final.to_sql('inventory', con=engine, if_exists='replace', index=False)
    print(f"✅ Created {len(inventory_final)} inventory records.")

# --- Execution Block with Foreign Key Safety ---
if __name__ == "__main__":
    with engine.connect() as conn:
        print("🧹 Cleaning up existing tables to avoid constraint errors...")
        # Drop child tables first, then parent tables
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))
        conn.execute(text("DROP TABLE IF EXISTS inventory;"))
        conn.execute(text("DROP TABLE IF EXISTS sales;"))
        conn.execute(text("DROP TABLE IF EXISTS products;"))
        conn.execute(text("DROP TABLE IF EXISTS stores;"))
        conn.execute(text("DROP TABLE IF EXISTS suppliers;"))
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))
        conn.commit()
        
        try:
            load_all_data()
            print("\n🎉 All datasets loaded successfully!")
        except Exception as e:
            print(f"\n❌ Error occurred: {e}")