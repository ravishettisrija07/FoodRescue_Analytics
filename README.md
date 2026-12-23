# Hyderabad FoodRescue

## Run (Windows)
Double-click `run.bat`, or in a terminal inside this folder:

    pip install -r requirements.txt
    streamlit run app.py

## Notes
- `donations.csv` holds SAMPLE data. Replace it with your own (same column names).
- The rescue chance is a simple rule-based estimate, not a trained ML model (see `rescue_chance` in app.py).
