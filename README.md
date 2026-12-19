# RC카 액티브 리어윙 설계와 동역학 해석

**강태욱** · AeroMotionReWing · 2026 RecurDyn Simulation 경진대회 출품작

직선에서는 윙을 눕혀 항력을 줄이고, 코너에서는 뒷바퀴를 지면 쪽으로 누르는 힘을 키우도록 설계했습니다. 실물 RC카로 윙의 전환 동작을 확인하고, 팀의 RecurDyn 모델로 주행 조건별 하중을 비교했습니다.

**담당 업무** · 차량 CAD 모델링 · 실물 RC카 제작 · RecurDyn 조인트 및 구속조건 설정

[포트폴리오 PDF(2쪽)](presentation/Portfolio.pdf) · [실물 주행 영상](prototype/wing-driving.mp4) · [차량 STEP](cad/Stage15_assembly.step) · [경진대회 발표 자료](presentation/README.md)

| 차량 CAD | 실물 저각 | 실물 고각 | 주행 시험 |
| :---: | :---: | :---: | :---: |
| [<img src="cad/isometric.png" width="270" alt="전후륜과 리어윙을 조립한 초기 차량 CAD">](cad/README.md) | [<img src="prototype/wing-low.jpg" width="156" alt="수평에 가깝게 눕힌 실물 윙">](prototype/wing-low.jpg) | [<img src="prototype/wing-high.jpg" width="156" alt="수직에 가깝게 세운 실물 윙">](prototype/wing-high.jpg) | [<img src="assets/wing-driving.gif" width="116" alt="주행 중 실물 리어윙이 전환되는 모습">](prototype/wing-driving.mp4) |

## 조립체에서 해석 모델로

초기 CAD의 윙 판은 **380 × 138 × 3.2 mm**입니다. 두 변으로 계산한 기준 면적 0.05244 m²와 종횡비 2.75가 공력식에 쓰인 값과 일치합니다.

지지부 양쪽에 1 mm씩 여유가 있어도 회전축에 수직인 단면에서는 두 부품이 겹쳤습니다. [A3 조립도와 간섭 단면](cad/Assembly-review.pdf) · [STEP 치수와 간섭 계산](cad/README.md)

실물은 무선 명령으로 정지 상태와 주행 중 저각·고각 전환을 확인했습니다. 아래 각도와 힘은 팀의 해석값입니다.

## 리어윙이 한 바퀴 넘게 돌던 문제

초기 모델에서 윙과 차체를 잇는 내부력이 힌지에 불필요한 회전 모멘트를 만들었습니다. 팀은 이 힘과 힌지의 강제 회전을 해제하고, 서보 토크로 윙을 움직이도록 바꿨습니다. 공기력은 실제 윙각으로 계산해 차체의 압력중심에 적용했습니다.

수정 후 **66초 해석에서 윙각은 4.56°~88.92°**로 유지됐습니다. 구간별 목표각은 고속 직선 5°, 코너 40°, 강한 제동 85°입니다. 아래는 제동 구간의 응답입니다.

<a href="results/wing_angles_0p1s.csv">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/wing-angle-response-dark.png">
    <img src="assets/wing-angle-response.png" alt="31~35초의 리어윙 각도 응답. 목표각 85°에서 실제각은 33.5초에 51.0°, 34.0초에 83.4°">
  </picture>
</a>

목표각이 85°로 유지된 두 구간에서 실제각이 **85° ± 2°** 안에 들어와 구간 끝까지 머무는 데 각각 **0.75초, 0.68초**가 걸렸습니다.

최대 토크 **2.985 N·m**는 제어식의 전개 속도 상한으로 설명됩니다. 실물 서보의 부하 여유는 측정하지 않았습니다. [66초 응답과 토크 계산](results/README.md)

## 직선에서 윙을 눕힌 효과

<a href="assets/drag_comparison.png">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/drag-straight-dark.png">
    <img src="assets/drag-straight.png" alt="고속 직선 구간 ②에서 항력 크기는 40° 고정윙 약 1.0 N, 5° 액티브윙 약 0.25 N">
  </picture>
</a>

[발표 자료 29쪽](presentation/Final_Report.pdf) 구간 ②에서 읽은 윙 항력은 40° 고정윙 약 1.0 N, 5° 액티브윙 약 0.25 N입니다. **약 75% 차이는 이 직선 구간의 윙 항력에 한정됩니다.**

코너에서는 5° 고정윙과 40° 액티브윙을 비교했습니다. [구간별 비교 조건](presentation/README.md) · [같은 차속에서 각도별 힘 계산](model/README.md)

## 설계와 검증 자료

| 단계 | 확인할 내용 |
| --- | --- |
| 설계·제작 | [차량 조립체와 부품 구성](cad/README.md) · [조종기와 실물 시험](prototype/README.md) |
| 모델링 | [힌지·서보·공력 계산식](model/README.md) · [모델 구성 코드](analysis/stage43_repair_active_wing.py) |
| 결과 검증 | [해석 데이터와 판정 기준](results/README.md) · [Python 검증과 MATLAB 그래프 재현](analysis/README.md) |
