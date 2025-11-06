# Excel para Neogrid — Conversor Desktop Profissional

Aplicação desktop moderna e profissional para conversão de planilhas Excel em arquivos TXT no formato Neogrid oficial.

<div align="center">

![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-green.svg)
![PySide6](https://img.shields.io/badge/GUI-PySide6-orange.svg)
![Status](https://img.shields.io/badge/status-production-success.svg)

</div>

## ✨ Características

- 🎨 **Interface Moderna**: Design corporativo profissional com PySide6
- 🌓 **Temas Claro/Escuro**: Alternância suave entre temas
- ⚡ **Processamento Assíncrono**: Não trava durante a execução
- 💾 **Persistência de Sessão**: Salva e restaura configurações automaticamente
- 📊 **Logs em Tempo Real**: Acompanhe o processamento passo a passo
- ✅ **Validação Inteligente**: Feedback visual em tempo real
- 🎯 **LGPD Compliance**: Mascaramento automático de dados sensíveis

## 🏗️ Estrutura do Projeto

```
Projeto Automação/
├── desktop_app/              # 🖥️ Aplicação Desktop
│   ├── NeogridApp.py        # Interface gráfica principal (PySide6)
│   ├── styles/               # Estilos QSS (temas claro/escuro)
│   │   ├── light.qss
│   │   └── dark.qss
│   ├── requirements.txt      # Dependências Python
│   ├── build.py             # Script para gerar executável
│   └── run.bat              # Execução rápida (Windows)
│
├── engine/                   # ⚙️ Motor de Conversão (Preservado)
│   ├── excel2neogrid.py     # Motor Python principal
│   ├── requirements.txt
│   └── rules/               # Regras YAML por layout
│       ├── relcli.yaml      # Cadastro de clientes
│       ├── relest.yaml      # Estabelecimentos
│       ├── relpro.yaml      # Produtos
│       ├── relven.yaml      # Vendedores
│       └── vendas.yaml      # Notas fiscais
│
├── out/                      # 📁 Arquivos TXT gerados
├── test/                     # 🧪 Planilhas de teste
└── README.md                 # Este arquivo
```

## 🚀 Início Rápido

### Pré-requisitos

- Python 3.8 ou superior
- Windows 10/11 (ou Linux/macOS para desenvolvimento)

### Instalação

1. **Clone ou baixe o projeto**
   ```bash
   cd "Projeto Automação"
   ```

2. **Instale as dependências**
   ```bash
   cd desktop_app
   pip install -r requirements.txt
   ```

3. **Execute a aplicação**
   
   **Windows:**
   ```bash
   run.bat
   ```
   
   **Ou diretamente:**
   ```bash
   py NeogridApp.py
   ```

## 💻 Uso da Aplicação

### Interface Intuitiva

1. **📊 Selecione o arquivo Excel** (`Ctrl+O`)
   - Formatos suportados: `.xlsx`, `.xls`
   - A planilha deve conter colunas conforme especificações Neogrid

2. **🏢 Informe os CNPJs**
   - **CNPJ Filial**: Obrigatório (14 dígitos)
   - **CNPJ Indústria**: Necessário apenas para layout VENDAS

3. **📅 Configure o período** (opcional)
   - Formato: `AAAAMMDD` (ex: 20241201)
   - Usado para filtros de data em alguns layouts

4. **📋 Selecione os layouts**
   - **RELCLI**: Cadastro de clientes (LGPD aplicado)
   - **RELEST**: Estabelecimentos consolidados
   - **RELPRO**: Catálogo de produtos
   - **RELVEN**: Equipe de vendas
   - **VENDAS**: Notas fiscais e itens

5. **✅ Valide** (`F5`) ou **🚀 Gere** (`F9`)
   - Validação verifica dados sem gerar arquivos
   - Geração cria os TXT na pasta de saída

### Atalhos de Teclado

| Atalho | Ação |
|--------|------|
| `Ctrl+O` | Selecionar arquivo Excel |
| `F5` | Validar dados |
| `F9` | Gerar arquivos TXT |
| `Ctrl+L` | Limpar logs |
| Botão 🌙/☀️ | Alternar tema |

## 📋 Layouts Suportados

### RELCLI - Cadastro de Clientes
- Endereços completos formatados
- LGPD: CPF mascarado como "Pessoa Física"
- Telefones com máscara preservada

### RELEST - Estabelecimentos
- Dados consolidados para integração
- Padronização de endereços

### RELPRO - Catálogo de Produtos
- Códigos e EAN normalizados
- Preços formatados (10.02 e 10.05)

### RELVEN - Equipe de Vendas
- CPF sanitizado conforme LGPD
- Contatos validados

### VENDAS - Notas Fiscais
- Cabeçalho (registro 02) + Itens (registro 03)
- Elo 02↔03 validado
- Totais conferidos

## 📦 Gerar Executável

Para criar um `.exe` standalone:

```bash
cd desktop_app
py build.py
```

O executável será gerado em `dist/ExcelParaNeogrid.exe` (~50-100 MB)

## 🎨 Temas

A aplicação suporta dois temas profissionais:

- **Tema Claro**: Design clean e moderno
- **Tema Escuro**: Ideal para uso prolongado

Alterne clicando no botão 🌙/☀️ no header

## 🔧 Configurações Avançadas

### Persistência de Dados

A aplicação salva automaticamente:
- Último arquivo Excel usado
- CNPJs configurados
- Período informado
- Layouts selecionados
- Tema preferido

### Logs e Auditoria

Todos os logs são exibidos em tempo real no painel lateral:
- 🟢 Sucesso em verde
- 🟡 Avisos em amarelo
- 🔴 Erros em vermelho

## ⚙️ Motor Python (Engine)

O motor de conversão permanece intacto e pode ser usado via CLI:

```bash
python engine/excel2neogrid.py --help
```

### Exemplo de uso CLI

```bash
python engine/excel2neogrid.py \
  --excel "planilha.xlsx" \
  --out "./out" \
  --cnpj-filial "12345678901234" \
  --cnpj-ind "03887830009046" \
  --layouts "RELCLI,RELEST" \
  --generate
```

## 📝 Especificações Técnicas

### Formatos de Saída

- **Delimitador**: Pipe (`|`)
- **Codificação**: ANSI (Latin-1)
- **Fim de linha**: CRLF (`\r\n`)
- **Estrutura**: Registro 01 (header) + blocos 02/03

### Máscaras de Arquivos

- `RELCLI_{CNPJ_FILIAL}_{DATETIME}.txt`
- `RELEST_{CNPJ_FILIAL}_{DATETIME}.txt`
- `RELPRO_{CNPJ_FILIAL}_{DATETIME}.txt`
- `RELVEN_{CNPJ_FILIAL}_{DATETIME}.txt`
- `VENDAS_{CNPJ_INDUSTRIA}_{CNPJ_FILIAL}_{DATETIME}.txt`

## 🐛 Solução de Problemas

### Erro: "No module named 'PySide6'"

```bash
pip install --upgrade PySide6
```

### Erro: "Motor Python não encontrado"

Verifique se a pasta `engine/` está no diretório raiz do projeto.

### Interface não aparece

1. Verifique se há erros no console
2. Tente executar com: `python -u NeogridApp.py`
3. Reinstale as dependências: `pip install -r requirements.txt --force-reinstall`

## 📄 Licença

Este projeto é de uso interno corporativo.

## 🤝 Suporte

Para dúvidas ou problemas:
1. Verifique os logs da aplicação
2. Consulte a documentação dos layouts Neogrid
3. Entre em contato com o suporte técnico

---

<div align="center">

**Desenvolvido com PySide6 (Qt6)** 🚀

Versão 2.0.0 — 2025

</div>
