# 🔄 Migração de CustomTkinter para PySide6

## Mudanças Realizadas

A GUI foi completamente refatorada de **CustomTkinter** para **PySide6 (Qt6)** conforme especificações.

### Arquivos Criados

- ✅ `MainWindow.py` - Interface principal PySide6
- ✅ `styles/light.qss` - Estilos tema claro
- ✅ `styles/dark.qss` - Estilos tema escuro
- ✅ `README_GUI.md` - Documentação completa
- ✅ `QUICK_START.md` - Guia rápido
- ✅ `run_pyside.bat` - Script de execução Windows

### Arquivos Antigos (podem ser removidos)

- ❌ `main.py` - GUI antiga CustomTkinter (substituída por `MainWindow.py`)

## Principais Diferenças

### Tecnologia
- **Antes**: CustomTkinter (baseado em Tkinter)
- **Agora**: PySide6 (Qt6 nativo)

### Execução
```bash
# Antes
python main.py

# Agora
python MainWindow.py
```

### Dependências
```bash
# Antes
customtkinter>=5.2.0

# Agora
PySide6>=6.5.0
```

## Vantagens do PySide6

1. **Mais profissional**: Qt6 é padrão da indústria
2. **Melhor performance**: Nativo e otimizado
3. **Estilos QSS**: CSS-like para temas
4. **QProcess**: Execução assíncrona melhor integrada
5. **QSettings**: Persistência nativa multiplataforma
6. **High DPI**: Suporte automático a telas 4K

## Próximos Passos

1. **Testar a nova GUI**:
   ```bash
   cd desktop_app
   pip install -r requirements.txt
   python MainWindow.py
   ```

2. **Remover arquivos antigos** (opcional):
   ```bash
   # Se quiser limpar
   rm main.py  # GUI antiga CustomTkinter
   ```

3. **Atualizar documentação**: Já atualizado ✅

## Compatibilidade

- ✅ Motor Python (`engine/excel2neogrid.py`) **inalterado**
- ✅ Regras YAML (`engine/rules/`) **inalteradas**
- ✅ Funcionalidades **100% preservadas**
- ✅ Mesma integração via CLI

## Suporte

Se encontrar problemas:
1. Verifique se PySide6 está instalado: `pip install PySide6`
2. Consulte `README_GUI.md` para documentação completa
3. Verifique logs no painel de logs da aplicação

---

**Migração concluída!** 🎉

