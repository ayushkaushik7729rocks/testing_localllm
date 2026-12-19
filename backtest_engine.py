import pandas as pd
import numpy as np


class BacktestEngine:

    def __init__(self):

        print("Backtest Engine Initialized")

    # ==========================================
# MAIN BACKTEST
# ==========================================

    def run_backtest(self, df):

        if df is None:

            return None

        trades = []

        for i in range(len(df)-1):

            row = df.iloc[i]

            result = self.execute_trade(

                row,

                df.iloc[i+1:]

            )

            if result is not None:

                trades.append(result)

        return self.generate_report(trades)
    
    # ==========================================
# EXECUTE TRADE
# ==========================================

    def execute_trade(

        self,

        signal,

        future

    ):

        if signal["Trade_Valid"] == False:

            return None

        entry = signal["Entry"]

        stop = signal["StopLoss"]

        target = signal["Target"]

        decision = signal["Decision"]

        for _, candle in future.iterrows():

            high = candle["High"]

            low = candle["Low"]

            if decision in ["BUY", "STRONG BUY"]:

                if low <= stop:

                    return {

                        "Result":"LOSS",

                        "Profit": stop-entry

                    }

                if high >= target:

                    return {

                        "Result":"WIN",

                        "Profit": target-entry

                    }

            elif decision in ["SELL", "STRONG SELL"]:

                if high >= stop:

                    return {

                        "Result":"LOSS",

                        "Profit": entry-stop

                    }

                if low <= target:

                    return {

                        "Result":"WIN",

                        "Profit": entry-target

                    }

        return None
    
    # ==========================================
# REPORT
# ==========================================

    def generate_report(

        self,

        trades

    ):

        if len(trades)==0:

            return {}

        df = pd.DataFrame(trades)

        wins = len(

            df[df["Result"]=="WIN"]

        )

        losses = len(

            df[df["Result"]=="LOSS"]

        )

        total = len(df)

        gross_profit = (

            df[df["Profit"]>0]

            ["Profit"]

            .sum()

        )

        gross_loss = abs(

            df[df["Profit"]<0]

            ["Profit"]

            .sum()

        )

        report = {

            "Total Trades": total,

            "Wins": wins,

            "Losses": losses,

            "Win Rate":

                wins*100/total,

            "Gross Profit":

                gross_profit,

            "Gross Loss":

                gross_loss,

            "Net Profit":

                gross_profit-gross_loss

        }

        return report
    
    