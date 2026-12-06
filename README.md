[README.md](https://github.com/user-attachments/files/35926625/README.md)
# Meme Short Terminal (Kraken Edition)

US-friendly shorting dashboard for Kraken perpetual futures.

## Quick Start

1. Install requirements:
   ```
   pip install -r requirements.txt
   ```

2. Start the dashboard:
   ```
   streamlit run dashboard.py
   ```

3. In the sidebar:
   - Exchange: **kraken**
   - Coin: **DOGE/USD** or **SHIB/USD**
   - Turn on **SHORT BIAS**
   - Save settings

4. In a separate window, run the bot:
   ```
   python bot.py
   ```

## Kraken Setup (when ready for real trading)

1. Create a free Kraken account (available in North Carolina).
2. Enable Futures / Derivatives if prompted.
3. Create an API key with **Futures** trading permission.
4. Put the key and secret in your `.env` file.
5. Deposit a small amount of USD.
6. Keep **PAPER MODE** on until you see it working.

**Note:** Kraken US perps currently support DOGE, SHIB, and major coins. Wilder meme coins (PEPE, WIF, etc.) are not available on regulated US exchanges.
