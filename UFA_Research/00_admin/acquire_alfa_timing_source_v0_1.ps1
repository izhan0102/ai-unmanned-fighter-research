# Retrieve the public versioned primary PDF with normal Windows TLS validation.
$timingRepo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$timingDirectory = Join-Path $timingRepo '.local_runtime\alfa_timing_evidence_v0_1'
New-Item -ItemType Directory -Path $timingDirectory -Force | Out-Null
$timingTarget = Join-Path $timingDirectory 'alfa_1907.06268v2.pdf'
$timingClient = [System.Net.Http.HttpClient]::new()
$timingClient.Timeout = [TimeSpan]::FromSeconds(30)
$timingResponse = $null; $timingInput = $null; $timingOutput = $null
try {
    $timingResponse = $timingClient.GetAsync('https://arxiv.org/pdf/1907.06268v2',[System.Net.Http.HttpCompletionOption]::ResponseHeadersRead).GetAwaiter().GetResult()
    $timingResponse.EnsureSuccessStatusCode() | Out-Null
    $timingInput = $timingResponse.Content.ReadAsStreamAsync().GetAwaiter().GetResult()
    $timingOutput = [System.IO.File]::Open($timingTarget,[System.IO.FileMode]::CreateNew)
    $timingBuffer = [byte[]]::new(65536); $timingTotal = 0
    while (($timingRead=$timingInput.Read($timingBuffer,0,$timingBuffer.Length)) -gt 0) {
        $timingTotal += $timingRead
        if ($timingTotal -gt 10000000) { throw 'PDF exceeds 10 MB bound' }
        $timingOutput.Write($timingBuffer,0,$timingRead)
    }
    @{url='https://arxiv.org/pdf/1907.06268v2';final_url=$timingResponse.RequestMessage.RequestUri.AbsoluteUri;status=[int]$timingResponse.StatusCode;bytes=$timingTotal;recorded_utc=[DateTime]::UtcNow.ToString('o');tls='default Windows validation'} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $timingDirectory 'acquisition.json') -Encoding utf8
    Write-Output "Acquired $timingTotal bytes; version and PDF identity still require inspection."
} finally {
    if ($timingOutput) { $timingOutput.Dispose() }
    if ($timingInput) { $timingInput.Dispose() }
    if ($timingResponse) { $timingResponse.Dispose() }
    $timingClient.Dispose()
}
