"""
Aplicação Desktop - Excel para Neogrid
Interface gráfica moderna usando CustomTkinter
"""

import sys
import os
import threading
from pathlib import Path
from io import StringIO
from datetime import datetime

# Adiciona o diretório engine ao path
sys.path.insert(0, str(Path(__file__).parent.parent / 'engine'))

try:
    import customtkinter as ctk
    from tkinter import filedialog, messagebox
except ImportError:
    print("CustomTkinter não instalado. Instale com: pip install customtkinter")
    sys.exit(1)

from excel2neogrid import ExcelToNeogrid


class LogCapture:
    """Captura prints do motor Python e envia para a GUI"""
    def __init__(self, callback):
        self.callback = callback
        self.buffer = []
        
    def write(self, text):
        if text:
            # Remove quebras de linha extras e divide por linhas
            lines = text.strip().split('\n')
            for line in lines:
                if line.strip():
                    self.callback(line.strip())
        return len(text)
    
    def flush(self):
        pass
    
    def getvalue(self):
        return '\n'.join(self.buffer)


class NeogridApp(ctk.CTk):
    """Aplicação desktop principal"""
    
    def __init__(self):
        super().__init__()
        
        # Configuração da janela
        self.title("Excel para Neogrid - Conversor Desktop")
        self.geometry("1000x750")
        self.minsize(900, 650)
        
        # Configuração de tema
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        # Variáveis
        self.excel_path = ctk.StringVar()
        self.output_dir = ctk.StringVar(value=str(Path(__file__).parent.parent / "out"))
        self.cnpj_ind = ctk.StringVar(value="03887830009046")
        self.cnpj_filial = ctk.StringVar()
        self.periodo_inicio = ctk.StringVar()
        self.periodo_fim = ctk.StringVar()
        self.layouts = {
            'RELCLI': ctk.BooleanVar(value=True),
            'RELEST': ctk.BooleanVar(value=False),
            'RELPRO': ctk.BooleanVar(value=False),
            'RELVEN': ctk.BooleanVar(value=False),
            'VENDAS': ctk.BooleanVar(value=False)
        }
        self.is_processing = False
        
        # Cria interface
        self.create_widgets()
        
    def create_widgets(self):
        """Cria todos os widgets da interface"""
        
        # Container principal com scroll
        main_frame = ctk.CTkScrollableFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header = ctk.CTkFrame(main_frame, fg_color="transparent")
        header.pack(fill="x", pady=(0, 20))
        
        title = ctk.CTkLabel(
            header,
            text="Excel para Neogrid",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(anchor="w")
        
        subtitle = ctk.CTkLabel(
            header,
            text="Conversor profissional de layouts Neogrid",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        subtitle.pack(anchor="w", pady=(5, 0))
        
        # Seção: Arquivo Excel
        section1 = ctk.CTkFrame(main_frame)
        section1.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            section1,
            text="📁 Arquivo Excel",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=20, pady=(20, 10))
        
        file_frame = ctk.CTkFrame(section1, fg_color="transparent")
        file_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        file_entry = ctk.CTkEntry(
            file_frame,
            textvariable=self.excel_path,
            placeholder_text="Nenhum arquivo selecionado",
            width=500
        )
        file_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkButton(
            file_frame,
            text="Selecionar",
            command=self.select_excel_file,
            width=120
        ).pack(side="left")
        
        # Seção: CNPJs
        section2 = ctk.CTkFrame(main_frame)
        section2.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            section2,
            text="🏢 CNPJs",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=20, pady=(20, 10))
        
        cnpj_frame = ctk.CTkFrame(section2, fg_color="transparent")
        cnpj_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        ctk.CTkLabel(cnpj_frame, text="CNPJ Indústria:").grid(row=0, column=0, sticky="w", padx=(0, 10), pady=5)
        ctk.CTkEntry(
            cnpj_frame,
            textvariable=self.cnpj_ind,
            placeholder_text="03887830009046",
            width=250
        ).grid(row=0, column=1, sticky="ew", padx=(0, 20), pady=5)
        
        ctk.CTkLabel(cnpj_frame, text="CNPJ Filial *:").grid(row=0, column=2, sticky="w", padx=(0, 10), pady=5)
        ctk.CTkEntry(
            cnpj_frame,
            textvariable=self.cnpj_filial,
            placeholder_text="12345678901234",
            width=250
        ).grid(row=0, column=3, sticky="ew", pady=5)
        
        cnpj_frame.columnconfigure(1, weight=1)
        cnpj_frame.columnconfigure(3, weight=1)
        
        # Seção: Período
        section3 = ctk.CTkFrame(main_frame)
        section3.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            section3,
            text="📅 Período (opcional)",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=20, pady=(20, 10))
        
        periodo_frame = ctk.CTkFrame(section3, fg_color="transparent")
        periodo_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        ctk.CTkLabel(periodo_frame, text="Início (AAAAMMDD):").grid(row=0, column=0, sticky="w", padx=(0, 10), pady=5)
        ctk.CTkEntry(
            periodo_frame,
            textvariable=self.periodo_inicio,
            placeholder_text="20241201",
            width=200
        ).grid(row=0, column=1, sticky="ew", padx=(0, 20), pady=5)
        
        ctk.CTkLabel(periodo_frame, text="Fim (AAAAMMDD):").grid(row=0, column=2, sticky="w", padx=(0, 10), pady=5)
        ctk.CTkEntry(
            periodo_frame,
            textvariable=self.periodo_fim,
            placeholder_text="20241231",
            width=200
        ).grid(row=0, column=3, sticky="ew", pady=5)
        
        periodo_frame.columnconfigure(1, weight=1)
        periodo_frame.columnconfigure(3, weight=1)
        
        # Seção: Pasta de saída
        section4 = ctk.CTkFrame(main_frame)
        section4.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            section4,
            text="💾 Pasta de saída",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=20, pady=(20, 10))
        
        output_frame = ctk.CTkFrame(section4, fg_color="transparent")
        output_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        output_entry = ctk.CTkEntry(
            output_frame,
            textvariable=self.output_dir,
            width=500
        )
        output_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkButton(
            output_frame,
            text="Abrir pasta",
            command=self.open_output_folder,
            width=120
        ).pack(side="left")
        
        # Seção: Layouts
        section5 = ctk.CTkFrame(main_frame)
        section5.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            section5,
            text="📋 Layouts a gerar *",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=20, pady=(20, 10))
        
        layouts_frame = ctk.CTkFrame(section5, fg_color="transparent")
        layouts_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        layout_descriptions = {
            'RELCLI': 'Clientes com LGPD e endereços formatados',
            'RELEST': 'Estabelecimentos consolidados',
            'RELPRO': 'Catálogo de produtos com EAN e preços',
            'RELVEN': 'Equipe de vendas com CPF sanitizado',
            'VENDAS': 'Notas fiscais e itens (requer CNPJ Indústria)'
        }
        
        for i, (layout, var) in enumerate(self.layouts.items()):
            row = i // 2
            col = (i % 2) * 2
            
            checkbox = ctk.CTkCheckBox(
                layouts_frame,
                text=f"{layout}",
                variable=var,
                font=ctk.CTkFont(weight="bold")
            )
            checkbox.grid(row=row, column=col, sticky="w", padx=(0, 10), pady=8)
            
            label = ctk.CTkLabel(
                layouts_frame,
                text=layout_descriptions[layout],
                text_color="gray",
                font=ctk.CTkFont(size=12)
            )
            label.grid(row=row, column=col+1, sticky="w", pady=8)
        
        # Seção: Logs
        section6 = ctk.CTkFrame(main_frame)
        section6.pack(fill="both", expand=True, pady=(0, 15))
        
        ctk.CTkLabel(
            section6,
            text="📊 Logs do processamento",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=20, pady=(20, 10))
        
        self.log_text = ctk.CTkTextbox(
            section6,
            height=200,
            font=ctk.CTkFont(family="Consolas", size=11)
        )
        self.log_text.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Botões de ação
        actions_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        actions_frame.pack(fill="x", pady=(0, 20))
        
        self.btn_validate = ctk.CTkButton(
            actions_frame,
            text="✅ Validar dados",
            command=self.validate_data,
            width=200,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="gray"
        )
        self.btn_validate.pack(side="left", padx=(0, 15))
        
        self.btn_generate = ctk.CTkButton(
            actions_frame,
            text="🚀 Gerar arquivos TXT",
            command=self.generate_files,
            width=200,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.btn_generate.pack(side="left")
        
        self.btn_clear_logs = ctk.CTkButton(
            actions_frame,
            text="Limpar logs",
            command=self.clear_logs,
            width=120,
            height=40,
            fg_color="transparent",
            border_width=1
        )
        self.btn_clear_logs.pack(side="right")
        
    def log(self, message):
        """Adiciona mensagem aos logs"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert("end", f"[{timestamp}] {message}\n")
        self.log_text.see("end")
        self.update()
        
    def clear_logs(self):
        """Limpa os logs"""
        self.log_text.delete("1.0", "end")
        
    def select_excel_file(self):
        """Abre diálogo para selecionar arquivo Excel"""
        filename = filedialog.askopenfilename(
            title="Selecionar arquivo Excel",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")]
        )
        if filename:
            self.excel_path.set(filename)
            self.log(f"Arquivo selecionado: {os.path.basename(filename)}")
            
    def open_output_folder(self):
        """Abre a pasta de saída no explorador"""
        output_path = Path(self.output_dir.get())
        try:
            if output_path.exists():
                if sys.platform == "win32":
                    os.startfile(str(output_path))
                elif sys.platform == "darwin":  # macOS
                    os.system(f"open '{output_path}'")
                else:  # Linux
                    os.system(f"xdg-open '{output_path}'")
            else:
                messagebox.showinfo("Info", "A pasta ainda não existe. Será criada ao gerar os arquivos.")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível abrir a pasta:\n{str(e)}")
            
    def validate_inputs(self):
        """Valida os campos do formulário"""
        if not self.excel_path.get():
            messagebox.showerror("Erro", "Selecione um arquivo Excel.")
            return False
            
        if not self.cnpj_filial.get():
            messagebox.showerror("Erro", "Informe o CNPJ da Filial.")
            return False
            
        selected_layouts = [k for k, v in self.layouts.items() if v.get()]
        if not selected_layouts:
            messagebox.showerror("Erro", "Selecione pelo menos um layout.")
            return False
            
        if 'VENDAS' in selected_layouts and not self.cnpj_ind.get():
            messagebox.showerror("Erro", "Para VENDAS é obrigatório informar o CNPJ da Indústria.")
            return False
            
        return True
        
    def run_motor(self, mode='validate'):
        """Executa o motor Python em thread separada"""
        if not self.validate_inputs():
            return
            
        self.is_processing = True
        self.btn_validate.configure(state="disabled")
        self.btn_generate.configure(state="disabled")
        
        def worker():
            log_capture = LogCapture(self.log)
            old_stdout = sys.stdout
            
            try:
                # Captura prints do motor
                sys.stdout = log_capture
                
                selected_layouts = [k for k, v in self.layouts.items() if v.get()]
                
                converter = ExcelToNeogrid(
                    excel_path=self.excel_path.get(),
                    output_dir=self.output_dir.get(),
                    cnpj_ind=self.cnpj_ind.get() or None,
                    cnpj_filial=self.cnpj_filial.get(),
                    periodo_inicio=self.periodo_inicio.get() or None,
                    periodo_fim=self.periodo_fim.get() or None,
                    layouts=selected_layouts
                )
                
                if mode == 'validate':
                    success = converter.validate()
                else:
                    success = converter.generate()
                
                # Restaura stdout antes de mostrar resultados
                sys.stdout = old_stdout
                
                # Mostra resultado final
                if success:
                    self.log("✅ Processamento concluído com sucesso!")
                    if mode == 'generate':
                        self.after(0, lambda: messagebox.showinfo(
                            "Sucesso",
                            f"Arquivos TXT gerados com sucesso!\n\n"
                            f"Pasta: {self.output_dir.get()}"
                        ))
                else:
                    self.log("⚠️ Processamento concluído com avisos/erros.")
                    if converter.errors:
                        self.log("Erros encontrados:")
                        for error in converter.errors:
                            self.log(f"  - {error}")
                    if converter.warnings:
                        self.log("Avisos:")
                        for warning in converter.warnings:
                            self.log(f"  - {warning}")
                    self.after(0, lambda: messagebox.showwarning(
                        "Aviso",
                        "Processamento concluído, mas houve erros ou avisos.\nVerifique os logs."
                    ))
                    
            except Exception as e:
                sys.stdout = old_stdout
                self.log(f"❌ Erro: {str(e)}")
                import traceback
                self.log(traceback.format_exc())
                self.after(0, lambda: messagebox.showerror("Erro", f"Erro ao processar:\n{str(e)}"))
            finally:
                sys.stdout = old_stdout
                self.is_processing = False
                self.after(0, lambda: self.btn_validate.configure(state="normal"))
                self.after(0, lambda: self.btn_generate.configure(state="normal"))
        
        # Executa em thread separada para não travar a GUI
        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        
    def validate_data(self):
        """Valida os dados sem gerar arquivos"""
        self.log("\n=== INICIANDO VALIDAÇÃO ===")
        self.run_motor(mode='validate')
        
    def generate_files(self):
        """Gera os arquivos TXT"""
        self.log("\n=== INICIANDO GERAÇÃO DE ARQUIVOS ===")
        self.run_motor(mode='generate')


def main():
    """Função principal"""
    app = NeogridApp()
    app.mainloop()


if __name__ == "__main__":
    main()

