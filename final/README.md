# 분석 튜토리얼

## 노트북 직접 실행

저장소 전체를 다운로드하거나 복제한 뒤, 저장소 루트에서 Python 3.14.7(검증 환경 권장, 패키지 설치에는 Python 3.12 이상 필요) 환경으로 실행합니다. `requirements.txt`는 전체 코드 셀 실행과 결과 재현을 검증한 핵심 패키지 버전으로 고정되어 있습니다.

```bash
python -m pip install -r requirements.txt
jupyter notebook final/tutorial.ipynb
```

노트북에서 커널 재시작 후 모든 셀을 실행합니다. 원본 대용량 CSV 없이도 저장소에 포함된 후보 목록·판정표·제품 및 시리즈 가공 데이터로 모든 셀을 실행할 수 있습니다. 최초 후보 수집과 원자료에 필요한 정제·가공 데이터 재구축을 별도로 수행하려면 [출처 기록](../shared/docs/sources.csv) 및 [v001 재현 정보](../shared/docs/handoff_v001.md)를 참고하세요.

## 웹 튜토리얼 내보내기

[tutorial.ipynb](tutorial.ipynb)에 분석 과정, 코드, 결과와 접이식 기법 설명을 정리합니다. 노트북을 실행하고 저장한 뒤 저장소 루트에서 다음 명령을 실행하면 디자인과 목차, 접이식 코드 및 표·그래프 설명을 반영한 `final/tutorial.html`이 생성됩니다.

```bash
python scripts/export_site.py
```

- `tutorial.css`: 튜토리얼 디자인 (HTML 내보내기 시 포함)
- `scripts/export_site.py`: 노트북의 Markdown과 실행 결과를 정적 HTML로 변환
- 코드 셀의 `metadata.tutorial.label` 및 `captions`: 접이식 코드 제목과 실행 결과 설명
- Markdown의 `<details class="method-note">`: 기법 및 논리의 상세 설명

결론의 효율·균형 정확도·단백질 20g당 열량 그래프는 앞선 코드 셀에서 계산한 데이터로 생성됩니다. 변환 자체는 분석 코드를 실행하지 않습니다. 분석을 변경했다면 먼저 노트북을 전체 실행 후 저장하고, 위 명령으로 HTML을 다시 내보냅니다. 배포 경로는 `/final/tutorial.html`입니다.
