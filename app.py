from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from ons_carga.analytics import filter_period, summarize  # noqa: E402
from ons_carga.client import ONSDataError, load_year, list_available_years  # noqa: E402

st.set_page_config(page_title="Energia Aberta | ONS", page_icon="⚡", layout="wide")
st.title("Energia Aberta")
st.caption("Carga diária por subsistema · fonte: dados abertos do ONS · MWmed")

with st.sidebar:
    st.header("Filtros")
    try:
        years = list_available_years()
        if not years:
            st.error("O catálogo do ONS não retornou anos com arquivo CSV.")
            st.stop()
        selected_year = st.selectbox("Ano", years, index=len(years) - 1)
        data = load_year(selected_year)
    except ONSDataError as exc:
        st.error(f"Não foi possível carregar os dados do ONS: {exc}")
        st.markdown("[Abrir o catálogo oficial](https://dados.ons.org.br/dataset/carga-energia)")
        st.stop()

    systems = sorted(data["subsistema"].dropna().astype(str).unique().tolist())
    chosen_systems = st.multiselect("Subsistemas", systems, default=systems)
    min_date = data["data"].min().date()
    max_date = data["data"].max().date()
    start_date, end_date = st.date_input(
        "Período", value=(min_date, max_date), min_value=min_date, max_value=max_date
    )

filtered = filter_period(data, chosen_systems, start_date, end_date)
if filtered.empty:
    st.info("Não há registros para os filtros selecionados.")
    st.stop()

stats = summarize(filtered)
col1, col2, col3, col4 = st.columns(4)
col1.metric("Carga média", f"{stats['media']:,.0f} MWmed")
col2.metric("Maior carga", f"{stats['maximo']:,.0f} MWmed")
col3.metric("Menor carga", f"{stats['minimo']:,.0f} MWmed")
col4.metric("Dia do pico", stats["data_pico"].strftime("%d/%m/%Y"))

st.subheader("Evolução da carga diária")
fig = px.line(
    filtered.sort_values("data"), x="data", y="carga_mwmed", color="subsistema",
    labels={"data": "Data", "carga_mwmed": "Carga (MWmed)", "subsistema": "Subsistema"},
    template="plotly_white",
)
fig.update_layout(legend_title_text="Subsistema", hovermode="x unified")
st.plotly_chart(fig, use_container_width=True)

with st.expander("Ver dados filtrados", expanded=False):
    view = filtered.rename(columns={"data": "Data", "subsistema": "Subsistema", "carga_mwmed": "Carga (MWmed)"})
    st.dataframe(view, use_container_width=True, hide_index=True)

csv = filtered.to_csv(index=False, date_format="%Y-%m-%d").encode("utf-8-sig")
st.download_button("Baixar CSV filtrado", data=csv, file_name=f"ons-carga-{selected_year}.csv", mime="text/csv")
st.caption("Dados sujeitos a revisão pelo ONS. Consulte a fonte oficial antes de reutilizar.")
