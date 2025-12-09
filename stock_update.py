import pandas as pd
import os
import sys
import openpyxl
from datetime import datetime

def main():
    try:
        # Set file paths (relative paths for cloud)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M')
        baapstore_file = 'outofstock_categories.csv'
        amazon_inventory_file = 'AmazonInventory.xlsx'
        output_file = f'Amazon_Inventory_Upload_{timestamp}.txt'
        log_file = 'stock_log.txt'

        # Validate file existence
        if not os.path.exists(baapstore_file):
            error_msg = f"Error: BaapStore CSV file not found at {baapstore_file}"
            print(error_msg)
            with open(log_file, 'a') as log:
                log.write(f"{timestamp} - {error_msg}\n")
            sys.exit(1)

        if not os.path.exists(amazon_inventory_file):
            error_msg = f"Error: Amazon Inventory Excel file not found at {amazon_inventory_file}"
            print(error_msg)
            with open(log_file, 'a') as log:
                log.write(f"{timestamp} - {error_msg}\n")
            sys.exit(1)

        # Load and normalize BaapStore CSV
        baapstore_df = pd.read_csv(baapstore_file)
        baapstore_df.columns = [col.strip().lower() for col in baapstore_df.columns]

        if 'sku' not in baapstore_df.columns or 'quantity' not in baapstore_df.columns:
            error_msg = "Error: BaapStore CSV must contain 'SKU' and 'Quantity' columns."
            print(error_msg)
            with open(log_file, 'a') as log:
                log.write(f"{timestamp} - {error_msg}\n")
            sys.exit(1)

        baapstore_df['sku'] = baapstore_df['sku'].astype(str).str.strip()
        baapstore_df['quantity'] = baapstore_df['quantity']

        # Load Amazon Inventory Template
        amazon_df = pd.read_excel(amazon_inventory_file, sheet_name='Template')
        original_columns = amazon_df.columns.tolist()

        # Create output DataFrame and insert SKU and Quantity
        updated_df = pd.DataFrame(columns=original_columns)
        updated_df['sku'] = baapstore_df['sku']
        updated_df['quantity'] = baapstore_df['quantity']

        for col in updated_df.columns:
            if col not in ['sku', 'quantity']:
                updated_df[col] = ''

        # Save to tab-delimited .txt
        updated_df.to_csv(output_file, sep='\t', index=False)

        # Log success
        success_msg = f"Success: {len(updated_df)} SKUs written to {output_file}"
        print(success_msg)
        with open(log_file, 'a') as log:
            log.write(f"{timestamp} - {success_msg}\n")

    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        print(error_msg)
        with open('stock_log.txt', 'a') as log:
            log.write(f"{timestamp} - {error_msg}\n")
        sys.exit(1)

if __name__ == "__main__":
    main()
