#!/usr/bin/env bash
# Chỉ chạy trong phiên Claude Code cloud: cài thư viện build (terser, lightningcss...).
[ "$CLAUDE_CODE_REMOTE" = "true" ] || exit 0
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
[ -d node_modules/terser ] && exit 0
npm ci --no-audit --no-fund >/tmp/dreamlabs-npm-ci.log 2>&1 || echo "npm ci lỗi, xem /tmp/dreamlabs-npm-ci.log" >&2
exit 0
