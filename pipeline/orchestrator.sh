#!/usr/bin/env bash
# 오케스트레이터 (루프 + 안전장치). Todo 큐를 dev-cycle로 PR화. 자동 머지 안 함.
# 사용: LINEAR_API_KEY=... ./orchestrator.sh
set -uo pipefail
D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOCK="${TMPDIR:-/tmp}/lt-orchestrator.lock"
MAX_ISSUES="${MAX_ISSUES:-2}"        # [안전] 1회 최대 처리(비용 상한)
LOCK_TIMEOUT="${LOCK_TIMEOUT:-1800}" # [안전] stale lock 기준(초)

if [ -f "$LOCK" ]; then
  age=$(( $(date +%s) - $(cat "$LOCK" 2>/dev/null || echo 0) ))
  [ "$age" -lt "$LOCK_TIMEOUT" ] && { echo "이미 실행 중(${age}s). 종료."; exit 0; }
  echo "stale lock(${age}s) 제거"
fi
echo "$(date +%s)" > "$LOCK"; trap 'rm -f "$LOCK"' EXIT

echo "=== 큐 수집 (최대 $MAX_ISSUES) ==="
ISSUES=()
while IFS= read -r l; do [ -n "$l" ] && ISSUES+=("$l"); done < <(python3 "$D/orch_queue.py" "$MAX_ISSUES")
[ "${#ISSUES[@]}" -eq 0 ] && { echo "Todo 이슈 없음. 종료."; exit 0; }
echo "대상: ${ISSUES[*]}"

ok=0; fail=0
for ISS in "${ISSUES[@]}"; do
  echo ""; echo "######## $ISS ########"
  if bash "$D/dev-cycle.sh" "$ISS" > "${TMPDIR:-/tmp}/lt-log_${ISS}.txt" 2>&1; then
    echo "  ✓ $ISS → PR (리뷰 대기)"; ok=$((ok+1))
  else
    echo "  ✗ $ISS 실패 → 알림"; python3 "$D/orch_alert.py" "$ISS" "자동 개발 실패 — 수동 확인" || true; fail=$((fail+1))
  fi
done
echo ""; echo "=== 완료: 성공 $ok · 실패 $fail ==="
echo "[사람 승인] PR은 전부 리뷰 대기. 자동 머지 안 함."
