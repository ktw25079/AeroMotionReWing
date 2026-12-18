# RC카 조립체

차체에 현가장치와 조향계를 배치하고, 후방에 리어윙과 지지대를 조립한 초기 CAD입니다. [차량 STEP](Stage15_assembly.step)은 9개 그룹, 총 **209개 솔리드**로 구성됩니다.

[![초기 조립체 등각도. 뒤쪽 주황색 부품은 리어윙](isometric.png)](Stage15_assembly.step)

| 정면 | 측면 | 평면 |
| :---: | :---: | :---: |
| [![앞바퀴와 조향 장치](front.png)](front.png) | [![차체와 윙 지지대](side.png)](side.png) | [![차체 위쪽과 네 바퀴의 배치](top.png)](top.png) |

## 윙 판과 지지부 치수

<a href="Stage15_assembly.step"><picture><source media="(prefers-color-scheme: dark)" srcset="wing-dimensions-dark.png"><img src="wing-dimensions.png" width="100%" alt="초기 윙 판 380 × 138 mm, 두께 3.2 mm. 지지부 안쪽 폭 17 mm와 연결부 폭 15 mm의 Y축 투영 비교"></picture></a>

윙 판이 조립체에서 기울어져 있어 외곽 상자의 X·Z 길이로는 시위를 구하기 어렵습니다. [STEP의 12개 모서리](../analysis/check_wing_design.py)에서 같은 길이 네 개씩을 묶어 폭·시위·두께를 구했습니다.

| STEP 부품명 | 확인한 치수 | 설계 및 해석에서의 의미 |
| --- | --- | --- |
| `AERO_REAR_WING_001` | 폭 380 mm, 시위 138 mm, 두께 3.2 mm | 기준 면적 0.380 × 0.138 = 0.05244 m², 종횡비 380 / 138 ≈ 2.75 |
| `AERO_REAR_WING_SUPPORT_003`, `_004` | 안쪽 면 Y = −111.5, −94.5 mm | 두 면 사이의 폭 17 mm |
| `AERO_REAR_WING_004` | 양 끝 Y = −110.5, −95.5 mm | 폭 15 mm, 지지부와 좌우 각 1 mm 간격 |

오른쪽 그림은 부품의 Y축 방향 폭만 비교한 도해입니다. 1 mm는 초기 CAD의 명목 간격입니다. 가공 공차, 축의 끼워맞춤과 회전 중 간섭은 별도 검토가 필요합니다.

[공력식과 각도별 하중](../model/README.md) · [치수도 생성 코드](../analysis/plot_wing_dimensions.py)

## 초기 CAD와 해석 모델의 차이

| 구성 | 솔리드 수 | 포함한 그룹 |
| --- | ---: | --- |
| 차체 | 90 | 하부 76개, 상부 14개 |
| 현가장치 | 76 | 전륜 좌우 각 17개, 후륜 좌우 각 21개 |
| 조향계 | 11 | 조향 부품 |
| 바퀴 | 20 | 휠과 타이어 |
| 공력 장치 | 12 | 리어윙과 지지 구조 |

[조립 그룹별 수량·체적](assembly_groups.csv)은 형상 기준입니다. [최종 RecurDyn 모델](../model/README.md)은 운동을 기준으로 구분한 강체 64개와 조인트 62개로 구성했습니다. 초기 CAD 단계에서는 윙의 각도를 구동했고, 최종 모델에서 서보와 공기력을 차량 거동에 연동했습니다.

STEP 뷰어로 열면 +X는 차량 앞쪽, Y축은 바퀴 축 방향, +Z는 위쪽입니다. [실물 저각·고각 비교](../prototype/README.md)
