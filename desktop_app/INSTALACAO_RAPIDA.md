# 🚀 Instalação Rápida - Aplicação Desktop

## Passo a passo para começar

### 1️⃣ Instalar Python (se ainda não tiver)

- Baixe Python 3.8+ de https://www.python.org/downloads/
- Durante a instalação, marque "Add Python to PATH"
- Verifique com: `python --version`

### 2️⃣ Instalar dependências

Abra o terminal/PowerShell na pasta `desktop_app`:

```bash
cd desktop_app
pip install -r requirements.txt
```

Isso instalará:
- `pandas` - Processamento de Excel
- `openpyxl` - Leitura de arquivos .xlsx
- `pyyaml` - Leitura de regras YAML
- `customtkinter` - Interface gráfica moderna

### 3️⃣ Executar a aplicação

```bash
python main.py
```

Ou no Windows, dê duplo clique em `run.bat`

### 4️⃣ Usar a interface

1. **Selecione o arquivo Excel** - Clique em "Selecionar" e escolha sua planilha
2. **Informe CNPJ Filial** - Campo obrigatório (14 dígitos)
3. **CNPJ Indústria** - Necessário apenas para layout VENDAS
4. **Período** (opcional) - Formato AAAAMMDD
5. **Escolha os layouts** - Marque os formatos que deseja gerar
6. **Valide ou gere** - Use "Validar dados" antes de gerar

### 5️⃣ Arquivos gerados

Os arquivos TXT serão salvos na pasta `out/` (padrão) ou na pasta que você configurar.

---

## 🐛 Problemas comuns

### Erro: "CustomTkinter não instalado"

```bash
pip install --upgrade customtkinter
```

### Erro: "No module named 'pandas'"

```bash
pip install pandas openpyxl pyyaml
```

### Erro ao executar no Mac/Linux

A aplicação foi testada principalmente no Windows. No Mac/Linux, você pode precisar ajustar o `open_output_folder()` para usar comandos do sistema.

### Interface muito pequena/grande

Customize o tamanho da janela em `main.py`:
```python
self.geometry("1200x800")  # Ajuste conforme necessário
```

---

## 📦 Criar executável (.exe)

Para distribuir sem precisar instalar Python:

```bash
cd desktop_app
build.bat
```

O executável será gerado em `dist/ExcelParaNeogrid.exe` (tamanho ~50-100 MB)

---

## ✅ Pronto!

Agora você tem uma aplicação desktop funcionando localmente, sem precisar de navegador ou servidor web!

