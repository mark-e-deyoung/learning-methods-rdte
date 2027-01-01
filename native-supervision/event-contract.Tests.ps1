BeforeAll {
    . "$PSScriptRoot/event-contract.ps1"
    function New-Fixture {
        @{ state='observed'; revision='rev-a'; expectedRevision='rev-a'; actor='actor-a'; expectedActor='actor-a'; work='job-a'; expectedWork='job-a'; attempt=1 }
    }
}
Describe 'Generic event evidence controls' {
    It 'exact match is eligible' { Get-EventDisposition (New-Fixture) | Should -BeExactly 'ELIGIBLE' }
    It 'missing observation holds' { Get-EventDisposition $null | Should -BeExactly 'HOLD' }
    It 'unavailable holds' { $o=New-Fixture; $o.state='unavailable'; Get-EventDisposition $o | Should -BeExactly 'HOLD' }
    It 'unknown state holds' { $o=New-Fixture; $o.state='other'; Get-EventDisposition $o | Should -BeExactly 'HOLD' }
    It 'stale revision holds' { $o=New-Fixture; $o.revision='rev-old'; Get-EventDisposition $o | Should -BeExactly 'HOLD' }
    It 'foreign actor holds' { $o=New-Fixture; $o.actor='actor-b'; Get-EventDisposition $o | Should -BeExactly 'HOLD' }
    It 'wrong work holds' { $o=New-Fixture; $o.work='job-b'; Get-EventDisposition $o | Should -BeExactly 'HOLD' }
    It 'missing field holds' { $o=New-Fixture; $o.Remove('actor'); Get-EventDisposition $o | Should -BeExactly 'HOLD' }
    It 'blank actor holds' { $o=New-Fixture; $o.actor=''; Get-EventDisposition $o | Should -BeExactly 'HOLD' }
    It 'wrong case holds' { $o=New-Fixture; $o.actor='Actor-a'; Get-EventDisposition $o | Should -BeExactly 'HOLD' }
    It 'second attempt holds' { $o=New-Fixture; $o.attempt=2; Get-EventDisposition $o | Should -BeExactly 'HOLD' }
    It 'string attempt holds' { $o=New-Fixture; $o.attempt='1'; Get-EventDisposition $o | Should -BeExactly 'HOLD' }
    It 'boolean attempt holds' { $o=New-Fixture; $o.attempt=$true; Get-EventDisposition $o | Should -BeExactly 'HOLD' }
}
