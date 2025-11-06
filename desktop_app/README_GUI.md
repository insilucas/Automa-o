# Excel para Neogrid - GUI Desktop (PySide6)

Interface gráfica profissional desenvolvida com PySide6 (Qt6) para conversão de planilhas Excel em arquivos TXT no formato Neogrid.

## 🎨 Características da Interface

### Design Profissional
- Layout em cards/seções organizadas
- Tema claro/escuro com toggle
- Validação visual em tempo real
- Logs colapsáveis
- Status bar com informações de processo

### Componentes Principais

#### 1. Arquivo Excel
- Campo somente leitura mostrando o arquivo selecionado
- Botão "Selecionar" para escolher planilha (.xlsx ou .xls)
- **Atalho**: `Ctrl+O`

#### 2. CNPJs
- **CNPJ Indústria**: Obrigatório apenas para layout VENDAS
- **CNPJ Filial**: Campo obrigatório sempre
- Máscara visual automática: `00.000.000/0000-00`
- Apenas dígitos são enviados ao motor Python

#### 3. Período (opcional)
- Data Início e Data Fim
- Formato: `AAAAMMDD` (ex: 20241201)
- Input mask automático para facilitar digitação

#### 4. Pasta de saída
- Campo editável com caminho padrão: `out/`
- Botão "Abrir pasta" abre o explorador
- **Atalho**: `Ctrl+Shift+O`

#### 5. Layouts a gerar
- Checkboxes para seleção múltipla:
  - **RELCLI**: Clientes com LGPD e endereços formatados
  - **RELEST**: Estabelecimentos consolidados
  - **RELPRO**: Catálogo de produtos com EAN e preços
  - **RELVEN**: Equipe de vendas com CPF sanitizado
  - **VENDAS**: Notas fiscais e itens (requer CNPJ Indústria)
- RELCLI vem marcado por padrão

#### 6. Logs do processamento
- Painel colapsável (mostrar/ocultar)
- Exibe saída do motor Python em tempo real
- Fonte monoespaçada (Consolas)
- Auto-scroll para última mensagem

#### 7. Botões de ação
- **✓ Validar** (azul): Valida dados sem gerar arquivos
  - **Atalho**: `F5`
- **▶ Gerar TXT** (verde): Gera arquivos TXT
  - **Atalho**: `F9`
  - Desabilitado até validar campos obrigatórios

#### 8. Status Bar
- Mensagem de estado atual
- Contador de registros
- Barra de progresso (indeterminada durante processamento)
- Toggle tema claro/escuro

## ⌨️ Atalhos de Teclado

| Atalho | Ação |
|--------|------|
| `Ctrl+O` | Selecionar arquivo Excel |
| `Ctrl+Shift+O` | Selecionar pasta de saída |
| `F5` | Validar dados |
| `F9` | Gerar arquivos TXT |

## 🎨 Temas

### Tema Claro (padrão)
- Fundo: `#F5F6F8`
- Cards: `#FFFFFF` com borda `#E6E8EB`
- Botão primário (Gerar): `#2E7D32` (verde)
- Botão secundário (Validar): `#2962FF` (azul)

### Tema Escuro
- Fundo: `#1E1F24`
- Cards: `#2A2C33` com borda `#3A3D45`
- Mesmas cores de botões, adaptadas para contraste

**Alternar tema**: Clique no botão na status bar (🌙 Modo escuro / ☀️ Modo claro)

## 💾 Persistência de Configurações

A aplicação salva automaticamente:
- Último arquivo Excel selecionado
- CNPJs informados
- Período configurado
- Pasta de saída
- Layouts marcados
- Preferência de tema (claro/escuro)

As configurações são restauradas na próxima execução.

## ✅ Validações

### Validação em Tempo Real
- Campos obrigatórios são validados conforme você digita
- Campos inválidos ficam com borda vermelha
- Tooltips explicam o formato esperado

### Validações Implementadas
1. **Arquivo Excel**: Deve estar selecionado
2. **CNPJ Filial**: Obrigatório (14 dígitos)
3. **CNPJ Indústria**: Obrigatório apenas se VENDAS estiver marcado
4. **Layouts**: Pelo menos um deve estar selecionado
5. **Período**: Formato AAAAMMDD (validado pelo input mask)

### Status do Botão "Gerar TXT"
- **Desabilitado**: Até que todos os campos obrigatórios estejam válidos
- **Habilitado**: Quando validação básica passa

## 🔄 Fluxo de Trabalho

1. **Selecione o arquivo Excel** (`Ctrl+O`)
2. **Preencha CNPJ Filial** (obrigatório)
3. **Configure CNPJ Indústria** (se usar VENDAS)
4. **Informe período** (opcional)
5. **Escolha os layouts** desejados
6. **Valide** (`F5`) para verificar dados antes de gerar
7. **Gere** (`F9`) os arquivos TXT

## 🔧 Integração com Motor Python

A GUI executa o motor Python (`engine/excel2neogrid.py`) via `QProcess`:
- Captura stdout/stderr em tempo real
- Exibe logs no painel
- Mostra mensagens de sucesso/erro
- Não modifica o motor Python (apenas chama via CLI)

### Processamento
- Execução em thread separada (não trava a GUI)
- Barra de progresso indeterminada durante execução
- Botões desabilitados durante processamento
- Logs atualizados em tempo real

## 📁 Estrutura de Arquivos

```
desktop_app/
├── MainWindow.py          # Interface principal (PySide6)
├── styles/
│   ├── light.qss         # Estilos tema claro
│   └── dark.qss         # Estilos tema escuro
├── requirements.txt      # Dependências (PySide6)
└── README_GUI.md         # Este arquivo
```

## 🚀 Execução

### Desenvolvimento
```bash
cd desktop_app
pip install -r requirements.txt
python MainWindow.py
```

### Build Executável
```bash
cd desktop_app
python build.py
```

## 🐛 Solução de Problemas

### Erro: "No module named 'PySide6'"
```bash
pip install PySide6
```

### Interface não aparece
- Verifique se há erros no console
- Tente executar com `python -u MainWindow.py` para ver logs

### Tema não aplica
- Verifique se os arquivos `styles/light.qss` e `styles/dark.qss` existem
- Verifique permissões de leitura

### Logs não aparecem
- Clique em "Mostrar logs" se estiver oculto
- Verifique se o painel não está minimizado

## 📝 Notas Técnicas

- **High DPI**: Habilitado automaticamente (`Qt.AA_EnableHighDpiScaling`)
- **QSettings**: Usa registro Windows / plist macOS / .ini Linux
- **QProcess**: Execução assíncrona do motor Python
- **Thread Safety**: Logs atualizados via Signals/Slots do Qt

## 🎯 Melhorias Futuras

- [ ] Ícones SVG personalizados (Material Design)
- [ ] Exportar logs para arquivo
- [ ] Histórico de execuções
- [ ] Pré-visualização dos dados antes de gerar
- [ ] Suporte a drag & drop de arquivos Excel

---

**Desenvolvido com PySide6 (Qt6)** 🚀

