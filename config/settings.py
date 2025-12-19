"""
Configurações do Pipeline de Extração de Dados
Carrega variáveis de ambiente e define configurações globais
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Credenciais
EMAIL = os.getenv('API_EMAIL')
SENHA = os.getenv('API_PASSWORD')

# URLs
BASE_URL = os.getenv('BASE_URL')
LOGIN_ENDPOINT = os.getenv('LOGIN_ENDPOINT', '/login')

# Datas
DATA_INICIO = os.getenv('DATA_INICIO', '01/01/2025')
DATA_FIM = os.getenv('DATA_FIM', '31/12/2025')

# Performance
MAX_WORKERS = int(os.getenv('MAX_WORKERS', 4))
TIMEOUT_CONNECT = int(os.getenv('TIMEOUT_CONNECT', 15))
TIMEOUT_READ = int(os.getenv('TIMEOUT_READ', 180))
TIMEOUT = (TIMEOUT_CONNECT, TIMEOUT_READ)

# IDs das Lojas
LOJA_IDS = os.getenv('LOJA_IDS', '').split(',') if os.getenv('LOJA_IDS') else []

# Validações
if not EMAIL or not SENHA:
    raise ValueError("EMAIL e SENHA devem ser configurados no arquivo .env")

if not BASE_URL:
    raise ValueError("BASE_URL deve ser configurada no arquivo .env")

if not LOJA_IDS:
    raise ValueError("LOJA_IDS devem ser configurados no arquivo .env")
