import requests
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ----------------------------------------
# 1. GET DATA USING REQUESTS (API CALL)
# ----------------------------------------
url = "https://api.coindesk.com/v1/bpi/currentprice.json"
response = requests.get(url)
data = response.json()

# Extract useful values
price_usd = data["bpi"]["USD"]["rate_float"]
price_gbp = data["bpi"]["GBP"]["rate_float"]
price_eur = data["bpi"]["EUR"]["rate_float"]

# ----------------------------------------
# 2. CREATE PANDAS DATAFRAME
# ----------------------------------------
df = pd.DataFrame({
    "Currency": ["USD", "GBP", "EUR"],
    "Bitcoin Price": [price_usd, price_gbp, price_eur]
})

print("Data from API:")
print(df)

# ----------------------------------------
# 3. NUMPY – CALCULATE STATISTICS
# ----------------------------------------
prices = np.array([price_usd, price_gbp, price_eur])

avg_price = np.mean(prices)
max_price = np.max(prices)
min_price = np.min(prices)

print("\nStatistics:")
print("Average:", avg_price)
print("Highest:", max_price)
print("Lowest:", min_price)

# ----------------------------------------
# 4. MATPLOTLIB – DRAW GRAPH
# ----------------------------------------
plt.bar(df["Currency"], df["Bitcoin Price"])
plt.title("Bitcoin Price in Different Currencies")
plt.xlabel("Currency")
plt.ylabel("Price")
plt.show()
