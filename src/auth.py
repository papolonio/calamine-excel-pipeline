"""
Módulo de Autenticação
Responsável pelo login e gerenciamento de sessões
"""
import requests
from bs4 import BeautifulSoup
from typing import Optional


def get_soup(html: str) -> BeautifulSoup:
    """Converte HTML em objeto BeautifulSoup com fallback."""
    try:
        return BeautifulSoup(html, "lxml")
    except Exception:
        return BeautifulSoup(html, "html.parser")


def login(
    session: requests.Session,
    base_url: str,
    login_endpoint: str,
    email: str,
    password: str,
    timeout: tuple,
    logger=None
) -> None:
    """
    Realiza login no sistema web.

    Args:
        session: Sessão requests configurada
        base_url: URL base do sistema
        login_endpoint: Endpoint de login (ex: /login)
        email: Email de autenticação
        password: Senha de autenticação
        timeout: Tupla (connect_timeout, read_timeout)
        logger: Função de log (opcional)

    Raises:
        RuntimeError: Se não encontrar o token CSRF
        requests.HTTPError: Se houver erro na requisição
    """
    def log(msg: str) -> None:
        if logger:
            logger(msg)
        else:
            print(f"[AUTH] {msg}", flush=True)

    login_url = f"{base_url}{login_endpoint}"

    # Etapa 1: Acessar página de login para obter token CSRF
    log(f"Acessando {login_url}")
    response = session.get(login_url, timeout=timeout)
    response.raise_for_status()

    # Etapa 2: Extrair token CSRF
    soup = get_soup(response.text)
    csrf_element = soup.find("input", {"name": "_token"})

    if not csrf_element:
        raise RuntimeError("Token CSRF não encontrado no formulário de login")

    csrf_token = csrf_element.get("value")
    log(f"Token CSRF capturado (len={len(csrf_token)})")

    # Etapa 3: Preparar payload de login
    payload = {
        "email": email,
        "password": password,
        "_token": csrf_token
    }

    # Etapa 4: Realizar autenticação
    log("Enviando credenciais...")
    headers = {
        "Origin": base_url,
        "Referer": login_url
    }

    response_post = session.post(
        login_url,
        data=payload,
        headers=headers,
        timeout=timeout
    )
    response_post.raise_for_status()

    log("Login realizado com sucesso!")
