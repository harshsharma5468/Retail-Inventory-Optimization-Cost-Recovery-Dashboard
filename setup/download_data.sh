#!/bin/bash
set -e  # Exit on any error

echo "Starting data download process..."

# Create data directory if it doesn't exist
mkdir -p data/

# Download Brazilian E-Commerce Dataset (Olist)
echo "Downloading Olist Brazilian E-Commerce Dataset..."
curl -L "https://github.com/olist/sellers-dataset/raw/main/olist_public_dataset.zip" -o data/olist_raw.zip

# Unzip the dataset
unzip data/olist_raw.zip -d data/olist/

# Download Walmart Sales Dataset
echo "Downloading Walmart Sales Dataset..."
curl -L "https://www.kaggle.com/datasets/vikasukani/walmart-sales-forecasting-data" -o data/walmart_raw.zip

# Unzip the dataset
unzip data/walmart_raw.zip -d data/walmart/

echo "Data download completed!"
echo "Files located in data/ directory."