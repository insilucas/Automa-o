# 🚀 Como Executar a Aplicação Completa

## 📋 Pré-requisitos

- Python 3.8+ instalado
- Node.js 18+ instalado
- Dependências Python e Node já instaladas (seguir README.md)

## 🎯 Execução Rápida

### Opção 0 (um comando com concurrently)

```bash
cd backend
npm install
npm run dev
```

Esse comando sobe simultaneamente:
- Backend (porta 3002)
- Frontend (porta 3001)

### Opção 1 (manter terminais separados)

#### Terminal 1: Backend (API)
```bash
cd backend
npm install
npm start
```

#### Terminal 2: Frontend (GUI)
```bash
cd app
npm run dev
```

## 🌐 Acessar a Aplicação

Abra o navegador em: **http://localhost:3001**

---

## 📝 Passo a Passo Detalhado

### 1. Instalar dependências do backend (apenas primeira vez)

```bash
cd backend
npm install
```

### 2. Iniciar o backend

```bash
cd backend
npm start
```

Você verá:
```
🚀 Servidor rodando em http://localhost:3002
📁 Pasta de saída: C:\...\out
```

### 3. Iniciar o frontend (em outro terminal)

```bash
cd app
npm run dev
```

Você verá:
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:3001/
```

### 4. Rodar tudo em um único servidor (modo build)

```bash
# gerar build estático do frontend
cd app
npm install
npm run build

# iniciar apenas o backend; ele serve os arquivos de app/dist
cd ../backend
npm install
npm start
```

Depois disso a aplicação completa fica disponível em **http://localhost:3002**.

### 5. Usar a interface

1. Abra `http://localhost:3001` no navegador
2. Selecione o arquivo Excel
3. Preencha CNPJ Filial
4. Escolha os layouts desejados
5. Clique em "Validar" ou "Gerar TXT"

---

## 🔧 Scripts de Atalho (Windows)

Crie um arquivo `iniciar.bat` na raiz do projeto:

```batch
@echo off
start cmd /k "cd backend && npm start"
timeout /t 3
start cmd /k "cd app && npm run dev"
echo.
echo Aplicacao iniciada!
echo Backend: http://localhost:3002
echo Frontend: http://localhost:3001
pause
```

---

## ✅ Verificação

- ✅ Backend rodando na porta 3002
- ✅ Frontend rodando na porta 3001
- ✅ GUI acessível no navegador
- ✅ Upload de arquivo funcionando
- ✅ Processamento Python executando
- ✅ Logs aparecendo em tempo real

---

## 🐛 Troubleshooting

### Backend não inicia
- Verifique se a porta 3002 está livre
- Verifique se o ambiente virtual Python existe (`.venv/`)

### Frontend não conecta ao backend
- Verifique se o backend está rodando
- Verifique se a URL está correta em `app/src/pythonService.js`

### Erro ao processar arquivo
- Verifique os logs no terminal do backend
- Verifique se o Python está instalado e acessível
- Verifique se o ambiente virtual tem as dependências instaladas

