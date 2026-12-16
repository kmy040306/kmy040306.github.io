# 분석 튜토리얼

[tutorial.ipynb](tutorial.ipynb)에 분석 과정, 코드, 결과와 접이식 기법 설명을 정리합니다. 노트북을 실행하고 저장한 뒤 저장소 루트에서 다음 명령을 실행하면 디자인과 목차, 접이식 코드 및 표·그래프 설명을 반영한 `final/tutorial.html`이 생성됩니다.

```bash
python scripts/export_site.py
```

- `tutorial.css`: 튜토리얼 디자인 (HTML 내보내기 시 포함)
- `scripts/export_site.py`: 노트북의 Markdown과 실행 결과를 정적 HTML로 변환
- 코드 셀의 `metadata.tutorial.label` 및 `captions`: 접이식 코드 제목과 실행 결과 설명
- Markdown의 `<details class="method-note">`: 기법 및 논리의 상세 설명

변환 자체는 분석 코드를 실행하지 않습니다. 분석을 변경했다면 먼저 노트북을 전체 실행 후 저장하고, 위 명령으로 HTML을 다시 내보냅니다. 배포 경로는 `/final/tutorial.html`입니다.
