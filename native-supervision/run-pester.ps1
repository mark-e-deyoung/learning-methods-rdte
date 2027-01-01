$ErrorActionPreference = 'Stop'
$root = Join-Path ([System.IO.Path]::GetTempPath()) ('event-contract-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $root | Out-Null
try {
    $exact = Get-Module -ListAvailable -Name Pester | Where-Object Version -eq ([version]'5.9.0') | Select-Object -First 1
    $source = 'preinstalled'
    if ($null -eq $exact) {
        $repository = Get-PSRepository -Name PSGallery
        if ($repository.SourceLocation.TrimEnd('/') -cne 'https://www.powershellgallery.com/api/v2') { throw 'Unexpected public module repository' }
        Save-Module -Name Pester -RequiredVersion 5.9.0 -Repository PSGallery -Path $root -Force -ErrorAction Stop
        $manifest = Join-Path $root 'Pester/5.9.0/Pester.psd1'
        $exact = Get-Module -ListAvailable -Name $manifest | Select-Object -First 1
        $source = 'saved-to-scratch'
    }
    if ($null -eq $exact -or $exact.Version -ne ([version]'5.9.0')) { throw 'Exact Pester version unavailable' }
    Import-Module $exact.Path -Force -ErrorAction Stop
    $module = Get-Module Pester
    if ($module.Version -ne ([version]'5.9.0')) { throw 'Wrong Pester module loaded' }
    $result = Invoke-Pester -Path "$PSScriptRoot/event-contract.Tests.ps1" -Output Detailed -PassThru
    [pscustomobject]@{scope='synthetic'; ps=$PSVersionTable.PSVersion.ToString(); os=$PSVersionTable.OS; pester=$module.Version.ToString(); moduleSource=$source; moduleManifestSha256=(Get-FileHash -Algorithm SHA256 $exact.Path).Hash; passed=$result.PassedCount; failed=$result.FailedCount; total=$result.TotalCount} | ConvertTo-Json -Compress
    if ($result.PassedCount -ne 13 -or $result.FailedCount -ne 0 -or $result.TotalCount -ne 13) { throw 'Pester contract not satisfied' }
} finally {
    Remove-Module Pester -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $root -Recurse -Force -ErrorAction Stop
    if (Test-Path -LiteralPath $root) { throw 'Scratch remains' }
    Write-Output 'scratch-retired=true'
}
