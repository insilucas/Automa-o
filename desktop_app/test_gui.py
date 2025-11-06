"""
Teste rápido para verificar se PySide6 está funcionando
"""

import sys

print("Testando importações...")

try:
    from PySide6.QtWidgets import QApplication, QMainWindow, QLabel
    from PySide6.QtCore import Qt
    print("✓ PySide6 importado com sucesso")
except ImportError as e:
    print(f"✗ Erro ao importar PySide6: {e}")
    print("\nInstale com: pip install PySide6")
    sys.exit(1)

print("\nCriando janela de teste...")

app = QApplication(sys.argv)

window = QMainWindow()
window.setWindowTitle("Teste PySide6")
window.resize(400, 200)

label = QLabel("✓ PySide6 está funcionando!\n\nSe você vê esta janela,\na aplicação principal deve funcionar.")
label.setAlignment(Qt.AlignCenter)
label.setStyleSheet("font-size: 14px; padding: 20px;")

window.setCentralWidget(label)
window.show()

print("✓ Janela criada e exibida")
print("\nFechando a janela encerrará o teste.")

sys.exit(app.exec())

