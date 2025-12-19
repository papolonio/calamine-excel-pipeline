# Visualização da Estrutura do Projeto

## Árvore de Arquivos Completa

```
project-automacao/
│
├── 📋 COMANDOS_GIT.sh              Script pronto para Git
├── 📋 README.md                    Documentação principal ⭐
├── 📋 SECURITY.md                  Guia de segurança
├── 📋 requirements.txt             Dependências Python
├── 📋 .gitignore                   Proteção de arquivos sensíveis
├── 📋 .env.example                 Template de configuração
│
├── 📁 config/                      MÓDULO DE CONFIGURAÇÃO
│   ├── __init__.py
│   └── ⚙️  settings.py             Carrega .env e exporta constantes
│
├── 📁 src/                         CÓDIGO-FONTE PRINCIPAL
│   ├── __init__.py
│   ├── 🔐 auth.py                  Autenticação e CSRF
│   ├── 🌐 session_manager.py       Sessões HTTP robustas
│   ├── 📊 extractor.py             Extração com Calamine ⭐⭐⭐
│   └── ⚡ pipeline.py              Processamento paralelo
│
├── 📁 data/                        RESULTADOS (gitignored)
│   ├── .gitkeep
│   └── ❌ resultado_consolidado.xlsx  (gerado, não commitado)
│
├── 📁 docs/                        DOCUMENTAÇÃO
│   ├── 📖 GIT_WORKFLOW.md          Guia de commits/branches
│   ├── 📖 PROJETO_RESUMO.md        Resumo executivo
│   └── 📖 ESTRUTURA_VISUAL.md      Este arquivo
│
├── 🚀 main.py                      Script de execução
│
└── 📓 v5_os_situacao.ipynb         SEU NOTEBOOK ORIGINAL
                                    (não será commitado)
```

## Fluxo de Execução

```
┌─────────────────────────────────────────────────────────────────┐
│                         USUÁRIO                                  │
│                    python main.py                                │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                       main.py                                    │
│  • Carrega configurações do settings.py                          │
│  • Chama executar_pipeline()                                     │
│  • Exibe resultados                                              │
│  • Salva Excel final                                             │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  config/settings.py                              │
│  • Carrega .env                                                  │
│  • Valida variáveis obrigatórias                                 │
│  • Exporta: EMAIL, SENHA, BASE_URL, LOJA_IDS, etc.              │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   src/pipeline.py                                │
│                executar_pipeline()                               │
│                                                                   │
│  1️⃣  Login Único                                                 │
│      ├─ create_session() ← session_manager.py                   │
│      └─ login() ← auth.py                                        │
│                                                                   │
│  2️⃣  Extração Paralela (ThreadPoolExecutor)                      │
│      ├─ Thread 1: processar_loja("LOJA1") ─┐                    │
│      ├─ Thread 2: processar_loja("LOJA2") ─┤                    │
│      ├─ Thread 3: processar_loja("LOJA3") ─┼─► extractor.py     │
│      └─ Thread 4: processar_loja("LOJA4") ─┘                    │
│                                                                   │
│  3️⃣  Consolidação                                                │
│      └─ pd.concat([df1, df2, df3, ...])                          │
│                                                                   │
│  4️⃣  Retorna DataFrame consolidado                               │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│               RESULTADO CONSOLIDADO                              │
│         DataFrame com dados de todas as lojas                    │
└─────────────────────────────────────────────────────────────────┘
```

## Fluxo de Dados em uma Thread

```
┌─────────────────────────────────────────────────────────────────┐
│                    processar_loja()                              │
│                    [Thread Worker]                               │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│               src/session_manager.py                             │
│                  create_session()                                │
│                                                                   │
│  • Cria nova sessão                                              │
│  • Configura retry (4 tentativas, backoff 1.2s)                 │
│  • Adiciona headers realistas                                    │
│  • Copia cookies da sessão master (autenticada)                 │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                 src/extractor.py                                 │
│              baixar_relatorio()                                  │
│                                                                   │
│  ETAPA 1: GET página de filtros                                  │
│  ├─ URL: /relatorios/dados/{loja_id}/listar                     │
│  └─ Extrai: token CSRF                                           │
│                                                                   │
│  ETAPA 2: POST filtros                                           │
│  ├─ Payload: 20+ campos (datas, situações, etc.)                │
│  └─ Headers: Referer, Origin                                     │
│                                                                   │
│  ETAPA 3: GET download                                           │
│  ├─ URL: /relatorios/dados/{loja_id}/exportar                   │
│  └─ Response: arquivo .xlsx (bytes)                              │
│                                                                   │
│  ETAPA 4: Processamento ⭐                                        │
│  ├─ pd.read_excel(..., engine='calamine')                       │
│  ├─ Calamine (Rust) processa bytes                              │
│  └─ Retorna: DataFrame                                           │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              DataFrame da Loja                                   │
│          (retorna para pipeline.py)                              │
└─────────────────────────────────────────────────────────────────┘
```

## Fluxo de Autenticação (Primeira Vez)

```
┌─────────────────────────────────────────────────────────────────┐
│                    src/auth.py                                   │
│                     login()                                      │
│                                                                   │
│  PASSO 1: GET /login                                             │
│  ┌─────────────────────────────────────────────────────┐        │
│  │ HTML da página de login                              │        │
│  │ <input name="_token" value="abc123xyz..." />        │        │
│  └─────────────────────────────────────────────────────┘        │
│                       │                                          │
│                       ▼                                          │
│  PASSO 2: Extrair CSRF token                                     │
│  ┌─────────────────────────────────────────────────────┐        │
│  │ BeautifulSoup                                        │        │
│  │ token = soup.find("input", {"name": "_token"})      │        │
│  │ csrf_token = "abc123xyz..."                          │        │
│  └─────────────────────────────────────────────────────┘        │
│                       │                                          │
│                       ▼                                          │
│  PASSO 3: POST /login                                            │
│  ┌─────────────────────────────────────────────────────┐        │
│  │ Payload:                                             │        │
│  │   email: usuario@exemplo.com                         │        │
│  │   password: senha123                                 │        │
│  │   _token: abc123xyz...                               │        │
│  │                                                       │        │
│  │ Headers:                                             │        │
│  │   Origin: https://sistema.com                        │        │
│  │   Referer: https://sistema.com/login                 │        │
│  └─────────────────────────────────────────────────────┘        │
│                       │                                          │
│                       ▼                                          │
│  PASSO 4: Cookies salvos na sessão                               │
│  ┌─────────────────────────────────────────────────────┐        │
│  │ session.cookies:                                     │        │
│  │   PHPSESSID=xyz789...                                │        │
│  │   remember_token=abc456...                           │        │
│  └─────────────────────────────────────────────────────┘        │
└─────────────────────────────────────────────────────────────────┘
```

## Comparação: Arquivo Original vs Refatorado

### Arquivo Original (v5_os_situacao.ipynb)

```
┌────────────────────────────────────────────┐
│  Cell 1: Imports                            │
│  Cell 2: CONSTANTES HARDCODED ❌            │
│    BASE = "https://app.ssotica.com.br"     │
│    EMAIL = "apiglobaloptica"                │
│    SENHA = "Dataup07@"                      │
│    IDS = ['POjNvP', 'MKvkDP', ...]         │
│  Cell 3: Funções helper                     │
│  Cell 4: Função de autenticação             │
│  Cell 5: Função de extração                 │
│  Cell 6: Worker paralelo                    │
│  Cell 7: EXECUÇÃO ▶                         │
│  Cell 8: Consolidação                       │
│  Cell 9: Display                            │
└────────────────────────────────────────────┘

PROBLEMAS:
❌ Tudo em um arquivo
❌ Credenciais expostas
❌ Difícil de versionar
❌ Impossível de testar unitariamente
❌ Não pode ser importado como módulo
```

### Projeto Refatorado

```
┌────────────────────────────────────────────┐
│  config/settings.py                         │
│    ✅ EMAIL = os.getenv('API_EMAIL')        │
│    ✅ SENHA = os.getenv('API_PASSWORD')     │
│    ✅ BASE_URL = os.getenv('BASE_URL')      │
│    ✅ LOJA_IDS = os.getenv('LOJA_IDS')      │
├────────────────────────────────────────────┤
│  src/session_manager.py                     │
│    ✅ create_session()                      │
│    ✅ configure_retries()                   │
│    ✅ configure_headers()                   │
├────────────────────────────────────────────┤
│  src/auth.py                                │
│    ✅ login()                               │
│    ✅ get_soup()                            │
├────────────────────────────────────────────┤
│  src/extractor.py                           │
│    ✅ baixar_relatorio()                    │
│    ✅ get_soup()                            │
├────────────────────────────────────────────┤
│  src/pipeline.py                            │
│    ✅ executar_pipeline()                   │
│    ✅ processar_loja()                      │
├────────────────────────────────────────────┤
│  main.py                                    │
│    ✅ main() - CLI                          │
└────────────────────────────────────────────┘

VANTAGENS:
✅ Modular e testável
✅ Credenciais seguras
✅ Versionável com Git
✅ Pode ser importado: from src import executar_pipeline
✅ Fácil de estender
```

## Dependências entre Módulos

```
                    main.py
                       │
           ┌───────────┴───────────┐
           │                       │
           ▼                       ▼
    config/settings.py      src/pipeline.py
           │                       │
           │          ┌────────────┼────────────┐
           │          │            │            │
           ▼          ▼            ▼            ▼
         .env    src/auth.py  src/extractor.py  src/session_manager.py
                      │            │
                      └────────────┼────────────┐
                                   │            │
                                   ▼            ▼
                             BeautifulSoup  pandas+calamine
```

## Arquivos que Vão para o Git vs Não Vão

### ✅ COMMITADOS (vão para GitHub)

```
✅ .gitignore              Proteção
✅ .env.example            Template
✅ requirements.txt        Dependências
✅ README.md               Documentação principal
✅ SECURITY.md             Guia de segurança
✅ COMANDOS_GIT.sh         Helper script
✅ config/                 Módulo de configuração
✅ src/                    Código-fonte
✅ docs/                   Documentação adicional
✅ main.py                 Script de execução
✅ data/.gitkeep           Manter diretório vazio
```

### ❌ GITIGNORED (NÃO vão para GitHub)

```
❌ .env                    CREDENCIAIS REAIS
❌ data/*.xlsx             Planilhas com dados
❌ data/*.csv              CSVs com dados
❌ *.log                   Logs de execução
❌ __pycache__/            Cache do Python
❌ *.pyc                   Bytecode Python
❌ venv/                   Ambiente virtual
❌ .ipynb_checkpoints/     Checkpoints Jupyter
❌ v5_os_situacao.ipynb    Seu notebook original
```

## Tamanho dos Arquivos

```
Arquivo                     Linhas    Tamanho
─────────────────────────────────────────────
config/settings.py            ~40      1.2 KB
src/auth.py                   ~60      2.1 KB
src/session_manager.py        ~75      2.5 KB
src/extractor.py             ~145      5.2 KB  ⭐ Core
src/pipeline.py              ~165      6.1 KB  ⭐ Core
main.py                       ~50      1.8 KB
README.md                    ~400     15.0 KB
docs/GIT_WORKFLOW.md         ~500     18.0 KB
─────────────────────────────────────────────
TOTAL                       ~1435     ~52 KB
```

## Módulos por Responsabilidade

```
┌─────────────────────────────────────────────────┐
│           CAMADA DE APLICAÇÃO                    │
│                  main.py                         │
│  • Interface CLI                                 │
│  • Orquestra execução                            │
└────────────────┬────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────┐
│          CAMADA DE NEGÓCIO                       │
│               pipeline.py                        │
│  • Lógica do pipeline                            │
│  • Processamento paralelo                        │
│  • Consolidação de resultados                    │
└────────────────┬────────────────────────────────┘
                 │
    ┌────────────┼────────────┐
    │            │            │
┌───▼───────┐ ┌─▼────────┐ ┌─▼──────────────────┐
│CAMADA HTTP│ │ CAMADA   │ │  CAMADA DE         │
│           │ │ DE       │ │  PROCESSAMENTO     │
│session_   │ │ DADOS    │ │                    │
│manager.py │ │          │ │  extractor.py      │
│           │ │ auth.py  │ │  • Download        │
│• Sessões  │ │ • Login  │ │  • Calamine ⭐      │
│• Retry    │ │ • CSRF   │ │  • DataFrame       │
│• Headers  │ │          │ │                    │
└───────────┘ └──────────┘ └────────────────────┘
```

## Checklist de Validação

Antes de fazer o primeiro commit, verifique:

```
CONFIGURAÇÃO
├─ [ ] .env criado e configurado
├─ [ ] .env NÃO aparece em git status
├─ [ ] requirements.txt completo
└─ [ ] config/settings.py valida corretamente

CÓDIGO
├─ [ ] Todas as credenciais via environment
├─ [ ] Sem URLs reais hardcoded
├─ [ ] Sem IDs reais hardcoded
└─ [ ] Código testado e funcionando

DOCUMENTAÇÃO
├─ [ ] README.md revisado
├─ [ ] Comentários em inglês (código internacional)
├─ [ ] Docstrings em todas as funções
└─ [ ] docs/ completos

SEGURANÇA
├─ [ ] .gitignore protege .env
├─ [ ] SECURITY.md presente
├─ [ ] Nenhum secret no histórico
└─ [ ] git log não mostra dados sensíveis

GIT
├─ [ ] Repositório criado no GitHub
├─ [ ] git init executado
├─ [ ] Commits organizados
└─ [ ] Remote configurado
```

## Próximos Passos

```
1. ✅ Código refatorado e modularizado
2. ✅ Documentação completa criada
3. ⏭️  VOCÊ ESTÁ AQUI
4. ⬜ Configurar .env
5. ⬜ Testar execução
6. ⬜ Seguir COMANDOS_GIT.sh
7. ⬜ Push para GitHub
8. ⬜ Adicionar LICENSE
9. ⬜ Compartilhar no LinkedIn! 🎉
```

---

**Dica**: Imprima este arquivo e use como referência visual durante o processo!
