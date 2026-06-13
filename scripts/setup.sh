#!/bin/bash
# WeChat MP Editor - Linux Setup Script
# Run this once to install all dependencies

set -e

echo "=== WeChat MP Editor Setup ==="

# ── Check OS ──
if [ -f /etc/os-release ]; then
  . /etc/os-release
  echo "OS: $NAME $VERSION"
else
  echo "Warning: cannot detect OS"
fi

# ── 1. Node.js ──
echo ""
echo "=== Step 1: Node.js ==="
if command -v node &> /dev/null; then
  NODE_VER=$(node -v)
  echo "Node.js already installed: $NODE_VER"
else
  echo "Installing Node.js 20.x..."
  if command -v apt-get &> /dev/null; then
    curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
    sudo apt-get install -y nodejs
  elif command -v yum &> /dev/null; then
    curl -fsSL https://rpm.nodesource.com/setup_20.x | sudo bash -
    sudo yum install -y nodejs
  else
    echo "ERROR: Unsupported package manager. Install Node.js manually."
    exit 1
  fi
  echo "Installed: $(node -v)"
fi

# ── 2. Playwright + Chromium ──
echo ""
echo "=== Step 2: Playwright + Chromium ==="
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WORKSPACE="$(dirname "$SCRIPT_DIR")"

if [ ! -f "$WORKSPACE/node_modules/playwright/index.js" ]; then
  echo "Installing Playwright..."
  cd "$WORKSPACE"
  [ -f package.json ] || npm init -y
  npm install playwright
else
  echo "Playwright already installed"
fi

echo "Installing Chromium browser + system dependencies..."
cd "$WORKSPACE"
npx playwright install chromium
npx playwright install-deps chromium

# ── 3. Verify ──
echo ""
echo "=== Step 3: Verify ==="
node -e "const{chromium}=require('playwright');chromium.launch({headless:true,args:['--no-sandbox']}).then(b=>b.close()).then(()=>console.log('Playwright + Chromium: OK'))"
echo ""

# ── 4. Check workspace files ──
echo "=== Step 4: Check workspace files ==="
MISSING=0
for f in auth.json wufazhence_quotes.txt image usage_log.txt; do
  if [ -e "$WORKSPACE/$f" ]; then
    echo "  [OK] $f"
  else
    echo "  [MISSING] $f"
    MISSING=1
  fi
done

if [ "$MISSING" = "1" ]; then
  echo ""
  echo "Note: Place auth.json, wufazhence_quotes.txt, and image/ directory in:"
  echo "  $WORKSPACE/"
  echo ""
  echo "To generate auth.json:"
  echo "  1. Open Chrome on desktop, go to mp.weixin.qq.com, login"
  echo "  2. Connect Playwright via CDP and run:"
  echo "     await context.storageState({ path: 'auth.json' })"
  echo "  3. Copy auth.json to $WORKSPACE/"
fi

echo ""
echo "=== Setup Complete ==="
echo "Workspace: $WORKSPACE"
echo "Run: node scripts/run_short.mjs   (short mode)"
echo "     node scripts/run_long.mjs    (long mode)"
