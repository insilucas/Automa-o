# Excel para Neogrid - Aplicação Desktop

Aplicação desktop nativa para conversão de planilhas Excel em arquivos TXT no formato Neogrid.

## 🚀 Instalação

### Pré-requisitos

- Python 3.8 ou superior
- Windows 10/11 (ou Linux/Mac para desenvolvimento)

### Instalação das dependências

```bash
cd desktop_app
pip install -r requirements.txt
```

## 💻 Executar a aplicação

### Modo desenvolvimento

```bash
python main.py
```

### Criar executável (.exe)

```bash
# Windows
build.bat

# Ou manualmente
pip install pyinstaller
python build.py
```

O executável será gerado em `dist/ExcelParaNeogrid.exe`

## 📋 Como usar

1. **Selecione o arquivo Excel** - Clique em "Selecionar" e escolha sua planilha
2. **Informe os CNPJs** - CNPJ Filial é obrigatório, CNPJ Indústria necessário para VENDAS
3. **Configure o período** (opcional) - Formato AAAAMMDD
4. **Escolha os layouts** - Marque os formatos que deseja gerar
5. **Valide ou gere** - Use "Validar dados" para verificar antes de gerar os TXT

## 🗂️ Estrutura

```
desktop_app/
├── main.py              # Interface gráfica principal
├── requirements.txt     # Dependências Python
├── build.py            # Script de build PyInstaller
├── build.bat          # Script batch para Windows
└── README.md           # Este arquivo

../engine/              # Motor Python (mantido intacto)
├── excel2neogrid.py
└── rules/
    ├── relcli.yaml
    ├── relest.yaml
    ├── relpro.yaml
    ├── relven.yaml
    └── vendas.yaml
```

## ⚙️ Funcionalidades

- ✅ Interface gráfica moderna com CustomTkinter
- ✅ Validação antes de gerar arquivos
- ✅ Logs em tempo real do processamento
- ✅ Seleção de múltiplos layouts
- ✅ Suporte completo ao motor Python existente
- ✅ Geração de executável standalone

## 📝 Notas

- Os arquivos TXT são salvos na pasta `out/` (configurável)
- A aplicação funciona **offline** e não requer servidor web
- O motor Python (`engine/excel2neogrid.py`) permanece intacto e pode ser usado via CLI também

## 🐛 Solução de problemas

**Erro ao importar customtkinter:**
```bash
pip install --upgrade customtkinter
```

**Erro ao executar:**
- Verifique se todas as dependências estão instaladas
- Certifique-se de que o Python está na versão 3.8+

**Executável muito grande:**
- PyInstaller inclui todas as dependências
- Considere usar `--onedir` em vez de `--onefile` para reduzir tamanho

