from __future__ import annotations

from datetime import date

import pandas as pd


def filter_period(data: pd.DataFrame, systems: list[str], start: date, end: date) -> pd.DataFrame:
    mask = data["subsistema"].isin(systems) & data["data"].dt.date.between(start, end)
    return data.loc[mask].copy()


def summarize(data: pd.DataFrame) -> dict:
    if data.empty:
        raise ValueError("Não é possível resumir um conjunto vazio.")
    peak_index = data["carga_mwmed"].idxmax()
    return {
        "media": float(data["carga_mwmed"].mean()),
        "maximo": float(data["carga_mwmed"].max()),
        "minimo": float(data["carga_mwmed"].min()),
        "data_pico": data.loc[peak_index, "data"],
    }
