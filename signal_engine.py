import pandas as pd
import numpy as np


class SignalEngine:

    def __init__(self):

        print("Signal Engine Initialized")

        self.weights = {

        # -----------------------------
        # TREND
        # -----------------------------

            "EMA": 4,

            "VWAP": 3,

            "ADX": 3,

        # -----------------------------
        # MOMENTUM
        # -----------------------------

            "MACD": 4,

            "RSI": 3,

            "STOCH_RSI": 2,

        # -----------------------------
        # VOLUME
        # -----------------------------

            "OBV": 2,

            "CMF": 2,

            "MFI": 2,

            "RELATIVE_VOLUME": 2,

        # -----------------------------
        # PRICE ACTION
        # -----------------------------

            "HAMMER": 2,

            "SHOOTING_STAR": 2,

            "DOJI": 1,

            "BULLISH_CANDLE": 1,

            "BEARISH_CANDLE": 1,

        # -----------------------------
        # MARKET STRUCTURE
        # -----------------------------

            "SUPPORT": 3,

            "RESISTANCE": 3
        }

    # ==========================================
    # MAIN SIGNAL FUNCTION
    # ==========================================

    def generate_signal(self, df):

        if df is None or len(df) == 0:

            return None

        df = df.copy()

        df["Bullish_Score"] = 0

        df["Bearish_Score"] = 0

        df = self.score_ema(df)

        df = self.score_vwap(df)

        df = self.score_macd(df)

        df = self.score_rsi(df)

        df = self.score_stochastic_rsi(df)

        df = self.score_adx(df)

        df = self.score_volume(df)

        df = self.score_price_action(df)

        df = self.score_market_structure(df)

        return df
# ==========================================
# EMA SCORE
# ==========================================

    def score_ema(self, df):

        bullish = (

            (df["EMA9"] > df["EMA20"])

            &

            (df["EMA20"] > df["EMA50"])

        )

        bearish = (

            (df["EMA9"] < df["EMA20"])

            &

            (df["EMA20"] < df["EMA50"])

        )
        weight = self.weights["EMA"]

        df.loc[bullish, "Bullish_Score"] += weight

        df.loc[bearish, "Bearish_Score"] += weight

        return df
    
    # ==========================================
# RSI SCORE
# ==========================================

    def score_rsi(self, df):

        bullish = (

            (df["RSI"] > 55)

            &

            (df["RSI"] < 70)

        )

        bearish = (

            (df["RSI"] < 45)

            &

            (df["RSI"] > 30)

        )

        weight = self.weights["RSI"]

        df.loc[bullish, "Bullish_Score"] += weight

        df.loc[bearish, "Bearish_Score"] += weight

        return df
    
    # ==========================================
# MACD SCORE
# ==========================================

    def score_macd(self, df):

        weight = self.weights["MACD"]

        bullish = (

            df["MACD"]

            >

            df["MACD_Signal"]

        )

        bearish = (

            df["MACD"]

            <

            df["MACD_Signal"]

        )

        weight = self.weights["MACD"]

        df.loc[bullish, "Bullish_Score"] += weight

        df.loc[bearish, "Bearish_Score"] += weight

        return df
    
    # ==========================================
# VWAP SCORE
# ==========================================

    def score_vwap(self, df):
        weight = self.weights["VWAP"]

        bullish = (

            df["Close"]

            >

            df["VWAP"]

        )

        bearish = (

            df["Close"]

            < df["VWAP"])

        df.loc[bullish, "Bullish_Score"] += weight

        df.loc[bearish, "Bearish_Score"] += weight

        return df
    
    def score_stochastic_rsi(self, df):

        weight = self.weights["STOCH_RSI"]

        bullish = (

            df["Stoch_RSI_K"]

            >

            df["Stoch_RSI_D"]

        )

        bearish = (

            df["Stoch_RSI_K"]

            <

            df["Stoch_RSI_D"]

        )

        df.loc[bullish, "Bullish_Score"] += weight

        df.loc[bearish, "Bearish_Score"] += weight

        return df

    def score_adx(self, df):

        weight = self.weights["ADX"]

        bullish = (

            (df["+DI"] > df["-DI"])

            &

            (df["ADX"] > 25)

        )

        bearish = (

            (df["-DI"] > df["+DI"])

            &

            (df["ADX"] > 25)

        )

        df.loc[bullish, "Bullish_Score"] += weight

        df.loc[bearish, "Bearish_Score"] += weight

        return df
    
    def score_volume(self, df):

        bullish = (

            (df["CMF"] > 0)

            &

            (df["Relative_Volume"] > 1)

            )

        bearish = (

            (df["CMF"] < 0)

            &

            (df["Relative_Volume"] > 1)

        )

        df.loc[bullish, "Bullish_Score"] += (

            self.weights["CMF"]

            +

            self.weights["RELATIVE_VOLUME"]

        )

        df.loc[bearish, "Bearish_Score"] += (

            self.weights["CMF"]

            +

            self.weights["RELATIVE_VOLUME"]

        )

        return df
    
    def score_price_action(self, df):

        df.loc[

            df["Hammer"] == 1,

            "Bullish_Score"

        ] += self.weights["HAMMER"]

        df.loc[

            df["Shooting_Star"] == 1,

            "Bearish_Score"

        ] += self.weights["SHOOTING_STAR"]

        df.loc[

            df["Bullish_Candle"] == 1,

            "Bullish_Score"

        ] += self.weights["BULLISH_CANDLE"]

        df.loc[

            df["Bearish_Candle"] == 1,

            "Bearish_Score"

        ] += self.weights["BEARISH_CANDLE"]

        return df
    
    def score_market_structure(self, df):

        bullish = (

            df["Close"]

            >

            df["Resistance1"]

        )

        bearish = (

            df["Close"]

            <

            df["Support1"]

        )

        df.loc[

            bullish,

            "Bullish_Score"

        ] += self.weights["RESISTANCE"]

        df.loc[

            bearish,

            "Bearish_Score"

        ] += self.weights["SUPPORT"]

        return df
    
    