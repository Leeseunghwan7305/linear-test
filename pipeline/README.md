# pipeline/ — 자동 개발/QA 도구

Linear 이슈를 코드·PR로 바꾸는 오케스트레이터. **linear-test 샌드박스에서 검증됨.**

## 전제
- `gh` 로그인, `claude` 로그인(Pro/`claude setup-token`/API 키), `python3`
- 환경변수 `LINEAR_API_KEY`

## 사용
```bash
export LINEAR_API_KEY=lin_api_xxx
./pipeline/dev-cycle.sh SEU-3          # 이슈 1건 → 코드 → PR
./pipeline/orchestrator.sh             # Todo 큐를 모아 처리(안전장치 포함)
```

## 안전장치(orchestrator)
- `MAX_ISSUES`(기본 2): 1회 최대 처리 = 비용 상한
- lock + `LOCK_TIMEOUT`(기본 30분): 중복 실행 방지 + stale 자동 해제
- 재시도 1회(무한루프 방지), 실패 시 알림(코멘트+QA Failed)
- **자동 머지 없음** = 사람 승인 지점

## 실전화 TODO
- 24시간 무인: `claude setup-token`(장기토큰) 또는 API 키 + 예산 상한
- 미니PC에 claude 설치·로그인 후 cron/러너에서 orchestrator 호출
- 더미 배포/QA → 실제, JobLog 레포로 포팅
