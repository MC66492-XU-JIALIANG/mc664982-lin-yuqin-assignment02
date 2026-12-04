CISC7204 Assignment 02 — Pair 1 evidence and code

Contents
- Macao_Tourism_DataPlus_Raw.csv: original official Data Plus extract, annual total visitor arrivals.
- WorldBank_Macao_GDP_Growth_Raw.json: original World Bank API response for NY.GDP.MKTP.KD.ZG.
- Macao_Tourism_GDP_Merged_2009_2025.csv: 17 aligned annual rows.
- Data_Dictionary.csv: definitions, units, derivation and comparability notes for the merged fields.
- Preliminary_Correlation_Results.csv: full, subperiod and sensitivity results.
- Pair01_Tourism_GDP_Evidence.ipynb: notebook with the data merge, calculations and plots.
- Pair01_Tourism_GDP_Analysis.py: standalone analysis script.
- Figure1_Annual_Growth_2009_2025.png and Figure2_Scatter_2009_2025.png: evidence figures.

Preliminary checks (official data retrieved 24 October 2026)
- 2009–2025 full period: n=17, Pearson r=0.829
- 2009–2019 pre-pandemic: n=11, Pearson r=0.630
- 2020–2025 shock and recovery: n=6, Pearson r=0.914
- Full period excluding 2020: n=16, Pearson r=0.854
- Full period excluding 2023: n=16, Pearson r=0.885

Run
1. Keep all files together.
2. Open Pair01_Tourism_GDP_Evidence.ipynb in Jupyter and run all cells.
3. The notebook uses pandas, numpy and matplotlib.

Sources
Tourism: https://dataplus.macaotourism.gov.mo/Indicator/VisitorsSummary/SummaryBar?periodtype=Y&start=10&end=27&place=C-CN&entrypoint=11&visitor=T&hotelclass=50&tourspot=&indicator=&csv
World Bank: https://api.worldbank.org/v2/country/MAC/indicator/NY.GDP.MKTP.KD.ZG?format=json&per_page=100

The tourism data provider documents a visitor classification change in April 2015. Results are descriptive and do not establish causation.
