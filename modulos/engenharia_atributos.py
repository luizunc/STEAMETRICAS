import pandas as pd
import numpy as np
import datetime
import requests
from modulos.utilitarios import registrar_log

def criar_idade_jogo(df: pd.DataFrame) -> pd.DataFrame:
    if 'data_lancamento' in df.columns:
        ano_atual = datetime.datetime.now().year

        df['ano_lancamento'] = df['data_lancamento'].dt.year.astype('Int64')
        df['idade_jogo'] = (ano_atual - df['ano_lancamento']).fillna(0).astype(int)
    else:
        df['ano_lancamento'] = pd.array([], dtype='Int64')
        df['idade_jogo'] = 0
    return df

def converter_preco_real(df: pd.DataFrame) -> pd.DataFrame:
    if 'preco' in df.columns:
        taxa = 5.50
        try:
            r = requests.get("https://open.er-api.com/v6/latest/USD", timeout=5)
            if r.status_code == 200:
                taxa = r.json().get("rates", {}).get("BRL", 5.50)
        except Exception as e:
            registrar_log(f"Erro ao obter cotacao do dolar: {e}")

        df['preco'] = df['preco'] * taxa
        registrar_log(f"Preços convertidos para Real utilizando a cotação de R${taxa:.2f}")
    return df

def criar_faixa_preco(df: pd.DataFrame) -> pd.DataFrame:
    if 'preco' in df.columns:
        condicoes = [
            (df['preco'] == 0),
            (df['preco'] > 0) & (df['preco'] <= 50),
            (df['preco'] > 50) & (df['preco'] <= 150),
            (df['preco'] > 150)
        ]
        escolhas = ['Gratuito', 'Baixo', 'Médio', 'Alto']
        df['faixa_preco'] = np.select(condicoes, escolhas, default='Desconhecido')
    return df

def calcular_percentual_avaliacoes(df: pd.DataFrame) -> pd.DataFrame:
    if 'avaliacoes_positivas' in df.columns and 'avaliacoes_negativas' in df.columns:
        total_avaliacoes = df['avaliacoes_positivas'] + df['avaliacoes_negativas']
        mask = total_avaliacoes > 0
        df['percentual_avaliacoes_positivas'] = 0.0
        df.loc[mask, 'percentual_avaliacoes_positivas'] = (df.loc[mask, 'avaliacoes_positivas'] / total_avaliacoes.loc[mask]) * 100
        df['total_avaliacoes'] = total_avaliacoes
    return df

def contar_generos(df: pd.DataFrame) -> pd.DataFrame:
    if 'generos' in df.columns:
        df['quantidade_generos'] = df['generos'].apply(lambda x: len(x) if isinstance(x, list) else 0)
    return df

def contar_categorias(df: pd.DataFrame) -> pd.DataFrame:
    if 'categorias' in df.columns:
        df['quantidade_categorias'] = df['categorias'].apply(lambda x: len(x) if isinstance(x, list) else 0)
    return df

def calcular_indice_sucesso(df: pd.DataFrame) -> pd.DataFrame:
    if 'percentual_avaliacoes_positivas' in df.columns and 'total_avaliacoes' in df.columns:
        peso_avaliacao = 0.7
        peso_volume = 0.3

        log_volume = np.log1p(df['total_avaliacoes'])
        max_log_volume = log_volume.max() if log_volume.max() > 0 else 1
        volume_norm = (log_volume / max_log_volume) * 100

        df['indice_sucesso'] = (df['percentual_avaliacoes_positivas'] * peso_avaliacao) + (volume_norm * peso_volume)
    return df

def classificar_popularidade(df: pd.DataFrame) -> pd.DataFrame:
    if 'total_avaliacoes' in df.columns:
        quantis = df['total_avaliacoes'].quantile([0.33, 0.66]).values
        if len(quantis) == 2:
            condicoes = [
                (df['total_avaliacoes'] <= quantis[0]),
                (df['total_avaliacoes'] > quantis[0]) & (df['total_avaliacoes'] <= quantis[1]),
                (df['total_avaliacoes'] > quantis[1])
            ]
            escolhas = ['Baixa', 'Média', 'Alta']
            df['popularidade'] = np.select(condicoes, escolhas, default='Desconhecida')
    return df

def formatar_numeros(df: pd.DataFrame) -> pd.DataFrame:
    cols_arredondar = ['percentual_avaliacoes_positivas', 'indice_sucesso']
    for col in cols_arredondar:
        if col in df.columns:
            df[col] = df[col].round(2)

    if 'owners' in df.columns:
        def calcular_media_owners(texto):
            try:
                partes = str(texto).replace(',', '').split('..')
                numeros = [int(p.strip()) for p in partes if p.strip().isdigit()]
                if len(numeros) == 2:
                    return int(sum(numeros) / 2)
                elif len(numeros) == 1:
                    return numeros[0]
                return 0
            except:
                return 0

        df['estimativa_donos'] = df['owners'].apply(calcular_media_owners)
        df = df.drop(columns=['owners'])
    return df

def executar_pipeline_engenharia(df: pd.DataFrame) -> pd.DataFrame:
    registrar_log("Iniciando engenharia de atributos...")
    df = criar_idade_jogo(df)
    df = converter_preco_real(df)
    df = criar_faixa_preco(df)
    df = calcular_percentual_avaliacoes(df)
    df = contar_generos(df)
    df = contar_categorias(df)
    df = calcular_indice_sucesso(df)
    df = classificar_popularidade(df)
    df = formatar_numeros(df)
    registrar_log("Engenharia de atributos concluída.")
    return df
