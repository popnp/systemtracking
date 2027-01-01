# 아파트 시스템 지도 (A-01)

한국의 아파트가 스스로를 재생산하는 열 개의 고리를 원으로 그린 근거 지도.

- `index.html` — 원형 지도. 끌어서 이동, 확대, 고리 선택. 숫자를 누르면 그 수치의 출처 원문이 열린다.
- `A01_apartment_circular_v2.svg` / `.pdf` — 같은 지도의 편집용 SVG와 1600 × 1600 mm 출력용 PDF.
- `regions.html` + `data.json` — 이전 판(영역 지도). 기존 노드 133개와 선 239개가 그대로 있다.
- `loops/` — 고리 열 개의 연결별 조사 원자료 (판정 · 근거 · 출처 · 끊기는 조건).
- `tools/` — 지도를 만드는 스크립트. `circular_build.py`가 `data.json`에서 SVG를 만들고, `circular_verify.py`가 자료가 빠지지 않았는지 대조한다.

## 읽는 법

- 가운데 고리 = 아파트. 고리의 굵은 호 넷 = 소유 · 구매 · 공급 · 재고. 호의 길이는 그 호에 닿는 원의 수로 정해진다.
- 원 = 고리 하나. 실선 = 지지, 파선 = 부분, 열린 끝 = 자료 없음. 짧은 가로선 = 끊기는 조건.
- 붉은 선 = 저자가 설계자로 있던 자리.
- `[원문]` 1차 자료를 직접 연 것 · `[보도]` 1차 자료를 인용한 기사 · `[검색 요약]` 요약만 본 것.

GitHub Pages: Settings → Pages → Deploy from a branch → main / (root).

## 시안

- `studies/A01_partial_purchase_v3.svg` · `.png` — 부분 시안. 구매를 노드로 두고 고리 02 · 10 · 09 · 05를 매달고 01은 닿지 않게 둔 것. 글자 크기 둘, 선 굵기 하나(실선 지지 · 파선 부분 · 끊긴 선 자료 없음). 근거는 그림에서 빼고 번호만 남김. `index.html`은 바꾸지 않음.
- `studies/A01_partial_purchase_v3b.svg` · `.png` — 같은 시안에서 화살촉을 열린 모양으로, 파선을 3분의 1 간격으로 바꾼 것.
- `studies/A01_partial_purchase_v4_notes.pdf` · `.svg` · `.png` — 포트폴리오 한 장 시험(가로 420 × 297 비례). 그림에는 번호만 두고 근거는 오른쪽 주석으로. PDF에서 번호와 주석을 누르면 출처가 열림.
- `studies/A01_partial_purchase_v4_notes_en.pdf` · `.svg` · `.png` — 같은 한 장의 영문 시험. 글꼴 Space Mono. 항 이름과 주석 번역은 확인 전.
- `studies/A01_apartment_map_v5_en.pdf` — 전체 지도 5판(영문, 두 쪽). 접점 다섯(거래·취득 / 소유 / 거주·사용 / 기존 재고 / 생산·공급)과 공유 노드 다섯(자산가치 / 취득자금 / 주거 선호·수요 / 정비·개발사업 / 임대차·전세). 1쪽 그림(번호만), 2쪽 주석(선마다 근거 하나, 누르면 출처). `_drawing.pdf`는 그림만. 만드는 코드는 `tools/full/`. `index.html`(2판)은 그대로.
- `studies/A01_apartment_map_v6_onepage_en.pdf` — 같은 지도를 한 장(2 : 1 쪽)에. 가운데 그림, 양옆에 글 단 둘씩, 주석 47개 전부. 제목 · 저작권 · 쪽 번호 자리는 비움.
- `studies/A02_apartment_map_v7_onepage_en.pdf` — 한 장 배치 고침. 아파트를 쪽의 정중앙에 두고, 범례 묶음(소개 · LOOPS · LEGEND)을 그림의 왼쪽 아래로 옮김.
- `studies/A02_apartment_map_v8_onepage_en.pdf` — 한 장 배치 고침. 주석 단 둘째 · 셋째 · 넷째를 쪽 위까지 올려 쓰고(첫 단은 제목 아래), 그만큼 주석 글자와 그림을 키움.
- `studies/A01_apartment_map_v9_onepage_en.pdf` — 한 장 배치 고침. 범례를 그림 아래에 가로 띠로 깔고 글자를 그림의 이름과 같은 크기로 키움. 고리 이름 묶음은 그 위 왼쪽.
- `studies/A01_apartment_map_v10_onepage_en.pdf` — 붉은 주석(저자의 발견 · 질문 · 개입, #B44338) 12개, 새 항 셋(JEONSE DEPOSIT ASSUMPTION · LOAN REPAYMENT · FUTURE INCOME), 새 선(05–5 대출 → 취득자금, 05–6 상환). 고리 표 삭제, 제목은 그림 아래 가운데.
- `studies/A01_apartment_map_v11_onepage_en.pdf` — 교육 근거 복원(01–2에 92% · 5.4배), 01–5 ACCESS TO SCHOOLING → HOUSE PRICE · ASSET VALUE 파선(부산 · 울산 연구, 통계적 관계)과 붉은 주석, 주석 단 사이 간격 축소.
- `studies/A01_apartment_map_v12a_life_en.pdf` — 시험판. 붉은 글을 '한 사람의 생애' 열두 문장(+ The next life begins.)으로 바꾸고 관계선의 곡률을 따라 씀. 붉은 지시선 없음. 노드 자리와 검은 선은 11판 그대로. 기록된 관계가 없는 세 문장(06 · 07 · 11)은 아파트의 원과 접점 고리를 탐.
- `studies/A01_apartment_map_v12b_life_guide_en.pdf` — 같은 판에 01 → 12 순서를 잇는 붉은 가선을 더한 것. 지금 배치에서 생애의 순서가 한 방향으로 돌지 않음을 보이는 확인용.
- `studies/A01_apartment_map_v13_life_en.pdf` — 12a(가선 없음)를 바탕으로: 접점 · 공유 노드의 원 크기를 하나로, 새 항 셋(JEONSE DEPOSIT ASSUMPTION · LOAN REPAYMENT · FUTURE INCOME)이 두 번 찍혀 굵어 보이던 것 고침, 05–6 두 선을 곡선으로.
- `studies/A01_apartment_map_v14_blue_en.pdf` — 13판 + 검토용 파란 층: 보유세 · 세제 감면(07–5 · 07–6), 가족(F–1~3), 노후(L–1~3), 정비의 손익(X–1~4). 검은 직선 꼬리도 모두 곡선으로. 붉은 07 · 11은 새 선을 탈 수 있게 함.
- `studies/A01_apartment_map_v15_data_en.pdf` — 14판 + 2026.12.13 근거 보강: 05–2 · 06–4 지지로(금융 · 건설산업 고리는 모든 연결이 지지), 03–4 부분으로(용적률 상향 규칙 둘), J–3 지지로(전세 가구 · 보증금 총액), L–3 부분으로, 새 연결 Q–1(분양 · 청약). 끊긴 선은 끝을 막대로 닫음. 바뀐 것은 파란색. 새 근거는 `data.json`과 `evidence_261213.json`에.
- `studies/A01_apartment_map_v16_en.pdf` — 15판의 파란 것을 모두 검정으로 돌리고, 이번에 더한 것만 파랑: 이주 · 재정착(E–1 나감, E–2 돌아옴 27.7%, E–3 끊긴 선), 도시 형태(U–1 합필, U–2 용적률, U–3 사업성). 뺀 것: 09–5, X–2(현금청산은 E–3의 주석으로). 그림 아래 제목 두 줄을 없애고 가운데 APARTMENT를 제목 크기로(두른 원 삭제, 아래에 'THROUGH RECORDS FROM 1999 TO THE PRESENT'). 주석 제목은 분류만. 근거는 `evidence_261213_v16.json`.
- `studies/A01_apartment_map_v17_en.pdf` — 16판에서: 원 크기를 하나로 줄임(반지름 112 → 95, ACQUISITION · DEVELOPMENT가 들어가는 가장 작은 크기), HOUSE PRICE · ASSET VALUE를 네 줄로. 파란 층을 없앰(모두 검정, 범례의 BLUE 줄 삭제). 붉은 글의 번호(01–12)를 빼고 글을 다시 앉힘, 범례도 'ONE LIFE'로. 붉은색을 #B44338 → #FF0000. 만드는 코드는 `tools/full/onepage11.py`.
- `studies/A01_apartment_map_v18_loopnames_en.pdf` — 시안. 17판 + 고리(원) 열 개에 이름을 원을 따라 씀(번호 + 주석 제목, 검정, 붉은 글과 같은 크기). 어느 원이 금융이고 어느 원이 교육인지, 원끼리 어디서 만나는지 보이게. 02 · 09 이름은 번호 · 화살표와 조금 겹침. 만드는 코드는 `tools/full/onepage12.py`. 17판은 그대로.
- `studies/A01_apartment_map_v19_en.pdf` — 두 쪽(1쪽 그림 · 범례, 2쪽 주석 전부, 누르면 출처). 17판 + 고리 이름(18판 시안) + 새로 더한 것 다섯: 표준 평면 N–1~4(84㎡ · 발코니 확장 · 분양가 밖의 옵션), 단지의 경계 G–1~4(공공보행통로 → 용적률, 준공 뒤 펜스, 단지 안의 임대 세대), 기반시설 · 신도시 I–1~4(기부채납 → 용적률, 1989 신도시 → 노후계획도시), 가족이 취득으로 돌아오는 선 F–4 · F–5(특별공급), 멈추는 자리 W–1 · W–2(준공 후 미분양 3만1307, 미거주 172만). 주석이 한 장에 들어가지 않아(글자 5.6 아래) 두 쪽으로 나눔. 만드는 코드는 `tools/full/onepage13.py`, `tools/full/twopage.py`. 오른쪽(정비사업 둘레)과 F–5의 길이는 배치를 다시 잡을 것.
- `studies/A01_apartment_map_v20_en.pdf` — 바깥 고리. 19판 그림을 그대로 안에 두고, 쪽 가득 타원 하나를 둘러 도시 스케일의 관계 여섯(11 TERRITORIAL ENCLOSURE · 12 INFRASTRUCTURE · 13 SPATIAL SORTING · 14 DISPLACEMENT · 15 PRIVATE GOVERNANCE · 16 URBAN STANDARDISATION)을 놓음. 각 관계에서 가는 선이 그 관계를 이루는 안쪽 항으로 감(인과가 아니라 어떤 기록으로 이루어지는가). 붉은 두 줄: A life / A city that fits the apartment. 2쪽 주석에 11–16 더함(관리비 24.9 → 30.6조, 서울 3.93% · 지방 0.16%, 아파트 47.7% → 65.8%). 만드는 코드는 `tools/full/outer.py`.
- `studies/A01_apartment_map_v21_en.pdf` — 20판의 바깥 타원 · 색인형 연결을 없애고, 도시 스케일의 관계 11–16을 01–10과 같은 문법(원 = 고리, 원 위의 항, 실선 · 파선 · 끊긴 선, 원을 따라 쓴 제목)으로 지도 안에 넣음. 배치를 처음부터 다시 계산(`tools/full/model20.py`, `best_v21.json`). 새 항: CAPITAL REQUIRED · WHO CAN LIVE THERE(13), ROADS · RAIL · LAND VALUE NEARBY(12), NEARBY RENTS(14), MANAGEMENT FEES · RESIDENTS' COUNCIL · FENCES · RULES · ACCESS(15). 합친 항: 공공보행통로 + 기부채납 → ROADS · PARKS · SCHOOLS · PASSAGES, 펜스 + 이용 규칙 → FENCES · RULES · ACCESS. 닫히는 고리는 11 · 15뿐, 12 · 13 · 14 · 16은 열린 채(자료 없음 / 선 없음). 글자 · 원 크기는 17판과 같고(축척 0.3905), 쪽은 571 × 285 mm로 커짐. 양옆 띠는 평면 · 법규표 · 사진을 넣을 자리. 2쪽 주석에 11–16 더함(기존 주석은 그대로). 그리는 코드 `tools/full/draw21.py`.
- `studies/A01_apartment_map_v22_en.pdf` — 21판 배치 그대로, 검토 의견 적용. CODE 층(파랑 #0050FF, 글로만 — 아직 넣을 시각 자료가 없음): 청약 가점표 · 대출 심사 기준 · 기부채납 도면 · 주택연금 지급표 · 84㎡ 평면 · 올림픽공원 비석 · 공공보행통로와 펜스 · 분양동 · 임대동 외관 · 학군 지도 · 내가 설계한 입면, 그리고 그것이 바꾸는 수치(무주택 기간 · 부양가족 · 가입 기간 → 점수 / 소득 · 부채 → 대출 한도 / 공공에 내는 땅 → 추가 용적률 / 나이 · 집값 → 월 지급금). 붉은 글: 도시의 발견 셋(공공 공간 → 용적률 계산, 열린 통로 → 닫힌 문, 공용 공간 → 점유 형태), 청약 문장의 savings history 고침, DWELLING 옆 'Once inside…', 노후 문장을 HOUSING PENSION 쪽으로, VISUAL ARTICULATION 옆 MY INTERVENTION. 논리: WHO CAN BUY THERE, NEARBY APARTMENT PRICES, 11–1 · 12–2 · 13–2 · 16–1 문장 고침, 16–1 파선. 코드 `tools/full/draw22.py`. 범례에 관계 수(100: 실선 63 · 파선 34 · 자료 없음 3)와 +n(장부 loops/*.json에 더 있는 근거 수)의 뜻을 적음.
- `studies/A01_apartment_map_v23_en.pdf` — 배치를 가로로 펼쳐 다시 계산(타원 경계 1.6 : 0.62, 글자 사이 여유 90 — `layout.c`의 set_shape, `best_v23.json`). 붉은 생애 문장에 작은 서수 i–xiii(도시 문장 셋 · 'The next life begins.'은 서수 없음). 이어지는 선 NEWLY → CHILDREN → SPECIAL SUPPLY를 한 원호로. 파란 CODE 글은 항과 겹치지 않게 자리를 다시 찾음. `_faint_en.pdf`는 같은 판에 고리마다 연한 전체 원을 깐 시험. 코드 `tools/full/draw23.py`.
- `studies/A01_apartment_map_v24_en.pdf` — 23판 연한 원 판을 바탕으로: 선이 가장 많이 걸린 항 넷(RENEWAL 17 · SUPPLY 12 · ACQUISITION 11 · HOUSE PRICE 7)에 선 수를 다섯씩 묶은 획으로 적음(범례에 한 줄). 붉은 질문문 둘을 명령문으로: vii Plan the family around the home. / xii Convert your home into a monthly payment. 코드 `tools/full/draw24.py`.
- `studies/A01_apartment_map_v24_en_map.pdf` · `_legend.pdf` · `_data.pdf` — 24판을 InDesign에 넣기 쉽게 한 장짜리 PDF 셋으로 나눔: 지도만(367 × 245 mm, 여백 최소), 범례만(붉은 두 줄 포함), 데이터(주석)만. 축척은 셋 다 같음. 코드 `tools/full/split24.py`.
- `studies/A01_apartment_map_v25_en_map.pdf` · `_legend.pdf` · `_data.pdf` — 24판에서: Q–1(생산 · 공급 → 취득)을 휘는 곡선이 아니라 고리 10의 빈 구간의 호로 그려 고리 10이 한 원으로 닫힘. 빨강을 사진(닭의 볏)에서 뽑은 #C0304C로. 파란 글(코드 층)을 한국어로(Noto Sans CJK KR), 비석은 명지국제신도시. MY INTERVENTION이 파란 글보다 먼저 자리를 고름. 코드 `tools/full/draw25.py` · `split25.py`.
- `studies/A01_apartment_map_v25_loop17_en_map.pdf` · `_legend.pdf` · `_data.pdf` — 시안: 고리 17 DWELLING EXPERIENCE(LIVED ONLY IN APARTMENTS → INVESTMENT VALUE · BRAND · STATUS → HOUSING PREFERENCE · DEMAND, 둘 다 파선, 닫히지 않음)을 HOUSING PREFERENCE · DEMAND에 매달린 새 원으로. 배치는 다시 계산하지 않고 원 하나만 끼움(쪽이 위로 22 mm 늘어 367 × 267 mm). 붉은 문장 x "Learn to value a home as an investment, a brand, a status."를 원 위에 두고 뒤의 서수를 하나씩 밀었음. 근거는 `loops/G_L17.json`. `LOOP17=1 python3 split25.py`.
- `studies/A01_apartment_map_v26_en_map.pdf` · `_legend.pdf` · `_data.pdf` — 배치를 다시 계산(`model25.py`, `best_v25b_l0s-1.json`). 고리 17 DWELLING EXPERIENCE가 DWELLING · USE와 HOUSING PREFERENCE · DEMAND를 다 지나는 원(파선 둘). 고리 18 TRADING UP 새로: HOUSE PRICE → SALE OF THE CURRENT HOME → PURCHASE FUNDS(실선 둘), 코드 1세대 1주택 비과세 · 일시적 2주택. 붉은 문장 x · xiii 추가, 서수 i–xv. 근거 `loops/G_L17.json` · `H_L18.json`. 초안 — 붉은 글 겹침 남음. 코드 `tools/full/draw26.py`.
- `studies/A01_apartment_map_v27_en_map.pdf` · `_legend.pdf` · `_data.pdf` — 26판 배치 그대로, 집을 얻는 네 길을 구분: 새 선 X–5 MEMBERS' CONTRIBUTION → OWNERSHIP(재건축 조합원, 둔촌 5,930 → 12,032, 일반분양 4,786)과 02–5 GIFT · INHERITANCE → OWNERSHIP(집합건물 증여 등기). 들어오는 화살표 끝에 길 이름: BY SUBSCRIPTION · ON THE MARKET · AS A MEMBER · BY GIFT OR INHERITANCE. 청약 가점표 파란 글에 "2025 서울 당첨 평균 65.81점". 관계 106. 코드 `tools/full/draw27.py`.
- `studies/A01_apartment_map_v27_courier_en_map.pdf` · `_legend.pdf` · `_data.pdf` — 27판과 같은 내용·배치, 영문 글꼴만 Space Mono → Courier(PDF에는 URW의 Courier 복제 Nimbus Mono PS가 들어감; SVG는 'Nimbus Mono PS', Courier 순). 한글(파란 코드 글)은 Noto Sans CJK KR 그대로.
- `studies/A01_apartment_map_v31_en_map.pdf` · `_legend.pdf` · `_data.pdf` — 31판: 영문 글꼴을 Courier(Nimbus Mono PS)로. 지도는 30판 PDF, 범례는 28판 PDF에서 글자 자리·각도·크기·색을 그대로 두고 글꼴만 바꿈(`tools/full/swap_courier31.py`). 28~30판의 생성 코드는 저장소에 없음. 데이터는 27판 Courier와 같음. 한글(파란 코드 글)은 Noto Sans CJK KR 그대로.
- `studies/A01_apartment_map_v32_en_map.pdf` · `_legend.pdf` · `_data.pdf` — 32판: 31판에서 항 이름(6.58pt, 원 안·밖)의 행간을 글자 크기의 약 1.33배 → 1.10배로, 모든 선 굵기 70%, 화살표 머리 70%, 선 번호 라벨을 자기 선 쪽으로 당겨 간격 약 1.5pt, 범례 소제목 LEGEND를 항 이름 크기(6.58pt)로(`tools/full/build32.py`, `labelgap.py`). 데이터는 31판과 같음.
  - 32판 범례(`tools/full/leg32.py`): 줄 간격 0.9배, 설명 글 5.84→6.2pt, 소제목 LEGEND와 왼쪽 기호 글(ABC · * · RING · RED)은 6.58pt.
  - 32판 데이터(`tools/full/data32.py`): 27판 주석 그대로, 소제목을 지도 항 이름 크기(6.58pt)로, 본문 행간 1.5→1.3배, 본문 6.2→6.8(4.46→4.9pt), Courier.
  - 32판 지도 고침: 붉은 문장 v를 "Pay a deposit that becomes someone else's home."로, viii를 "Buy a home with your parents' money, a tenant's deposit and your future wages."로(옛 곡선 줄을 따라 다시 놓음).
- `studies/A01_life_v1_en.pdf` — A LIFE: 지도의 붉은 생애 문장 i–xv를 원 위에. 세 고리(갈아타기 xiii→viii, 재건축 xii→ix, 보증금 v→viii)를 연한 원으로, 건축이 직접 나오는 문장(ix · xii)과 도시 문장 셋은 파랑(`tools/full/life_page.py`).
- `studies/A01_life_v2_en.pdf` — A LIFE 2판: 세 고리의 관계선을 곡선(스플라인) 대신 각 고리 원의 일부(호)로. 제목을 위로 올림.
- `studies/A01_life_v3_en.pdf` — A LIFE 3판: 지도 쪽 크기 그대로, 원은 지도에서 MY INTERVENTION 주변 정도 크기(반지름 70pt), 문장은 지도 붉은 글 크기(5.26pt), 제목은 원 안 글씨 크기(6.58pt). 문장 상자가 겹치지 않게 바깥으로 밀어 배치.
- `studies/A01_life_v4_en.pdf` — A LIFE 4판: 제목을 원 중심에, 도시 문장 셋 삭제, 파랑을 빨강으로, 큰 원을 문장 사이 화살표 열다섯 개로 나눔.
- `studies/A01_apartment_map_v32_en_life.pdf` — 32판 A LIFE(4판 내용): 붉은 글 줄 간격을 지도 붉은 글과 같은 5.53pt로. 이후 고침은 이 이름에 덮어씀.
  - 32판 지도 고침: HOUSING LOANS → PURCHASE FUNDS 직선을 원호로(`tools/full/prearc.py`로 30판 PDF 전처리), 길 이름(ON THE MARKET 등)을 선에서 1.5pt 띄움, 작은 글(선 번호·길 이름)이 다른 글과 겹치면 작은 글을 옮김.
- `studies/A01_apartment_map_v33_en_map.pdf` — 33판 시험: 다섯 접점(취득 · 생산공급 · 기존재고 · 거주사용 · 소유)을 72°씩 같은 간격으로 고정하고 나머지 배치를 다시 계산(`anneal33.py` → `best_v33.json`, `draw33.py`), 그 뒤 32판과 같은 후처리(`build32.py`). 27판 코드에서 다시 그렸으므로 28~30판에서 손본 배치는 들어 있지 않다. 범례 · 데이터 · A LIFE는 32판 그대로.
- 32판 지도·A LIFE 고침(덮어씀): 고리 이름 10 ARCHITECTURAL DESIGN을 MASSIVE CONTINUOUS FACADE → VISUAL ARTICULATION 구간 바깥으로 옮김(자리를 내주려고 MY INTERVENTION을 오른쪽으로 약 1.8pt, 06 CONSTRUCTION INDUSTRY를 고리 06 원을 따라 약 1.4°). A LIFE의 START를 시작 틱 바로 안쪽에 90도 돌려 세움.
- `studies/A01_apartment_map_v33_en_ring2_mark.pdf` — 33판 위 거친 표시(배치는 33판 그대로): 연두 가는 원 = 다섯 접점을 잇는 원(이미 그려져 있던 RING), 연두 굵은 원 = 둘째 원 후보(반지름 880, 첫째 원의 약 2배). 접점에서 선 하나로 닿는 항 29개를 상자로 두르고 둘째 원 위 자리까지 점선으로(`tools/full/hops33.py`, `ring2mark.py`). 고리 02는 세 항(V · GIFT · P)이 둘째 원에 걸림.
- 33판 덮어씀 — 원형 다섯을 둘째 원(반지름 900 = 첫째 원의 2배, 은선) 위 36° 격자에 고정: 취득자금 0° · 주거 선호수요 36° · 정비개발사업 108° · 임대차전세 252° · 주택가격 288°. 고정점이 셋 이상인 고리(02 · 10 · 03)는 그 세 점을 지나는 원으로 계산(`model.FIXED`, `layout.c`). 비용 4219(펜타곤만 고정했던 앞 33판 2180, `best_v33_pent.json`). 비교용으로 접점과 같은 방향 다섯 칸(72°) 배치도 계산: 비용 8747, 고리 10 · 03이 약 252° 돌아감(`studies/A01_apartment_map_v33_en_72grid_map.pdf`, `best_v33_72grid.json`).
- 33판 덮어씀 — 첫째 원 안은 아파트만: 이웃한 접점끼리의 관계 Q–1(공급→취득) · 03–4(공급→재고) · 02–4(취득→소유)를 첫째 원의 호 위에 그림(`overlay.py` RINGREL). 관계 없는 재고–거주 · 거주–소유 호는 은선. 첫째 원 안을 지나는 선 벌점 10배(`model.INSIDE_W`), 고리 12 · 15는 접점 바깥쪽으로(LOCK), 곡선 · 항 자리 · 고리 이름 · 붉은 글도 첫째 원 안을 피함. 고리 은선은 첫째 원 밖에서만. 둘째 원 36° 눈금(빈 칸). 첫째 원 안을 지나는 선 길이 약 4,500 → 1,100(남은 것: 07–4, X–5 등). 비용 4844.
- 33판 범례 새로 만듦(`tools/full/leg33.py`, 원본 `legend_v28_src.pdf`): RING 줄에 'ARCS ON IT: DIRECT RELATIONS; FAINT: NONE RECORDED', 새 줄 'RING 2 — THE FIVE TERMS SHARED BY LOOPS, ON A 36° GRID'.
- A LIFE 제목 → 'A Life for the Apartment'(32판 life 덮어씀).
- 판 번호 정리: 첫째 원 안을 비운 판(141fa64의 33판)을 34판으로 옮김 — `studies/A01_apartment_map_v34_en_map.pdf` · `_legend.pdf`, 배치 `tools/full/best_v34.json`(그리기: `BEST=best_v34.json python3 draw33.py`, CLEAR=1 기본). 33판은 그 전 판(51ba999, 36° 격자 · 원 안 비우기 전)으로 되돌림 — 배치 `best_v33.json`(그리기: `CLEAR=0 python3 draw33.py`). 33판 범례 파일은 따로 없음(32판 범례).
- 35판 세트 = 33판(36° 격자, 첫째 원 안 비우기 전) 지도 + 범례(32판 범례에 'RING 2 — THE FIVE TERMS SHARED BY LOOPS, ON A 36° GRID' 한 줄, `ARCS=0 leg33.py`) + 32판 데이터 + A Life for the Apartment.

## 움직이는 지도 (live)

- `live/index.html` — 35판 지도를 웹에서 직접 옮겨 보는 판(진행 중). https://popnp.github.io/systemtracking/live/
  항을 끌면 그 항에 걸린 선 · 번호 · 붉은 문장 · 파란 코드가 따라온다. 다섯 접점은 첫째 원, 원형 다섯은 둘째 원 위에서만 돈다(36° 칸, 빈 칸으로만).
  고리 이름을 끌면 그 고리의 항이 함께 옮겨진다. 번호를 누르면 기록과 출처. 옮긴 자리는 브라우저에 저장, '배치 저장'으로 파일로.
  'PDF'는 35판과 같은 축척(1단위 = 0.281 pt)이라 인디자인에 같은 크기로 들어간다.
- `live/scene_v35.json` — 바탕 자료. `tools/live/extract.py`가 35판 계산(best_v33.json, CLEAR=0)에서 노드 · 선(현 좌표계) · 선에 걸린 글 · 노드에 걸린 글 · 고리 원과 이름을 뽑는다.
  build32의 문장 v · viii 교체와 항 이름 행간 1.10을 같이 적용. 35판에서 X–5 선이 MEMBERS' CONTRIBUTION이 아니라 가운데에서 출발하던 것을 두 항을 잇는 호로 바로잡음.
- `live/ledger.json` — 증거 기록장. 새로 찾은 기록(받치는 기록 · 반대 방향 · 곁의 기록)과 판정 제안을 날짜와 함께 쌓는다. 선의 모양은 `verdicts`에 적힌 것만 바뀐다(작가가 정한 판정). 번호를 누르면 원래 주석 아래에 보인다.
- `live/` 해석 층 — '해석' 버튼으로 작가의 읽기(붉은 문장 · MY INTERVENTION · A Life)를 손글씨 A(Architects Daughter) · B(Caveat) · C(Nanum Pen Script) · 원래(Courier 빨강) 사이에서 바꾼다. 손글씨는 검정, 선을 따라 흐른다(스캔한 손글씨가 들어오기 전 임시). 글꼴은 `live/fonts/`(OFL). 'A Life' 버튼은 붉은 문장만으로 된 한 장(`live/life_v35.svg`, life_page.py)을 열고 같은 글꼴로 PDF를 뽑는다.
- `live/grammar.json` — 35판 위에 얹는 문법 수정(판정과 따로). 첫째 원을 화살표 없는 원 하나로(관계가 아니라 틀), 코드를 검정 글 + 틀(넣을 자리)로, E–3 갈래(27.7% RETURN → DWELLING · USE / THE REST → 막대, 범례 FORK), 고리 10에만 관계 동사 시험('동사 · 고리 10' 버튼으로 켜고 끔). 판정: 16–1 · 09–3 · 09–4 실선(ledger.json verdicts).
- `live/sketch.json` — 가정 스케치(빨강): 건축 · 도시 스케일에 더할 항 7 · 선 10(빨강 점선) · 문서 자리 4쌍(검은 상자, 개포 | 명지). '스케치 · 건축/도시' 버튼으로 켜고 끔. 항과 상자는 끌어 옮길 수 있고, '자리 다시 놓기'로 다시 계산. 확인 전의 가정이라 판정 셈에는 들어가지 않는다.
- 웹 지도 조작(2026-12-24): 버튼은 영어. Physics — 끄는 항의 이웃(두 걸음까지, 원 위 허브를 지나서는 퍼지지 않음)이 따라오고 놓으면 출렁이며 자리 잡는다(spring back = 제자리로, drag along = 따라간 자리에 남음, off). 원 위 노드는 끄는 동안 원을 따라 자유롭게 돌고 놓으면 36° 빈 칸에 앉는다. 손글씨 해석은 제 선의 좌표계에 붙어 선과 함께 돌고, 해석을 끌면 그 선의 양 끝 항이 움직인다. 'Slots'로 문서 자리 둘째 단(후보 11묶음)을 켜고 끈다.
- A Life(웹): 누르면 지도에서 생애 문장 · 그 선 · 항만 남고(약 2초 멈춤), 문장이 점과 함께 제 선에서 떨어져 생애 원으로 옮겨 간다. 원에서 화살표(단계 16개: 14칸 + 갈림 둘)와 문장을 누르면 패널: 단계의 기록(ledger에서 "life": "i→ii"), 두 단계의 항 사이에 지도가 이미 그린 관계, 문장이 걸린 지도 선의 기록.
- `live/measures.json` — 숫자로 그린 도식(measured form) 24개: 기준값(선)과 지어진 값(표시). status 1 = 출처 읽음, 2 = 붙여 넣은 글 · 2차 출처의 숫자(점선 틀, 확인 필요), 3 = 숫자 없음(검은 상자). 도식은 `host` 항 곁에 놓이고 `nums`의 관계에 걸린다. `live/sketch.json`의 빨간 선은 B–1 … B–19로 번호를 붙였고 지도와 같은 선 문법(실선 · 점선 · 끊긴 선)을 쓴다. 판정 셈에는 넣지 않는다. 예전 검은 상자(개포 | 명지) 자리는 sketch.json의 `docs_v1`에 보관.
- 2026-12-24 검토 반영: 도식을 단면 · 평면 · 칸 · 바닥으로 다시 그리고 네 스케일(UNIT · BUILDING · URBAN FABRIC · GROUND)로 지도 바깥에 묶음(테두리 없음). 굵은 선 = 기준, 검정 = 잰 값, 작은 글씨 = 그리려고 가정한 것, 작은 점선 원 = 조사 중. 항 아래 번호(M05)가 도식과 짝. 서울시 고시 4건에서 헐리는 건물 동수와 가로 연장을 읽음.

- 2026-12-24 코드: 상자 7개를 없애고 관계선 위의 관문 11개로(`live/codes.json`). 굵은 선 둘 = 수치 · 시간, 점선 칸 = 자격, 점선 막대 = 제도 변경. 도식은 셋(M05 · M25 · M11)만 항 안에, 나머지는 자기 항에 붙여 지도 둘레에(자리는 `sketch.json`의 at). 빨간 항 NATIONAL HOUSING SIZE와 B–5는 관문 C03으로 합침(`sketch.json`의 merged에 보관).

- 2026-12-24 What turns: 실선만으로 닫히는 순환 6개(항 16/71). 있는 기록에서 읽은 새 선 B–20…B–28(제안, 셈에 넣지 않음)과 질문 ?1…?5는 이 보기에서만 보인다(`live/sketch.json`의 loop).

- 2026-12-24 빨강을 없애고 B 선 27개를 관계로 셈: 134개(실선 79 · 점선 51 · 자료 없음 4). What turns는 굵기 없이 흐리기로만. 항 81개 중 17개가 실선 순환 7개에 든다.

- 2026-12-30 A Deposit: 지도에서 꺼낸 고리(`live/circuits.json`). 전세 보증금 하나가 지나는 항 8 · 선 9를 원 둘로(구입 고리 LEASE · JEONSE → DEPOSIT ASSUMPTION → PURCHASE FUNDS → ACQUISITION → OWNERSHIP, 보증 고리 PUBLIC GUARANTEE → JEONSE LOANS → LEASE · JEONSE → UNRETURNED DEPOSITS). 항과 선은 지도의 것 그대로(번호 · 판정), 원 안쪽 = 그 걸음을 붙드는 법 · 문서, 원 바깥쪽 = 규칙이 바뀐 날. 손글씨는 쓰지 않는다. 지도에는 항 둘(JEONSE LOANS · PUBLIC GUARANTEE), 선 B–29…B–31, 질문 ?6, 관문 C12 · C13(J–1)을 더함: 관계 137개(실선 82 · 점선 51 · 자료 없음 4), 실선 순환 8개(항 21/83). 버튼은 circuits.json에 고리를 더하면 저절로 생긴다. PDF는 `printRing('deposit')` → `A01_live_deposit.pdf`(`tools/export_live.py`).

- 2026-12-30 (2) A Deposit 버튼을 내림: 층위가 다르다는 판단(A Life = 결과, 보증금 고리 = 기제). 자료와 지도에 더한 항 · 선 · 관문은 그대로. circuits.json의 `hidden` 고리는 버튼 없이 남고 주소 끝에 `#deposit`을 붙이면 열린다. 같은 틀로 건물 쪽 초안 `#plot`(A Plot, 가제): 땅 고리(RENEWAL → LAND ASSEMBLY → ROADS · PARKS → FLOOR AREA RATIO)와 건물 고리(RENEWAL → SUPPLY → 84 SQ M → STOCK → 30-YEAR RULE)가 RENEWAL에서 만난다. 원 안쪽 = 관문(codes.json에서 빌림), 정거장 = 도식(measures.json).

- 2026-12-30 (3) 전 | 후: 도식 M30–M39(`off` = 지도에는 그리지 않고 항을 누르면 나온다). 한 장으로 모은 초안은 주소 끝에 `#change`(도시 · 평면 · 사람 세 기둥). 구역 숫자는 `live/zones.json`.

- 2026-12-30 (4) A Place: A Life의 짝(버튼). 한남3구역 한 곳을 지도의 선으로 따라간다. 들어오는 선 하나(한 번), 도는 원 8칸, 나가는 선 둘. 도식 M31 · M40–M44, 손글씨는 지도의 저자 문장 그대로. 가운데 제목을 누르면 읽기 초안 7개. `#plot`은 이것으로 대체.
- 2026-12-30 (5) A Place 다시 짬: 칸은 번호 붙은 사건 일곱, 칸 사이마다 다음으로 미는 코드(무엇 = 무엇으로 읽는가, 따르지 않으면). 한국어 / English 전환(`live/ko.json`, 주소 `?lang=ko`). 손글씨는 저자의 영문 그대로 두고 뜻풀이만 따로. 한국어 근거 글은 Claude 번역(확인 필요).
- 2026-12-31 표기 전체 손봄: (1) A Place를 원에서 날짜 순의 띠로. 일곱 걸음 + 2060, 걸음마다 같은 자리에 한 일 · 숫자 하나 · 법 · 빠지는 쪽 · 서류(점선 상자 = 아직 넣지 않은 실물). 선 번호 · 도식 · 출처는 걸음을 눌렀을 때만. 넓은 화면은 한 줄, 보통은 네 칸 두 줄, 휴대폰은 세로. PDF는 한 줄. (2) 첫 화면: A Life → A Place → 지도(색인). 주소 `#map` `#life` `#place`로 바로 들어감. (3) 막대의 편집 도구는 접어 둠. (4) 범례 줄 수 줄임. A Life의 왼쪽 연한 원은 그대로 둠.
- 2026-12-31 (2) 근거 정리: 저자의 문장마다 그 문장을 받치는 기록을 내용으로 다시 골랐다(`grammar.json`의 `support`, 저자 확인 필요). 문장을 누르면 문장 · 받치는 기록 · 링크만 나온다. 링크 없는 기록은 싣지 않는다. 뜻풀이 꼬리표, 걸음 사이 기록 수, 읽기 초안 창, 약한 곳 · 도는 것 버튼(편집 도구로)을 뺐다. A Place: 5 · 7번 걸음의 맞지 않던 법 · 손글씨를 빼고, 법은 법령 조문으로 링크. 첫째 원은 35판처럼 화살표 호로(`ring_arrows`). 남은 일: 기사 링크 약 80개를 통계 원자료로 바꾸기.
- 2026-12-31 (3) 군더더기 걷어내기와 원자료.
  - 첫 화면(표지)과 '처음' · '읽는 법' · '약한 곳' 단추를 뺐다. 바로 지도가 뜬다. 단추 이름은 바뀌지 않고(A Life · A Place · 지도) 지금 보는 것 하나만 검다. 휴대폰에서 누른 단추가 검게 남던 것을 고쳤다.
  - 창에서 뺀 말: '실선 — 기록이 지지한다' 같은 판정 줄, 날짜 · 종류 줄, 제안 · 이유 줄, '새 기록 N', '측정 도식 · 출처 확인함', 'Attached to', 상태 줄. 주석 · 잰 형태 · 스케치 선 · 코드의 글에서 '자료가 없다 / 아직 / 여기서 재지 않았다' 문장을 뺐다(영문은 `grammar.json`의 `note_text`, 35판 원본은 그대로). '조사 중' 표시 넷은 그리지 않는다. A Place 아래 열쇠 글과 빈 서류 칸도 뺐다.
  - 근거는 항목마다 점과 간격. 원자료와 비교(`data.json`, D01~D16)를 기사보다 먼저: 합계출산율, 가계 자산 구성, 가계부채(BIS), 노동시간, 고등교육 이수율과 임금, 사교육비, 아파트 비중, 주택소유, 집값 ÷ 소득, 점유형태, 노인빈곤, 청약통장, 주택 나이, 보유세 비중. 막대로 나란히 놓는다. 기사 링크는 그대로.
  - '규칙'이라 적었던 것을 법 이름으로: 발코니 1.5m는 건축법 시행령 제119조, 동 사이 거리는 건축법 제61조 · 시행령 제86조와 건축조례. 코드의 '법'도 조문 이름으로. A Place 4번의 '이 선에서 갈린다'는 부가가치세와 청약 예치금으로.
  - 그림(잰 형태)과 스케치 선을 누르면 근거가 바로 나온다. 창 안의 줄을 누르면 창이 바뀌지 않고 그 아래에 펼쳐지고, 다시 누르면 접힌다.
- 2026-12-31 (4) A Life의 문장 옆에 코드 문서. 지도에서 그 문장에 이미 걸려 있는 코드만 놓는다(`grammar.json`의 `life_codes`, 문서 이름은 `life_docs`): ii 학군 지도, iv · xi 대출 심사 기준, v 주택임대차보호법 제3조, vi 청약 가점표, viii 자금조달계획서, ix 84㎡ 평면도, xii 도시정비법 제12조 · 국토계획법 시행령 제85조, xiii 1세대 1주택 양도세 비과세, xiv 주택연금 월지급금표. 누르면 그 코드의 근거가 나오고, 문장 창에도 같은 코드가 들어간다. 짝은 저자 확인 필요.
- 2026-12-31 (5) 단추 줄: 언어는 ENG · KR, '도는 것'은 뺐다. 손으로 옮긴 것이 있으면 '원위치' 단추가 나와 한 번에 제자리로 돌린다. 편집 도구는 톱니바퀴이고 비밀번호를 넣어야 열린다(이 탭을 닫을 때까지 유지, 코드에는 해시만). 85㎡가 왜 85인지와 평면이 84로 그려지는 까닭을 N–1 선과 ix 문장의 근거에 넣었다(D17).
- 2026-12-31 (6) 시작과 세 화면.
  - 단추는 Map · A Life · Environment. 떠 있는 메뉴(제목 · 단추 · 알림)는 언어와 상관없이 영어, ENG · KR은 도식과 내용에만 걸린다. 원위치 단추는 기호.
  - 가운데 제목 APARTMENT를 누르면, 그리고 지도를 처음 열면 아파트 비중 자료가 뜬다(`grammar.json`의 `apt`, `data.json` D09 · D18~D21): 주택 재고, OECD · 유로스타트 비교, 가구, 매매, 새로 지은 집. 손글씨 한 줄은 저자의 문장 그대로(`apt_hand`, 영어는 Claude 번역 · 확인 필요).
  - Environment: A Place의 띠 대신, 지도에 더한 잰 도식을 세대 → 건물 → 땅 · 접근 → 도시 조직 → 전 · 후 → 한남3구역 순으로 모은다(`circuits.json`의 `env`). 좁은 화면은 한 줄에 하나. 도식을 누르면 근거. A Place의 띠는 지우지 않고 숨겼다(`#place`).
  - 85㎡에서 끊기는 것(D22~D26, 도식 M45): 부가가치세, 농어촌특별세, 청약 예치금 · 기금 대출 · 특별공급, 정비사업의 규모별 비율, 그리고 85㎡ 초과 9.4%. `≤ 85㎡` 관문과 N–1 선, ix 문장에 붙는다.
  - 남향(D27~D30, 도식 M46): 건축법의 정북 방향, 동짓날 2시간 · 4시간, 공시가격의 층 · 향 등급(2023년 공개 결정, 2024년 철회), 시장이 되풀이하는 순서. 10–c · 10–2 선에 붙는다.
  - 고친 것: 손으로 더한 항에 붙은 도식 11개가 눌러도 열리지 않던 것, 항 옆의 작은 도식 번호가 손가락으로 잘 눌리지 않던 것. 손으로 더한 항을 누르면 그 항의 선과 도식이 뜬다. 창의 굵은 가로줄과 펼친 곳의 세로줄을 뺐다.
- 2026-12-31 (7) Environment를 말 중심으로. 맨 위에 말이 한눈에 보이고(단지 · 닫힌 단지 · 판상형 · 남향 · 주차 · 필로티 · 베란다 · 84 · 용적률 · 층수 · 전 · 후, 누르면 그 자리로), 말마다 받치는 자료(`circuits.json`의 `env.sheet[].d`)가 먼저, 잰 도식이 그 아래. 새 자료 D31~D36: 가처분소득 대비 가계부채(OECD), 부동산금융 익스포저(한국은행), 1인당 주거용 시가화 면적(OECD), 서울 아파트지구와 '슈퍼블록', 세대당 주차 1대와 일본의 차고증명, 필로티. 05–1 선은 가계부채 → 소득 대비 → 부동산에 묶인 대출 → 자산 구성 순서로 읽힌다.
- 2026-12-31 (8) APARTMENT 창은 숫자가 먼저: 그만큼 채운 검은 원과 퍼센트만 나오고(65.8% · 75% · 54.5% · 78.5% · ≈89%), 누르면 그 아래에 문장 · 비교 막대 · 출처가 펼쳐진다. 손글씨 한 줄은 뺐다. 용적률: M01의 제목을 '재건축 전과 후의 용적률 · 잠실, 청담'으로, 상한과 예외를 한 건으로 묶은 D37(지도의 07–4 · U–2 · U–3 · G–1 · M03 기록에서). 전에 있던 것: D38(서울 준공 아파트의 91%가 정비사업, 진행 중 300곳 중 재건축 170 · 재개발 130).
- 2026-12-31 (9) A Life에서 문장 옆에 뜨던 코드 문서를 뺐다(짝은 `life_codes_off`에 남김). Environment는 A Life처럼 지도에서 출발한다: 지도에 있던 잰 도식(21개)이 그 자리에서 남아 제 말 아래로 옮겨 가고, 나머지는 흐려지며, 말과 자료와 지도에 없던 도식은 그 사이에 떠오른다. 전에 있던 것 네 사례(D39).
- 2026-12-31 (10) 처음 열면 가운데 제목 APARTMENT를 크게 잡고 창을 띄운다. 창을 닫으면 전체 도식으로 물러난다. 창의 X는 내려도 제자리. 동짓날 일조 기록(D28 · M46)의 글을 쉽게 다시 썼다.
- 2026-12-31 (11) 법을 말하는 기록에는 조문에서 그대로 옮긴 구절을 점선 상자에 넣고, 그 아래 조 · 항을 적어 누르면 법령으로 간다(`data.json`의 `law`). 지금은 네 건: 건축법 시행령 제86조 제1항(정북), 도시정비법 시행령 제9조(재건축 100분의 60), 건축법 시행령 별표 1(필로티 층수 제외), 대법원 2003다64602(동지 2시간). 나머지 법 언급은 조문을 하나씩 확인해 채운다.
- 2026-12-31 (12) 확인되지 않은 것을 뺐다: '확인 필요 / to check / 공개 위키'가 붙은 문장을 문장째로(M01의 다른 21건, M24의 대파 · 염전, 질문 ?6의 60.6%, 기록 메모 몇 줄), 출처가 붙여 받은 글뿐인 도식 M10 · M20은 지도에서 내림(자료는 파일에 남김). 베란다: 넣지 않는 면적(D40)과 건축법 시행령 제119조 제1항 제3호 나목의 문구. Environment는 발생부터.
- 2026-12-31 (13) 전 → 후 도식(`pairs`): 짝마다 막대 둘과 그 사이 화살표, 숫자에 단위. M01(잠실 117% → 268%, 청담 85% → 270%)과 M34(60㎡ 이하 63.1% → 29.8%, 60~85㎡ 20.8% → 43.3%, 85㎡ 초과 16.1% → 26.9%)에 적용. 84 아래 순서는 M08 → M43 → M35 → M34 → M45.
- 2026-12-31 (14) 한국어 화면에서 다섯 원 밖의 항 이름을 그 항의 선에 걸린 기록의 말과 숫자로 바꿨다(`grammar.json`의 `node_words`, 60개, Claude의 초안 · 저자 확인 필요). 영어 화면과 35판 원본은 그대로. M14의 숫자에 '세대'.
- 2026-12-31 (15): 선을 펼치면 어느 창에서든 원자료 → 기록 → 코드 → 도식이 함께 나온다(`noteHTML`). 줄에는 걸린 코드 값과 도식 번호가 먼저 보이고, 펼칠 것이 없는 줄은 목록에 두지 않는다. 10–5는 지도에서 내렸다(`hide_nums`). 원위치는 화면을 움직이지 않는다. Environment의 첫 그림을 겹과 고리로(`nest`). 용적률 상한의 변화 D41 · M47, 30년 D42, 전에 있던 땅 D43 · M48, 땅 한 덩어리 D44 · M49. 조문 상자 추가. 영어 화면의 항 이름도 바꿨다.
- 2026-12-31 (16): A Life와 Environment를 두 단계로 끊었다(`lifeStep`, `envStep`, 단추 줄 `#steps`). 1단계는 큰 지도 위에 그 선과 항, 코드, 도식만 진하게 남긴다(`traceShow`). Environment 1단계에는 지도에 이미 있는 선을 이어 읽은 길이 줄로 나오고(`circuits.json` env `paths`), 누르면 그 길만 남고 선마다 기록이 펼쳐진다. 첫 길(85㎡ → 입면)은 저자의 발견, 나머지 일곱은 Claude가 짚은 후보(`by`). 기록 D45(용적률을 낮춘 쪽과 반대한 쪽), D46(85㎡와 발코니 확장의 순서), D47(임대 의무의 변화), D48(왜 단지인가), D49(2008년 입면 기준).
- 2026-12-31 (17): M49에서 스타이버슨트 타운과 강남 슈퍼블록을 빼고 전의 필지(한남3, 119㎡)와 후의 획지(상도15, 119,881㎡)를 넣었다. M42를 없애는 길과 새로 내는 공공의 땅(길 · 공원 · 학교, 구역의 %)으로 다시 그렸다. D48에 주택건설기준 등에 관한 규정 제55조의2를 조문 상자로 넣고 1979년 문장은 뺐다(내용을 확인하지 못함). D47 임대 의무와 용적률의 교환, D49 발코니 70%의 뜻과 2010년 완화, D45 · D46 당시 정부와 시장. 새 기록 D50(1,000세대 이상 단지의 시기별 비율), D51(발코니가 방이 되기까지).
- 2026-12-31 (18): 주차 · 필로티에 D52(차가 간 곳: 1986 아시아선수촌 → 1989~91 신도시 지침 60% → 1994 전국 기준. 1991년 기사는 전국 기준이 아니라 분당 · 평촌 설계 지침이어서 고쳤다), D53(지하가 더 비싸다 · 용적률과 바닥면적이 세지 않는 것, 건축법 시행령 제119조 제1항 제3호 다목), D54(B–17: 녹지율 19.9 → 36.6%, 선을 끊긴 선에서 점선으로), D55(2025 재건축 진단에 지하주차장 항목). 판상형 · 남향에 D56(잰 것: 향별 난방, 남향 동과 남동향 동의 그림자), D57(2005 설문), D58(해가 법에 들어온 순서)을 더하고, 지도에만 있던 D27 · D29 · D30을 Environment 시트에도 올렸다. Claude가 짚은 길 하나 추가: B–16 → B–17 → 03–2.
- 2026-12-31 (19): 가운데 제목의 셋째 줄을 ‘TO JANUARY 2027 · V35’(2027년 1월까지 · v35)로(grammar.json apt_label). ENG/KR은 다시 불러오지 않고 그 자리에서 바꾼다: 자료를 글로 받아 두었다가 언어마다 새로 풀어 그리고(setup · go), 보던 자리 · 단계 · 열린 창 · 펼친 줄을 되살린다(snapState · applyState). 새로 그린 것은 처음 불러온 것과 글자 하나까지 같다(검사 g3). 못 바꾸면 다시 불러오되 같은 상태를 되살린다. Map: 지도에서 한 번 더 누르면 전체가 보이게(mapOut), 첫 화면의 ENG/KR · 잠금 · 톱니는 줌아웃을 일으키지 않는다. 잠금 단추(자물쇠): 켜면 끌어도 화면만 움직이고 항 · 도식은 제자리, 누르는 것은 그대로. Environment에 저자의 문장을 손글씨로(circuits.json sheet[].hand · paths[0].hand, 한국어는 말한 그대로, 영어는 Claude의 번역 초안). 주차: D53(용적률이 세지 않는 것 · 2005년 업계 반대), D59(작은 필지의 필로티: 2002년 9월, 2015년 88.4%), D60(지하가 더 비싸다), 도식 M50(차가 있는 곳: 지상과 지하, 단지 9곳).
- 2026-12-31 (20): M48을 두 가지 셈으로 다시 그렸다(사람이 살지 않던 땅 = 신도시 땅에서 차지한 몫, 사람이 살던 땅 = 전에 살던 가구 → 새로 지은 집. 한남3은 필지 수 대신 8,373 → 5,970). M44는 무엇을 말하는지부터 적었다(옛집 하나 = 새 아파트 한 채의 자격, 그래서 가장 좁은 반지하가 ㎡당 가장 비싸다). 새 기록 D62(한남3: 가구당 구역 땅 46 → 65㎡, 지을 집 평균 79㎡, 살던 가구로 나누면 56㎡), D61(공원, 밖과 안), D33에 OECD가 세는 것(건물 자리와 둘레의 땅)을 적었다. A Life 1단계에 생애의 순서를 문장 · 선 · 코드로 적은 창(lifeShow)을 열었다. 휴대폰 창에서 키 큰 도식은 300px까지(svg.form.tall).
- 2026-12-31 (21): 주차 · 필로티의 손글씨 셋째 줄을 ‘영리한 해법, 셈법이 남긴 자리.’로(Claude의 문장에서 나왔고 저자가 쓰라고 함). 새 기록 D63(단지가 클수록 넓은 진입도로: 6 · 8 · 12 · 15 · 20m, 1994년 개정안).
- 2026-12-31 (22): 창 위에 따라가기 단추 ‹ n / N ›(#walk). 선 하나를 열면 그 선이 든 고리의 앞뒤 선으로(loopLines), Environment 1단계의 길은 그 길의 선 순서로, A Life 1단계는 열다섯 문장 순서로(문장을 눌러도 그 자리로) — 지나온 선만 지도에 남고 화면이 따라간다(walkStops · walkTo · walkCtx · walkSync). Environment 맨 위에 손글씨 한 줄(env.hand): ‘길에 붙은 필지의 도시에서 차단기 안 덩어리의 도시로, 걷는 길은 공공의 길에서 단지 안으로.’(Claude의 문장, 저자가 필기로 넣자고 함).
- 2026-12-31 (23): 공시가격을 코드로(C14, 07–5 소유 → 보유세, 점선 칸 ‘공시가격’; flat = 가파른 선에서도 이름을 위아래에). 새 도식 M51(공시가격이 읽는 것: 지역 · 단지 · 세대 → 시세 × 69% → 공시가격 → 쓰는 곳 67), M52(같은 단지 같은 84㎡, 한 층 차이로 12억 원 선을 넘는 집), 새 기록 D64(공시가격이 닿는 곳, 지방세법 제4조 제1항 상자), D29에 2025년부터 등급 적용을 덧붙임. 주차 · 필로티: 일본 문장 삭제(D35), ‘차가 내려가자’ 삭제(D54, B–17), 줄글이던 연혁을 도식으로 — M53(단면 둘: 실선 = 용적률이 세는 층, 점선 = 세지 않는 자리), M54(연혁: 점선 칸 = 규칙, 검은 네모 = 그 뒤에 지어진 것, × = 거둔 안). 발코니도 같은 꼴로 M55. 새 도식 종류 chron · sect · reads(drawMeasure), 키 큰 도식은 창에서 높이를 묶지 않는다(svg.form.long). 펼친 장의 lead는 앞에 세울 도식의 수.
- 2026-12-31 (24): 펼친 장에서 누른 것을 창에 되풀이하지 않는다. 기록(showData)은 원문 링크와 지도에서 붙은 선만, 도식(showMeasure)은 그림을 빼고 글과 선만. D61은 공원과 단지의 빈 땅만 남기고, 아파트 담장 허물기는 D65로 나눠 닫힌 단지로 옮겼다. D50(대단지 비율)은 지우고 단지 수로 다시 그린 M56으로 바꿨다.
- 2026-12-31 (25): Environment의 줄글을 도식으로. 기록 36개 가운데 26개를 새 도식 23장(M57~M79)으로 그리고 10개는 기존 도식에 붙였다. data.json의 fig = 그 기록을 그린 도식(여럿이면 목록); 도식을 누르면 그 기록의 글 · 조문 · 출처가 창에 나온다(mText). 펼친 장에는 그림 · 제목 · 숫자만 둔다. fb = 도식에 없는 막대라 창에도 남긴다. 새 도식 종류: multi · mosaic · sq · within · roads · mass · dots · north · compass · shade · facade · axis · era · piloti.
- 2026-12-31 (26): 한 · 영 지도의 배치를 같게. 영어판에서 잰 상자 크기 · 관문 자리 · 번호 자리를 grammar.json의 layout에 두고 두 언어가 같이 쓴다(도식이나 항을 더하거나 옮기면 live/를 띄우고 tools/bake_layout.py를 다시 돌린다). 다른 도식에 매달린 항(SK_PERMEAB)도 sketch.json at의 자리를 따른다. 법 조문 상자는 영어판에서 옮긴 말로(data.json law.qe · refe, 끝에 translated), 지도의 ‘코드: …’ 메모도 영어판에서 옮긴 말로(grammar.json code_en). 영문은 Claude가 옮긴 것.
- 2026-12-31 (27): 뺀 것 — 아파트지구 14곳(M60 · D34), 담장을 허문 단지(M64 · D65), 정비 뒤 큰길의 보행(M36), 1인당 공원(D61). 비교 도식은 아파트만 검게, 비교군과 전에 있던 것은 희게(M49 · M58 · M61 · M25 · M40 · M31 · M37 · M13). M13은 2026년 11월 기준이고 같은 셈의 두 시기를 M80으로. M56은 한 해 평균. M59는 도시가 까는 것과 산 사람이 사는 것(who) + 1963 · 1972 · 1979의 규칙 + 84㎡ 가운데 2.5㎡. M63은 재건축 · 재개발의 연혁을 먼저, 들어옴 · 나감으로.
- 2026-12-31 (28): Environment의 펼친 장을 나열 대신 연결선으로(circuits.json env.flow, ringFlow). 세 줄(규칙 · 지어진 것 · 값과 사람)에 28장을 놓고 원인 → 결과 화살표에 동사를 적는다. 나머지는 딸린 도식(+ n)으로 창에. 창에는 앞(←) · 뒤(→)가 나오고 누르면 그 도식으로 옮겨 간다(flowGo); ‹ n / N ›도 이 순서. 포개진 상자(nest)는 뺐다. SH 혼합 단지(M15)를 뺐다. Map · A Life · Environment 단추는 아이콘으로.
- 2026-12-31 (29): 명지(M24)를 뺐다. B–10의 근거는 분당 논밭 69%(D39)로. 정치 → 공급 → 단지가 맡은 공공시설의 선 셋(B–32 ~ B–34), 항 SK_PUBLIC, 도식 M81 · M82, 기록 D67 ~ D69. Environment에는 M82 → M59.
- 2027-01-02 (30): About 단추(ⓘ). 프로젝트 구분 줄, 설명문, 지금 지도에 걸린 링크가 가는 곳(언론 · 법령과 공공기관 원문 · 논문과 연구 · 기업과 개인 · 법령 사본)을 한 칸 = 링크 하나로 그린다. 글과 분류표는 live/about.json, 숫자는 열 때마다 지도 자료에서 센다(srcScan · srcType). 새 출처의 호스트는 about.json의 sources.hosts에 한 줄을 더한다. 분류를 한 번에 보는 스크립트는 tools/sources_classify.py.
