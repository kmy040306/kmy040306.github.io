# 고단백 제품은 효율적인 단백질 공급원인가?

**숭실대학교 AI와 데이터 분석 실습 · 윤석주 · 권민영**

[**프로젝트 페이지 (결과 요약)**](https://kmy040306.github.io/) · [**분석 튜토리얼 (전 과정·코드)**](https://kmy040306.github.io/final/tutorial.html) · [Jupyter Notebook 원본](final/tutorial.ipynb)

## 연구 배경

포장에 단백질 함량이 크게 표시되어 있더라도, 같은 열량으로 얼마나 많은 단백질을 얻는지 또는 당류·나트륨·포화지방은 어떻게 다른지 알기 어렵습니다. 국내 단백질 시장은 2018년 813억 원에서 2023년 4,500억 원으로 성장한 것으로 추정되며([aT 인용 자료](https://www.ysdairy.com/views/promotion/news_view.php?bo_table=press&page=6&wr_id=45)), [스페인 선행연구](https://doi.org/10.3390/nu16244281)에서는 단백질 강조 표시가 반드시 우수한 영양 품질을 의미하지 않는다는 결과를 보고했습니다.

본 프로젝트는 **바·떠먹는 요거트·유제품 기반 음료**의 단백질 강조 제품과 일반 제품을 같은 식품군 안에서 비교합니다. 핵심 지표는 **단백질 효율 = 단백질(g) ÷ 열량(kcal) × 100** (g/100kcal)입니다.

## 주요 결과

| 식품군 | 일반 시리즈 평균 | 강조 시리즈 평균 | 평균 차이 | 통계적 해석 |
| --- | ---: | ---: | ---: | --- |
| 바 | 2.39 | 5.94 | +3.56 | 유의한 차이 |
| 요거트 | 5.10 | 6.87 | +1.78 | 차이 불확실 |
| 유제품 음료 | 3.91 | 12.31 | +8.39 | 유의한 차이 |

단위: g/100kcal. 평균과 차이는 각각 반올림했으며, Welch t 검정의 Holm 보정 p값 0.05를 기준으로 해석했습니다.

- **영양성분:** 강조 음료는 일반 음료보다 당류·포화지방도 유의하게 낮았습니다.
- **회귀분석:** 효율 차이의 크기는 식품군에 따라 달랐습니다(상호작용 공동 검정 p = 0.000326, 탐색적 결과).
- **머신러닝:** 당류·나트륨·포화지방만 사용한 층화 5겹 교차검증 평균 균형 정확도는 다음과 같습니다.

| 식품군 | 기준 모델 | 로지스틱 회귀 | 결정트리 |
| --- | ---: | ---: | ---: |
| 바 | 50% | 70.8% | 70.0% |
| 요거트 | 50% | 53.0% | 58.0% |
| 유제품 음료 | 50% | 100% | 100% |

음료에서 분류 성능이 높았지만, 27개 시리즈에 대한 교차검증의 결과이며 별도 신규 제품에서 검증한 성능은 아닙니다.

- **사례 비교:** 효율 상위 25% 기준으로 선택한 강조 바 5개, 요거트 3개, 음료 4개(총 12개 시리즈)를 삶은 닭가슴살·달걀·두부와 단백질 20g 기준으로 비교했습니다. 같은 표본에서 선택한 탐색적 사례이며 종합적 건강성을 평가하지 않습니다.

## 데이터와 분석 단위

**329,363행 원자료 → 3,431개 후보 → 276개 층화 추출 → 118개 확정 제품 → 92개 시리즈**

| 식품군 | 일반 | 강조 | 합계 |
| --- | ---: | ---: | ---: |
| 바 | 13 | 18 | 31 |
| 요거트 | 24 | 10 | 34 |
| 유제품 음료 | 11 | 16 | 27 |
| 합계 | 48 | 44 | 92 |

포장이나 제조사 공식 설명에서 강조 문구를 판정하고 불확실한 제품은 제외했습니다. 동일 브랜드·제품 라인에서 맛만 다른 제품은 시리즈로 묶어 제품별 지표를 먼저 계산한 다음 시리즈 안에서 평균을 냈습니다. 바·요거트는 100g당, 음료는 100mL당 영양성분을 비교했습니다.

## 분석 과정 및 튜토리얼

| 과정 | 주요 질문·기법 | 튜토리얼 |
| --- | --- | --- |
| 연구 질문과 가설 | 식품군 내 효율 및 다른 영양성분의 평균 차이 | [1장](https://kmy040306.github.io/final/tutorial.html#questions) |
| 데이터 수집·정제 | 정규표현식, 층화 추출, 포장 판정, 시리즈 평균 | [2장](https://kmy040306.github.io/final/tutorial.html#data) · [3장](https://kmy040306.github.io/final/tutorial.html#sampling) · [4장](https://kmy040306.github.io/final/tutorial.html#preprocessing) |
| 탐색적 분석 | 분포·중앙값·Spearman 순위상관 | [5장](https://kmy040306.github.io/final/tutorial.html#eda) |
| 가설검정 | Welch t 검정, Holm 보정, 95% 신뢰구간, 5,000회 부트스트랩 | [6장](https://kmy040306.github.io/final/tutorial.html#tests) |
| 회귀분석 | 강조 여부 × 식품군 상호작용, HC3 공동 Wald 검정 | [7장](https://kmy040306.github.io/final/tutorial.html#regression) |
| 머신러닝 | 로지스틱 회귀, 깊이 3 결정트리, 층화 5겹 교차검증, 균형 정확도·F1 | [8장](https://kmy040306.github.io/final/tutorial.html#ml) |
| 사례 비교 | 단백질 20g 기준 필요량·동반 영양성분 | [9장](https://kmy040306.github.io/final/tutorial.html#comparison) |
| 해석 | 연구 결론 및 표본·일반화 한계 | [10장](https://kmy040306.github.io/final/tutorial.html#conclusion) · [11장](https://kmy040306.github.io/final/tutorial.html#limitations) |

## 저장소 구성

| 경로 | 내용 |
| --- | --- |
| [A_data_eda/code](A_data_eda/code/) | 후보 수집·정제·EDA 및 단백질 20g 환산 |
| [B_statistics_ml/code](B_statistics_ml/code/) | 통계적 가설검정·회귀·머신러닝 |
| [shared/data/processed](shared/data/processed/) | 확정 제품·시리즈·참고 식품 데이터 |
| [shared/results](shared/results/) · [shared/figures](shared/figures/) | 분석 결과표 및 그림 |
| [shared/docs](shared/docs/) | 선정 규칙·데이터 사전·출처 기록 |
| [final/tutorial.ipynb](final/tutorial.ipynb) · [final/tutorial.html](final/tutorial.html) | 실행된 노트북 및 정적 웹 튜토리얼 |
| [scripts/export_site.py](scripts/export_site.py) | 저장된 코드·설명·출력을 HTML로 내보내기 |

## 다시 실행하기

저장소 루트에서 필요한 패키지를 설치합니다.

```bash
pip install -r requirements.txt
```

1. `final/tutorial.ipynb`를 열고 모든 셀을 실행합니다. 분석에 필요한 가공 데이터는 저장소에 포함되어 있습니다.
2. 실행 결과를 저장한 뒤 `python scripts/export_site.py`를 실행하면 `final/tutorial.html`이 생성됩니다.
3. 후보 수집·정제 단계부터 재현하려면 용량 때문에 제외한 원자료(약 135MB)를 받아 `shared/data/raw/`에 파일명과 해시를 맞춰 저장해야 합니다. [출처 기록](shared/docs/sources.csv) 및 [v001 재현 정보](shared/docs/handoff_v001.md)를 참고하세요.

## 자료 출처와 한계

- [가공식품 영양성분 표준데이터](https://www.data.go.kr/data/15100066/standard.do) · [원재료성 식품 영양성분 데이터](https://www.data.go.kr/data/15100064/standard.do)
- [식품안전나라 품목제조보고(원재료)](https://www.foodsafetykorea.go.kr/api/openApiInfo.do?menu_grp=MENU_GRP31&menu_no=661&show_cnt=10&start_idx=1&svc_no=C002) · [제품 선정 규칙](shared/docs/selection_rules.md)
- [식약처 영양표시 가이드라인](https://www.mfds.go.kr/brd/m_1060/view.do?seq=15805) · [분석 기법의 참고 자료](https://kmy040306.github.io/final/tutorial.html#reproduce)

포장 근거를 확인할 수 있었던 제품만 포함했으므로 표본이 전체 시장을 대표하지 않습니다. 가격·흡수율·종합적 건강성은 연구 범위에 포함하지 않았으며, 머신러닝 결과는 추가 표본에서 검증할 필요가 있습니다.
