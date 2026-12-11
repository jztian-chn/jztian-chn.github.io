<#
.SYNOPSIS
  PowerShell wrapper for deploy.py.
#>
& python (Join-Path $PSScriptRoot "deploy.py") @args
exit $LASTEXITCODE
