param([string]$Mods = "$env:APPDATA\.minecraft\mods")
$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

function Get-Sha1([string]$File) { (Get-FileHash -LiteralPath $File -Algorithm SHA1).Hash.ToLower() }

try {
    if (-not (Test-Path -LiteralPath (Split-Path $Mods))) { throw "Не найдена папка $(Split-Path $Mods). Сначала запусти игру с Forge 1.20.1 один раз." }
    $list = Get-Content -LiteralPath "$PSScriptRoot\mods.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    # сначала качаем всё рядом, папку mods меняем только в самом конце
    $new = "$Mods-naraside-new"
    New-Item -ItemType Directory -Force -Path $new | Out-Null
    $web = New-Object Net.WebClient
    $i = 0
    foreach ($m in $list) {
        $i++
        $to = Join-Path $new $m.file
        Write-Host "[$i/$($list.Count)] $($m.file)"
        for ($try = 1; -not ((Test-Path -LiteralPath $to) -and (Get-Sha1 $to) -eq $m.sha1); $try++) {
            if ($try -gt 3) { throw "Не скачался $($m.file). Проверь интернет и запусти ещё раз: скачанное сохранится." }
            $web.Headers['User-Agent'] = 'naraside-pack-tool/1.0'
            try { $web.DownloadFile($m.url, $to) } catch { Start-Sleep -Seconds 2 }
        }
    }
    foreach ($f in Get-ChildItem -LiteralPath "$PSScriptRoot\mods" -Filter *.jar) { Copy-Item -LiteralPath $f.FullName -Destination $new -Force }
    if (Test-Path -LiteralPath $Mods) {
        $old = "$(Split-Path $Mods -Leaf)-old-$(Get-Date -Format yyyyMMdd-HHmmss)"
        try { Rename-Item -LiteralPath $Mods -NewName $old } catch { throw "Папка mods занята. Закрой игру и запусти ещё раз." }
        Write-Host "Старые моды лежат в папке $old"
    }
    Rename-Item -LiteralPath $new -NewName (Split-Path $Mods -Leaf)
    Write-Host "Готово! Запускай Forge 1.20.1 и заходи: narasidecraft.play.ski" -ForegroundColor Green
} catch {
    Write-Host "ОШИБКА: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
