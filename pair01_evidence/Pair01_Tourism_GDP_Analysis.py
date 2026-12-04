from pathlib import Path
import csv, json, math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
TOURISM_CSV = ROOT / "Macao_Tourism_DataPlus_Raw.csv"
WORLDBANK_JSON = ROOT / "WorldBank_Macao_GDP_Growth_Raw.json"

# Load the saved official source extracts; the source files are included with this script.
tour = pd.read_csv(TOURISM_CSV, encoding="utf-8-sig")
tour = tour[(tour["客源市場"] == "總數") & tour["年"].astype(str).str.fullmatch(r"\d{4}")].copy()
tour["year"] = tour["年"].astype(int)
tour = tour[tour["year"].between(2009, 2025)]
tour = tour.rename(columns={"總入境旅客人次":"visitor_arrivals", "總入境旅客增長率":"visitor_growth_pct"})
tour["visitor_arrivals"] = pd.to_numeric(tour["visitor_arrivals"], errors="coerce")
tour["visitor_growth_pct"] = pd.to_numeric(tour["visitor_growth_pct"], errors="coerce")
with open(WORLDBANK_JSON, encoding="utf-8-sig") as f:
    wb = json.load(f)[1]
gdp = pd.DataFrame([{"year":int(x["date"]),"gdp_growth_pct":float(x["value"])} for x in wb if x.get("value") is not None])
gdp = gdp[gdp["year"].between(2009, 2025)]
df = tour[["year","visitor_arrivals","visitor_growth_pct"]].merge(gdp,on="year",how="inner",validate="one_to_one").sort_values("year")
assert len(df)==17 and df["year"].tolist()==list(range(2009,2026))

def r(part):
    return part["visitor_growth_pct"].corr(part["gdp_growth_pct"])
checks = {
    "2009-2025 full period": df,
    "2009-2019 pre-pandemic": df[df.year<=2019],
    "2020-2025 shock and recovery": df[df.year>=2020],
    "Full period excluding 2020": df[df.year!=2020],
    "Full period excluding 2023": df[df.year!=2023],
}
results=pd.DataFrame([{"period":name,"n":len(part),"pearson_r":r(part)} for name,part in checks.items()])
print("Matched data preview:")
print(df.to_string(index=False))
print("\nCorrelation checks:")
print(results.to_string(index=False,float_format=lambda x:f"{x:.3f}"))
df.to_csv(ROOT/"Macao_Tourism_GDP_Merged_2009_2025.csv",index=False)
results.to_csv(ROOT/"Preliminary_Correlation_Results.csv",index=False)

# Paired time series avoid placing the exceptional tourism rebound on the same scale as GDP.
fig,axes=plt.subplots(2,1,figsize=(10,7),sharex=True,constrained_layout=True)
for ax,col,label,color in [(axes[0],"visitor_growth_pct","Visitor-arrival growth (%)","#d36f28"),(axes[1],"gdp_growth_pct","Real GDP growth (%)","#3977a6")]:
    ax.plot(df.year,df[col],marker="o",lw=2,color=color)
    ax.axhline(0,color="#777777",lw=.8)
    ax.set_ylabel(label);ax.grid(axis="y",alpha=.22)
    for yr in (2020,2023):
        q=df[df.year==yr]
        ax.annotate(str(yr),(yr,float(q[col].iloc[0])),xytext=(5,7),textcoords="offset points",fontsize=8)
axes[1].set_xlabel("Year")
fig.suptitle("Macao visitor-arrival and real GDP growth, 2009–2025")
fig.savefig(ROOT/"Figure1_Annual_Growth_2009_2025.png",dpi=180)

fig,ax=plt.subplots(figsize=(8,5.5),constrained_layout=True)
ax.scatter(df.visitor_growth_pct,df.gdp_growth_pct,color="#3977a6",s=45)
for _,row in df[df.year.isin([2020,2023])].iterrows():
    ax.annotate(str(int(row.year)),(row.visitor_growth_pct,row.gdp_growth_pct),xytext=(5,4),textcoords="offset points",fontsize=8)
b=np.polyfit(df.visitor_growth_pct,df.gdp_growth_pct,1)
x=np.linspace(df.visitor_growth_pct.min(),df.visitor_growth_pct.max(),100)
ax.plot(x,b[0]*x+b[1],color="#274c63",ls="--",lw=1.5)
ax.set_xlabel("Visitor-arrival growth (%)");ax.set_ylabel("Real GDP growth (%)")
ax.set_title(f"Annual growth comparison (Pearson r={r(df):.3f}, n={len(df)})")
ax.grid(alpha=.2)
fig.savefig(ROOT/"Figure2_Scatter_2009_2025.png",dpi=180)
