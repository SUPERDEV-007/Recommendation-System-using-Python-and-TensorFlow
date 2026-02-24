#!/usr/bin/env bash
# Exit on error
set -o errexit

# Install dependencies based on requirements.txt
pip install -r requirements.txt

# Download TextBlob corpora
python -m textblob.download_corpora

# Generate Data (if needed) and Train Models
# This ensures the 'models/saved/' directory is populated on the fresh server
python generate_interactions.py
python train.py
