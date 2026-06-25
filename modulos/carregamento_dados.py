import pandas as pd
from modulos.utilitarios import registrar_log
from modulos.api_steam import carregar_cache, atualizar_dados

def consolidar_dados(forcar_atualizacao: bool = False) -> pd.DataFrame:
    """Carrega os dados do cache local. Se não houver cache ou forçar atualização, consulta a API."""
    dados = carregar_cache()

    if not dados or forcar_atualizacao:
        registrar_log("Dados não encontrados no cache ou atualização forçada. Consultando API...")
        dados = atualizar_dados()

    if dados:
        df = pd.DataFrame(dados)
        registrar_log(f"Dados consolidados em DataFrame. Shape: {df.shape}")
        return df
    else:
        registrar_log("Nenhum dado pôde ser consolidado.")
        return pd.DataFrame()
