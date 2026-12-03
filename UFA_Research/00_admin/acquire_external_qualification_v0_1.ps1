# Bounded read-only acquisition of frozen data paths and one pinned parser wheel.
param([switch]$Resume)
$ErrorActionPreference = 'Stop'
$externalRepo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$externalLocal = Join-Path $externalRepo '.local_runtime\external_qualification_v0_1'
New-Item -ItemType Directory -Path $externalLocal -Force | Out-Null
$externalPlanPath = Join-Path $externalRepo 'UFA_Research\04_data\external_qualification_v0_1\plan_before_download.json'
$externalPlan = Get-Content -LiteralPath $externalPlanPath -Raw | ConvertFrom-Json
$externalLog = @(); $externalTotal = 0
function Get-BoundedExternalFile($externalUrl,$externalTarget,$externalLimit) {
    $externalClient = [System.Net.Http.HttpClient]::new()
    $externalClient.Timeout = [TimeSpan]::FromSeconds(60)
    $externalResponse=$null; $externalInput=$null; $externalOutput=$null
    try {
        $externalResponse=$externalClient.GetAsync($externalUrl,[System.Net.Http.HttpCompletionOption]::ResponseHeadersRead).GetAwaiter().GetResult()
        $externalResponse.EnsureSuccessStatusCode() | Out-Null
        $externalInput=$externalResponse.Content.ReadAsStreamAsync().GetAwaiter().GetResult()
        $externalOutput=[System.IO.File]::Open($externalTarget,[System.IO.FileMode]::CreateNew)
        $externalBuffer=[byte[]]::new(65536); $externalBytes=0
        while (($externalRead=$externalInput.Read($externalBuffer,0,$externalBuffer.Length)) -gt 0) {
            $externalBytes+=$externalRead
            if ($externalBytes -gt $externalLimit) { throw 'Payload exceeds frozen acquisition bound' }
            $externalOutput.Write($externalBuffer,0,$externalRead)
        }
        return $externalBytes
    } finally {
        if ($externalOutput) {$externalOutput.Dispose()}; if ($externalInput) {$externalInput.Dispose()}; if ($externalResponse) {$externalResponse.Dispose()}; $externalClient.Dispose()
    }
}
foreach ($externalItem in $externalPlan.records) {
    $externalTarget=Join-Path $externalLocal ('pilot_' + $externalItem.index + '.ulg')
    if ($Resume -and (Test-Path -LiteralPath $externalTarget)) {
        $externalBytes=(Get-Item -LiteralPath $externalTarget).Length
    } else {
        $externalBytes=Get-BoundedExternalFile $externalItem.url $externalTarget $externalItem.bytes
    }
    $externalDigest=(Get-FileHash -LiteralPath $externalTarget -Algorithm SHA256).Hash.ToLower()
    if ($externalBytes -ne $externalItem.bytes -or $externalDigest -ne $externalItem.sha256) {throw 'Frozen source byte/hash mismatch; no substitution permitted'}
    $externalTotal+=$externalBytes
    if ($externalTotal -gt $externalPlan.max_requested_bytes) {throw 'Global data cap exceeded'}
    $externalLog+=@{index=$externalItem.index;key=$externalItem.key;bytes=$externalBytes;sha256=$externalDigest;verified=$true}
    $externalLog | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $externalLocal 'raw_progress.json') -Encoding utf8
    Write-Output "Verified frozen raw object $($externalItem.index): $externalBytes bytes"
}
$externalPackage=Invoke-RestMethod -Uri 'https://pypi.org/pypi/pyulog/1.4.0/json'
$externalWheel=$externalPackage.urls | Where-Object {$_.filename -eq 'pyulog-1.4.0-py3-none-any.whl'}
if (-not $externalWheel) {throw 'Pinned wheel not found'}
$externalWheelPath=Join-Path $externalLocal $externalWheel.filename
$externalWheelBytes=Get-BoundedExternalFile $externalWheel.url $externalWheelPath 2000000
$externalWheelDigest=(Get-FileHash -LiteralPath $externalWheelPath -Algorithm SHA256).Hash.ToLower()
if ($externalWheelDigest -ne $externalWheel.digests.sha256) {throw 'Wheel hash mismatch'}
$externalPackage | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath (Join-Path $externalLocal 'pyulog_pypi_1.4.0.json') -Encoding utf8
@{recorded_utc=[DateTime]::UtcNow.ToString('o');tls='default Windows certificate validation';plan_sha256=(Get-FileHash -LiteralPath $externalPlanPath -Algorithm SHA256).Hash.ToLower();raw_records=$externalLog;raw_bytes=$externalTotal;wheel=@{filename=$externalWheel.filename;bytes=$externalWheelBytes;sha256=$externalWheelDigest;url=$externalWheel.url}} | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $externalLocal 'acquisition.json') -Encoding utf8
Write-Output "Verified $externalTotal data bytes and pinned pyulog wheel."
