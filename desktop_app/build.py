"""
Script para criar executável .exe usando PyInstaller
"""

import sys
import os
import subprocess
from pathlib import Path

try:
    import PyInstaller.__main__
except ImportError:
    print("PyInstaller não instalado. Instale com: pip install pyinstaller")
    sys.exit(1)

# Caminhos
base_dir = Path(__file__).parent
engine_dir = base_dir.parent / "engine"
rules_dir = engine_dir / "rules"

# Verifica se os arquivos existem
if not rules_dir.exists():
    print(f"Erro: Pasta de regras não encontrada: {rules_dir}")
    sys.exit(1)

# Arquivos de dados a incluir (formato Windows: src;dst)
datas = []
for yaml_file in ["relcli.yaml", "relest.yaml", "relpro.yaml", "relven.yaml", "vendas.yaml"]:
    src = str(rules_dir / yaml_file)
    if os.path.exists(src):
        datas.append(f"{src};engine/rules")
    else:
        print(f"Aviso: Arquivo não encontrado: {src}")

if not datas:
    print("Erro: Nenhum arquivo de regra encontrado!")
    sys.exit(1)

# Converte para formato PyInstaller (separador depende do OS)
if sys.platform == "win32":
    datas_str = " ".join([f'--add-data="{d}"' for d in datas])
else:
    datas_str = " ".join([f"--add-data={d.replace(';', ':')}" for d in datas])

# Comando PyInstaller
cmd = [
    str(base_dir / "ExcelConverter.py"),
    "--name=ExcelConverter",
    "--onefile",
    "--windowed",  # Sem console
    "--hidden-import=pandas",
    "--hidden-import=openpyxl",
    "--hidden-import=yaml",
    "--hidden-import=PySide6",
    "--hidden-import=PySide6.QtCore",
    "--hidden-import=PySide6.QtGui",
    "--hidden-import=PySide6.QtWidgets",
    "--collect-all=PySide6",
    "--collect-all=pandas",
    "--clean",
] + [f"--add-data={d}" for d in datas]

print("🔨 Construindo executável...")
print(f"📁 Incluindo {len(datas)} arquivos de regras...")

# Executa PyInstaller usando sys.executable para garantir compatibilidade
result = subprocess.run(
    [sys.executable, "-m", "PyInstaller"] + cmd,
    cwd=base_dir,
    capture_output=False
)

if result.returncode == 0:
    print("\n✅ Executável criado em: dist/ExcelConverter.exe")
    print("📦 Tamanho aproximado: 50-100 MB (inclui Python e todas dependências)")
else:
    print("\n❌ Erro ao criar executável")
    sys.exit(1)

