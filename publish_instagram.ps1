<#
.SYNOPSIS
    Publishes an image post or video reel to Instagram via official Meta Graph API.
.PARAMETER MediaUrl
    Publicly accessible HTTPS URL of the image or video file.
.PARAMETER Caption
    Caption text including hashtags.
.PARAMETER MediaType
    "IMAGE" or "REELS" (default is "IMAGE").
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$MediaUrl,

    [Parameter(Mandatory=$true)]
    [string]$Caption,

    [ValidateSet("IMAGE", "REELS")]
    [string]$MediaType = "IMAGE"
)

# Load environment variables from .env if present
$EnvPath = Join-Path $PSScriptRoot ".env"
if (Test-Path $EnvPath) {
    Get-Content $EnvPath | ForEach-Object {
        $line = $_.Trim()
        if ($line -and -not $line.StartsWith("#") -and $line.Contains("=")) {
            $parts = $line.Split("=", 2)
            [Environment]::SetEnvironmentVariable($parts[0].Trim(), $parts[1].Trim())
        }
    }
}

$AccessToken = $env:META_ACCESS_TOKEN
$InstagramAccountId = $env:INSTAGRAM_ACCOUNT_ID

if (-not $AccessToken -or -not $InstagramAccountId) {
    Write-Error "Missing META_ACCESS_TOKEN or INSTAGRAM_ACCOUNT_ID in environment or .env file."
    exit 1
}

$ApiVersion = "v21.0"
$BaseUrl = "https://graph.facebook.com/$ApiVersion"

Write-Host "Creating Instagram media container ($MediaType)..."

# Step 1: Create Container
$ContainerParams = @{
    caption      = $Caption
    access_token = $AccessToken
}

if ($MediaType -eq "REELS") {
    $ContainerParams["media_type"] = "REELS"
    $ContainerParams["video_url"]  = $MediaUrl
} else {
    $ContainerParams["image_url"]  = $MediaUrl
}

$CreateContainerUrl = "$BaseUrl/$InstagramAccountId/media"
$ContainerResponse = Invoke-RestMethod -Uri $CreateContainerUrl -Method Post -Body $ContainerParams
$CreationId = $ContainerResponse.id

if (-not $CreationId) {
    Write-Error "Failed to create media container: $($ContainerResponse | ConvertTo-Json)"
    exit 1
}

Write-Host "Container created with ID: $CreationId"

# Step 2: Poll container status if video/reel
if ($MediaType -eq "REELS") {
    Write-Host "Waiting for Instagram to process video container..."
    $MaxAttempts = 12
    $Attempt = 0
    $IsReady = $false

    while ($Attempt -lt $MaxAttempts -and -not $IsReady) {
        Start-Sleep -Seconds 10
        $Attempt++
        $StatusUrl = "$BaseUrl/$CreationId?fields=status_code&access_token=$AccessToken"
        $StatusResponse = Invoke-RestMethod -Uri $StatusUrl -Method Get
        Write-Host "Processing attempt $Attempt / $MaxAttempts: $($StatusResponse.status_code)"

        if ($StatusResponse.status_code -eq "FINISHED") {
            $IsReady = $true
        } elseif ($StatusResponse.status_code -eq "ERROR") {
            Write-Error "Instagram container processing failed: $($StatusResponse | ConvertTo-Json)"
            exit 1
        }
    }

    if (-not $IsReady) {
        Write-Error "Timeout waiting for video processing to finish."
        exit 1
    }
}

# Step 3: Publish Media
Write-Host "Publishing media to Instagram..."
$PublishUrl = "$BaseUrl/$InstagramAccountId/media_publish"
$PublishParams = @{
    creation_id  = $CreationId
    access_token = $AccessToken
}

$PublishResponse = Invoke-RestMethod -Uri $PublishUrl -Method Post -Body $PublishParams
Write-Host "Successfully published to Instagram! Post ID: $($PublishResponse.id)"
