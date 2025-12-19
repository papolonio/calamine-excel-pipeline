"""
Módulo de Gerenciamento de Sessão HTTP
Configura sessões robustas com retry e headers apropriados
"""
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def configure_retries(session: requests.Session) -> None:
    """
    Configura política de retry automático para a sessão.

    Args:
        session: Sessão requests a ser configurada
    """
    retry_strategy = Retry(
        total=4,
        connect=4,
        read=4,
        backoff_factor=1.2,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=frozenset(["GET", "POST"]),
        respect_retry_after_header=True,
        raise_on_status=False,
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)


def configure_headers(session: requests.Session) -> None:
    """
    Adiciona headers padrão para simular navegador real.

    Args:
        session: Sessão requests a ser configurada
    """
    session.headers.update({
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0 Safari/537.36"
        ),
        "Accept": (
            "text/html,application/xhtml+xml,application/xml;q=0.9,"
            "image/avif,image/webp,*/*;q=0.8"
        ),
        "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
        "Connection": "keep-alive",
    })


def create_session() -> requests.Session:
    """
    Cria e configura uma sessão HTTP robusta.

    Returns:
        Sessão configurada com retries e headers

    Example:
        >>> session = create_session()
        >>> response = session.get('https://example.com')
    """
    session = requests.Session()
    configure_retries(session)
    configure_headers(session)
    return session
