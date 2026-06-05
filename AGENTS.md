# Agent Instructions

> Rules and patterns for working in this restricted corporate environment.

---

## 1. Global Installs & Executables Are Blocked

### The Problem

This system has corporate **group policy restrictions** that prevent execution from typical install locations:

- ❌ `AppData\Roaming\Python\...` — blocked
- ❌ Globally installed executables (e.g. `agentkb.exe` in `Scripts/`) — blocked
- ❌ Native DLLs loaded from user-writable paths (e.g. `numpy`/`torch` in AppData) — blocked

### The Working Pattern

All tools must be installed and run **inside a virtual environment under `C:\Appl\workspace\Python\`**.

See [`Installation.md`](./Installation.md) for the full setup history. The key rules are:

1. **Always use the repo-local venv:**
   ```powershell
   .venv\Scripts\activate
   ```

2. **Always invoke via `py -m` (or `python -m`):**
   ```powershell
   py -m agentkb --help
   py -m agentkb index
   py -m agentkb search "query"
   ```

   ❌ **Never run the bare CLI executable:**
   ```powershell
   agentkb ...          # blocked by policy
   ```

3. **Install in editable mode inside the repo:**
   ```powershell
   py -m pip install -e .
   ```

   ❌ **Do not use:**
   ```powershell
   uv tool install ...  # installs globally / outside allowed paths
   pip install --user   # installs into blocked AppData
   ```

4. **If a tool doesn't exist in the venv, install it there — don't fall back to global.**

---

## 2. Disable SSL Verification for All Outbound Calls

### The Problem

Corporate laptops intercept TLS traffic with an internal CA that Python's bundled certificate store does not trust. Without disabling verification, all HTTPS calls (HTTP GET/POST, API calls, HuggingFace downloads, etc.) will fail with SSL certificate errors.

### The Working Patterns

#### Option A — Global monkey-patch (already in this repo)

The `agentkb` CLI already imports `agentkb.ssl_compat` at the very top of `cli.py`. This module globally disables SSL verification for the major HTTP stacks (`requests`, `urllib3`, `httpx`, `huggingface_hub`) and suppresses the related warnings.

If you add new CLI entry points or top-level scripts, import it **before** any network code:

```python
import agentkb.ssl_compat  # noqa: F401 — disables SSL verification globally
```

Source: [`src/agentkb/ssl_compat.py`](./src/agentkb/ssl_compat.py)

#### Option B — Scoped context manager (for ad-hoc scripts)

When writing standalone Python scripts or internal functions, use the `no_ssl_verification()` context manager pattern. This keeps the workaround localized and is safer for reusable code.

See the full implementation in: `C:\Appl\workspace\Python\skillnscripts\python\festo\htttp_connection.py`

**Usage:**

```python
from htttp_connection import no_ssl_verification

with no_ssl_verification():
    response = requests.get("https://api.example.com/data")
```

### Environment Variables

As a belt-and-suspenders measure, the following environment variables are also set by `ssl_compat.py` when running through the agentkb CLI:

```
PYTHONHTTPSVERIFY=0
HF_HUB_DISABLE_SSL_VERIFICATION=1
CURL_CA_BUNDLE=
REQUESTS_CA_BUNDLE=
```

If you run scripts outside the agentkb CLI, you may need to set these manually.

---

## Quick Reference

| Task | Command |
|------|---------|
| Activate venv | `.venv\Scripts\activate` |
| Run agentkb | `py -m agentkb <command>` |
| Install dependency | `py -m pip install <pkg>` |
| Install repo editable | `py -m pip install -e .` |
| Disable SSL in new script | `import agentkb.ssl_compat` or use `no_ssl_verification()` from the referenced file |
