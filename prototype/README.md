# 실물 RC카의 리어윙 전환 시험

무선 명령을 보냈을 때 정지 상태와 주행 중에 서보가 윙을 움직이는지 확인했습니다. 두 조건에서 모두 저각과 고각 사이의 전환을 관찰했습니다.

| 저각 | 고각 | 주행 중 전환 |
| :---: | :---: | :---: |
| [<img src="wing-low.jpg" width="239" alt="차체 뒤쪽으로 눕힌 윙">](wing-low.jpg) | [<img src="wing-high.jpg" width="239" alt="위로 세운 윙">](wing-high.jpg) | [<img src="../assets/wing-driving.gif" width="178" alt="실물 주행 중 움직이는 윙">](wing-driving.mp4) |

[정지 상태 영상](wing-bench.mp4) · [주행 중 영상](wing-driving.mp4) · [발표 PDF 13~15쪽](../presentation/Final_Report.pdf)

## 무선 명령과 서보 구동

마이크로프로세서실험에서 제작한 조종기입니다. 기판을 3단으로 쌓고 상단에 조이스틱 두 개와 버튼, OLED를 배치했습니다.

<img src="controller.jpg" width="440" alt="조이스틱과 버튼, OLED를 배치한 3단 조종기">

조종기는 입력을 9바이트 패킷에 담아 433 MHz LoRa로 보냅니다. 차량의 STM32는 CAN으로 VESC에 구동 명령을 전달하고, 별도 PWM 출력으로 윙 서보를 제어합니다.

## 감속에 따른 자동 전환 조건

발표 자료의 제어 로직은 VESC 속도에서 종방향 가속도를 계산합니다. 두 임계값 사이에서는 이전 상태를 유지해 전환이 반복되는 것을 줄이도록 설계했습니다.

| 입력 조건 | 윙 명령 |
| --- | --- |
| 종방향 가속도 ≤ −1.5 m/s² | 고각 전환 |
| −1.5 m/s² < 종방향 가속도 < −0.5 m/s² | 이전 상태 유지 |
| 종방향 가속도 ≥ −0.5 m/s² | 저각 전환 |
| 속도 데이터가 오래된 경우 | 가속도 조건과 관계없이 저각 복귀 |

실물 영상에서 확인한 범위는 구동 동작입니다. 전환 임계값과 실제 윙각을 계측해 보정하지는 않았습니다. [윙각·토크·공기력 해석 결과](../results/README.md)

<details>
<summary>조종기 펌웨어의 송수신 시간 설정</summary>

명령을 45 ms마다 송신하며, 송신 직후 차량의 상태 응답을 24 ms 동안 수신합니다.

```c
#define CONTROLLER_LORA_CMD_PERIOD_MS 45U
#define CONTROLLER_LORA_POST_TX_RX_WINDOW_MS 24U
```

</details>
