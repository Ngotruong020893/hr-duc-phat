# Cài hệ HR Đức Phát trên Windows. Chạy lại được; không ghi đè .env, sổ việc hay dữ liệu đã có.
# Dùng: powershell -ExecutionPolicy Bypass -File .\cai-dat.ps1 [-KiemThuDayDu]
param([switch]$KiemThuDayDu)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$env:PYTHONUTF8 = '1'
Set-Location -LiteralPath $PSScriptRoot

function Find-Uv {
    $c = Get-Command uv -ErrorAction SilentlyContinue
    if ($c) { return $c.Source }
    foreach ($p in "$env:USERPROFILE\.local\bin\uv.exe", "$env:LOCALAPPDATA\Microsoft\WinGet\Links\uv.exe") { if (Test-Path $p) { return $p } }
    return $null
}

Write-Host '1/4  Tìm uv (trình quản lý Python)'
$uv = Find-Uv
if (-not $uv) {
    Write-Host '     Chưa có uv. Mở PowerShell mới rồi chạy: winget install --id astral-sh.uv -e' -ForegroundColor Yellow
    exit 1
}
Write-Host "     $(& $uv --version)"

Write-Host '2/4  Cài Python và thư viện theo uv.lock'
& $uv sync --locked --project "$PSScriptRoot\_CONG_CU"
if ($LASTEXITCODE) { Write-Host '     uv sync lỗi. Kiểm tra mạng rồi chạy lại.' -ForegroundColor Red; exit 1 }
$py = "$PSScriptRoot\_CONG_CU\.venv\Scripts\python.exe"

Write-Host '3/4  Tạo cấu hình máy này (giữ nguyên nếu đã có)'
if (Test-Path .env) { Write-Host '     .env đã có, giữ nguyên' } else { Copy-Item .env.example .env; Write-Host '     Đã tạo .env từ .env.example' }
New-Item -ItemType Directory -Force _NOI_DUNG_PAGE_TUYEN_DUNG | Out-Null
Get-ChildItem _CONG_CU\mau_page\*.md | ForEach-Object {
    if (-not (Test-Path -LiteralPath "_NOI_DUNG_PAGE_TUYEN_DUNG\$($_.Name)")) { Copy-Item -LiteralPath $_.FullName _NOI_DUNG_PAGE_TUYEN_DUNG }
}

Write-Host '4/4  Kiểm nhanh'
& $py -B _VAN_HANH_HCNS\dong_co\hcns.py kiem-quy-trinh
$a = $LASTEXITCODE
& $py -B _VAN_HANH_HCNS\dong_co\hcns.py kiem-tac-nhan
$b = $LASTEXITCODE
$ma = $a + $b
if ($KiemThuDayDu) {
    Push-Location _CONG_CU; & $py -m pytest -q -p no:cacheprovider tests; $ma += $LASTEXITCODE; Pop-Location
    Push-Location _VAN_HANH_HCNS\kiem_thu; & $py -m pytest -q -p no:cacheprovider .; $ma += $LASTEXITCODE; Pop-Location
}
if ($ma) { Write-Host 'CÀI CHƯA ĐẠT: xem dòng lỗi ở trên.' -ForegroundColor Red; exit 1 }
Write-Host 'CÀI XONG. Chạy thử: powershell -ExecutionPolicy Bypass -File .\khoi-chay.ps1' -ForegroundColor Green
