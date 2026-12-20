<#
.SYNOPSIS
  Zero-spend Windows 11 installer for YT_Shorts_Studio Antigravity IDE upgrades.
  Run from the root of YT_Shorts_Studio (e.g., .\scripts\install_studio_upgrades.ps1).
.PARAMETER GlobalMcp
  Also copy .agents\mcp_config.json to $env:USERPROFILE\.gemini\config\mcp_config.json
.PARAMETER SkipBinaries
  Skip winget installs for Gyan.FFmpeg and yt-dlp.
.PARAMETER SkipPlugin
  Skip 'agy plugin install' for context-mode-antigravity.
#>
param(
    [switch]$GlobalMcp,
    [switch]$SkipBinaries,
    [switch]$SkipPlugin
)

$ErrorActionPreference = "Stop"

Write-Host "`n=== YT_Shorts_Studio Antigravity Upgrade Installer (Windows 11) ===" -ForegroundColor Cyan

# 0. Sanity check workspace root
if (-not (Test-Path ".\.agents")) {
    Write-Error "Run this script from your YT_Shorts_Studio root folder (where .agents\ exists)."
    exit 1
}

# 1. Check for Microsoft Store python.exe stub trap
$pyCmd = Get-Command python.exe -ErrorAction SilentlyContinue
if ($pyCmd -and $pyCmd.Source -like "*WindowsApps*") {
    Write-Warning "Detected Microsoft Store python.exe stub ($($pyCmd.Source)). Disable Python App Execution Aliases in Windows Settings -> Apps -> Advanced app settings -> App execution aliases."
}

# 2. Install local $0 Windows 11 binaries
if (-not $SkipBinaries) {
    Write-Host "`n[1/4] Checking/installing FFmpeg (Gyan.FFmpeg) and yt-dlp via winget..." -ForegroundColor Yellow
    if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
        winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements
    } else {
        Write-Host "  FFmpeg already on PATH." -ForegroundColor Green
    }
    if (-not (Get-Command yt-dlp -ErrorAction SilentlyContinue)) {
        winget install --id yt-dlp.yt-dlp -e --accept-source-agreements --accept-package-agreements
    } else {
        Write-Host "  yt-dlp already on PATH." -ForegroundColor Green
    }
}

# Check libass support in FFmpeg
if (Get-Command ffmpeg -ErrorAction SilentlyContinue) {
    $subFilter = & ffmpeg -hide_banner -filters 2>$null | Select-String "subtitles"
    if ($subFilter) {
        Write-Host "  FFmpeg libass/subtitles filter verified." -ForegroundColor Green
    } else {
        Write-Warning "FFmpeg build may lack libass ('subtitles' filter not found). Reinstall Gyan.FFmpeg."
    }
}

# 3. Install Context Mode Antigravity plugin (requires Node 24.15.0+ & Git for Windows)
if (-not $SkipPlugin) {
    Write-Host "`n[2/4] Installing Context Mode Antigravity plugin..." -ForegroundColor Yellow
    if (Get-Command agy -ErrorAction SilentlyContinue) {
        agy plugin install https://github.com/calvinxxw/context-mode-antigravity
    } else {
        Write-Warning "'agy' CLI not found on PATH. Install manually once Antigravity CLI is on PATH: agy plugin install https://github.com/calvinxxw/context-mode-antigravity"
    }
}

# 4. Cherry-pick the 5 individual SKILL.md folders (preserving existing montage-short, update-memory, yt-shorts-director)
Write-Host "`n[3/4] Installing 5 individual SKILL.md folders into .\.agents\skills\..." -ForegroundColor Yellow
$skillsDir = ".\.agents\skills"
New-Item -ItemType Directory -Force -Path $skillsDir | Out-Null
$tmpRoot = Join-Path $env:TEMP "yt_shorts_skills_staging"
if (Test-Path $tmpRoot) { Remove-Item -Recurse -Force $tmpRoot }
New-Item -ItemType Directory -Force -Path $tmpRoot | Out-Null

# Skill 1: viral-youtube-shorts
Write-Host "  -> viral-youtube-shorts (vyralcontent/content-skills)"
git clone --depth 1 https://github.com/vyralcontent/content-skills.git "$tmpRoot\content-skills"
Copy-Item -Recurse -Force "$tmpRoot\content-skills\skills\viral-youtube-shorts" "$skillsDir\viral-youtube-shorts"

# Skill 2: ltx-2-5
Write-Host "  -> ltx-2-5 (benjiyaya/LTX-2.5-Agent-Prompt-Skill)"
git clone --depth 1 https://github.com/benjiyaya/LTX-2.5-Agent-Prompt-Skill.git "$tmpRoot\ltx-2-5"
Remove-Item -Recurse -Force "$tmpRoot\ltx-2-5\.git"
Copy-Item -Recurse -Force "$tmpRoot\ltx-2-5" "$skillsDir\ltx-2-5"

# Skill 3: cinematic-video-prompt (+ character-sheet-lite)
Write-Host "  -> cinematic-video-prompt (Rylaispirit/cinematic-video-prompt-skill)"
git clone --depth 1 https://github.com/Rylaispirit/cinematic-video-prompt-skill.git "$tmpRoot\cinematic-video-prompt"
Remove-Item -Recurse -Force "$tmpRoot\cinematic-video-prompt\.git"
Copy-Item -Recurse -Force "$tmpRoot\cinematic-video-prompt" "$skillsDir\cinematic-video-prompt"

# Skill 4: youtube-seo-optimize (Windows-safe copy, skips Bash-only install.sh)
Write-Host "  -> youtube-seo-optimize (deeployCO/youtube-seo-skills)"
git clone --depth 1 https://github.com/deeployCO/youtube-seo-skills.git "$tmpRoot\yt-seo"
Copy-Item -Recurse -Force "$tmpRoot\yt-seo\youtube-seo-optimize" "$skillsDir\youtube-seo-optimize"

# Skill 5: ffmpeg-skill (SKILL.md + scripts ONLY; omits mcp/ to prevent collision with ffmpeg-mcp-server)
Write-Host "  -> ffmpeg-skill (kajisho5/ffmpeg-skill, scripts-only)"
git clone --depth 1 https://github.com/kajisho5/ffmpeg-skill.git "$tmpRoot\ffmpeg-skill"
New-Item -ItemType Directory -Force -Path "$skillsDir\ffmpeg-skill" | Out-Null
Copy-Item -Force "$tmpRoot\ffmpeg-skill\SKILL.md" "$skillsDir\ffmpeg-skill\SKILL.md"
if (Test-Path "$tmpRoot\ffmpeg-skill\scripts") {
    Copy-Item -Recurse -Force "$tmpRoot\ffmpeg-skill\scripts" "$skillsDir\ffmpeg-skill\scripts"
}

Remove-Item -Recurse -Force $tmpRoot

# 5. Optionally copy mcp_config.json to global Antigravity path
Write-Host "`n[4/4] Checking MCP configuration..." -ForegroundColor Yellow
if ($GlobalMcp) {
    $globalDir = Join-Path $env:USERPROFILE ".gemini\config"
    New-Item -ItemType Directory -Force -Path $globalDir | Out-Null
    $globalCfg = Join-Path $globalDir "mcp_config.json"
    if (Test-Path $globalCfg) {
        Copy-Item -Force $globalCfg "$globalCfg.bak"
        Write-Host "  Backed up existing global config to $globalCfg.bak" -ForegroundColor DarkGray
    }
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    $rawJson = [System.IO.File]::ReadAllText((Resolve-Path ".\.agents\mcp_config.json"))
    [System.IO.File]::WriteAllText($globalCfg, $rawJson, $utf8NoBom)
    Write-Host "  Copied mcp_config.json to $globalCfg (UTF-8 without BOM)." -ForegroundColor Green
} else {
    Write-Host "  Workspace MCP config is ready at .\.agents\mcp_config.json (make sure YT_Shorts_Studio is trusted in Antigravity IDE)." -ForegroundColor Green
    Write-Host "  Tip: Re-run with -GlobalMcp if you also want it in %USERPROFILE%\.gemini\config\mcp_config.json." -ForegroundColor DarkGray
}

Write-Host "`nDONE! Next steps:" -ForegroundColor Cyan
Write-Host "  1. Completely quit Antigravity IDE from the Windows system tray and reopen YT_Shorts_Studio."
Write-Host "  2. Run /context in Antigravity to verify you are comfortably under the 20,000-token Customization ceiling."
Write-Host "  3. Test ffmpeg_doctor and one ytdlp_get_video_metadata_summary call."
Write-Host "  4. Optional: inspect .\.agents\skills\viral-youtube-shorts\SKILL.md and trim any third-person promo text."
