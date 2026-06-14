$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "Installing dependencies..."
python -m pip install -r requirements.txt

Write-Host "`nRunning setup check..."
python check_setup.py

Write-Host "`nRunning official test cases..."
python tests/test_cases.py

Write-Host "`nRunning hidden-style tests..."
python tests/hidden_tests.py

Write-Host "`nRunning full verification log..."
python do_verify.py
