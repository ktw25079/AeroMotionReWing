# RC카 액티브 리어윙 설계와 동역학 해석

**강태욱** · 충남대학교 AeroMotionReWing · 2026 RecurDyn Simulation 경진대회 출품작

직선에서는 공기저항을 줄이고 코너에서는 뒷바퀴를 지면 쪽으로 누르는 힘을 키우기 위해, 주행 상태에 따라 각도가 바뀌는 리어윙을 제작했습니다.

**담당 업무** · 차량 CAD 모델링 · 실물 RC카 제작 · RecurDyn 조인트 및 구속조건 설정

[포트폴리오 PDF(2쪽)](presentation/Portfolio.pdf) · [실물 주행 영상](prototype/wing-driving.mp4) · [차량 STEP](cad/Stage15_assembly.step) · [경진대회 발표 자료](presentation/README.md)

| 차량 CAD | 실물 저각 | 실물 고각 | 주행 시험 |
| :---: | :---: | :---: | :---: |
| [<img src="cad/isometric.png" width="270" alt="전후륜과 리어윙을 조립한 초기 차량 CAD">](cad/README.md) | [<img src="prototype/wing-low.jpg" width="156" alt="수평에 가깝게 눕힌 실물 윙">](prototype/wing-low.jpg) | [<img src="prototype/wing-high.jpg" width="156" alt="수직에 가깝게 세운 실물 윙">](prototype/wing-high.jpg) | [<img src="assets/wing-driving.gif" width="116" alt="주행 중 실물 리어윙이 전환되는 모습">](prototype/wing-driving.mp4) |

실물에서는 정지 상태와 주행 중에 윙이 두 위치 사이를 오가는 모습을 확인했습니다. 아래 윙각·토크·항력 수치는 **팀의 RecurDyn 해석 결과**입니다.

## 리어윙이 한 바퀴 넘게 돌던 문제

초기 모델에서 윙과 차체를 잇는 내부력이 힌지에 불필요한 회전 모멘트를 만들었습니다. 팀은 이 힘과 힌지의 강제 회전을 해제하고, 서보 토크로 윙을 움직이도록 바꿨습니다. 공기력은 실제 윙각으로 계산해 차체의 압력중심에 적용했습니다.

수정 후 **66초 주행 해석**에서 윙은 **4.56°~88.92°** 사이를 움직였습니다. 서보 토크의 최대 크기는 **2.985 N·m**로 설정 한계인 3 N·m 이내였습니다.

<a href="results/wing_angles_0p1s.csv">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/wing-angle-response-dark.png">
    <img src="assets/wing-angle-response.png" alt="31~35초의 리어윙 각도 응답. 목표각 85°에서 실제각은 33.5초에 51.0°, 34.0초에 83.4°">
  </picture>
</a>

33.5초에서 34.0초 사이에 실제각이 51.0°에서 83.4°로 올라가며 목표각 85°와의 차이가 **34.0°에서 1.6°로** 줄었습니다. [66초 전체 응답과 토크](results/README.md)

## 고속 직선에서의 항력 비교

<a href="assets/drag_comparison.png">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/drag-straight-dark.png">
    <img src="assets/drag-straight.png" alt="고속 직선 구간 ②에서 항력 크기는 40° 고정윙 약 1.0 N, 5° 액티브윙 약 0.25 N">
  </picture>
</a>

[발표 PDF](presentation/Final_Report.pdf) 29쪽의 고속 직선 구간 ②에서 5° 액티브윙의 항력 크기는 40° 고정윙보다 **약 75% 작았습니다**. 두 값은 그래프에서 읽은 근삿값입니다.

## 설계와 검증 자료

| 단계 | 확인할 내용 |
| --- | --- |
| 설계·제작 | [차량 조립체와 부품 구성](cad/README.md) · [조종기와 실물 시험](prototype/README.md) |
| 모델링 | [힌지·서보·공력 계산식](model/README.md) · [모델 구성 코드](analysis/stage43_repair_active_wing.py) |
| 결과 검증 | [해석 데이터와 판정 기준](results/README.md) · [Python 검증과 MATLAB 그래프 재현](analysis/README.md) |
