import pandas as pd
import numpy as np


def resumo_estatistico(df: pd.DataFrame) -> pd.DataFrame:
    cols_num = df.select_dtypes(include=[np.number]).columns
    return df[cols_num].describe()


def top_jogos_avaliados(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    min_avaliacoes = df['total_avaliacoes'].median() if 'total_avaliacoes' in df.columns else 0
    filtro = df[df.get('total_avaliacoes', pd.Series([1]*len(df))) >= min_avaliacoes]
    col_ordenacao = 'percentual_avaliacoes_positivas' if 'percentual_avaliacoes_positivas' in df.columns else 'indice_sucesso'
    if col_ordenacao in filtro.columns:
        return filtro.sort_values(by=col_ordenacao, ascending=False).head(n)
    return df.head(n)


def top_jogos_indice_sucesso(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    if 'indice_sucesso' in df.columns:
        return df.sort_values('indice_sucesso', ascending=False).head(n)
    return df.head(n)


def top_jogos_mais_avaliados(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    if 'total_avaliacoes' in df.columns:
        return df.sort_values('total_avaliacoes', ascending=False).head(n)
    return df.head(n)


def top_jogos_mais_caros(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    if 'preco' in df.columns:
        return df[df['preco'] > 0].sort_values('preco', ascending=False).head(n)
    return df.head(n)


def top_jogos_metacritic(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    if 'metacritic' in df.columns:
        return df[df['metacritic'] > 0].sort_values('metacritic', ascending=False).head(n)
    return df.head(n)


def top_generos(df: pd.DataFrame, n: int = 10) -> pd.Series:
    if 'generos' in df.columns:
        s = df.explode('generos')['generos']
        s = s[s.notna() & (s != '')]
        return s.value_counts().head(n)
    return pd.Series()


def top_publicadoras(df: pd.DataFrame, n: int = 10) -> pd.Series:
    if 'publicadora' in df.columns:
        s = df['publicadora']
        s = s[s.notna() & (s != '') & (s.astype(str).str.strip() != '')]
        return s.value_counts().head(n)
    return pd.Series()


def top_desenvolvedores(df: pd.DataFrame, n: int = 10) -> pd.Series:
    if 'desenvolvedor' in df.columns:
        s = df['desenvolvedor']
        s = s[s.notna() & (s != '') & (s.astype(str).str.strip() != '')]
        return s.value_counts().head(n)
    return pd.Series()


def top_plataformas(df: pd.DataFrame) -> pd.Series:
    if 'plataformas' in df.columns:
        s = df.explode('plataformas')['plataformas']
        s = s[s.notna() & (s != '')]
        return s.value_counts()
    return pd.Series()


def top_idiomas(df: pd.DataFrame, n: int = 15) -> pd.Series:
    if 'idiomas' in df.columns:
        s = df.explode('idiomas')['idiomas']
        s = s[s.notna() & (s != '')]
        return s.value_counts().head(n)
    return pd.Series()


def distribuicao_faixa_preco(df: pd.DataFrame) -> pd.Series:
    if 'faixa_preco' in df.columns:
        return df['faixa_preco'].value_counts()
    return pd.Series()


def distribuicao_popularidade(df: pd.DataFrame) -> pd.Series:
    if 'popularidade' in df.columns:
        return df['popularidade'].value_counts()
    return pd.Series()


def jogos_por_ano(df: pd.DataFrame) -> pd.Series:
    if 'ano_lancamento' in df.columns:
        anos = df['ano_lancamento'].dropna().astype(int)
        return anos.value_counts().sort_index()
    return pd.Series()


def resumo_appids(df: pd.DataFrame) -> pd.DataFrame:
    if 'appid' in df.columns:
        return df[['appid', 'nome', 'data_lancamento']].sort_values('appid', ascending=True).head(15)
    return pd.DataFrame()


def top_jogos_avaliacoes_positivas(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    if 'avaliacoes_positivas' in df.columns:
        return df.sort_values('avaliacoes_positivas', ascending=False).head(n)
    return df.head(n)


def top_jogos_avaliacoes_negativas(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    if 'avaliacoes_negativas' in df.columns:
        return df.sort_values('avaliacoes_negativas', ascending=False).head(n)
    return df.head(n)


def distribuicao_gratuitos(df: pd.DataFrame) -> pd.Series:
    if 'gratuito' in df.columns:
        return df['gratuito'].value_counts().rename({True: 'Gratuito', False: 'Pago'})
    return pd.Series()


def top_jogos_ccu(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    if 'ccu' in df.columns:
        return df.sort_values('ccu', ascending=False).head(n)
    return df.head(n)


def top_jogos_donos(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    if 'estimativa_donos' in df.columns:
        return df['estimativa_donos'].value_counts().head(n)
    return pd.DataFrame()


def top_categorias(df: pd.DataFrame, n: int = 10) -> pd.Series:
    if 'categorias' in df.columns:
        s = df.explode('categorias')['categorias']
        s = s[s.notna() & (s != '')]
        return s.value_counts().head(n)
    return pd.Series()


def distribuicao_qtd_generos(df: pd.DataFrame) -> pd.Series:
    if 'quantidade_generos' in df.columns:
        return df['quantidade_generos']
    return pd.Series()


def distribuicao_qtd_categorias(df: pd.DataFrame) -> pd.Series:
    if 'quantidade_categorias' in df.columns:
        return df['quantidade_categorias']
    return pd.Series()


def distribuicao_suporte_controle(df: pd.DataFrame) -> pd.Series:
    if 'suporte_controle' in df.columns:
        return df['suporte_controle'].value_counts().rename({True: 'Com Suporte', False: 'Sem Suporte'})
    return pd.Series()


def lancamentos_por_mes(df: pd.DataFrame) -> pd.Series:
    if 'data_lancamento' in df.columns:
        datas_validas = pd.to_datetime(df['data_lancamento'], errors='coerce')
        meses = datas_validas.dt.month_name(locale='pt_BR.UTF-8')
        ordem_meses = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 
                       'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro']
        try:
            counts = meses.value_counts()
            counts_ordenado = counts.reindex(ordem_meses).fillna(0)
            return counts_ordenado
        except:
            # Fallback para inglês caso locale não exista
            meses_en = datas_validas.dt.month_name()
            ordem_en = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
            return meses_en.value_counts().reindex(ordem_en).fillna(0)
    return pd.Series()


def distribuicao_idade(df: pd.DataFrame) -> pd.Series:
    if 'idade_jogo' in df.columns:
        return df['idade_jogo']
    return pd.Series()
