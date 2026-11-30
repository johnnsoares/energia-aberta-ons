from __future__ import annotations

import re
from functools import lru_cache
from io import BytesIO

import pandas as pd
import requests

CATALOG_URL = "https://dados.ons.org.br/api/3/action/package_show?id=carga-energia"
TIMEOUT = 30


class ONSDataError(RuntimeError):
    """Erro ao consultar ou interpretar os dados públicos do ONS."""


def _get_catalog() -> dict:
    try:
        response = requests.get(CATALOG_URL, timeout=TIMEOUT)
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError) as exc:
        raise ONSDataError("Falha ao consultar o catálogo público do ONS.") from exc
    if not payload.get("success") or "result" not in payload:
        raise ONSDataError("Resposta inesperada do catálogo do ONS.")
    return payload["result"]


def _csv_resources() -> dict[int, str]:
    resources: dict[int, str] = {}
    for resource in _get_catalog().get("resources", []):
        name = str(resource.get("name", ""))
        url = str(resource.get("url", ""))
        match = re.search(r"(\d{4})", name)
        if match and url.lower().endswith(".csv"):
            resources[int(match.group(1))] = url
    return resources


@lru_cache(maxsize=1)
def list_available_years() -> list[int]:
    """Lista os anos para os quais o catálogo publica CSV."""
    return sorted(_csv_resources())


def normalize_columns(raw: pd.DataFrame) -> pd.DataFrame:
    """Converte variações de nomes de coluna do ONS em um esquema estável."""
    frame = raw.copy()
    frame.columns = [str(col).strip().lower().replace(" ", "_") for col in frame.columns]

    def find_column(aliases: tuple[str, ...], predicate) -> str | None:
        for col in frame.columns:
            normalized = re.sub(r"[^a-z0-9]", "", col)
            if normalized in aliases or predicate(normalized):
                return col
        return None

    date_col = find_column(("dininstante", "data", "date"), lambda c: "data" in c or "instante" in c)
    system_col = find_column(("nomsubsistema", "subsistema", "system"), lambda c: "subsistema" in c)
    value_col = find_column(
        ("valcargaenergiamwmed", "carga_mwmed", "mwmed", "valor"),
        lambda c: ("carga" in c or "valor" in c) and ("mw" in c or "med" in c),
    )
    if not date_col or not system_col or not value_col:
        raise ONSDataError(
            "Não reconheci as colunas de data, subsistema e carga no CSV. "
            f"Colunas recebidas: {', '.join(frame.columns)}"
        )

    result = pd.DataFrame({
        "data": pd.to_datetime(frame[date_col], errors="coerce", dayfirst=False),
        "subsistema": frame[system_col].astype("string").str.strip(),
        "carga_mwmed": pd.to_numeric(frame[value_col].astype(str).str.replace(",", ".", regex=False), errors="coerce"),
    })
    result = result.dropna(subset=["data", "subsistema", "carga_mwmed"])
    if result.empty:
        raise ONSDataError("O CSV foi lido, mas não contém registros válidos.")
    return result.sort_values(["data", "subsistema"]).reset_index(drop=True)


@lru_cache(maxsize=5)
def load_year(year: int) -> pd.DataFrame:
    """Baixa e normaliza os dados de um ano, mantendo cache em memória."""
    url = _csv_resources().get(int(year))
    if not url:
        raise ONSDataError(f"O catálogo não disponibilizou CSV para {year}.")
    try:
        response = requests.get(url, timeout=TIMEOUT)
        response.raise_for_status()
        # O catálogo informa UTF-8 e arquivos delimitados; pandas detecta o separador.
        raw = pd.read_csv(BytesIO(response.content), sep=None, engine="python", encoding="utf-8-sig")
    except (requests.RequestException, UnicodeError, pd.errors.ParserError) as exc:
        raise ONSDataError(f"Falha ao baixar ou ler o CSV de {year}.") from exc
    return normalize_columns(raw)
