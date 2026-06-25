import pandas as pd
import numpy as np

from modulos.utilitarios import registrar_log

def remover_duplicados(df: pd.DataFrame, coluna_chave: str = "appid") -> pd.DataFrame:
    qtd_antes = len(df)
    df_limpo = df.drop_duplicates(subset=[coluna_chave])
    qtd_removidos = qtd_antes - len(df_limpo)
    if qtd_removidos > 0:
        registrar_log(f"Removidas {qtd_removidos} linhas duplicadas.")
    return df_limpo

def tratar_valores_nulos(df: pd.DataFrame) -> pd.DataFrame:
    df_tratado = df.copy()
    cols_numericas = df_tratado.select_dtypes(include=[np.number]).columns
    df_tratado[cols_numericas] = df_tratado[cols_numericas].fillna(0)
    cols_texto = df_tratado.select_dtypes(include=['object']).columns
    for col in cols_texto:
        if col in ['generos', 'categorias', 'plataformas', 'idiomas']:
            df_tratado[col] = df_tratado[col].apply(lambda x: x if isinstance(x, list) else [])
        else:
            df_tratado[col] = df_tratado[col].fillna("Desconhecido" if col in ['developer', 'publisher'] else "").astype(str).str.strip()

    registrar_log("Valores nulos tratados e strings limpas.")
    return df_tratado

def corrigir_tipos_dados(df: pd.DataFrame) -> pd.DataFrame:
    df_corrigido = df.copy()
    try:
        if 'price' in df_corrigido.columns:
            df_corrigido['price'] = pd.to_numeric(df_corrigido['price'], errors='coerce').fillna(0.0)

        if 'positive' in df_corrigido.columns:
            df_corrigido['positive'] = pd.to_numeric(df_corrigido['positive'], errors='coerce').fillna(0).astype(int)

        if 'negative' in df_corrigido.columns:
            df_corrigido['negative'] = pd.to_numeric(df_corrigido['negative'], errors='coerce').fillna(0).astype(int)

        if 'data_lancamento' in df_corrigido.columns:
            df_corrigido['data_lancamento'] = pd.to_datetime(df_corrigido['data_lancamento'], format='mixed', errors='coerce')

        if 'gratuito' in df_corrigido.columns or 'preco' in df_corrigido.columns:

            if 'preco' in df_corrigido.columns:
                df_corrigido['gratuito'] = df_corrigido['preco'] == 0
            elif 'gratuito' in df_corrigido.columns:

                df_corrigido['gratuito'] = df_corrigido['gratuito'].map(
                    lambda x: True if str(x).strip().lower() in ('true', '1', 'yes') else False
                )

        if 'metacritic' in df_corrigido.columns:
            df_corrigido['metacritic'] = pd.to_numeric(df_corrigido['metacritic'], errors='coerce').fillna(0).astype(int)

        registrar_log("Tipos de dados corrigidos.")
    except Exception as e:
        registrar_log(f"Erro ao corrigir tipos de dados: {e}")

    return df_corrigido

def padronizar_colunas(df: pd.DataFrame) -> pd.DataFrame:
    df_padronizado = df.copy()
    df_padronizado.columns = [str(c).strip().lower().replace(" ", "_") for c in df_padronizado.columns]
    mapeamento = {
        'name': 'nome',
        'developer': 'desenvolvedor',
        'publisher': 'publicadora',
        'price': 'preco',
        'positive': 'avaliacoes_positivas',
        'negative': 'avaliacoes_negativas'
    }
    df_padronizado = df_padronizado.rename(columns=mapeamento)

    colunas_inuteis = ['userscore', 'average_forever', 'average_2weeks', 'median_forever', 'median_2weeks', 'initialprice', 'discount', 'score_rank', 'imagem_header', 'descricao_curta', 'requisitos_minimos']
    df_padronizado = df_padronizado.drop(columns=[c for c in colunas_inuteis if c in df_padronizado.columns])

    registrar_log("Nomes de colunas padronizados e colunas vazias removidas.")
    return df_padronizado
