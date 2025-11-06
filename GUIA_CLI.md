# 📖 Guia de Uso da CLI - Excel para Neogrid

## 🚀 Preparação

### 1. Ativar o ambiente virtual Python

**Windows (PowerShell):**
```powershell
.venv\Scripts\activate
```

**Windows (CMD):**
```cmd
.venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
source .venv/bin/activate
```

Após ativar, você verá `(.venv)` no início da linha do terminal.

---

## 📋 Parâmetros da CLI

### Parâmetros Obrigatórios

- `--excel`: Caminho para o arquivo Excel (ex: `"minha_planilha.xlsx"`)
- `--out`: Pasta onde os TXT serão gerados (ex: `"out"`)
- `--cnpj-filial`: CNPJ da Filial (ex: `12345678901234`)
- `--layouts`: Lista de layouts separados por vírgula (ex: `RELCLI,RELEST`)

### Parâmetros Opcionais

- `--cnpj-ind`: CNPJ da Indústria (necessário para VENDAS)
- `--periodo-inicio`: Data início no formato `AAAAMMDD` (ex: `20241201`)
- `--periodo-fim`: Data fim no formato `AAAAMMDD` (ex: `20241231`)

### Modos de Operação

- `--validate`: Apenas valida os dados (não gera arquivos)
- `--generate`: Gera os arquivos TXT

---

## 💡 Exemplos Práticos

### Exemplo 1: Validar um único layout (RELCLI)

```bash
py engine/excel2neogrid.py --validate --excel "minha_planilha.xlsx" --out "out" --layouts RELCLI --cnpj-filial 12345678901234
```

**O que faz:**
- Carrega a planilha Excel
- Valida se todas as colunas necessárias existem
- Verifica se os dados estão no formato correto
- **NÃO gera arquivos** (apenas valida)

**Saída esperada:**
```
=== VALIDAÇÃO ===
[OK] Excel carregado: 10 linhas

Validando layout: RELCLI
  [OK] Colunas obrigatórias encontradas

=== RESULTADO DA VALIDAÇÃO ===
[OK] Validação concluída sem erros
```

---

### Exemplo 2: Gerar arquivo RELCLI

```bash
py engine/excel2neogrid.py --generate --excel "clientes.xlsx" --out "out" --layouts RELCLI --cnpj-filial 12345678901234
```

**O que faz:**
- Processa a planilha `clientes.xlsx`
- Gera o arquivo `RELCLI_12345678901234_AAAAMMDDHHMMSS.txt` na pasta `out`

---

### Exemplo 3: Gerar múltiplos layouts

```bash
py engine/excel2neogrid.py --generate --excel "dados.xlsx" --out "out" --layouts RELCLI,RELEST,RELPRO --cnpj-filial 12345678901234
```

**O que faz:**
- Gera 3 arquivos TXT diferentes na pasta `out`:
  - `RELCLI_12345678901234_AAAAMMDDHHMMSS.txt`
  - `RELEST_12345678901234_AAAAMMDDHHMMSS.txt`
  - `RELPRO_12345678901234_AAAAMMDDHHMMSS.txt`

---

### Exemplo 4: Gerar layout VENDAS (requer CNPJ Indústria)

```bash
py engine/excel2neogrid.py --generate --excel "vendas.xlsx" --out "out" --layouts VENDAS --cnpj-ind 03887830009046 --cnpj-filial 12345678901234
```

**O que faz:**
- Gera o arquivo `VENDAS_03887830009046_12345678901234_AAAAMMDDHHMMSS.txt`
- Note que VENDAS precisa do CNPJ da Indústria

---

### Exemplo 5: Gerar com período (para RELEST/VENDAS)

```bash
py engine/excel2neogrid.py --generate --excel "dados.xlsx" --out "out" --layouts RELEST,VENDAS --cnpj-ind 03887830009046 --cnpj-filial 12345678901234 --periodo-inicio 20241201 --periodo-fim 20241231
```

**O que faz:**
- Filtra os dados pelo período especificado
- Gera apenas os registros dentro do intervalo de datas

---

### Exemplo 6: Validar todos os layouts

```bash
py engine/excel2neogrid.py --validate --excel "completo.xlsx" --out "out" --layouts RELCLI,RELEST,RELPRO,RELVEN,VENDAS --cnpj-ind 03887830009046 --cnpj-filial 12345678901234
```

**O que faz:**
- Valida se a planilha tem todas as colunas necessárias para todos os layouts
- Útil para verificar se a planilha está completa antes de gerar

---

## 🔍 Dicas de Uso

### 1. Sempre valide primeiro

Sempre execute com `--validate` antes de gerar os arquivos finais:

```bash
# 1. Validar primeiro
py engine/excel2neogrid.py --validate --excel "planilha.xlsx" --out "out" --layouts RELCLI --cnpj-filial 12345678901234

# 2. Se validar OK, então gerar
py engine/excel2neogrid.py --generate --excel "planilha.xlsx" --out "out" --layouts RELCLI --cnpj-filial 12345678901234
```

### 2. Use caminhos absolutos se necessário

```bash
py engine/excel2neogrid.py --generate --excel "C:\Users\seu_usuario\Documentos\planilha.xlsx" --out "C:\saida" --layouts RELCLI --cnpj-filial 12345678901234
```

### 3. Layouts disponíveis

- `RELCLI` - Relatório de Clientes
- `RELEST` - Relatório de Estabelecimentos  
- `RELPRO` - Relatório de Produtos
- `RELVEN` - Relatório de Vendedores
- `VENDAS` - Relatório de Vendas

### 4. Formato do CNPJ

O CNPJ deve ser informado **sem formatação** (apenas números):
- ✅ Correto: `12345678901234`
- ❌ Errado: `12.345.678/0001-34`

### 5. Formato das datas

As datas devem estar no formato `AAAAMMDD`:
- ✅ Correto: `20241215` (15 de dezembro de 2024)
- ❌ Errado: `15/12/2024` ou `2024-12-15`

---

## ⚠️ Resolução de Problemas

### Erro: "Arquivo Excel não encontrado"

**Problema:** O caminho do arquivo está incorreto.

**Solução:** 
- Verifique se o caminho está correto
- Use aspas se o caminho tiver espaços: `"C:\Meus Documentos\planilha.xlsx"`
- Use caminho relativo: `"../planilha.xlsx"`

### Erro: "Colunas obrigatórias ausentes"

**Problema:** A planilha não tem todas as colunas necessárias para o layout.

**Solução:**
- Verifique o arquivo YAML em `engine/rules/` para ver quais colunas são necessárias
- Ajuste os nomes das colunas na planilha para corresponder ao YAML
- Ou ajuste o arquivo YAML para corresponder aos nomes das suas colunas

### Erro: "CNPJ Filial não informado"

**Problema:** O parâmetro `--cnpj-filial` é obrigatório.

**Solução:** Sempre informe o CNPJ da Filial:
```bash
--cnpj-filial 12345678901234
```

### Erro: "Arquivo de regra não encontrado"

**Problema:** O layout especificado não existe ou está escrito incorretamente.

**Solução:**
- Verifique se o layout está correto: `RELCLI`, `RELEST`, `RELPRO`, `RELVEN`, `VENDAS`
- Verifique se o arquivo existe em `engine/rules/`

---

## 📝 Exemplo Completo - Fluxo de Trabalho

```bash
# 1. Ativar ambiente virtual
.venv\Scripts\activate

# 2. Validar planilha
py engine/excel2neogrid.py --validate --excel "dados.xlsx" --out "out" --layouts RELCLI,RELEST --cnpj-filial 12345678901234

# 3. Se validação OK, gerar arquivos
py engine/excel2neogrid.py --generate --excel "dados.xlsx" --out "out" --layouts RELCLI,RELEST --cnpj-filial 12345678901234

# 4. Verificar arquivos gerados
dir out\*.txt
```

---

## 🎯 Próximos Passos

1. **Teste com sua planilha real** - Use os exemplos acima adaptando para seus arquivos
2. **Ajuste os arquivos YAML** - Em `engine/rules/` se necessário para corresponder às suas colunas
3. **Use a GUI** - Para uma interface mais amigável, acesse `http://localhost:3001`

