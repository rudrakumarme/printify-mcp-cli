# Printify MCP — start HTTP server + SSH tunnel for Claude.ai
# Run this script, copy the URL it prints, paste into claude.ai Settings -> Integrations

$port = 8001

# Load token and shop ID from .env
$envVars = Get-Content "$PSScriptRoot\.env" -ErrorAction SilentlyContinue | Where-Object { $_ -match "^PRINTIFY" }
if ($envVars) {
    foreach ($line in $envVars) {
        if ($line -match "^PRINTIFY_API_TOKEN=(.+)$") {
            $env:PRINTIFY_API_TOKEN = $matches[1]
        }
        if ($line -match "^PRINTIFY_SHOP_ID=(.+)$") {
            $env:PRINTIFY_SHOP_ID = $matches[1]
        }
    }
}

if (-not $env:PRINTIFY_API_TOKEN) {
    Write-Host "ERROR: PRINTIFY_API_TOKEN not found in .env" -ForegroundColor Red
    Write-Host ""
    Write-Host "Setup steps:" -ForegroundColor Yellow
    Write-Host "1. Go to Printify dashboard: https://printify.com/app"
    Write-Host "2. Settings → API Tokens → Create Token"
    Write-Host "3. Copy the token"
    Write-Host "4. Create .env file with: PRINTIFY_API_TOKEN=<token>"
    Write-Host "5. (Optional) Add PRINTIFY_SHOP_ID=<your_shop_id>"
    Write-Host ""
    Write-Host "To find your shop ID: Printify dashboard → Account → Shops → copy the ID"
    exit 1
}

# Kill anything already on the port
$procs = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess
if ($procs) {
    $procs | ForEach-Object { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue }
    Start-Sleep -Seconds 1
}

Write-Host "`n=== Printify MCP for Claude.ai ===" -ForegroundColor Cyan

# Start MCP HTTP server
Write-Host "Starting Printify MCP server on port $port..." -ForegroundColor Yellow
$serverProc = Start-Process python -ArgumentList "$PSScriptRoot\mcp_server_printify.py", "--http", $port `
    -NoNewWindow -PassThru -RedirectStandardOutput "$env:TEMP\printify_mcp.log" `
    -RedirectStandardError "$env:TEMP\printify_mcp_err.log"
Start-Sleep -Seconds 3

# Start tunnel via localhost.run (no account needed, uses SSH)
Write-Host "Starting tunnel..." -ForegroundColor Yellow
$tunnelOutput = "$env:TEMP\printify_tunnel.log"
$tunnelProc = Start-Process ssh -ArgumentList "-o", "StrictHostKeyChecking=no", "-R", "80:localhost:$port", "nokey@localhost.run" `
    -NoNewWindow -PassThru -RedirectStandardOutput $tunnelOutput -RedirectStandardError $tunnelOutput
Start-Sleep -Seconds 6

# Extract the public URL
$log = Get-Content $tunnelOutput -Raw -ErrorAction SilentlyContinue
$url = [regex]::Match($log, 'https://[a-z0-9]+\.lhr\.life').Value

if ($url) {
    Write-Host ""
    Write-Host "=============================================" -ForegroundColor Green
    Write-Host " Your Printify MCP URL:" -ForegroundColor Green
    Write-Host ""
    Write-Host "   $url/sse" -ForegroundColor White
    Write-Host ""
    Write-Host "=============================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Steps to add to Claude.ai:" -ForegroundColor Cyan
    Write-Host "  1. Open https://claude.ai in your browser"
    Write-Host "  2. Click your profile icon (top right) -> Settings"
    Write-Host "  3. Click 'Integrations' in the left menu"
    Write-Host "  4. Click 'Add custom integration'"
    Write-Host "  5. Paste:  $url/sse"
    Write-Host "  6. Click Add -> you'll see Printify tools appear"
    Write-Host ""
    Write-Host "Keep this window open while using Claude.ai." -ForegroundColor DarkYellow
    Write-Host "Press Ctrl+C to stop." -ForegroundColor DarkGray
    Write-Host ""
    if ($env:PRINTIFY_SHOP_ID) {
        Write-Host "Shop ID configured: $env:PRINTIFY_SHOP_ID (can be overridden per tool)" -ForegroundColor Green
    } else {
        Write-Host "Note: No PRINTIFY_SHOP_ID set. You'll need to pass shop_id to each tool." -ForegroundColor Yellow
    }
} else {
    Write-Host "Could not detect public URL. Raw tunnel output:" -ForegroundColor Red
    Write-Host $log
}

# Keep alive
try {
    while ($true) { Start-Sleep -Seconds 10 }
} finally {
    Write-Host "`nShutting down..." -ForegroundColor Yellow
    Stop-Process -Id $serverProc.Id -Force -ErrorAction SilentlyContinue
    Stop-Process -Id $tunnelProc.Id -Force -ErrorAction SilentlyContinue
}
