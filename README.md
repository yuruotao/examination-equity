# Examination Equity · 考试公平观察

A bilingual Vue 3 dashboard about participation and access in China's Gaokao, graduate entrance examination and national and provincial civil service examinations.

[Open the dashboard · 打开考试公平观察](https://yuruotao.github.io/examination-equity/)

[Aggregate dataset](data/examinations.csv) · [Source register](data/sources.json) · [Data handling](DATA-POLICY.md)

The overview opens on the latest available regional equity indicators with the coverage of each series. [Programme coverage and methods](MAJORS.md) explains the 67-university written and retest sample, the admissions tables and the source files. Open `#/graduate?view=retests` for the score comparisons.

首页按考试显示最新可比年份和覆盖范围。考研「初试与复试」可按院校、专业、代码和年份检索，详见[分专业数据说明](MAJORS.md)。

## Choose one comparison

| Page | Default comparison | Other views |
| --- | --- | --- |
| 高考 · College | Provincial shares of reported places relative to cohort size | Universities opens cutoff search. Choose a different dataset for 985 / 211 allocations or original filing tables. Scores & papers opens the score distribution. |
| 考研 · Graduate | Where graduate education is provided | Outcomes opens a searchable list of 55 universities and 252 university-year tables. Disciplines and retest samples have separate views. |
| 公考 · Civil service | National recruitment by workplace | Provincial exams compares 63 releases in 17 regions. Filter Xinjiang by workplace or explore sex restrictions in Hunan, Hainan and Yunnan. Shandong has a separate comparison of 16 cities with workplace details. |

高考「院校查询」可按省份、校名、年份和科类检索最低分，通过「查询内容」切换到招生计划或省级投档表。「省际比较」下的更多筛选可指定院校、参照人群及对照年份。考研「院校报录」收录 55 所院校、252 份院校年度表，可按专业、校名、年份和指标检索，区分报考、实考与录取渠道。公考区分国考工作地点与省考招录单位。17 个地区的省考收录 63 份年度职位表。新疆可检索工作地点，湖南、海南、云南可查看职位性别限制。山东省考可比较 16 市的 10 项资格条件及各市表内工作地点。

For direct links append `#/college?view=schools`, `#/graduate?view=programmes` or `#/civil?view=local&region=山东` to the local HTML address. Opening an exam without a view starts with a regional comparison.

## Regional comparisons and graduate programmes

See [the research guide](RESEARCH.md) for the national participation archive, 2019–27 job plans, city and county matching, 2013–22 disciplines, 2011–26 university reports and the added 2018–26 provincial releases. The guide lists sources, limitations and rebuild commands. Raw workbooks stay in a separate local cache.

国考可在省级、全国城市和省内城市之间切换，按工作地点查看招录及资格要求。考研可查培养地、学科和分专业招生，原表口径见各模块。新增数据的查询方法、来源和局限见[研究说明](RESEARCH.md)。

## Development

Use Node 22 and Python 3.12. Run `npm ci` and `npm run dev`. Run `npm test` and `npm run build` for a portable, offline-capable HTML file in `dist`. For GitHub Pages run `npm run build:pages` then `python scripts/verify_release.py`. Deploy the whole `dist/` folder. This build computes the three homepage series from the same analysis functions during each release. Detail views and city geometry load on demand. Score bands load by year, and university cutoffs and provincial hiring tables load by region. A full CSV export loads every corresponding partition. The release check scans all chunks and enforces a 200 kB compressed budget for initial HTML, JavaScript and CSS. GitHub Issues provides public discussion and corrections. Please keep applicant information out of issues and commits.

## Data refresh

GitHub Actions checks the build and updates aggregate data. Pages publishes the standard build from main only on an explicit `[publish]` commit or a manual workflow run with Publish selected. Scheduled refreshes leave the deployed website unchanged. On the 3rd and 17th of every month (04:17 UTC) the same workflow checks the latest approved reports, discovers the next regional release and saves validated aggregates and the Google Sheets CSV. Actions → Examination Equity → Run workflow also supports a manual crawl. Check the workflow log for warnings. Public repositories may need scheduled workflows re-enabled after inactivity.

For a local refresh use a virtual environment, install `python3 -m pip install -r requirements.txt`, then run `python3 -m unittest discover -s tests`, `python3 scripts/refresh.py`, `python3 scripts/export.py` and `npm test`. Use `--all` on the refresh command for historical links. Some archived articles are no longer served on all mirrors. Network errors and new or ambiguous values preserve the last validated snapshot. A complete failure stops the release.

The national and education crawler reads official aggregate HTML only. The separate Gaokao importer is documented below. Education tables must have 31 regions and match the published national total for every field. For new national announcements, review the publication and add its HTTPS URL and cycle to the matching section in data/sources.json. Add any new host only after checking its reuse policy. The next refresh parses it. Keep national candidate cycles consecutive. Source changes require manual comparison with the official release.

## Provincial admissions and equity · 生源省份与招生机会

Open College → By province for the [2010–25 provincial allocation series](ALLOCATIONS.md). Select all 39 historical 985 universities, the 112 entries in 211, the remaining 73 or an individual university. Compare two years or select an interval to hold provinces and universities fixed. Universities includes the searchable school-by-year table. Other studies keeps the separate 32-school 2023 compilation and 2024 research estimates. Under Universities, explore other institutions and campuses, historical provincial filing tables from 2007, university-published reports and Shaanxi first-batch filings. The earlier maps and school-location indicators are under Scores & papers. The Chinese interface requests SimHei or Heiti SC and falls back to an installed Chinese sans-serif.

[Coverage, calculations and caveats](OPPORTUNITY.md) describes the 44 comparisons and their source tables. The 2023 plans, the 2024 study, the historical Ministry lists and the two PDF reports are reviewed snapshots in `data/opportunity.json`. Its `plans` arrays follow the order of `schools`. For the four HTML releases, `python3 -m scripts.intakes` uses the existing crawler rules, validates scope and totals and replaces `data/intakes.json` only after all checks pass. It never follows candidate lookup links. The local workflow configuration includes this check on refresh. New years and releases require source review. Generate the same CSVs as the browser with `node scripts/export-opportunity.mjs /path/to/private-output`. The archived estimates and boundaries are for private review.

高考页按生源省份对照 2023 年 32 所 985 高校计划与等比例参照值。2024 年文献估计单列，不能与上年计划相减。院校明细包括四份院校报告及陕西一本投档表。原有学校所在地统计、一分一档和卷型在「一分一档」查看。

## Sources and interpretation

Registration counts are used for college and graduate exams. The civil series uses people who actually sat the central written examination, including cycles named for the next year. The planned recent-graduate share and competition ratios use rounded releases. In Scores & papers, regional totals refer to institutions in each region, with multiple routes to admission. The college ratio uses regular undergraduate entrants and regular high school graduates. The graduate ratio uses master's entrants and regular undergraduate graduates and completers. For 2013–2024, intake concentration equals the region’s share of entrants nationwide divided by its share of the preceding stage’s graduates nationwide. Regional rankings order absolute distances from 1×. The admission cohort can include people from other regions and previous years. A student flow matrix by origin and destination would be needed to measure net movement. The separate gender comparison covers 2021–2024 because earlier tables combine female undergraduate and short-cycle enrollment. See Methodology on the site. None of these measures identifies discrimination.

The historical case study is an independent aggregate of selected program samples from 2021–23. The optional local script `scripts/legacy.py` requires openpyxl and an authorized external workbook directory. It prints only thresholded statistics. It is never run by CI. Do not copy the old repository, its history or its files into this project.

## Gaokao by region · 高考一分一档

Open College → Scores & papers on the dashboard or [inspect the score archive](data/scores.json). In **Get data**, the score CSV includes all years. The profile and comparison table have their own CSV buttons. The national registration series covers 2000–2026. The [retrospective source](https://www.gaokao.com/e/20190325/5c988a0a5dc5a.shtml) provides rounded values for 2000–2016, including 5.10 million for 2002. These figures and the pre-2020 national reports are fixed historical inputs. Annual counts do not consistently identify graduation year, program or attendance.

### Geographic layers

The dashboard uses the same boundaries for all periods. It includes 34 provincial-level geometries. The heat map connects statistics to 31 of them. Select a province, then **City boundaries** to inspect the 372 city-level groups in the supplied source. Several municipalities form single groups. The fill always represents a provincial statistic. Historical city boundary changes are outside the data.

To rebuild, install the optional dependencies from `requirements-gis.txt` and run `python scripts/boundaries.py /path/to/district.shp /path/to/private-layers data/boundaries.json`. Keep the input and its sidecars together. The script groups districts by administrative codes, simplifies borders as shared edges, checks for overlaps and excessive area change and exports WGS84 shapefile ZIPs. The display uses an Albers equal-area projection with a separate southern island inset. Verify boundary provenance, rights and applicable map review requirements before making any layer public.

### Archive coverage

The [historical archive](data/score-history.json), [recent tables](data/scores.json), [Shandong releases](data/verified-scores.json), [Shanghai releases](data/shanghai-scores.json) and [additional score tables](data/score-additions.json) contain 444 distinct series and 219,126 bands after merging. Coverage is uneven.

| Years | Regions with a score table per year | Scope |
| --- | --- | --- |
| 2006–2016 | 1 or 2 | Guangxi every year, Guangdong in 2010 and Hubei in 2016 |
| 2017–2020 | 9, 12, 14, 19 | Selected tables, partly grouped or truncated |
| 2021–2023 | 29 | No Xinjiang or Xizang tables |
| 2024–2026 | 30 | No Xizang tables |

[Shandong](https://www.sdzk.cn/NewsList.aspx?BCID=1198&CID=49) now has a continuous official series from 2017 through 2026. It covers humanities and science tracks through 2019, followed by the combined table. For example, the [2018 release](https://www.sdzk.cn/Floadup/file/20180904/6367166912891189276078599.pdf) reports 52 science candidates at or above 694 and 11 at 694. That leaves 41 in the single 695–750 band. The thresholds at the bottom of each table remain in force. Earlier compilations contribute no additional Shandong rows in these years.

Each band is stored as `[lower endpoint, upper endpoint, cumulative count]`. Subtract the preceding cumulative count to recover the number in that band. The interval starts one above the preceding cumulative count and ends at the current count. Empty bands have no rank. Some distributions are truncated or skip scores, and the total covers only the listed bands. Missing thresholds stay blank. Grouped tails have one interval, and only their lower endpoint gives an exact cumulative threshold.

The score map orders regions by the number reaching the threshold on the same track and score scale. A paper filter can narrow the comparison. Numbers depend on cohort size, grade conversion, electives, bonus rules and reporting scope. A count ranking cannot establish educational advantage. Capacity and gender use the separate ministry series for the year shown. Their year and selection follow the existing equity ranking.

* The [2024](https://gaokao.eol.cn/e_html/gk/gkst/2024st.shtml), [2025](https://gaokao.eol.cn/e_html/gk/gkst/2025st.shtml) and [2026](https://kaosj.com/topics/2026-gaokao/) paper labels refer to the main Chinese, mathematics and English papers. See the [2024 mixed combination](https://kaosj.com/topics/2024-gaokao/). Selected-subject exams can differ locally. Shanghai uses 660 points and Hainan reports converted scores up to 900.
* Selected 2017–2020 and 2024–2025 aggregates come from [Gaokao Compass](https://huggingface.co/datasets/choucsan/Gaokao-Compass-11M) at the pinned revision in `scripts/scores.py`. [MIT notice, © 2025 choucisan](data/GaokaoCompass-LICENSE.txt). The importer handles separate vocational scales, exact duplicates, cumulative restarts and a reviewed track order for CSVs with missing labels.
* [高三网](https://www.gaosan5.com/rank/) provides 2026 and supplemental historical counts, including 2024 Hebei where the archive contained inconsistent score labels. Xinjiang uses secondary data, including [this 2026 table](https://aisou.yydl.com/tools/yifenyiduan/xinjiang.html). Xizang remains visible without a verified score series. Every series records its specific source URL. Use the original provincial releases for admissions decisions.
* Checks include [Beijing 2025](https://www.bjeea.cn/uploads/soft/250625/172-2506250Q456.pdf), [Jiangsu 2026](https://www.dxsbb.com/news/149142.html), [Guangdong 2026](https://gaokao.eol.cn/guang_dong/dongtai/202606/t20260625_2749371.shtml) and [Qinghai 2026](https://aisou.yydl.com/tools/yifenyiduan/qinghai.html). Automated checks cover arithmetic, band order and data extraction. Independent verification is by sample.

The historical importer `python scripts/history.py CACHE GUANGXI` reads cached public sources only. For 2006–2016, use the UTF-8 HTML files referenced in [guangxi-sources.json](data/guangxi-sources.json) under GUANGXI, named by source key with extension .htm and suffix _1, _2, etc. for paginated continuations. For 2017–2020 use CACHE/year/slug.csv from the pinned Compass release. For 2021–2023 use the 高三网 HTML basename in CACHE. Re-run the export and tests after any change. Source pages are kept outside the repository.

Some historical CSVs lack subject headings. The importer uses the reviewed file sequence and cumulative resets for these tracks, so the labels are provisional. Tables with repeated end values retain 400–600 and a combined upper tail. Counts that fail consistency checks are omitted, including 2017 Anhui and 2019 Fujian humanities. The archive drops inconsistent or overlapping terminal bands in 2017 Guangdong, 2020 Jilin humanities, 2023 Yunnan and 2023 Hunan history. Missing data never imply zero. The early paper labels describe a core paper family only.

On the existing schedule, `python scripts/scores.py --refresh` rechecks a rotating quarter of the latest cycle. The only automatic additions allowed are consistent lower bands following an unchanged sequence. Unexpected changes generate warnings and keep existing values. For a full rebuild run `python scripts/scores.py` with optional `--cache PATH` in a private directory, then regenerate the feed and run both test suites. The dataset download is pinned. HTML requests use robots checks and rate limits. Before adding a new exam year, review source permissions, track order, paper combinations and scale, then update the importer and tests.

## Google Drive

Google Sheets can mirror the aggregate release with this formula in A1 of an empty private spreadsheet. Allow external data access for this specific import if prompted. Refresh timing depends on Google Sheets. The file should remain private unless independently approved for sharing.

    =IMPORTDATA("https://raw.githubusercontent.com/yuruotao/examination-equity/main/data/examinations.csv")

The live import follows the public branch. Private review snapshots in Drive are separate from this feed. The GitHub Actions job stores no Google credentials. The CSV contains national totals, regional data, the graduate case study and a Gaokao index with coverage, counts at 600, sources and relative hash routes to tables. Full score bands are downloaded through the dashboard. The website bundles a reviewed copy for readers who cannot access Google. See [Google's IMPORTDATA documentation](https://support.google.com/docs/answer/3093335).

## Visit statistics

The public GitHub Pages project uses a separate [Cloudflare Worker and D1 database on ChatGPT Sites](https://examination-equity-visits.balancedhoney2048.chatgpt.site/visits). It stores a single row with four aggregate counts. No earlier browser totals were imported. Each browser tab session contributes at most once overall and once per exam it opens. Categories can overlap. A home-only session increments just the total. Reloading a tab, switching filters or reopening an exam adds nothing. These numbers describe sessions, not unique people. Requests may be blocked or forged.

The dashboard makes no counter request in offline builds, previews, other projects, or browsers signaling Do Not Track or Global Privacy Control. If session storage is disabled, it only reads the totals. Failed writes are never replayed automatically. The client sends the event names without a referrer, cookies or a visitor ID. Hosting providers can process request metadata.

The deployed Worker and schema are mirrored in `counter/`. Publish Worker changes separately from the dashboard. Run `node scripts/check_counter.mjs` for a read-only health check. An Actions variable `VITE_COUNTER_URL` can override the default endpoint at build time. Use Node 22.11 or newer for the SQLite tests.

## 中文

[分省计划与不平等](ALLOCATIONS.md)覆盖 2010–2025 年，可选择 985、211（含 985）、211（非 985）或单所院校。支持跨年固定样本对比。各省资料不连续，缺测不补零。

网站提供中英文、明暗主题、全国趋势、地区对比、年度排名与 CSV 下载。教育数据按办学所在地统计，不能推算本地考生录取概率。国考按招录年度展示。原考研研究仅保留达到样本量要求的汇总统计，复试资料不全时不计算配对相关性。欢迎在 Issues 提交公开数据来源及勘误，请勿提交个人信息或考生名单。

全国高考报名数据始于 2000 年，分省教育统计始于 2013 年，分学段女生占比比较始于 2021 年。招生集中度为招生份额除以上一学段毕业生份额，1 倍表示两项份额相等。地图按年度、科类、满分与可选卷型筛选。地市边界仅供定位，颜色代表省级统计。2006 至 2016 年仅收录广西，2017 至 2020 年依次收录 9、12、14、19 个地区，2021 至 2023 年每年 29 个地区。2024 至 2026 年每年收录 30 个地区的普通类分档表。西藏暂缺可核实的成绩表，新疆为二手数据。累计人数只覆盖表内分档，合并档不拆分，缺失值不视为零。各地考生规模、赋分规则与政策加分不同，不能将高分人数排序解读为公平性或试卷难度排名。

## Local review build

The standard `npm run build` uses the checked project snapshots. It ignores the private review payload. The public university plan calculations under Graduate → Outcomes → PKU recommendation plans are documented in [RESEARCH.md](RESEARCH.md).

For local review only, unpack the private research archive outside this checkout and run `EXAM_REVIEW_PATH=/absolute/path/to/review.json npm run build -- --mode review`. Open `dist-review/index.html` directly. The private file includes the historical score supplement and graduate catalogues. It has no remote counter and must stay out of deployments, shared folders and Git. A review build refuses a Vite server or a path inside the project. The local source archive contains the code for both modes and no purchased records.

本地核查版使用项目目录外的独立数据文件。高考的补充查询位于「往年分数」，考研的专业和学习方式位于「招生目录」。院校公布的报录结果与北京大学拟推免计划分开展示。请勿将核查版网页或数据上传至公开仓库。


## Additional source checks

The [historical supplement](scripts/history_supplement.py) reads locally cached public releases. Run `python -m scripts.history_supplement /path/to/temporary-reviewed-notices` with the files identified by [the report manifest](data/historical-inputs.json), [paired disclosures](data/paired-history-inputs.json), [additional Gaokao releases](data/score-history-inputs.json) and [Shanghai examination authority PDFs](data/shanghai-score-inputs.json). Check the hashes before using replacements. See [MAJORS.md](MAJORS.md) and [RESEARCH.md](RESEARCH.md) for coverage and exclusions.

A private build may add a local historical CSV via `python -m scripts.review_history snapshot.csv review.json extended.json audit.csv` with all four paths outside the repository. The script checks the [snapshot](https://github.com/sdgedfegw/Gaokao-score-distribution/tree/85490d65c34ba310adaa559bfc5bb89817176c94) and rejects incomplete counts, inconsistent cumulative totals, overlapping intervals, incompatible tracks and conflicts with available local references. It keeps the regular archive when sources overlap. Pass the absolute path of extended.json as EXAM_REVIEW_PATH for an offline review build only. The raw snapshot, private inputs and review build are excluded from the source archive and aggregate exports.
