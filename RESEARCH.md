# Examination Equity · 考试公平观察

Private research edition. This archive contains statistical tables and calculated indicators. Open the separate portable HTML file for the interactive dashboard. The data have no candidate-level identifiers. A blank indicates missing or inapplicable information. Preserve leading zeros in programme and institution codes when importing CSV files.

本数据包仅供研究复核。高考数据区分招生计划、投档、录取和位次。研究生地区统计按培养机构所在地，国考按工作地点。地区资源分布不能直接解释为当地考生的录取概率。空白表示缺失或不适用。导入 CSV 时，请将院校和专业代码设为文本。

## Reading the results

For each included unit let s be its share of the observed count and w its share of the reference population. The index is s/w. A value of 1 means the shares coincide. The proportional count is w times the total observed count. The signed gap subtracts the proportional count from the observed one. These hypothetical allocations hold the total fixed.

* D is half the sum of |s − w|. Multiplying D by 100 gives the percentage of the total that would have to be redistributed for the two distributions to match.
* Weighted Gini is half the sum over all ordered pairs of the absolute index difference times the two reference weights. Both indices are undefined for fewer than two units or no observed places.
* Theil T sums s log(s/w) with a zero contribution for s = 0. For cities the between-province term regroups precisely the same city subset by province. Subtract it from T to obtain the within-province term. Dividing this term by T gives the within share when T is positive.
* All indices describe a chosen comparison. A difference may reflect migration, occupational structure, available fields, small denominators or other factors. The measures alone cannot establish unequal treatment. Search filters displayed records. Minimum programme sizes affect the comparison. The optional city-size filter affects ranking only.

地区或专业的指标份额与参照份额之比为代表性指数。加权基尼和差异指数 D 均以零表示比率完全相同。全国城市模式下，泰尔指数 T 分解使用同一组已匹配城市。可切换口径检验结果对参照群体、样本规模和地点覆盖的敏感性。

## 国考 · Central civil service

* civil-provinces.csv and civil-cities.csv contain nine recruitment cycles from 2019 to 2027. These are central government and directly affiliated agency plans. Provincial recruitment examinations are outside the sample. One listing can have multiple planned hires. Published announcements may round the total, and a cycle may start in the preceding calendar year.
* The [archived recruitment workbooks](https://github.com/xhowu/guokao-jobs-map/tree/b5508f4a40b84aa2a7a5473e8ed699b6ea83af16/data) contain 150,976 listings and 285,825 planned hires. The selected fields for 2025 reconcile against the [government copy](https://www.xjhc.gov.cn/xjhc/c116834/202410/a29382e11a674da3be3353af65f9fcc5.shtml). Work location is distinct from settlement location and candidate residence. The table contains neither city applicant volumes nor actual hires.
* bachelorAllowed, graduateOnly, noExperience, openPolitics and openService are counts of hires with the listed education, grassroots experience, political affiliation or service-project conditions. fourConditions requires a bachelor’s accepted in the education field and no restrictions in the other three fields. Age, major, degree certificates, year of graduation, residency and other requirements may still apply. countyLevel refers to agency level. Categories can overlap.
* Match a full province and city prefix, a unique city name or the municipality. Group Laiwu with Jinan and use the later designation for Nagqu. A city zero means no explicit job located there in the matched file. Province-only positions stay in province totals. All years together have 272,439 hires with city population matches. civil-districts.csv gives only exact county or district suffix matches, covering 172,971 hires in 20,480 district-year rows. Use the parent-city count to evaluate coverage. Summing the repeated city count across districts would double count.
* Use fixed 2020 [province census counts](https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1901083.html) excluding the separate active military total. The [city and county compilation](https://github.com/leiii/census/tree/0ba0f1efae092f4aa6569ef38e53b3bb4d2f0087) uses 2020 administrative units. See Census-LICENSE.txt. Ten of 367 city units lack population counts. The 357 denominators sum to 1,405,848,002. The 31 provincial totals sum to 1,409,778,724. City totals are lower in Hebei, Jilin, Hainan, Shaanxi and Xinjiang. The 2020 base allows fixed-weight comparisons across cycles. It cannot represent annual changes in population or the eligible applicant pool.

## 考研 · Graduate study

See [MAJORS.md](MAJORS.md) for 252 school-year tables, coverage exceptions and the separate 67-university, 294-report sample of written and retest score pairs. The school directory identifies which schools and years are present in each extract.

* graduate-regions.csv expands the 2013–2024 Ministry of Education regional series. Graduate entrants include several routes and count the training location. For the undergraduate reference see the corresponding ug URL in sources.json. pgNewF covers both master’s and doctoral entrants. It cannot identify the female share at each degree level within a province.
* graduate-disciplines.csv preserves [Ministry graduate tables](https://hudong.moe.gov.cn/jyb_sjzl/moe_560/2022/quanguo/202401/t20240110_1099524.html) and [regular undergraduate tables](https://hudong.moe.gov.cn/jyb_sjzl/moe_560/2022/quanguo/202401/t20240110_1099511.html) for 2013–2022. The total, women, academic and professional rows overlap the discipline rows. The all sector combines universities and research institutes. The 2019–20 undergraduate vocational rows are kept separately. discipline-indices.csv compares master’s entrants with same-year regular undergraduate graduates, or doctoral entrants with master’s graduates. Reference counts always use all institutions. Only fields with both figures and positive denominators enter the comparison. The female share gap covers all fields, in percentage points. These are successive populations, without individual links.
* graduate-programmes.csv preserves 27,676 rows from 252 university-year tables at 55 institutions. The scope column distinguishes applications, eligible to sit, exam attendance, first-choice attendance, first-choice applications, applications excluding recommendations, exam-only and mixed coverage. For the mixed tables applications cover exam candidates while admissions include recommendations. Programme names are short display labels. Use the code and linked source for detailed directions. Totals describe each table’s coverage.
* [Southeast University](https://yzb.seu.edu.cn/6675/list.htm) covers 2011–26. Before 2021 the exam-route count is total admissions less recommendations. Long-cycle programmes may be included in recommendations. Changes of direction can be counted as reallocations. Exam-route comparisons withhold conflicting breakdowns for 025100 in 2025 and 085500 and 085801 in 2026. The source totals remain.
* [Hangzhou Dianzi University](https://grs.hdu.edu.cn/2026/0929/c13497a301001/page.htm) covers 2020–26. Matched first-choice comparisons start in 2022. The 2021 first-choice column included recommendations. The 2022–26 route subtotals and published aggregate counts are validated separately. The 2026 retest cutoff column has blanks for several programmes.
* The University of Shanghai for Science and Technology covers 2021–24. The [2022 file](https://yz.usst.edu.cn/_upload/article/files/a7/59/163827bd4b7e94c4aff5b78bd63c/f4c49acf-ad3c-4e34-970d-1a598aa3bf3f.pdf) lists three applications and nine first-choice admissions in mechanics. Its first-choice rates are withheld. Northwest Normal University covers 2024–25. Its overlapping recommendation categories are not summed. One 2024 row without numeric entries is omitted.
* programme-indices.csv pools identical codes across departments and study modes within one university and year. A missing component excludes the pooled code from that comparison. Recommended and transfer shares use total admissions as denominator. Plan fill uses catalogue places. Size measures give each distinct programme or discipline equal weight. Remaining ratios use the stated demand column. Only matched first-choice counts describe a first-choice application rate. Exam and total admissions relative to recorded demand can exceed 100 per 100. Different schools, reporting conventions and programme mixes should not be treated as one national sample.

## 高考 · Provincial releases

province-filings-2007-2026.csv includes 38,161 school-code and track rows across 41 releases. Nine [Zhejiang first-section tables](https://www.zjzs.net/art/2026/7/21/art_45_12550.html) supply 117,558 programme rows and 1,186,392 listed plan places from 2018–26. The first section changed in 2021 and can include short-cycle programmes. The [2026 Shandong release](https://www.sdzk.cn/NewsInfo.aspx?NewsID=7312) gives 23,853 programme rank records without plan counts. Their scopes are section and rankOnly. Neither enters the prior cross-province allocation comparisons. Each zj or sd file preserves the corresponding programme facts. The lowest and highest published ranks for a school span its programme cutoffs.

## Extended sources and coverage · 新增资料

Start with **cutoff-coverage.csv**, **graduate-coverage.csv** and **civil-local-indices.csv** to find available years. The 52 additional inputs are pinned in expansion-inputs.json. The school cutoff sources reuse the reviewed digests in allocation-inputs.json. The data files contain aggregate figures only. Source links can lead to third-party pages that change after collection.

**高考**　2017–2025 年收录 207 个省份年度组合。学校名称含校区及项目别名，不能直接按名称数推算学校总数。广东新增 2022–2026 年普通类投档资料。分数线、招生计划、投档数和最终录取人数各自独立，重复发布的资料不能相加。

* **school-cutoffs.csv** has 497,066 summaries of 655,210 distinct records across 31 mainland provincial regions. [Gaokao Compass](https://www.modelscope.cn/datasets/choucisan/Gaokao-Compass-11M) is a secondary compilation. The 4,161 distinct school labels can include aliases, campuses and special schemes. Coverage varies by year. The search includes undergraduate and short-cycle batches. Use the original batch and track labels. Within a province, year, school label, track and batch the importer deduplicates score, rank, school code, group and subject requirements. The two endpoints of a range can belong to different groups. Only 356,444 records have a retained rank. Missing ranks stay blank. Scores alone never supply admissions counts.
* The import keeps named batches, identifiable schools, matching province and year and the general or Mongolian-medium humanities, science, history, physics and comprehensive tracks. It omits previously flagged conflicting files and screens for integral reported scores above 100 and at most 750 or 900 for Hainan. Rank values must be positive integers up to two million. These are screening choices. They can remove low-scoring entries and cannot detect all source errors. Compare within a province, year, track and score scale.
* **province-filings-2007-2026.csv** adds five [Guangdong education authority](https://eea.gd.gov.cn/ptgk/content/post_4926622.html) releases for 2022–26. In the groups scope, the unit is a school code within a subject track. The 8,725 rows combine 24,059 group lines. Plans and forwarded counts are summed separately. Group counts replace programme counts in the groups scope. Special categories printed in those regular rounds remain included. Bounded cutoffs or ranks are left blank when an exact range cannot be determined. These releases remain separate from the provincial access index to prevent double counting.

**考研**　共 55 所高校、252 份院校年度表。其中 190 份同时有需求与录取数据，41 份只有录取数据，21 份仅据报名或准考等需求数据分析。大连理工大学 2016–2022 年按专业或合并专业组统计，2023–2025 年按院系统计。报考、实考、推免和调剂的口径随校、年而变，人数比可能大于 100%。一志愿录取与确认准考人数之比只反映人数对照，分母口径详见原表。

* [Dalian University of Technology](https://gs.dlut.edu.cn/yjszs/fwxx/sslnbmlqqk.htm) has ten reports. The 2016–22 tables contain merged cells. A block sharing a demand or route total counts once, with combined codes. In 2023–25 the department scope pools categories inside each published department. Years with different units stay apart.
* [Fujian Normal University](https://yjsy.fjnu.edu.cn/d8/54/c17840a448596/page.htm) covers 2024 and 2026. For examRoutes the numerator uses published exam intake or first-choice admission plus transfers. A route total is available only where both exam and recommended counts are known. In examIntake, [Tongji University](https://yz.tongji.edu.cn/info/1029/4230.htm) covers 2026 and [Capital University of Economics and Business](https://yjs.cueb.edu.cn/zsgz/ckzl/index.htm) covers 2025–26. Their exam columns remain separate from total admissions.
* [Nanjing University of Posts and Telecommunications](https://yzb.njupt.edu.cn/7813/list.htm) covers 2022–26. Reports through 2024 explicitly include recommendations in applications, line counts and admissions. Keep them separate from the later application series. [Dongguan University of Technology](https://yzw.dgut.edu.cn/info/1121/3631.htm) reports confirmed exam registrations, actual intake and transfers for 2025–26. A blank entry does not establish a zero. The indices use only observations with both relevant columns.
* For the added releases, aboveLine is a published count meeting the national threshold where provided. It is separate from a retest score. Source URLs and the exact number of included rows appear in graduate-coverage.csv.

* [East China Normal University](https://yjszs.ecnu.edu.cn/lnssblsj/list.htm) reports regular first-choice national exam applicants in 2024 and actual attendees in 2025. Admissions exclude transfers, recommendations and special plans. The firstChoice field holds these admissions. Total intake stays blank. The two years use different denominators.
* [Donghua University](https://yjszs.dhu.edu.cn/lqbl_8883/list.htm) reports 2022–25 totals including recommendations. The 2024 exam application denominator excludes transfers. [Jiangsu University](https://yz.ujs.edu.cn/info/1014/6087.htm) reports 2023–24 intake by mode with totals. In 2025–26 exam-route applications and admissions are summed over published modes, with recommendations kept separate.
* [Yunnan Minzu University](https://web.ymu.edu.cn/__local/7/E7/0D/00CCB81CA6A5F8835612EF3FEEB_5FB678CD_17357.pdf) reports intake including transfers. Its 2023 series groups by code. The 2025 report also includes recommendations and omits codes. Its two 电子信息 rows are pooled by name. Source CSV codes for this year are blank.
* [South China Normal University](https://yz.scnu.edu.cn/a/20251015/658.html) provides applications for 2021–24 and confirmed applications for 2025–26. [Hangzhou Normal University](https://yjs.hznu.edu.cn/c/2022-11-19/2784573.shtml) supplies 2023 first-choice applications. For these seven reports, partTimeApplications is compared with the demand column. The indices describe the distribution of part-time applications across programmes. Admission counts and rates remain unavailable.

**省考**　广东 2020–2026，北京 2020–2022 及 2024–2026，河南 2023–2026，湖北 2024–2026，辽宁 2023–2026。另有湖南、宁夏 2020–2026，新疆 2023–2026，重庆 2023、2025–2026，山西 2023–2024，黑龙江 2024–2025，海南 2025–2026，江西 2024，贵州 2025，云南 2026。山东另列。按同一地区、同年、同名招录单位汇总。地名搜索仅匹配单位名称。考区和招录单位不能代表具体工作地点，国考的地区比较仍按工作地点统计。

* **civil-local.csv** covers 292,698 listings and 429,950 planned hires in 63 province-year releases across 17 regions. The 126,262 agency-year rows use the employer or recruiting authority printed in each file. A name can recur in different years or refer to multiple branches. Some releases also list units administered under civil service rules. Guangdong includes selection-track sheets when included in the release total. The 2020–23 Guangdong tables contain 6,602 places without a position-level education field. They remain in planned hires. Only the 423,348 places with explicit education fields enter the two comparisons.
* **civil-local-indices.csv** gives 126 comparisons with links to announcements and workbooks, including [Henan](https://www.nanyang.gov.cn/2026/01-06/1369249.html) and [Liaoning](https://www.fuxin.gov.cn/content/2026/1038905.html). Bachelor allowed counts places for which undergraduate education satisfies the education field, including lower minimums. Graduate required covers explicit postgraduate requirements. Junior-college-only places satisfy neither condition. Other major, degree, residency and experience rules may apply. The weighted Gini uses the agency fraction among known qualifications, weighted by known positions measured in seats. D compares the distribution of matching places with that of all places with known requirements in the same exam. Changes in hiring mix and disclosure affect these indices.

* **civil-municipal.csv** separates 14 municipal lists in each [2023](https://www.fuxin.gov.cn/content/2023/755733.html), [2024](https://rsj.chaoyang.gov.cn/html/CYRSJ/202401/0170531224951346.html), [2025](https://rsj.chaoyang.gov.cn/html/CYRSJ/202501/0173702429585966.html) and [2026](https://www.fuxin.gov.cn/content/2026/1038905.html) Liaoning archive. Province-wide and system-wide lists stay in the agency results. The non_municipal_hires_in_exam field is a single annual remainder repeated for context. Count it once per year. Municipal and other totals together equal 7,492, 6,996, 7,841 and 6,007 places. The 2025 figure covers the initial attached lists. The [wider announcement count](https://epaper.lnd.com.cn/lswbepaper/pad/con/202501/17/content_269863.html) includes 40 further places. The eight rows in civil-municipal-indices.csv report within-year city comparisons for the two qualification categories. Municipal grouping follows workbook folders. It cannot identify every job location. Capitalised XLS and WPS .et files account for 192 and 231 previously omitted Panjin places in 2023 and 2026 respectively.

## Provenance and rebuild

examinations.csv is the existing multi-section national and education export. Graduate registrations start in 2000. The historical series uses [China Education Online](https://kaoyan.eol.cn/nnews/201505/t20150511_1257440.shtml) and [CHSI](https://yzst.chsi.com.cn/yzzt/fxbg2019), checked against [China Kaoyan](https://www.chinakaoyan.com/info/article/id/77817.shtml). Civil attendance starts in 2003 using the [Sina historical table](https://edu.sina.com.cn/official/2017-10-18/doc-ifymvuyt3948469.shtml) and the [2019 notice](https://rst.hunan.gov.cn/xxgk/gzdt/zwdt/201812/t20181203_5227244.html). Older totals are often rounded. National participation is shown on exam pages and the overview uses the common recent window.

In the source project use Python 3.12, Poppler pdftotext, bsdtar with RAR support, Node 22 and the archive dependencies. Use separate, non-public input and export directories. The importer checks the 95 reviewed source files in research-inputs.json. When a file is missing, --fetch attempts the approved URL with rate limits and checksum verification. The 2019 attendance notice was manually reviewed. The existing Ministry refresh handles new regional releases. New source formats and years of job and university workbooks require review before inclusion. No publication step is included.

```sh
python3 -m pip install -r requirements-archive.txt
python3 -m scripts.research /path/to/private-cache --fetch --export /path/to/export
python3 -m scripts.verified /path/to/reviewed-inputs --fetch
python3 scripts/export.py
python3 -m scripts.expansion /path/to/extended-inputs --fetch
python3 -m scripts.cutoffs /path/to/compass-cache --fetch --csv /path/to/export/school-cutoffs.csv
python3 -m scripts.refresh_regional /path/to/aggregate-cache --fetch
node scripts/export-research.mjs /path/to/export
npm test
npm run build
```


The independent source register in data/verified-inputs.json pins ten Shandong authority files and nineteen university reports. The builder checks active ranges, cumulative counts and previously published overlaps. Full coverage depends on the upstream organisation. It reads no account sessions or purchased files. Rows with measured totals from merged table cells receive separate checks. No admissions comparison is computed from application-only reports.

## Additional annual reports and Shandong recruitment

### Graduate institutions

The new 249 rows represent 12 institution-years in eight reports. Source links and fingerprints are in quality-inputs.json. Rows labelled with a name, cohort or combined programme and mode carry no invented programme code. Comparison groups vary between institutions. Counts can include several admission routes.

* 南京师范大学 2024, table 1-6, reports 25,620 applications and 4,925 admissions across 27 departments. The image-only table was transcribed and checked against all 27 printed ratios and the preceding page's intake total. The school-wide intake includes 1,649 recommendations.
* 国际关系学院 2022–24, table 2, reports exam demand, exam admissions and recommendations. The two intake channels sum to 320, 320 and 335. Two 2023 programmes have zero demand and three exam admissions each. They stay in the source download and are excluded from comparisons that divide by applications. The [2021 table](https://www.uir.edu.cn/__local/2/F3/9C/6822A11896CC10712FA8D2DF06F_2D581B13_23E0C6.pdf) adds to 310 versus 320 in the narrative. That year is withheld.
* 海南师范大学 2022–23, tables 7 and 8, pairs 647 and 762 first-choice admissions with 4,612 and 5,868 confirmed exam-eligible candidates. These groups are reported at programme level. The tables list 928 and 1,032 total admissions against 931 and 1,035 in the narrative. Only the matched counts enter the indices. No unreported places are assigned.
* 华北电力大学（保定） 2021, tables 1-9 to 1-11, compares 1,806 admissions with 1,807 planned places across 49 programme and study-mode groups. The application rows total 5,276 versus 5,282 in the narrative. They remain visible but are excluded from all indices. Beijing rows are omitted because the three admission totals add to 2,887 versus 3,138 reported.
* 新疆师范大学 2019–23, table 4 of the 2023 report, compares current graduates of the same university with all other candidates. The latter group is calculated by subtraction and includes the university’s past graduates. The 2022 published ratio of 5.11 is truncated. Calculations use 6,787 applications and 1,326 admissions. With two groups, D equals the absolute difference between their shares for the focal cohort. The 2023 gap was 7.37 percentage points. Programme mix, transfers and other differences cannot be controlled in this table.

### 山东省考

山东 2027 年 16 市常规招录计划合计 5,307 个职位、7,006 人。省直机关 210 个职位、392 人单列。另有优秀本土人才 21 个名额，未纳入分析。烟台另有 2025 和 2026 年数据。工作地点沿用原表，可能同时出现市级和区县级地名。职位限制可能重叠，计划人数不能推算报考者结构或录取概率。未据后续零散公告改写初始计划。

The separate civil-shandong.csv contains 19 list totals and 193 workplace rows. Filter level to municipal for city comparisons. Filter to workplace for a single list and year. Keep provincial agencies separate. The 2027 regular municipal lists account for 7,006 places. The provincial list adds 392. The omitted special track accounts for the other 21 in the [guide](https://www.pre.gongkaoleida.cn/article/3018302). Source counts and SHA-256 fingerprints are in shandong-inputs.json. The Qingdao, Dongying, Weifang, Liaocheng, Jining and Binzhou government workbooks came via linked copies. Their headers, year, city, unique codes, positions and totals were checked. They have not been byte-matched against a government-hosted file. All other files came directly from public authorities.

The 200 rows of civil-shandong-indices.csv compare ten criteria across the 16 municipal lists in 2027 and within each of the 19 lists. All metrics use initial places as weights. The graduate-only criterion uses the education column. A named graduating class or an explicit current-graduate requirement qualifies for recent_or_named_class. Open conditions refer only to the respective column. A zero qualifying count gives no Gini, D or relative share. Eligibility conditions overlap and cannot be added together. The comparative measures describe where eligibility conditions are concentrated. They do not identify discrimination.

### Rebuilding the additions

Run `python -m scripts.shandong MUNICIPAL_CACHE` with the 19 reviewed files named as in shandong-inputs.json. Run `python -m scripts.quality_reports PDF_CACHE` with PDF files named by the stems in quality-inputs.json. The latter uses pdftotext with its layout option and the transcription in data/njnu24.csv. Both commands read local files only and fail on changed sources. Run `node scripts/export-research.mjs EXPORT_DIR` after rebuilding. No commercial account, candidate record or unreviewed database is required.

### Peking University recommendation plans · 北京大学校本部推免计划

The [university directory](https://admission.pku.edu.cn/zsxx/sszs/zyml/2024/yx/zsml_ss_yx.html) lists departmental PDFs. The two separate tables graduate-pku-plans.csv and graduate-pku-indices.csv compare the planned recommendation share within the main university. They include 1,309 department and programme rows from 300 department-year PDFs in 2020–27. These plans stay separate from the 81 university-year reports of applications and outcomes. No candidate lists enter the data.

* Full and part-time plans include the corresponding proposed recommendations. The difference is a planning residual. The actual exam quota can change. Zero plans remain in the source CSV and have zero weight in comparisons.
* The 187 PDFs for 2020–24 reconcile with the full-time, part-time and recommendation figures printed in each department header. The 113 PDFs for 2025–27 give programme rows without those totals. Repeated copies of an identical row across a page break count once. A conflicting repeat fails the build. The College of Future Technology PDF for 2024 returned HTTP 404 and is excluded.
* For each year, mode and sample, weight the recommendation share of each department by planned places. D is half the sum of the absolute differences between its share of recommendations and its share of all places. The matched roster requires the same department name and code in all eight years, giving 30 departments before filtering by study mode. Changes in subject mix and programme codes remain possible.
* Rebuild from the cached PDFs with `python -m scripts.pku CACHE_DIR`. With `--fetch`, missing PDFs are retrieved from the pinned public links in data/pku-inputs.json at one request per second or slower. Each hash must match. Poppler's pdftotext is required.

北京大学校本部 2020–2027 年的 300 份院系目录共含 1,309 行院系与专业记录。2024 年未来技术学院原始链接失效，未纳入。2020–2024 年已与院系公布的总计划及拟推免人数核对，2025–2027 年按专业表计算。固定样本为八年代码和名称一致的 30 个院系。按学习方式筛选后只比较该方式有计划的院系。拟推免名额及其余计划均可能调整，不能作为实际录取数。


## University and provincial expansion · 院校与省考增补

### Graduate outcomes

The additional 26 universities contribute 98 school-year tables and 12,019 aggregate rows from 88 documents. The full programme file contains 55 universities. It is a sample of published reports. The separate catalogue and PKU plans describe planned routes. Neither counts as an observed admission.

Use **graduate-coverage.csv** to select a school, year and measure before opening **graduate-programmes.csv**. The available years can have gaps. Each line retains a source URL. **programme-indices.csv** contains 393 within-school comparisons with a positive matched numerator. Compare years only where definitions and the included programmes are sufficiently similar. Each comparison recomputes the set of complete groups. Transfers and changes in reporting coverage can affect rankings.

* [China University of Mining and Technology](https://yz.cumt.edu.cn/info/1021/1174.htm) has annual releases for 2012–26. Some older sheets exclude recommendations from demand. The 2024 release includes them. The 2025–26 first-choice columns refer to first-choice registrations and admissions. Only the 2026 catalogue plan column is used for plan fill in this series.
* [Shanghai International Studies University](https://yz.shisu.edu.cn/e0/b4/c8771a123060/page.htm) covers 2010–23. [Lanzhou University](https://yz.lzu.edu.cn/chaxunhuizong/2016/1103/146175.html) changes from first-choice applications in 2020–22 to reported applications in 2023 and attendees in 2024–26. [Northeastern University](https://yz.neu.edu.cn/2019/0722/c5885a138755/pagem.htm) reports 2022–26. Programme codes can repeat across departments, directions and study modes.
* [Wuhan University](https://wdyz.whu.edu.cn/info/1025/6383.htm) in 2024 lists 19,171 applications, 3,645 exam admissions and 3,057 recommendations. Their sum gives 6,702 admissions in 275 detail rows. The recommendation comparison includes 207 distinct programme codes. No first-choice rate is inferred.
* Size, examSize and demandSize compare admissions, exam-route admissions or recorded demand with equal weights across observed programme codes or names. They measure concentration only. Kashgar uses first-level disciplines. A missing cell can invalidate one measure for a group without invalidating other measures. Blank cells are never treated as zero unless a complete published partition accounts for the entire total. Code cells should be imported as text. A few long PDF descriptions may be abbreviated where the source wraps over multiple lines.
* The counts array in **school-inputs.json** records row count, demand, admissions, recommendations, exam intake, first-choice intake, transfers, above-line count, part-time applications and plans, in that order. A null total means no values were available. A numeric sum covers the observed cells. Source hashes identify the inputs used for this build and do not establish the correctness of a publisher's data.

### Exceptions · 异常与缺失

| Source | Treatment |
| --- | --- |
| 上海外国语大学 2013 | 工商管理录取 191 人，统考 175 人、推免 0 人。差额 16 人无法确定，保留录取总数，渠道留空。 |
| 中国矿业大学 2026 | 非全日制一志愿报名行合计 1,954 人，表中总计 2,063 人。采用行合计，差额 109 人不作分摊。采矿工程 081901 和矿业工程 085705 两行分项与总数各差 2 人，渠道指标剔除相关代码，计划对比保留。 |
| 首都医科大学 2023–24 | 2023 年三行仅列统考 0 人，录取总数留空。2024 年神经病学、麻醉学各一行渠道缺漏或矛盾，保留总数，渠道留空。 |
| 南开大学 2022 | 院系与专业疑似错位，整年暂不纳入。2018–20 年按全日制专业名统计。2021、2023–26 年按统考口径。 |
| 上海应用技术大学 2022 | 18 个分项合计 1,016，公布总计 1,245。差额 229，整年暂不纳入。 |
| 浙江工商大学 2022–23 | 一志愿及调剂录取列均不含单列的退役大学生士兵计划，保留学校公布的录取总数。 |
| 北京科技大学 2024、上海师范大学 2024 | 仅分别计算确认后准考人数、报考人数的专业集中度。苏州大学 2022–26 年仅可比较非全日制报名份额。 |

### Provincial releases

The new provincial files cover 104,455 listings and 150,574 planned hires in 30 province-years. Initial lists describe recruitment requirements. They do not measure applications, success or discrimination. The separate Shandong sample includes 16 cities in 2027 and Yantai only in 2025–26. Never add workplace, local group and agency views of the same release together.

* **civil-municipal.csv** contains 494 local group rows across 27 province-years. The grouping_basis column distinguishes municipal lists, prefecture lists, districts or zones in Chongqing, Hainan affiliations and Guizhou exam districts. An exam district cannot establish a workplace. Units without a local assignment stay in the annual remainder. Gini and D in **civil-municipal-indices.csv** measure differences across the included local groups only.
* **civil-workplaces.csv** covers 502 distinct workplace label and year pairs in [Xinjiang](https://rst.xinjiang.gov.cn/xjrst/c112487/202602/4e88e7fdf39f4faca7451ca207215388.shtml), 2023–26. All 17,234 planned hires in the included sheets have a label. The 选调生 sheets are excluded. The spelling and spatial scale vary. A town, a district and a city label can overlap geographically. The eight comparisons in **civil-workplace-indices.csv** refer to exact labels within a year.
* **civil-sex-eligibility.csv** covers [Hunan](https://www.hxw.gov.cn/content/2026/01/13/14851200.html?moban=zzzt) in 2020–26, Hainan in 2025–26 and Yunnan in 2026. Filter level to all to use one row per province-year. Men eligible by this condition equal unrestricted plus men-only places. Women eligible equal unrestricted plus women-only places. The gap in percentage points is 100 × (men-only − women-only) / planned places. Unrestricted places enter both eligibility sets and enter the total once. Additional requirements still apply. No individual sex or other personal characteristic was inferred.
* 湖南、海南、云南共十份职位表明确列出性别要求。按名额计算，男女均可报考的名额同时计入两组。地区汇总和全省合计不可重复相加。新疆保留表内工作地名称。贵州为考区，海南为所属地区，重庆含区县及原表所列功能区。各地区分组不宜直接横向排名。

### Rebuild and verification

Install requirements-archive.txt and the Poppler command line utilities. Run the refresh_regional command above with a separate local cache. The importer uses the 88 university files in **school-inputs.json** and 52 government workbooks in **regional-inputs.json**. The optional fetch flag checks source rules before requesting missing inputs. Supplying a populated cache without that flag allows an offline rebuild. A change in a reviewed file or a total stops the rebuild for review. New years need source review before inclusion. The importer writes only aggregate JSON locally. It has no publication or upload step.


## Historical supplement · 历史补录

* **gaokao-score-coverage.csv** contains all 31 province rows per season, including empty regions. **gaokao-score-bands.csv** retains published intervals and the source on every row. Guangdong 2010 excludes policy points and groups marks in bands. Hubei 2016 reports separate arts and science tables. The four Shanghai 2017–20 files from the municipal examination authority replace the earlier mirrored tables and stop at the last published threshold. The wider single-source archive stays outside this package.
* **historical-inputs.json** identifies the additional provincial schedules and graduate enrolment reports. Hubei 2022 has a separate ten-position extract. Its identifiers all occur in the full schedules, so it contributes no extra places. Jiangsu 2027 has 7,843 places across 13 municipal sheets plus 69 provincial and 237 vertically managed positions. The latter two groups stay outside the city calculation. The [provincial announcement](https://jshrss.jiangsu.gov.cn/art/2026/10/30/art_93733_11852194.html) gives the same total of 8,149.
* **MAJORS.md** explains the matched pairs, source populations and exclusions. The summary files omit individual records and use separate denominators for applications, exam-route offers and total intake.

高考仅按公布区间计算位次，未公布的分数留空。2010 年广东表不含政策性加分。公考按计划人数计算学历要求，2022 年湖北排除与全表重复的 10 个职位，2027 年江苏的省级机关及垂管单位共 306 人计入全省合计，不摊入 13 市。考研区分报名、实际录取、拟录取名单与有明确录取结果的样本。
