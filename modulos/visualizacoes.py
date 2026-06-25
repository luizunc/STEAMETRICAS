import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd

plt.style.use('ggplot')



def grafico_radar_comparativo(df_comp: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))

    categorias = ['Avaliações\nPositivas', 'Popularidade\n(Estimativa)', 'Metacritic', 'Qtd\nAvaliações', 'Qtd\nGêneros']
    N = len(categorias)
    angulos = [n / float(N) * 2 * np.pi for n in range(N)]
    angulos += angulos[:1]

    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    plt.xticks(angulos[:-1], categorias)
    ax.set_rlabel_position(0)
    plt.yticks([20, 40, 60, 80], ["20", "40", "60", "80"], color="grey", size=7)
    plt.ylim(0, 100)

    cores = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']

    for i, row in df_comp.reset_index(drop=True).iterrows():
        val_aval = row.get('percentual_avaliacoes_positivas', 0)
        val_pop = min(row.get('estimativa_donos', 0) / 1000000 * 100, 100) if row.get('estimativa_donos', 0) else 0
        val_meta = row.get('metacritic', 0)
        val_qtd = min(row.get('total_avaliacoes', 0) / 200000 * 100, 100) if row.get('total_avaliacoes', 0) else 0
        val_gen = min(row.get('quantidade_generos', 0) / 5 * 100, 100) if row.get('quantidade_generos', 0) else 0

        valores = [val_aval, val_pop, val_meta, val_qtd, val_gen]
        valores += valores[:1]

        cor = cores[i % len(cores)]
        ax.plot(angulos, valores, linewidth=2, linestyle='solid', label=str(row['nome']).strip(), color=cor)
        ax.fill(angulos, valores, alpha=0.1, color=cor)

    plt.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
    fig.tight_layout()
    return fig

def grafico_comparativo_barras(df_comp: pd.DataFrame, coluna_y: str, titulo: str, cor: str = 'steelblue') -> plt.Figure:
    """Gráfico de barras horizontal para comparar uma métrica entre jogos.
    Aceita colunas numéricas. Colunas do tipo string (ex: popularidade) são ignoradas silenciosamente."""
    fig, ax = plt.subplots(figsize=(6, 4))
    if coluna_y in df_comp.columns:

        coluna_dados = df_comp[coluna_y]
        if not pd.api.types.is_numeric_dtype(coluna_dados):
            ax.set_visible(False)
            fig.tight_layout()
            return fig

        df_plot = df_comp[['nome', coluna_y]].dropna().sort_values(coluna_y, ascending=True)
        if not df_plot.empty:
            ax.barh(df_plot['nome'], df_plot[coluna_y], color=cor)
            ax.set_title(titulo)
            ax.grid(axis='x', linestyle='--', alpha=0.7)
            for i, v in enumerate(df_plot[coluna_y]):
                texto = f" {v:.1f}" if isinstance(v, float) else f" {v}"
                ax.text(v, i, texto, va='center', fontsize=9)
    fig.tight_layout()
    return fig
