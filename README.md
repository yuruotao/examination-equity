# Examination Equity · 考试公平观察

A bilingual Vue 3 dashboard about participation and access in China's Gaokao, graduate entrance examination and national civil service examination.

[Open the dashboard](https://yuruotao.github.io/examination-equity/) · [Aggregate dataset](data/examinations.csv) · [Source register](data/sources.json) · [Data handling](DATA-POLICY.md)

## Development

Use Node 22 and Python 3.12. Run `npm ci` and `npm run dev`. Run `npm test` and `npm run build` for a portable, offline-capable HTML file in `dist`. Hash navigation and relative assets support project Pages hosting. GitHub Issues provides public discussion and corrections. Please keep applicant information out of issues and commits.

## Refresh and publish

Set Settings → Pages → Source to GitHub Actions. A push to main deploys the validated release. On the 3rd and 17th of every month (04:17 UTC) the same workflow checks the latest approved reports, discovers the next regional release and saves validated aggregates and the Google Sheets CSV. Actions → Examination Equity → Run workflow also supports a manual crawl. Check the workflow log for warnings. Public repositories may need scheduled workflows re-enabled after inactivity.

For a local refresh use a virtual environment, install `python3 -m pip install -r requirements.txt`, then run `python3 -m unittest discover -s tests`, `python3 scripts/refresh.py`, `python3 scripts/export.py` and `npm test`. Use `--all` on the refresh command for historical links. Some archived articles are no longer served on all mirrors. Network errors and new or ambiguous values preserve the last validated snapshot. A complete failure stops the release.

The crawler reads only official aggregate HTML, not names, result lists or attachments. Education tables must have 31 regions and match the published national total for every field. For new national announcements, review the publication and add its HTTPS URL and cycle to the matching section in data/sources.json. Add any new host only after checking its reuse policy. The next refresh parses it. Keep national candidate cycles consecutive. Source changes require manual comparison with the official release.

## Sources and interpretation

Registration counts are used for college and graduate exams. The civil series uses people who actually sat the central written examination, including cycles named for the next year. The planned recent-graduate share and competition ratios use rounded releases. Regional totals refer to institutions in each region, with multiple routes to admission. The college ratio uses regular undergraduate entrants and regular high school graduates. The graduate ratio uses master's entrants and regular undergraduate graduates and completers. Rankings use absolute deviations from the national ratio, or female share differences in enrollment between adjacent stages. See Methodology on the site. None of these measures identifies discrimination.

The historical case study is an independent aggregate of selected program samples from 2021–23. The optional local script `scripts/legacy.py` requires openpyxl and an authorized external workbook directory. It prints only thresholded statistics. It is never run by CI. Do not copy the old repository, its history or its files into this project.

## Google Drive

Google Sheets can mirror the aggregate release with this formula in A1 of an empty private spreadsheet. Allow external data access for this specific import if prompted. Refresh timing depends on Google Sheets. The file should remain private unless independently approved for sharing.

    =IMPORTDATA("https://raw.githubusercontent.com/yuruotao/examination-equity/main/data/examinations.csv")

The GitHub Actions job stores no Google credentials. The CSV contains national totals, regional data, the graduate case study and source links. The website bundles a reviewed copy for readers who cannot access Google. See [Google's IMPORTDATA documentation](https://support.google.com/docs/answer/3093335).

## Optional standalone visit counter

By default, the page counts visits in the current browser, once per tab session, and labels them accordingly. To count site visits, create a separate Cloudflare Worker using `counter/worker.js`. Create an empty D1 database, run `counter/schema.sql` in its console and bind it to the Worker as DB. Deploy the Worker and set repository Actions variable VITE_COUNTER_URL to its HTTPS endpoint. Run the deployment workflow. A POST increments one total, while GET only reads it. The worker ignores known bots and opt-out signals and rejects other origins. Hosting services can still process request metadata. Configure rate limiting before public use, as origin headers can be forged. Counts represent sessions, never verified unique people.

## 中文

网站提供中英文、明暗主题、全国趋势、地区对比、年度排名与 CSV 下载。教育数据按办学所在地统计，不能推算本地考生录取概率。国考按招录年度展示。原考研研究仅保留达到样本量要求的汇总统计，复试资料不全时不计算配对相关性。欢迎在 Issues 提交公开数据来源及勘误，请勿提交个人信息或考生名单。
