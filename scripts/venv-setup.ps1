# PowerShell script to create .venv and install requirements (Windows)
param()

if (Get-Command python -ErrorAction SilentlyContinue) { $py = 'python' }
elseif (Get-Command python3 -ErrorAction SilentlyContinue) { $py = 'python3' }
else { Write-Error 'python not found in PATH'; exit 1 }

& $py -m venv .venv
# Install into venv using the venv's python executable
.\.venv\Scripts\Activate.ps1 2>$null -ErrorAction SilentlyContinue
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

Write-Host 'Virtual environment created at .venv'
Write-Host 'To activate in PowerShell: .\\.venv\\Scripts\\Activate.ps1'