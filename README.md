# linear-test

JobLog 자동화 파이프라인 **배선 테스트용 샌드박스**.

검증 목표: `main` 푸시 → 미니PC self-hosted runner 실행 →
커밋에 참조된 Linear 이슈(예: `SEU-2`)가 **Ready for QA**로 자동 이동.

- `.github/workflows/deploy.yml` — self-hosted runner 배포 워크플로(더미)
- `.github/scripts/linear_ready_for_qa.py` — Linear 상태 이동
