import pandas as pd
import numpy as np

# Simulation parameters
np.random.seed(1)  # Seed that ensures at least one trade within 60 days
days = 60
dt = 1/365.0  # Daily time step
mu = 0.5      # Expected return (annualized)
sigma = 1.0   # Volatility (annualized)
S0 = 50000    # Initial price

# Generate price path using Geometric Brownian Motion
prices = [S0]
for _ in range(1, days):
    # GBM formula
    drift = (mu - 0.5 * sigma**2) * dt
    shock = sigma * np.sqrt(dt) * np.random.normal()
    prices.append(prices[-1] * np.exp(drift + shock))

# Create DataFrame
df = pd.DataFrame({'Day': range(1, days + 1), 'Price': prices})

# Calculate Moving Averages
df['MA7'] = df['Price'].rolling(window=7).mean()
df['MA30'] = df['Price'].rolling(window=30).mean()

# Trading Algorithm
initial_cash = 100000.0
cash = initial_cash
btc_held = 0.0

print("--- Daily Ledger ---")
trades = 0
for index, row in df.iterrows():
    day = int(row['Day'])
    price = row['Price']
    ma7 = row['MA7']
    ma30 = row['MA30']

    if pd.notna(ma7) and pd.notna(ma30):
        if index > 0:
            prev_ma7 = df.loc[index - 1, 'MA7']
            prev_ma30 = df.loc[index - 1, 'MA30']

            # Need to ensure previous MA30 was not NaN for a valid cross
            if pd.notna(prev_ma7) and pd.notna(prev_ma30):
                if prev_ma7 <= prev_ma30 and ma7 > ma30:
                    if cash > 0:
                        btc_bought = cash / price
                        print(f"Day {day:2d} | BUY  | Price: ${price:,.2f} | Bought {btc_bought:.4f} BTC with ${cash:,.2f}")
                        btc_held += btc_bought
                        cash = 0.0
                        trades += 1

                elif prev_ma7 >= prev_ma30 and ma7 < ma30:
                    if btc_held > 0:
                        cash_gained = btc_held * price
                        print(f"Day {day:2d} | SELL | Price: ${price:,.2f} | Sold {btc_held:.4f} BTC for ${cash_gained:,.2f}")
                        cash += cash_gained
                        btc_held = 0.0
                        trades += 1

if trades == 0:
    print("No trades executed during the simulation period.")

print("\n--- Final Portfolio Performance ---")
final_price = df.iloc[-1]['Price']
final_portfolio_value = cash + (btc_held * final_price)
roi = ((final_portfolio_value - initial_cash) / initial_cash) * 100

print(f"Final Cash Balance:    ${cash:,.2f}")
print(f"Final BTC Holdings:    {btc_held:.4f} BTC")
print(f"Final BTC Price:       ${final_price:,.2f}")
print(f"Final Portfolio Value: ${final_portfolio_value:,.2f}")
print(f"Return on Investment:  {roi:,.2f}%")
