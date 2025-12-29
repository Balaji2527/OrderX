# Vercel Deployment Helper Script
# This script helps you deploy your Flask app to Vercel

Write-Host "🚀 OrderX Vercel Deployment Helper" -ForegroundColor Cyan
Write-Host "====================================`n" -ForegroundColor Cyan

# Check if Vercel CLI is installed
$vercelInstalled = Get-Command vercel -ErrorAction SilentlyContinue

if (-not $vercelInstalled) {
    Write-Host "❌ Vercel CLI is not installed." -ForegroundColor Red
    Write-Host "`nInstalling Vercel CLI..." -ForegroundColor Yellow
    npm install -g vercel
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to install Vercel CLI. Please install Node.js first." -ForegroundColor Red
        Write-Host "Download from: https://nodejs.org/" -ForegroundColor Yellow
        exit 1
    }
    
    Write-Host "✅ Vercel CLI installed successfully!" -ForegroundColor Green
}

Write-Host "✅ Vercel CLI is installed" -ForegroundColor Green

# Check for required files
Write-Host "`n📋 Checking required files..." -ForegroundColor Cyan

$requiredFiles = @(
    "vercel.json",
    "requirements.txt",
    ".vercelignore",
    "backend\app.py"
)

$allFilesExist = $true
foreach ($file in $requiredFiles) {
    if (Test-Path $file) {
        Write-Host "  ✅ $file" -ForegroundColor Green
    } else {
        Write-Host "  ❌ $file (missing)" -ForegroundColor Red
        $allFilesExist = $false
    }
}

if (-not $allFilesExist) {
    Write-Host "`n❌ Some required files are missing. Please create them first." -ForegroundColor Red
    exit 1
}

# Check for sensitive files in git
Write-Host "`n🔒 Checking for sensitive files..." -ForegroundColor Cyan

$sensitiveFiles = @(
    ".env",
    "database\serviceAccountKey.json",
    "database\local_db.json"
)

$gitTracked = $false
foreach ($file in $sensitiveFiles) {
    if (Test-Path $file) {
        $isTracked = git ls-files $file 2>$null
        if ($isTracked) {
            Write-Host "  ⚠️  $file is tracked by Git!" -ForegroundColor Yellow
            $gitTracked = $true
        } else {
            Write-Host "  ✅ $file is not tracked" -ForegroundColor Green
        }
    }
}

if ($gitTracked) {
    Write-Host "`n⚠️  WARNING: Sensitive files are tracked by Git!" -ForegroundColor Yellow
    Write-Host "Run these commands to remove them:" -ForegroundColor Yellow
    Write-Host "  git rm --cached .env" -ForegroundColor White
    Write-Host "  git rm --cached database/serviceAccountKey.json" -ForegroundColor White
    Write-Host "  git rm --cached database/local_db.json" -ForegroundColor White
    Write-Host "  git commit -m 'Remove sensitive files from tracking'" -ForegroundColor White
    Write-Host ""
}

# Environment variables check
Write-Host "`n🔑 Environment Variables Setup" -ForegroundColor Cyan
Write-Host "Before deploying, make sure you've configured these in Vercel Dashboard:" -ForegroundColor Yellow
Write-Host "  • SECRET_KEY" -ForegroundColor White
Write-Host "  • FIREBASE_API_KEY" -ForegroundColor White
Write-Host "  • FIREBASE_AUTH_DOMAIN" -ForegroundColor White
Write-Host "  • FIREBASE_PROJECT_ID" -ForegroundColor White
Write-Host "  • FIREBASE_STORAGE_BUCKET" -ForegroundColor White
Write-Host "  • FIREBASE_MESSAGING_SENDER_ID" -ForegroundColor White
Write-Host "  • FIREBASE_APP_ID" -ForegroundColor White
Write-Host "`nSee VERCEL_ENV_SETUP.md for detailed instructions.`n" -ForegroundColor Cyan

# Ask user to confirm
$response = Read-Host "Have you configured all environment variables in Vercel? (y/n)"

if ($response -ne "y" -and $response -ne "Y") {
    Write-Host "`n⚠️  Please configure environment variables first." -ForegroundColor Yellow
    Write-Host "Visit: https://vercel.com/dashboard → Your Project → Settings → Environment Variables" -ForegroundColor Cyan
    Write-Host "`nSee VERCEL_ENV_SETUP.md for detailed instructions." -ForegroundColor Cyan
    exit 0
}

# Login to Vercel
Write-Host "`n🔐 Logging in to Vercel..." -ForegroundColor Cyan
vercel login

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to login to Vercel." -ForegroundColor Red
    exit 1
}

# Deploy
Write-Host "`n🚀 Deploying to Vercel..." -ForegroundColor Cyan
Write-Host "Choose deployment type:" -ForegroundColor Yellow
Write-Host "  1. Preview deployment (for testing)" -ForegroundColor White
Write-Host "  2. Production deployment" -ForegroundColor White

$deployType = Read-Host "`nEnter choice (1 or 2)"

if ($deployType -eq "2") {
    Write-Host "`n🌐 Deploying to PRODUCTION..." -ForegroundColor Green
    vercel --prod
} else {
    Write-Host "`n🔍 Deploying PREVIEW..." -ForegroundColor Yellow
    vercel
}

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✅ Deployment successful!" -ForegroundColor Green
    Write-Host "`n📝 Next steps:" -ForegroundColor Cyan
    Write-Host "  1. Test your deployment URL" -ForegroundColor White
    Write-Host "  2. Check Vercel logs for any errors" -ForegroundColor White
    Write-Host "  3. Test login functionality" -ForegroundColor White
    Write-Host "  4. Verify Firebase connection" -ForegroundColor White
} else {
    Write-Host "`n❌ Deployment failed. Check the error messages above." -ForegroundColor Red
    Write-Host "`nCommon issues:" -ForegroundColor Yellow
    Write-Host "  • Missing environment variables" -ForegroundColor White
    Write-Host "  • Invalid requirements.txt" -ForegroundColor White
    Write-Host "  • Syntax errors in Python code" -ForegroundColor White
}
