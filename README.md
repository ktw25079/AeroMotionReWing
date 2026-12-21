# RC카 액티브 리어윙 설계와 동역학 해석

**강태욱** · AeroMotionReWing · 2026 RecurDyn Simulation 경진대회 출품작

직선에서는 항력을 줄이고 코너에서는 뒷바퀴를 지면 쪽으로 누르는 힘을 키우기 위해 각도가 바뀌는 리어윙을 제작했습니다. 실물 RC카에서 저각과 고각 전환을 확인하고, 팀의 RecurDyn 모델로 주행 조건별 하중을 비교했습니다.

**담당 업무** · 차량 CAD 모델링 · 실물 RC카 제작 · RecurDyn 조인트 및 구속조건 설정

[포트폴리오 PDF(2쪽)](presentation/Portfolio.pdf) · [실물 주행 영상](prototype/wing-driving.mp4) · [차량 STEP](cad/Stage15_assembly.step) · [경진대회 발표 자료](presentation/README.md)

| 차량 CAD | 실물 저각 | 실물 고각 | 주행 시험 |
| :---: | :---: | :---: | :---: |
| [<img src="cad/isometric.png" width="270" alt="전후륜과 리어윙을 조립한 초기 차량 CAD">](cad/README.md) | [<img src="prototype/wing-low.jpg" width="156" alt="수평에 가깝게 눕힌 실물 윙">](prototype/wing-low.jpg) | [<img src="prototype/wing-high.jpg" width="156" alt="수직에 가깝게 세운 실물 윙">](prototype/wing-high.jpg) | [<img src="assets/wing-driving.gif" width="116" alt="주행 중 실물 리어윙이 전환되는 모습">](prototype/wing-driving.mp4) |

## 설계 치수와 실물 시험

초기 CAD의 윙 판은 **380 × 138 × 3.2 mm**입니다. 폭과 시위로 구한 기준 면적 0.05244 m²와 종횡비 2.75를 공력식에 사용했습니다.

같은 재질로 판을 3.0 mm까지 얇게 하면 질량은 6.25%, 굽힘 강성은 17.60% 줄어듭니다. 초기 CAD 치수를 기준으로 계산한 두께별 비교입니다. [판 두께와 강성 계산](cad/README.md#윙-판-두께와-굽힘-강성)

지지부는 축 방향으로 양쪽에 1 mm씩 여유가 있었지만, 축에 수직인 단면에서는 두 원통이 겹쳤습니다. [초기 조립도와 간섭 단면](cad/Assembly-review.pdf)을 바탕으로 핀과 구멍을 같은 축에 배치했습니다. [힌지 변경안](cad/README.md#힌지-설계-변경안)의 81개 자세에서 핀과 구멍 사이에는 최소 0.10 mm, 회전부와 지지대 사이에는 최소 0.70 mm가 남았습니다.

[주행 영상 5.83~6.67초](prototype/README.md#주행-중-윙의-움직임)에서 윙이 세워지는 과정을 볼 수 있습니다. 아래 윙각과 응답 시간, 토크, 항력은 RecurDyn 해석 결과입니다.

## 리어윙이 한 바퀴 넘게 돌던 문제

초기 모델에서 윙과 차체를 잇는 내부력이 힌지에 불필요한 회전 모멘트를 만들었습니다. 팀은 이 힘과 힌지의 강제 회전을 해제하고, 서보 토크로 윙을 움직이도록 바꿨습니다. 공기력은 실제 윙각으로 계산해 차체의 압력중심에 적용했습니다.

수정 후 **66초 동안 윙각은 4.56°에서 88.92° 사이로 움직였습니다.** 목표각은 고속 직선 5°, 코너 40°, 강한 제동 85°입니다. 그래프는 첫 번째 제동 응답을 보여 줍니다.

<a href="results/wing_angles_0p1s.csv">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/wing-angle-response-dark.png">
    <img src="assets/wing-angle-response.png" alt="31~35초의 리어윙 각도 응답. 목표각 85°에서 실제각은 33.5초에 51.0°, 34.0초에 83.4°">
  </picture>
</a>

원본 목표각 기록에서 첫 제동 명령 85°는 1.64초간 유지됐습니다. 윙이 목표각의 ±2° 안에 들어오기까지 **0.75초**가 걸렸고, 남은 **0.89초** 동안 이 범위를 유지했습니다. 두 번째 구간에서는 각각 0.68초와 1.78초였습니다. [두 구간의 시작 각도와 응답 비교](results/README.md#제동-목표각을-따라가는-시간)

최대 토크 **2.985 N·m**는 제어식의 전개 속도 상한으로 설명됩니다. 실물 서보의 부하 여유는 측정하지 않았습니다. [66초 응답과 토크 계산](results/README.md)

### 직선에서 기록 목표각과 재계산값이 달라진 구간

29~32초 동안 기록 목표각이 0.01초 사이에 20° 넘게 바뀐 구간은 **73개**였습니다. 같은 시각의 입력으로 계산하면 **8개**였습니다. 횡가속도로 코너 비율은 재현됐지만, 이 비율로 계산한 목표각과 저장된 목표각이 달랐습니다.

<a href="results/target_trace.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/target-trace-dark.png"><img src="assets/target-trace.png" width="100%" alt="29.48초의 목표각 기록 40°와 재계산값 5°, 토크 지령 2.51 N·m와 솔버 적용값 0.10 N·m"></picture></a>

29.48초에 토크 지령은 2.51 N·m였고 힌지에 적용된 값은 0.10 N·m였습니다. 두 기록이 갈리는 계산 단계를 찾았습니다. 솔버 내부의 평가 시점이 영향을 줬는지는 추가 해석이 필요합니다. [목표각과 토크를 대조한 과정](results/target_trace.md)

목표각이 급변한 73개 구간에서 같은 0.01초 동안 **해석 윙각은 최대 0.124°** 변했습니다. [차체에 적용된 항력과 다운포스 변화](results/target_trace.md#4-급변한-순간에-윙과-공력은-얼마나-변했나)도 나머지 227개 구간과 비교했습니다.

## 직선에서 윙을 눕힌 효과

<a href="assets/drag_comparison.png">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/drag-straight-dark.png">
    <img src="assets/drag-straight.png" alt="고속 직선 구간 ②에서 항력 크기는 40° 고정윙 약 1.0 N, 5° 액티브윙 약 0.25 N">
  </picture>
</a>

[발표 자료 29쪽](presentation/Final_Report.pdf) 구간 ②에서 읽은 윙 항력은 40° 고정윙 약 1.0 N, 5° 액티브윙 약 0.25 N입니다. **약 75% 차이는 이 직선 구간의 윙 항력에 한정됩니다.**

## 코너 목표각 40°에서 얻는 다운포스

[코너 주행 해석](presentation/README.md)에서는 5° 고정윙과 40° 액티브윙을 비교했습니다. 해석 후에는 같은 차속에서 40°를 유지할 때와 다운포스가 최대인 45°일 때의 차이를 계산했습니다.

차속을 26.805 km/h로 고정하면 45°에서 40°로 낮출 때 **다운포스는 1.52%, 항력은 13.02% 감소**합니다. 이 공력 모델에서는 최대 다운포스의 약 98.5%를 유지하면서 항력을 줄일 수 있습니다. [각도별 하중과 계산식](model/README.md#같은-차속에서-윙각만-바꾸면)

## 설계와 검증 자료

| 단계 | 확인할 내용 |
| --- | --- |
| 설계·제작 | [차량 조립체와 부품 구성](cad/README.md) · [조종기와 실물 시험](prototype/README.md) |
| 모델링 | [힌지·서보·공력 계산식](model/README.md) · [모델 구성 코드](analysis/stage43_repair_active_wing.py) |
| 결과 검증 | [해석 데이터와 판정 기준](results/README.md) · [Python 검증과 MATLAB 그래프 재현](analysis/README.md) |
