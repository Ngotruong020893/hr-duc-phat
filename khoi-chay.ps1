# Khởi chạy bằng dữ liệu giả.
#   khoi-chay.ps1             dựng vùng mẫu, in các việc đang chờ duyệt
#   khoi-chay.ps1 -Dashboard  mở Dashboard dữ liệu giả ở http://127.0.0.1:8765 (Ctrl+C để dừng)
#   khoi-chay.ps1 -Claude     mở Claude Code tại thư mục này với các biến trong .env
param([switch]$Dashboard, [switch]$Claude)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$env:PYTHONUTF8 = '1'
Set-Location -LiteralPath $PSScriptRoot
$py = "$PSScriptRoot\_CONG_CU\.venv\Scripts\python.exe"
if (-not (Test-Path $py)) { Write-Host 'Chưa cài. Chạy cai-dat.ps1 trước.' -ForegroundColor Yellow; exit 1 }
if (Test-Path .env) {
    Get-Content .env -Encoding UTF8 | ForEach-Object {
        if ($_ -match '^\s*([A-Z_]+)\s*=\s*(.+?)\s*$') { Set-Item "env:$($Matches[1])" $Matches[2] }
    }
}
if ($Claude) {
    $c = Get-Command claude -ErrorAction SilentlyContinue
    if (-not $c) { Write-Host 'Chưa thấy lệnh claude. Cài Claude Code, hoặc mở thư mục này trong ứng dụng Claude, thẻ Code.' -ForegroundColor Yellow; exit 1 }
    & $c.Source; exit $LASTEXITCODE
}
if ($Dashboard) { & $py -B _VAN_HANH_HCNS\dashboard\may_chu.py --mo; exit $LASTEXITCODE }
& $py -B _VAN_HANH_HCNS\kiem_thu\tao_mau.py _VAN_HANH_HCNS mau | Out-Null
if ($LASTEXITCODE) { exit 1 }
& $py -B _VAN_HANH_HCNS\dong_co\hcns.py --thu mau cho-duyet
exit $LASTEXITCODE
