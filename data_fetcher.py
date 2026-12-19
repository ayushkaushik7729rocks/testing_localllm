from SmartApi import SmartConnect
import pyotp
import pandas as pd
from datetime import datetime, timedelta
import traceback


class MarketDataFetcher:

    def __init__(
        self,
        api_key,
        client_code,
        pin,
        totp_secret
    ):

        self.api_key = api_key
        self.client_code = client_code
        self.pin = pin
        self.totp_secret = totp_secret

        self.smart = None

        self.jwt_token = None
        self.refresh_token = None
        self.feed_token = None

        self.market_data = {}

        self.watchlist = [
            "RELIANCE-EQ",
            "TCS-EQ",
            "BEL-EQ",
            "ICICIBANK-EQ",
            "HDFCBANK-EQ"
        ]
        self.symbol_tokens = {}

        print("MarketDataFetcher Initialized")

    def login(self):

        try:

            self.smart = SmartConnect(api_key=self.api_key)

            totp = pyotp.TOTP(
                self.totp_secret
            ).now()

            session = self.smart.generateSession(

                self.client_code,

                self.pin,

                totp

            )

            self.jwt_token = session["data"]["jwtToken"]

            self.refresh_token = session["data"]["refreshToken"]

            self.feed_token = self.smart.getfeedToken()

            print("Login Successful")

            return True

        except Exception as e:

            print("Login Failed")

            print(e)

            traceback.print_exc()

            return False
        
    def logout(self):

        try:

            self.smart.terminateSession(
                self.client_code
            )

            print("Logged Out")

        except:

            pass

    def is_logged_in(self):

        if self.smart is None:

            return False

        return True
    
    def ensure_login(self):

        if not self.is_logged_in():

            self.login()

    # ==========================================
# SEARCH SYMBOL TOKEN
# ==========================================

    def search_symbol(self, symbol):

        self.ensure_login()

        # Return cached token if available
        if symbol in self.symbol_tokens:
            return self.symbol_tokens[symbol]

        try:

            search = symbol.replace("-EQ", "")

            response = self.smart.searchScrip(
                "NSE",
                search
            )

            if not response["status"]:
                return None

            data = response["data"]

            if len(data) == 0:
                return None

            # Cache the token
            self.symbol_tokens[symbol] = data[0]

            return data[0]

        except Exception as e:

            print(e)

            return None
    
    # ==========================================
# FETCH HISTORICAL DATA
# ==========================================

    def fetch_historical(

        self,

        symbol,

        interval="FIVE_MINUTE",

        days=5

    ):

        self.ensure_login()

        info = self.search_symbol(symbol)

        if info is None:

            print("Cannot find symbol")

            return None

        token = info["symboltoken"]

        to_date = datetime.now()

        from_date = to_date - timedelta(days=days)

        params = {

            "exchange": "NSE",

            "symboltoken": token,

            "interval": interval,

            "fromdate": from_date.strftime(

                "%Y-%m-%d %H:%M"

            ),

            "todate": to_date.strftime(

                "%Y-%m-%d %H:%M"

            )

        }

        try:

            response = self.smart.getCandleData(

                params

            )

            if not response["status"]:

                print(response)

                return None

            candles = response["data"]

            df = pd.DataFrame(

                candles,

                columns=[

                    "Datetime",

                    "Open",

                    "High",

                    "Low",

                    "Close",

                    "Volume"

                ]

            )

            df = self.clean_dataframe(df)

            self.market_data[symbol] = df

            return df

        except Exception as e:

            print(e)

            return None
        
    # ==========================================
# CLEAN DATAFRAME
# ==========================================

    def clean_dataframe(

        self,

        df

    ):

        if df is None:

            return None

        df["Datetime"] = pd.to_datetime(

            df["Datetime"]

        )

        numeric = [

            "Open",

            "High",

            "Low",

            "Close",

            "Volume"

        ]

        for col in numeric:

            df[col] = pd.to_numeric(

                df[col],

                errors="coerce"

            )

        df.drop_duplicates(

            inplace=True

        )

        df.sort_values(

            "Datetime",

            inplace=True

        )

        df.ffill(inplace=True)

        df.bfill(inplace=True)

        df.reset_index(

            drop=True,

            inplace=True

        )

        return df
    
    def load_watchlist(self):

        for symbol in self.watchlist:

            print(

                "Loading",

                symbol

            )

            df = self.fetch_historical(

                symbol

            )

            if df is not None:

                self.market_data[

                    symbol

                ] = df

                print(

                    symbol,

                    len(df),

                    "candles"

                )

            else:

                print(

                    symbol,

                    "failed"

                )

    # ==========================================
# GET DATAFRAME
# ==========================================

    def get_dataframe(

        self,

        symbol

    ):

        if symbol not in self.market_data:

            return None

        return self.market_data[symbol]
    
