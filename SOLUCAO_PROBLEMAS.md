# 🔧 Solução de Problemas

## Problema: Janela não abre ao executar

### Diagnóstico Rápido

Execute o script de diagnóstico:
```bash
cd desktop_app
diagnostico.bat
```

Isso verificará:
1. ✓ Python instalado
2. ✓ PySide6 instalado
3. ✓ Outras dependências
4. ✓ Teste de interface gráfica

---

## Soluções Comuns

### 1. PySide6 não instalado

**Sintoma**: Erro "No module named 'PySide6'"

**Solução**:
```bash
py -m pip install PySide6
```

Ou reinstalar tudo:
```bash
cd desktop_app
py -m pip install -r requirements.txt --force-reinstall
```

### 2. Janela abre e fecha imediatamente

**Sintoma**: Vê uma janela preta que fecha rápido

**Causa**: Erro no código Python

**Solução**:
1. Execute direto no terminal para ver o erro:
   ```bash
   cd desktop_app
   py NeogridApp.py
   ```

2. O erro aparecerá no console

### 3. Erro ao carregar estilos

**Sintoma**: Janela abre mas sem estilos/cores

**Solução**:
1. Verifique se a pasta `styles/` existe:
   ```
   desktop_app/
   └── styles/
       ├── light.qss
       └── dark.qss
   ```

2. Se não existir, recrie os arquivos QSS

### 4. Python não encontrado

**Sintoma**: "'python' não é reconhecido..."

**Solução**:
1. Instale Python 3.8+ de: https://www.python.org/downloads/
2. Durante instalação, marque "Add Python to PATH"
3. Reinicie o terminal

### 5. Conflito de versões

**Sintoma**: Erros estranhos ao importar

**Solução**:
```bash
# Desinstalar tudo
py -m pip uninstall PySide6 pandas openpyxl pyyaml -y

# Reinstalar limpo
py -m pip install PySide6 pandas openpyxl pyyaml
```

---

## Teste Simples

Execute o teste básico:
```bash
cd desktop_app
py test_gui.py
```

Se uma janela aparecer dizendo "✓ PySide6 está funcionando!", então o problema está no código principal.

---

## Verificação Manual

### 1. Teste Python
```bash
py --version
```
Deve mostrar: `Python 3.8.x` ou superior

### 2. Teste PySide6
```bash
py -c "import PySide6; print(PySide6.__version__)"
```
Deve mostrar a versão (ex: `6.5.0`)

### 3. Teste outras dependências
```bash
py -c "import pandas, openpyxl, yaml; print('OK')"
```
Deve mostrar: `OK`

---

## Logs Detalhados

Para ver logs completos:
```bash
cd desktop_app
py -u NeogridApp.py
```

O `-u` força output não bufferizado (mostra erros imediatamente)

---

## Ainda não funciona?

1. **Verifique antivírus**: Pode estar bloqueando
2. **Tente como administrador**: Clique direito → Executar como administrador
3. **Verifique firewall**: Pode estar bloqueando Qt
4. **Reinstale Python**: Às vezes a instalação fica corrompida

---

## Contato

Se nada funcionar, execute:
```bash
cd desktop_app
py NeogridApp.py > error_log.txt 2>&1
```

Isso salvará o erro em `error_log.txt` para análise.

