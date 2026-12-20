@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
set UV_LINK_MODE=copy
if not exist .lab\Scripts\python.exe (
 python -m venv .venv || exit /b 1
 .venv\Scripts\python -m pip install uv==0.14.0 || exit /b 1
 .venv\Scripts\uv venv --python 3.12 .lab || exit /b 1
)
.lab\Scripts\python -c "import importlib.util as i,sys;sys.exit(0 if all(i.find_spec(x) for x in ['evalscope','fastapi','httpx2','uvicorn','playwright']) else 1)" || .venv\Scripts\uv pip install --python .lab\Scripts\python.exe -r requirements.txt || exit /b 1
if not defined LAB_PORT set LAB_PORT=8767
.lab\Scripts\python v3_store.py %*
