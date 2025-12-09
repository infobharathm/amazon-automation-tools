import csv
import os

# Print the current working directory for verification
print("Current working directory:", os.getcwd())

# Define file names (assuming they are in the same folder as the script)
inventory_file = 'Active+Listings+Report+04-23-2025.txt'
your_sku_file = 'new coupon asin.txt'
output_file = 'sku_asin_matches.csv'
missing_skus_file = 'missing_skus.txt'  # New file to save missing SKUs

# Check if the inventory file exists
if not os.path.exists(inventory_file):
    print(f"Error: Inventory file '{inventory_file}' not found in the current directory.")
    exit(1)

# Check if your SKU file exists
if not os.path.exists(your_sku_file):
    print(f"Error: SKU file '{your_sku_file}' not found in the current directory.")
    exit(1)

# Step 1: Read the first few lines of the file to debug
with open(inventory_file, 'r', encoding='utf-8-sig') as f:
    first_line = f.readline().strip()
    print("First line of inventory file:", repr(first_line))
    # Reset file pointer to the beginning
    f.seek(0)

# Step 2: Create a dictionary to map SKUs to ASINs
sku_to_asin = {}
try:
    with open(inventory_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f, delimiter='\t')
        # Print headers for debugging
        print("Available headers in inventory file:", reader.fieldnames)
        # Check if 'seller-sku' exists
        if 'seller-sku' not in reader.fieldnames:
            print("Error: 'seller-sku' not found in headers. Available headers:", reader.fieldnames)
            exit(1)
        for row in reader:
            sku = row['seller-sku'].strip().lower()
            asin = row['asin1']
            sku_to_asin[sku] = asin
except csv.Error as e:
    print(f"Error reading CSV file: {e}")
    exit(1)

# Step 3: Read your SKUs and match them with ASINs
matches = []
missing_skus = []
with open(your_sku_file, 'r', encoding='utf-8-sig') as f:
    for line in f:
        sku = line.strip().lower()
        if sku in sku_to_asin:
            matches.append((sku, sku_to_asin[sku]))
        else:
            missing_skus.append(sku)

# Step 4: Write results to a CSV file
with open(output_file, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['seller_sku', 'asin1'])
    for sku, asin in matches:
        writer.writerow([sku, asin])

# Step 5: Report and save missing SKUs
if missing_skus:
    print(f"Warning: {len(missing_skus)} SKUs were not found in the inventory file.")
    print("Missing SKUs:", missing_skus)
    # Save missing SKUs to a file
    with open(missing_skus_file, 'w', encoding='utf-8') as f:
        for sku in missing_skus:
            f.write(f"{sku}\n")
    print(f"Missing SKUs have been saved to '{missing_skus_file}'.")
else:
    print("All SKUs were successfully matched!")