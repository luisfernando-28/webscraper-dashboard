import os
import pandas as pd
import streamlit as st

DATA_FILE = os.path.join("data", "books.csv")

RATING_MAP = {
    "Zero": 0,
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


@st.cache_data
def load_data():
    if not os.path.exists(DATA_FILE):
        st.error("Arquivo data/books.csv não encontrado. Rode primeiro: python scraper.py")
        return None

    df = pd.read_csv(DATA_FILE)

    # Converte rating textual para número
    df["rating"] = df["rating_text"].map(RATING_MAP).fillna(0).astype(int)

    # Preenche valores ausentes de preço com 0 só pra não quebrar gráfico
    df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0)

    return df


def main():
    st.set_page_config(
        page_title="Books Dashboard",
        layout="wide",
    )

    st.title("📚 Books Web Scraper Dashboard")
    st.write("Dados coletados de *books.toscrape.com* para estudo de Web Scraping + Dashboard.")

    df = load_data()
    if df is None:
        return

    # --- SIDEBAR – FILTROS ---
    st.sidebar.header("Filtros")

    min_price = float(df["price"].min())
    max_price = float(df["price"].max())

    price_range = st.sidebar.slider(
        "Faixa de preço (£)",
        min_value=min_price,
        max_value=max_price,
        value=(min_price, max_price),
        step=1.0,
    )

    selected_ratings = st.sidebar.multiselect(
        "Filtro por rating (estrelas)",
        options=sorted(df["rating"].unique()),
        default=sorted(df["rating"].unique()),
    )

    search_text = st.sidebar.text_input("Buscar por título (contém):", "")

    # --- APLICA FILTROS ---
    filtered_df = df[
        (df["price"] >= price_range[0])
        & (df["price"] <= price_range[1])
        & (df["rating"].isin(selected_ratings))
    ]

    if search_text:
        filtered_df = filtered_df[filtered_df["title"].str.contains(search_text, case=False)]

    st.subheader("📋 Tabela de livros filtrados")
    st.write(f"Total de livros: **{len(filtered_df)}**")

    st.dataframe(filtered_df[["title", "price", "rating", "availability"]])

    # --- GRÁFICOS ---
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 Quantidade de livros por rating")
        rating_counts = filtered_df["rating"].value_counts().sort_index()
        st.bar_chart(rating_counts)

    with col2:
        st.subheader("💸 Distribuição de preços")
        st.bar_chart(filtered_df["price"])

    # --- ESTATÍSTICAS RÁPIDAS ---
    st.subheader("📈 Estatísticas gerais")
    col3, col4, col5 = st.columns(3)

    with col3:
        st.metric(
            "Preço médio (£)",
            f"{filtered_df['price'].mean():.2f}" if not filtered_df.empty else "-",
        )
    with col4:
        st.metric(
            "Maior preço (£)",
            f"{filtered_df['price'].max():.2f}" if not filtered_df.empty else "-",
        )
    with col5:
        st.metric(
            "Menor preço (£)",
            f"{filtered_df['price'].min():.2f}" if not filtered_df.empty else "-",
        )

    st.markdown("---")
    st.caption("Feito em Python · Web Scraping (requests + BeautifulSoup) · Dashboard (Streamlit + Pandas)")


if __name__ == "__main__":
    main()