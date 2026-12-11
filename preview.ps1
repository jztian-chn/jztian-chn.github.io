<#
.SYNOPSIS
  PowerShell wrapper for preview.py.
#>
& python (Join-Path $PSScriptRoot "preview.py") @args
exit $LASTEXITCODE
