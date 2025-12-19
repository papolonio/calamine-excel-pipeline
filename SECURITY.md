# Guia de Segurança

## Informações Sensíveis

Este projeto foi configurado para **NUNCA** expor:

- Credenciais de acesso (email, senha)
- URLs de sistemas internos
- IDs de lojas/empresas
- Tokens de autenticação
- Dados de clientes

## Arquivos Protegidos

O `.gitignore` está configurado para bloquear:

```
.env                 # Credenciais reais
data/*.xlsx          # Planilhas com dados reais
data/*.csv           # CSVs com dados reais
*.log                # Logs que podem conter informações
```

## Como Usar de Forma Segura

### 1. Configure o .env

```bash
# Copie o template
cp .env.example .env

# Edite com SUAS credenciais (NUNCA commite este arquivo)
nano .env  # ou seu editor favorito
```

### 2. Verifique antes de Commit

```bash
# Sempre verifique o que será commitado
git status
git diff --staged

# Se .env aparecer, PARE IMEDIATAMENTE
git reset .env
```

### 3. Nunca Hardcode Credenciais

```python
❌ ERRADO:
EMAIL = "usuario@empresa.com"
SENHA = "senha123"
BASE_URL = "https://sistema-interno.empresa.com"

✅ CORRETO:
EMAIL = os.getenv('API_EMAIL')
SENHA = os.getenv('API_PASSWORD')
BASE_URL = os.getenv('BASE_URL')
```

## Se Você Acidentalmente Commitou Dados Sensíveis

### Opção 1: Commit Ainda Não Foi Pushed

```bash
# Desfazer último commit (mantém alterações)
git reset --soft HEAD~1

# Remover arquivo sensível
git rm --cached .env

# Adicionar ao .gitignore
echo ".env" >> .gitignore

# Refazer commit
git add .gitignore
git commit -m "chore: fix security - remove sensitive file"
```

### Opção 2: Commit Já Foi Pushed

```bash
# 1. Remova imediatamente do repositório remoto
git rm --cached .env
git commit -m "chore: remove sensitive file"
git push

# 2. Limpe o histórico (use com cuidado)
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch .env" \
  --prune-empty --tag-name-filter cat -- --all

# 3. Force push (AVISO: reescreve histórico)
git push origin --force --all

# 4. IMPORTANTE: Mude TODAS as credenciais que estavam no arquivo
#    pois elas agora estão no histórico público do GitHub
```

### Opção 3: Usar BFG Repo-Cleaner (Recomendado)

```bash
# Instale o BFG
# https://rtyley.github.io/bfg-repo-cleaner/

# Remove arquivo do histórico
bfg --delete-files .env

# Limpa histórico
git reflog expire --expire=now --all
git gc --prune=now --aggressive

# Push forçado
git push --force
```

## Melhores Práticas

1. **Revise antes de commit**
   ```bash
   git diff --staged
   ```

2. **Use hooks de pre-commit** (opcional)
   ```bash
   # .git/hooks/pre-commit
   if git diff --cached --name-only | grep -q "\.env$"; then
     echo "ERRO: Tentativa de commit do arquivo .env bloqueada!"
     exit 1
   fi
   ```

3. **Auditoria regular**
   ```bash
   # Verificar se há credenciais no código
   grep -r "password\s*=\s*['\"]" src/
   grep -r "senha\s*=\s*['\"]" src/
   ```

4. **Rotacione credenciais regularmente**
   - Mude senhas a cada 90 dias
   - Use senhas diferentes para dev/prod

## Reportando Vulnerabilidades

Se você encontrar uma vulnerabilidade de segurança neste projeto:

1. **NÃO** abra uma issue pública
2. Envie email para: [seu-email-de-segurança]
3. Inclua detalhes da vulnerabilidade
4. Aguarde resposta antes de divulgar publicamente

## Checklist de Segurança

Antes de tornar o repositório público:

- [ ] `.env` está no `.gitignore`
- [ ] Não há credenciais hardcoded no código
- [ ] URLs reais foram substituídas por exemplos
- [ ] IDs reais foram substituídos por placeholders
- [ ] `git log` não mostra dados sensíveis
- [ ] Planilhas de exemplo não contêm dados reais
- [ ] README não menciona nomes de empresas/produtos
