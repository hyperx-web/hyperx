---
title: "OTFS: Orthogonal Time Frequency Space Modulation"
author: Ji-Seok Lee
summary: "지연-도플러(DD) 영역에 심볼을 실어, 고속 이동 채널에서도 모든 심볼이 거의 같은 채널 이득과 시간·주파수 full diversity를 얻는 변조 방식. DD 채널 모델부터 Heisenberg/Wigner 변환, SFFT, 송수신 입출력 관계, 검출과 채널 추정까지 단계별로 유도합니다."
tags: [Waveform, 6G, Delay-Doppler, Doubly Dispersive Channel]
updated: 2026-12-24
---

## 1. 왜 OTFS가 필요한가

### 1.1 OFDM과 Doppler

OFDM은 부반송파 간격 $$\Delta f$$로 놓인 tone들이 서로 직교한다는 성질을 이용합니다.
채널이 심볼 시간 동안 변하지 않으면(LTI), 각 부반송파는 곱 하나 $$H[m]$$만 겪으므로
**1-tap equalizer**로 간단히 복원할 수 있습니다.

그런데 단말이나 송신기가 빠르게 움직이면 각 경로의 주파수가 Doppler 만큼 이동합니다.

$$
\nu_i = \frac{v\cos\theta_i}{c}\, f_c
$$

이동량이 부반송파 간격에 비해 무시할 수 없으면 이웃 부반송파의 에너지가 섞여 들어오는
**ICI(inter-carrier interference)** 가 생기고, OFDM의 1-tap 등화는 더 이상 성립하지 않습니다.

> **LEO 위성 예시.** 위성 속도 $$v\approx 7.6$$ km/s, 반송파 $$f_c=2$$ GHz이면 최대 Doppler는
> 약 $$7.6\times10^{3}/(3\times10^{8})\times 2\times10^{9}\approx 50.7$$ kHz입니다.
> 부반송파 간격 15 kHz의 3배가 넘습니다. 공통 Doppler는 보상할 수 있지만,
> 빔 안의 사용자·경로마다 남는 차이(Doppler spread)는 그대로 ICI가 됩니다.

### 1.2 OTFS의 아이디어

빠르게 변하는 채널도 **반사체의 기하 구조**는 천천히 변합니다.
각 경로는 (거리 → 지연 $$\tau_i$$, 상대 속도 → Doppler $$\nu_i$$) 쌍 하나로 표현되고,
이 쌍들은 수 ms 동안 거의 그대로입니다.
OTFS(Orthogonal Time Frequency Space)는 이 점을 이용해 심볼을 **지연-도플러(DD) 격자**에 직접 싣습니다.
그러면 채널은 DD 영역에서 몇 개의 점으로 된 **sparse하고 거의 고정된** 2-D 필터가 됩니다.

OTFS는 OFDM을 버리는 방식이 아니라 OFDM 모뎀의 앞뒤에 2-D 변환(SFFT)을 붙인 구조입니다.

![OTFS 송수신 구조](/assets/img/hyperlinks/otfs/fig1-transceiver.svg)
*그림 1. OTFS 송수신기. 주황 점선 안은 OFDM 모뎀과 같은 부분(Heisenberg/Wigner 변환)이고, 그 앞뒤에 SFFT/SFFT⁻¹이 추가됩니다.*

| | 송신 | 수신 |
|---|---|---|
| OFDM | TF 심볼 → Heisenberg (TF → 시간) | Wigner (시간 → TF) → TF 심볼 |
| OTFS | DD 심볼 → **SFFT** (DD → TF) → Heisenberg | Wigner → **SFFT⁻¹** (TF → DD) → DD 심볼 |

## 2. 네 가지 신호 영역

OTFS를 이해하려면 신호를 바라보는 네 가지 영역의 관계를 알아야 합니다.

| 영역 | 변수 | 채널 표현 | 대표 변조 |
|---|---|---|---|
| 시간 | $$t$$ | $$h(\tau,t)$$: 시변 임펄스 응답 | 단일 반송파 |
| 주파수 | $$f$$ | $$H(f)$$ (LTI일 때) | OFDM (LTI) |
| 시간-주파수 (TF) | $$(t,f)$$ | $$H(t,f)$$: 시변 전달 함수 | OFDM |
| 지연-도플러 (DD) | $$(\tau,\nu)$$ | $$h(\tau,\nu)$$: 확산 함수 | **OTFS** |

이 채널 표현들은 푸리에 변환으로 연결됩니다.
시변 임펄스 응답 $$h(\tau,t)$$를 시간 $$t$$에 대해 푸리에 변환하면 DD 확산 함수가 되고,

$$
h(\tau,\nu) = \int h(\tau,t)\, e^{-j2\pi\nu t}\, dt ,
$$

반대로 $$h(\tau,\nu)$$를 $$\tau\to f$$, $$\nu\to t$$ 방향으로 2-D 변환하면 TF 전달 함수가 됩니다.

$$
H(t,f) = \iint h(\tau,\nu)\, e^{j2\pi\nu t}\, e^{-j2\pi f\tau}\, d\tau\, d\nu .
$$

이 식의 지수 부호(한쪽은 $$+$$, 한쪽은 $$-$$)가 나중에 SFFT의 "symplectic" 구조가 됩니다.

## 3. 지연-도플러(DD) 채널

### 3.1 연속 모델

경로 $$i$$가 이득 $$h_i$$, 지연 $$\tau_i$$, Doppler $$\nu_i$$를 가지면 수신 신호는 송신 신호 $$s(t)$$를
$$\tau_i$$만큼 늦추고 $$\nu_i$$만큼 주파수 이동한 복사본의 합입니다.

$$
r(t) = \sum_{i=1}^{P} h_i\, e^{j2\pi\nu_i (t-\tau_i)}\, s(t-\tau_i) + w(t)
$$

경로들을 함수 하나로 모아 쓰면 다음과 같습니다.

$$
\begin{aligned}
r(t) &= \iint h(\tau,\nu)\, e^{j2\pi\nu(t-\tau)}\, s(t-\tau)\, d\tau\, d\nu + w(t), \\
h(\tau,\nu) &= \sum_{i=1}^{P} h_i\, \delta(\tau-\tau_i)\, \delta(\nu-\nu_i).
\end{aligned}
$$

### 3.2 두 가지 표기

지연과 Doppler 중 무엇을 먼저 적용하느냐에 따라 표기가 두 가지 있습니다.

- **지연 먼저, Doppler 나중:** $$s(t)\to s(t-\tau)\to e^{j2\pi\nu t}s(t-\tau)$$
- **Doppler 먼저, 지연 나중:** $$s(t)\to e^{j2\pi\nu t}s(t)\to e^{j2\pi\nu(t-\tau)}s(t-\tau)$$

두 결과는 상수 위상 $$e^{-j2\pi\nu\tau}$$만큼 다르며, 이 위상을 $$h(\tau,\nu)$$에 흡수하면 같은 채널입니다.
이 글에서는 위 3.1의 "Doppler 먼저" 표기를 씁니다.
이렇게 지연과 주파수 이동이 **교환되지 않는다는 점**(순서를 바꾸면 위상이 생김)이 3장의 twisted convolution으로 이어집니다.

### 3.3 왜 DD 채널은 sparse하고 안정적인가

- 지연은 경로 길이 $$d_i/c$$, Doppler는 상대 속도 $$v\cos\theta_i/c\cdot f_c$$로 정해지는 **물리량**입니다.
- 반사체 수 $$P$$는 보통 수 개에서 수십 개이므로, 넓은 DD 평면에서 0이 아닌 점은 몇 개뿐입니다 (**sparse**).
- 위치·속도는 수 ms 동안 거의 변하지 않으므로, TF 영역에서 빠르게 흔들리는 채널도 DD 영역에서는 거의 고정되어 있습니다 (**quasi-static**).

### 3.4 격자와 해상도

시간 간격 $$T$$인 슬롯 $$N$$개, 간격 $$\Delta f$$인 부반송파 $$M$$개로 frame을 만들면
(frame 길이 $$NT$$, 대역폭 $$M\Delta f$$), DD 격자의 해상도는 다음과 같습니다.

$$
\Delta\tau = \frac{1}{M\Delta f}, \qquad \Delta\nu = \frac{1}{NT}.
$$

대역폭이 넓을수록 지연을, frame이 길수록 Doppler를 잘게 구분합니다.
경로 $$i$$의 지연과 Doppler를 격자 단위로 쓰면

$$
\tau_i = k_i\,\Delta\tau, \qquad \nu_i = (l_i + \kappa_i)\,\Delta\nu ,
$$

여기서 $$k_i, l_i$$는 정수, $$\kappa_i\in(-\tfrac12,\tfrac12]$$는 **fractional Doppler**입니다.
지연은 보통 대역폭이 충분해 정수로 근사하지만, Doppler는 frame 길이가 유한해 소수부가 남는 경우가 많습니다.
이 글의 지연 index는 $$k\in\{0,\dots,M-1\}$$, Doppler index는 $$l\in\{0,\dots,N-1\}$$입니다.

![DD 채널과 TF 채널](/assets/img/hyperlinks/otfs/fig2-dd-vs-tf.svg)
*그림 2. 같은 3-경로 채널. (a) DD 영역에서는 0이 아닌 칸이 3개뿐이지만, (b) TF 영역에서는 경로들이 간섭해 칸마다 크기가 크게 출렁입니다. OFDM은 (b)를, OTFS는 (a)를 보고 통신합니다.*

## 4. Heisenberg 변환과 twisted convolution

### 4.1 Heisenberg 변환

3장의 연산 $$s(t)\mapsto r(t)$$를 연산자 $$\Pi_h$$로 씁니다.

$$
\Pi_h(s)(t) = \iint h(\tau,\nu)\, e^{j2\pi\nu(t-\tau)}\, s(t-\tau)\, d\tau\, d\nu
$$

수학 문헌에서는 함수 $$h(\tau,\nu)$$를 연산자 $$\Pi_h$$로 보내는 대응 $$h\mapsto\Pi_h$$를 **Heisenberg 변환**이라고 부릅니다.
즉 $$h$$는 "어떤 지연과 주파수 이동을 얼마나 섞을지"를 정하는 파라미터입니다.

OTFS 시스템에서는 Heisenberg 연산이 **두 번 연속** 일어납니다.

1. **변조:** TF 심볼 $$X[n,m]$$이 파라미터 역할을 하여 송신 pulse $$g_{tx}(t)$$를 $$nT$$만큼 지연, $$m\Delta f$$만큼 주파수 이동시켜 $$s(t)$$를 만듭니다.
2. **채널:** $$h(\tau,\nu)$$가 파라미터 역할을 하여 $$s(t)$$를 $$\tau$$만큼 지연, $$\nu$$만큼 주파수 이동시켜 $$r(t)$$를 만듭니다.

### 4.2 Twisted convolution 성질

푸리에 변환에서 "두 LTI 필터를 직렬로 연결하면 두 임펄스 응답을 합성곱한 필터 하나와 같다"는 성질이 있습니다.
Heisenberg 변환에서는 이것이 **twisted convolution**으로 확장됩니다.

$$
\Pi_{h_2}\big(\Pi_{h_1}(s)\big) = \Pi_{h_2 \,\natural\, h_1}(s)
$$

여기서 두 함수의 twisted convolution $$\natural$$은 다음과 같습니다.

$$
\begin{aligned}
(h_2 \,\natural\, h_1)(\tau,\nu)
= \iint\; & h_2(\tau',\nu')\, h_1(\tau-\tau',\,\nu-\nu') \\
& \times e^{j2\pi\nu'(\tau-\tau')}\, d\tau'\, d\nu' .
\end{aligned}
$$

일반 2-D 합성곱에 위상 $$e^{j2\pi\nu'(\tau-\tau')}$$이 더해진 꼴이며,
이 위상이 바로 3.2에서 본 "지연과 주파수 이동의 순서를 바꾸면 생기는 위상"입니다.

### 4.3 증명 (잡음 무시)

**① 첫 번째 채널 적용.** $$u=\Pi_{h_1}(s)$$라 두면

$$
u(t) = \iint h_1(\tau_1,\nu_1)\, e^{j2\pi\nu_1(t-\tau_1)}\, s(t-\tau_1)\, d\tau_1 d\nu_1 .
$$

**② 두 번째 채널 적용.** $$r=\Pi_{h_2}(u)$$에 ①을 대입하면, $$u(t-\tau_2)$$ 안의 시간이 $$t-\tau_2$$로 바뀌어

$$
\begin{aligned}
r(t) = \iiiint\; & h_2(\tau_2,\nu_2)\, h_1(\tau_1,\nu_1) \\
& \times e^{j2\pi\nu_2(t-\tau_2)}\, e^{j2\pi\nu_1(t-\tau_2-\tau_1)} \\
& \times s(t-\tau_2-\tau_1)\; d\tau_1 d\nu_1 d\tau_2 d\nu_2 .
\end{aligned}
$$

**③ 변수 치환과 지수 정리.** $$\tau=\tau_1+\tau_2$$, $$\nu=\nu_1+\nu_2$$로 치환하면 지수는

$$
\begin{aligned}
&\nu_2(t-\tau_2) + (\nu-\nu_2)(t-\tau) \\
&\quad= \nu(t-\tau) + \nu_2(\tau-\tau_2)
\end{aligned}
$$

로 정리됩니다. 첫 항은 하나의 Heisenberg 연산 꼴이고, 둘째 항이 추가 위상입니다.

**④ 적분 순서 교환.** $$(\tau_2,\nu_2)$$에 대한 적분을 안쪽으로 옮기면

$$
\begin{aligned}
r(t) = \iint\; & \underbrace{\left[\iint h_2(\tau_2,\nu_2)\, h_1(\tau-\tau_2,\nu-\nu_2)\, e^{j2\pi\nu_2(\tau-\tau_2)}\, d\tau_2 d\nu_2\right]}_{(h_2\,\natural\,h_1)(\tau,\nu)} \\
& \times e^{j2\pi\nu(t-\tau)}\, s(t-\tau)\; d\tau\, d\nu ,
\end{aligned}
$$

이므로 $$r=\Pi_{h_2\natural h_1}(s)$$가 됩니다. $$\blacksquare$$

**의미:** "변조(파라미터 $$X$$) → 채널(파라미터 $$h$$)"의 직렬 연결은 파라미터 $$h\natural X$$를 갖는 **하나의 Heisenberg 연산**으로 볼 수 있습니다.
수신기가 이 합성 파라미터만 잘 읽어 내면 되므로 해석이 단순해집니다.

## 5. 시간-주파수(TF) 변조

### 5.1 TF 격자와 pulse

TF 격자 $$\Lambda=\{(nT,\, m\Delta f)\}$$를 시간 간격 $$T$$, 부반송파 간격 $$\Delta f$$로 잡고,
$$NT \times M\Delta f$$ 크기의 packet burst에 심볼 $$X[n,m]$$을 싣습니다.

$$
n=0,\dots,N-1, \qquad m=0,\dots,M-1 .
$$

송신 신호는 $$X[n,m]$$을 파라미터로 하는 Heisenberg 변환입니다.

$$
s(t) = \sum_{n=0}^{N-1}\sum_{m=0}^{M-1} X[n,m]\, g_{tx}(t-nT)\, e^{j2\pi m\Delta f (t-nT)}
$$

$$g_{tx}$$를 길이 $$T$$의 사각 pulse로, $$T\Delta f=1$$로 두면 이것은 **CP 없는 OFDM 심볼 $$N$$개**와 같습니다.

### 5.2 Bi-orthogonality

송신 pulse $$g_{tx}$$와 수신 pulse $$g_{rx}$$는 격자 위에서 서로 직교(bi-orthogonal)하도록 고릅니다.

$$
\big\langle g_{rx}(t),\; g_{tx}(t-nT)\, e^{j2\pi m\Delta f(t-nT)} \big\rangle = \delta[n]\,\delta[m]
$$

이 조건이 있으면 채널이 없을 때 수신기가 $$X[n,m]$$을 서로 간섭 없이 꺼낼 수 있습니다.
실제로는 시간·주파수 양쪽에서 완벽히 국소화된 pulse가 존재하지 않으므로(불확정성 원리),
이 조건은 근사적으로만 성립합니다. 이것이 10장 단점의 원인이 됩니다.

## 6. Wigner 변환 (수신 matched filtering)

### 6.1 Cross-ambiguity 함수

수신기는 수신 pulse를 시간 $$t$$, 주파수 $$f$$만큼 옮겨 가며 $$r(t)$$와 상관을 구합니다.
이것이 cross-ambiguity 함수입니다.

$$
A_{g_{rx},r}(t,f) = \int g_{rx}^{*}(t'-t)\, r(t')\, e^{-j2\pi f(t'-t)}\, dt'
$$

이를 TF 격자에서 샘플링한 것이 **이산 Wigner 변환**입니다.

$$
Y[n,m] = A_{g_{rx},r}(t,f)\Big|_{t=nT,\; f=m\Delta f}
$$

사각 pulse를 쓰면 이 과정은 각 OFDM 심볼 구간에서 DFT를 하는 것과 같습니다.
즉 **OFDM 수신기의 DFT가 곧 matched filtering**입니다.

### 6.2 TF 입출력 관계

일반적으로 $$Y[n,m]$$에는 다른 칸 $$(n',m')$$의 심볼이 섞여 들어옵니다.

$$
Y[n,m] = \sum_{n'}\sum_{m'} H_{n,m}[n',m']\, X[n',m'] + V[n,m]
$$

채널의 지연·Doppler가 유한하고, pulse가 그 범위 안에서도 bi-orthogonal 성질을 유지하면
$$n'=n$$, $$m'=m$$인 항만 남습니다. 그러면 입출력이 **TF 칸마다 곱 하나**로 정리됩니다.

$$
Y[n,m] = H[n,m]\, X[n,m] + V[n,m]
$$

여기서 TF 채널 계수는 2장의 $$H(t,f)$$를 격자에서 샘플링한 값입니다.

$$
H[n,m] = \iint h(\tau,\nu)\, e^{j2\pi\nu nT}\, e^{-j2\pi(\nu+m\Delta f)\tau}\, d\tau\, d\nu
$$

문제는 고속 이동 채널에서 $$H[n,m]$$이 칸마다 크게 출렁인다는 점입니다(그림 2(b)).
OFDM처럼 심볼을 TF 칸 하나에 실으면, 깊은 fading에 걸린 심볼은 그대로 잃습니다.

## 7. Symplectic finite Fourier transform (SFFT)

### 7.1 정의

DD 격자 $$(k,l)$$와 TF 격자 $$(n,m)$$ 사이의 2-D 변환입니다.

**SFFT (DD → TF):**

$$
X[n,m] = \frac{1}{\sqrt{NM}} \sum_{k=0}^{M-1}\sum_{l=0}^{N-1} x[k,l]\; e^{\,j2\pi\left(\frac{nl}{N}-\frac{mk}{M}\right)}
$$

**SFFT⁻¹ (TF → DD):**

$$
x[k,l] = \frac{1}{\sqrt{NM}} \sum_{n=0}^{N-1}\sum_{m=0}^{M-1} X[n,m]\; e^{-j2\pi\left(\frac{nl}{N}-\frac{mk}{M}\right)}
$$

- Doppler 축($$l\leftrightarrow n$$)은 IDFT, 지연 축($$k\leftrightarrow m$$)은 DFT 방향입니다. 두 축의 부호가 반대라서 "symplectic"이라고 부릅니다.
- 이 부호는 2장의 $$H(t,f)$$ 식에서 $$e^{+j2\pi\nu t}$$, $$e^{-j2\pi f\tau}$$와 정확히 같습니다.
- $$1/\sqrt{NM}$$ 정규화로 SFFT는 unitary이고, 에너지가 보존됩니다.

### 7.2 Convolution 성질

DFT와 마찬가지로 다음이 성립합니다.

$$
\underbrace{H[n,m]\cdot X[n,m]}_{\text{TF: 칸별 곱}}
\;\;\Longleftrightarrow\;\;
\underbrace{\frac{1}{\sqrt{NM}}\,(h \circledast x)[k,l]}_{\text{DD: 2-D circular convolution}}
$$

여기서 $$h[k,l]$$은 $$H[n,m]$$의 SFFT⁻¹, $$\circledast$$는 지연 축 주기 $$M$$, Doppler 축 주기 $$N$$의 2-D 순환 합성곱입니다.
**TF에서 칸마다 다른 곱셈 = DD에서 고정된 2-D 필터링**이라는 점이 OTFS의 핵심입니다.

## 8. OTFS 변조

### 8.1 절차

1. QAM 심볼 $$x[k,l]$$을 $$M\times N$$ DD 격자에 배치합니다.
2. OTFS transform (SFFT + 송신 window $$W_{tx}[n,m]$$)으로 TF 심볼을 만듭니다: $$X[n,m]=W_{tx}[n,m]\cdot\text{SFFT}\{x\}[n,m]$$.
3. Heisenberg 변환(실제로는 OFDM의 IFFT + CP)으로 시간 신호 $$s(t)$$를 만듭니다.

### 8.2 Basis 관점

SFFT 식을 다시 보면, DD 심볼 $$x[k,l]$$은 2-D basis

$$
b_{k,l}[n,m] = e^{\,j2\pi\left(\frac{nl}{N}-\frac{mk}{M}\right)}
$$

의 계수입니다. $$|b_{k,l}[n,m]|=1$$이므로 **DD 심볼 하나가 TF 칸 $$NM$$개 전체에 같은 크기로 퍼집니다.**
따라서 모든 심볼이 $$NM$$개의 $$H[n,m]$$을 모두 겪고, 일부 칸이 깊은 fading에 빠져도 다른 칸에서 에너지를 모을 수 있습니다.
이것이 OTFS가 시간·주파수 **full diversity**를 얻는 이유입니다.

![DD 심볼의 TF 확산](/assets/img/hyperlinks/otfs/fig3-spreading.svg)
*그림 3. DD 격자의 심볼 하나(a)는 SFFT 후 TF 격자 전체에 퍼진 2-D 복소 정현파(b)가 됩니다. 기울기가 $$(k,l)$$을 나타냅니다.*

### 8.3 왜 SFFT kernel이 곧 채널인가

주파수 $$f$$의 tone $$s(t)=e^{j2\pi ft}$$가 이득 $$h$$, 지연 $$\tau$$, Doppler $$\nu$$인 경로 하나를 통과하면

$$
r(t) = h\, e^{j2\pi\nu(t-\tau)}\, e^{j2\pi f(t-\tau)} .
$$

입력 tone $$e^{j2\pi ft}$$로 묶으면

$$
r(t) = \underbrace{h\, e^{-j2\pi\nu\tau}\, e^{-j2\pi f\tau}\, e^{\,j2\pi\nu t}}_{H(t,f)}\; e^{j2\pi ft}
$$

이 되고, 지수를 정리하면 $$\nu(t-\tau)-f\tau = -\nu\tau - (f\tau - t\nu)$$입니다.

- $$e^{-j2\pi f\tau}$$: 지연이 만드는 위상 (주파수에 따라 회전)
- $$e^{j2\pi t\nu}$$: Doppler가 만드는 위상 (시간에 따라 회전)

TF 격자 $$(t,f)=(nT,m\Delta f)$$에서 샘플링하고, 경로가 DD 격자점 $$(\tau,\nu)=(k\Delta\tau,\,l\Delta\nu)$$에 있으면

$$
\begin{aligned}
H[n,m] &= h\, e^{-j2\pi\nu\tau}\, e^{\,j2\pi\frac{nl}{N}}\, e^{-j2\pi\frac{mk}{M}} \\
&= h\, e^{-j2\pi\nu\tau}\; b_{k,l}[n,m]
\end{aligned}
$$

입니다. 즉 **DD 격자점 $$(k,l)$$에 있는 경로의 TF 채널은 SFFT basis $$b_{k,l}$$ 그 자체**입니다.
경로가 여러 개면 $$H$$는 basis들의 선형 결합이 되고, TF 곱 $$H\cdot X$$는 DD 영역의 2-D circular convolution이 됩니다(7.2).

## 9. OTFS 복조와 DD 입출력 관계

### 9.1 절차

1. Wigner 변환(CP 제거 + FFT)으로 TF 심볼 $$\hat{Y}[n,m]$$을 얻습니다.
2. 수신 window $$W_{rx}[n,m]$$을 곱하고, 주기 $$(N,M)$$로 주기화합니다.
3. SFFT⁻¹로 DD 영역으로 돌아갑니다: $$\hat{y}[k,l]=\text{SFFT}^{-1}\{W_{rx}\hat{Y}\}[k,l]$$.

basis 관점에서는 수신 TF 심볼을 각 basis $$b_{k,l}$$에 projection하는 것과 같습니다.

### 9.2 이상적인 경우: 정수 지연·Doppler

pulse가 이상적이고 $$W_{tx}=W_{rx}=1$$, 모든 경로가 격자점 위에 있으면($$\kappa_i=0$$) DD 입출력은 매우 간단합니다.

$$
\hat{y}[k,l] = \sum_{i=1}^{P} h_i'\; x\big[(k-k_i)_M,\; (l-l_i)_N\big] + v[k,l]
$$

$$h_i' = h_i e^{-j2\pi\nu_i\tau_i}$$이고, $$(\cdot)_M$$은 modulo $$M$$입니다.
**각 경로는 DD 격자 전체를 $$(k_i,l_i)$$만큼 순환 이동시킬 뿐**이며, 이동량과 이득이 frame 전체에서 일정합니다.
그래서 모든 심볼이 같은 유효 채널을 보고, 송신기가 심볼마다 적응할 필요가 없습니다.

### 9.3 일반적인 경우: window와 fractional Doppler

window와 실제 pulse를 고려하면 송신 $$x$$와 복조 $$\hat{y}$$의 관계는

$$
\begin{aligned}
\hat{y}[k,l] = \frac{1}{NM}\sum_{k'=0}^{M-1}\sum_{l'=0}^{N-1}\; & x[k',l'] \\
& \times h_w\!\left(\frac{k-k'}{M\Delta f},\, \frac{l-l'}{NT}\right) + v[k,l]
\end{aligned}
$$

이고, $$h_w$$는 채널과 window의 periodic convolution입니다.

$$
h_w(\tau,\nu) = \iint h(\tau',\nu')\, w(\nu-\nu',\,\tau-\tau')\, e^{-j2\pi\nu\tau}\, d\tau'\, d\nu'
$$

$$w(\tau,\nu)$$는 $$W=W_{tx}W_{rx}$$의 symplectic DFT(SDFT)입니다.
경로가 격자점 사이에 있으면($$\kappa_i\neq0$$), $$w$$의 sinc 형태 때문에 그 경로의 에너지가
**Doppler 축으로 이웃 칸들에 번집니다**(Dirichlet kernel). 이 번짐이 DD 영역 간섭의 주된 원인이며,
window 설계는 이 번짐을 줄이는 역할을 합니다.

### 9.4 행렬 표현 (실제 구현)

frame 전체에 CP 하나를 두고 사각 pulse를 쓰면, 시간 영역 길이 $$MN$$의 벡터로 간단히 쓸 수 있습니다.

$$
\mathbf{r} = \sum_{i=1}^{P} h_i\, \boldsymbol{\Delta}^{\,l_i+\kappa_i}\, \boldsymbol{\Pi}^{k_i}\, \mathbf{s} + \mathbf{w}
$$

- $$\boldsymbol{\Pi}$$: $$MN\times MN$$ 순환 이동 행렬 (지연 1 sample)
- $$\boldsymbol{\Delta}=\operatorname{diag}\!\big(e^{j2\pi q/(MN)}\big)_{q=0}^{MN-1}$$: Doppler 위상 회전

DD 영역 벡터 $$\mathbf{x}=\operatorname{vec}(x[k,l])$$를 쓰면 전체 시스템은

$$
\begin{aligned}
\mathbf{y} &= \mathbf{H}_{\mathrm{DD}}\,\mathbf{x} + \mathbf{v}, \\
\mathbf{H}_{\mathrm{DD}} &= (\mathbf{F}_N\otimes\mathbf{I}_M)\,\mathbf{H}\,(\mathbf{F}_N^{H}\otimes\mathbf{I}_M)
\end{aligned}
$$

이고, $$\mathbf{H}=\sum_i h_i\boldsymbol{\Delta}^{l_i+\kappa_i}\boldsymbol{\Pi}^{k_i}$$입니다.
$$\mathbf{H}_{\mathrm{DD}}$$는 행마다 0이 아닌 원소가 몇 개뿐인 **sparse 행렬**입니다.

## 10. 검출과 채널 추정

### 10.1 검출

$$\mathbf{H}_{\mathrm{DD}}$$가 대각이 아니므로 OFDM의 1-tap 등화는 쓸 수 없습니다.

| 검출기 | 복잡도 | 특징 |
|---|---|---|
| ML | 지수적 | 최적, 작은 $$MN$$에서만 가능 |
| LMMSE | $$\mathcal{O}((MN)^3)$$ | 단순하지만 OTFS의 diversity를 충분히 못 살림 |
| Message passing (MP) | 경로 수 $$P$$에 선형 | $$\mathbf{H}_{\mathrm{DD}}$$의 sparsity를 이용, 대표적 방법 |
| Iterative DFE / turbo | 중간 | error propagation을 반복으로 줄임 |

### 10.2 DD 영역 채널 추정 (embedded pilot)

DD 채널이 sparse하고 고정되어 있으므로 pilot 설계가 간단합니다.

1. DD 격자의 한 점 $$(k_p,l_p)$$에 강한 pilot 하나를 둡니다.
2. pilot 주위에 최대 지연 $$k_{\max}$$, 최대 Doppler $$l_{\max}$$만큼 **guard 영역**(데이터 0)을 둡니다.
3. 수신 DD 격자에서 guard 영역을 보면, pilot이 각 경로만큼 이동한 자리 $$(k_p+k_i,\,l_p+l_i)$$에 $$h_i'$$가 그대로 찍혀 있습니다.
4. 임계값 이상인 점들을 경로로 판단하면 $$(h_i, k_i, l_i)$$를 한 번에 얻습니다.

OFDM처럼 TF 격자 곳곳에 pilot을 깔고 보간할 필요가 없어, 고속 이동에서도 pilot overhead가 작습니다.

## 11. 장점

- **균일한 채널 이득:** 모든 심볼이 거의 같은 channel gain을 겪으므로 송신기 적응(링크 적응)이 거의 필요 없습니다.
- **Full diversity:** 시간·주파수 diversity를 모두 얻습니다. 특히 짧은 packet과 MIMO에서 이득이 큽니다.
- **채널 추정 용이:** DD 채널이 sparse하고 고정되어 채널 추정·추적과 pilot 배치에 유리합니다.
- **OFDM 호환:** OFDM 앞뒤에 전·후처리 블록만 추가하므로 LTE/NR 구조와 호환됩니다.
- **PAPR과 SNR 변동:** PAPR이 개선되고, 심볼 간 SNR 변동이 작습니다 (표준편차 약 4 dB → 0.2 dB).
- **BLER 성능:** 원 논문 시뮬레이션에서 OTFS는 여러 환경에서 OFDM보다 좋았습니다.

| 환경 | 결과 |
|---|---|
| 1×1, 120 km/h | 2~3 dB 이득 |
| 1×1, 30 km/h, 4 PRB | 4 dB 이상 이득 |
| 2×2, 120 km/h | 최대 4 dB 이득 |
| 2×2, 500 km/h, 64QAM | OFDM은 동작 실패 |

## 12. 단점과 주의할 점

- **2-D ISI:** 광대역 채널에서는 bi-orthogonality가 깨져 DD 영역에 2-D ISI가 생기고, 복잡한 등화가 필요합니다.
- **등화 성능:** MMSE 등화 성능은 OFDM과 같거나 더 나쁘고, 표준 DFE는 error propagation이 있어 iterative DFE나 turbo equalizer가 필요합니다.
- **복잡도:** Overlay 구현 시 2-D SFFT 때문에 SC-FDMA 대비 $$MN\log_2 N$$의 연산이 추가됩니다.
- **Latency:** frame 전체($$NT$$)를 받은 뒤 SFFT⁻¹을 하므로, 심볼 단위로 처리하는 OFDM보다 지연이 깁니다.
- **Uplink:** 사용자마다 채널이 달라 subframe 경계에서 사용자 간 간섭이 생기므로 guard gap이 필요합니다.
- **결과 해석:** 원 학회 논문의 BLER 이득은 이상적 채널 추정과 "OTFS turbo equalizer vs. OFDM sphere decoder" 가정에서 얻은 결과라는 점에 유의해야 합니다.

## 13. OFDM, OTFS, AFDM 비교

| | OFDM | OTFS | AFDM |
|---|---|---|---|
| 심볼을 싣는 영역 | TF | DD | DAFT (chirp) |
| 변환 | 1-D DFT | 2-D SFFT + DFT | 1-D DAFT |
| 고속 이동 채널 diversity | 1 (경로 분리 불가) | Full | Full |
| 유효 채널 | 대각 (LTI일 때) | sparse 2-D 순환 | sparse 1-D |
| Pilot | TF 곳곳 + 보간 | DD pilot 1개 + 2-D guard | pilot 1개 + 1-D guard |
| 처리 단위 | OFDM 심볼 | frame ($$N$$ 심볼) | 블록 |

## 14. 정리

1. 고속 이동 채널은 TF 영역에서는 빠르게 흔들리지만, DD 영역에서는 몇 개의 점으로 된 sparse하고 고정된 채널입니다.
2. OTFS는 SFFT로 DD 심볼을 TF 격자 전체에 퍼뜨린 뒤, OFDM 모뎀(Heisenberg/Wigner)으로 송수신합니다.
3. 채널은 DD 영역에서 2-D circular convolution으로 작용하므로 모든 심볼이 같은 유효 채널과 full diversity를 얻습니다.
4. 그 대가로 비대각 채널을 다루는 검출기(MP 등)와 frame 단위 처리 지연이 필요합니다.

## References

1. R. Hadani, S. Rakib, M. Tsatsanis, A. Monk, A. J. Goldsmith, A. F. Molisch, and R. Calderbank, "Orthogonal time frequency space modulation," in *Proc. IEEE WCNC*, 2017.
2. P. Raviteja, K. T. Phan, Y. Hong, and E. Viterbo, "Interference cancellation and iterative detection for orthogonal time frequency space modulation," *IEEE Trans. Wireless Commun.*, vol. 17, no. 10, pp. 6501-6515, Oct. 2018.
3. P. Raviteja, K. T. Phan, and Y. Hong, "Embedded pilot-aided channel estimation for OTFS in delay-Doppler channels," *IEEE Trans. Veh. Technol.*, vol. 68, no. 5, pp. 4906-4917, May 2019.
4. S. K. Mohammed, R. Hadani, A. Chockalingam, and R. Calderbank, "OTFS: A mathematical foundation for communication and radar sensing in the delay-Doppler domain," *IEEE BITS Inf. Theory Mag.*, 2022.
5. S. K. Mohammed, R. Hadani, A. Chockalingam, and R. Calderbank, "OTFS: Predictability in the delay-Doppler domain and its value to communication and radar sensing," *IEEE BITS Inf. Theory Mag.*, 2023.
6. H. Lin, J. Yuan, W. Wei, B. Farhang-Boroujeny, and Z. Li, "Orthogonal delay-Doppler division multiplexing modulation," *IEEE Trans. Wireless Commun.*, 2022.
7. A. Bemani, N. Ksairi, and M. Kountouris, "Affine frequency division multiplexing for next generation wireless communications," *IEEE Trans. Wireless Commun.*, vol. 22, no. 11, pp. 8214-8229, Nov. 2023.
