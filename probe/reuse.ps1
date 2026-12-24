$probe = "$PWD/probe"
foreach ($version in "main", "fix") {
    "`n######## new tests with the server code of $version"
    if ($version -eq "main") { Copy-Item ../fix/tests/test_process_kill_reused_pid.py ../main/tests/ }
    Push-Location "../$version"
    1..3 | ForEach-Object { uv run --frozen --extra dev pytest -q -rA tests/test_process_kill_reused_pid.py 2>&1 | Select-String "^PASSED|^FAILED|^E  +|^\d+ (passed|failed)" }
    "`n######## real PIDs: $version"
    uv run --frozen --extra dev python "$probe/reuse.py" 75
    "`n######## time: $version"
    uv run --frozen --extra dev python "$probe/cost.py"
    Pop-Location
}
exit 0
