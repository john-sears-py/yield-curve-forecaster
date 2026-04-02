Yield Curve Recession Forecaster:
A live macro dashboard that pulls real-time U.S. Treasury yield data from FRED and outputs a 12-month recession probability.
Live app: yield-curve-forecaster.streamlit.app

What it does:
Pulls three Treasury yield series (10-year, 2-year, 3-month) from the St. Louis Fed's FRED API, computes the 10Y-2Y and 10Y-3M spreads, lags them 12 months, and trains a logistic regression on NBER recession data going back to the 1980s. The output is a probability estimate of recession in the next 12 months.
The chart shades every NBER-dated recession so you can see how inversions have historically preceded downturns.
