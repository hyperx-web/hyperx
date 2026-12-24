# HyperX Lab website — working rules

Jekyll site published with GitHub Pages at the school domain https://hyperx.ssu.ac.kr
(repo `hyperx-web/hyperx`, branch `main`; `CNAME` file = hyperx.ssu.ac.kr, `baseurl: ""`; the old hyperx-web.github.io/hyperx/ redirects).
Always answer the user in Korean.

## Workflow
- Content lives in `_data/*.yml`; pages only render it. Edit data, not templates, for content changes.
- Local preview: no Ruby on this PC. `python -I tools/preview.py . <out>/_site` (python-liquid + pyyaml),
  then serve `<out>/_site` with `python -m http.server 8765`.
- After every change: rebuild preview, show it in the local browser, then always `git commit` (with the Co-Authored-By line) and `git push origin main` right away (user: "항상 커밋" — do not wait for approval).
  Push uses the `hyperx-web` account via remote `https://hyperx-web@github.com/hyperx-web/hyperx.git`
  (do not switch the global credential; `dhjung-debug` has no access).
- Pages build takes ~1 min. CSS/JS are cache-busted with `?v={{ site.time }}`.
- Always use `relative_url` for internal links/assets (baseurl!).
- Shell heredocs/sed can drop backslashes: write regexes as JS regex literals and verify LaTeX `\\` after edits.

## Publications (`_data/publications.yml`)
- Any paper change/addition must be reflected on all three: Publications (`publications.yml`), home News (`news.yml`, if the paper appears there) and Members achievements; check each page after the edit (user rule).
- Groups: `Submitted / In Preparation`, `Published`, `Domestic Journals`, `International Conferences`,
  `Domestic Conferences`, `US Granted Patents`, `US Filed Patents`. Newest first inside each group.
- Venue text: submitted → `submitted to <Journal>, <Mon. YYYY>`; accepted → `accepted to …`; in prep → `in preparation`.
- Author lists: 3+ authors → serial comma before the last `and` (`A, B, and C`); 2 authors → `A and B`.
  Correct spacing (`, ` after commas, no `andD.-H.`), initials like `C.-G. Kang`, `DSSS- and CSS-based`.
  `*` = corresponding author, `†` = equal contribution.
- Title case: sentence case like the existing entries.
- Optional `research: 6g|satellite|ai` pins a paper to a Research area (else keyword matching); `research: none` hides it from Related Works.
- Lab-member names to mark are listed in `_data/members.yml` → `pub_names` (global list) and per member
  `pub_names` (spelling exactly as in papers). Add new students there.
  `J. Park†` is used for Junhyung Park because another "J. Park" exists.

## Display rules
- Publications page: lab members underlined and linked to their Members row (`/members/#<name slug>`; names in the global `pub_names` without a current profile link to `#alumni`) (same colour as other authors; underline the name only,
  not commas/`*`/`†`); journal/conference name bold in accent blue (detected automatically).
- Home news: journal names wrapped in `<em>` → bold accent blue. Award names are wrapped in `<strong>`.
  Journal papers published from 2026 on carry `jci: <best JCI % across categories>` (only if ≤ 10%), plus `jci_year` (JCR year of the 업적평가 list of the publication year: 2026 papers → 2024 (default), 2025 papers → 2023 from 과년도/2025학년도 file), shown as a red "JCI <year> Top x%" badge. Older papers: JCR prints in OneDrive/10_수상지원/# 출판 저널 IF 정보 or JCR via library proxy jcr-clarivate-com-ssl.openlink.ssu.ac.kr after the user logs in (% = 100 - JCI percentile, best category). Source: OneDrive/02_SSU/01_메뉴얼/08_업적평가 "국제저명논문 등급.xlsx" (JCI(%) column, 2024 JCR; WCM 1.7 (now 0.8 with jci_year 2025 from JCR 2025), TWC 3.1, TCOM 5.6, WCL 14.8 = no badge). News types: paper | award | lab | member.
  Add a "<strong>Name</strong> joined HyperX … Welcome aboard! 🎉" news item (type member, name in bold) when someone joins.
- Members page (student achievements):
  - Submitted + Published are merged under **International Journals**; venue prefix shown as `Submitted to …` / `Accepted to …`.
  - Domestic conference papers are NOT shown.
  - Underline only that student's own name; keep `*` only on the student's own name;
    keep `†` only if the student is an equal-contribution author (then show † on all co-first authors).
  - Venue name bold but no accent colour.
  - Professor row shows profile + link, no publication list.
  - Student awards: per-member `awards: [{title, event, date}]` in members.yml, shown as an "Awards" block after the publications.

## Lectures
- Linear algebra tools (`lectures/linear-algebra/`): RREF, vector equation, solution set, determinant (auto-computes once every cell is filled, no button), eigen-calculator.html (exact rational eigenvalues/eigenvectors, surd/numeric fallback, eigenspace plot: 2×2 draggable x vs Ax, 3×3 rotatable 3-D, concept notes). Pages are standalone HTML sharing the determinant page head/logos. Every page has a "🎲 랜덤 행렬" button (keeps the current size; integer matrices with hand-friendly answers: RREF/solution-set/vector-equation from a random RREF scrambled by integer row ops, eigen = P D P⁻¹ with det P = 1).
- Satellite communications (`lectures/satellite-communications/`, linked from `_data/lectures.yml`): orbital-elements.html = Keplerian elements simulator (canvas 3-D ECI view on a dark space background (stars, atmosphere glow, glowing orbit, satellite trail + velocity arrow; Earth radius fixed on screen at 13% of the canvas, only the wheel zooms), sliders a/e/i/Ω/ω/ν ease the orbit to new values, Kepler-equation playback, presets ISS/SSO/GPS/GEO/Molniya, element cards highlight the geometry). Standalone HTML with the same head/logos as the linear-algebra tools.
- `/recruit/` (recruit.html) = undergraduate research student notice; linked from the home "Position Available" card ("모집 공고 자세히 보기"). Update the term/text there when recruiting changes.
- `/lectures/exam-timer/` = standalone exam timer (layout: null, dark site theme, projector-friendly): duration input, start/pause/reset,
  start & end clock times, 10/5-min warnings, beep + red flash at the end, exam rules list with photos,
  TA checklist ("조교 확인사항" button bottom-right of the rules panel swaps rules ↔ checklist; items hidden until clicked), "공지사항 입력" button next to it opens a notice editor; the saved notice (localStorage hyperx-exam-notice) is shown at the top in the same style as the rules (heading + divider line),
  seat map (rows × cols, board always on top, clicking a column number or any desk toggles the whole column, odd/even presets that also apply to columns added later; new rows follow their column; saved in localStorage). Linked as a small button under the lecture cards.

## Research page (`_data/research.yml`)
- Order: AI → 6G → Satellite & Space (same order on the home research cards). Heading "Related Works" (max 6, auto by keywords; no patents or domestic papers; 6G excludes satellite papers).
- Figures: white background, caption outside the figure (bold, centred), figure column 460px, click to enlarge.
- Paper figures are vector SVGs animated with `tools/animate_figure.py <figure.pdf> <out.svg>`
  (signals flow along wires, continuous pulses every 0.9 s, merges arrive together, merged colours blend,
  stacked inputs of the same kind share one colour; dashed strokes = group boxes/control arrows, not signals). New block diagrams: draw in TikZ with the RSMA palette
  (`tools/figures/fig_afdm.tex`, `fig_rsma.tex` are the sources; both show multi-antenna Tx/Rx, panels
  labelled Transmitter / Receiver), compile with pdflatex, then animate. Edit .tex with the Edit tool (shell drops `\`).
- AI figures (order: RL beamformer → BT-NWS-GPI → Solver agent; ai-concept/ai-network are hidden via `# (hidden, kept)` in research.yml):
  `tools/figures/make_rlbf_anim.py` (PD-SAC agent diagram + beam-gain maps from the TWC sim code, read-only import),
  `make_btnws_anim.py` (pipeline + embedded ai-network-anim.svg), `make_agent_anim.py`. Text in Arial, math via LaTeX
  (`tools/figures/svgtex.py`, latex + dvisvgm, baseline-aligned). `ai-rlbf-2config-anim.svg` = saved older version (unused).
- Satellite area: Walker-delta constellation canvas (no ISLs, 15° grid; Earth-fixed UE near the equator, starts at the left limb and
  rotates with the Earth; animation restarts when the UE goes behind the Earth; no rim on the globe): nearest visible satellite red + red link, 2nd–5th nearest grey dashed links) + Earth–Moon CR3BP Arenstorf orbit
  (`assets/js/threebody.json`, precomputed with scipy). Both on white.

## Style
- Fonts: Inter (English) + KoPub World Dotum (Korean, self-hosted woff2).
- Eyebrow labels: 1.05rem, letter-spacing .06em. Members achievement headings and block titles (Education, Experience, …): letter-spacing 0. No rounded border on the home stats bar.
- Gallery photos live in one folder per event `assets/img/gallery/<YYYY-MM-event>/01.jpg, 02.jpg…` (resized to ≤2000 px); albums use `images: [...]` (first = cover, lightbox arrows); full-size originals stay local and gitignored (e.g. `2026-10-ICTC/`);
  `_data/gallery.yml` image = `YYYY-MM-event/01.jpg`.
- Avoid flashy hover effects on images; don't crop photos (members 7:10, research square, gallery natural ratio).

## School domain (live since 2026-10-26)
- `hyperx.ssu.ac.kr`, DNS CNAME → `hyperx-web.github.io`; `CNAME` file in the repo; `baseurl: ""`, `url: "https://hyperx.ssu.ac.kr"`.
- Keep **Enforce HTTPS** ON in repo Settings → Pages (user decided). Do not delete the `CNAME` file.

## HyperLinks (`/hyperlinks/`, knowledge base)
- Jekyll collection `_hyperlinks/*.md` (permalink `/hyperlinks/:name/`, layout `_layouts/hyperlink.html` with author card, auto TOC from h2 only, tags, cite line). Front matter: title, author (= members.yml name), summary, tags, updated. Math via kramdown `$$...$$` + MathJax (loaded when `page.math`). Index `hyperlinks.html` (search + tag filter); nav item last (right of Gallery); Members rows list the author's articles under "HyperLinks". Writing guide for students: `tools/HYPERLINKS.md`.
- Plan: lab repo is the single source; students' personal sites copy their own articles (GitHub Action sync) with `rel=canonical` to the lab page.
- First article: OTFS by Ji-Seok Lee, based on his slides `03_미팅(개인)/2603_이지석/261224_NewWave_v3.pdf`.
- Local preview (tools/preview.py) builds collections with python-markdown; display math must be `$$` on its own lines with blank lines around.
- Equations: keep each display equation on one line if it fits the ~840px article column (split into aligned lines only when it would overflow); display math is centred.
- When two different equations would be stacked, split them into separate centred equations and define the second in prose ("여기서 X는 … 로, 다음과 같습니다.").
