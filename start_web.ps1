# ============================================================
#  反诈助手 - Web端(管理后台)一键启动
#  启动: npm run dev -> :5173
#  用法:
#    双击 start_web.bat
#    start_web.ps1 -Check   仅环境预检, 不启动
# ============================================================
param([switch]$Check)

$ADMINAPP = 'C:\Users\fgl\Desktop\暑期teamwork\fanzhazhushou-main\fanzhazhushou-main\反诈助手后台'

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

Col '========== Web端(管理后台)预检 ==========' 'Cyan'
Check-Path $ADMINAPP '管理后台目录'
Check-Path (Join-Path $ADMINAPP 'node_modules') 'node_modules'
Test-Port 5173 '管理后台'
if ($Check) { Col "`n==== 预检完成(未启动) ====" 'Cyan'; exit }

Col "`n========== 启动 Web端(管理后台) ==========" 'Cyan'
if (Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction SilentlyContinue) {
    Col '[跳过] 管理后台 5173 已在运行' 'Cyan'
} else {
    Col '[启动] 管理后台 :5173 (独立窗口) ...' 'Yellow'
    $adBat = New-RunBat '_run_web.bat' @(
        'title Admin(5173)',
        ('cd /d "' + $ADMINAPP + '"'),
        'npm run dev'
    )
    Start-Process cmd.exe -ArgumentList '/k', $adBat
}
Start-Sleep 6
Test-Port 5173 '管理后台'
Col "`n管理后台地址: http://localhost:5173  (账号 admin / Admin@123456)" 'Green'
