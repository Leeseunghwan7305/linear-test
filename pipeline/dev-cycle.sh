#!/usr/bin/env bash
# dev-cycle: Linear 이슈 → Claude(headless)가 코드 구현 → PR → 이슈 In Review
# 사용: LINEAR_API_KEY=... ./dev-cycle.sh SEU-3
# 전제: gh 로그인, claude 로그인(Pro/토큰/API키), python3
set -euo pipefail
ISSUE="${1:?이슈 ID 필요 (예: SEU-3)}"
REPO="${DEVCYCLE_REPO:-Leeseunghwan7305/linear-test}"
D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="${TMPDIR:-/tmp}/lt-devwork"
BRANCH="dev/$(echo "$ISSUE" | tr '[:upper:]' '[:lower:]')"

echo "=== 1) 이슈 조회: $ISSUE ==="
python3 "$D/dc_fetch.py" "$ISSUE"
TITLE=$(cat /tmp/dc_title.txt); echo "제목: $TITLE"

echo "=== 2) 클론 + 브랜치 ==="
rm -rf "$WORK"; gh repo clone "$REPO" "$WORK" -- -q
cd "$WORK"; git checkout -q -b "$BRANCH"

echo "=== 3) Claude 구현 (headless) ==="
PROMPT="아래 작업을 이 레포에 구현해줘. 작고 깔끔하게, 요청된 파일만. 설명은 짧게.

제목: $TITLE

$(cat /tmp/dc_desc.txt)"
timeout "${DEVCYCLE_TIMEOUT:-240}" claude -p "$PROMPT" --dangerously-skip-permissions 2>&1 | tail -12

echo "=== 4) 변경 확인 ==="
[ -n "$(git status --porcelain)" ] || { echo "변경 없음 → 중단"; exit 1; }
git status --short

echo "=== 5) 커밋 + 푸시 ==="
git add -A
git -c user.name="seunghwan" -c user.email="seunghwan7700@gmail.com" \
  commit -q -m "feat: $TITLE (Fixes $ISSUE)

Co-Authored-By: Claude Opus 4.8 <noreply@anthropic.com>"
git push -q -u origin "$BRANCH"

echo "=== 6) PR 생성 ==="
gh pr create --repo "$REPO" --base main --head "$BRANCH" \
  --title "$TITLE" --body "자동 개발 (dev-cycle). Fixes $ISSUE" 2>&1 | tail -1

echo "=== 7) 이슈 -> In Review (네이티브 연동이 덮을 수 있음) ==="
python3 "$D/dc_move.py" "$ISSUE" "In Review" || true
echo "=== 완료 ==="
