"""
Coinbase Bot Trader
Paper trading by default. Switch DRY_RUN=false only when you are ready for real money.
"""

import os
import time
import logging
from typing import Optional

import ccxt
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("bot")


class CoinbaseBot:
    def __init__(self):
        self.symbol = os.getenv("SYMBOL", "BTC/USD")
        self.timeframe = os.getenv("TIMEFRAME", "1h")
        self.dry_run = os.getenv("DRY_RUN", "true").lower() in ("true", "1", "yes")
        self.strategy_name = os.getenv("STRATEGY", "rsi").lower()
        self.short_bias = os.getenv("SHORT_BIAS", "true").lower() in ("true", "1", "yes")

        self.risk_pct = float(os.getenv("RISK_PCT", "0.5"))
        self.stop_loss_pct = float(os.getenv("STOP_LOSS_PCT", "1.5"))
        self.max_position_pct = float(os.getenv("MAX_POSITION_PCT", "5.0"))

        # Exchange via ccxt
        exchange_id = os.getenv("EXCHANGE", "kraken").lower()
        api_key = os.getenv("API_KEY") or None
        secret = os.getenv("API_SECRET") or None
        if secret:
            # Clean common issues with .env and PEM keys
            secret = secret.strip().strip('"').strip("'")
            secret = secret.replace("\\n", "\n").replace("\r", "")
            if "BEGIN" not in secret and exchange_id == "coinbase":
                secret = "-----BEGIN EC PRIVATE KEY-----\n" + secret
            if "END" not in secret and exchange_id == "coinbase":
                secret = secret + "\n-----END EC PRIVATE KEY-----"
        log.info("API Key loaded: %s", "yes" if api_key else "NO")
        log.info("Secret loaded: %s (length %d)", "yes" if secret else "NO", len(secret) if secret else 0)
        ex_class = getattr(ccxt, exchange_id)
        self.exchange = ex_class({
            "apiKey": api_key,
            "secret": secret,
            "enableRateLimit": True,
        })

        # Paper trading state (used when DRY_RUN=true)
        self.paper_usdt = 10_000.0
        self.position = 0.0
        self.entry_price: Optional[float] = None
        self.stop_price: Optional[float] = None

        mode = "PAPER (safe)" if self.dry_run else "LIVE (real money)"
        log.info("Started | %s | %s | strategy=%s | %s", self.symbol, self.timeframe, self.strategy_name, mode)
        if self.dry_run:
            log.info("Paper balance: $%.2f  (no real orders will be sent)", self.paper_usdt)

    def get_price(self) -> float:
        return self.exchange.fetch_ticker(self.symbol)["last"]

    def fetch_ohlcv(self, limit=100):
        return self.exchange.fetch_ohlcv(self.symbol, self.timeframe, limit=limit)

    def get_equity(self) -> float:
        if self.dry_run:
            return self.paper_usdt + self.position * self.get_price()
        # live
        try:
            bal = self.exchange.fetch_balance()
            log.info("Raw balance response: %s", bal)
            usd = bal["total"].get("USD", 0) or bal["total"].get("USDT", 0) or 0
            base = self.symbol.split("/")[0]
            base_amt = bal["total"].get(base, 0) or 0
            return usd + base_amt * self.get_price()
        except Exception as e:
            log.error("Could not fetch balance: %s", e)
            return 0.0

    def place_order(self, side: str, amount: float):
        amount = abs(round(amount, 8))
        if amount <= 0:
            return

        price = self.get_price()
        if self.dry_run:
            cost = amount * price
            if side == "buy":
                if self.paper_usdt < cost:
                    log.warning("Not enough paper money")
                    return
                self.paper_usdt -= cost
                self.position += amount
                self.entry_price = price
                self.stop_price = price * (1 - self.stop_loss_pct / 100)
                log.info("[PAPER BUY] %.6f %s @ $%.2f  | stop @ $%.2f", amount, self.symbol, price, self.stop_price)
            else:
                self.paper_usdt += cost
                self.position = max(0.0, self.position - amount)
                log.info("[PAPER SELL] %.6f %s @ $%.2f", amount, self.symbol, price)
                if self.position == 0:
                    self.entry_price = self.stop_price = None
            return

        # Real order
        try:
            order = self.exchange.create_market_order(self.symbol, side, amount)
            log.info("LIVE %s order placed: %s", side.upper(), order.get("id"))
        except Exception as e:
            log.error("Live order failed: %s", e)

    # ----- simple indicators -----
    @staticmethod
    def sma(closes, period):
        return sum(closes[-period:]) / period if len(closes) >= period else None

    @staticmethod
    def rsi(closes, period=14):
        if len(closes) < period + 1:
            return None
        gains = losses = 0.0
        for i in range(1, period + 1):
            diff = closes[-i] - closes[-i - 1]
            if diff > 0:
                gains += diff
            else:
                losses -= diff
        if losses == 0:
            return 100
        rs = (gains / period) / (losses / period)
        return 100 - (100 / (1 + rs))

    def strategy(self, ohlcv) -> Optional[str]:
        closes = [c[4] for c in ohlcv]
        signal = None
        if self.strategy_name == "sma" and len(closes) >= 20:
            fast = self.sma(closes, 10)
            slow = self.sma(closes, 20)
            prev_fast = self.sma(closes[:-1], 10)
            prev_slow = self.sma(closes[:-1], 20)
            if prev_fast <= prev_slow and fast > slow:
                signal = "buy"
            if prev_fast >= prev_slow and fast < slow:
                signal = "sell"
        elif self.strategy_name == "rsi":
            r = self.rsi(closes)
            if r is not None:
                if r < 30:
                    signal = "buy"
                if r > 70:
                    signal = "sell"
        
        # Short bias for meme coins
        if getattr(self, "short_bias", False):
            if signal == "buy":
                return None
            if signal == "sell":
                return "short"
        return signal

    def check_stop(self, price: float) -> bool:
        if self.position > 0 and self.stop_price and price <= self.stop_price:
            log.warning("STOP-LOSS hit at $%.2f", price)
            self.place_order("sell", self.position)
            return True
        return False

    def size_position(self, price: float) -> float:
        equity = self.get_equity()
        if equity <= 0:
            return 0.0
        risk_dollars = equity * (self.risk_pct / 100)
        stop_distance = price * (self.stop_loss_pct / 100)
        amount = risk_dollars / stop_distance if stop_distance else 0
        max_amount = (equity * self.max_position_pct / 100) / price
        return min(amount, max_amount)

    def run(self):
        log.info("Watching market... (Ctrl+C to stop)")
        while True:
            try:
                ohlcv = self.fetch_ohlcv()
                price = self.get_price()
                signal = self.strategy(ohlcv)

                if self.check_stop(price):
                    time.sleep(30)
                    continue

                log.info(
                    "Price $%.2f | Signal: %s | Position: %.6f | Equity: $%.2f",
                    price, signal or "-", self.position, self.get_equity()
                )

                if signal == "buy" and self.position <= 0:
                    amt = self.size_position(price)
                    if amt > 0:
                        self.place_order("buy", amt)
                elif signal in ("sell", "short") and self.position > 0:
                    self.place_order("sell", self.position)
                elif signal == "short" and self.position <= 0:
                    amt = self.size_position(price)
                    if amt > 0:
                        self.place_order("sell", amt)  # open short

            except KeyboardInterrupt:
                log.info("Stopped.")
                break
            except Exception as e:
                log.error("Error: %s", e)

            time.sleep(60)  # check every minute


if __name__ == "__main__":
    bot = CoinbaseBot()
    bot.run()
