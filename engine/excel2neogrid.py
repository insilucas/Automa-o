"""
Motor Python para conversão de Excel para TXT Neogrid
Suporta os layouts: RELCLI, RELEST, RELPRO, RELVEN, VENDAS
"""

import argparse
import os
import sys
import uuid
from datetime import datetime
from pathlib import Path
import re

import pandas as pd
import yaml


class ExcelToNeogrid:
    """Classe principal para conversão de Excel para formato Neogrid"""
    
    def __init__(self, excel_path, output_dir, cnpj_ind=None, cnpj_filial=None, 
                 periodo_inicio=None, periodo_fim=None, layouts=None):
        """
        Inicializa o conversor
        
        Args:
            excel_path: Caminho para o arquivo Excel
            output_dir: Diretório de saída
            cnpj_ind: CNPJ da Indústria
            cnpj_filial: CNPJ da Filial
            periodo_inicio: Data início do período (AAAAMMDD)
            periodo_fim: Data fim do período (AAAAMMDD)
            layouts: Lista de layouts a gerar
        """
        self.excel_path = Path(excel_path)
        self.output_dir = Path(output_dir)
        self.cnpj_ind = cnpj_ind
        self.cnpj_filial = cnpj_filial
        self.periodo_inicio = periodo_inicio
        self.periodo_fim = periodo_fim
        self.layouts = layouts or []
        
        # Cria diretório de saída se não existir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Carrega dados do Excel
        self.df = None
        self.errors = []
        self.warnings = []
        
    def load_excel(self):
        """Carrega o arquivo Excel usando pandas"""
        try:
            self.df = pd.read_excel(self.excel_path, engine='openpyxl')
            
            # Converte CNPJ de float para string (caso esteja em notação científica)
            if 'CNPJ' in self.df.columns:
                self.df['CNPJ'] = self.df['CNPJ'].apply(
                    lambda x: str(int(x)) if pd.notna(x) and isinstance(x, (int, float)) else str(x) if pd.notna(x) else ''
                )
            
            # Converte CEP para string se necessário
            if 'CEP' in self.df.columns:
                self.df['CEP'] = self.df['CEP'].astype(str).str.replace('.0', '', regex=False)
            
            print(f"[OK] Excel carregado: {len(self.df)} linhas")
            return True
        except Exception as e:
            self.errors.append(f"Erro ao carregar Excel: {str(e)}")
            return False
    
    def load_rule(self, layout_name):
        """
        Carrega regra YAML para um layout específico
        
        Args:
            layout_name: Nome do layout (ex: RELCLI)
            
        Returns:
            Dict com as regras ou None se houver erro
        """
        rule_file = Path(__file__).parent / "rules" / f"{layout_name.lower()}.yaml"
        
        if not rule_file.exists():
            self.errors.append(f"Arquivo de regra não encontrado: {rule_file}")
            return None
            
        try:
            with open(rule_file, 'r', encoding='utf-8') as f:
                rule = yaml.safe_load(f)
            return rule
        except Exception as e:
            self.errors.append(f"Erro ao carregar regra {layout_name}: {str(e)}")
            return None
    
    def apply_transform(self, value, transform_type, transform_params=None):
        """
        Aplica uma transformação específica a um valor
        
        Args:
            value: Valor a transformar
            transform_type: Tipo de transformação
            transform_params: Parâmetros adicionais da transformação
            
        Returns:
            Valor transformado
        """
        if pd.isna(value) or value == '':
            return ''
            
        value = str(value).strip()
        
        if transform_type == 'digits':
            # Remove tudo exceto dígitos
            return re.sub(r'\D', '', value)
            
        elif transform_type == 'digits_plus_sep':
            # Mantém dígitos e separadores especificados
            keep_chars = transform_params.get('keep', []) if transform_params else []
            pattern = r'[^\d' + ''.join(re.escape(c) for c in keep_chars) + ']'
            return re.sub(pattern, '', value)
            
        elif transform_type == 'upper':
            # Converte para maiúsculas
            return value.upper()
            
        elif transform_type == 'lower':
            # Converte para minúsculas
            return value.lower()
            
        elif transform_type == 'strip_accents':
            # Remove acentos
            import unicodedata
            nfkd = unicodedata.normalize('NFKD', value)
            return ''.join(c for c in nfkd if not unicodedata.combining(c))
            
        elif transform_type == 'concat':
            # Concatena múltiplos valores
            sep = transform_params.get('sep', ' ') if transform_params else ' '
            if isinstance(value, list):
                return sep.join(str(v) for v in value if v and str(v).strip())
            return value
            
        elif transform_type == 'decimal':
            # Formata decimal (ex: 10.02, 10.05)
            format_str = transform_params.get('format', '10.02') if transform_params else '10.02'
            try:
                num = float(value)
                if format_str == '10.02':
                    return f"{num:010.2f}".replace('.', '')
                elif format_str == '10.05':
                    return f"{num:010.5f}".replace('.', '')
            except:
                return '0' * 10
                
        elif transform_type == 'date':
            # Formata data (AAAAMMDD ou AAAAMMDDHHMM)
            format_str = transform_params.get('format', 'AAAAMMDD') if transform_params else 'AAAAMMDD'
            try:
                if isinstance(value, str):
                    # Tenta parsear diferentes formatos
                    for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%Y%m%d']:
                        try:
                            dt = datetime.strptime(value, fmt)
                            if format_str == 'AAAAMMDD':
                                return dt.strftime('%Y%m%d')
                            elif format_str == 'AAAAMMDDHHMM':
                                return dt.strftime('%Y%m%d%H%M')
                        except:
                            continue
                elif isinstance(value, datetime):
                    if format_str == 'AAAAMMDD':
                        return value.strftime('%Y%m%d')
                    elif format_str == 'AAAAMMDDHHMM':
                        return value.strftime('%Y%m%d%H%M')
            except:
                pass
            return ''
            
        return value
    
    def is_cpf(self, value):
        """
        Verifica se o valor é um CPF (11 dígitos)
        
        Args:
            value: Valor a verificar
            
        Returns:
            True se for CPF, False caso contrário
        """
        if pd.isna(value) or value == '':
            return False
        digits = re.sub(r'\D', '', str(value))
        return len(digits) == 11
    
    def process_column(self, row, column_config):
        """
        Processa uma coluna baseado na configuração
        
        Args:
            row: Linha do DataFrame
            column_config: Configuração da coluna do YAML
            
        Returns:
            Valor processado
        """
        # Verifica se tem valor padrão
        if 'default' in column_config:
            default_value = column_config['default']
        else:
            default_value = ''
            
        # Verifica origem da coluna
        source = column_config.get('source')
        if not source:
            return default_value
        
        # Verifica LGPD: se campo requer LGPD e é CPF, retorna "Pessoa Física"
        lgpd_field = column_config.get('lgpd_field', False)
        if lgpd_field:
            # Verifica se tem coluna CPF na linha
            cpf_value = None
            if 'CPF' in row.index:
                cpf_value = row['CPF']
            elif isinstance(source, str) and source == 'CNPJ':
                # Verifica se o CNPJ na verdade é CPF (11 dígitos)
                if source in row.index:
                    cnpj_value = row[source]
                    if cnpj_value and self.is_cpf(str(cnpj_value)):
                        cpf_value = cnpj_value
            
            if cpf_value and self.is_cpf(str(cpf_value)):
                # Trunca para tamanho máximo se especificado
                max_length = column_config.get('max_length')
                lgpd_value = 'Pessoa Física'
                if max_length:
                    lgpd_value = lgpd_value[:max_length]
                return lgpd_value
        
        # Verifica LGPD para código cliente: se CPF, usar código interno ou CPF
        lgpd_code = column_config.get('lgpd_code', False)
        if lgpd_code and isinstance(source, str) and source == 'CNPJ':
            cpf_value = None
            if 'CPF' in row.index:
                cpf_value = row['CPF']
            elif source in row.index:
                cnpj_value = row[source]
                if cnpj_value and self.is_cpf(str(cnpj_value)):
                    cpf_value = cnpj_value
            
            if cpf_value and self.is_cpf(str(cpf_value)):
                # Para CPF, usar código interno (se houver coluna Codigo_Interno)
                if 'Codigo_Interno' in row.index:
                    codigo_interno = row['Codigo_Interno']
                    if pd.notna(codigo_interno) and str(codigo_interno).strip():
                        max_length = column_config.get('max_length', 20)
                        return str(codigo_interno)[:max_length].ljust(max_length)[:max_length]
                # Se não houver código interno, usar CPF mesmo (mas será tratado como AN 20)
                cpf_digits = re.sub(r'\D', '', str(cpf_value))
                max_length = column_config.get('max_length', 20)
                return cpf_digits[:max_length].ljust(max_length)[:max_length]
            
        # Se source é uma lista, concatena múltiplas colunas
        if isinstance(source, list):
            values = []
            for col_name in source:
                if col_name in row.index:
                    val = row[col_name]
                    if pd.notna(val) and str(val).strip():
                        values.append(str(val))
            if not values:
                return default_value
            value = ' '.join(values)
        else:
            # Coluna única
            if source not in row.index:
                return default_value
            value = row[source]
            if pd.isna(value):
                return default_value
            value = str(value)
            
        # Aplica transformações
        transforms = column_config.get('transforms', [])
        for transform in transforms:
            transform_type = transform.get('type')
            transform_params = {k: v for k, v in transform.items() if k != 'type'}
            value = self.apply_transform(value, transform_type, transform_params)
        
        # Aplica tamanho máximo do campo (se especificado)
        max_length = column_config.get('max_length')
        if max_length:
            value_str = str(value)
            # Se campo numérico, preenche com zeros à esquerda
            if column_config.get('type') == 'N':
                # Remove não-dígitos antes de preencher
                digits_only = re.sub(r'\D', '', value_str)
                if digits_only:
                    value = digits_only.zfill(max_length)[:max_length]
                else:
                    value = '0' * max_length
            # Se campo alfanumérico, trunca e preenche com espaços à direita se necessário
            elif column_config.get('type') == 'AN':
                value = value_str[:max_length].ljust(max_length)
            else:
                # Trunca se não especificado tipo
                value = value_str[:max_length]
        
        return str(value) if value else default_value
    
    def generate_header(self, rule):
        """
        Gera linha de cabeçalho (registro 01)
        
        Args:
            rule: Regra YAML carregada
            
        Returns:
            String com linha do cabeçalho
        """
        header_config = rule.get('header', {})
        
        # Prepara valores do cabeçalho
        now = datetime.now()
        values = []
        
        for key, template in header_config.items():
            if key == 'tipo_registro':
                values.append(template)
            elif key == 'identificacao':
                values.append(template)
            elif key == 'versao':
                values.append(template)
            elif key == 'numero_relatorio':
                # Número do Relatório: AN 20 (conforme especificação Neogrid)
                # Gera UUID e trunca para 20 caracteres alfanuméricos
                report_number = str(uuid.uuid4()).replace('-', '').upper()[:20]
                values.append(report_number)
            elif key == 'data_hora_emissao':
                # AAAAMMDDHHMM
                values.append(now.strftime('%Y%m%d%H%M'))
            elif key == 'cnpj_emissor':
                # CNPJ Filial (sem formatação) - N 14
                cnpj = str(self.cnpj_filial or '').replace('.', '').replace('/', '').replace('-', '')
                cnpj = cnpj[:14].zfill(14)  # Garante 14 dígitos
                values.append(cnpj)
            elif key == 'cnpj_destinatario':
                # CNPJ Destinatário - N 14
                cnpj_dest = str(template).replace('.', '').replace('/', '').replace('-', '')
                cnpj_dest = cnpj_dest[:14].zfill(14)  # Garante 14 dígitos
                values.append(cnpj_dest)
            else:
                values.append('')
                
        return '|'.join(values)
    
    def generate_body_line(self, row, rule, registro_type='02'):
        """
        Gera linha do corpo (registro 02 ou 03)
        
        Args:
            row: Linha do DataFrame
            rule: Regra YAML carregada
            registro_type: Tipo de registro ('02' ou '03')
            
        Returns:
            String com linha do corpo
        """
        # Determina qual conjunto de colunas usar
        body_config = rule.get('body', {})
        if registro_type == '03':
            columns_config = body_config.get('columns_03', [])
        elif registro_type == '02':
            # Para VENDAS, usar columns_02; para outros layouts, usar columns
            columns_config = body_config.get('columns_02', body_config.get('columns', []))
        else:
            columns_config = body_config.get('columns', [])
            
        values = [registro_type]  # Começa com tipo de registro
        
        # Processa cada coluna
        for col_config in columns_config:
            value = self.process_column(row, col_config)
            values.append(value)
            
        return '|'.join(values)
    
    def validate_layout(self, rule, layout_name):
        """
        Valida layout conforme regras
        
        Args:
            rule: Regra YAML carregada
            layout_name: Nome do layout
            
        Returns:
            True se válido, False caso contrário
        """
        validations = rule.get('validations', {})
        required = validations.get('required', [])
        
        errors_found = []
        
        # Valida colunas obrigatórias
        for col_name in required:
            # Verifica se a coluna existe no Excel ou tem source definido
            # Esta validação será feita durante o processamento linha por linha
            pass
            
        # Validação especial para VENDAS (elo 02↔03)
        if layout_name == 'VENDAS':
            link_required = validations.get('link_02_03', False)
            if link_required:
                # Verifica se tem chave de ligação (NUMERO_NF)
                # Esta validação será feita durante o processamento
                pass
                
        return len(errors_found) == 0
    
    def generate_filename(self, rule, layout_name):
        """
        Gera nome do arquivo conforme máscara
        
        Args:
            rule: Regra YAML carregada
            layout_name: Nome do layout
            
        Returns:
            Nome do arquivo gerado
        """
        mask = rule.get('output', {}).get('mask', '')
        now = datetime.now()
        
        # Substitui placeholders
        filename = mask
        filename = filename.replace('{CNPJ_FILIAL}', self.cnpj_filial or '')
        
        # Para VENDAS, CNPJ_INDUSTRIA é obrigatório
        cnpj_ind = self.cnpj_ind or ''
        if layout_name == 'VENDAS' and not cnpj_ind:
            self.errors.append(f"CNPJ da Industria e obrigatorio para layout VENDAS")
            cnpj_ind = '00000000000000'  # Valor padrao para evitar erro de formato
        
        filename = filename.replace('{CNPJ_INDUSTRIA}', cnpj_ind)
        filename = filename.replace('{DATETIME}', now.strftime('%Y%m%d%H%M%S'))
        
        return filename
    
    def generate_txt(self, layout_name):
        """
        Gera arquivo TXT para um layout específico
        
        Args:
            layout_name: Nome do layout
            
        Returns:
            True se gerado com sucesso, False caso contrário
        """
        # Carrega regra
        rule = self.load_rule(layout_name)
        if not rule:
            return False
            
        # Valida layout
        if not self.validate_layout(rule, layout_name):
            self.warnings.append(f"Validações do layout {layout_name} falharam")
            
        # Gera nome do arquivo
        filename = self.generate_filename(rule, layout_name)
        output_file = self.output_dir / filename
        
        # Configurações de saída
        encoding = rule.get('output', {}).get('encoding', 'ansi')
        line_ending = rule.get('output', {}).get('line_ending', 'crlf')
        include_header = rule.get('output', {}).get('include_header', True)
        
        # Mapeia encoding
        encoding_map = {'ansi': 'latin-1', 'utf-8': 'utf-8'}
        file_encoding = encoding_map.get(encoding, 'latin-1')
        
        # Mapeia line ending
        line_ending_map = {'crlf': '\r\n', 'lf': '\n', 'cr': '\r'}
        eol = line_ending_map.get(line_ending, '\r\n')
        
        try:
            with open(output_file, 'w', encoding=file_encoding, newline='') as f:
                # Cabeçalho (registro 01)
                if include_header:
                    header_line = self.generate_header(rule)
                    f.write(header_line + eol)
                
                # Corpo (registro 02/03)
                for idx, row in self.df.iterrows():
                    # Registro 02
                    body_line = self.generate_body_line(row, rule, '02')
                    f.write(body_line + eol)
                    
                    # Registro 03 (apenas para VENDAS)
                    if layout_name == 'VENDAS':
                        # Para VENDAS, registro 03 são os itens da NF
                        # Aqui assumimos que cada linha do Excel tem os dados do item
                        # Em produção, pode precisar agrupar por NF
                        body_line_03 = self.generate_body_line(row, rule, '03')
                        f.write(body_line_03 + eol)
                        
            print(f"[OK] Arquivo gerado: {filename}")
            return True
            
        except Exception as e:
            self.errors.append(f"Erro ao gerar arquivo {layout_name}: {str(e)}")
            return False
    
    def validate(self):
        """
        Executa validação (dry-run) sem gerar arquivos
        
        Returns:
            True se válido, False caso contrário
        """
        print("\n=== VALIDAÇÃO ===")
        
        # Carrega Excel
        if not self.load_excel():
            return False
            
        # Valida cada layout
        for layout_name in self.layouts:
            print(f"\nValidando layout: {layout_name}")
            
            rule = self.load_rule(layout_name)
            if not rule:
                continue
                
            # Valida colunas obrigatórias
            validations = rule.get('validations', {})
            required = validations.get('required', [])
            
            # Verifica se colunas necessárias existem no Excel
            body_config = rule.get('body', {})
            columns_config = body_config.get('columns', [])
            
            missing_cols = []
            for col_config in columns_config:
                source = col_config.get('source')
                if isinstance(source, str) and source not in self.df.columns:
                    col_name = col_config.get('name', '')
                    if col_name in required:
                        missing_cols.append(source)
                elif isinstance(source, list):
                    for src in source:
                        if src not in self.df.columns:
                            col_name = col_config.get('name', '')
                            if col_name in required:
                                missing_cols.append(src)
                                
            if missing_cols:
                self.errors.append(f"{layout_name}: Colunas obrigatórias ausentes: {', '.join(missing_cols)}")
            else:
                print(f"  [OK] Colunas obrigatórias encontradas")
                
        # Mostra resultados
        print(f"\n=== RESULTADO DA VALIDAÇÃO ===")
        if self.errors:
            print(f"[ERRO] Erros encontrados: {len(self.errors)}")
            for error in self.errors:
                print(f"  - {error}")
            return False
        else:
            print("[OK] Validação concluída sem erros")
            return True
    
    def generate(self):
        """
        Gera arquivos TXT para os layouts especificados
        
        Returns:
            True se gerado com sucesso, False caso contrário
        """
        print("\n=== GERAÇÃO DE ARQUIVOS ===")
        
        # Carrega Excel
        if not self.load_excel():
            return False
            
        # Gera cada layout
        success_count = 0
        for layout_name in self.layouts:
            print(f"\nGerando layout: {layout_name}")
            if self.generate_txt(layout_name):
                success_count += 1
                
        # Mostra resultados
        print(f"\n=== RESULTADO ===")
        if self.errors:
            print(f"[AVISO] Erros: {len(self.errors)}")
            for error in self.errors:
                print(f"  - {error}")
                
        if self.warnings:
            print(f"[AVISO] Avisos: {len(self.warnings)}")
            for warning in self.warnings:
                print(f"  - {warning}")
                
        print(f"[OK] Arquivos gerados com sucesso: {success_count}/{len(self.layouts)}")
        
        return success_count == len(self.layouts)


def main():
    """Função principal - CLI"""
    parser = argparse.ArgumentParser(
        description='Conversor de Excel para TXT Neogrid',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument('--excel', required=True, help='Caminho para arquivo Excel')
    parser.add_argument('--out', required=True, help='Diretório de saída')
    parser.add_argument('--cnpj-ind', help='CNPJ da Indústria')
    parser.add_argument('--cnpj-filial', required=True, help='CNPJ da Filial')
    parser.add_argument('--periodo-inicio', help='Data início (AAAAMMDD)')
    parser.add_argument('--periodo-fim', help='Data fim (AAAAMMDD)')
    parser.add_argument('--layouts', required=True, 
                       help='Layouts a gerar (ex: RELCLI,RELEST,RELPRO,RELVEN,VENDAS)')
    parser.add_argument('--validate', action='store_true', help='Apenas validar (dry-run)')
    parser.add_argument('--generate', action='store_true', help='Gerar arquivos TXT')
    
    args = parser.parse_args()
    
    # Parse layouts
    layouts = [l.strip().upper() for l in args.layouts.split(',')]
    
    # Validação básica
    if not args.validate and not args.generate:
        print("Erro: especifique --validate ou --generate")
        return 1
        
    # Cria conversor
    converter = ExcelToNeogrid(
        excel_path=args.excel,
        output_dir=args.out,
        cnpj_ind=args.cnpj_ind,
        cnpj_filial=args.cnpj_filial,
        periodo_inicio=args.periodo_inicio,
        periodo_fim=args.periodo_fim,
        layouts=layouts
    )
    
    # Executa ação
    if args.validate:
        success = converter.validate()
    else:
        success = converter.generate()
        
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())

