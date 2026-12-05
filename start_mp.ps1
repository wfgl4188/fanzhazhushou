# ============================================================
#  反诈助手 - 微信小程序端一键启动
#  启动: npm run dev:mp-weixin 编译 -> 自动用微信开发者工具打开
#  用法:
#    双击 start_mp.bat
#    start_mp.ps1 -Check   仅环境预检, 不启动
# ============================================================
param([switch]$Check)

$USERAPP   = 'C:\Users\fgl\Desktop\暑期teamwork\fanzhazhushou-main\fanzhazhushou-main\反诈助手'
$WX_CLI    = 'C:\Program Files (x86)\Tencent\微信web开发者工具\cli.bat'
$MP_PROJECT = Join-Path $USERAPP 'dist\dev\mp-weixin'

function Col($text, $color) { if ($color) { Write-Host $text -ForegroundColor $color } else { Write-Host $text } }
function Check-Path($p, $label) {
    if ($p -and (Test-Path -LiteralPath $p)) { Col "[OK] $label" 'Green' }
    else { Col "[缺失] $label => $p" 'Red' }
}
function New-RunBat([string]$name, [string[]]$lines) {
    $bat = Join-Path $PSScriptRoot $name
    [System.IO.File]::WriteAllText($bat, ($lines -join "`r`n"), [System.Text.Encoding]::Default)
    return $bat
}

Col '========== 小程序端预检 ==========' 'Cyan'
Check-Path $USERAPP '小程序源码目录'
Check-Path (Join-Path $USERAPP 'node_modules') 'node_modules'
Check-Path $WX_CLI '微信开发者工具 cli'
if ($Check) { Col "`n==== 预检完成(未启动) ====" 'Cyan'; exit }

Col "`n========== 启动小程序端 ==========" 'Cyan'
if (-not (Test-Path -LiteralPath (Join-Path $MP_PROJECT 'project.config.json'))) {
    Col '[启动] 小程序编译 (独立窗口) ...' 'Yellow'
    $mpBat = New-RunBat '_run_mp.bat' @(
        'title MiniProgram-compile',
        ('cd /d "' + $USERAPP + '"'),
        'npm run dev:mp-weixin'
    )
    Start-Process cmd.exe -ArgumentList '/k', $mpBat
} else { Col '[跳过] 编译产物已存在' 'Cyan' }

Col '[等待] 等待编译产物生成(最多90秒) ...' 'Yellow'
$deadline = (Get-Date).AddSeconds(90)
while ((Get-Date) -lt $deadline) {
    if (Test-Path -LiteralPath (Join-Path $MP_PROJECT 'project.config.json')) { break }
    Start-Sleep 2
}
if (Test-Path -LiteralPath (Join-Path $MP_PROJECT 'project.config.json')) {
    Col '[完成] 编译产物已生成, 打开微信开发者工具 ...' 'Green'
    $cliBat = New-RunBat '_run_wxopen.bat' @('"' + $WX_CLI + '" open --project "' + $MP_PROJECT + '"')
    Start-Process cmd.exe -ArgumentList '/c', $cliBat
} else {
    Col '[提示] 90 秒内未检测到编译产物, 请查看小程序编译窗口日志' 'Yellow'
}
