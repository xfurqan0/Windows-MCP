$probe = "$PWD/probe"
Push-Location ../fix
"######## all tests"
uv run --frozen --extra dev pytest -q 2>&1 | Select-String "^FAILED|^ERROR|^\d+ (passed|failed)"
"######## ruff"
uvx ruff check src/windows_mcp/process tests/test_process_kill.py tests/test_process_kill_self.py tests/test_process_kill_reused_pid.py
uvx ruff format --check tests/test_process_kill_reused_pid.py tests/test_process_kill.py tests/test_process_kill_self.py
"######## eight threads: fix"
uv run --frozen --extra dev python "$probe/parallel.py"
Pop-Location; Push-Location ../main
"######## eight threads: main"
uv run --frozen --extra dev python "$probe/parallel.py"
Pop-Location; Push-Location ../fix
"######## without administrator rights"
$python = "$PWD/.venv/Scripts/python.exe"
"@`"$python`" `"$probe\cost.py`" > `"$probe\limited.txt`" 2>&1" | Set-Content -Encoding ascii "$probe/limited.cmd"
runas /trustlevel:0x20000 "cmd /c $probe\limited.cmd"
Start-Sleep 75
Get-Content "$probe/limited.txt"
"######## oldest psutil"
uv pip install -q "psutil==7.0.0"
.venv/Scripts/python.exe -m pytest -q tests/test_process_kill.py tests/test_process_kill_self.py tests/test_process_kill_reused_pid.py 2>&1 | Select-String "^FAILED|^E  +|^\d+ (passed|failed)"
.venv/Scripts/python.exe "$probe/cost.py"
Pop-Location
exit 0
