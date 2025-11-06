# 🚀 Guia: Subir Projeto para o GitHub

Este guia vai te ajudar a publicar o projeto no GitHub passo a passo.

---

## 📋 Pré-requisitos

1. **Conta no GitHub** (se não tiver, crie em: https://github.com)
2. **Git instalado** (verifique com: `git --version`)
3. **Projeto limpo** (sem arquivos temporários)

---

## 🔧 Passo 1: Preparar o Repositório Local

### 1.1 Inicializar Git (se ainda não foi feito)

```powershell
cd "C:\Users\estoq\Projeto Automação"
git init
```

### 1.2 Verificar arquivos que serão commitados

```powershell
git status
```

### 1.3 Adicionar todos os arquivos (exceto os ignorados pelo .gitignore)

```powershell
git add .
```

### 1.4 Fazer o primeiro commit

```powershell
git commit -m "🎉 Versão inicial: Aplicação Desktop Excel para Neogrid

- Interface moderna com PySide6
- Motor de conversão preservado
- Suporte a 5 layouts (RELCLI, RELEST, RELPRO, RELVEN, VENDAS)
- Temas claro/escuro
- LGPD compliance
- Logs em tempo real"
```

---

## 🌐 Passo 2: Criar Repositório no GitHub

### 2.1 Criar novo repositório

1. Acesse: https://github.com/new
2. **Nome do repositório**: `excel-para-neogrid` (ou outro nome de sua preferência)
3. **Descrição**: `Aplicação desktop profissional para conversão de planilhas Excel em arquivos TXT no formato Neogrid`
4. **Visibilidade**: 
   - ✅ **Público** (qualquer um pode ver)
   - 🔒 **Privado** (apenas você e colaboradores)
5. **NÃO marque**:
   - ❌ "Add a README file" (já temos)
   - ❌ "Add .gitignore" (já temos)
   - ❌ "Choose a license" (opcional)
6. Clique em **"Create repository"**

### 2.2 Copiar a URL do repositório

Após criar, o GitHub vai mostrar uma URL como:
```
https://github.com/SEU_USUARIO/excel-para-neogrid.git
```

**Copie essa URL!** Você vai precisar dela no próximo passo.

---

## 📤 Passo 3: Conectar e Fazer Push

### 3.1 Adicionar o repositório remoto

```powershell
git remote add origin https://github.com/SEU_USUARIO/excel-para-neogrid.git
```

**⚠️ IMPORTANTE**: Substitua `SEU_USUARIO` pelo seu usuário do GitHub!

### 3.2 Renomear branch principal (se necessário)

```powershell
git branch -M main
```

### 3.3 Fazer o push inicial

```powershell
git push -u origin main
```

**🔐 Autenticação**: 
- Se pedir usuário/senha, use seu **token de acesso pessoal** (não a senha do GitHub)
- Para criar um token: https://github.com/settings/tokens
- Ou use **GitHub Desktop** para facilitar

---

## ✅ Passo 4: Verificar

1. Acesse seu repositório no GitHub
2. Verifique se todos os arquivos apareceram
3. Confira se o README.md está formatado corretamente

---

## 🔄 Atualizações Futuras

Sempre que fizer alterações:

```powershell
# 1. Ver o que mudou
git status

# 2. Adicionar mudanças
git add .

# 3. Fazer commit
git commit -m "Descrição das mudanças"

# 4. Enviar para o GitHub
git push
```

---

## 🎯 Comandos Rápidos (Resumo)

```powershell
# Inicializar (só na primeira vez)
git init
git add .
git commit -m "Versão inicial"

# Conectar ao GitHub (só na primeira vez)
git remote add origin https://github.com/SEU_USUARIO/excel-para-neogrid.git
git branch -M main
git push -u origin main

# Atualizações futuras
git add .
git commit -m "Descrição"
git push
```

---

## 🐛 Problemas Comuns

### Erro: "remote origin already exists"

```powershell
git remote remove origin
git remote add origin https://github.com/SEU_USUARIO/excel-para-neogrid.git
```

### Erro: "authentication failed"

1. Crie um **Personal Access Token** em: https://github.com/settings/tokens
2. Use o token como senha (não a senha do GitHub)

### Erro: "branch 'main' has no upstream branch"

```powershell
git push -u origin main
```

### Arquivos grandes (PDF, Excel)

Se o PDF ou planilhas de teste forem muito grandes:

1. Adicione ao `.gitignore`:
   ```
   *.pdf
   test/*.xlsx
   ```

2. Ou use **Git LFS** para arquivos grandes:
   ```powershell
   git lfs install
   git lfs track "*.pdf"
   git add .gitattributes
   ```

---

## 📝 Dicas

- ✅ **Commits descritivos**: Use mensagens claras sobre o que mudou
- ✅ **Commits frequentes**: Faça commits pequenos e frequentes
- ✅ **README atualizado**: Mantenha a documentação sempre atualizada
- ✅ **Tags de versão**: Use tags para marcar versões importantes:
  ```powershell
  git tag -a v2.0.0 -m "Versão 2.0.0 - Interface Desktop"
  git push origin v2.0.0
  ```

---

## 🎉 Pronto!

Seu projeto está no GitHub! 🚀

**Próximos passos sugeridos**:
- Adicionar **badges** no README
- Configurar **GitHub Actions** para CI/CD
- Adicionar **issues** e **milestones**
- Criar **releases** para versões estáveis

---

**Dúvidas?** Consulte a documentação oficial: https://docs.github.com

