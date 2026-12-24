---
title: "OTFS: Orthogonal Time Frequency Space Modulation"
author: Ji-Seok Lee
summary: "지연-도플러(DD) 영역에 심볼을 실어 고속 이동 채널에서도 거의 일정한 채널 이득과 시간·주파수 full diversity를 얻는 변조 방식. Heisenberg/Wigner 변환과 SFFT로 OTFS의 송수신 구조를 처음부터 유도합니다."
tags: [Waveform, 6G, Delay-Doppler, Doubly Dispersive Channel]
updated: 2026-12-24
---

## 1. 왜 OTFS인가

OFDM은 시불변(LTI) 채널에서는 subcarrier마다 곱 하나로 등화할 수 있지만, 위성·고속열차·V2X처럼
**Doppler가 큰 채널**에서는 subcarrier 간 직교성이 깨져 ICI가 생깁니다.
OTFS(Orthogonal Time Frequency Space)는 심볼을 시간-주파수(TF) 격자가 아니라
**지연-도플러(DD) 격자**에 배치합니다. DD 영역에서 보면 빠르게 변하는 채널이
몇 개의 반사체로 이루어진 **거의 고정되고 sparse한** 채널로 보인다는 점이 핵심입니다.

OTFS는 OFDM 송수신기의 앞뒤에 전처리/후처리 블록을 붙인 구조로 볼 수 있습니다.

| | 송신 | 수신 |
|---|---|---|
| OFDM | TF 심볼 → Heisenberg (TF → 시간) | Wigner (시간 → TF) → TF 심볼 |
| OTFS | DD 심볼 → **SFFT** (DD → TF) → Heisenberg | Wigner → **SFFT⁻¹** (TF → DD) → DD 심볼 |

## 2. 지연-도플러(DD) 채널

지연 $$\tau$$, 도플러 $$\nu$$를 겪는 경로들의 임펄스 응답을 $$h_c(\tau,\nu)$$라 하면 수신 신호는
송신 신호를 $$\tau$$만큼 지연시키고 $$\nu$$만큼 주파수 이동한 복사본들의 가중합입니다.

$$
r(t) = \iint h_c(\tau,\nu)\, e^{j2\pi\nu(t-\tau)}\, s(t-\tau)\, d\tau\, d\nu .
$$

지연을 먼저 적용하느냐, 도플러를 먼저 적용하느냐에 따라 위상항 $$e^{-j2\pi\nu\tau}$$만큼 차이 나는 두 가지 표기가 있습니다.
실제 채널은 반사체가 몇 개뿐이므로 $$h_c(\tau,\nu)$$는

$$
h_c(\tau,\nu) = \sum_{i=1}^{P} h_i\, \delta(\tau-\tau_i)\,\delta(\nu-\nu_i)
$$

처럼 **compact하고 sparse**합니다. 그래서 DD 영역에서는 채널 추정·추적과 pilot 배치가 쉬워집니다.

## 3. Heisenberg 변환과 twisted convolution

위 식의 연산 $$s(t)\mapsto r(t)$$를 $$\Pi_{h_c}(s)$$로 쓰고, 수학 문헌에서는 $$h \mapsto \Pi_h$$를
**Heisenberg 변환**이라고 부릅니다. OTFS에서는 이 연산이 두 번 연속으로 나타납니다.

1. **변조**: TF 심볼 $$X[n,m]$$이 송신 pulse $$g_{tx}(t)$$를 $$nT$$만큼 지연, $$m\Delta f$$만큼 주파수 이동시켜 $$s(t)$$를 만듭니다.
2. **채널**: $$h_c(\tau,\nu)$$가 $$s(t)$$를 $$\tau$$만큼 지연, $$\nu$$만큼 주파수 이동시켜 $$r(t)$$를 만듭니다.

푸리에 변환의 합성곱 성질이 Heisenberg 변환에서는 **twisted convolution** 성질로 확장됩니다.
두 파라미터의 연속 Heisenberg 연산은, 두 파라미터를 twisted convolution한 하나의 파라미터로 하는 단일 연산과 같습니다.

$$
\Pi_{h_2}\big(\Pi_{h_1}(s)\big) = \Pi_{h_2 \ast_\sigma h_1}(s),
\qquad
(h_2 \ast_\sigma h_1)(\tau,\nu) = \iint h_2(\tau',\nu')\, h_1(\tau-\tau',\nu-\nu')\, e^{j2\pi\nu'(\tau-\tau')}\, d\tau'\, d\nu' .
$$

증명은 (1) 첫 번째 채널 적용, (2) 두 번째 채널 적용, (3) 변수 치환과 지수 정리, (4) 적분 순서 교환의 순서로 진행됩니다.

## 4. 시간-주파수 변조

TF 격자 $$\Lambda=\{(nT, m\Delta f)\}$$를 시간 간격 $$T$$, 부반송파 간격 $$\Delta f$$로 샘플링하고,
전체 길이 $$NT$$, 대역폭 $$M\Delta f$$인 packet burst에 심볼 $$X[n,m]$$ ($$n=0,\dots,N-1$$, $$m=0,\dots,M-1$$)을 싣습니다.

$$
s(t) = \sum_{n=0}^{N-1}\sum_{m=0}^{M-1} X[n,m]\, g_{tx}(t-nT)\, e^{j2\pi m\Delta f (t-nT)} .
$$

송수신 pulse는 **bi-orthogonal** 조건 $$\langle g_{rx}(t), g_{tx}(t-nT)e^{j2\pi m\Delta f(t-nT)}\rangle=\delta[n]\delta[m]$$을 만족한다고 가정합니다.

## 5. Wigner 변환 (수신 matched filtering)

수신기는 $$g_{rx}$$와 $$r(t)$$의 cross-ambiguity 함수

$$
A_{g_{rx},r}(t,f) = \int g_{rx}^{*}(t'-t)\, r(t')\, e^{-j2\pi f(t'-t)}\, dt'
$$

를 TF 격자에서 샘플링해 $$Y[n,m]=A_{g_{rx},r}(t,f)\big|_{t=nT,\,f=m\Delta f}$$를 얻습니다.
OFDM의 DFT가 바로 이 matched filtering에 해당합니다.

채널의 지연·도플러가 유한하고, pulse가 그 범위 안에서도 bi-orthogonal이면 $$n'=n$$, $$m'=m$$인 항만 남아
입출력 관계가 **TF 칸마다 곱 하나**로 정리됩니다.

$$
Y[n,m] = H[n,m]\, X[n,m] + V[n,m],
\qquad
H[n,m] = \iint h_c(\tau,\nu)\, e^{j2\pi\nu nT}\, e^{-j2\pi (\nu+m\Delta f)\tau}\, d\tau\, d\nu .
$$

## 6. Symplectic finite Fourier transform (SFFT)

DD 격자 $$(k,l)$$ (지연 index $$k$$, 도플러 index $$l$$)와 TF 격자 $$(n,m)$$ 사이의 2-D 변환입니다.

$$
X[n,m] = \frac{1}{\sqrt{NM}}\sum_{k=0}^{N-1}\sum_{l=0}^{M-1} x[k,l]\, e^{-j2\pi\left(\frac{mk}{M}-\frac{nl}{N}\right)} \quad (\text{SFFT: DD}\to\text{TF}),
$$

$$
x[k,l] = \frac{1}{\sqrt{NM}}\sum_{n=0}^{N-1}\sum_{m=0}^{M-1} X[n,m]\, e^{j2\pi\left(\frac{mk}{M}-\frac{nl}{N}\right)} \quad (\text{SFFT}^{-1}\text{: TF}\to\text{DD}).
$$

DFT와 마찬가지로 **DD 영역의 2-D circular convolution ↔ TF 영역의 곱** 성질이 성립합니다.

## 7. OTFS 변조

1. QAM 심볼 $$x[k,l]$$을 DD 격자에 배치합니다.
2. OTFS transform (SFFT + 송신 window $$W_{tx}$$)으로 $$X[n,m]$$을 만듭니다.
3. Heisenberg 변환으로 시간 신호 $$s(t)$$를 만듭니다.

basis로 보면 $$x[k,l]$$은 2-D basis $$b_{k,l}[n,m]=e^{-j2\pi(mk/M-nl/N)}$$로 변조됩니다.
각 DD 심볼이 **TF 칸 $$NM$$개 전체에 퍼지므로** 모든 심볼이 $$NM$$개의 $$H[n,m]$$을 모두 겪고, 그 결과 diversity가 높아집니다.

**왜 SFFT kernel이 곧 채널인가?** 주파수 $$f$$의 tone $$e^{j2\pi ft}$$가 이득 $$h$$, 지연 $$\tau$$, 도플러 $$\nu$$인 경로를 통과하면

$$
h\, e^{j2\pi\nu(t-\tau)} e^{j2\pi f(t-\tau)} = \underbrace{h\, e^{-j2\pi\nu\tau}\, e^{-j2\pi f\tau}\, e^{j2\pi\nu t}}_{H(t,f)}\; e^{j2\pi ft}
$$

이 됩니다. $$e^{-j2\pi f\tau}$$는 지연이 만드는 위상, $$e^{j2\pi\nu t}$$는 도플러가 만드는 위상입니다.
TF 격자 $$(t,f)=(nT,m\Delta f)$$에서 샘플링하고 경로가 DD 격자점 $$(\tau,\nu)=(k\Delta\tau, l\Delta\nu)$$에 있으면 TF 채널
$$H[n,m]$$은 상수배를 빼면 정확히 SFFT kernel $$b_{k,l}[n,m]$$입니다.
경로가 여러 개면 TF 영역의 곱 $$H\cdot X$$는 DD 영역의 2-D circular convolution이 됩니다.

## 8. OTFS 복조

1. Wigner 변환으로 TF 심볼 $$\hat{Y}[n,m]$$을 얻습니다.
2. 수신 window $$W_{rx}$$를 곱하고 주기 $$(N,M)$$으로 주기화합니다.
3. SFFT⁻¹로 DD 영역으로 돌아갑니다.

결과적으로 송신 심볼과 복조 심볼의 관계는

$$
\hat{y}[k,l] = \frac{1}{NM}\sum_{k'=0}^{N-1}\sum_{l'=0}^{M-1} x[k',l']\, h_w\!\left(\frac{k-k'}{NT}, \frac{l-l'}{M\Delta f}\right) + v[k,l],
$$

이며, $$h_w$$는 채널 $$h_c$$와 filtering 함수 $$w$$ ($$W=W_{tx}W_{rx}$$의 SDFT)의 periodic convolution입니다.
즉 DD 영역에서 채널은 **2-D convolution**으로 작용하고, 모든 심볼이 거의 같은 이득을 봅니다.

## 9. 장점

- 모든 심볼이 거의 같은 channel gain을 겪으므로 송신기 적응(링크 적응)이 거의 필요 없습니다.
- 시간·주파수 **full diversity**: 짧은 packet과 MIMO에서 이득이 큽니다.
- DD 채널이 sparse하여 채널 추정·추적, pilot 배치에 유리합니다.
- OFDM 앞뒤에 전·후처리 블록만 추가하므로 LTE/NR 구조와 호환됩니다.
- PAPR이 개선되고 SNR 변동이 작습니다 (표준편차 약 4 dB → 0.2 dB).
- 원 논문 시뮬레이션에서 OTFS는 여러 환경에서 OFDM보다 BLER이 좋았습니다
  (1×1, 120 km/h에서 2~3 dB, 2×2에서 최대 4 dB 이득, 2×2, 500 km/h 64QAM에서는 OFDM이 동작 실패).

## 10. 단점

- 광대역 채널에서는 bi-orthogonality가 깨져 DD 영역에 2-D ISI가 생기고, 복잡한 등화가 필요합니다.
- MMSE 등화 성능은 OFDM과 같거나 더 나쁘고, 표준 DFE는 error propagation이 있어 iterative DFE나 turbo equalizer가 필요합니다.
- Overlay 구현 시 2-D SFFT 때문에 SC-FDMA 대비 $$MN\log_2 N$$의 복잡도가 추가됩니다.
- Uplink에서는 사용자마다 채널이 달라 subframe 경계에서 사용자 간 간섭이 생기므로 guard gap이 필요합니다.
- 원 학회 논문의 BLER 이득은 이상적 채널 추정과 "OTFS turbo equalizer vs. OFDM sphere decoder" 가정에서 얻은 결과라는 점에 유의해야 합니다.

## References

1. R. Hadani, S. Rakib, M. Tsatsanis, A. Monk, A. J. Goldsmith, A. F. Molisch, and R. Calderbank, "Orthogonal time frequency space modulation," in *Proc. IEEE WCNC*, 2017.
2. S. K. Mohammed, R. Hadani, A. Chockalingam, and R. Calderbank, "OTFS: A mathematical foundation for communication and radar sensing in the delay-Doppler domain," *IEEE BITS Inf. Theory Mag.*, 2022.
3. S. K. Mohammed, R. Hadani, A. Chockalingam, and R. Calderbank, "OTFS: Predictability in the delay-Doppler domain and its value to communication and radar sensing," *IEEE BITS Inf. Theory Mag.*, 2023.
4. H. Lin, J. Yuan, W. Wei, B. Farhang-Boroujeny, and Z. Li, "Orthogonal delay-Doppler division multiplexing modulation," *IEEE Trans. Wireless Commun.*, 2022.
5. T. Thaj and E. Viterbo, "Orthogonal time sequency multiplexing modulation," in *Proc. IEEE WCNC*, 2021.
