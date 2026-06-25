import streamlit as st
import pandas as pd

from modulos.visualizacoes import grafico_radar_comparativo, grafico_comparativo_barras
from modulos.utilitarios import formatar_dataframe_para_exibicao, formatar_data

def renderizar_pagina_comparativo(df: pd.DataFrame):
    st.title("Comparativo Avançado (BI)")
    st.write("Selecione os jogos abaixo para realizar uma análise aprofundada lado a lado.")

    if 'nome' not in df.columns:
        st.warning("A coluna 'nome' não está disponível.")
        return

    jogos_disponiveis = sorted(df['nome'].dropna().unique())
    jogos_selecionados = st.multiselect("Selecione até 5 jogos:", jogos_disponiveis, max_selections=5)

    if not jogos_selecionados:
        return

    with st.spinner("Compilando dados de inteligência de mercado..."):
        df_comp = df[df['nome'].isin(jogos_selecionados)].copy()
        tab1, tab2, tab3 = st.tabs(["Visão Geral & Resumo", "Métricas Numéricas", "Análise Gráfica"])

        with tab1:

            st.subheader("Visão Geral dos Títulos")
            cols_cards = st.columns(len(df_comp))
            for idx, row in enumerate(df_comp.to_dict('records')):
                with cols_cards[idx]:
                    st.markdown(f"### {str(row['nome']).strip()}")
                    st.write(f"**Publisher:** {row.get('publicadora', 'N/A')}")
                    st.write(f"**Desenvolvedor:** {row.get('desenvolvedor', 'N/A')}")

                    data_str = formatar_data(row.get('data_lancamento', ''))
                    st.write(f"**Lançamento:** {data_str}")
                    st.write(f"**Metacritic:** {row.get('metacritic', 0)}")
                    preco = row.get('preco', 0)
                    st.write(f"**Preço:** R$ {preco:.2f}" if preco > 0 else "**Preço:** Gratuito")

            st.markdown("---")
            st.subheader("Resumo Executivo")
            col_res1, col_res2 = st.columns(2)
            with col_res1:
                if 'percentual_avaliacoes_positivas' in df_comp.columns:
                    melhor_aval = df_comp.loc[df_comp['percentual_avaliacoes_positivas'].idxmax()]
                    st.info(f"O jogo com **maior aprovação** é **{str(melhor_aval['nome']).strip()}** ({melhor_aval['percentual_avaliacoes_positivas']:.1f}%).")
                if 'preco' in df_comp.columns:
                    mais_caro = df_comp.loc[df_comp['preco'].idxmax()]
                    st.warning(f"O jogo **mais caro** é **{str(mais_caro['nome']).strip()}** (R$ {mais_caro['preco']:.2f}).")
                if 'metacritic' in df_comp.columns and df_comp['metacritic'].max() > 0:
                    melhor_meta = df_comp.loc[df_comp['metacritic'].idxmax()]
                    st.success(f"O **melhor Metacritic** é de **{str(melhor_meta['nome']).strip()}** ({melhor_meta['metacritic']} pts).")

            with col_res2:
                if 'idade_jogo' in df_comp.columns:
                    mais_velho = df_comp.loc[df_comp['idade_jogo'].idxmax()]
                    mais_novo = df_comp.loc[df_comp['idade_jogo'].idxmin()]
                    st.write(f"O **mais antigo** é **{str(mais_velho['nome']).strip()}** ({mais_velho['idade_jogo']:.1f} anos).")
                    st.write(f"O **mais recente** é **{str(mais_novo['nome']).strip()}** ({mais_novo['idade_jogo']:.1f} anos).")

            st.markdown("---")
            st.subheader("Ranking Geral (Inteligência Artificial)")
            if all(c in df_comp.columns for c in ['percentual_avaliacoes_positivas', 'metacritic', 'popularidade', 'total_avaliacoes']):

                df_rank = df_comp.copy()
                max_aval = df_rank['total_avaliacoes'].max() if df_rank['total_avaliacoes'].max() > 0 else 1

                pop_map = {'Baixa': 3.3, 'Média': 6.6, 'Alta': 10, 'Desconhecida': 0}
                pop_num = df_rank['popularidade'].map(pop_map).fillna(0)

                df_rank['ind_geral'] = (
                    (df_rank['percentual_avaliacoes_positivas'] * 0.4) +
                    (df_rank['metacritic'] * 0.25) +
                    (pop_num * 10 * 0.2) +
                    ((df_rank['total_avaliacoes'] / max_aval * 100) * 0.15)
                )
                df_rank = df_rank.sort_values('ind_geral', ascending=False)
                medalhas = ["1º Lugar", "2º Lugar", "3º Lugar", "4º Lugar", "5º Lugar"]

                for i, row in enumerate(df_rank.to_dict('records')):
                    medalha = medalhas[i] if i < len(medalhas) else f"{i+1}º Lugar"
                    st.markdown(f"**{medalha}** - **{str(row['nome']).strip()}** (Score: {row['ind_geral']:.1f}/100)")

        with tab2:
            st.subheader("Matriz de Desempenho (Todos os Dados)")
            st.write("Destaques automáticos em verde (maior) e vermelho (menor) para métricas numéricas.")

            # Remove imagem para não poluir a tabela
            df_bruto = df_comp.drop(columns=['imagem_header'], errors='ignore')
            df_styler = df_bruto.set_index('nome').T

            # Identifica apenas as colunas que eram numéricas no df original para aplicar as cores
            numeric_cols = df_bruto.select_dtypes(include=['number']).columns.tolist()
            numeric_cols = [c for c in numeric_cols if c in df_styler.index]

            # Renomeia algumas chaves para ficar mais legível na tela
            mapeamento_idx = {
                'percentual_avaliacoes_positivas': 'Avaliações Positivas (%)',
                'metacritic': 'Metacritic',
                'total_avaliacoes': 'Total de Avaliações',
                'idade_jogo': 'Idade do Jogo (Anos)',
                'preco': 'Preço (R$)',
                'quantidade_generos': 'Qtd. Gêneros',
                'avaliacoes_positivas': 'Avaliações Positivas (Qtd)',
                'avaliacoes_negativas': 'Avaliações Negativas (Qtd)',
                'data_lancamento': 'Data de Lançamento',
                'desenvolvedor': 'Desenvolvedor',
                'publicadora': 'Publicadora',
                'generos': 'Gêneros'
            }
            df_styler = df_styler.rename(index=mapeamento_idx)
            
            # Atualiza a lista de colunas numéricas com os novos nomes mapeados
            numeric_cols_renomeadas = [mapeamento_idx.get(c, c) for c in numeric_cols]

            # Aplica a formatação condicional usando apply com conversão para numérico (evita erro do PyArrow)
            def color_max(row):
                num_row = pd.to_numeric(row, errors='coerce')
                return ['background-color: lightgreen' if v == num_row.max() and pd.notna(v) else '' for v in num_row]
            
            def color_min(row):
                num_row = pd.to_numeric(row, errors='coerce')
                return ['background-color: lightcoral' if v == num_row.min() and pd.notna(v) else '' for v in num_row]

            df_styler_str = df_styler.astype(str)
            styled_df = df_styler_str.style.apply(
                color_max, subset=pd.IndexSlice[numeric_cols_renomeadas, :], axis=1
            ).apply(
                color_min, subset=pd.IndexSlice[numeric_cols_renomeadas, :], axis=1
            )
            
            st.dataframe(styled_df, width="stretch")

        with tab3:

            st.subheader("Radar Analítico de Competitividade")

            col_radar1, col_radar2, col_radar3 = st.columns([1, 2, 1])
            with col_radar2:
                fig_radar = grafico_radar_comparativo(df_comp)
                st.pyplot(fig_radar, width="stretch")

            st.markdown("---")
            st.subheader("Comparação de Métricas de Mercado")

            c1, c2, c3 = st.columns(3)
            with c1:
                if 'percentual_avaliacoes_positivas' in df_comp.columns:
                    st.pyplot(grafico_comparativo_barras(df_comp, 'percentual_avaliacoes_positivas', 'Avaliações Positivas (%)', '#2ca02c'), width="stretch")
                if 'quantidade_generos' in df_comp.columns:
                    st.pyplot(grafico_comparativo_barras(df_comp, 'quantidade_generos', 'Quantidade de Gêneros', '#9467bd'), width="stretch")
            with c2:
                if 'metacritic' in df_comp.columns:
                    st.pyplot(grafico_comparativo_barras(df_comp, 'metacritic', 'Metacritic', '#ff7f0e'), width="stretch")
                if 'popularidade' in df_comp.columns:
                    st.pyplot(grafico_comparativo_barras(df_comp, 'popularidade', 'Nível de Popularidade', '#8c564b'), width="stretch")
            with c3:
                if 'idade_jogo' in df_comp.columns:
                    st.pyplot(grafico_comparativo_barras(df_comp, 'idade_jogo', 'Idade do Jogo (Anos)', '#17becf'), width="stretch")
                if 'preco' in df_comp.columns:
                    st.pyplot(grafico_comparativo_barras(df_comp, 'preco', 'Preço Atual (R$)', '#d62728'), width="stretch")

            st.markdown("---")
            st.subheader("Análise de Custo-Benefício")
            if 'preco' in df_comp.columns and 'percentual_avaliacoes_positivas' in df_comp.columns:
                df_cb = df_comp.copy()
                df_cb['custo_beneficio'] = df_cb.apply(lambda x: x['percentual_avaliacoes_positivas'] / x['preco'] if x['preco'] > 0 else float('inf'), axis=1)

                melhor_cb = df_cb.loc[df_cb['custo_beneficio'].idxmax()]
                pior_cb = df_cb.loc[df_cb['custo_beneficio'].idxmin()]

                col_cb_text, col_cb_graph = st.columns([1, 1])
                with col_cb_text:
                    st.success(f"O **Melhor Custo-Benefício** vai para **{str(melhor_cb['nome']).strip()}**.")
                    if pior_cb['preco'] > 0:
                        st.error(f"O **Pior Custo-Benefício** (Caro e/ou Mal Avaliado) vai para **{str(pior_cb['nome']).strip()}**.")
                with col_cb_graph:
                    st.pyplot(grafico_comparativo_barras(df_cb[df_cb['preco'] > 0], 'custo_beneficio', 'Índice de Custo-Benefício (Avaliações / R$)', '#e377c2'), width="stretch")
