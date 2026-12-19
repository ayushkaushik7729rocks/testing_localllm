fetcher.load_watchlist()

engine = FeatureEngine()

df = fetcher.get_dataframe("RELIANCE-EQ")

df = engine.generate_features(df)

print(df.tail())