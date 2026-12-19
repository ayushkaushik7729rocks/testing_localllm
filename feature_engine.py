import pandas as pd
import numpy as np
import ta

class FeatureEngine:
    def __init__(self):
        print("Feature Engine Initialized")
    
    # ==========================================
    # GENERATE ALL FEATURES
    # ==========================================
    def generate_features(self, df):

        if df is None or len(df) == 0:

            return None

        df = df.copy()

    # -----------------------------
    # TREND
    # -----------------------------

        df = self.calculate_ema(df)
        df = self.calculate_vwap(df)

    # -----------------------------
    # MOMENTUM
    # -----------------------------

        df = self.calculate_rsi(df)
        df = self.calculate_macd(df)
        df = self.calculate_stochastic_rsi(df)

    # -----------------------------
    # VOLATILITY
    # -----------------------------

        df = self.calculate_atr(df)
        df = self.calculate_bollinger(df)

    # -----------------------------
    # TREND STRENGTH
    # -----------------------------

        df = self.calculate_adx(df)

    # -----------------------------
    # VOLUME
    # -----------------------------

        df = self.calculate_obv(df)
        df = self.calculate_mfi(df)
        df = self.calculate_cmf(df)
        df = self.calculate_relative_volume(df)

            # -----------------------------
    # PRICE ACTION
    # -----------------------------

        df = self.calculate_candle_features(df)
        df = self.calculate_doji(df)
        df = self.calculate_hammer(df)
        df = self.calculate_shooting_star(df)
        
    # -----------------------------
    # MARKET STRUCTURE
    # -----------------------------

        df = self.calculate_price_distance(df)

        df = self.calculate_support_resistance(df)

        df = self.calculate_pivot_points(df)

        return df

    # ==========================================
    # EMA
    # ==========================================
    def calculate_ema(self, df):
        df["EMA9"] = ta.trend.EMAIndicator(
            close=df["Close"],
            window=9
        ).ema_indicator()
        df["EMA20"] = ta.trend.EMAIndicator(
            close=df["Close"],
            window=20
        ).ema_indicator()
        df["EMA50"] = ta.trend.EMAIndicator(
            close=df["Close"],
            window=50
        ).ema_indicator()
        df["EMA100"] = ta.trend.EMAIndicator(
            close=df["Close"],
            window=100
        ).ema_indicator()
        df["EMA200"] = ta.trend.EMAIndicator(
            close=df["Close"],
            window=200
        ).ema_indicator()
        return df
    
    # ==========================================
    # VWAP
    # ==========================================
    def calculate_vwap(self, df):
        df["VWAP"] = ta.volume.VolumeWeightedAveragePrice(
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            volume=df["Volume"]
        ).volume_weighted_average_price()
        return df
    
    # ==========================================
    # RSI
    # ==========================================
    def calculate_rsi(self, df):
        df["RSI"] = ta.momentum.RSIIndicator(
            close=df["Close"],
            window=14
        ).rsi()
        return df
    
    # ==========================================
    # MACD
    # ==========================================
    def calculate_macd(self, df):
        macd = ta.trend.MACD(
            close=df["Close"]
        )
        df["MACD"] = macd.macd()
        df["MACD_Signal"] = macd.macd_signal()
        df["MACD_Histogram"] = macd.macd_diff()
        return df
    
    # ==========================================
    # ATR
    # ==========================================
    def calculate_atr(self, df):
        df["ATR"] = ta.volatility.AverageTrueRange(
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            window=14
        ).average_true_range()
        return df
    
    # ==========================================
    # BOLLINGER BANDS
    # ==========================================
    def calculate_bollinger(self, df):
        bb = ta.volatility.BollingerBands(
            close=df["Close"],
            window=20,
            window_dev=2
        )
        df["BB_Upper"] = bb.bollinger_hband()
        df["BB_Middle"] = bb.bollinger_mavg()
        df["BB_Lower"] = bb.bollinger_lband()
        df["BB_Width"] = (
            df["BB_Upper"] -
            df["BB_Lower"]
        )
        return df
    
    # ==========================================
# STOCHASTIC RSI
# ==========================================

    def calculate_stochastic_rsi(self, df):

        stoch = ta.momentum.StochRSIIndicator(
            close=df["Close"],
            window=14,
            smooth1=3,
            smooth2=3
        )

        df["Stoch_RSI"] = stoch.stochrsi()

        df["Stoch_RSI_K"] = stoch.stochrsi_k()

        df["Stoch_RSI_D"] = stoch.stochrsi_d()

        return df 

    # ==========================================
# ADX
# ==========================================

    def calculate_adx(self, df):

        adx = ta.trend.ADXIndicator(
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            window=14
        )

        df["ADX"] = adx.adx()

        df["+DI"] = adx.adx_pos()

        df["-DI"] = adx.adx_neg()

        return df 

    # ==========================================
# OBV
# ==========================================

    def calculate_obv(self, df):

        obv = ta.volume.OnBalanceVolumeIndicator(
            close=df["Close"],
            volume=df["Volume"]
        )

        df["OBV"] = obv.on_balance_volume()

        return df


# ==========================================
# MONEY FLOW INDEX
# ==========================================


    def calculate_mfi(self, df):

        mfi = ta.volume.MFIIndicator(
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            volume=df["Volume"],
            window=14
        )

        df["MFI"] = mfi.money_flow_index()

        return df

    # ==========================================
# CHAIKIN MONEY FLOW
# ==========================================

    def calculate_cmf(self, df):

        cmf = ta.volume.ChaikinMoneyFlowIndicator(
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            volume=df["Volume"],
            window=20
        )

        df["CMF"] = cmf.chaikin_money_flow()

        return df
    
    # ==========================================
# RELATIVE VOLUME
# ==========================================

    def calculate_relative_volume(self, df):

        df["Volume_SMA20"] = (
            df["Volume"]
            .rolling(20)
            .mean()
        )

        df["Relative_Volume"] = (
            df["Volume"] /
            df["Volume_SMA20"]
        )

        return df
    
    # ==========================================
# CANDLE FEATURES
# ==========================================

    def calculate_candle_features(self, df):

        df["Body_Size"] = (
            df["Close"] - df["Open"]
        ).abs()

        df["Upper_Wick"] = (
            df["High"] -
            df[["Open", "Close"]].max(axis=1)
        )

        df["Lower_Wick"] = (
            df[["Open", "Close"]].min(axis=1) -
            df["Low"]
        )

        df["Candle_Range"] = (
            df["High"] -
            df["Low"]
        )

        df["Bullish_Candle"] = (
            df["Close"] > df["Open"]
        ).astype(int)

        df["Bearish_Candle"] = (
            df["Close"] < df["Open"]
        ).astype(int)

        return df
    
    # ==========================================
# DOJI
# ==========================================

    def calculate_doji(self, df):

        df["Doji"] = (
            df["Body_Size"] <=
            (df["Candle_Range"] * 0.10)
        ).astype(int)

        return df
    
# ==========================================
# HAMMER
# ==========================================

    def calculate_hammer(self, df):

        df["Hammer"] = (

            (df["Lower_Wick"] > df["Body_Size"] * 2)

            &

            (df["Upper_Wick"] < df["Body_Size"])

        ).astype(int)

        return df
    
    # ==========================================
# SHOOTING STAR
# ==========================================

    def calculate_shooting_star(self, df):  

        df["Shooting_Star"] = (

            (df["Upper_Wick"] > df["Body_Size"] * 2)

            &

            (df["Lower_Wick"] < df["Body_Size"])

        ).astype(int)

        return df
    
    # ==========================================
# DISTANCE FROM EMA
# ==========================================

    def calculate_price_distance(self, df):

        df["Distance_EMA20"] = (

            df["Close"] -

            df["EMA20"]

        )

        df["Distance_EMA50"] = (

            df["Close"] -

            df["EMA50"]

        )

        df["Distance_VWAP"] = (

            df["Close"] -

            df["VWAP"]

        )

        return df   
    
    # ==========================================
# PREVIOUS HIGH LOW
# ==========================================

    def calculate_support_resistance(self, df):

        df["Previous_High"] = (

            df["High"]

            .shift(1)

        )

        df["Previous_Low"] = (

            df["Low"]

            .shift(1)

        )

        return df
    
    # ==========================================
# PIVOT POINTS
# ==========================================

    def calculate_pivot_points(self, df):

        df["Pivot"] = (

            df["High"]

            +

            df["Low"]

            +

            df["Close"]

        ) / 3

        df["Resistance1"] = (

            2 *

            df["Pivot"]

            -

            df["Low"]

        )

        df["Support1"] = (

            2 *

            df["Pivot"]

            -


            df["High"]

        )

        df["Resistance2"] = (

            df["Pivot"]

            +

            (df["High"] - df["Low"])

        )

        df["Support2"] = (

            df["Pivot"]

            -

            (df["High"] - df["Low"])

        )

        return df
    
