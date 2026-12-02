# Bounded public-source retrieval using default Windows TLS validation.
# This does not disable certificate checks or solve any access challenge.
$researchRoot = Split-Path -Parent $PSScriptRoot
$repositoryRoot = Split-Path -Parent $researchRoot
$thesisDirectory = Join-Path $repositoryRoot '.local_runtime\imprecise_auc_primary_v0_1'
New-Item -ItemType Directory -Path $thesisDirectory -Force | Out-Null
$thesisPath = Join-Path $thesisDirectory 'Vandervorst_2024_thesis.pdf'
$thesisClient = [System.Net.Http.HttpClient]::new()
$thesisResponse = $thesisClient.GetAsync('https://lirias.kuleuven.be/retrieve/60677580-6862-41d5-b78e-7b43b6f88ac1', [System.Net.Http.HttpCompletionOption]::ResponseHeadersRead).GetAwaiter().GetResult()
$thesisResponse.EnsureSuccessStatusCode() | Out-Null
$thesisStream = $thesisResponse.Content.ReadAsStreamAsync().GetAwaiter().GetResult()
$thesisFile = [System.IO.File]::Open($thesisPath, [System.IO.FileMode]::CreateNew)
try {
    $thesisBuffer = [byte[]]::new(65536)
    $thesisTotal = 0
    while (($thesisRead = $thesisStream.Read($thesisBuffer, 0, $thesisBuffer.Length)) -gt 0) {
        $thesisTotal += $thesisRead
        if ($thesisTotal -gt 20000000) { throw 'Source exceeds the acquisition bound' }
        $thesisFile.Write($thesisBuffer, 0, $thesisRead)
    }
    Write-Output "Acquired $thesisTotal bytes using default Windows TLS validation"
} finally {
    $thesisFile.Dispose()
    $thesisStream.Dispose()
    $thesisResponse.Dispose()
    $thesisClient.Dispose()
}
