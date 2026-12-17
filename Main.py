import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Configuração inicial da página (Etapa 1)
st.set_page_config(
    page_title="Dashboard de Análise de Dados - Superstore",
    page_icon="📊",
    layout="wide"
)

# Título e apresentação (Etapa 1)
st.title("📊 Dashboard Interativo de Análise de Dados")
st.header("Análise Exploratória de Vendas e Indicadores")
st.markdown(
    """
    Esta aplicação web permite explorar arquivos **CSV** de forma interativa, sem necessidade de
    executar comandos Python. Utilize o **Painel de Controle** na barra lateral para selecionar
    variáveis, aplicar filtros e navegar entre as seções.
    """
)
st.divider()


# Função auxiliar para leitura segura de CSV (suporta UTF-8, Latin-1 e CP1252)
def carregar_csv(arquivo):
    for enc in ("utf-8", "latin1", "cp1252"):
        try:
            arquivo.seek(0)
            return pd.read_csv(arquivo, encoding=enc)
        except UnicodeDecodeError:
            continue
    raise ValueError("Não foi possível identificar a codificação do arquivo CSV.")


# Etapa 2 - Carregamento dos dados
arquivo = st.file_uploader(
    "Selecione um arquivo CSV (ex.: Superstore.csv)",
    type=["csv"]
)

if arquivo is None:
    st.info("👆 Faça o upload de um arquivo CSV para iniciar a análise.")
    with st.expander("ℹ️ Instruções de utilização"):
        st.markdown(
            """
            1. Envie um arquivo **.csv** no campo acima.
            2. Use a barra lateral (**Painel de Controle**) para filtrar os dados e escolher a análise.
            3. Navegue pelas abas **Dados**, **Estatísticas** e **Gráficos**.
            4. Exporte o resultado filtrado em formato CSV quando desejar.
            """
        )
    st.stop()

try:
    df = carregar_csv(arquivo)
except Exception as erro:
    st.error(f"Erro ao carregar o arquivo CSV: {erro}")
    st.stop()

# Informações básicas da base original
col_info1, col_info2 = st.columns(2)
col_info1.metric("Total de linhas (base original)", f"{df.shape[0]:,}".replace(",", "."))
col_info2.metric("Total de colunas", f"{df.shape[1]}")

# Identificação de colunas por tipo
colunas_categoricas = df.select_dtypes(
    include=["object", "category", "bool"]
).columns.tolist()
colunas_numericas_orig = df.select_dtypes(include="number").columns.tolist()

# Etapa 3 - Barra lateral e componentes interativos
st.sidebar.title("Painel de Controle")

opcao_navegacao = st.sidebar.radio(
    "Escolha uma seção para destacar:",
    ["Dados", "Estatísticas", "Gráficos"]
)

variavel_destaque = st.sidebar.selectbox(
    "Variável em destaque (geral)",
    df.columns.tolist()
)

# Etapa 4 - Aplicação de filtros com Pandas
st.sidebar.subheader("Filtros")
if colunas_categoricas:
    coluna_filtro = st.sidebar.selectbox(
        "Variável categórica para filtro",
        colunas_categoricas,
        index=colunas_categoricas.index("Region") if "Region" in colunas_categoricas else 0
    )
    categorias_disponiveis = sorted(df[coluna_filtro].dropna().astype(str).unique().tolist())
    selecionadas = st.sidebar.multiselect(
        f"Selecione as categorias de '{coluna_filtro}'",
        categorias_disponiveis,
        default=categorias_disponiveis
    )
    df_filtrado = df[df[coluna_filtro].astype(str).isin(selecionadas)].copy()
else:
    st.sidebar.info("A base não possui variáveis categóricas para filtro.")
    df_filtrado = df.copy()

mostrar_info_extra = st.sidebar.checkbox("Mostrar informações adicionais da base")

if st.sidebar.button("Confirmar seleção"):
    st.sidebar.success(
        f"Seleção confirmada! {len(df_filtrado)} registros ativos no filtro."
    )

# Expander com informações extras (Etapa 7)
if mostrar_info_extra:
    with st.expander("📋 Resumo técnico da base carregada", expanded=True):
        st.write(f"**Arquivo:** `{arquivo.name}`")
        st.write(f"**Variável em destaque:** `{variavel_destaque}`")
        st.write(f"**Valores ausentes na base original:** {int(df.isnull().sum().sum())}")
        st.write(f"**Seção selecionada no rádio:** {opcao_navegacao}")

# Verifica se o filtro retornou registros (Etapa 9)
if df_filtrado.empty:
    st.warning(
        "⚠️ Nenhum registro encontrado com os filtros atuais. "
        "Selecione ao menos uma categoria na barra lateral."
    )
    st.stop()

st.divider()

# Etapa 7 - Organização visual com abas
aba_dados, aba_stats, aba_graficos = st.tabs(
    ["📄 Dados", "📐 Estatísticas", "📈 Gráficos"]
)

# ---------------- ABA 1: DADOS ----------------
with aba_dados:
    st.subheader("Visualização e Filtragem dos Dados")
    st.write(
        f"Registros após filtragem: **{len(df_filtrado)}** de **{len(df)}** "
        f"({len(df_filtrado) / len(df) * 100:.1f}%)."
    )

    qtd_linhas = st.slider(
        "Quantidade de linhas exibidas na prévia",
        min_value=5,
        max_value=50,
        value=10
    )
    exibir_completa = st.checkbox("Exibir base filtrada completa")

    if exibir_completa:
        st.dataframe(df_filtrado, use_container_width=True)
    else:
        st.dataframe(df_filtrado.head(qtd_linhas), use_container_width=True)

    # Etapa 8 - Exportação dos dados filtrados
    st.divider()
    st.subheader("Exportar Dados Filtrados")
    csv_export = df_filtrado.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Baixar dados filtrados (CSV)",
        data=csv_export,
        file_name="dados_filtrados.csv",
        mime="text/csv"
    )

# ---------------- ABA 2: ESTATÍSTICAS ----------------
with aba_stats:
    st.subheader("Indicadores Estatísticos Descritivos")
    colunas_numericas = df_filtrado.select_dtypes(include="number").columns.tolist()

    if not colunas_numericas:
        st.warning("Não há variáveis numéricas disponíveis nos dados filtrados.")
    else:
        idx_padrao = colunas_numericas.index("Sales") if "Sales" in colunas_numericas else 0
        variavel_num = st.selectbox(
            "Selecione uma variável quantitativa",
            colunas_numericas,
            index=idx_padrao
        )
        dados_num = df_filtrado[variavel_num].dropna()

        if dados_num.empty:
            st.warning(f"A variável '{variavel_num}' não possui valores válidos.")
        else:
            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Média", f"{dados_num.mean():.2f}")
            c2.metric("Mediana", f"{dados_num.median():.2f}")
            c3.metric("Mínimo", f"{dados_num.min():.2f}")
            c4.metric("Máximo", f"{dados_num.max():.2f}")
            c5.metric("Desvio padrão", f"{dados_num.std():.2f}")

            st.subheader("Tabela de Estatísticas Descritivas")
            st.dataframe(
                df_filtrado[colunas_numericas].describe().round(2),
                use_container_width=True
            )

# ---------------- ABA 3: GRÁFICOS ----------------
with aba_graficos:
    st.subheader("Visualização Gráfica com Matplotlib")

    tipo_grafico = st.radio(
        "Selecione o tipo de gráfico",
        ["Histograma", "Boxplot", "Gráfico de barras"],
        horizontal=True
    )

    if tipo_grafico in ["Histograma", "Boxplot"]:
        colunas_numericas = df_filtrado.select_dtypes(include="number").columns.tolist()
        if not colunas_numericas:
            st.warning("Não há variáveis quantitativas disponíveis para este gráfico.")
        else:
            idx_num = colunas_numericas.index("Sales") if "Sales" in colunas_numericas else 0
            var_graf = st.selectbox(
                "Selecione a variável quantitativa",
                colunas_numericas,
                index=idx_num,
                key="var_graf_num"
            )
            serie = df_filtrado[var_graf].dropna()

            if len(serie) < 2:
                st.warning("Não há dados suficientes para construir este gráfico.")
            else:
                fig, ax = plt.subplots(figsize=(8, 4.5))
                if tipo_grafico == "Histograma":
                    bins = st.slider(
                        "Quantidade de intervalos (bins)",
                        min_value=5,
                        max_value=50,
                        value=15
                    )
                    ax.hist(serie, bins=bins, edgecolor="black", color="#4C72B0")
                    ax.set_title(f"Distribuição de {var_graf}")
                    ax.set_xlabel(var_graf)
                    ax.set_ylabel("Frequência")
                else:
                    ax.boxplot(
                        serie,
                        vert=True,
                        patch_artist=True,
                        boxprops=dict(facecolor="#55A868")
                    )
                    ax.set_title(f"Boxplot de {var_graf}")
                    ax.set_ylabel(var_graf)
                    ax.set_xticks([1])
                    ax.set_xticklabels([var_graf])

                st.pyplot(fig)
                plt.close(fig)

    else:
        colunas_cat_filtradas = df_filtrado.select_dtypes(
            include=["object", "category", "bool"]
        ).columns.tolist()
        if not colunas_cat_filtradas:
            st.warning("Não há variáveis categóricas disponíveis para o gráfico de barras.")
        else:
            idx_cat = (
                colunas_cat_filtradas.index("Category")
                if "Category" in colunas_cat_filtradas
                else 0
            )
            var_cat = st.selectbox(
                "Selecione a variável categórica",
                colunas_cat_filtradas,
                index=idx_cat,
                key="var_graf_cat"
            )
            contagem = df_filtrado[var_cat].dropna().astype(str).value_counts().head(15)

            if contagem.empty:
                st.warning("Não há dados suficientes para construir o gráfico de barras.")
            else:
                fig, ax = plt.subplots(figsize=(8, 4.5))
                ax.bar(contagem.index, contagem.values, color="#DD8452", edgecolor="black")
                ax.set_title(f"Contagem por {var_cat} (Top 15)")
                ax.set_xlabel(var_cat)
                ax.set_ylabel("Frequência")
                plt.xticks(rotation=35, ha="right")
                plt.tight_layout()
                st.pyplot(fig)
                plt.close(fig)
