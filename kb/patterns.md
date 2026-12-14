# 패턴 지식베이스 (KB)

개발·QA 에이전트가 **작업 전 반드시 읽는다.** 같은 실수를 반복하지 않기 위한 누적 기록.
새로 배운 교훈은 아래에 한 줄씩 추가한다 (날짜 · 상황 · 교훈).

## 반복 실수 / 함정
- (예) 2026-12-14 · self-hosted 러너 · `runs-on`에 라벨 배열 `[self-hosted, minipc]`로 지정해야 그 러너가 잡음.

## 검증된 방법
- (예) 2026-12-14 · Linear 상태이동 · `issueUpdate(stateId)` + `commentCreate`로 QA 결과를 이슈에 남긴다.

## 도메인 규칙
-

## 2026-12-14 추가
- **Linear 상태 자동이동 충돌** · Linear GitHub 연동이 켜지면 PR 열림/머지 시 이슈를 네이티브가 자동 이동(PR open→In Progress 등). dev-cycle에서 API로 In Review를 설정해도 네이티브가 덮어씀. → **PR 기반 상태는 네이티브 연동에 맡기고, API는 커스텀 상태(Ready for QA·QA Failed)에만 쓴다.**
- **무인 claude 인증** · headless `claude -p`는 Pro 로그인으로 되지만 로그인이 주기적으로 만료됨. 상시 무인 작업엔 `claude setup-token`(장기 토큰) 또는 API 키가 필요.
