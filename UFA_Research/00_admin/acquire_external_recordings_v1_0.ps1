# Acquire only the frozen experiment cohort; use ordinary Windows TLS validation.
param([switch]$Resume)
$ErrorActionPreference='Stop'
$recordingRepo=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$recordingLocal=Join-Path $recordingRepo '.local_runtime\external_recording_experiment_v1_0'
$recordingOut=Join-Path $recordingRepo 'UFA_Research\04_data\external_recording_execution_v1_0'
New-Item -ItemType Directory -Path $recordingLocal -Force | Out-Null
New-Item -ItemType Directory -Path $recordingOut -Force | Out-Null
$recordingPlanPath=Join-Path $recordingRepo 'UFA_Research\04_data\external_recording_design_v1_0\cohort_before_features.json'
$recordingPlan=Get-Content -LiteralPath $recordingPlanPath -Raw | ConvertFrom-Json
$recordingPlanHash=(Get-FileHash -LiteralPath $recordingPlanPath -Algorithm SHA256).Hash.ToLower()
$recordingLog=@(); $recordingAttempts=@(); $recordingTotal=0
$recordingClient=[System.Net.Http.HttpClient]::new()
$recordingClient.Timeout=[TimeSpan]::FromSeconds(60)
$recordingClient.MaxResponseContentBufferSize=8388609
try {
    foreach ($recordingItem in $recordingPlan) {
        $recordingTarget=Join-Path $recordingLocal ($recordingItem.sha256+'.ulg')
        $recordingEncoded=($recordingItem.path.Split('/') | ForEach-Object {[Uri]::EscapeDataString($_)}) -join '/'
        $recordingUrl='https://huggingface.co/datasets/aykutkabaoglu/uav-flight-anomaly-dataset/resolve/774a336a1d1d06b248927a35c2ea1f6869e9e1a4/'+$recordingEncoded
        if (-not ($Resume -and (Test-Path -LiteralPath $recordingTarget))) {
            if (Test-Path -LiteralPath $recordingTarget) {throw 'Existing object requires -Resume and re-verification'}
            $recordingPayload=$null
            for ($recordingTry=1; $recordingTry -le 3; $recordingTry++) {
                $recordingResponse=$null
                try {
                    $recordingResponse=$recordingClient.GetAsync($recordingUrl).GetAwaiter().GetResult()
                    $recordingResponse.EnsureSuccessStatusCode() | Out-Null
                    $recordingPayload=$recordingResponse.Content.ReadAsByteArrayAsync().GetAwaiter().GetResult()
                    break
                } catch {
                    $recordingAttempts+=@{identity=$recordingItem.identity;attempt=$recordingTry;utc=[DateTime]::UtcNow.ToString('o');error=$_.Exception.Message}
                    $recordingAttempts | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $recordingOut 'transport_failures.json') -Encoding utf8
                    if ($recordingTry -eq 3) {throw}
                } finally {if ($recordingResponse) {$recordingResponse.Dispose()}}
            }
            if ($recordingPayload.Length -ne $recordingItem.bytes) {throw 'Frozen payload size mismatch; abort without replacement'}
            $recordingHash=[Convert]::ToHexString([System.Security.Cryptography.SHA256]::HashData($recordingPayload)).ToLower()
            if ($recordingHash -ne $recordingItem.sha256) {throw 'Frozen SHA256 mismatch; abort without replacement'}
            [System.IO.File]::WriteAllBytes($recordingTarget,$recordingPayload)
        }
        $recordingBytes=(Get-Item -LiteralPath $recordingTarget).Length
        $recordingHash=(Get-FileHash -LiteralPath $recordingTarget -Algorithm SHA256).Hash.ToLower()
        if ($recordingBytes -ne $recordingItem.bytes -or $recordingHash -ne $recordingItem.sha256) {throw 'Local content integrity failure'}
        $recordingTotal+=$recordingBytes
        if ($recordingTotal -gt 402457385) {throw 'Frozen global byte budget exceeded'}
        $recordingLog+=@{identity=$recordingItem.identity;path=$recordingItem.path;bytes=$recordingBytes;sha256=$recordingHash;verified=$true}
        @{recorded_utc=[DateTime]::UtcNow.ToString('o');cohort_sha256=$recordingPlanHash;tls='default Windows certificate validation';records=$recordingLog;total_bytes=$recordingTotal;complete=($recordingLog.Count -eq $recordingPlan.Count)} | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $recordingOut 'acquisition.json') -Encoding utf8
        Write-Output "Verified $($recordingLog.Count)/$($recordingPlan.Count): $recordingBytes bytes"
    }
} finally {$recordingClient.Dispose()}
