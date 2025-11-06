"""
Excel para Neogrid - Conversor Desktop
Interface gráfica profissional com PySide6 (Qt6)
"""

import sys
import os
import json
import re
from pathlib import Path
from datetime import datetime

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QGroupBox, QLineEdit, QPushButton, QCheckBox,
    QLabel, QPlainTextEdit, QFrame, QStatusBar, QProgressBar,
    QMessageBox, QFileDialog, QSizePolicy
)
from PySide6.QtCore import (
    Qt, QProcess, QSettings, Signal, QTimer, QSize
)
from PySide6.QtGui import QKeySequence, QShortcut, QIcon, QFont


class Runner(QProcess):
    """Gerencia execução do motor Python via QProcess"""
    log_output = Signal(str)
    finished = Signal(bool, str)  # success, message
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setProcessChannelMode(QProcess.MergedChannels)
        self.readyReadStandardOutput.connect(self._read_output)
        self.finished.connect(self._on_finished)
        self.errorOccurred.connect(self._on_error)
        
    def _read_output(self):
        """Captura stdout/stderr em tempo real"""
        data = self.readAllStandardOutput().data().decode('utf-8', errors='ignore')
        if data.strip():
            self.log_output.emit(data.strip())
    
    def _on_finished(self, exit_code, exit_status):
        """Processo finalizado"""
        success = exit_code == 0
        if success:
            self.finished.emit(True, "Processamento concluído com sucesso!")
        else:
            error_data = self.readAllStandardError().data().decode('utf-8', errors='ignore')
            self.finished.emit(False, f"Erro no processamento:\n{error_data}")
    
    def _on_error(self, error):
        """Erro ao executar processo"""
        self.finished.emit(False, f"Erro ao executar: {error}")


class NeogridMainWindow(QMainWindow):
    """Janela principal da aplicação"""
    
    def __init__(self):
        super().__init__()
        self.settings = QSettings("Neogrid", "ExcelConverter")
        self.runner = Runner(self)
        self.runner.log_output.connect(self.append_log)
        self.runner.finished.connect(self.on_process_finished)
        
        self.setWindowTitle("Excel para Neogrid — Conversor Desktop")
        self.setMinimumSize(900, 700)
        self.resize(1100, 800)
        
        # Variáveis de estado
        self.is_processing = False
        self.logs_visible = True
        
        self._setup_ui()
        self._load_settings()
        self._setup_shortcuts()
        
        # Foco inicial no campo Excel
        QTimer.singleShot(100, lambda: self.excel_path_input.setFocus())
    
    def _setup_ui(self):
        """Configura toda a interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(24)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Seção: Arquivo Excel
        excel_group = self._create_group("Arquivo Excel", "Selecione a planilha Excel (.xlsx ou .xls) a ser convertida")
        excel_layout = QHBoxLayout()
        self.excel_path_input = QLineEdit()
        self.excel_path_input.setReadOnly(True)
        self.excel_path_input.setPlaceholderText("Nenhum arquivo selecionado")
        excel_btn = QPushButton("Selecionar")
        excel_btn.clicked.connect(self.select_excel_file)
        excel_layout.addWidget(self.excel_path_input, 1)
        excel_layout.addWidget(excel_btn)
        excel_group.setLayout(excel_layout)
        main_layout.addWidget(excel_group)
        
        # Seção: CNPJs
        cnpj_group = self._create_group("CNPJs", "CNPJ Filial é obrigatório. CNPJ Indústria necessário para layout VENDAS")
        cnpj_layout = QGridLayout()
        cnpj_layout.setSpacing(16)
        
        cnpj_ind_label = QLabel("CNPJ Indústria:")
        self.cnpj_ind_input = QLineEdit()
        self.cnpj_ind_input.setPlaceholderText("00.000.000/0000-00")
        self.cnpj_ind_input.textChanged.connect(lambda: self._format_cnpj(self.cnpj_ind_input))
        self.cnpj_ind_input.setToolTip("Formato: 00.000.000/0000-00 (apenas dígitos serão usados)")
        
        cnpj_filial_label = QLabel("CNPJ Filial *:")
        self.cnpj_filial_input = QLineEdit()
        self.cnpj_filial_input.setPlaceholderText("00.000.000/0000-00")
        self.cnpj_filial_input.textChanged.connect(lambda: self._format_cnpj(self.cnpj_filial_input))
        self.cnpj_filial_input.textChanged.connect(self._validate_required_fields)
        self.cnpj_filial_input.setToolTip("Obrigatório. Formato: 00.000.000/0000-00")
        
        cnpj_layout.addWidget(cnpj_ind_label, 0, 0)
        cnpj_layout.addWidget(self.cnpj_ind_input, 0, 1)
        cnpj_layout.addWidget(cnpj_filial_label, 0, 2)
        cnpj_layout.addWidget(self.cnpj_filial_input, 0, 3)
        cnpj_group.setLayout(cnpj_layout)
        main_layout.addWidget(cnpj_group)
        
        # Seção: Período
        periodo_group = self._create_group("Período (opcional)", "Formato: AAAAMMDD (ex: 20241201)")
        periodo_layout = QGridLayout()
        periodo_layout.setSpacing(16)
        
        periodo_inicio_label = QLabel("Data Início:")
        self.periodo_inicio_input = QLineEdit()
        self.periodo_inicio_input.setPlaceholderText("AAAAMMDD")
        self.periodo_inicio_input.setInputMask("99999999")
        self.periodo_inicio_input.setToolTip("Formato: AAAAMMDD (ex: 20241201)")
        
        periodo_fim_label = QLabel("Data Fim:")
        self.periodo_fim_input = QLineEdit()
        self.periodo_fim_input.setPlaceholderText("AAAAMMDD")
        self.periodo_fim_input.setInputMask("99999999")
        self.periodo_fim_input.setToolTip("Formato: AAAAMMDD (ex: 20241231)")
        
        periodo_layout.addWidget(periodo_inicio_label, 0, 0)
        periodo_layout.addWidget(self.periodo_inicio_input, 0, 1)
        periodo_layout.addWidget(periodo_fim_label, 0, 2)
        periodo_layout.addWidget(self.periodo_fim_input, 0, 3)
        periodo_group.setLayout(periodo_layout)
        main_layout.addWidget(periodo_group)
        
        # Seção: Pasta de saída
        output_group = self._create_group("Pasta de saída", "Diretório onde os arquivos TXT serão salvos")
        output_layout = QHBoxLayout()
        self.output_path_input = QLineEdit()
        self.output_path_input.setText(str(Path(__file__).parent.parent / "out"))
        output_btn = QPushButton("Abrir pasta")
        output_btn.clicked.connect(self.open_output_folder)
        output_layout.addWidget(self.output_path_input, 1)
        output_layout.addWidget(output_btn)
        output_group.setLayout(output_layout)
        main_layout.addWidget(output_group)
        
        # Seção: Layouts
        layouts_group = self._create_group("Layouts a gerar *", "Selecione pelo menos um layout para gerar")
        layouts_layout = QGridLayout()
        layouts_layout.setSpacing(12)
        
        self.layout_checkboxes = {}
        layout_descriptions = {
            'RELCLI': 'Clientes com LGPD e endereços formatados',
            'RELEST': 'Estabelecimentos consolidados',
            'RELPRO': 'Catálogo de produtos com EAN e preços',
            'RELVEN': 'Equipe de vendas com CPF sanitizado',
            'VENDAS': 'Notas fiscais e itens (requer CNPJ Indústria)'
        }
        
        for i, (layout, desc) in enumerate(layout_descriptions.items()):
            row = i // 2
            col = (i % 2) * 2
            
            checkbox = QCheckBox(layout)
            checkbox.setChecked(layout == 'RELCLI')  # RELCLI marcado por padrão
            checkbox.stateChanged.connect(self._validate_required_fields)
            checkbox.setToolTip(desc)
            
            desc_label = QLabel(desc)
            desc_label.setStyleSheet("color: #6B7280; font-size: 11px;")
            
            layouts_layout.addWidget(checkbox, row, col)
            layouts_layout.addWidget(desc_label, row, col + 1)
            
            self.layout_checkboxes[layout] = checkbox
        
        layouts_group.setLayout(layouts_layout)
        main_layout.addWidget(layouts_group)
        
        # Painel de logs (colapsável)
        self.logs_frame = QFrame()
        self.logs_frame.setFrameShape(QFrame.StyledPanel)
        logs_layout = QVBoxLayout(self.logs_frame)
        
        logs_header = QHBoxLayout()
        logs_title = QLabel("📊 Logs do processamento")
        logs_title.setStyleSheet("font-weight: 600; font-size: 14px;")
        self.toggle_logs_btn = QPushButton("Ocultar logs")
        self.toggle_logs_btn.setFlat(True)
        self.toggle_logs_btn.clicked.connect(self.toggle_logs)
        logs_header.addWidget(logs_title)
        logs_header.addStretch()
        logs_header.addWidget(self.toggle_logs_btn)
        
        self.logs_text = QPlainTextEdit()
        self.logs_text.setReadOnly(True)
        self.logs_text.setMaximumHeight(200)
        self.logs_text.setFont(QFont("Consolas", 10))
        
        logs_layout.addLayout(logs_header)
        logs_layout.addWidget(self.logs_text)
        main_layout.addWidget(self.logs_frame)
        
        # Botões de ação (rodapé fixo)
        actions_frame = QFrame()
        actions_frame.setFrameShape(QFrame.StyledPanel)
        actions_layout = QHBoxLayout(actions_frame)
        actions_layout.addStretch()
        
        self.validate_btn = QPushButton("✓ Validar")
        self.validate_btn.setObjectName("secondary")
        self.validate_btn.clicked.connect(self.validate_data)
        self.validate_btn.setToolTip("Valida os dados sem gerar arquivos (F5)")
        
        self.generate_btn = QPushButton("▶ Gerar TXT")
        self.generate_btn.setObjectName("primary")
        self.generate_btn.clicked.connect(self.generate_files)
        self.generate_btn.setEnabled(False)  # Desabilitado até validar
        self.generate_btn.setToolTip("Gera os arquivos TXT (F9)")
        
        actions_layout.addWidget(self.validate_btn)
        actions_layout.addWidget(self.generate_btn)
        main_layout.addWidget(actions_frame)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        self.status_label = QLabel("Pronto")
        self.status_bar.addWidget(self.status_label)
        
        self.status_bar.addPermanentWidget(QLabel("|"))
        
        self.records_label = QLabel("0 registros")
        self.status_bar.addPermanentWidget(self.records_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximumWidth(200)
        self.progress_bar.setVisible(False)
        self.status_bar.addPermanentWidget(self.progress_bar)
        
        # Toggle tema dark/light
        self.theme_toggle = QPushButton("🌙 Modo escuro")
        self.theme_toggle.setFlat(True)
        self.theme_toggle.clicked.connect(self.toggle_theme)
        self.status_bar.addPermanentWidget(self.theme_toggle)
        
        self.dark_mode = False
        self._apply_theme()
    
    def _create_group(self, title, subtitle):
        """Cria um QGroupBox com título e subtítulo"""
        group = QGroupBox(title)
        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet("color: #6B7280; font-size: 11px; margin-top: 4px;")
        return group
    
    def _format_cnpj(self, line_edit):
        """Aplica máscara visual ao CNPJ (00.000.000/0000-00)"""
        text = re.sub(r'\D', '', line_edit.text())
        
        if len(text) <= 2:
            formatted = text
        elif len(text) <= 5:
            formatted = f"{text[:2]}.{text[2:]}"
        elif len(text) <= 8:
            formatted = f"{text[:2]}.{text[2:5]}.{text[5:]}"
        elif len(text) <= 12:
            formatted = f"{text[:2]}.{text[2:5]}.{text[5:8]}/{text[8:]}"
        else:
            formatted = f"{text[:2]}.{text[2:5]}.{text[5:8]}/{text[8:12]}-{text[12:14]}"
        
        # Evita loop infinito
        if formatted != line_edit.text():
            line_edit.blockSignals(True)
            line_edit.setText(formatted)
            line_edit.blockSignals(False)
    
    def _get_cnpj_digits(self, cnpj_input):
        """Extrai apenas dígitos do CNPJ"""
        return re.sub(r'\D', '', cnpj_input.text())
    
    def _validate_required_fields(self):
        """Valida campos obrigatórios e habilita/desabilita botão Gerar"""
        excel_ok = bool(self.excel_path_input.text())
        cnpj_filial_ok = bool(self._get_cnpj_digits(self.cnpj_filial_input))
        layouts_ok = any(cb.isChecked() for cb in self.layout_checkboxes.values())
        
        # Validação específica para VENDAS
        vendas_checked = self.layout_checkboxes['VENDAS'].isChecked()
        cnpj_ind_ok_for_vendas = not vendas_checked or bool(self._get_cnpj_digits(self.cnpj_ind_input))
        
        all_ok = excel_ok and cnpj_filial_ok and layouts_ok and cnpj_ind_ok_for_vendas
        
        # Visual feedback
        self._set_field_validity(self.excel_path_input, excel_ok)
        self._set_field_validity(self.cnpj_filial_input, cnpj_filial_ok)
        
        if vendas_checked:
            self._set_field_validity(self.cnpj_ind_input, cnpj_ind_ok_for_vendas)
        
        self.generate_btn.setEnabled(all_ok)
        return all_ok
    
    def _set_field_validity(self, widget, is_valid):
        """Aplica estilo visual de validação"""
        if is_valid:
            widget.setStyleSheet("")
        else:
            widget.setStyleSheet("border: 1px solid #EF4444;")
    
    def _setup_shortcuts(self):
        """Configura atalhos de teclado"""
        QShortcut(QKeySequence("Ctrl+O"), self, self.select_excel_file)
        QShortcut(QKeySequence("Ctrl+Shift+O"), self, self.select_output_folder)
        QShortcut(QKeySequence("F5"), self, self.validate_data)
        QShortcut(QKeySequence("F9"), self, self.generate_files)
    
    def select_excel_file(self):
        """Abre diálogo para selecionar arquivo Excel"""
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Selecionar arquivo Excel",
            "",
            "Excel Files (*.xlsx *.xls);;All Files (*)"
        )
        if filename:
            self.excel_path_input.setText(filename)
            self._validate_required_fields()
            self.append_log(f"Arquivo selecionado: {os.path.basename(filename)}")
    
    def select_output_folder(self):
        """Abre diálogo para selecionar pasta de saída"""
        folder = QFileDialog.getExistingDirectory(
            self,
            "Selecionar pasta de saída",
            self.output_path_input.text()
        )
        if folder:
            self.output_path_input.setText(folder)
    
    def open_output_folder(self):
        """Abre a pasta de saída no explorador"""
        output_path = Path(self.output_path_input.text())
        try:
            if output_path.exists():
                if sys.platform == "win32":
                    os.startfile(str(output_path))
                elif sys.platform == "darwin":
                    os.system(f"open '{output_path}'")
                else:
                    os.system(f"xdg-open '{output_path}'")
            else:
                QMessageBox.information(self, "Info", "A pasta ainda não existe. Será criada ao gerar os arquivos.")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Não foi possível abrir a pasta:\n{str(e)}")
    
    def toggle_logs(self):
        """Mostra/oculta painel de logs"""
        self.logs_visible = not self.logs_visible
        self.logs_text.setVisible(self.logs_visible)
        self.toggle_logs_btn.setText("Ocultar logs" if self.logs_visible else "Mostrar logs")
    
    def toggle_theme(self):
        """Alterna entre tema claro e escuro"""
        self.dark_mode = not self.dark_mode
        self._apply_theme()
        self.settings.setValue("dark_mode", self.dark_mode)
    
    def _apply_theme(self):
        """Aplica tema claro ou escuro"""
        # Tenta encontrar styles/ relativo ao executável ou script
        if getattr(sys, 'frozen', False):
            # Executável empacotado
            base_path = Path(sys.executable).parent
        else:
            # Script Python
            base_path = Path(__file__).parent
        
        if self.dark_mode:
            theme_file = base_path / "styles" / "dark.qss"
            self.theme_toggle.setText("☀️ Modo claro")
        else:
            theme_file = base_path / "styles" / "light.qss"
            self.theme_toggle.setText("🌙 Modo escuro")
        
        if theme_file.exists():
            try:
                with open(theme_file, 'r', encoding='utf-8') as f:
                    self.setStyleSheet(f.read())
            except Exception as e:
                print(f"Erro ao carregar tema: {e}")
    
    def append_log(self, message):
        """Adiciona mensagem aos logs"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.logs_text.appendPlainText(f"[{timestamp}] {message}")
        # Auto-scroll
        scrollbar = self.logs_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def validate_data(self):
        """Valida os dados sem gerar arquivos"""
        if not self._validate_required_fields():
            QMessageBox.warning(self, "Validação", "Preencha todos os campos obrigatórios.")
            return
        
        if self.is_processing:
            return
        
        self._run_process(mode='validate')
    
    def generate_files(self):
        """Gera os arquivos TXT"""
        if not self._validate_required_fields():
            QMessageBox.warning(self, "Validação", "Preencha todos os campos obrigatórios.")
            return
        
        if self.is_processing:
            return
        
        reply = QMessageBox.question(
            self,
            "Confirmar geração",
            "Deseja gerar os arquivos TXT agora?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self._run_process(mode='generate')
    
    def _run_process(self, mode='validate'):
        """Executa o motor Python via QProcess"""
        self.is_processing = True
        self.validate_btn.setEnabled(False)
        self.generate_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminado
        self.status_label.setText("Processando..." if mode == 'generate' else "Validando...")
        self.logs_text.clear()
        
        # Monta comando - encontra engine/ tanto em dev quanto empacotado
        if getattr(sys, 'frozen', False):
            # Executável empacotado - engine/ deve estar junto
            base_path = Path(sys.executable).parent
        else:
            # Script Python - sobe um nível
            base_path = Path(__file__).parent.parent
        
        engine_path = base_path / "engine" / "excel2neogrid.py"
        
        if not engine_path.exists():
            QMessageBox.critical(
                self,
                "Erro",
                f"Motor Python não encontrado:\n{engine_path}\n\nVerifique a estrutura do projeto."
            )
            self.is_processing = False
            self.validate_btn.setEnabled(True)
            self.progress_bar.setVisible(False)
            return
        
        cmd = [
            sys.executable,
            str(engine_path),
            "--excel", self.excel_path_input.text(),
            "--out", self.output_path_input.text(),
            "--cnpj-filial", self._get_cnpj_digits(self.cnpj_filial_input),
            "--layouts", ",".join([k for k, v in self.layout_checkboxes.items() if v.isChecked()])
        ]
        
        # CNPJ Indústria (se preenchido)
        cnpj_ind = self._get_cnpj_digits(self.cnpj_ind_input)
        if cnpj_ind:
            cmd.extend(["--cnpj-ind", cnpj_ind])
        
        # Período (se preenchido)
        periodo_inicio = self.periodo_inicio_input.text().replace("_", "")
        if periodo_inicio and len(periodo_inicio) == 8:
            cmd.extend(["--periodo-inicio", periodo_inicio])
        
        periodo_fim = self.periodo_fim_input.text().replace("_", "")
        if periodo_fim and len(periodo_fim) == 8:
            cmd.extend(["--periodo-fim", periodo_fim])
        
        # Modo
        cmd.append(f"--{mode}")
        
        self.append_log(f"Iniciando {mode}...")
        self.append_log(f"Comando: {' '.join(cmd)}")
        
        # Executa processo
        self.runner.start(cmd[0], cmd[1:])
    
    def on_process_finished(self, success, message):
        """Callback quando processo termina"""
        self.is_processing = False
        self.validate_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.status_label.setText("Pronto")
        
        if success:
            self.append_log("✅ " + message)
            QMessageBox.information(self, "Sucesso", message)
            self.generate_btn.setEnabled(True)
        else:
            self.append_log("❌ " + message)
            QMessageBox.critical(self, "Erro", message)
    
    def _load_settings(self):
        """Carrega configurações salvas"""
        # Último arquivo Excel
        last_excel = self.settings.value("last_excel", "")
        if last_excel and Path(last_excel).exists():
            self.excel_path_input.setText(last_excel)
        
        # CNPJs
        self.cnpj_ind_input.setText(self.settings.value("cnpj_ind", "03887830009046"))
        self.cnpj_filial_input.setText(self.settings.value("cnpj_filial", ""))
        
        # Período
        self.periodo_inicio_input.setText(self.settings.value("periodo_inicio", ""))
        self.periodo_fim_input.setText(self.settings.value("periodo_fim", ""))
        
        # Pasta de saída
        output_dir = self.settings.value("output_dir", str(Path(__file__).parent.parent / "out"))
        self.output_path_input.setText(output_dir)
        
        # Layouts marcados
        layouts_json = self.settings.value("layouts", "{}")
        try:
            layouts_dict = json.loads(layouts_json)
            for layout, checked in layouts_dict.items():
                if layout in self.layout_checkboxes:
                    self.layout_checkboxes[layout].setChecked(checked)
        except:
            pass
        
        # Tema
        self.dark_mode = self.settings.value("dark_mode", False, type=bool)
        self._apply_theme()
    
    def _save_settings(self):
        """Salva configurações atuais"""
        self.settings.setValue("last_excel", self.excel_path_input.text())
        self.settings.setValue("cnpj_ind", self.cnpj_ind_input.text())
        self.settings.setValue("cnpj_filial", self.cnpj_filial_input.text())
        self.settings.setValue("periodo_inicio", self.periodo_inicio_input.text())
        self.settings.setValue("periodo_fim", self.periodo_fim_input.text())
        self.settings.setValue("output_dir", self.output_path_input.text())
        
        layouts_dict = {k: v.isChecked() for k, v in self.layout_checkboxes.items()}
        self.settings.setValue("layouts", json.dumps(layouts_dict))
    
    def closeEvent(self, event):
        """Salva configurações ao fechar"""
        self._save_settings()
        event.accept()


def main():
    """Função principal"""
    # High DPI
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    app = QApplication(sys.argv)
    app.setApplicationName("Excel para Neogrid")
    app.setOrganizationName("Neogrid")
    
    window = NeogridMainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

