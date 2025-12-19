# Guia de Git: Commits e Branches

Este documento descreve como subir o projeto para o GitHub seguindo boas práticas profissionais.

## Preparação Inicial

### 1. Verificar Arquivos Sensíveis

Antes de qualquer commit, garanta que dados sensíveis estão protegidos:

```bash
# Verifique se o .gitignore está correto
cat .gitignore

# Certifique-se de que .env NÃO será commitado
git status

# Se .env aparecer, adicione ao .gitignore imediatamente
echo ".env" >> .gitignore
```

### 2. Criar Repositório no GitHub

1. Acesse [GitHub](https://github.com)
2. Clique em "New Repository"
3. Nome sugerido: `excel-extraction-pipeline` ou `calamine-data-pipeline`
4. Descrição: "High-performance web scraping pipeline with Calamine Excel processing"
5. **NÃO** inicialize com README (já temos um)
6. Escolha licença: MIT (recomendado para portfólio)
7. Clique em "Create repository"

## Estratégia de Branches

Vamos usar um fluxo simplificado mas profissional:

```
main (produção)
  └── develop (integração)
      ├── feature/estrutura-inicial
      ├── feature/modulo-auth
      ├── feature/modulo-extractor
      └── feature/documentacao
```

### Convenções de Branch

| Tipo | Prefixo | Exemplo | Uso |
|------|---------|---------|-----|
| Feature | `feature/` | `feature/auth-module` | Nova funcionalidade |
| Bugfix | `fix/` | `fix/csrf-token` | Correção de bug |
| Docs | `docs/` | `docs/readme` | Documentação |
| Refactor | `refactor/` | `refactor/session-manager` | Refatoração |
| Chore | `chore/` | `chore/dependencies` | Manutenção |

## Convenções de Commit

Seguir o padrão **Conventional Commits**:

```
<tipo>(<escopo>): <descrição curta>

<corpo (opcional)>

<rodapé (opcional)>
```

### Tipos de Commit

| Tipo | Uso | Exemplo |
|------|-----|---------|
| `feat` | Nova feature | `feat(extractor): add Calamine Excel processing` |
| `fix` | Correção de bug | `fix(auth): handle missing CSRF token` |
| `docs` | Documentação | `docs(readme): add architecture diagram` |
| `refactor` | Refatoração | `refactor(pipeline): extract session management` |
| `test` | Testes | `test(extractor): add unit tests for download` |
| `chore` | Manutenção | `chore: update dependencies` |
| `perf` | Performance | `perf(extractor): optimize parallel processing` |
| `style` | Formatação | `style: apply black formatter` |

### Exemplos de Bons Commits

```bash
# Commit simples
git commit -m "feat(auth): implement CSRF token extraction"

# Commit com corpo
git commit -m "feat(extractor): add Calamine engine for Excel processing

- Replace openpyxl with python-calamine
- Add support for corrupted spreadsheets
- Improve processing speed by 10x"

# Commit com breaking change
git commit -m "refactor(pipeline)!: change function signature

BREAKING CHANGE: executar_pipeline now requires 'timeout' parameter"
```

## Workflow Completo: Passo a Passo

### Fase 1: Setup Inicial

```bash
# 1. Inicializar repositório Git
git init

# 2. Criar arquivo .env a partir do exemplo (e configurar)
cp .env.example .env
# Edite .env com suas credenciais (NÃO SERÁ COMMITADO)

# 3. Criar branch develop
git checkout -b develop
```

### Fase 2: Commits Organizados

#### Commit 1: Estrutura e Configuração

```bash
# Criar branch
git checkout -b feature/estrutura-inicial

# Adicionar arquivos
git add .gitignore .env.example requirements.txt
git add config/ data/.gitkeep

# Commit
git commit -m "chore: setup project structure and dependencies

- Add .gitignore with security rules
- Add .env.example template
- Add requirements.txt with Calamine
- Add config directory structure"
```

#### Commit 2: Módulo de Autenticação

```bash
# Adicionar arquivos
git add src/auth.py src/session_manager.py

# Commit
git commit -m "feat(auth): implement authentication module

- Add login function with CSRF token extraction
- Add session manager with retry strategy
- Add robust error handling
- Configure realistic browser headers"
```

#### Commit 3: Módulo de Extração

```bash
# Adicionar arquivo
git add src/extractor.py

# Commit
git commit -m "feat(extractor): implement Excel extraction with Calamine

- Add report download with filter simulation
- Integrate python-calamine for Excel processing
- Support for corrupted/damaged spreadsheets
- Add detailed logging per store"
```

#### Commit 4: Pipeline Paralelo

```bash
# Adicionar arquivo
git add src/pipeline.py src/__init__.py

# Commit
git commit -m "feat(pipeline): implement parallel processing pipeline

- Add ThreadPoolExecutor for concurrent extraction
- Implement cookie sharing across threads
- Add result consolidation
- Add execution metrics logging"
```

#### Commit 5: Script Principal

```bash
# Adicionar arquivo
git add main.py

# Commit
git commit -m "feat: add main execution script

- Add CLI interface for pipeline
- Add result export to Excel
- Add summary statistics display"
```

#### Commit 6: Documentação

```bash
# Adicionar arquivos
git add README.md docs/

# Commit
git commit -m "docs: add comprehensive documentation

- Add detailed README with architecture
- Add Calamine performance comparison
- Add troubleshooting guide
- Add Git workflow documentation"
```

### Fase 3: Merge para Develop

```bash
# Voltar para develop
git checkout develop

# Merge da feature (fast-forward)
git merge feature/estrutura-inicial
git merge feature/modulo-auth  # Se tiver criado branches separadas
# ... outros merges

# Ou se fez tudo em uma branch:
git merge feature/estrutura-inicial
```

### Fase 4: Push para GitHub

```bash
# Adicionar remote (substitua com sua URL)
git remote add origin https://github.com/seu-usuario/excel-extraction-pipeline.git

# Push da branch develop
git push -u origin develop

# Criar e push da main (se quiser manter develop separada)
git checkout -b main
git push -u origin main
```

## Estratégias Alternativas

### Opção A: Commits Atômicos (Recomendado para Portfólio)

Mostre sua evolução de pensamento:

```bash
git checkout -b develop

# 1. Configuração
git add .gitignore .env.example
git commit -m "chore: add gitignore and env template"

git add requirements.txt
git commit -m "chore: add dependencies with Calamine"

# 2. Estrutura
git add config/
git commit -m "feat(config): add settings module with env loading"

# 3. Camada de Sessão
git add src/session_manager.py
git commit -m "feat(session): add HTTP session manager with retry"

# 4. Autenticação
git add src/auth.py
git commit -m "feat(auth): add login with CSRF extraction"

# 5. Extração
git add src/extractor.py
git commit -m "feat(extractor): add Excel download with Calamine"

# 6. Pipeline
git add src/pipeline.py src/__init__.py
git commit -m "feat(pipeline): add parallel processing orchestrator"

# 7. Main
git add main.py
git commit -m "feat: add main CLI script"

# 8. Docs
git add README.md
git commit -m "docs: add comprehensive README"

git add docs/
git commit -m "docs: add Git workflow guide"
```

### Opção B: Commits por Camada (Mais Profissional)

```bash
# Camada de infraestrutura
git add .gitignore .env.example requirements.txt config/
git commit -m "chore: setup project infrastructure

- Add dependency management
- Add configuration system
- Add environment template"

# Camada de comunicação
git add src/session_manager.py src/auth.py
git commit -m "feat(http): implement HTTP layer with authentication

- Add session manager with retry policy
- Add login with CSRF handling
- Add realistic browser simulation"

# Camada de negócio
git add src/extractor.py src/pipeline.py src/__init__.py
git commit -m "feat(core): implement data extraction pipeline

- Add Excel extraction with Calamine
- Add parallel processing with ThreadPool
- Add result consolidation"

# Camada de aplicação
git add main.py
git commit -m "feat(app): add CLI application"

# Documentação
git add README.md docs/
git commit -m "docs: add complete project documentation"
```

### Opção C: Squash no Final (Mais Limpo)

Se você fez muitos commits pequenos durante o desenvolvimento:

```bash
# Trabalhe livremente com commits frequentes
git add .
git commit -m "wip: working on auth"

git add .
git commit -m "wip: fix bug"

# ... muitos commits ...

# Antes do push, faça squash interativo
git rebase -i HEAD~10  # Últimos 10 commits

# No editor, mude 'pick' para 'squash' (ou 's') nos commits que quer juntar
# Mantenha 'pick' no primeiro commit de cada grupo lógico

# Resultado: histórico limpo e profissional
```

## Tags e Releases

Após o primeiro push bem-sucedido:

```bash
# Criar tag para primeira versão
git tag -a v1.0.0 -m "Initial release: Calamine extraction pipeline

Features:
- Web authentication with CSRF
- Parallel data extraction
- Calamine Excel processing
- Robust error handling"

# Push da tag
git push origin v1.0.0
```

## Comandos Úteis

```bash
# Ver histórico de commits
git log --oneline --graph --all

# Ver mudanças não commitadas
git diff

# Ver mudanças em staged
git diff --staged

# Desfazer último commit (mantém alterações)
git reset --soft HEAD~1

# Desfazer alterações em arquivo
git checkout -- arquivo.py

# Ver branches
git branch -a

# Deletar branch local
git branch -d feature/nome

# Deletar branch remota
git push origin --delete feature/nome
```

## Checklist Pré-Push

Antes de fazer push, verifique:

- [ ] `.env` NÃO está sendo commitado
- [ ] Não há URLs reais no código
- [ ] Não há credenciais hardcoded
- [ ] README está atualizado
- [ ] requirements.txt está completo
- [ ] Código está funcionando
- [ ] Commits seguem convenção
- [ ] Mensagens de commit são claras

## Exemplo Completo: Do Zero ao Push

```bash
# Setup
git init
git checkout -b develop
cp .env.example .env

# Commits organizados
git add .gitignore .env.example requirements.txt config/ data/
git commit -m "chore: initialize project structure"

git add src/session_manager.py src/auth.py
git commit -m "feat(http): add session management and authentication"

git add src/extractor.py src/pipeline.py src/__init__.py
git commit -m "feat(core): add extraction pipeline with Calamine"

git add main.py
git commit -m "feat: add main execution script"

git add README.md docs/
git commit -m "docs: add comprehensive documentation"

# Criar main branch
git checkout -b main

# Conectar ao GitHub
git remote add origin https://github.com/seu-usuario/repo.git

# Push
git push -u origin main
git push -u origin develop

# Tag
git tag -a v1.0.0 -m "Initial release"
git push origin v1.0.0
```

## Boas Práticas

1. **Sempre** revise com `git diff` antes de `git add`
2. **Nunca** commit arquivos sensíveis
3. **Prefira** commits pequenos e atômicos
4. **Escreva** mensagens de commit claras (em inglês para projetos open-source)
5. **Use** branches para features isoladas
6. **Faça** push regularmente para backup
7. **Revise** o histórico antes de tornar público

## Recursos Adicionais

- [Conventional Commits](https://www.conventionalcommits.org/)
- [Git Flow](https://nvie.com/posts/a-successful-git-branching-model/)
- [Semantic Versioning](https://semver.org/)
