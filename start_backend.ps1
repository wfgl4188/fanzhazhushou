# ============================================================
#  反诈助手 - 后端一键启动
#  启动: MySQL -> AI网关(8100) -> 后端(8001)
#  用法:
#    双击 start_backend.bat
#    start_backend.ps1 -Check   仅环境预检, 不启动
# ============================================================
param([switch]$Check)

$BACKEND    = 'C:\Users\fgl\Desktop\暑期teamwork\fanzhazhushou-main\fanzhazhushou-main\backend'
$GATEWAY    = Join-Path $BACKEND 'local_ai_gateway\gateway.py'
$BACKEND_PY = Join-Path $BACKEND '.venv\Scripts\python.exe'
$MARVIS_BASE = 'E:\Program Files\Tencent\Marvis\MarvisAgent'
$GATEWAY_PYTHONPATH = 'C:\localai\.venv\Lib\site-packages'
$MySQLService = 'MySQL80'

# 自动探测可运行的 Marvis runtime python (按目录时间取最新, 且必须能真正执行)
function Get-MarvisPython {
    $cands = Get-ChildItem $MARVIS_BASE -Directory -ErrorAction SilentlyContinue | ForEach-Object {
        $p = Join-Path $_.FullName 'runtime\python311\python.exe'
        if (Test-Path -LiteralPath $p) { [pscustomobject]@{ Path = $p; T = (Get-Item -LiteralPath $p).LastWriteTime } }
    } | Sort-Object T -Descending
    foreach ($c in $cands) {
        $ok = $false
        try { & $c.Path --version 2>$null | Out-Null; $ok = ($LASTEXITCODE -eq 0) } catch { $ok = $false }
        if ($ok) { return $c.Path }
    }
    return $null
}
$MARVIS_PY = Get-MarvisPython

function Col($text, $color) { if ($color) { Write-Host $text -ForegroundColor $color } else { Write-Host $text } }
function Test-Port($port, $label) {
    $r = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($r) { Col "[运行中] $label 已监听 :$port" 'Green' }
    else { Col "[未启动] $label 未监听 :$port" 'Yellow' }
}
function Check-Path($p, $label) {
    if ($p -and (Test-Path -LiteralPath $p)) { Col "[OK] $label" 'Green' }
    else { Col "[缺失] $label => $p" 'Red' }
}
function New-RunBat([string]$name, [string[]]$lines) {
    $bat = Join-Path $PSScriptRoot $name
    [System.IO.File]::WriteAllText($bat, ($lines -join "`r`n"), [System.Text.Encoding]::Default)
    return $bat
}

Col '========== 后端环境预检 ==========' 'Cyan'
Check-Path $BACKEND    '后端目录'
Check-Path $GATEWAY    'AI网关 gateway.py'
Check-Path $BACKEND_PY '后端虚拟环境 python'
Check-Path $MARVIS_PY  'Marvis runtime python'
$mysql = Get-Service -Name $MySQLService -ErrorAction SilentlyContinue
if ($mysql) { Col "[OK] MySQL 服务[$MySQLService] 状态: $($mysql.Status)" 'Green' }
else { Col "[缺失] 未找到 MySQL 服务 $MySQLService" 'Red' }
Test-Port 8100 'AI网关'
Test-Port 8001 '后端'
if ($Check) { Col "`n==== 预检完成(未启动) ====" 'Cyan'; exit }

if (-not $MARVIS_PY) { Col '[错误] 未找到可运行的 Marvis runtime python, 无法启动网关' 'Red'; exit 1 }
if (-not $mysql) { Col '[错误] MySQL 服务不存在, 无法继续' 'Red'; exit 1 }

Col "`n========== 启动后端 ==========" 'Cyan'

if ($mysql.Status -ne 'Running') {
    Col '[启动] 启动 MySQL 服务 ...' 'Yellow'
    Start-Service -Name $MySQLService
    Start-Sleep 3
}
Col '[完成] MySQL 已就绪' 'Green'

if (-not (Get-NetTCPConnection -LocalPort 8100 -State Listen -ErrorAction SilentlyContinue)) {
    Col '[启动] AI 网关 :8100 (独立窗口) ...' 'Yellow'
    $gwBat = New-RunBat '_run_gateway.bat' @(
        'title AI-Gateway(8100)',
        ('set PYTHONPATH=' + $GATEWAY_PYTHONPATH),
        'set PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION=python',
        ('"' + $MARVIS_PY + '" "' + $GATEWAY + '" --host 127.0.0.1 --port 8100')
    )
    Start-Process cmd.exe -ArgumentList '/k', $gwBat
} else { Col '[跳过] 网关 8100 已在运行' 'Cyan' }

if (-not (Get-NetTCPConnection -LocalPort 8001 -State Listen -ErrorAction SilentlyContinue)) {
    Col '[启动] 后端 :8001 (独立窗口) ...' 'Yellow'
    $beBat = New-RunBat '_run_backend.bat' @(
        'title Backend(8001)',
        ('cd /d "' + $BACKEND + '"'),
        '".venv\Scripts\python.exe" -m uvicorn app.main:app --host 0.0.0.0 --port 8001'
    )
    Start-Process cmd.exe -ArgumentList '/k', $beBat
} else { Col '[跳过] 后端 8001 已在运行' 'Cyan' }

Start-Sleep 6
Col "`n========== 后端状态汇总 ==========" 'Cyan'
Test-Port 8100 'AI网关'
Test-Port 8001 '后端'
