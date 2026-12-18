# 리어윙 힌지와 공력 모델

[최종 솔버 입력](TypeB_TEST.rmd)에는 지면을 제외한 강체 64개와 조인트 62개가 있습니다. 차체와 윙 사이에는 회전 조인트를 두고, 윙각은 서보 토크와 회전 스프링·댐퍼에 따라 변하도록 설정했습니다.

## 회전 구속과 하중

| 요소 | 설정 | 솔버 입력에서 찾을 이름 |
| --- | --- | --- |
| 회전 힌지 | 강제 회전 해제, 초기 상대각 10° | `TRX25_JOINT_REAR_WING_HINGE` |
| 서보 | 구동 토크를 ±3 N·m로 제한 | `TRX25_FORCE_REAR_WING_SPEED_SERVO` |
| 회전 스프링·댐퍼 | 강성 100 N·mm/rad, 감쇠 1,800 N·mm·s/rad | `TRX25_FORCE_REAR_WING_STATIC_REGULARIZER` |
| 등가 공력 | 차체 압력중심에 항력과 다운포스 적용 | `TRX25_FORCE_REAR_WING_AERO_ON_CHASSIS` |

[힌지 설정 코드](../analysis/stage43_repair_active_wing.py#L416-L471)에서 강제 회전과 기존 내부력 `Translational1`을 해제하는 과정을 볼 수 있습니다. [솔버 로그](../results/TypeB_TEST.log)에서 초기 위치 해석과 66초 주행 해석의 정상 종료를 확인했습니다.

## 윙각과 공력 계산

힌지 상대각 $q$의 단위는 rad입니다. [솔버 식](TypeB_TEST.rmd#L1320-L1351)은 장착각 5°를 더해 목표 윙각과 실제 윙각을 구합니다. 아래 식의 각도 출력 단위는 도(°)입니다.

$$
\alpha_{\mathrm{target}} = 5 + \frac{180}{\pi}q_{\mathrm{target}}, \qquad
\alpha_{\mathrm{actual}} = 5 + \frac{180}{\pi}q_{\mathrm{actual}}
$$

공력 계산에는 실제 윙각을 0°에서 90° 사이로 제한해 라디안으로 바꾼 값 $\theta$를 씁니다. [공력계수 근사식](TypeB_TEST.rmd#L1167-L1206)에서 $C_L$은 아래쪽 힘을 양수로 정의한 계수입니다.

$$
C_L = \max(0,\ 0.65\sin(2\theta)), \qquad
C_D = 0.12 + \sin^2\theta + \frac{C_L^2}{\pi \cdot e \cdot \mathrm{AR}}
$$

차량의 종방향 속도 $v$를 m/s로 환산한 뒤 [차체에 적용하는 힘](TypeB_TEST.rmd#L786-L794)을 N 단위로 계산합니다. 전진 시 항력은 음의 x축, 다운포스는 음의 z축 방향입니다.

$$
F_x = -\frac{1}{2}\rho S C_D \cdot v\lvert v\rvert, \qquad
F_z = -\frac{1}{2}\rho S C_L \cdot v^2
$$

| 공기 밀도 $\rho$ | 기준 면적 $S$ | 종횡비 $\mathrm{AR}$ | 효율계수 $e$ |
| ---: | ---: | ---: | ---: |
| 1.225 kg/m³ | 0.05244 m² | 2.75 | 0.8 |

이 모델은 차량에 작용하는 힘과 피칭모멘트를 비교하기 위한 근사 모델입니다. 실제 힌지에 걸리는 공력 모멘트나 구조 강도는 검증 범위에 포함되지 않습니다.

## 같은 차속에서 윙각만 바꾸면

[윙 판 치수](../cad/README.md)에서 구한 기준 면적과 종횡비를 위 식에 대입했습니다. 66초 해석의 최고 종방향 속도 **26.805 km/h**를 모든 행에 똑같이 적용한 계산입니다. 각 행은 해당 각도를 유지한다고 가정합니다.

| 윙각 | 항력 크기 (N) | 다운포스 (N) | 제어 목적 |
| ---: | ---: | ---: | --- |
| 5° | 0.2305 | 0.2010 | 고속 직선에서 항력 감소 |
| 40° | 1.0550 | 1.1399 | 코너에서 다운포스 증가 |
| 85° | 1.9842 | 0.2010 | 강한 제동에서 항력 증가 |

이 근사식에서는 45°에서 다운포스 계수가 가장 큽니다. 40°에서 85°로 더 세우면 다운포스는 줄고 항력은 커집니다. 그래서 코너와 제동에 다른 목표각을 씁니다. [목표각을 혼합하는 솔버 식](TypeB_TEST.rmd#L1283-L1314)

같은 차속을 고정한 계산에서 40° 대비 5°의 항력 감소율은 **78.15%**입니다. [발표 그래프의 약 75%](../presentation/README.md)는 주행 중 두 곡선에서 반올림해 읽은 값입니다. [계산 코드](../analysis/check_wing_design.py)

## 입력 파일과 실행 조건

[타이어](Tire_Files/TRX39_RC48_ASSUMED_V1.tir)와 [주행 경로](path.mat)를 함께 보관했습니다. 다시 해석하려면 RecurDyn 2023 호환 라이선스와 원래 차량 예제의 `RD_Driver.dll`, `Road_Files/default_flat.rdf`가 필요합니다. Modeler 원본은 공개본에 포함하지 않았습니다.

[66초 결과와 원본 Plot](../results/README.md) · [공력 검증과 그래프 생성](../analysis/README.md)
