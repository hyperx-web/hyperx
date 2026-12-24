# HyperLinks 글 작성 방법

1. `_hyperlinks/<주제>.md` 파일을 만듭니다 (파일 이름이 주소가 됩니다: `/hyperlinks/<주제>/`).
2. 맨 위에 다음 정보를 적습니다.

```yaml
---
title: "OTFS: Orthogonal Time Frequency Space Modulation"
author: Ji-Seok Lee        # _data/members.yml 의 name 과 똑같이
summary: "한두 문장 요약"
tags: [Waveform, 6G]
updated: 2026-12-24
---
```

3. 본문은 Markdown으로 씁니다. `##` 제목이 왼쪽 목차(Contents)에 자동으로 들어갑니다.
4. 수식은 `$$ ... $$` 로 씁니다.
   - 문장 안 수식: `$$x[k,l]$$`
   - 별도 줄 수식: 빈 줄, `$$`, 수식, `$$`, 빈 줄
   - 줄을 `$$수식$$글자` 로 시작하지 말고 앞에 단어를 하나 두세요.
5. 그림은 `assets/img/hyperlinks/<주제>/` 에 넣고 `![설명](/assets/img/hyperlinks/<주제>/fig1.png)` 로 넣습니다.
6. 글을 올리면 Members 페이지의 저자 줄에도 자동으로 링크가 생깁니다.
