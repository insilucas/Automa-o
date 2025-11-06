# 📝 Histórico de Alterações

## Versão 2.0 - Desktop Profissional (05/11/2024)

### ✨ Novidades

- **Interface completamente redesenhada** com PySide6 (Qt6)
- **Design moderno e profissional** com temas claro/escuro
- **Cards organizados** com animações e hover effects
- **Painel de logs lateral** com classificação por tipo (info/warning/error)
- **Validação em tempo real** dos campos
- **Atalhos de teclado** para todas as ações principais
- **Persistência de configurações** (último arquivo, CNPJs, layouts)
- **High-DPI support** para telas de alta resolução

### 🔧 Melhorias Técnicas

- Migração de `python` para `py` em todos os scripts
- Tratamento de erros aprimorado com mensagens detalhadas
- Scripts de diagnóstico automático
- Build otimizado com PyInstaller
- Documentação completa de solução de problemas

### 📦 Arquivos Atualizados

- `NeogridApp.py` - Nova aplicação principal
- `styles/light.qss` - Tema claro profissional
- `styles/dark.qss` - Tema escuro moderno
- `run.bat` - Atualizado para usar `py`
- `diagnostico.bat` - Script de diagnóstico automático
- `build.py` - Atualizado para usar `py -m PyInstaller`
- `test_gui.py` - Teste rápido de PySide6
- `LEIA-ME.txt` - Instruções atualizadas
- `requirements.txt` - Dependências atualizadas

### 📚 Documentação

- `README.md` - Documentação principal atualizada
- `SOLUCAO_PROBLEMAS.md` - Guia completo de troubleshooting
- `CHANGELOG.md` - Este arquivo

### 🗑️ Arquivos Removidos

- Versão web (React + Node.js) completamente removida
- Scripts batch antigos (`gerar.bat`, `validar.bat`, etc.)
- Documentações obsoletas
- Versões antigas da GUI (CustomTkinter, MainWindow.py)

---

## Versão 1.0 - Web (Legado)

### Funcionalidades

- Interface web com React + Vite
- Backend Node.js + Express
- Motor Python para geração de TXT
- Suporte para 5 layouts Neogrid
- LGPD compliance
- Validação de campos

**Nota**: Esta versão foi descontinuada em favor da versão desktop.

---

## Roadmap Futuro

### Planejado para v2.1

- [ ] Suporte a múltiplos arquivos Excel em batch
- [ ] Preview dos TXT antes de gerar
- [ ] Histórico de gerações
- [ ] Exportar logs em arquivo
- [ ] Configurações avançadas (encoding, delimitador)
- [ ] Modo compacto da interface
- [ ] Temas personalizáveis

### Planejado para v2.2

- [ ] Validação contra schema Neogrid oficial
- [ ] Relatório de erros detalhado em PDF
- [ ] Integração com FTP/SFTP para envio automático
- [ ] Agendamento de gerações
- [ ] API REST local para automação

### Ideias Futuras

- [ ] Suporte a Linux e macOS
- [ ] Plugin para Excel (geração direto da planilha)
- [ ] Dashboard com estatísticas
- [ ] Backup automático de configurações
- [ ] Modo offline completo com cache

---

**Última atualização**: 05/11/2024  
**Versão atual**: 2.0  
**Status**: Estável ✅

