# 모델 구성과 결과 재현

[최종 모델](../model/README.md)은 강제 회전을 해제한 힌지에 토크를 가하고, 실제 윙각에 따른 공기력을 차체에 적용합니다. 아래 두 작업은 저장소 루트에서 보관된 결과만으로 실행할 수 있습니다.

## 공력 검증 · Python 3

```powershell
$audit = "results/stage43_r2_solver_applied_aero_validation.json"
python analysis/stage43_accept_solver_aero.py $audit acceptance.local.json
```

[판정 코드](stage43_accept_solver_aero.py)는 솔버와 공력식의 오차, 힌지 상대각, 토크 한계 등을 검사합니다. [보관된 판정](../results/stage43_r2_solver_aero_acceptance.json)의 `checks` 8개와 `passed`는 모두 `true`입니다. `source_audit` 경로는 실행 환경마다 달라집니다. [초기 기준과 최종 기준의 차이](../results/README.md)

## 그래프 재현 · MATLAB

```matlab
addpath('analysis')
plot_wing_results('figures')
```

[그래프 생성 함수](plot_wing_results.m)는 `figures`에 밝은 테마와 어두운 테마용 PNG를 각각 3개씩 저장합니다. MATLAB R2026b에서 Noto Sans KR과 Segoe UI로 출력했습니다.

| 그래프 | 입력과 처리 방법 |
| --- | --- |
| 리어윙 각도 응답 | [0.1초 CSV](../results/wing_angles_0p1s.csv)에서 31~35초 구간의 41개 표본을 직선으로 연결 |
| 66초 윙각과 토크 | [0.01초 CSV](../results/wing_response_0p01s.csv)에서 6,601개 시점의 목표각·실제각과 솔버 적용 토크 표시 |
| 고속 직선 항력 | [발표 PDF](../presentation/Final_Report.pdf) 29쪽 구간 ②에서 읽은 항력 크기 약 1.0 N과 0.25 N을 비교 |

## RecurDyn 모델 구성 코드

모델을 새로 생성하거나 보정하려면 RecurDyn 2023의 Python 연동과 각 단계의 Modeler 입력 파일이 필요합니다. 공개본에는 당시의 구성 코드와 최종 솔버 입력을 담았습니다.

| 코드 | 역할 |
| --- | --- |
| [윙 구동 구성](stage43_repair_active_wing.py) | 힌지 강제 회전·내부력 해제, 서보 토크 제한과 차체 등가 공력 설정 |
| [제동 연동](stage43_calibrate_closed_loop_brake.py) | 폐루프 브레이크 신호를 윙 상태 판정에 연결 |
| [출력 채널 탐색](stage43_list_channels.py) · [결과 검사](stage43_validate_active_result.py) | Plot에서 윙각·토크·해석 종료 조건 확인 |
| [파일 목록 생성](stage43_make_manifest.py) | 결과 패키지의 경로·크기·해시 기록 |
