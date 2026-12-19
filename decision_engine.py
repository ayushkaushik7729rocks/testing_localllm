import pandas as pd
import numpy as np


class DecisionEngine:

    def __init__(self):

        print("Decision Engine Initialized")

    # ==========================================
# MAIN DECISION ENGINE
# ==========================================

    def generate_decision(self, df):

        if df is None or len(df) == 0:

            return None

        df = df.copy()

        df["Net_Score"] = (

            df["Bullish_Score"]

            -

            df["Bearish_Score"]

        )

        df = self.calculate_confidence(df)

        df = self.classify_trend(df)

        df = self.generate_trade_signal(df)

        df = self.generate_reason(df)

        return df
    
    # ==========================================
# CONFIDENCE
# ==========================================

    def calculate_confidence(self, df):

        total = (

            df["Bullish_Score"]

            +

            df["Bearish_Score"]

        )

        total = total.replace(0, 1)

        df["Confidence"] = (

            abs(df["Net_Score"])

            /

            total

        ) * 100

        return df

    # ==========================================
# TREND
# ==========================================

    def classify_trend(self, df):

        conditions = [

            df["Net_Score"] >= 15,

            df["Net_Score"] >= 8,

            df["Net_Score"] <= -15,

            df["Net_Score"] <= -8

        ]

        values = [

            "Strong Bullish",

            "Bullish",

            "Strong Bearish",

            "Bearish"

        ]

        df["Trend"] = np.select(

            conditions,

            values,

            default="Neutral"

        )

        return df
    
    # ==========================================
# BUY SELL HOLD
# ==========================================

    def generate_trade_signal(self, df):

        conditions = [

            df["Net_Score"] >= 15,

            df["Net_Score"] >= 8,

            df["Net_Score"] <= -15,

            df["Net_Score"] <= -8

        ]

        values = [

            "STRONG BUY",

            "BUY",

            "STRONG SELL",

            "SELL"

        ]

        df["Decision"] = np.select(

            conditions,

            values,

            default="HOLD"

        )

        return df
    
    # ==========================================
# REASON
# ==========================================

    def generate_reason(self, df):

        reasons = []

        for _, row in df.iterrows():

            text = []

            if row["EMA9"] > row["EMA20"]:

                text.append("EMA Bullish")

            if row["MACD"] > row["MACD_Signal"]:

                text.append("MACD Bullish")

            if row["RSI"] > 55:

                text.append("RSI Strong")

            if row["Close"] > row["VWAP"]:

                text.append("Above VWAP")

            if row["ADX"] > 25:

                text.append("Strong Trend")

            reasons.append(

                ", ".join(text)

            )

        df["Reason"] = reasons

        return df
    
    