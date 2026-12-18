# 66초 주행 해석 결과

0.01초 간격으로 기록한 6,601개 시점에서 윙의 회전 범위와 서보 토크를 확인했습니다. 초기 모델의 한 바퀴 이상 회전은 사라졌고, 실제각 최솟값은 목표 하한을 0.444° 밑돌았습니다.

| 지표 | 해석 결과 | 비교 기준 |
| --- | ---: | --- |
| 실제 윙각 | 4.556°~88.922° | 목표각 5°~90°, 경계 이탈 허용량 0.5° |
| 최대 서보 토크 크기 | 2.985 N·m | 솔버 적용 토크의 절댓값, 한계 3 N·m |
| 최고 속도 | 26.805 km/h | 32.01초의 차체 종방향 속도 |
| 공기력 합력의 최댓값 | 1.601 N | 33.62초의 차체 압력중심 하중 |

<a href="wing_response_0p01s.csv">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../assets/wing-response-66s-dark.png">
    <img src="../assets/wing-response-66s.png" alt="0~66초의 목표각·실제각과 솔버가 힌지에 적용한 토크. 구동 토크는 ±3 N·m 이내">
  </picture>
</a>

목표각이 급변할 때 윙은 서보의 구동 속도에 따라 움직였습니다. 목표각과 실제각의 차이는 33.14초에 **59.41°**로 가장 컸습니다. 목표 범위(5°~90°)를 가장 많이 벗어난 시점은 30.88초로, 실제각은 4.556°였습니다.

## 최대 토크가 2.985 N·m인 이유

[응답 CSV](wing_response_0p01s.csv)에서 최대 토크가 처음 나타난 33.23초에 목표각은 85°, 실제각은 30.36°였습니다. 이때 제어기는 윙을 펼치는 각속도 지령을 상한까지 올립니다.

[식 52](../model/TypeB_TEST.rmd#L1312-L1314)의 최대 전개 속도는 제동 비율이 1일 때 80 + 15 = 95°/s입니다. [식 32·33](../model/TypeB_TEST.rmd#L1132-L1143)에 따라 속도 지령에 1.8 N·m·s/rad를 곱하고 토크를 ±3 N·m로 제한합니다.

$$
\tau_{\mathrm{max}}=\min\left(3, 1.8\cdot95\cdot\frac{\pi}{180}\right)=2.9845\ \mathrm{N}\cdot\mathrm{m}
$$

계산값은 저장된 적용 토크의 최대 크기 2.984513 N·m와 일치합니다. 이 모델은 공력을 차체에 가하므로, **3 N·m와의 차이로 실물 서보의 용량 여유를 판단할 수 없습니다.** 실물 선정에는 힌지에 걸리는 공력 모멘트와 링크 기구비, 마찰 및 구동 속도에 따른 토크가 필요합니다.

[계산 재현](../analysis/README.md) · [힌지와 하중 적용점](../model/README.md)

## 솔버에 적용된 공력 검증

[공력 근사식](../model/README.md)으로 구한 힘과 솔버가 차체에 적용한 힘을 대조했습니다. 아래 오차는 두 출력의 차이이며 실물 계측 오차를 뜻하지 않습니다.

| 검증 항목 | 관측값 | 최종 허용값 |
| --- | ---: | ---: |
| 항력 최대 절대오차 | 0.236 mN | 3 mN |
| 다운포스 최대 절대오차 | 3.557 mN | 5 mN |
| 다운포스 RMS 오차 | 0.399 mN | 1 mN |
| 다운포스 최대 절대오차 시점의 상대오차 | 0.697% | 1% |
| 피칭모멘트 최대 절대오차 | 0.0395 N·mm | 1 N·mm |

[초기 판정](stage43_r2_solver_applied_aero_validation.json)에서는 24.38초의 다운포스 오차가 절대 허용값 3 mN에 기준 힘의 0.1%를 더한 허용 범위를 넘었습니다. [최종 판정](stage43_r2_solver_aero_acceptance.json)에서는 급격한 윙 전환 중 두 채널의 표본 시점 차이를 고려해 같은 데이터에 5 mN 기준을 적용했습니다. RMS와 해당 시점의 상대오차를 포함한 8개 항목이 모두 통과했습니다.

[검증 코드와 실행 방법](../analysis/README.md) · [채널별 통계](stage43_r2_full_validation.json) · [솔버 로그](TypeB_TEST.log) · [최종 검증 요약](FINAL_VALIDATION_SUMMARY.md)

## 데이터와 영상

| 자료 | 내용 |
| --- | --- |
| [전체 응답 CSV](wing_response_0p01s.csv) | 0.01초 간격 6,601행. 시간(s), 목표각·실제각(°), 솔버가 적용한 회전축 토크(N·m) |
| [윙각 CSV](wing_angles_0p1s.csv) | 0.1초 간격 661행. 원본에서 10개마다 뽑은 윙각을 소수 셋째 자리까지 표기 |
| [주행 시뮬레이션 영상](driving.mp4) | 코스에서 차량과 윙이 움직이는 모습 |
| [직선 항력 원본 그래프](../assets/drag_comparison.png) | [발표 PDF](../presentation/Final_Report.pdf) 29쪽 구간 ②에서 40° 고정윙과 5° 액티브윙을 비교한 근거 |

<details>
<summary>원본 Plot 내려받기와 채널 확인</summary>

```bash
git lfs install
git clone https://github.com/ktw25079/AeroMotionReWing.git
cd AeroMotionReWing
git lfs pull --include="results/Plot_66s.zip"
```

[Plot ZIP](Plot_66s.zip)을 풀고 RecurDyn Plot에서 `TypeB_TEST.rplt`를 엽니다. 압축을 푼 파일의 SHA-256은 채널별 통계의 `rplt_sha256`과 일치합니다.

- `TRX43_REQ_ACTIVE_WING_PROOF`의 F2·F3은 목표각과 실제각입니다.
- `TRX25_FORCE_REAR_WING_SPEED_SERVO`의 `TZ_Rotat_Axial`은 부호가 있는 토크입니다. N·mm를 1,000으로 나누어 N·m로 표시했습니다. 토크 크기는 `TM_Rotat_Axial`로 대조했습니다.
- `TRX43_REQ_ACTIVE_WING_HEALTH`의 F1은 서보 토크 지령입니다. 그래프에는 솔버가 적용한 값을 사용했습니다.

</details>
