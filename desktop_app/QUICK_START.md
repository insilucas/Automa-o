# 🚀 Início Rápido - GUI PySide6

## Instalação em 3 passos

### 1. Instalar dependências
```bash
cd desktop_app
pip install -r requirements.txt
```

Isso instalará:
- PySide6 (GUI Qt6)
- pandas, openpyxl, pyyaml (motor Python)

### 2. Executar a aplicação
```bash
python MainWindow.py
```

Ou no Windows:
```bash
run_pyside.bat
```

### 3. Usar a interface

1. **Selecione Excel** - `Ctrl+O` ou botão "Selecionar"
2. **Preencha CNPJ Filial** (obrigatório)
3. **Configure CNPJ Indústria** (se usar VENDAS)
4. **Escolha layouts** desejados
5. **Valide** (`F5`) ou **Gere** (`F9`)

## 🎨 Primeira execução

- A interface abrirá em **tema claro** por padrão
- RELCLI vem marcado automaticamente
- Campos são validados em tempo real
- Configure e clique em "Gerar TXT"

## ⌨️ Atalhos úteis

- `Ctrl+O` - Selecionar Excel
- `F5` - Validar dados
- `F9` - Gerar TXT
- Toggle tema - Botão na status bar

## 📦 Criar executável

```bash
python build.py
```

O `.exe` será gerado em `dist/ExcelParaNeogrid.exe`

---

**Dúvidas?** Consulte `README_GUI.md` para documentação completa.

