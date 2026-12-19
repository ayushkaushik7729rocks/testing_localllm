import pandas as pd
import numpy as np


class RiskEngine:

    def __init__(self):

        print("Risk Engine Initialized")

    # ==========================================
# MAIN RISK ENGINE
# ==========================================

    def generate_risk(self, df):

        if df is None or len(df) == 0:

            return None

        df = df.copy()

        df = self.calculate_entry(df)

        df = self.calculate_stoploss(df)

        df = self.calculate_target(df)

        df = self.calculate_risk_reward(df)

        df = self.calculate_position_size(df)

        df = self.validate_trade(df)

        return df
    
    # ==========================================
# ENTRY PRICE
# ==========================================

    def calculate_entry(self, df):

        df["Entry"] = df["Close"]

        return df
    
    # ==========================================
# STOPLOSS
# ==========================================

    def calculate_stoploss(self, df):

        df["StopLoss"] = np.where(

            df["Decision"].isin(["BUY", "STRONG BUY"]),

            df["Entry"] - (1.5 * df["ATR"]),

            np.where(

                df["Decision"].isin(["SELL", "STRONG SELL"]),

                df["Entry"] + (1.5 * df["ATR"]),

                np.nan

            )

        )

        return df
    
    # ==========================================
# TARGET
# ==========================================

    def calculate_target(self, df):

        risk = abs(

            df["Entry"] -

            df["StopLoss"]

        )

        df["Target"] = np.where(

            df["Decision"].isin(["BUY", "STRONG BUY"]),

            df["Entry"] + (2 * risk),

            np.where(

                df["Decision"].isin(["SELL", "STRONG SELL"]),

                df["Entry"] - (2 * risk),

                np.nan

            )

        )

        return df
    
    # ==========================================
# RISK REWARD
# ==========================================

    def calculate_risk_reward(self, df):

        reward = abs(

            df["Target"] -

            df["Entry"]

        )

        risk = abs(

            df["Entry"] -

            df["StopLoss"]

        )

        risk = risk.replace(0, np.nan)

        df["Risk_Reward"] = (reward /risk)

        return df
    
    # ==========================================
# POSITION SIZE
# ==========================================

    def calculate_position_size(self, df):

        CAPITAL = 100000

        RISK_PERCENT = 1

        risk_amount = CAPITAL * (

            RISK_PERCENT / 100

        )

        stop_distance = abs(

            df["Entry"] -

            df["StopLoss"]

        )

        stop_distance = stop_distance.replace(0, np.nan)

        df["Quantity"] = (

            risk_amount /

            stop_distance

        )

        df["Quantity"] = (

            df["Quantity"]

            .fillna(0)

            .astype(int)

        )

        return df
    
    # ==========================================
# VALIDATE TRADE
# ==========================================

    def validate_trade(self, df):

        df["Trade_Valid"] = True

        df.loc[

            df["Confidence"] < 60,

            "Trade_Valid"

        ] = False

        df.loc[

            df["Risk_Reward"] < 2,

            "Trade_Valid"

        ] = False

        df.loc[

            df["Decision"] == "HOLD",

            "Trade_Valid"

        ] = False

        return df
    
    