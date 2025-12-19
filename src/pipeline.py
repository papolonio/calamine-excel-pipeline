"""
Pipeline Principal de Extração Paralela
Orquestra o processo completo de autenticação e extração de dados
"""
import time
import concurrent.futures
import pandas as pd
import requests
from typing import List, Callable, Optional

from src.session_manager import create_session
from src.auth import login
from src.extractor import baixar_relatorio


def processar_loja(
    loja_id: str,
    master_cookies: requests.cookies.RequestsCookieJar,
    base_url: str,
    data_inicio: str,
    data_fim: str,
    timeout: tuple,
    logger: Optional[Callable] = None
) -> pd.DataFrame:
    """
    Worker que processa uma loja em thread separada.

    Cria uma nova sessão, copia os cookies de autenticação,
    e executa o processo de extração completo.

    Args:
        loja_id: ID da loja a processar
        master_cookies: Cookies da sessão autenticada
        base_url: URL base do sistema
        data_inicio: Data inicial do filtro
        data_fim: Data final do filtro
        timeout: Tupla de timeouts
        logger: Função de log

    Returns:
        DataFrame com dados da loja (incluindo coluna 'loja_id')
    """
    with create_session() as thread_session:
        # Reutiliza cookies da sessão principal (autenticada)
        thread_session.cookies.update(master_cookies)

        # Extrai dados
        df_loja = baixar_relatorio(
            session=thread_session,
            base_url=base_url,
            loja_id=loja_id,
            data_inicio=data_inicio,
            data_fim=data_fim,
            timeout=timeout,
            logger=logger
        )

        # Adiciona identificação da loja
        df_loja['loja_id'] = loja_id

        return df_loja


def executar_pipeline(
    email: str,
    senha: str,
    base_url: str,
    login_endpoint: str,
    loja_ids: List[str],
    data_inicio: str,
    data_fim: str,
    max_workers: int,
    timeout: tuple,
    logger: Optional[Callable] = None
) -> pd.DataFrame:
    """
    Executa o pipeline completo de extração de dados.

    Processo:
    1. Login único (sessão master)
    2. Extração paralela para todas as lojas (reusa cookies)
    3. Consolidação dos resultados

    Args:
        email: Email de autenticação
        senha: Senha de autenticação
        base_url: URL base do sistema
        login_endpoint: Endpoint de login
        loja_ids: Lista de IDs das lojas
        data_inicio: Data inicial (DD/MM/YYYY)
        data_fim: Data final (DD/MM/YYYY)
        max_workers: Número de threads paralelas
        timeout: Tupla (connect_timeout, read_timeout)
        logger: Função de log

    Returns:
        DataFrame consolidado com dados de todas as lojas

    Example:
        >>> df = executar_pipeline(
        ...     email="user@example.com",
        ...     senha="password",
        ...     base_url="https://sistema.com",
        ...     login_endpoint="/login",
        ...     loja_ids=["LOJA1", "LOJA2"],
        ...     data_inicio="01/01/2025",
        ...     data_fim="31/12/2025",
        ...     max_workers=4,
        ...     timeout=(15, 180)
        ... )
    """
    def log(msg: str) -> None:
        if logger:
            logger(msg)
        else:
            print(f"[PIPELINE] {msg}", flush=True)

    start_time = time.time()
    dfs_coletados = []

    # Etapa 1: Login único
    log("Iniciando autenticação...")
    with create_session() as master_session:
        login(
            session=master_session,
            base_url=base_url,
            login_endpoint=login_endpoint,
            email=email,
            password=senha,
            timeout=timeout,
            logger=logger
        )

        # Salva cookies para reutilização nas threads
        master_cookies = master_session.cookies

    # Etapa 2: Extração paralela
    log(f"Iniciando extração paralela com {max_workers} workers para {len(loja_ids)} lojas...")

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submete todas as tarefas
        future_to_loja = {
            executor.submit(
                processar_loja,
                loja_id,
                master_cookies,
                base_url,
                data_inicio,
                data_fim,
                timeout,
                logger
            ): loja_id
            for loja_id in loja_ids
        }

        # Coleta resultados conforme vão completando
        for future in concurrent.futures.as_completed(future_to_loja):
            loja_id = future_to_loja[future]
            try:
                df_resultado = future.result()
                dfs_coletados.append(df_resultado)
                log(f"✓ Loja {loja_id} processada com sucesso")
            except Exception as exc:
                log(f"✗ ERRO na loja {loja_id}: {exc}")

    # Etapa 3: Consolidação
    if not dfs_coletados:
        log("AVISO: Nenhum dado foi coletado!")
        return pd.DataFrame()

    df_final = pd.concat(dfs_coletados, ignore_index=True)

    elapsed = time.time() - start_time
    log(f"Pipeline concluído em {elapsed:.2f} segundos")
    log(f"Lojas processadas: {len(dfs_coletados)}/{len(loja_ids)}")
    log(f"Total de registros: {len(df_final)}")

    return df_final
