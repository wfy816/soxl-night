import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import os

FILE = "soxl_night.csv"

df = yf.download("SOXL", interval="1m", period="7d", prepost=True)
df = df.reset_index()

df['Datetime'] = df['Datetime'].dt.tz_convert('US/Eastern')

def is_night(t):
    return (t.time() >= pd.to_datetime("16:00").time()) and (t.time() <= pd.to_datetime("20:00").time())

df = df[df['Datetime'].apply(is_night)]

df['amount'] = df['Close'] * df['Volume']
df['date'] = df['Datetime'].dt.date

daily = df.groupby('date')['amount'].sum().reset_index()

if os.path.exists(FILE):
    old = pd.read_csv(FILE)
    combined = pd.concat([old, daily])
    combined = combined.drop_duplicates(subset=['date'], keep='last')
else:
    combined = daily

combined = combined.sort_values('date')
combined.to_csv(FILE, index=False)

combined['ma5'] = combined['amount'].rolling(5).mean()
combined['spike'] = combined['amount'] > combined['ma5'] * 2

plt.figure()
colors = ['red' if x else 'blue' for x in combined['spike']]
plt.bar(combined['date'].astype(str), combined['amount'], color=colors)

plt.xticks(rotation=45)
plt.title("SOXL Night Volume")
plt.tight_layout()

plt.savefig("soxl.png")

print("Done")
print(combined.tail())
