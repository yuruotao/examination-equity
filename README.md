# Examination Equity · 考试公平观察

A bilingual Vue 3 dashboard about participation and access in China's Gaokao, graduate entrance examination and national civil service examination.

[Open the dashboard](https://yuruotao.github.io/examination-equity/) · [Aggregate dataset](data/examinations.csv) · [Source register](data/sources.json) · [Data handling](DATA-POLICY.md)

## Development

Use Node 22 and Python 3.12. Run `npm ci` and `npm run dev`. Run `npm test` and `npm run build` for a portable, offline-capable HTML file in `dist`. Hash navigation and relative assets support project Pages hosting. GitHub Issues provides public discussion and corrections. Please keep applicant information out of issues and commits.

## Refresh and publish

Set Settings → Pages → Source to GitHub Actions. A push to main deploys the validated release. On the 3rd and 17th of every month (04:17 UTC) the same workflow checks the latest approved reports, discovers the next regional release and saves validated aggregates and the Google Sheets CSV. Actions → Examination Equity → Run workflow also supports a manual crawl. Check the workflow log for warnings. Public repositories may need scheduled workflows re-enabled after inactivity.

For a local refresh use a virtual environment, install `python3 -m pip install -r requirements.txt`, then run `python3 -m unittest discover -s tests`, `python3 scripts/refresh.py`, `python3 scripts/export.py` and `npm test`. Use `--all` on the refresh command for historical links. Some archived articles are no longer served on all mirrors. Network errors and new or ambiguous values preserve the last validated snapshot. A complete failure stops the release.

The national and education crawler reads official aggregate HTML only. The separate Gaokao importer is documented below. Education tables must have 31 regions and match the published national total for every field. For new national announcements, review the publication and add its HTTPS URL and cycle to the matching section in data/sources.json. Add any new host only after checking its reuse policy. The next refresh parses it. Keep national candidate cycles consecutive. Source changes require manual comparison with the official release.

## Sources and interpretation

Registration counts are used for college and graduate exams. The civil series uses people who actually sat the central written examination, including cycles named for the next year. The planned recent-graduate share and competition ratios use rounded releases. Regional totals refer to institutions in each region, with multiple routes to admission. The college ratio uses regular undergraduate entrants and regular high school graduates. The graduate ratio uses master's entrants and regular undergraduate graduates and completers. Rankings use absolute deviations from the national ratio, or female share differences in enrollment between adjacent stages. See Methodology on the site. None of these measures identifies discrimination.

The historical case study is an independent aggregate of selected program samples from 2021–23. The optional local script `scripts/legacy.py` requires openpyxl and an authorized external workbook directory. It prints only thresholded statistics. It is never run by CI. Do not copy the old repository, its history or its files into this project.

## Gaokao by region · 高考一分一档

[Open the regional explorer](https://yuruotao.github.io/examination-equity/#/college) or [inspect the score archive](data/scores.json). In **Get data**, the score CSV includes all years. The profile and comparison table have their own CSV buttons. The equal-area hexagons represent 31 regional units schematically. They contain no geographic boundary data.

The archive covers 2024–2026, with 30 regions and 54 ordinary subject-track tables per year. Each band is stored as `[lower endpoint, upper endpoint, cumulative count]`. Subtract the preceding cumulative count to recover the number in that band. The interval starts one above the preceding cumulative count and ends at the current count. Empty bands have no rank. Some distributions are truncated or skip scores, and the total covers only the listed bands. Missing thresholds stay blank. Grouped tails have one interval, and only their lower endpoint gives an exact cumulative threshold.

The score map orders regions by the number reaching the threshold on the same track and score scale. A paper filter can narrow the comparison. Numbers depend on cohort size, grade conversion, electives, bonus rules and reporting scope. A count ranking cannot establish educational advantage. Capacity and gender use the separate ministry series for the year shown. Their year and selection follow the existing equity ranking.

* The [2024](https://gaokao.eol.cn/e_html/gk/gkst/2024st.shtml), [2025](https://gaokao.eol.cn/e_html/gk/gkst/2025st.shtml) and [2026](https://kaosj.com/topics/2026-gaokao/) paper labels refer to the main Chinese, mathematics and English papers. See the [2024 mixed combination](https://kaosj.com/topics/2024-gaokao/). Selected-subject exams can differ locally. Shanghai uses 660 points and Hainan reports converted scores up to 900.
* Most historical aggregates come from [Gaokao Compass](https://huggingface.co/datasets/choucsan/Gaokao-Compass-11M) at the pinned revision in `scripts/scores.py`. [MIT notice, © 2025 choucisan](data/GaokaoCompass-LICENSE.txt). The importer handles separate vocational scales, exact duplicates, cumulative restarts and a reviewed track order for CSVs with missing labels.
* [高三网](https://www.gaosan5.com/rank/) provides 2026 and supplemental historical counts, including 2024 Hebei where the archive contained inconsistent score labels. Xinjiang uses secondary data, including [this 2026 table](https://aisou.yydl.com/tools/yifenyiduan/xinjiang.html). Xizang remains visible without a verified score series. Every series records its specific source URL. Use the original provincial releases for admissions decisions.
* Checks include [Beijing 2025](https://www.bjeea.cn/uploads/soft/250625/172-2506250Q456.pdf), [Jiangsu 2026](https://www.dxsbb.com/news/149142.html), [Guangdong 2026](https://gaokao.eol.cn/guang_dong/dongtai/202606/t20260625_2749371.shtml) and [Qinghai 2026](https://aisou.yydl.com/tools/yifenyiduan/qinghai.html). Automated checks cover arithmetic, band order and data extraction. Independent verification is by sample.

On the existing schedule, `python scripts/scores.py --refresh` rechecks a rotating quarter of the latest cycle. The only automatic additions allowed are consistent lower bands following an unchanged sequence. Unexpected changes generate warnings and keep existing values. For a full rebuild run `python scripts/scores.py` with optional `--cache PATH` in a private directory, then regenerate the feed and run both test suites. The dataset download is pinned. HTML requests use robots checks and rate limits. Before adding a new exam year, review source permissions, track order, paper combinations and scale, then update the importer and tests.

## Google Drive

Google Sheets can mirror the aggregate release with this formula in A1 of an empty private spreadsheet. Allow external data access for this specific import if prompted. Refresh timing depends on Google Sheets. The file should remain private unless independently approved for sharing.

    =IMPORTDATA("https://raw.githubusercontent.com/yuruotao/examination-equity/main/data/examinations.csv")

The GitHub Actions job stores no Google credentials. The CSV contains national totals, regional data, the graduate case study and a Gaokao index with coverage, counts at 600, sources and direct table links. Full score bands are downloaded through the dashboard. The website bundles a reviewed copy for readers who cannot access Google. See [Google's IMPORTDATA documentation](https://support.google.com/docs/answer/3093335).

## Optional standalone visit counter

By default, the page counts visits in the current browser, once per tab session, and labels them accordingly. To count site visits, create a separate Cloudflare Worker using `counter/worker.js`. Create an empty D1 database, run `counter/schema.sql` in its console and bind it to the Worker as DB. Deploy the Worker and set repository Actions variable VITE_COUNTER_URL to its HTTPS endpoint. Run the deployment workflow. A POST increments one total, while GET only reads it. The worker ignores known bots and opt-out signals and rejects other origins. Hosting services can still process request metadata. Configure rate limiting before public use, as origin headers can be forged. Counts represent sessions, never verified unique people.

## 中文

网站提供中英文、明暗主题、全国趋势、地区对比、年度排名与 CSV 下载。教育数据按办学所在地统计，不能推算本地考生录取概率。国考按招录年度展示。原考研研究仅保留达到样本量要求的汇总统计，复试资料不全时不计算配对相关性。欢迎在 Issues 提交公开数据来源及勘误，请勿提交个人信息或考生名单。

高考地图按年度、科类、满分与可选卷型筛选。2024 至 2026 年每年收录 30 个地区的普通类分档表。西藏暂缺可核实的成绩表，新疆为二手数据。累计人数只覆盖表内分档，合并档不拆分，缺失值不视为零。各地考生规模、赋分规则与政策加分不同，不能将高分人数排序解读为公平性或试卷难度排名。
