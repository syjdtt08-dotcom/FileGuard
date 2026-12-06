# FileGuard
실시간 파일 무결성 검증 및 이상 행동 탐지 시스템

## 프로젝트 소개
중요 폴더의 파일 내용을 SHA-256으로 요약하고 기준 상태와 비교하여 생성, 수정, 삭제를 탐지한다. 최근 30초 동안 변경된 고유 파일 수를 기반으로 대량 변경을 경고한다. 랜섬웨어 확정 판별이나 차단 도구는 아니다.

## 실행 방법
Python 3.10 이상 (Windows 기본 Python 설치의 Tkinter 포함 권장). 외부 패키지 불필요.

```bash
python app.py
```

폴더 선택으로 감시를 시작한다. 안전한 데모 버튼은 임시 폴더에 샘플을 생성하고 8개 수정, 1개 삭제, 1개 생성을 수행한다. 약 1.5초 후 결과를 확인할 수 있다. CSV 보고서는 감시 폴더 외부에 저장하는 것을 권장한다.

## 실행 화면
![안전한 데모 실행 화면](screenshots/test1.png)

## 구현 원리
- core.py: 파일을 64 KiB 단위로 읽어 SHA-256 계산, 이전 및 최초 스냅샷 비교.
- app.py: Tkinter 대시보드, 변경 기록, 기준 상태 비교, CSV 내보내기.
- 위험 점수 = min(100, 최근 30초 내 변경된 고유 파일 수 × 10). 70점 이상 경고. 경험적 규칙이며 검증된 공격 확률이 아니다.
- 폴링 방식이므로 스캔 사이에 발생하고 복원된 변경은 놓칠 수 있다. 대용량 폴더는 검사 시간이 길어질 수 있다. 정상적인 대량 수정에도 경고가 발생할 수 있다. 기준 상태와 기록은 실행 중 메모리에 유지된다. 백업 및 복구는 구현하지 않았다.

## 테스트
```bash
python -m unittest discover -s tests -v
```
생성/수정/삭제, 중복 기록 방지, 대량 변경 경고, 빈 폴더를 검사한다.

## 참고자료 및 AI 활용
- Python hashlib: https://docs.python.org/3/library/hashlib.html
- Python tkinter: https://docs.python.org/3/library/tkinter.html
- Python pathlib: https://docs.python.org/3/library/pathlib.html
- OpenAI ChatGPT: 프로젝트 설계, 초기 소스코드 및 README 작성에 생성형 AI를 활용하였다. 위 문서는 사용 API의 참고자료이며 외부 프로젝트 코드를 복사하지 않았다.

## 라이선스
MIT License (LICENSE 참조). 제출 전 작성자 및 수업의 AI 사용 규정을 확인한다.
