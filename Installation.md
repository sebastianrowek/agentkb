# ✅ AgentKB Dev Setup (Windows, restricted environment)

## 📌 Context

# - System has corporate restrictions:
#   - Executables in AppData → ❌ blocked
#   - Native DLLs (numpy/torch) in AppData → ❌ blocked
# - Allowed execution path:
#   - ✅ C:\Appl\workspace\Python\...
# - Using PowerShell + Windows + Python 3.11
# - Using:
#   - ✅ "py -m ..." (IMPORTANT — always use this)

# ------------------------------------------------------------

# ✅ Final Working Approach

# Key idea:
# Install + run everything inside a virtual environment in C:\Appl

# ------------------------------------------------------------

# 🚀 Setup Steps (already completed)

# 1. Clone repo into allowed location
cd C:\Appl\workspace\Python
git clone https://github.com/Isaac-Flath/agentkb.git
cd agentkb

# 2. Create virtual environment (inside repo)
py -m venv .venv

# 3. Activate venv
.venv\Scripts\activate

# 4. Install in editable mode (IMPORTANT for dev)
py -m pip install -e .

# ------------------------------------------------------------

# ✅ How to run (DO THIS ALWAYS)

# Run via module:
py -m agentkb ...

# Example:
py -m agentkb --help
py -m agentkb wiki init

# DO NOT use:
# agentkb ...
# (blocked by policy)

# ------------------------------------------------------------

# ✅ Verified Working Commands

py -m agentkb --help
py -m agentkb wiki init

# ------------------------------------------------------------

# ✅ Key Rules

# MUST:
# - Activate venv before working:
.venv\Scripts\activate

# - Always run:
# py -m agentkb ...

# MUST NOT:
# - Use uv tool install
# - Use pip install --user
# - Install into AppData
# - Run CLI executable (agentkb.exe)

# ------------------------------------------------------------

# ✅ Why this works

# All dependencies (numpy, torch, etc.) are installed in:
# C:\Appl\workspace\Python\agentkb\.venv\

# → Allowed by corporate policies
# → DLLs can load successfully
# → Avoids AppData restrictions

# ------------------------------------------------------------

# ✅ Development Mode

# Source code location:
# src/agentkb/

# Editable install (-e):
# → changes to code apply immediately

# ------------------------------------------------------------

# ✅ Current State

# ✅ Repo cloned
# ✅ Venv created
# ✅ Editable install working
# ✅ Running via py -m agentkb
# ✅ DLL issues resolved

# ------------------------------------------------------------

# ✅ Next Steps

# Initialize wiki:
py -m agentkb wiki init

# Add test content (manual Markdown)

# Index:
py -m agentkb index

# Search:
py -m agentkb search "your query"

# ------------------------------------------------------------