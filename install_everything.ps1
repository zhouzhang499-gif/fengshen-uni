$ErrorActionPreference = "Stop"

$SourceDir = "everything-claude-code-main"
$DestDir = "$env:USERPROFILE\.claude"

Write-Host "Installing Everything Claude Code to $DestDir..."

# Ensure destination directories exist
$SubDirs = @("agents", "rules", "commands", "skills")
foreach ($dir in $SubDirs) {
    $Path = Join-Path $DestDir $dir
    if (-not (Test-Path $Path)) {
        New-Item -ItemType Directory -Path $Path -Force | Out-Null
        Write-Host "Created $Path"
    }
}

# Copy files
foreach ($dir in $SubDirs) {
    $SrcPath = Join-Path $SourceDir $dir
    $DestPath = Join-Path $DestDir $dir
    if (Test-Path $SrcPath) {
        Copy-Item -Path "$SrcPath\*" -Destination $DestPath -Recurse -Force
        Write-Host "Copied $dir to $DestPath"
    }
    else {
        Write-Warning "Source directory $SrcPath not found, skipping."
    }
}

# Handle Hooks Recommendation
Write-Host "`n--- Configuration Instructions ---"
Write-Host "1. Hooks: content from '$SourceDir\hooks\hooks.json' needs to be merged into '$DestDir\settings.json'."
Write-Host "2. MCP Servers: content from '$SourceDir\mcp-configs\mcp-servers.json' needs to be merged into '$env:USERPROFILE\.claude.json'."
Write-Host "   NOTE: You need to replace placeholders like YOUR_GITHUB_PAT_HERE with actual keys."

Write-Host "`nInstallation of files complete. Please configure JSON files manually."
