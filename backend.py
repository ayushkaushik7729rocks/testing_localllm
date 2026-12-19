from flask import Flask, jsonify, render_template
import threading
import time
from datetime import datetime
import pandas as pd
from data_fetcher import MarketDataFetcher
from feature_engine import FeatureEngine
from signal_engine import SignalEngine
from decision_engine import DecisionEngine
from risk_engine import RiskEngine
from backtest_engine import BacktestEngine

# =====================================================
# CONFIGURATION
# =====================================================

ANGEL_API_KEY = "A7833dLS"
ANGEL_CLIENT_CODE = "AABY789155"
ANGEL_PIN = "9999"
ANGEL_TOTP_SECRET = "UWXMFQGL36DFA2Q5ISIIX6RBWM"

WATCHLIST = [

    "RELIANCE-EQ",
    "TCS-EQ",
    "BEL-EQ",
    "HDFCBANK-EQ",
    "ICICIBANK-EQ"

]

REFRESH_INTERVAL = 30

# =====================================================
# FLASK
# =====================================================

app = Flask(__name__)

# =====================================================
# INITIALIZE ENGINES
# =====================================================

print("=" * 60)
print("Initializing Trading Engines")
print("=" * 60)

fetcher = MarketDataFetcher(

    ANGEL_API_KEY,
    ANGEL_CLIENT_CODE,
    ANGEL_PIN,
    ANGEL_TOTP_SECRET

)

feature_engine = FeatureEngine()

signal_engine = SignalEngine()

decision_engine = DecisionEngine()

risk_engine = RiskEngine()
backtest_engine = BacktestEngine()

# =====================================================
# LOGIN
# =====================================================

print("Logging into Angel One...")

if not fetcher.login():

    raise Exception("Angel One Login Failed")

print("Login Successful")

# =====================================================
# CACHE
# =====================================================

latest_results = {}

last_update = None

engine_status = {

    "fetcher": False,
    "feature_engine": False,
    "signal_engine": False,
    "decision_engine": False,
    "risk_engine": False

}

# =====================================================
# PROCESS SINGLE STOCK
# =====================================================

def process_stock(symbol):

    global latest_results

    try:

        print(f"Processing {symbol}...")

        # --------------------------
        # Fetch Historical Data
        # --------------------------

        df = fetcher.fetch_historical(

            symbol=symbol,
            interval="FIVE_MINUTE",
            days=5

        )

        if df is None or len(df) == 0:

            print(symbol, "No Data")

            return

        engine_status["fetcher"] = True

        # --------------------------
        # Feature Engineering
        # --------------------------

        df = feature_engine.generate_features(df)

        engine_status["feature_engine"] = True

        # --------------------------
        # Signal Engine
        # --------------------------

        df = signal_engine.generate_signal(df)

        engine_status["signal_engine"] = True

        # --------------------------
        # Decision Engine
        # --------------------------

        df = decision_engine.generate_decision(df)

        engine_status["decision_engine"] = True

        # --------------------------
        # Risk Engine
        # --------------------------

        df = risk_engine.generate_risk(df)

        engine_status["risk_engine"] = True

        report = backtest_engine.run_backtest(df)

        print("\n========== BACKTEST REPORT ==========")

        print(report)

        print("=====================================\n")

        # --------------------------
        # Latest Candle
        # --------------------------

        row = df.iloc[-1]

        latest_results[symbol] = {

            "symbol": symbol,

            "datetime": str(row["Datetime"]),

            "price": float(row["Close"]),

            "open": float(row["Open"]),

            "high": float(row["High"]),

            "low": float(row["Low"]),

            "volume": float(row["Volume"]),

            # -----------------------
            # Decision
            # -----------------------

            "decision": row["Decision"],

            "trend": row["Trend"],

            "confidence": round(

                float(row["Confidence"]), 2

            ),

            "reason": row["Reason"],

            # -----------------------
            # Risk
            # -----------------------

            "entry": round(

                float(row["Entry"]),2

            ),

            "stoploss": 0 if pd.isna(row["StopLoss"]) else round(float(row["StopLoss"]),2),
            "target": 0 if pd.isna(row["Target"]) else round(float(row["Target"]),2),

            "risk_reward": 0 if pd.isna(row["Risk_Reward"]) else round(float(row["Risk_Reward"]),2),

            "quantity": int(

                row["Quantity"]

            ),

            "trade_valid": bool(

                row["Trade_Valid"]

            ),

            # -----------------------
            # Indicators
            # -----------------------

            "indicators":{

                "RSI": round(float(row["RSI"]),2),

                "MACD": round(float(row["MACD"]),2),

                "MACD_SIGNAL": round(float(row["MACD_Signal"]),2),

                "ADX": round(float(row["ADX"]),2),

                "ATR": round(float(row["ATR"]),2),

                "VWAP": round(float(row["VWAP"]),2),

                "MFI": round(float(row["MFI"]),2),

                "CMF": round(float(row["CMF"]),2),

                "Relative_Volume": round(
                    float(row["Relative_Volume"]),2
                )

            },

            # -----------------------
            # Scores
            # -----------------------

            "bullish_score": int(
                row["Bullish_Score"]
            ),

            "bearish_score": int(
                row["Bearish_Score"]
            ),

            "net_score": int(
                row["Net_Score"]
            )

        }

        print(f"{symbol} Updated Successfully")

    except Exception as e:

        print(f"Pipeline Failed : {symbol}")

        print(e)

# =====================================================
# UPDATE COMPLETE WATCHLIST
# =====================================================

def update_watchlist():

    global last_update

    print("\n" + "=" * 60)
    print("Updating Watchlist...")
    print("=" * 60)

    for symbol in WATCHLIST:
        process_stock(symbol)

    last_update = datetime.now()

    print("\nWatchlist Updated Successfully")
    print("=" * 60)


# =====================================================
# BACKGROUND THREAD
# =====================================================

def background_updater():

    while True:

        try:
            update_watchlist()

        except Exception as e:
            print("Background Thread Error")
            print(e)

        time.sleep(REFRESH_INTERVAL)


# =====================================================
# START BACKGROUND THREAD
# =====================================================

def start_background():

    thread = threading.Thread(
        target=background_updater,
        daemon=True
    )

    thread.start()

    print("Background Updater Started")


# =====================================================
# HOME PAGE
# =====================================================

@app.route("/")
def home():
    return render_template("index.html")


# =====================================================
# WATCHLIST API
# =====================================================

@app.route("/stock-data/all", methods=["GET"])
def all_stock_data():

    data = []

    for symbol in WATCHLIST:

        if symbol in latest_results:

            stock = latest_results[symbol]

            data.append({

                "symbol": stock["symbol"],
                "price": stock["price"],
                "decision": stock["decision"],
                "trend": stock["trend"],
                "confidence": stock["confidence"],
                "trade_valid": stock["trade_valid"]

            })

    return jsonify({

        "status": True,
        "count": len(data),
        "last_update": str(last_update),
        "data": data

    })


# =====================================================
# SINGLE STOCK API
# =====================================================

@app.route("/stock-data/<symbol>", methods=["GET"])
def single_stock(symbol):

    symbol = symbol.upper()

    if symbol not in latest_results:

        return jsonify({

            "status": False,
            "message": "Stock not found"

        }), 404

    return jsonify({

        "status": True,
        "data": latest_results[symbol]

    })


# =====================================================
# STATUS API
# =====================================================

@app.route("/api/status", methods=["GET"])
def api_status():

    return jsonify({

        "status": "Running",
        "broker": "Angel One",
        "watchlist_size": len(WATCHLIST),
        "last_update": str(last_update),
        "refresh_interval": REFRESH_INTERVAL,
        "engines": engine_status

    })


# =====================================================
# MANUAL REFRESH
# =====================================================

@app.route("/refresh", methods=["GET"])
def refresh_now():

    try:

        update_watchlist()

        return jsonify({

            "status": True,
            "message": "Watchlist Refreshed"

        })

    except Exception as e:

        return jsonify({

            "status": False,
            "error": str(e)

        })


# =====================================================
# MAIN
# =====================================================

if __name__ == "__main__":

    print("=" * 60)
    print("      AI STOCK TRADING BACKEND")
    print("=" * 60)

    print("Running Initial Market Scan...")
    update_watchlist()

    print("Starting Background Updater...")
    start_background()

    print("Starting Flask Server...")
    print("http://127.0.0.1:5000")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        use_reloader=False
    )