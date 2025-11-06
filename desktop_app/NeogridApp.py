"""
Excel para Neogrid - Conversor Desktop Profissional
Interface gráfica de alto nível com PySide6 (Qt6)
Desenvolvido com foco em UX/UI corporativa
"""

import sys
import os
import json
import re
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QGroupBox, QLineEdit, QPushButton, QCheckBox,
    QLabel, QPlainTextEdit, QFrame, QStatusBar, QProgressBar,
    QMessageBox, QFileDialog, QScrollArea, QSplitter
)
from PySide6.QtCore import (
    Qt, QProcess, QSettings, Signal, QTimer, QSize, QPropertyAnimation,
    QEasingCurve, QParallelAnimationGroup, Property
)
from PySide6.QtGui import (
    QKeySequence, QShortcut, QFont, QPalette, QColor, QIcon,
    QLinearGradient, QPainter, QPen
)


class ProcessRunner(QProcess):
    """Gerenciador avançado de execução do motor Python"""
    log_message = Signal(str, str)  # message, level (info/warning/error)
    progress_update = Signal(int, int)  # current, total
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setProcessChannelMode(QProcess.SeparateChannels)
        self.readyReadStandardOutput.connect(self._on_stdout)
        self.readyReadStandardError.connect(self._on_stderr)
        self.finished.connect(self._on_complete)
        self.errorOccurred.connect(self._on_error)
        
    def _on_stdout(self):
        """Processa stdout com classificação de mensagens"""
        data = self.readAllStandardOutput().data().decode('utf-8', errors='ignore')
        for line in data.strip().split('\n'):
            if not line.strip():
                continue
            # Classifica mensagens
            if '[OK]' in line or 'sucesso' in line.lower():
                self.log_message.emit(line, 'success')
            elif '[AVISO]' in line or 'aviso' in line.lower():
                self.log_message.emit(line, 'warning')
            elif '[ERRO]' in line or 'erro' in line.lower():
                self.log_message.emit(line, 'error')
            else:
                self.log_message.emit(line, 'info')
    
    def _on_stderr(self):
        """Processa stderr"""
        data = self.readAllStandardError().data().decode('utf-8', errors='ignore')
        if data.strip():
            self.log_message.emit(data.strip(), 'error')
    
    def _on_complete(self, exit_code, exit_status):
        """Processo concluído"""
        if exit_code == 0:
            self.log_message.emit("✓ Processamento concluído com sucesso", 'success')
        else:
            self.log_message.emit(f"✗ Processo finalizado com código {exit_code}", 'error')
    
    def _on_error(self, error):
        """Erro ao executar"""
        self.log_message.emit(f"Erro ao executar processo: {error}", 'error')


class AnimatedCard(QFrame):
    """Card com animação de hover e foco"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self._elevation = 2
        
    def get_elevation(self):
        return self._elevation
    
    def set_elevation(self, value):
        self._elevation = value
        self.style().unpolish(self)
        self.style().polish(self)
    
    elevation = Property(int, get_elevation, set_elevation)
    
    def enterEvent(self, event):
        """Animação ao passar mouse"""
        anim = QPropertyAnimation(self, b"elevation")
        anim.setDuration(150)
        anim.setStartValue(self.elevation)
        anim.setEndValue(8)
        anim.setEasingCurve(QEasingCurve.OutCubic)
        anim.start()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """Animação ao sair"""
        anim = QPropertyAnimation(self, b"elevation")
        anim.setDuration(150)
        anim.setStartValue(self.elevation)
        anim.setEndValue(2)
        anim.setEasingCurve(QEasingCurve.OutCubic)
        anim.start()
        super().leaveEvent(event)


class NeogridMainWindow(QMainWindow):
    """Janela principal - Design corporativo moderno"""
    
    def __init__(self):
        super().__init__()
        
        # Configurações
        self.settings = QSettings("Neogrid", "ExcelConverter")
        self.runner = ProcessRunner(self)
        self.runner.log_message.connect(self.add_log_entry)
        
        # Estado
        self.is_processing = False
        self.is_dark_theme = self.settings.value("dark_theme", False, type=bool)
        
        # Configuração da janela
        self.setWindowTitle("Excel → Neogrid | Conversor Profissional")
        self.setMinimumSize(1100, 800)
        self.resize(1280, 900)
        
        self._build_interface()
        self._restore_session()
        self._setup_shortcuts()
        self._apply_stylesheet()
        
        # Garante que a janela seja visível
        self.setWindowOpacity(1.0)
        
        # Animação de entrada suave (opcional, não bloqueia renderização)
        QTimer.singleShot(100, self._animate_entrance)
    
    def _animate_entrance(self):
        """Animação suave de entrada (não bloqueia renderização)"""
        try:
            fade_in = QPropertyAnimation(self, b"windowOpacity")
            fade_in.setDuration(250)
            fade_in.setStartValue(0.8)
            fade_in.setEndValue(1.0)
            fade_in.setEasingCurve(QEasingCurve.OutCubic)
            fade_in.start()
        except:
            pass  # Se falhar, janela já está visível
    
    def _build_interface(self):
        """Constrói interface completa"""
        
        # Widget central com splitter
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # === HEADER PROFISSIONAL ===
        header = self._create_header()
        main_layout.addWidget(header)
        
        # === CORPO PRINCIPAL (SPLITTER) ===
        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)
        
        # Painel esquerdo - Formulário
        left_panel = self._create_form_panel()
        splitter.addWidget(left_panel)
        
        # Painel direito - Logs e status
        right_panel = self._create_logs_panel()
        splitter.addWidget(right_panel)
        
        splitter.setStretchFactor(0, 7)
        splitter.setStretchFactor(1, 3)
        main_layout.addWidget(splitter, 1)
        
        # === FOOTER COM AÇÕES ===
        footer = self._create_footer()
        main_layout.addWidget(footer)
        
        # Status bar elegante
        self._create_statusbar()
    
    def _create_header(self) -> QWidget:
        """Header com branding e controles"""
        header = QFrame()
        header.setObjectName("header")
        header.setFixedHeight(80)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(30, 0, 30, 0)
        
        # Logo e título
        branding = QHBoxLayout()
        
        logo_label = QLabel("⬢")
        logo_label.setObjectName("logo")
        logo_label.setFont(QFont("Segoe UI", 32, QFont.Bold))
        
        title_layout = QVBoxLayout()
        title_layout.setSpacing(2)
        
        title = QLabel("Excel para Neogrid")
        title.setObjectName("title")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        
        subtitle = QLabel("Conversor profissional de layouts corporativos")
        subtitle.setObjectName("subtitle")
        subtitle.setFont(QFont("Segoe UI", 10))
        
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)
        
        branding.addWidget(logo_label)
        branding.addSpacing(15)
        branding.addLayout(title_layout)
        
        layout.addLayout(branding)
        layout.addStretch()
        
        # Controles
        controls = QHBoxLayout()
        controls.setSpacing(12)
        
        # Badge de versão
        version_badge = QLabel("v2.0")
        version_badge.setObjectName("badge")
        version_badge.setFont(QFont("Segoe UI", 9, QFont.Bold))
        controls.addWidget(version_badge)
        
        # Toggle tema
        self.theme_btn = QPushButton("🌙")
        self.theme_btn.setObjectName("iconBtn")
        self.theme_btn.setToolTip("Alternar tema claro/escuro")
        self.theme_btn.setFixedSize(40, 40)
        self.theme_btn.clicked.connect(self.toggle_theme)
        controls.addWidget(self.theme_btn)
        
        layout.addLayout(controls)
        
        return header
    
    def _create_form_panel(self) -> QWidget:
        """Painel principal com formulário"""
        container = QScrollArea()
        container.setWidgetResizable(True)
        container.setFrameShape(QFrame.NoFrame)
        
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Card: Arquivo Excel
        excel_card = self._create_excel_section()
        layout.addWidget(excel_card)
        
        # Card: CNPJs
        cnpj_card = self._create_cnpj_section()
        layout.addWidget(cnpj_card)
        
        # Grid: Período e Saída
        grid = QHBoxLayout()
        grid.setSpacing(20)
        
        periodo_card = self._create_periodo_section()
        output_card = self._create_output_section()
        
        grid.addWidget(periodo_card, 1)
        grid.addWidget(output_card, 1)
        layout.addLayout(grid)
        
        # Card: Layouts
        layouts_card = self._create_layouts_section()
        layout.addWidget(layouts_card)
        
        layout.addStretch()
        container.setWidget(content)
        
        return container
    
    def _create_excel_section(self) -> AnimatedCard:
        """Seção de seleção de arquivo"""
        card = AnimatedCard()
        layout = QVBoxLayout(card)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 24, 24, 24)
        
        # Header do card
        header = QHBoxLayout()
        icon = QLabel("📊")
        icon.setFont(QFont("Segoe UI", 20))
        
        title_layout = QVBoxLayout()
        title_layout.setSpacing(4)
        
        title = QLabel("Arquivo Excel")
        title.setObjectName("cardTitle")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        
        desc = QLabel("Selecione a planilha Excel (.xlsx ou .xls) com os dados a converter")
        desc.setObjectName("cardDesc")
        desc.setFont(QFont("Segoe UI", 10))
        desc.setWordWrap(True)
        
        title_layout.addWidget(title)
        title_layout.addWidget(desc)
        
        header.addWidget(icon)
        header.addSpacing(12)
        header.addLayout(title_layout, 1)
        layout.addLayout(header)
        
        # Input + botão
        input_layout = QHBoxLayout()
        input_layout.setSpacing(12)
        
        self.excel_input = QLineEdit()
        self.excel_input.setObjectName("primaryInput")
        self.excel_input.setPlaceholderText("Nenhum arquivo selecionado")
        self.excel_input.setReadOnly(True)
        self.excel_input.textChanged.connect(self._validate_form)
        
        select_btn = QPushButton("Selecionar arquivo")
        select_btn.setObjectName("secondaryBtn")
        select_btn.clicked.connect(self.select_excel)
        select_btn.setCursor(Qt.PointingHandCursor)
        
        input_layout.addWidget(self.excel_input, 1)
        input_layout.addWidget(select_btn)
        layout.addLayout(input_layout)
        
        return card
    
    def _create_cnpj_section(self) -> AnimatedCard:
        """Seção de CNPJs"""
        card = AnimatedCard()
        layout = QVBoxLayout(card)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 24, 24, 24)
        
        # Header
        header = QHBoxLayout()
        icon = QLabel("🏢")
        icon.setFont(QFont("Segoe UI", 20))
        
        title_layout = QVBoxLayout()
        title_layout.setSpacing(4)
        
        title = QLabel("Identificação Fiscal")
        title.setObjectName("cardTitle")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        
        desc = QLabel("CNPJs da operação. Filial é obrigatório, Indústria necessário apenas para VENDAS")
        desc.setObjectName("cardDesc")
        desc.setFont(QFont("Segoe UI", 10))
        desc.setWordWrap(True)
        
        title_layout.addWidget(title)
        title_layout.addWidget(desc)
        
        header.addWidget(icon)
        header.addSpacing(12)
        header.addLayout(title_layout, 1)
        layout.addLayout(header)
        
        # Grid de CNPJs
        grid = QGridLayout()
        grid.setSpacing(16)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(3, 1)
        
        # CNPJ Indústria
        ind_label = QLabel("CNPJ Indústria")
        ind_label.setFont(QFont("Segoe UI", 10, QFont.DemiBold))
        
        self.cnpj_ind_input = QLineEdit()
        self.cnpj_ind_input.setObjectName("secondaryInput")
        self.cnpj_ind_input.setPlaceholderText("00.000.000/0000-00")
        self.cnpj_ind_input.setText("03887830009046")
        self.cnpj_ind_input.textChanged.connect(lambda: self._format_cnpj(self.cnpj_ind_input))
        self.cnpj_ind_input.textChanged.connect(self._validate_form)
        
        # CNPJ Filial
        filial_label = QLabel("CNPJ Filial *")
        filial_label.setFont(QFont("Segoe UI", 10, QFont.DemiBold))
        
        self.cnpj_filial_input = QLineEdit()
        self.cnpj_filial_input.setObjectName("primaryInput")
        self.cnpj_filial_input.setPlaceholderText("00.000.000/0000-00")
        self.cnpj_filial_input.textChanged.connect(lambda: self._format_cnpj(self.cnpj_filial_input))
        self.cnpj_filial_input.textChanged.connect(self._validate_form)
        
        grid.addWidget(ind_label, 0, 0, Qt.AlignTop)
        grid.addWidget(self.cnpj_ind_input, 0, 1)
        grid.addWidget(filial_label, 0, 2, Qt.AlignTop)
        grid.addWidget(self.cnpj_filial_input, 0, 3)
        
        layout.addLayout(grid)
        
        return card
    
    def _create_periodo_section(self) -> AnimatedCard:
        """Seção de período"""
        card = AnimatedCard()
        layout = QVBoxLayout(card)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("📅 Período")
        title.setObjectName("cardTitle")
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        layout.addWidget(title)
        
        desc = QLabel("Opcional. Formato: AAAAMMDD")
        desc.setObjectName("cardDesc")
        desc.setFont(QFont("Segoe UI", 9))
        layout.addWidget(desc)
        
        # Inputs
        grid = QGridLayout()
        grid.setSpacing(10)
        
        inicio_label = QLabel("Início")
        inicio_label.setFont(QFont("Segoe UI", 9))
        self.periodo_inicio = QLineEdit()
        self.periodo_inicio.setObjectName("secondaryInput")
        self.periodo_inicio.setPlaceholderText("20241201")
        self.periodo_inicio.setInputMask("99999999")
        
        fim_label = QLabel("Fim")
        fim_label.setFont(QFont("Segoe UI", 9))
        self.periodo_fim = QLineEdit()
        self.periodo_fim.setObjectName("secondaryInput")
        self.periodo_fim.setPlaceholderText("20241231")
        self.periodo_fim.setInputMask("99999999")
        
        grid.addWidget(inicio_label, 0, 0)
        grid.addWidget(self.periodo_inicio, 1, 0)
        grid.addWidget(fim_label, 0, 1)
        grid.addWidget(self.periodo_fim, 1, 1)
        
        layout.addLayout(grid)
        layout.addStretch()
        
        return card
    
    def _create_output_section(self) -> AnimatedCard:
        """Seção de pasta de saída"""
        card = AnimatedCard()
        layout = QVBoxLayout(card)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("💾 Pasta de Saída")
        title.setObjectName("cardTitle")
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        layout.addWidget(title)
        
        desc = QLabel("Onde os TXT serão salvos")
        desc.setObjectName("cardDesc")
        desc.setFont(QFont("Segoe UI", 9))
        layout.addWidget(desc)
        
        # Input + botão
        input_layout = QHBoxLayout()
        input_layout.setSpacing(8)
        
        self.output_input = QLineEdit()
        self.output_input.setObjectName("secondaryInput")
        self.output_input.setText(str(Path(__file__).parent.parent / "out"))
        
        open_btn = QPushButton("📁")
        open_btn.setObjectName("iconBtn")
        open_btn.setFixedSize(36, 36)
        open_btn.setToolTip("Abrir pasta")
        open_btn.clicked.connect(self.open_output_folder)
        open_btn.setCursor(Qt.PointingHandCursor)
        
        input_layout.addWidget(self.output_input, 1)
        input_layout.addWidget(open_btn)
        layout.addLayout(input_layout)
        layout.addStretch()
        
        return card
    
    def _create_layouts_section(self) -> AnimatedCard:
        """Seção de seleção de layouts"""
        card = AnimatedCard()
        layout = QVBoxLayout(card)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)
        
        # Header
        header = QHBoxLayout()
        icon = QLabel("📋")
        icon.setFont(QFont("Segoe UI", 20))
        
        title_layout = QVBoxLayout()
        title_layout.setSpacing(4)
        
        title = QLabel("Layouts a Gerar")
        title.setObjectName("cardTitle")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        
        desc = QLabel("Selecione os formatos Neogrid que deseja gerar a partir da planilha")
        desc.setObjectName("cardDesc")
        desc.setFont(QFont("Segoe UI", 10))
        desc.setWordWrap(True)
        
        title_layout.addWidget(title)
        title_layout.addWidget(desc)
        
        header.addWidget(icon)
        header.addSpacing(12)
        header.addLayout(title_layout, 1)
        layout.addLayout(header)
        
        # Grid de checkboxes
        self.layout_checks = {}
        layouts_config = {
            'RELCLI': ('Cadastro de Clientes', 'LGPD aplicado, endereços e telefones formatados', '#3B82F6'),
            'RELEST': ('Estabelecimentos', 'Dados consolidados para integração rápida', '#8B5CF6'),
            'RELPRO': ('Catálogo de Produtos', 'Códigos, EAN e preços padronizados', '#F59E0B'),
            'RELVEN': ('Equipe de Vendas', 'CPF sanitizado e contatos validados', '#10B981'),
            'VENDAS': ('Notas Fiscais', 'Itens e elo 02↔03 com validação rigorosa', '#EF4444')
        }
        
        grid = QGridLayout()
        grid.setSpacing(12)
        
        for i, (key, (name, desc_text, color)) in enumerate(layouts_config.items()):
            check_widget = self._create_layout_checkbox(key, name, desc_text, color)
            grid.addWidget(check_widget, i // 2, i % 2)
            
        layout.addLayout(grid)
        
        return card
    
    def _create_layout_checkbox(self, key: str, name: str, desc: str, color: str) -> QFrame:
        """Cria checkbox de layout estilizado"""
        frame = QFrame()
        frame.setObjectName("layoutOption")
        frame_layout = QHBoxLayout(frame)
        frame_layout.setContentsMargins(16, 12, 16, 12)
        frame_layout.setSpacing(12)
        
        # Checkbox
        checkbox = QCheckBox()
        checkbox.setChecked(key == 'RELCLI')
        checkbox.stateChanged.connect(self._validate_form)
        checkbox.setCursor(Qt.PointingHandCursor)
        self.layout_checks[key] = checkbox
        
        # Textos
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)
        
        title_label = QLabel(name)
        title_label.setFont(QFont("Segoe UI", 11, QFont.DemiBold))
        
        desc_label = QLabel(desc)
        desc_label.setObjectName("layoutDesc")
        desc_label.setFont(QFont("Segoe UI", 9))
        desc_label.setWordWrap(True)
        
        text_layout.addWidget(title_label)
        text_layout.addWidget(desc_label)
        
        frame_layout.addWidget(checkbox)
        frame_layout.addLayout(text_layout, 1)
        
        return frame
    
    def _create_logs_panel(self) -> QWidget:
        """Painel lateral de logs"""
        panel = QFrame()
        panel.setObjectName("logsPanel")
        layout = QVBoxLayout(panel)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("Console de Execução")
        title.setObjectName("panelTitle")
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        
        self.logs_count = QLabel("0 eventos")
        self.logs_count.setObjectName("badge")
        self.logs_count.setFont(QFont("Segoe UI", 9, QFont.Bold))
        
        clear_btn = QPushButton("Limpar")
        clear_btn.setObjectName("ghostBtn")
        clear_btn.clicked.connect(self.clear_logs)
        clear_btn.setCursor(Qt.PointingHandCursor)
        
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.logs_count)
        header.addWidget(clear_btn)
        
        layout.addLayout(header)
        
        # Área de logs
        self.logs_display = QPlainTextEdit()
        self.logs_display.setObjectName("logsArea")
        self.logs_display.setReadOnly(True)
        self.logs_display.setFont(QFont("Consolas", 9))
        self.logs_display.setPlaceholderText("Aguardando execução...\n\nOs logs do processamento aparecerão aqui em tempo real.")
        
        layout.addWidget(self.logs_display, 1)
        
        # Stats
        stats = QFrame()
        stats.setObjectName("statsBox")
        stats_layout = QVBoxLayout(stats)
        stats_layout.setSpacing(8)
        stats_layout.setContentsMargins(12, 12, 12, 12)
        
        stats_title = QLabel("Informações")
        stats_title.setFont(QFont("Segoe UI", 9, QFont.DemiBold))
        stats_layout.addWidget(stats_title)
        
        self.stats_label = QLabel("Pronto para iniciar")
        self.stats_label.setObjectName("statsText")
        self.stats_label.setFont(QFont("Segoe UI", 9))
        self.stats_label.setWordWrap(True)
        stats_layout.addWidget(self.stats_label)
        
        layout.addWidget(stats)
        
        return panel
    
    def _create_footer(self) -> QWidget:
        """Footer com ações principais"""
        footer = QFrame()
        footer.setObjectName("footer")
        footer.setFixedHeight(90)
        
        layout = QHBoxLayout(footer)
        layout.setContentsMargins(30, 0, 30, 0)
        layout.setSpacing(16)
        
        # Info à esquerda
        info = QVBoxLayout()
        info.setSpacing(4)
        
        self.validation_status = QLabel("⚠️ Complete os campos obrigatórios")
        self.validation_status.setObjectName("validationMsg")
        self.validation_status.setFont(QFont("Segoe UI", 10))
        
        hint = QLabel("Use F5 para validar | F9 para gerar")
        hint.setObjectName("hint")
        hint.setFont(QFont("Segoe UI", 8))
        
        info.addWidget(self.validation_status)
        info.addWidget(hint)
        
        layout.addLayout(info)
        layout.addStretch()
        
        # Botões de ação
        self.validate_btn = QPushButton("Validar Dados")
        self.validate_btn.setObjectName("secondaryBtn")
        self.validate_btn.setMinimumSize(140, 50)
        self.validate_btn.setFont(QFont("Segoe UI", 11, QFont.DemiBold))
        self.validate_btn.clicked.connect(self.validate_data)
        self.validate_btn.setCursor(Qt.PointingHandCursor)
        
        self.generate_btn = QPushButton("🚀 Gerar Arquivos TXT")
        self.generate_btn.setObjectName("primaryBtn")
        self.generate_btn.setMinimumSize(200, 50)
        self.generate_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.generate_btn.setEnabled(False)
        self.generate_btn.clicked.connect(self.generate_files)
        self.generate_btn.setCursor(Qt.PointingHandCursor)
        
        layout.addWidget(self.validate_btn)
        layout.addWidget(self.generate_btn)
        
        return footer
    
    def _create_statusbar(self):
        """Status bar minimalista"""
        statusbar = self.statusBar()
        statusbar.setObjectName("statusBar")
        
        self.status_text = QLabel("Pronto")
        self.status_text.setFont(QFont("Segoe UI", 9))
        statusbar.addWidget(self.status_text)
        
        statusbar.addPermanentWidget(QLabel("|"))
        
        self.progress = QProgressBar()
        self.progress.setObjectName("statusProgress")
        self.progress.setMaximumWidth(200)
        self.progress.setMaximumHeight(4)
        self.progress.setTextVisible(False)
        self.progress.setVisible(False)
        statusbar.addPermanentWidget(self.progress)
    
    def _format_cnpj(self, line_edit: QLineEdit):
        """Formata CNPJ com máscara visual"""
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
        
        if formatted != line_edit.text():
            line_edit.blockSignals(True)
            line_edit.setText(formatted)
            line_edit.blockSignals(False)
    
    def _get_cnpj_digits(self, line_edit: QLineEdit) -> str:
        """Extrai apenas dígitos do CNPJ"""
        return re.sub(r'\D', '', line_edit.text())
    
    def _validate_form(self):
        """Validação em tempo real"""
        excel_ok = bool(self.excel_input.text())
        filial_ok = len(self._get_cnpj_digits(self.cnpj_filial_input)) == 14
        layouts_ok = any(cb.isChecked() for cb in self.layout_checks.values())
        
        vendas_checked = self.layout_checks['VENDAS'].isChecked()
        ind_ok_for_vendas = not vendas_checked or len(self._get_cnpj_digits(self.cnpj_ind_input)) == 14
        
        all_ok = excel_ok and filial_ok and layouts_ok and ind_ok_for_vendas
        
        self.generate_btn.setEnabled(all_ok)
        
        if all_ok:
            self.validation_status.setText("✓ Tudo pronto para gerar")
            self.validation_status.setStyleSheet("color: #10B981;")
        elif not excel_ok:
            self.validation_status.setText("⚠️ Selecione um arquivo Excel")
            self.validation_status.setStyleSheet("color: #F59E0B;")
        elif not filial_ok:
            self.validation_status.setText("⚠️ Informe o CNPJ da Filial (14 dígitos)")
            self.validation_status.setStyleSheet("color: #F59E0B;")
        elif not layouts_ok:
            self.validation_status.setText("⚠️ Selecione pelo menos um layout")
            self.validation_status.setStyleSheet("color: #F59E0B;")
        elif not ind_ok_for_vendas:
            self.validation_status.setText("⚠️ VENDAS requer CNPJ da Indústria")
            self.validation_status.setStyleSheet("color: #EF4444;")
        
        return all_ok
    
    def _setup_shortcuts(self):
        """Atalhos de teclado"""
        QShortcut(QKeySequence("Ctrl+O"), self, self.select_excel)
        QShortcut(QKeySequence("F5"), self, self.validate_data)
        QShortcut(QKeySequence("F9"), self, self.generate_files)
        QShortcut(QKeySequence("Ctrl+L"), self, self.clear_logs)
    
    def select_excel(self):
        """Seleciona arquivo Excel"""
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Selecionar Planilha Excel",
            "",
            "Excel (*.xlsx *.xls);;Todos (*)"
        )
        if path:
            self.excel_input.setText(path)
            self.add_log_entry(f"Arquivo selecionado: {Path(path).name}", 'info')
    
    def open_output_folder(self):
        """Abre pasta de saída"""
        path = Path(self.output_input.text())
        try:
            if path.exists():
                if sys.platform == "win32":
                    os.startfile(str(path))
                elif sys.platform == "darwin":
                    os.system(f"open '{path}'")
                else:
                    os.system(f"xdg-open '{path}'")
            else:
                QMessageBox.information(self, "Info", "A pasta será criada ao gerar os arquivos.")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao abrir pasta:\n{str(e)}")
    
    def add_log_entry(self, message: str, level: str = 'info'):
        """Adiciona entrada nos logs com cor"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        color_map = {
            'success': '#10B981',
            'warning': '#F59E0B',
            'error': '#EF4444',
            'info': '#6B7280'
        }
        
        color = color_map.get(level, '#6B7280')
        formatted = f'<span style="color: {color};">[{timestamp}]</span> {message}'
        
        self.logs_display.appendHtml(formatted)
        
        # Atualiza contador
        count = self.logs_display.document().lineCount()
        self.logs_count.setText(f"{count} eventos")
    
    def clear_logs(self):
        """Limpa logs"""
        self.logs_display.clear()
        self.logs_count.setText("0 eventos")
    
    def validate_data(self):
        """Valida dados"""
        if not self._validate_form():
            QMessageBox.warning(self, "Validação", "Complete os campos obrigatórios primeiro.")
            return
        
        if self.is_processing:
            return
        
        self._run_engine('validate')
    
    def generate_files(self):
        """Gera arquivos TXT"""
        if not self._validate_form():
            return
        
        if self.is_processing:
            return
        
        reply = QMessageBox.question(
            self,
            "Confirmar Geração",
            "Gerar arquivos TXT agora?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            self._run_engine('generate')
    
    def _run_engine(self, mode: str):
        """Executa motor Python"""
        self.is_processing = True
        self.validate_btn.setEnabled(False)
        self.generate_btn.setEnabled(False)
        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self.status_text.setText("Processando..." if mode == 'generate' else "Validando...")
        self.clear_logs()
        
        # Encontra engine
        if getattr(sys, 'frozen', False):
            base = Path(sys.executable).parent
        else:
            base = Path(__file__).parent.parent
        
        engine = base / "engine" / "excel2neogrid.py"
        
        if not engine.exists():
            QMessageBox.critical(self, "Erro", f"Motor não encontrado:\n{engine}")
            self._reset_ui()
            return
        
        # Monta comando
        cmd = [
            sys.executable,
            str(engine),
            "--excel", self.excel_input.text(),
            "--out", self.output_input.text(),
            "--cnpj-filial", self._get_cnpj_digits(self.cnpj_filial_input),
            "--layouts", ",".join([k for k, v in self.layout_checks.items() if v.isChecked()])
        ]
        
        cnpj_ind = self._get_cnpj_digits(self.cnpj_ind_input)
        if cnpj_ind:
            cmd.extend(["--cnpj-ind", cnpj_ind])
        
        inicio = self.periodo_inicio.text().replace("_", "")
        if inicio and len(inicio) == 8:
            cmd.extend(["--periodo-inicio", inicio])
        
        fim = self.periodo_fim.text().replace("_", "")
        if fim and len(fim) == 8:
            cmd.extend(["--periodo-fim", fim])
        
        cmd.append(f"--{mode}")
        
        self.add_log_entry(f"Iniciando {mode}...", 'info')
        
        # Conecta finalização
        self.runner.finished.disconnect()
        self.runner.finished.connect(lambda code, status: self._on_complete(code, mode))
        
        self.runner.start(cmd[0], cmd[1:])
    
    def _on_complete(self, code: int, mode: str):
        """Callback de conclusão"""
        self._reset_ui()
        
        if code == 0:
            QMessageBox.information(
                self,
                "Sucesso",
                f"{'Validação' if mode == 'validate' else 'Geração'} concluída!\n\n"
                f"Verifique os logs para detalhes."
            )
            self.stats_label.setText(f"Última execução: {datetime.now().strftime('%H:%M:%S')}")
        else:
            QMessageBox.critical(
                self,
                "Erro",
                f"Processo finalizado com erros.\n\nCódigo: {code}\nVerifique os logs."
            )
    
    def _reset_ui(self):
        """Restaura UI após processamento"""
        self.is_processing = False
        self.validate_btn.setEnabled(True)
        self._validate_form()
        self.progress.setVisible(False)
        self.status_text.setText("Pronto")
    
    def toggle_theme(self):
        """Alterna tema"""
        self.is_dark_theme = not self.is_dark_theme
        self.settings.setValue("dark_theme", self.is_dark_theme)
        self._apply_stylesheet()
        self.theme_btn.setText("☀️" if self.is_dark_theme else "🌙")
    
    def _apply_stylesheet(self):
        """Aplica stylesheet profissional"""
        if getattr(sys, 'frozen', False):
            base = Path(sys.executable).parent
        else:
            base = Path(__file__).parent
        
        theme_file = base / "styles" / ("dark.qss" if self.is_dark_theme else "light.qss")
        
        if theme_file.exists():
            with open(theme_file, 'r', encoding='utf-8') as f:
                self.setStyleSheet(f.read())
    
    def _restore_session(self):
        """Restaura sessão anterior"""
        last_excel = self.settings.value("last_excel", "")
        if last_excel and Path(last_excel).exists():
            self.excel_input.setText(last_excel)
        
        self.cnpj_ind_input.setText(self.settings.value("cnpj_ind", "03887830009046"))
        self.cnpj_filial_input.setText(self.settings.value("cnpj_filial", ""))
        self.output_input.setText(self.settings.value("output_dir", str(Path(__file__).parent.parent / "out")))
        
        layouts_json = self.settings.value("layouts", "{}")
        try:
            layouts_dict = json.loads(layouts_json)
            for k, v in layouts_dict.items():
                if k in self.layout_checks:
                    self.layout_checks[k].setChecked(v)
        except:
            pass
    
    def closeEvent(self, event):
        """Salva sessão ao fechar"""
        self.settings.setValue("last_excel", self.excel_input.text())
        self.settings.setValue("cnpj_ind", self.cnpj_ind_input.text())
        self.settings.setValue("cnpj_filial", self.cnpj_filial_input.text())
        self.settings.setValue("output_dir", self.output_input.text())
        
        layouts = {k: v.isChecked() for k, v in self.layout_checks.items()}
        self.settings.setValue("layouts", json.dumps(layouts))
        
        event.accept()


def main():
    """Ponto de entrada"""
    try:
        # High DPI support (Qt 6 já tem isso habilitado por padrão, mas mantemos para compatibilidade)
        if hasattr(Qt, 'AA_EnableHighDpiScaling'):
            QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
        if hasattr(Qt, 'AA_UseHighDpiPixmaps'):
            QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
        
        # Habilita High DPI scaling no Qt 6 (método novo)
        QApplication.setHighDpiScaleFactorRoundingPolicy(
            Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
        )
        
        app = QApplication(sys.argv)
        app.setApplicationName("Excel para Neogrid")
        app.setOrganizationName("Neogrid")
        app.setStyle("Fusion")
        
        window = NeogridMainWindow()
        window.show()
        window.raise_()  # Força a janela para frente
        window.activateWindow()  # Ativa a janela
        
        sys.exit(app.exec())
    except Exception as e:
        print(f"\n❌ ERRO AO INICIAR APLICAÇÃO:")
        print(f"   {type(e).__name__}: {str(e)}")
        print(f"\n📋 Detalhes técnicos:")
        import traceback
        traceback.print_exc()
        print(f"\n💡 Soluções:")
        print(f"   1. Verifique se PySide6 está instalado: py -m pip install PySide6")
        print(f"   2. Reinstale as dependências: py -m pip install -r requirements.txt --force-reinstall")
        print(f"   3. Execute o teste: py test_gui.py")
        input("\nPressione Enter para sair...")
        sys.exit(1)


if __name__ == "__main__":
    main()

