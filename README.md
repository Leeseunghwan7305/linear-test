# linear-test

JobLog 자동화 파이프라인 **배선 테스트용 샌드박스**.

검증 목표: `main` 푸시 → 미니PC self-hosted runner 실행 →
커밋에 참조된 Linear 이슈(예: `SEU-2`)가 **Ready for QA**로 자동 이동.

- `.github/workflows/deploy.yml` — self-hosted runner 배포 워크플로(더미)
- `.github/scripts/linear_ready_for_qa.py` — Linear 상태 이동

## 작업 전 필독
개발·QA 작업 전 **`kb/patterns.md`를 먼저 읽는다.** 거기 쌓인 교훈을 반영해 같은 실수를 반복하지 않는다.
