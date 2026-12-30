"""Lê sales.csv, limpa e grava sales_limpo.csv (separador ; e vírgula decimal)."""
import pandas as pd

def limpar():
    df = pd.read_csv("sales.csv")
    df["data"] = pd.to_datetime(df["data"], format="%Y-%m-%d")
    df["status"] = df["status"].str.strip().str.lower()
    df = df.drop_duplicates()
    df["receita"] = (df["quantidade"] * df["preco_unitario"]).round(2)
    df.to_csv("sales_limpo.csv", sep=";", decimal=",", index=False)
    return df

if __name__ == "__main__":
    print(f"{len(limpar())} linhas gravadas em sales_limpo.csv")
