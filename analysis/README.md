# 모델 구성과 결과 재현

[최종 모델](../model/README.md)은 강제 회전을 해제한 힌지에 토크를 가하고, 실제 윙각에 따른 공기력을 차체에 적용합니다. 아래 계산과 그래프 생성은 저장소 루트에서 보관된 결과만으로 실행할 수 있습니다.

## STEP 치수와 하중 대조 · Python 3.10 이상

~~~bash
python analysis/check_wing_design.py
python analysis/check_mount.py
python analysis/check_response.py
~~~

[대조 코드](check_wing_design.py)는 표준 라이브러리만 사용합니다. 솔버 입력의 공력·제어식 9개를 확인하고, STEP의 윙 판 모서리와 세 부품의 Y축 범위를 읽어 지지부 간격을 계산합니다. 판 두께를 바꾼 경우의 질량과 굽힘 강성 변화율, [같은 차속의 각도별 하중과 모멘트 암 10 mm당 토크](../model/README.md)를 계산하고, [토크 상한](../results/README.md)을 6,601개 저장값과 대조합니다. STEP 처리는 이 조립체의 부품명과 좌표 배치에 맞췄습니다.

[조립체 검사](check_mount.py)는 부품표의 수량·체적을 그룹별로 대조하고, 바퀴 중심 간 거리와 [지지부 원통 두 개의 교차 체적](../cad/README.md)을 구합니다. [응답 검사](check_response.py)는 85° 명령 구간의 추종 시간과 다운포스의 초기 허용값 초과량을 계산합니다.

[치수도](../cad/README.md)를 다시 그리려면 Matplotlib과 한글 글꼴(Pretendard, 맑은 고딕, Noto Sans CJK KR 또는 Apple SD Gothic Neo)을 설치한 뒤 `python analysis/plot_wing_dimensions.py`를 실행합니다.

## 힌지 변경안 검사

[초기 STEP](../cad/Stage15_assembly.step)에서 연결 암을 읽고, [변경안 STEP](../cad/hinge-trial.step)의 세 솔리드를 다시 불러와 체적과 형상 유효성을 확인합니다. 연결 암을 기준 자세에서 −40°부터 +40°까지 1°씩 바꿔 핀과 지지대까지의 최소 거리를 계산합니다. Python 3.12 환경에서 실행했습니다.

~~~bash
python -m pip install cadquery-ocp-novtk==8.0.1.1.0
python analysis/hinge_trial.py
~~~

[변경안 생성 코드](hinge_trial.py)에 `--write`를 붙이면 변경안 STEP만 다시 만듭니다. [두 단면](plot_hinge.py)은 `python analysis/plot_hinge.py`로 그립니다. [설계 근거와 검토 범위](../cad/README.md#힌지-설계-변경안)

## 목표각과 토크 채널 대조

[목표각 검사](check_target.py)는 [입력·출력 301행](../results/target_trace.csv)과 기존 윙각 CSV, 솔버 식을 대조합니다. 첫 명령은 Python 3.10 이상에서 표준 라이브러리만 사용합니다.

~~~bash
python analysis/check_target.py
python analysis/check_jump_loads.py
python analysis/plot_target.py
~~~

[급변 전후 비교](check_jump_loads.py)는 [적용력 301행](../results/jump_loads.csv)을 윙각과 같은 시각에 맞춰 공력식과 대조합니다. 이웃한 두 시점의 변화량을 20° 초과 여부에 따라 나눠 중앙값과 최댓값을 구합니다.

[확대 그래프](plot_target.py)는 Matplotlib과 한글 글꼴이 필요합니다. 29.40~29.60초의 목표각과 재계산값, 지령과 적용 토크를 두 테마로 저장합니다.

<details>
<summary>원본 Plot의 제어 입력과 차체 적용력 검증 및 추출</summary>

~~~bash
git lfs pull --include="results/Plot_66s.zip"
python analysis/check_target.py --plot
python analysis/check_jump_loads.py --plot
~~~

[Plot 읽기](read_plot.py)는 보관된 2023 형식의 단위와 채널명을 확인합니다. 6,601행 중 29~32초의 원본 301행과 CSV를 대조합니다. CSV를 다시 만들려면 `--plot` 대신 `--write`를 사용합니다. 시간은 초, 힌지각은 rad, 윙각은 도, 토크는 N·mm에서 N·m로 환산한 값입니다.

</details>

## 공력 검증 · Python 3

```powershell
$audit = "results/stage43_r2_solver_applied_aero_validation.json"
python analysis/stage43_accept_solver_aero.py $audit acceptance.local.json
```

[판정 코드](stage43_accept_solver_aero.py)는 솔버와 공력식의 오차, 힌지 상대각, 토크 한계 등을 검사합니다. [보관된 판정](../results/stage43_r2_solver_aero_acceptance.json)의 `checks` 8개와 `passed`는 모두 `true`입니다. `source_audit` 경로는 실행 환경마다 달라집니다. `rationale`에는 최대 오차와 허용값이 기준 힘에서 차지하는 비율을 각각 표시하도록 원본 설명의 계산 오류를 고쳤습니다. [초기 기준과 최종 기준의 차이](../results/README.md)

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
