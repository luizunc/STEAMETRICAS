import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import warnings

# Configurações globais para evitar warnings de fontes (glyphs) e garantir fallback
warnings.filterwarnings("ignore", category=UserWarning, module="matplotlib")
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Segoe UI', 'Arial', 'Tahoma', 'DejaVu Sans', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False
from modulos.carregamento_dados import consolidar_dados
from modulos.tratamento_dados import remover_duplicados, tratar_valores_nulos, corrigir_tipos_dados, padronizar_colunas
from modulos.engenharia_atributos import executar_pipeline_engenharia
from modulos.analise_exploratoria import (
    resumo_estatistico, top_jogos_avaliados, top_jogos_indice_sucesso, top_jogos_mais_avaliados,
    top_jogos_mais_caros, top_jogos_metacritic, top_generos, top_publicadoras, top_desenvolvedores,
    top_plataformas, top_idiomas, distribuicao_faixa_preco, distribuicao_popularidade, jogos_por_ano,
    resumo_appids, top_jogos_avaliacoes_positivas, top_jogos_avaliacoes_negativas, distribuicao_gratuitos,
    top_jogos_ccu, top_jogos_donos, top_categorias, distribuicao_qtd_generos, distribuicao_qtd_categorias,
    distribuicao_suporte_controle, lancamentos_por_mes, distribuicao_idade
)
from modulos.utilitarios import formatar_moeda, formatar_dataframe_para_exibicao

def configurar_aplicacao():
    st.set_page_config(
        page_title="PainelSteam",
        page_icon="",
        layout="wide",
        initial_sidebar_state="expanded"
    )

@st.cache_data
def carregar_e_processar_dados():
    df_bruto = consolidar_dados(forcar_atualizacao=False)
    if df_bruto.empty:
        return pd.DataFrame()

    df_tratado = padronizar_colunas(df_bruto)
    df_tratado = remover_duplicados(df_tratado)
    df_tratado = tratar_valores_nulos(df_tratado)
    df_tratado = corrigir_tipos_dados(df_tratado)
    df_final = executar_pipeline_engenharia(df_tratado)

    # Converte os tipos de dados usando as boas práticas do pandas e pyarrow
    # para garantir que os dataframes não quebrem o Streamlit na renderização
    df_final = df_final.convert_dtypes(dtype_backend='pyarrow')

    return df_final

def exibir_menu_lateral():
    st.sidebar.title("PainelSteam")
    st.sidebar.markdown("---")
    menu = st.sidebar.radio(
        "Navegação",
        [
            "Página Inicial",
            "Dados",
            "Análise Exploratória",
            "Gráficos",
            "Comparativo",
        ]
    )
    return menu

def calcular_kpis(df: pd.DataFrame):
    qtd_pubs = df['publicadora'].nunique() if 'publicadora' in df.columns else 0
    qtd_gens = len(df.explode('generos')['generos'].dropna().unique()) if 'generos' in df.columns else 0
    preco_medio = df['preco'].mean() if 'preco' in df.columns else 0
    aval_media = df['percentual_avaliacoes_positivas'].mean() if 'percentual_avaliacoes_positivas' in df.columns else 0
    qtd_gratuitos = len(df[df['preco'] == 0]) if 'preco' in df.columns else 0
    qtd_pagos = len(df[df['preco'] > 0]) if 'preco' in df.columns else 0
    return qtd_pubs, qtd_gens, preco_medio, aval_media, qtd_gratuitos, qtd_pagos

def exibir_metricas_iniciais(df: pd.DataFrame):
    qtd_pubs, qtd_gens, preco_medio, aval_media, qtd_gratuitos, qtd_pagos = calcular_kpis(df)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total de Jogos", f"{len(df):,}")
    with col2:
        st.metric("Total de Publishers", f"{qtd_pubs:,}")
    with col3:
        st.metric("Total de Gêneros", f"{qtd_gens}")
    with col4:
        st.metric("Preço Médio", formatar_moeda(preco_medio))

    col5, col6, col7, col8 = st.columns(4)
    with col5:
        st.metric("Avaliação Média", f"{aval_media:.1f}%")
    with col6:
        st.metric("Jogos Gratuitos", f"{qtd_gratuitos:,}")
    with col7:
        st.metric("Jogos Pagos", f"{qtd_pagos:,}")

def pagina_inicial(df: pd.DataFrame):
    st.title("PainelSteam")
    st.markdown("Bem-vindo à plataforma de Business Intelligence para análise do mercado de jogos.")

    if df.empty:
        st.warning("Nenhum dado carregado. Por favor, verifique a conexão com a API.")
        return

    exibir_metricas_iniciais(df)

    st.markdown("---")
    st.subheader("Apresentação do Projeto")
    st.write("Esta aplicação consome dados da API da Steam, realiza tratamento de dados em lote, aplica engenharia de atributos e fornece uma suíte de ferramentas visuais e preditivas para analisar tendências e padrões de sucesso na indústria de games.")

def renderizar_filtros(df: pd.DataFrame):
    st.markdown("### Filtros de Pesquisa")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        pesquisa_nome = st.text_input("Buscar por Nome:", help="Digite o nome total ou parcial do jogo.")
    with col2:
        opcoes_generos = ['Todos']
        if 'generos' in df.columns:
            opcoes_generos.extend(sorted(df.explode('generos')['generos'].dropna().unique()))
        filtro_genero = st.selectbox("Gênero:", opcoes_generos)
    with col3:
        opcoes_faixa = ['Todas']
        if 'faixa_preco' in df.columns:
            opcoes_faixa.extend(df['faixa_preco'].unique())
        filtro_preco = st.selectbox("Faixa de Preço:", opcoes_faixa)
    with col4:
        aval_minima = st.slider("Aprovação Mínima (%):", 0, 100, 0)

    st.markdown("---")
    return pesquisa_nome, filtro_genero, filtro_preco, aval_minima

def aplicar_filtros(df: pd.DataFrame, pesquisa_nome, filtro_genero, filtro_preco, aval_minima) -> pd.DataFrame:
    df_filtrado = df.copy()
    if pesquisa_nome:
        df_filtrado = df_filtrado[df_filtrado['nome'].str.contains(pesquisa_nome, case=False, na=False, regex=False)]
    if filtro_genero != 'Todos':
        df_filtrado = df_filtrado[df_filtrado['generos'].apply(lambda x: filtro_genero in x if isinstance(x, list) else False)]
    if filtro_preco != 'Todas':
        df_filtrado = df_filtrado[df_filtrado['faixa_preco'] == filtro_preco]
    if 'percentual_avaliacoes_positivas' in df_filtrado.columns:
        df_filtrado = df_filtrado[df_filtrado['percentual_avaliacoes_positivas'] >= aval_minima]
    return df_filtrado

def pagina_dados(df: pd.DataFrame):
    st.title("Dados Tratados")
    pesquisa_nome, filtro_genero, filtro_preco, aval_minima = renderizar_filtros(df)
    df_filtrado = aplicar_filtros(df, pesquisa_nome, filtro_genero, filtro_preco, aval_minima)

    if pesquisa_nome and not df_filtrado.empty:
        sugestoes = df_filtrado['nome'].dropna().head(5).tolist()
        st.caption(f"Encontrados {len(df_filtrado):,} jogos. Ex: {', '.join(sugestoes)}{'...' if len(df_filtrado) > 5 else ''}")
    elif pesquisa_nome and df_filtrado.empty:
        st.warning(f'Nenhum jogo encontrado para "{pesquisa_nome}". Verifique a ortografia.')

    st.write(f"Mostrando {len(df_filtrado):,} registros:")
    st.dataframe(formatar_dataframe_para_exibicao(df_filtrado))

def pagina_analises(df: pd.DataFrame):
    st.title("Análise Exploratória")
    st.write("Explore os dados em formato de tabelas detalhadas e rankings do mercado de jogos.")
    
    opcoes_tabelas = [
        "Resumo Estatístico",
        "Top 10: Mais Bem Avaliados",
        "Top 10: Maior Índice de Sucesso",
        "Top 10: Mais Avaliações",
        "Top 10: Maior Nota Metacritic",
        "Top 10: Mais Caros",
        "Top 10: Gêneros Mais Frequentes",
        "Top 10: Desenvolvedores",
        "Top 10: Publishers",
        "Plataformas Suportadas",
        "Top 15: Idiomas",
        "Distribuição: Faixa de Preço",
        "Distribuição: Popularidade",
        "Lançamentos por Ano",
        "Volume de Jogos (AppID)",
        "Top 10: Avaliações Positivas (Absoluto)",
        "Top 10: Avaliações Negativas (Absoluto)",
        "Distribuição: Jogos Gratuitos vs Pagos",
        "Top 10: Maior CCU (Jogadores Simultâneos)",
        "Top 10: Estimativa de Donos",
        "Top 10: Categorias de Jogo",
        "Distribuição: Qtd. Gêneros por Jogo",
        "Distribuição: Qtd. Categorias por Jogo",
        "Proporção de Suporte a Controle",
        "Lançamentos por Mês do Ano",
        "Distribuição: Idade dos Jogos (Anos)"
    ]
    
    tabela_selecionada = st.selectbox("Selecione a análise que deseja visualizar:", opcoes_tabelas)
    st.markdown("---")
    
    if tabela_selecionada == "Resumo Estatístico":
        st.subheader("Resumo Estatístico (Métricas Numéricas)")
        st.dataframe(resumo_estatistico(df), width="stretch")
        
    elif tabela_selecionada == "Top 10: Mais Bem Avaliados":
        st.subheader("Top 10 Jogos: Maior % de Avaliações Positivas")
        top_jogos = top_jogos_avaliados(df, 10)
        st.dataframe(formatar_dataframe_para_exibicao(top_jogos[['nome', 'percentual_avaliacoes_positivas', 'total_avaliacoes', 'preco', 'gratuito']]), width="stretch")
        
    elif tabela_selecionada == "Top 10: Maior Índice de Sucesso":
        st.subheader("Top 10 Jogos: Índice de Sucesso Geral")
        top_jogos = top_jogos_indice_sucesso(df, 10)
        colunas = ['nome', 'indice_sucesso', 'percentual_avaliacoes_positivas', 'popularidade']
        cols_existentes = [c for c in colunas if c in top_jogos.columns]
        st.dataframe(formatar_dataframe_para_exibicao(top_jogos[cols_existentes]), width="stretch")

    elif tabela_selecionada == "Top 10: Mais Avaliações":
        st.subheader("Top 10 Jogos: Volume Total de Avaliações")
        top_jogos = top_jogos_mais_avaliados(df, 10)
        st.dataframe(formatar_dataframe_para_exibicao(top_jogos[['nome', 'total_avaliacoes', 'avaliacoes_positivas', 'avaliacoes_negativas']]), width="stretch")
        
    elif tabela_selecionada == "Top 10: Maior Nota Metacritic":
        st.subheader("Top 10 Jogos: Avaliação da Crítica Especializada (Metacritic)")
        top_jogos = top_jogos_metacritic(df, 10)
        st.dataframe(formatar_dataframe_para_exibicao(top_jogos[['nome', 'metacritic', 'desenvolvedor', 'ano_lancamento']]), width="stretch")

    elif tabela_selecionada == "Top 10: Mais Caros":
        st.subheader("Top 10 Jogos: Maior Preço na Loja")
        top_jogos = top_jogos_mais_caros(df, 10)
        st.dataframe(formatar_dataframe_para_exibicao(top_jogos[['nome', 'preco', 'ano_lancamento', 'generos']]), width="stretch")

    elif tabela_selecionada == "Top 10: Gêneros Mais Frequentes":
        st.subheader("Gêneros com Maior Número de Jogos")
        dados = top_generos(df, 10)
        st.dataframe(dados, column_config={"count": "Quantidade de Jogos"}, width="stretch")

    elif tabela_selecionada == "Top 10: Desenvolvedores":
        st.subheader("Desenvolvedores que Mais Publicaram Jogos")
        dados = top_desenvolvedores(df, 10)
        st.dataframe(dados, column_config={"count": "Quantidade de Jogos"}, width="stretch")

    elif tabela_selecionada == "Top 10: Publishers":
        st.subheader("Publishers (Publicadoras) com Mais Jogos")
        dados = top_publicadoras(df, 10)
        st.dataframe(dados, column_config={"count": "Quantidade de Jogos"}, width="stretch")
        
    elif tabela_selecionada == "Plataformas Suportadas":
        st.subheader("Disponibilidade por Sistema Operacional")
        dados = top_plataformas(df)
        st.dataframe(dados, column_config={"count": "Quantidade de Jogos"}, width="stretch")

    elif tabela_selecionada == "Top 15: Idiomas":
        st.subheader("Idiomas Mais Suportados pelos Jogos")
        dados = top_idiomas(df, 15)
        st.dataframe(dados, column_config={"count": "Quantidade de Jogos"}, width="stretch")
        
    elif tabela_selecionada == "Distribuição: Faixa de Preço":
        st.subheader("Concentração de Jogos por Faixa de Preço")
        dados = distribuicao_faixa_preco(df)
        st.dataframe(dados, column_config={"count": "Quantidade de Jogos"}, width="stretch")

    elif tabela_selecionada == "Distribuição: Popularidade":
        st.subheader("Divisão dos Jogos por Nível de Popularidade")
        dados = distribuicao_popularidade(df)
        st.dataframe(dados, column_config={"count": "Quantidade de Jogos"}, width="stretch")

    elif tabela_selecionada == "Lançamentos por Ano":
        st.subheader("Histórico de Lançamentos na Loja")
        dados = jogos_por_ano(df)
        st.dataframe(dados, column_config={"count": "Quantidade de Jogos"}, width="stretch")

    elif tabela_selecionada == "Volume de Jogos (AppID)":
        st.subheader("Base de Jogos por ID (Amostra)")
        st.dataframe(resumo_appids(df), width="stretch")

    elif tabela_selecionada == "Top 10: Avaliações Positivas (Absoluto)":
        st.subheader("Jogos com Mais Avaliações Positivas")
        dados = top_jogos_avaliacoes_positivas(df, 10)
        st.dataframe(formatar_dataframe_para_exibicao(dados[['nome', 'avaliacoes_positivas', 'avaliacoes_negativas']]), width="stretch")

    elif tabela_selecionada == "Top 10: Avaliações Negativas (Absoluto)":
        st.subheader("Jogos com Mais Avaliações Negativas")
        dados = top_jogos_avaliacoes_negativas(df, 10)
        st.dataframe(formatar_dataframe_para_exibicao(dados[['nome', 'avaliacoes_negativas', 'avaliacoes_positivas']]), width="stretch")

    elif tabela_selecionada == "Distribuição: Jogos Gratuitos vs Pagos":
        st.subheader("Quantidade de Jogos Gratuitos vs Pagos")
        dados = distribuicao_gratuitos(df)
        st.dataframe(dados, column_config={"count": "Quantidade"}, width="stretch")

    elif tabela_selecionada == "Top 10: Maior CCU (Jogadores Simultâneos)":
        st.subheader("Maior Pico de Jogadores Simultâneos")
        dados = top_jogos_ccu(df, 10)
        cols_ccu = ['nome', 'ccu', 'popularidade'] if 'popularidade' in df.columns else ['nome', 'ccu']
        st.dataframe(formatar_dataframe_para_exibicao(dados[cols_ccu]), width="stretch")

    elif tabela_selecionada == "Top 10: Estimativa de Donos":
        st.subheader("Estimativa de Donos")
        dados = top_jogos_donos(df, 10)
        st.dataframe(dados, column_config={"count": "Quantidade de Jogos na Faixa"}, width="stretch")

    elif tabela_selecionada == "Top 10: Categorias de Jogo":
        st.subheader("Categorias Mais Frequentes")
        dados = top_categorias(df, 10)
        st.dataframe(dados, column_config={"count": "Quantidade"}, width="stretch")

    elif tabela_selecionada == "Distribuição: Qtd. Gêneros por Jogo":
        st.subheader("Frequência da Quantidade de Gêneros Atribuídos por Jogo")
        dados = distribuicao_qtd_generos(df).value_counts().sort_index()
        st.dataframe(dados, column_config={"count": "Jogos"}, width="stretch")

    elif tabela_selecionada == "Distribuição: Qtd. Categorias por Jogo":
        st.subheader("Frequência da Quantidade de Categorias Atribuídas por Jogo")
        dados = distribuicao_qtd_categorias(df).value_counts().sort_index()
        st.dataframe(dados, column_config={"count": "Jogos"}, width="stretch")

    elif tabela_selecionada == "Proporção de Suporte a Controle":
        st.subheader("Jogos com Suporte a Controle")
        dados = distribuicao_suporte_controle(df)
        st.dataframe(dados, column_config={"count": "Jogos"}, width="stretch")

    elif tabela_selecionada == "Lançamentos por Mês do Ano":
        st.subheader("Sazonalidade de Lançamentos")
        dados = lancamentos_por_mes(df)
        st.dataframe(dados, column_config={"count": "Lançamentos"}, width="stretch")

    elif tabela_selecionada == "Distribuição: Idade dos Jogos (Anos)":
        st.subheader("Frequência de Idades na Base")
        dados = distribuicao_idade(df).value_counts().sort_index()
        st.dataframe(dados, column_config={"count": "Jogos"}, width="stretch")

def pagina_graficos(df: pd.DataFrame):
    st.title("Painel de Mercado Steam (Gráficos)")
    st.write("Selecione a mesma categoria que você estava analisando em Análise Exploratória para ver seu respectivo gráfico.")

    st.markdown("---")
    
    opcoes_tabelas = [
        "Top 10: Mais Bem Avaliados",
        "Top 10: Maior Índice de Sucesso",
        "Top 10: Mais Avaliações",
        "Top 10: Maior Nota Metacritic",
        "Top 10: Mais Caros",
        "Top 10: Gêneros Mais Frequentes",
        "Top 10: Desenvolvedores",
        "Top 10: Publishers",
        "Plataformas Suportadas",
        "Top 15: Idiomas",
        "Distribuição: Faixa de Preço",
        "Distribuição: Popularidade",
        "Lançamentos por Ano",
        "Volume de Jogos (AppID)",
        "Top 10: Avaliações Positivas (Absoluto)",
        "Top 10: Avaliações Negativas (Absoluto)",
        "Distribuição: Jogos Gratuitos vs Pagos",
        "Top 10: Maior CCU (Jogadores Simultâneos)",
        "Top 10: Estimativa de Donos",
        "Top 10: Categorias de Jogo",
        "Distribuição: Qtd. Gêneros por Jogo",
        "Distribuição: Qtd. Categorias por Jogo",
        "Proporção de Suporte a Controle",
        "Lançamentos por Mês do Ano",
        "Distribuição: Idade dos Jogos (Anos)"
    ]
    
    grafico_selecionado = st.selectbox("Escolha a métrica para visualizar o gráfico:", opcoes_tabelas)
    st.markdown("---")
    
    # Configurações globais para apresentação (fontes mais nítidas)
    plt.rcParams.update({'font.size': 10, 'axes.titlesize': 12})

    # Centraliza o gráfico e reduz a largura para ficar no tamanho ideal
    _, col_grafico, _ = st.columns([1, 2, 1])

    with col_grafico:
        if grafico_selecionado == "Top 10: Mais Bem Avaliados":
            st.subheader("Gráfico: Maior % de Avaliações Positivas")
            top_jogos = top_jogos_avaliados(df, 10).set_index('nome')['percentual_avaliacoes_positivas']
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.barh(top_jogos.index[::-1], top_jogos.values[::-1], color='mediumseagreen')
            ax.set_xlabel('% Avaliações Positivas')
            st.pyplot(fig, width="stretch")
        
        elif grafico_selecionado == "Top 10: Maior Índice de Sucesso":
            st.subheader("Gráfico: Índice de Sucesso Geral")
            top_jogos = top_jogos_indice_sucesso(df, 10)
            if 'indice_sucesso' in top_jogos.columns:
                top = top_jogos.set_index('nome')['indice_sucesso']
                fig, ax = plt.subplots(figsize=(7, 4))
                ax.bar(top.index, top.values, color='steelblue')
                plt.xticks(rotation=45, ha='right')
                st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Top 10: Mais Avaliações":
            st.subheader("Gráfico: Volume Total de Avaliações")
            top = top_jogos_mais_avaliados(df, 10).set_index('nome')['total_avaliacoes']
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.barh(top.index[::-1], top.values[::-1], color='orange')
            ax.set_xlabel('Total de Avaliações')
            st.pyplot(fig, width="stretch")
        
        elif grafico_selecionado == "Top 10: Maior Nota Metacritic":
            st.subheader("Gráfico: Avaliação Metacritic")
            top = top_jogos_metacritic(df, 10).set_index('nome')['metacritic']
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.bar(top.index, top.values, color='purple')
            plt.xticks(rotation=45, ha='right')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Top 10: Mais Caros":
            st.subheader("Gráfico: Maior Preço na Loja")
            top = top_jogos_mais_caros(df, 10).set_index('nome')['preco']
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.bar(top.index, top.values, color='gold')
            plt.xticks(rotation=45, ha='right')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Top 10: Gêneros Mais Frequentes":
            st.subheader("Gráfico: Gêneros com Maior Número de Jogos")
            top = top_generos(df, 10)
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.barh(top.index[::-1], top.values[::-1], color='crimson')
            ax.set_xlabel('Quantidade')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Top 10: Desenvolvedores":
            st.subheader("Gráfico: Desenvolvedores")
            top = top_desenvolvedores(df, 10)
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.barh(top.index[::-1], top.values[::-1], color='darkcyan')
            ax.set_xlabel('Quantidade')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Top 10: Publishers":
            st.subheader("Gráfico: Publishers")
            top = top_publicadoras(df, 10)
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.barh(top.index[::-1], top.values[::-1], color='saddlebrown')
            ax.set_xlabel('Quantidade')
            st.pyplot(fig, width="stretch")
        
        elif grafico_selecionado == "Plataformas Suportadas":
            st.subheader("Gráfico: Disponibilidade por Sistema")
            dados = top_plataformas(df)
            fig, ax = plt.subplots(figsize=(7, 3))
            perc = (dados / dados.sum() * 100).sort_values()
            bars = ax.barh(perc.index, perc.values, color='orchid')
            for bar in bars:
                ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2, f'{bar.get_width():.1f}%', va='center')
            ax.set_xlabel('Percentual (%)')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Top 15: Idiomas":
            st.subheader("Gráfico: Idiomas")
            top = top_idiomas(df, 15)
            fig, ax = plt.subplots(figsize=(7, 5))
            ax.barh(top.index[::-1], top.values[::-1], color='gray')
            ax.set_xlabel('Quantidade')
            st.pyplot(fig, width="stretch")
        
        elif grafico_selecionado == "Distribuição: Faixa de Preço":
            st.subheader("Gráfico: Distribuição de Preços")
            fig, ax = plt.subplots(figsize=(7, 4))
            if 'preco' in df.columns:
                precos_validos = df[(df['preco'] > 0) & (df['preco'] <= 250)]['preco']
                ax.hist(precos_validos.dropna(), bins=30, color='coral', edgecolor='black')
                ax.set_xlabel('Preço (R$)')
                ax.set_ylabel('Frequência de Jogos')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Distribuição: Popularidade":
            st.subheader("Gráfico: Nível de Popularidade")
            dados = distribuicao_popularidade(df)
            fig, ax = plt.subplots(figsize=(7, 3))
            perc = (dados / dados.sum() * 100).sort_values()
            bars = ax.barh(perc.index, perc.values, color='cornflowerblue')
            for bar in bars:
                ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2, f'{bar.get_width():.1f}%', va='center')
            ax.set_xlabel('Percentual (%)')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Lançamentos por Ano":
            st.subheader("Gráfico: Lançamentos na Loja")
            dados = jogos_por_ano(df)
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.plot(dados.index, dados.values, marker='o', linestyle='-', color='teal', linewidth=2)
            ax.set_ylabel('Lançamentos')
            ax.set_xlabel('Ano')
            ax.grid(True, linestyle='--', alpha=0.5)
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Volume de Jogos (AppID)":
            st.subheader("Gráfico: Distribuição de AppIDs")
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.hist(df['appid'].dropna(), bins=40, color='mediumpurple', edgecolor='black')
            ax.set_xlabel('AppID')
            ax.set_ylabel('Volume de Jogos Cadastrados')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Top 10: Avaliações Positivas (Absoluto)":
            st.subheader("Gráfico: Mais Avaliações Positivas")
            top = top_jogos_avaliacoes_positivas(df, 10).set_index('nome')['avaliacoes_positivas']
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.barh(top.index[::-1], top.values[::-1], color='forestgreen')
            ax.set_xlabel('Qtd Avaliações Positivas')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Top 10: Avaliações Negativas (Absoluto)":
            st.subheader("Gráfico: Mais Avaliações Negativas")
            top = top_jogos_avaliacoes_negativas(df, 10).set_index('nome')['avaliacoes_negativas']
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.barh(top.index[::-1], top.values[::-1], color='firebrick')
            ax.set_xlabel('Qtd Avaliações Negativas')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Distribuição: Jogos Gratuitos vs Pagos":
            st.subheader("Gráfico: Gratuitos vs Pagos")
            dados = distribuicao_gratuitos(df)
            fig, ax = plt.subplots(figsize=(7, 3))
            perc = (dados / dados.sum() * 100).sort_values()
            bars = ax.barh(perc.index, perc.values, color='lightskyblue')
            for bar in bars:
                ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2, f'{bar.get_width():.1f}%', va='center')
            ax.set_xlabel('Percentual (%)')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Top 10: Maior CCU (Jogadores Simultâneos)":
            st.subheader("Gráfico: Maior CCU")
            top = top_jogos_ccu(df, 10).set_index('nome')['ccu']
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.bar(top.index, top.values, color='darkorange')
            plt.xticks(rotation=45, ha='right')
            ax.set_ylabel('Pico Simultâneo')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Top 10: Estimativa de Donos":
            st.subheader("Gráfico: Faixas de Donos Estimados")
            top = top_jogos_donos(df, 10)
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.barh(top.index[::-1], top.values[::-1], color='slategray')
            ax.set_xlabel('Quantidade de Jogos')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Top 10: Categorias de Jogo":
            st.subheader("Gráfico: Categorias Mais Frequentes")
            top = top_categorias(df, 10)
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.barh(top.index[::-1], top.values[::-1], color='royalblue')
            ax.set_xlabel('Frequência')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Distribuição: Qtd. Gêneros por Jogo":
            st.subheader("Gráfico: Quantidade de Gêneros Atribuídos")
            dados = distribuicao_qtd_generos(df)
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.hist(dados.dropna(), bins=range(0, int(dados.max())+2), align='left', color='gold', edgecolor='black')
            ax.set_xlabel('Quantidade de Gêneros no Jogo')
            ax.set_ylabel('Volume de Jogos')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Distribuição: Qtd. Categorias por Jogo":
            st.subheader("Gráfico: Quantidade de Categorias Atribuídas")
            dados = distribuicao_qtd_categorias(df)
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.hist(dados.dropna(), bins=range(0, int(dados.max())+2), align='left', color='lightgreen', edgecolor='black')
            ax.set_xlabel('Quantidade de Categorias no Jogo')
            ax.set_ylabel('Volume de Jogos')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Proporção de Suporte a Controle":
            st.subheader("Gráfico: Suporte a Controle")
            dados = distribuicao_suporte_controle(df)
            fig, ax = plt.subplots(figsize=(7, 3))
            perc = (dados / dados.sum() * 100).sort_values()
            bars = ax.barh(perc.index, perc.values, color='palevioletred')
            for bar in bars:
                ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2, f'{bar.get_width():.1f}%', va='center')
            ax.set_xlabel('Percentual (%)')
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Lançamentos por Mês do Ano":
            st.subheader("Gráfico: Sazonalidade")
            dados = lancamentos_por_mes(df)
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.plot(dados.index, dados.values, marker='o', linestyle='-', color='indigo', linewidth=2)
            plt.xticks(rotation=45, ha='right')
            ax.set_ylabel('Total de Lançamentos')
            ax.grid(True, linestyle='--', alpha=0.5)
            st.pyplot(fig, width="stretch")

        elif grafico_selecionado == "Distribuição: Idade dos Jogos (Anos)":
            st.subheader("Gráfico: Idade dos Jogos")
            dados = distribuicao_idade(df)
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.hist(dados.dropna(), bins=20, color='sandybrown', edgecolor='black')
            ax.set_xlabel('Idade (Anos)')
            ax.set_ylabel('Quantidade de Jogos')
            st.pyplot(fig, width="stretch")

from modulos.comparativo_bi import renderizar_pagina_comparativo

def pagina_comparativo(df: pd.DataFrame):
    renderizar_pagina_comparativo(df)

def main():
    configurar_aplicacao()
    menu_selecionado = exibir_menu_lateral()

    with st.spinner("Carregando e processando dados..."):
        df = carregar_e_processar_dados()

    if menu_selecionado == "Página Inicial":
        pagina_inicial(df)
    elif menu_selecionado == "Dados":
        pagina_dados(df)
    elif menu_selecionado == "Análise Exploratória":
        pagina_analises(df)
    elif menu_selecionado == "Gráficos":
        pagina_graficos(df)
    elif menu_selecionado == "Comparativo":
        pagina_comparativo(df)

if __name__ == "__main__":
    main()
