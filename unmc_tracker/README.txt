UNMC STRATEGIC MINERALS PRICE TRACKER
======================================
Uganda National Mining Company

SETUP (first time only)
------------------------
1. Open the black Command Prompt
2. Navigate to your project folder:
   cd "C:\Users\Joseph Hirya\gold_quant_dashboard"
3. Activate your virtual environment:
   venv\Scripts\activate
4. Copy the unmc_tracker folder into your project root
5. Install dependencies:
   pip install -r unmc_tracker\requirements.txt

RUN THE DASHBOARD
-----------------
From your project root with venv activated:

   python -m streamlit run unmc_tracker\app.py --server.port 8515

Then open your browser and go to:
   http://localhost:8515

WHAT YOU SEE
------------
- 18 mineral price cards (USD + UGX, 52-week range)
- YTD performance ranking
- Active price alerts
- Volatility ratings
- Trend signals (3d / 7d / 30d momentum)
- Live mining news headlines
- Historical price charts (1W to 5Y)

DATA NOTES
----------
- Live prices: Gold, Silver, Copper, Uranium (updates every 5 min)
- Delayed prices: Iron Ore, Nickel, Tin (15-min delay, LME daily)
- Monthly reference: all other minerals (World Bank / industry benchmarks)
- UGX/USD rate: live via open.er-api.com

SUPPORT
-------
Run from the black Command Prompt only.
Do NOT run from VS Code PowerShell or from inside the unmc_tracker folder.
