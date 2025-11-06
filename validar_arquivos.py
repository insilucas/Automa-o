#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de validação dos arquivos TXT gerados conforme especificações Neogrid
"""

import os
import glob
import struct

def verificar_encoding_ansi(arquivo):
    """Verifica se o arquivo está em encoding ANSI (Latin-1)"""
    try:
        with open(arquivo, 'rb') as f:
            conteudo = f.read()
        # Tenta decodificar como Latin-1
        conteudo.decode('latin-1')
        return True
    except:
        return False

def verificar_crlf(arquivo):
    """Verifica se o arquivo usa CRLF como fim de linha"""
    with open(arquivo, 'rb') as f:
        conteudo = f.read()
    # Verifica se tem CRLF (\r\n)
    if b'\r\n' in conteudo:
        return True
    # Verifica se tem apenas LF (erro)
    if b'\n' in conteudo and b'\r\n' not in conteudo:
        return False
    return True

def validar_relcli(arquivo):
    """Valida arquivo RELCLI"""
    print(f"\n=== VALIDANDO RELCLI ===")
    print(f"Arquivo: {os.path.basename(arquivo)}")
    
    with open(arquivo, 'r', encoding='latin-1') as f:
        linhas = f.readlines()
    
    if len(linhas) < 2:
        print("[ERRO] Arquivo deve ter pelo menos cabeçalho + 1 linha")
        return False
    
    # Validar cabeçalho (linha 1)
    hdr = linhas[0].strip().split('|')
    print(f"\n--- Cabeçalho (Registro 01) ---")
    print(f"Tipo Registro: [{hdr[0]}] tamanho: {len(hdr[0])} (esperado: 2)")
    print(f"Identificacao: [{hdr[1]}] tamanho: {len(hdr[1])} (esperado: 6)")
    print(f"Versao: [{hdr[2]}] tamanho: {len(hdr[2])} (esperado: 3)")
    print(f"Numero Relatorio: [{hdr[3]}] tamanho: {len(hdr[3])} (esperado: 20)")
    print(f"Data Hora: [{hdr[4]}] tamanho: {len(hdr[4])} (esperado: 12)")
    print(f"CNPJ Emissor: [{hdr[5]}] tamanho: {len(hdr[5])} (esperado: 14)")
    print(f"CNPJ Destinatario: [{hdr[6].strip()}] tamanho: {len(hdr[6].strip())} (esperado: 14)")
    
    erros = []
    if hdr[0] != "01":
        erros.append("Tipo registro deve ser 01")
    if hdr[1] != "RELCLI":
        erros.append("Identificacao deve ser RELCLI")
    if hdr[2] != "050":
        erros.append("Versao deve ser 050")
    if len(hdr[3]) != 20:
        erros.append(f"Numero Relatorio deve ter 20 caracteres (tem {len(hdr[3])})")
    if len(hdr[4]) != 12:
        erros.append(f"Data Hora deve ter 12 caracteres (tem {len(hdr[4])})")
    if len(hdr[5]) != 14:
        erros.append(f"CNPJ Emissor deve ter 14 caracteres (tem {len(hdr[5])})")
    if len(hdr[6].strip()) != 14:
        erros.append(f"CNPJ Destinatario deve ter 14 caracteres (tem {len(hdr[6].strip())})")
    
    # Validar corpo (primeira linha de dados)
    if len(linhas) > 1:
        body = linhas[1].strip().split('|')
        print(f"\n--- Corpo (Registro 02 - primeira linha) ---")
        print(f"Total de campos: {len(body)} (esperado: 12)")
        
        if len(body) >= 12:
            campos = {
                'Tipo': (body[0], 2),
                'Codigo Cliente': (body[1], 20),
                'CEP': (body[2], 8),
                'UF': (body[3], 2),
                'Cidade': (body[4], 100),
                'Endereco': (body[5], 100),
                'Bairro': (body[6], 50),
                'Nome': (body[7], 100),
                'Segmento': (body[8], 3),
                'Frequencia': (body[9], 2),
                'Telefone': (body[10], 20),
                'Contato': (body[11] if len(body) > 11 else '', 50)
            }
            
            for nome, (valor, tamanho_max) in campos.items():
                tamanho_real = len(valor)
                status = "OK" if tamanho_real <= tamanho_max else "ERRO"
                print(f"{nome}: tamanho={tamanho_real} (max={tamanho_max}) [{status}]")
                if tamanho_real > tamanho_max:
                    erros.append(f"{nome} excede tamanho maximo ({tamanho_real} > {tamanho_max})")
                    print(f"  Valor: [{valor[:50]}...]")
        else:
            erros.append(f"Registro 02 deve ter 12 campos (tem {len(body)})")
            print(f"[ERRO] Campos insuficientes. Campos encontrados: {len(body)}")
            print(f"Conteudo: {body}")
    
    if erros:
        print(f"\n[ERROS ENCONTRADOS]: {len(erros)}")
        for erro in erros:
            print(f"  - {erro}")
        return False
    else:
        print(f"\n[OK] Arquivo RELCLI esta correto!")
        return True

def validar_relest(arquivo):
    """Valida arquivo RELEST"""
    print(f"\n=== VALIDANDO RELEST ===")
    print(f"Arquivo: {os.path.basename(arquivo)}")
    
    with open(arquivo, 'r', encoding='latin-1') as f:
        linhas = f.readlines()
    
    if len(linhas) < 2:
        print("[ERRO] Arquivo deve ter pelo menos cabeçalho + 1 linha")
        return False
    
    # Validar cabeçalho
    hdr = linhas[0].strip().split('|')
    erros = []
    
    if hdr[0] != "01":
        erros.append("Tipo registro deve ser 01")
    if hdr[1] != "RELEST":
        erros.append("Identificacao deve ser RELEST")
    if len(hdr[3]) != 20:
        erros.append(f"Numero Relatorio deve ter 20 caracteres (tem {len(hdr[3])})")
    
    print(f"Linhas totais: {len(linhas)}")
    print(f"[OK] Cabeçalho basico verificado")
    
    if erros:
        for erro in erros:
            print(f"  - {erro}")
        return False
    return True

def validar_relpro(arquivo):
    """Valida arquivo RELPRO"""
    print(f"\n=== VALIDANDO RELPRO ===")
    print(f"Arquivo: {os.path.basename(arquivo)}")
    
    with open(arquivo, 'r', encoding='latin-1') as f:
        linhas = f.readlines()
    
    if len(linhas) < 2:
        print("[ERRO] Arquivo deve ter pelo menos cabeçalho + 1 linha")
        return False
    
    # Validar cabeçalho
    hdr = linhas[0].strip().split('|')
    erros = []
    
    if hdr[0] != "01":
        erros.append("Tipo registro deve ser 01")
    if hdr[1] != "RELPRO":
        erros.append("Identificacao deve ser RELPRO")
    if len(hdr[3]) != 20:
        erros.append(f"Numero Relatorio deve ter 20 caracteres (tem {len(hdr[3])})")
    
    # Verificar se tem dados
    body = linhas[1].strip().split('|')
    campos_vazios = sum(1 for c in body if not c.strip())
    
    print(f"Linhas totais: {len(linhas)}")
    print(f"Campos vazios na primeira linha: {campos_vazios}/{len(body)}")
    
    if erros:
        for erro in erros:
            print(f"  - {erro}")
        return False
    return True

def validar_relven(arquivo):
    """Valida arquivo RELVEN"""
    print(f"\n=== VALIDANDO RELVEN ===")
    print(f"Arquivo: {os.path.basename(arquivo)}")
    
    with open(arquivo, 'r', encoding='latin-1') as f:
        linhas = f.readlines()
    
    if len(linhas) < 2:
        print("[ERRO] Arquivo deve ter pelo menos cabeçalho + 1 linha")
        return False
    
    # Validar cabeçalho
    hdr = linhas[0].strip().split('|')
    erros = []
    
    if hdr[0] != "01":
        erros.append("Tipo registro deve ser 01")
    if hdr[1] != "RELVEN":
        erros.append("Identificacao deve ser RELVEN")
    if len(hdr[3]) != 20:
        erros.append(f"Numero Relatorio deve ter 20 caracteres (tem {len(hdr[3])})")
    
    print(f"Linhas totais: {len(linhas)}")
    print(f"[OK] Cabeçalho basico verificado")
    
    if erros:
        for erro in erros:
            print(f"  - {erro}")
        return False
    return True

def validar_vendas(arquivo):
    """Valida arquivo VENDAS"""
    print(f"\n=== VALIDANDO VENDAS ===")
    print(f"Arquivo: {os.path.basename(arquivo)}")
    
    # Verificar nome do arquivo
    nome_arquivo = os.path.basename(arquivo)
    if '__' in nome_arquivo:
        print(f"[ERRO] Nome do arquivo tem dois underscores seguidos: {nome_arquivo}")
        print(f"  Formato esperado: VENDAS_CNPJIND_CNPJFILIAL_TIMESTAMP.txt")
        print(f"  Problema: CNPJ_INDUSTRIA esta vazio")
    
    with open(arquivo, 'r', encoding='latin-1') as f:
        linhas = f.readlines()
    
    if len(linhas) < 3:
        print("[ERRO] Arquivo deve ter pelo menos cabeçalho + 1 registro 02 + 1 registro 03")
        return False
    
    # Validar cabeçalho
    hdr = linhas[0].strip().split('|')
    erros = []
    
    if hdr[0] != "01":
        erros.append("Tipo registro deve ser 01")
    if hdr[1] != "VENDAS":
        erros.append("Identificacao deve ser VENDAS")
    if len(hdr[3]) != 20:
        erros.append(f"Numero Relatorio deve ter 20 caracteres (tem {len(hdr[3])})")
    
    print(f"Linhas totais: {len(linhas)}")
    
    # Verificar estrutura 02/03
    registro_02_count = sum(1 for l in linhas if l.startswith('02|'))
    registro_03_count = sum(1 for l in linhas if l.startswith('03|'))
    
    print(f"Registros 02: {registro_02_count}")
    print(f"Registros 03: {registro_03_count}")
    
    if registro_02_count == 0 or registro_03_count == 0:
        print("[ERRO] Arquivo VENDAS deve ter registros 02 e 03")
        erros.append("Estrutura 02/03 invalida")
    
    if erros:
        for erro in erros:
            print(f"  - {erro}")
        return False
    return True

def main():
    print("=" * 60)
    print("VALIDACAO DE ARQUIVOS TXT NEOGRID")
    print("=" * 60)
    
    arquivos = {
        'RELCLI': glob.glob('out/RELCLI_*.txt'),
        'RELEST': glob.glob('out/RELEST_*.txt'),
        'RELPRO': glob.glob('out/RELPRO_*.txt'),
        'RELVEN': glob.glob('out/RELVEN_*.txt'),
        'VENDAS': glob.glob('out/VENDAS_*.txt')
    }
    
    resultados = {}
    
    # Validar cada tipo de arquivo
    for tipo, lista_arquivos in arquivos.items():
        if not lista_arquivos:
            print(f"\n[AVISO] Nenhum arquivo {tipo} encontrado")
            resultados[tipo] = False
            continue
        
        arquivo = sorted(lista_arquivos, key=lambda x: os.path.getmtime(x), reverse=True)[0]
        
        # Verificar encoding e CRLF
        if not verificar_encoding_ansi(arquivo):
            print(f"[ERRO] {tipo}: Encoding nao e ANSI (Latin-1)")
            resultados[tipo] = False
            continue
        
        if not verificar_crlf(arquivo):
            print(f"[ERRO] {tipo}: Fim de linha nao e CRLF")
            resultados[tipo] = False
            continue
        
        # Validar estrutura específica
        if tipo == 'RELCLI':
            resultados[tipo] = validar_relcli(arquivo)
        elif tipo == 'RELEST':
            resultados[tipo] = validar_relest(arquivo)
        elif tipo == 'RELPRO':
            resultados[tipo] = validar_relpro(arquivo)
        elif tipo == 'RELVEN':
            resultados[tipo] = validar_relven(arquivo)
        elif tipo == 'VENDAS':
            resultados[tipo] = validar_vendas(arquivo)
    
    # Resumo final
    print("\n" + "=" * 60)
    print("RESUMO DA VALIDACAO")
    print("=" * 60)
    
    for tipo, resultado in resultados.items():
        status = "[OK]" if resultado else "[ERRO]"
        print(f"{status} {tipo}")
    
    todos_ok = all(resultados.values())
    
    if todos_ok:
        print("\n[SUCESSO] Todos os arquivos estao corretos!")
    else:
        print("\n[ATENCAO] Alguns arquivos precisam de correcoes.")
    
    return todos_ok

if __name__ == '__main__':
    main()

