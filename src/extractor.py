"""
Módulo de Extração de Dados
Responsável por baixar e processar planilhas do sistema
"""
import io
import requests
import pandas as pd
from bs4 import BeautifulSoup
from typing import Callable, Optional


def get_soup(html: str) -> BeautifulSoup:
    """Converte HTML em objeto BeautifulSoup com fallback."""
    try:
        return BeautifulSoup(html, "lxml")
    except Exception:
        return BeautifulSoup(html, "html.parser")


def baixar_relatorio(
    session: requests.Session,
    base_url: str,
    loja_id: str,
    data_inicio: str,
    data_fim: str,
    timeout: tuple,
    logger: Optional[Callable] = None
) -> pd.DataFrame:
    """
    Extrai relatório de uma loja aplicando filtros e baixando a planilha.

    Este é o NÚCLEO do pipeline. O processo envolve:
    1. Acessar a página de filtros
    2. Extrair token CSRF
    3. Aplicar filtros via POST
    4. Baixar planilha Excel
    5. Processar com Calamine (engine otimizado)

    Args:
        session: Sessão autenticada
        base_url: URL base do sistema
        loja_id: Identificador da loja
        data_inicio: Data inicial do filtro (formato DD/MM/YYYY)
        data_fim: Data final do filtro (formato DD/MM/YYYY)
        timeout: Tupla (connect_timeout, read_timeout)
        logger: Função de log (opcional)

    Returns:
        DataFrame com os dados extraídos

    Raises:
        requests.HTTPError: Erro nas requisições HTTP
        Exception: Erro no processamento da planilha
    """
    def log(msg: str) -> None:
        if logger:
            logger(f"[{loja_id}] {msg}")
        else:
            print(f"[{loja_id}] {msg}", flush=True)

    log("Iniciando extração...")

    # URLs do relatório
    url_filtro = f"{base_url}/relatorios/dados/{loja_id}/listar"
    url_export = f"{base_url}/relatorios/dados/{loja_id}/exportar?orderBy=ID&ascDesc=asc"

    # Etapa 1: Obter token CSRF da página de filtros
    log("Obtendo token CSRF...")
    response_get = session.get(url_filtro, timeout=timeout)
    response_get.raise_for_status()

    soup = get_soup(response_get.text)
    token_element = soup.find("input", {"name": "_token"})

    if not token_element:
        raise RuntimeError(f"Token CSRF não encontrado para loja {loja_id}")

    csrf_token = token_element.get("value")

    # Etapa 2: Montar payload com filtros
    # IMPORTANTE: Este payload simula exatamente o que o frontend faz
    payload_filtro = [
        ('_token', csrf_token),
        ('clearFilter', '0'),
        ('clearInterval', '0'),
        ('orderBy', 'ID'),
        ('ascDesc', 'asc'),
        ('filtroAvancado', '1'),
        ('empresa', loja_id),
        ('numero_documento', ''),
        ('tipoPeriodo', 'L'),
        ('periodo[inicio]', data_inicio),
        ('periodo[fim]', data_fim),
        ('searchTerm', ''),
        ('codigo_externo', ''),
        # Filtros de situação (todos marcados)
        ('situacao[]', 'ABERTO'),
        ('situacao[]', 'CANCELADO'),
        ('situacao[]', 'PERDA'),
        ('situacao[]', 'ENTREGUE'),
        ('situacao[]', 'VENDIDO'),
        ('situacao[]', 'NAO_VENDIDO'),
        # Filtros adicionais
        ('adiantamento[]', 'COM_ADIANTAMENTO_TOTAL'),
        ('adiantamento[]', 'COM_ADIANTAMENTO_PARCIAL'),
        ('adiantamento[]', 'SEM_ADIANTAMENTO'),
        ('intervaloValores[min]', ''),
        ('intervaloValores[max]', ''),
        ('cidade', ''),
        ('bairro', ''),
    ]

    # Etapa 3: Aplicar filtros
    log("Aplicando filtros...")
    response_post = session.post(
        url_filtro,
        data=payload_filtro,
        headers={
            "Referer": url_filtro,
            "Origin": base_url
        },
        timeout=timeout
    )
    response_post.raise_for_status()

    # Etapa 4: Download da planilha
    log("Baixando planilha...")
    response_download = session.get(
        url_export,
        headers={"Referer": url_filtro},
        timeout=timeout
    )
    response_download.raise_for_status()

    # Etapa 5: Processar com Calamine
    # DESTAQUE: Calamine é MUITO mais rápido e robusto que openpyxl/xlrd
    # Consegue lidar com planilhas corrompidas/danificadas que outras engines falham
    log("Processando planilha com Calamine...")
    df = pd.read_excel(
        io.BytesIO(response_download.content),
        engine='calamine'  # Engine otimizada em Rust
    )

    log(f"Planilha processada: {len(df)} linhas, {len(df.columns)} colunas")

    return df
