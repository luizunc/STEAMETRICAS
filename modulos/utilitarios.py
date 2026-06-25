import logging
import pandas as pd

def formatar_moeda(valor: float) -> str:
    if valor is None:
        return "R$ 0,00"
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def formatar_data(data) -> str:
    """Formata qualquer tipo de data para dd/mm/aaaa. Aceita string, Timestamp e NaT."""
    try:
        import pandas as pd
        dt = pd.to_datetime(data, errors='coerce')
        if pd.isnull(dt):
            return "Desconhecida"
        return dt.strftime("%d/%m/%Y")
    except Exception:
        return "Desconhecida"

def registrar_log(mensagem: str) -> None:
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    logging.info(mensagem)

def validar_resposta_api(resposta) -> bool:
    if resposta and hasattr(resposta, "status_code") and resposta.status_code == 200:
        return True
    return False

def formatar_dataframe_para_exibicao(df: pd.DataFrame) -> pd.DataFrame:
    def formata_br(val, is_float=False):
        if pd.isna(val): return ""
        try:
            if is_float:
                return f"{float(val):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            return f"{int(val):,.0f}".replace(",", ".")
        except:
            return val

    df_show = df.copy()

    if 'preco' in df_show.columns and 'gratuito' in df_show.columns:
        df_show['gratuito'] = df_show['preco'].apply(lambda x: x == 0 if pd.notna(x) else False)

    for col in df_show.columns:
        if col in ['percentual_avaliacoes_positivas', 'indice_sucesso']:
            df_show[col] = df_show[col].apply(lambda x: formata_br(x, True))
        elif col == 'preco':
            df_show[col] = df_show[col].apply(lambda x: formatar_moeda(x) if pd.notna(x) else "")
        elif col in ['avaliacoes_positivas', 'avaliacoes_negativas', 'total_avaliacoes', 'estimativa_donos', 'ccu']:
            df_show[col] = df_show[col].apply(lambda x: formata_br(x, False))
        elif col == 'gratuito':
            df_show[col] = df_show[col].map({True: 'Sim', False: 'Não'}).fillna('Não')
        elif col == 'data_lancamento':

            df_show[col] = df_show[col].apply(formatar_data)
        elif col == 'ano_lancamento':
            df_show[col] = df_show[col].apply(lambda x: str(int(x)) if pd.notna(x) and str(x).replace('.0', '').isdigit() else "")
        elif col in ['plataformas', 'idiomas']:

            df_show[col] = df_show[col].apply(
                lambda x: ', '.join(str(i) for i in x) if isinstance(x, list) and len(x) > 0 else "Não Informado"
            )

    mapeamento_colunas = {
        'appid': 'AppID',
        'nome': 'Nome',
        'desenvolvedor': 'Desenvolvedor',
        'publicadora': 'Publicadora',
        'ano_lancamento': 'Ano de Lançamento',
        'avaliacoes_positivas': 'Avaliações Positivas',
        'avaliacoes_negativas': 'Avaliações Negativas',
        'estimativa_donos': 'Estimativa de Donos',
        'preco': 'Preço',
        'faixa_preco': 'Faixa de Preço',
        'ccu': 'Jogadores Simultâneos (CCU)',
        'generos': 'Gêneros',
        'categorias': 'Categorias',
        'data_lancamento': 'Data de Lançamento',
        'gratuito': 'Gratuito',
        'metacritic': 'Metacritic',
        'suporte_controle': 'Suporte a Controle',
        'idade_jogo': 'Idade do Jogo (Anos)',
        'percentual_avaliacoes_positivas': 'Avaliações Positivas (%)',
        'quantidade_generos': 'Qtd. Gêneros',
        'quantidade_categorias': 'Qtd. Categorias',
        'indice_sucesso': 'Índice de Sucesso',
        'popularidade': 'Popularidade',
        'total_avaliacoes': 'Total de Avaliações',
        'plataformas': 'Plataformas',
        'idiomas': 'Idiomas Suportados',
    }
    df_show = df_show.rename(columns=mapeamento_colunas)

    for col in df_show.columns:

        df_show[col] = df_show[col].apply(lambda x: ', '.join(x) if isinstance(x, list) else x)

    df_show = df_show.fillna("Não Informado")
    df_show = df_show.replace('', "Não Informado")

    return df_show
