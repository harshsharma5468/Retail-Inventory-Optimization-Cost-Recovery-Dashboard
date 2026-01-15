import pandas as pd
import numpy as np
from scipy import stats
from sqlalchemy import create_engine

def simulate_inventory_reduction(data, reduction_percentage=0.15):
    """
    Simulates the financial impact of reducing inventory by a specified percentage.
    
    Args:
        data: DataFrame containing excess inventory data
        reduction_percentage: Percentage of inventory to reduce (default 15%)
    
    Returns:
        dict: Dictionary containing simulation results
    """
    # Calculate base values
    base_total_value = data['cost_recovery_value'].sum()
    base_item_count = len(data)
    
    # Calculate reduced values
    reduced_item_count = int(base_item_count * (1 - reduction_percentage))
    items_to_reduce = data.nlargest(reduced_item_count, 'cost_recovery_value')
    reduced_total_value = items_to_reduce['cost_recovery_value'].sum()
    
    # Calculate savings
    savings = base_total_value - reduced_total_value
    
    # Calculate confidence intervals for the savings estimate
    # Bootstrap sampling for confidence interval calculation
    n_bootstrap_samples = 1000
    bootstrap_savings = []
    
    for _ in range(n_bootstrap_samples):
        sample_data = data.sample(frac=1, replace=True)
        sample_base_value = sample_data['cost_recovery_value'].sum()
        sample_reduced_items = sample_data.nlargest(reduced_item_count, 'cost_recovery_value')
        sample_reduced_value = sample_reduced_items['cost_recovery_value'].sum()
        bootstrap_savings.append(sample_base_value - sample_reduced_value)
    
    # Calculate 95% confidence interval
    ci_lower = np.percentile(bootstrap_savings, 2.5)
    ci_upper = np.percentile(bootstrap_savings, 97.5)
    
    results = {
        'base_item_count': base_item_count,
        'reduced_item_count': reduced_item_count,
        'base_total_value': base_total_value,
        'reduced_total_value': reduced_total_value,
        'savings': savings,
        'ci_lower': ci_lower,
        'ci_upper': ci_upper,
        'reduction_percentage': reduction_percentage
    }
    
    return results

def main():
    # Load data from database
    connection_string = "mysql+pymysql://harsh:12345678@localhost/retail_inventory"
    engine = create_engine(connection_string)
    
    # Load excess inventory data
    query = """
    SELECT 
        product_id,
        current_stock,
        cost_per_unit,
        days_since_last_sale,
        (current_stock * cost_per_unit * 0.7) AS cost_recovery_value
    FROM inventory 
    WHERE days_since_last_sale > 180 AND current_stock > 0
    """
    
    excess_inventory = pd.read_sql(query, con=engine)
    
    if excess_inventory.empty:
        print("No excess inventory found matching criteria.")
        return
    
    # Run simulation for 15% reduction
    results = simulate_inventory_reduction(excess_inventory, reduction_percentage=0.15)
    
    # Print results
    print("=== INVENTORY REDUCTION SCENARIO SIMULATION ===")
    print(f"Original excess inventory items: {results['base_item_count']:,}")
    print(f"After {results['reduction_percentage']*100}% reduction: {results['reduced_item_count']:,} items")
    print(f"Original cost recovery value: ${results['base_total_value']:,.2f}")
    print(f"Reduced cost recovery value: ${results['reduced_total_value']:,.2f}")
    print(f"15% reduction → ${results['savings']:,.2f} savings (95% CI: ${results['ci_lower']:,.2f}–${results['ci_upper']:,.2f})")
    
    return results

if __name__ == "__main__":
    main()