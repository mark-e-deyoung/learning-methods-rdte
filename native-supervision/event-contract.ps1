# Public synthetic fixture, no real provider event or actor data.
function Get-EventDisposition {
    param([hashtable]$Observation)
    if ($null -eq $Observation) { return 'HOLD' }
    foreach ($key in @('state','revision','expectedRevision','actor','expectedActor','work','expectedWork','attempt')) {
        if (-not $Observation.ContainsKey($key)) { return 'HOLD' }
    }
    if ($Observation.state -cne 'observed') { return 'HOLD' }
    foreach ($key in @('revision','expectedRevision','actor','expectedActor','work','expectedWork')) {
        if ($Observation[$key] -isnot [string] -or [string]::IsNullOrWhiteSpace($Observation[$key])) { return 'HOLD' }
    }
    if ($Observation.attempt -isnot [int] -or $Observation.attempt -ne 1) { return 'HOLD' }
    if ($Observation.revision -cne $Observation.expectedRevision -or
        $Observation.actor -cne $Observation.expectedActor -or
        $Observation.work -cne $Observation.expectedWork) { return 'HOLD' }
    return 'ELIGIBLE'
}
