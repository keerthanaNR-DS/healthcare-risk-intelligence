import pandas as pd

df = pd.read_csv("heart.csv")
print(df.head())
print(df.shape)
print(df.isnull().sum())