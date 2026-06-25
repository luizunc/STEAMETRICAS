import requests
import json
import time
from pathlib import Path
from typing import Dict, Any, List

from modulos.utilitarios import validar_resposta_api, registrar_log
CAMINHO_CACHE = Path("dados/cache/lista_jogos.json")

def obter_lista_jogos(paginas_maximas: int = 60) -> List[Dict[str, Any]]:
    registrar_log("Buscando lista completa de jogos na API SteamSpy (paginado)...")
    lista_jogos = []

    for pagina in range(paginas_maximas):
        url = f"https://steamspy.com/api.php?request=all&page={pagina}"
        try:
            resposta = requests.get(url, timeout=10)
            if validar_resposta_api(resposta):
                dados = resposta.json()
                if not dados:
                    break

                for app_id, info in dados.items():
                    jogo = {
                        "appid": int(app_id),
                        "name": info.get("name", "Desconhecido"),
                        "developer": info.get("developer", ""),
                        "publisher": info.get("publisher", ""),
                        "score_rank": info.get("score_rank", 0),
                        "positive": info.get("positive", 0),
                        "negative": info.get("negative", 0),
                        "userscore": info.get("userscore", 0),
                        "owners": info.get("owners", "0 .. 0"),
                        "average_forever": info.get("average_forever", 0),
                        "average_2weeks": info.get("average_2weeks", 0),
                        "median_forever": info.get("median_forever", 0),
                        "median_2weeks": info.get("median_2weeks", 0),
                        "price": float(info.get("price") or 0) / 100,
                        "initialprice": float(info.get("initialprice") or 0) / 100,
                        "discount": info.get("discount", "0"),
                        "ccu": info.get("ccu", 0)
                    }
                    lista_jogos.append(jogo)

                registrar_log(f"Página {pagina} carregada. Total de jogos: {len(lista_jogos)}")
            else:
                break
        except Exception as e:
            registrar_log(f"Erro ao obter lista de jogos na página {pagina}: {e}")
            break

    return lista_jogos

def salvar_cache(dados: List[Dict[str, Any]]) -> None:
    CAMINHO_CACHE.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(CAMINHO_CACHE, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=4)
        registrar_log(f"Cache salvo com sucesso em {CAMINHO_CACHE}")
    except Exception as e:
        registrar_log(f"Erro ao salvar cache: {e}")

def carregar_cache() -> List[Dict[str, Any]]:
    if CAMINHO_CACHE.exists():
        try:
            with open(CAMINHO_CACHE, "r", encoding="utf-8") as f:
                dados = json.load(f)
            registrar_log(f"Cache carregado de {CAMINHO_CACHE} ({len(dados)} registros)")
            return dados
        except Exception as e:
            registrar_log(f"Erro ao carregar cache: {e}")
    return []

def obter_detalhes_jogo(id_jogo: int) -> Dict[str, Any]:
    url = f"https://store.steampowered.com/api/appdetails?appids={id_jogo}&cc=br&l=portuguese"
    try:
        resposta = requests.get(url, timeout=5)
        if validar_resposta_api(resposta):
            dados = resposta.json()
            chave_id = str(id_jogo)
            if dados.get(chave_id, {}).get("success"):
                data_jogo = dados[chave_id]["data"]

                metacritic = data_jogo.get("metacritic", {})
                nota_metacritic = metacritic.get("score", 0) if isinstance(metacritic, dict) else 0

                plataformas_raw = data_jogo.get("platforms", {})
                plataformas = [p for p, suporte in plataformas_raw.items() if suporte]

                idiomas_raw = data_jogo.get("supported_languages", "")

                idiomas_limpos = idiomas_raw.replace("<strong>", "").replace("</strong>", "").replace("*", "")
                idiomas = [i.strip() for i in idiomas_limpos.split(",") if i.strip()] if idiomas_limpos else []

                return {
                    "generos": [g.get("description", "") for g in data_jogo.get("genres", [])],
                    "categorias": [c.get("description", "") for c in data_jogo.get("categories", [])],
                    "data_lancamento": data_jogo.get("release_date", {}).get("date", ""),
                    "gratuito": data_jogo.get("is_free", False),
                    "imagem_header": data_jogo.get("header_image", ""),
                    "metacritic": nota_metacritic,
                    "suporte_controle": data_jogo.get("controller_support", "Nenhum"),
                    "plataformas": plataformas,
                    "idiomas": idiomas,
                }
    except requests.exceptions.Timeout:
        registrar_log(f"Timeout ao obter detalhes do jogo {id_jogo}.")
    except requests.exceptions.ConnectionError:
        registrar_log(f"Erro de conexão ao obter detalhes do jogo {id_jogo}.")
    except Exception as e:
        registrar_log(f"Erro ao obter detalhes do jogo {id_jogo}: {e}")

    return {}

def atualizar_dados() -> List[Dict[str, Any]]:

    jogos = obter_lista_jogos(paginas_maximas=60)

    jogos_ordenados = sorted(jogos, key=lambda x: x.get('positive', 0), reverse=True)

    top_500 = jogos_ordenados[:500]
    restante = jogos_ordenados[500:]

    jogos_finais = []

    registrar_log("Iniciando enriquecimento profundo para os Top 500 jogos...")
    for idx, jogo in enumerate(top_500):
        id_jogo = jogo["appid"]
        detalhes = obter_detalhes_jogo(id_jogo)

        jogo_completo = {**jogo, **detalhes}
        jogos_finais.append(jogo_completo)

        if (idx + 1) % 50 == 0:
            registrar_log(f"Enriquecidos {idx + 1}/500 jogos...")

        time.sleep(1.5)

    registrar_log("Enriquecimento profundo concluído. Juntando com a base total...")
    jogos_finais.extend(restante)

    salvar_cache(jogos_finais)
    return jogos_finais
