# Public primary PDFs only, default Windows TLS, no challenge bypass.
param([switch]$Temporal, [switch]$PairedAP, [switch]$Publisher)
if (([int][bool]$Temporal + [int][bool]$PairedAP + [int][bool]$Publisher) -gt 1) { throw 'Choose one batch' }
$reviewRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$reviewDir = Join-Path $reviewRoot '.local_runtime\closest_methods_v0_1'
New-Item -ItemType Directory -Path $reviewDir -Force | Out-Null
$reviewSources = @(
    @{ id='P53'; name='moffat_2007'; url='https://www.codalism.com/research/papers/mwz07_sigir.pdf' },
    @{ id='P49'; name='scharwaechter_2020'; url='https://arxiv.org/pdf/2008.05788v1' },
    @{ id='P54'; name='li_2026'; url='https://arxiv.org/pdf/2612.01729v1' },
    @{ id='P55'; name='yilmaz_inferred_ap_brief'; url='https://www.khoury.northeastern.edu/~vip/study/sampling_files/Jay.Emine_inferredAP.pdf' },
    @{ id='lead'; name='yilmaz_ceas_2006'; url='https://www.ceas.cc/2006/26.pdf' }
)
if ($Temporal) {
    $reviewSources = @(
        @{ id='P56'; name='adams_2017'; url='https://proceedings.mlr.press/v54/adams17a/adams17a.pdf' },
        @{ id='P56supp'; name='adams_2017_supp'; url='https://proceedings.mlr.press/v54/adams17a/adams17a-supp.pdf' }
    )
}
if ($PairedAP) {
    $reviewSources = @(
        @{ id='P57'; name='carterette_2006'; url='https://ciir.cs.umass.edu/pubfiles/ir-475.pdf' }
    )
}
if ($Publisher) {
    $reviewSources = @(
        @{ id='P52'; name='yilmaz_cikm_2006_publisher_response'; url='https://dl.acm.org/doi/pdf/10.1145/1183614.1183633' }
    )
}
$reviewLog = Join-Path $reviewDir $(if ($Temporal) { 'temporal_acquisition.json' } elseif ($PairedAP) { 'paired_ap_acquisition.json' } elseif ($Publisher) { 'publisher_acquisition.json' } else { 'acquisition.json' })
if (Test-Path -LiteralPath $reviewLog) { throw 'Refusing to overwrite acquisition history' }
$reviewRecords = @()
foreach ($reviewSource in $reviewSources) {
    $reviewClient = [System.Net.Http.HttpClient]::new()
    $reviewClient.Timeout = [TimeSpan]::FromSeconds(30)
    $reviewRecord = @{ id=$reviewSource.id; name=$reviewSource.name; url=$reviewSource.url; tls='default Windows certificate validation'; recorded_utc=[DateTime]::UtcNow.ToString('o') }
    $reviewResponse = $null; $reviewInput = $null; $reviewOutput = $null
    try {
        $reviewTarget = Join-Path $reviewDir ($reviewSource.name + '.pdf')
        if (Test-Path -LiteralPath $reviewTarget) { throw 'Refusing to overwrite existing source' }
        $reviewResponse = $reviewClient.GetAsync($reviewSource.url,[System.Net.Http.HttpCompletionOption]::ResponseHeadersRead).GetAwaiter().GetResult()
        $reviewRecord.status = [int]$reviewResponse.StatusCode
        $reviewRecord.final_url = $reviewResponse.RequestMessage.RequestUri.AbsoluteUri
        $reviewRecord.content_type = [string]$reviewResponse.Content.Headers.ContentType
        $reviewResponse.EnsureSuccessStatusCode() | Out-Null
        $reviewInput = $reviewResponse.Content.ReadAsStreamAsync().GetAwaiter().GetResult()
        $reviewOutput = [System.IO.File]::Open($reviewTarget,[System.IO.FileMode]::CreateNew)
        $reviewBuffer = [byte[]]::new(65536); $reviewTotal = 0
        while (($reviewRead=$reviewInput.Read($reviewBuffer,0,$reviewBuffer.Length)) -gt 0) {
            $reviewTotal += $reviewRead
            if ($reviewTotal -gt 10000000) { throw 'Source exceeds 10 MB cap' }
            $reviewOutput.Write($reviewBuffer,0,$reviewRead)
        }
        $reviewRecord.bytes = $reviewTotal
        $reviewRecord.saved_path = $reviewTarget
        $reviewRecord.acquired = $true
    } catch {
        $reviewRecord.acquired = $false
        $reviewRecord.error = $_.Exception.Message
    } finally {
        if ($reviewOutput) { $reviewOutput.Dispose() }
        if ($reviewInput) { $reviewInput.Dispose() }
        if ($reviewResponse) { $reviewResponse.Dispose() }
        $reviewClient.Dispose()
    }
    $reviewRecords += $reviewRecord
    Write-Output ($reviewRecord | ConvertTo-Json -Compress)
}
$reviewRecords | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $reviewLog -Encoding utf8
