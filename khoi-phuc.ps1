# Khôi phục dữ liệu riêng từ gói đã mã hóa. Chạy lại được, không ghi đè tệp đang có, không in khóa.
# Dùng: powershell -ExecutionPolicy Bypass -File .\khoi-phuc.ps1 -Goi "D:\duong-dan-goi" [-TepKhoa "E:\khoa.txt"]
#       [-DuAn "D:\HR Đức Phát"] [-KemDuLieuThu] [-ChiDoiChieu]
param(
    [Parameter(Mandatory)][string]$Goi,
    [string]$TepKhoa,
    [string]$DuAn,
    [string]$NhatKyClaude,
    [string]$DuLieuThu,
    [switch]$KemDuLieuThu,
    [switch]$ChiDoiChieu
)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$env:PYTHONUTF8 = '1'
$py = "$PSScriptRoot\_CONG_CU\.venv\Scripts\python.exe"
if (-not (Test-Path $py)) { Write-Host 'Chưa cài. Chạy cai-dat.ps1 trước.' -ForegroundColor Yellow; exit 1 }
$o = if (Test-Path 'D:\') { 'D:\' } else { "$env:USERPROFILE\" }
if (-not $DuAn) { $DuAn = $o + 'HR Đức Phát' }
if (-not $DuLieuThu) { $DuLieuThu = $o + 'HR_THU' }
$DuAn = [IO.Path]::GetFullPath($DuAn).TrimEnd('\')
$kho = [IO.Path]::GetFullPath($PSScriptRoot).TrimEnd('\')
if (("$DuAn\").StartsWith("$kho\", 'OrdinalIgnoreCase')) { Write-Host 'Nơi đặt dữ liệu riêng phải nằm ngoài thư mục Git.' -ForegroundColor Red; exit 1 }
if (-not $NhatKyClaude) { $NhatKyClaude = "$env:USERPROFILE\.claude\projects\" + ($DuAn -replace '[^A-Za-z0-9]', '-') }
Write-Host "Dự án đầy đủ  : $DuAn"
Write-Host "Bộ nhớ Claude : $NhatKyClaude"
if ($KemDuLieuThu) { Write-Host "Dữ liệu thử   : $DuLieuThu và ${DuLieuThu}_30" }

$lenh = if ($ChiDoiChieu) { 'doi-chieu' } else { 'khoi-phuc' }
$ts = @('-B', "$PSScriptRoot\_CONG_CU\goi_rieng.py", $lenh, $Goi, '--dich', "DU_AN=$DuAn", '--dich', "CLAUDE=$NhatKyClaude", '--bao-cao', "$env:TEMP\hr-khoi-phuc-lech.txt")
if ($KemDuLieuThu) { $ts += @('--dich', "HR_THU=$DuLieuThu", '--dich', "HR_THU_30=${DuLieuThu}_30") }
if ($TepKhoa) {
    & $py @ts --tep-khoa $TepKhoa
} else {
    $s = Read-Host 'Nhập khóa giải mã (không hiện trên màn hình)' -AsSecureString
    $b = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($s)
    try { [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b) | & $py @ts --khoa-stdin } finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b) }
}
$ma = $LASTEXITCODE
if ($ma -ge 2) { Write-Host 'KHÔI PHỤC CHƯA XONG: xem dòng lỗi ở trên.' -ForegroundColor Red; exit $ma }
if ($ma -eq 1) { Write-Host "Có tệp lệch hoặc thiếu; bản đang có được giữ nguyên. Danh sách: $env:TEMP\hr-khoi-phuc-lech.txt" -ForegroundColor Yellow }
if (-not $ChiDoiChieu) {
    $uv = (Get-Command uv -ErrorAction SilentlyContinue).Source
    if (-not $uv) { $uv = "$env:USERPROFILE\.local\bin\uv.exe" }
    & $uv sync --locked --python 3.14 --project "$DuAn\_CONG_CU"
    if ($LASTEXITCODE) { Write-Host 'Dữ liệu đã về nhưng chưa cài được thư viện. Kiểm tra mạng rồi chạy lại.' -ForegroundColor Red; exit 1 }
    & "$DuAn\_CONG_CU\.venv\Scripts\python.exe" -B "$DuAn\_VAN_HANH_HCNS\dong_co\hcns.py" kiem-so
    if ($LASTEXITCODE) { Write-Host 'Sổ việc chưa đạt kiểm tra toàn vẹn.' -ForegroundColor Red; exit 1 }
    Write-Host "XONG. Làm việc hằng ngày: mở thư mục $DuAn trong Claude Code." -ForegroundColor Green
}
exit $ma
