# Provincial allocations and inequality · 高考分省计划与不平等

Source and coverage notes. 数据来源与覆盖范围。省级投档资料始于 2007 年。2010–2025 年省际计划覆盖不连续，缺测不补零。按招生计划表所列生源省份归类，不能将学校所在地的招生人数当成本地考生的录取人数。

## Coverage

The numbers below are **province-level tables with usable counts**, out of 31. The first-batch column is a subset of the plans. A table can still lack particular schools, routes or programmes. Counts for different measures cannot be added together.

| Year 年份 | Plans 分省计划 | Explicit first batch 其中本科一批 | Reported admissions 汇编录取数 |
|---|---:|---:|---:|
|2010|1|1|0|
|2011|2|2|0|
|2012|2|2|0|
|2013|2|2|0|
|2014|2|2|0|
|2015|2|2|0|
|2016|2|2|0|
|2017|16|13|0|
|2018|7|5|0|
|2019|22|16|0|
|2020|22|13|0|
|2021|23|12|0|
|2022|31|16|15|
|2023|15|5|7|
|2024|14|3|6|
|2025|23|2|3|

2022 年的计划表覆盖 31 个省区市，各地可用的 211 院校为 98–111 所。按教育部历史名单，985 共 39 所，211 共 112 个条目，含 985。非 985 的 211 共 73 个条目。中央音乐学院留在名单中，未核实分省计划，人数留空。一本是招生批次，选取有明确标记的记录，不能据此给院校永久分类。本表只在所选 985 或 211 范围内统计一本。陕西另附所有列出的学校。

The historical Ministry [985 list](https://www.moe.gov.cn/srcsite/A22/s7065/200612/t20061206_128833.html) is nested in the [211 list](https://www.moe.gov.cn/srcsite/A22/s7065/200512/t20051223_82762.html). The inclusive group counts each entry once. Ministry entries can group multiple campuses or institutions. Reviewed aliases include renamed military universities, medical schools and separate campuses. Independent colleges do not inherit a designation by name prefix. For the Central Conservatory of Music, see its [national selection prospectus](https://liuxue.ccom.edu.cn/uploads/attached/file/20260113/E113895183690720.pdf#page=8). Its rules there do not establish historical provincial counts.

2010 contains only Henan, so there is no interprovincial index. In 2011–15 the comparison is restricted to Henan and Guangdong. In 2016 it covers Shandong and Guangdong. The releases have different conventions. The historical 211 roster is applied retrospectively. The counts cannot be extrapolated to all China.

2010 年仅河南省，不计算省际差异。2011–2015 年比河南与广东，2016 年比广东与山东。2017 和 2018 年新增广东一本和山东普通批计划，替代原先未通过核验的表格。选定年份后请先核对覆盖情况。早期数据不代表全国。

## Files

- **province-school-2010-2025.csv** contains 55,552 combinations of year, province and university. There are 19,922 observed plan counts, 10,305 first-batch subtotals and 3,267 retained reported admission counts. Empty counts are unknown. An incomplete programme flag means a known subtotal. Reported admissions come from the secondary archive's admit_count field and may refer to different channels or stages. Do not infer unfilled seats by subtracting the two series.
- **allocation-coverage.csv** contains source links, status and both population references by year, province and measure. An absent table has no input file. A file with no usable counts is marked no-counts. No-first indicates insufficient separate first-batch reporting. Other exclusions include year-conflict, no-batch, partial and overlap.
- **university-indices.csv** gives each school’s annual weighted Gini and D using same-year graduates through 2013 and the prior final-year cohort afterwards. Check the reporting province list before comparing universities. Both indices are blank when fewer than two provinces report.
- **allocation-indices.csv** gives annual results for all three university groups with available and matched panels. Select a university, two years or an interval in the dashboard for a custom CSV. Each row gives a provincial result. Count the common Gini and D only once per comparison. Matched exports include the years and school names separated by vertical bars.
- **shaanxi-first-batch-2018-2024.csv** lists 4,030 school and track rows across all designations. Read school codes as text. The 3,160 rows for 2018–23 give simulated plans and file transfers. The 870 rows in 2024 give filing-stage figures. Neither stage establishes final admissions.
- The other CSVs document independent studies. See OPPORTUNITY.md in the project or README.md in the data archive. Do not append study totals to these annual series.

## Additional evidence

These sources overlap the annual school grid. Keep them separate when adding counts.

- **province-filings-2007-2026.csv** contains 38,161 school code and subject-track observations in 41 releases for Henan, Guangdong, Zhejiang and Shandong. The [research extension](RESEARCH.md) adds Zhejiang first-section data and 2026 Shandong rank ranges outside the plan comparison. Retain leading zeros in codes. Multiple school codes, subgroups and subject tracks can occur. There are 22,756 observed forwarded counts. An empty count indicates that the source did not publish it unambiguously. The selected Guangdong releases in 2007 and 2009 and the priority threshold in 2018 are excluded from comparative indices. See the [2007 selected table](https://gzzk.gz.gov.cn/gkck/gkckxx/wjtz/content/post_5082821.html), [Henan 2010](https://gaokao.haedu.cn/517/537/539/2010/0717/90733.html), [Guangdong 2014](https://gzzk.gz.gov.cn/zwgk/zwdt/content/post_5148783.html) and [Shandong 2018](https://www.sdzk.cn/NewsInfo.aspx?NewsID=4331). From 2020 Shandong first-choice programmes are summed by school code. Its 2021–25 workbooks give the filing plan without a forwarded count. The source URL column identifies every release, including secondary historical reproductions.
- **university-reports-2013-2023.csv** contains 369 pairs of plan and admission columns from 13 releases by five universities. Compare only within one report, using the listed provinces and same-year regular graduates. Xi’an Aeronautical University covers regular routes. North China University of Water Resources and Electric Power uses the first or merged undergraduate table outside Henan. Xi’an Jiaotong-Liverpool University includes the listed comprehensive evaluations. The [2016 Hainan University first-batch table](https://bkzs.hainanu.edu.cn/info/1006/1536.htm) sums to 6,246 plans and 6,350 final admissions. [Soochow University’s 2018–19 report](https://www.suda.edu.cn/ewebeditor/uploadfile/20191224161640278.pdf#page=10) gives 6,256 plans in Table 1.2 and 6,674 approved in its narrative. Use 2018 graduates as a reference for this academic year. Avoid interpreting the gap between that table and 6,690 admissions as additional offers against an identical plan.
- **additional-university-labels.csv** stores 159,591 observations for 4,786 additional source labels. There are 134,067 plan and 25,524 reported admission observations. The number of labels is not a count of distinct universities. The index keeps qualified names distinct after normalizing whitespace and character width. Unrecognized variants of historical institutions can appear. Coverage depends on exact labels and may change at renaming. The broad series uses accepted Compass tables, with priority given to reviewed provincial tables for Shandong and Shaanxi. Fujian’s separately extracted school subtotals cover the historical roster only. Partial flags indicate additional missing rows. Negative integers in the compact internal index encode partial counts and are decoded to positive values and flags before analysis. The directory CSV includes all channels for the label, including flagged simulations, regardless of the display filter.
- **programme-sources.csv** covers 218 separate programme files. 149 had no usable counts for the historical roster. Three were withheld for year conflicts. **programme-checks.csv** contains 4,038 eligible programme sums. Among them are 2,717 matching school totals, 906 incomplete comparisons, 411 with no admitted school-level total available for comparison, and four differences. Each difference equals one exact repeated row. They concern 陕西师范大学 in Inner Mongolia and 同济大学、南京航空航天大学、山东大学 in Tianjin in 2022. Both source measurements are preserved here. The four school figures are withheld from the annual panel. Programme data are a consistency check within the compilation and are never added to school totals.

新增的省份投档资料、院校报告和其他校名索引与历年表有重叠，不能直接相加。投档、录取、报到应分别理解。其他院校的 4,786 个源表名称可能含同一学校的多个校区与项目。专业汇总表用于核对，不计入院校总数。四条受重复行影响的记录已从排名中剔除，原值和专业小计均保留在核对表内。

## Interpreting a comparison

The default population from 2014 is the previous year's final-year regular high school students, verified against Ministry grade totals. Same-year graduates are available through 2024 and are the only reference for 2010–13. See the National Bureau of Statistics yearbook tables for [2010](https://www.stats.gov.cn/sj/ndsj/2011/html/U2031C.HTM), [2011](https://www.stats.gov.cn/sj/ndsj/2012/html/U2033C.HTM) and [2012](https://www.stats.gov.cn/sj/ndsj/2013/html/Z2032C.xls). Earlier years cannot be compared to 2025 on a common reference. Both are school-location proxies. Repeat applicants, vocational education, movement between provinces and different recruitment routes prevent interpreting places per 10,000 as an admission probability.

For each included province let s be its proportion of observed places and w its proportion of the reference population. Representation is s/w, and the proportional gap in places is total places times (s − w). D is half the sum of |s − w|. D times total places is the equivalent number of places to shift for proportional shares, allowing fractions. The weighted Gini is the sum over ordered pairs of provinces of the absolute difference in places per person multiplied by their two population weights, divided by twice the pooled rate. Indices require at least two provinces. They quantify inequality relative to this benchmark and do not demonstrate discriminatory treatment.

The single-year default uses observed counts. For a matched comparison, retain provinces with usable data in each selected year, then retain universities with positive, unflagged counts in every included province and year. The interval control uses every year between its endpoints, so its panel may differ from a two-year comparison. Provinces without a recorded allocation may include real zeros. Dropping them can affect the size and direction of the apparent disparity. Batch scope may change even in a fixed panel. The annual province bars display each year's available schools.

上年普高高三在校生和当年普高毕业生均为参照人群，无法涵盖所有报考人员。代表比为名额份额除以参照人群份额，1 表示两者相同。差异指数 D 为各省份额差绝对值之和的一半。加权基尼系数按参照人群规模加权，比较各省人均名额。两者为零时表示按参照人数等比例分配。指标不能直接证明歧视或个体录取概率差异。两年对照只匹配所选两年，区间比较要求每一年都有共同院校和省份。即使固定样本，批次和专业范围也可能变化。

## Source review and refresh

The principal source is [Gaokao Compass](https://www.modelscope.cn/datasets/choucisan/Gaokao-Compass-11M) by choucisan, a secondary compilation. See GaokaoCompass-LICENSE.txt. The private cache includes 227 plan and 227 school-admission files, with SHA-256 values in data/allocation-inputs.json. Programme totals exclude blank batches and identifiable vocational, arts and sports categories. Exact repeated rows count once. Blank or zero entries supply no verified seats. The importer flags schools with missing regular programme counts, exempting certain special-only batches.

The following conservative thresholds are project choices. Retain tables with counts for at least 85 historical 211 entries and at most 20 schools flagged for missing counts. Withhold first-batch breakdowns below 70 entries in the main compilation. Reject plan tables when more than 5% of usable rows appear in pairs of short and expanded programme names with matching school, batch, track and count. This affects much of 2018. Remaining labels can still overlap. Explicit exceptions in scripts/allocations.py exclude conflicting years, incomplete records and missing batch labels.

Supplemental records replace a provincial plan series without adding it twice. These include the [Shandong workbooks](https://github.com/ZhixinZhang-12/ShandongGaokao-admin-data/tree/ee32fc3e313d445ac31473a10f64b17a423e341a) for 2023–24, filtered and aggregated here under the accompanying Apache 2.0 notice, [Fujian authority books](https://www.eeafj.cn/gkptgkgsgg/20220624/12099.html) for 2021–24 and [Shaanxi authority tables](https://www.sneac.com/2022/2022YBZS-WS.html) for 2018–24. Fujian uses school subtotals on undergraduate pages. Shaanxi covers the first batch only. The dashboard can exclude the preliminary 2018–23 Shaanxi plans. The coverage CSV supplies the year-specific links.

陕西 2018–2023 年为本科一批模拟计划，2024 年为本科一批投档阶段计划。可勾选排除模拟计划。模拟投档、正式投档均不能替代最终录取。2018 年多省源表中专业简称与全称疑似重复，暂不纳入。空白表示缺测或未通过核查。

From the repository root after installing requirements-archive.txt and Poppler, run these commands against a private directory outside the repository.

```sh
python3 -m scripts.allocations /path/to/cache --fetch
python3 -m scripts.archive_refresh /path/to/cache /path/to/release-cache --fetch
python3 -m unittest discover -s tests
npm test
npm run build
node scripts/export-opportunity.mjs /path/to/private-export
```

Omit --fetch for an offline rebuild. The importer reads the manifest paths and hs2016.html through hs2024.html. It stops on changed file hashes. Review revisions and new releases before changing the manifest. This large archive refresh runs separately from the scheduled official statistics crawler.

The reviewed supplements are already included. To re-extract them, install openpyxl and run python3 -m scripts.allocation_supplements /path/to/cache before building the archive. Supply sd2023.xlsx and sd2024.xlsx, and use Poppler pdftotext -bbox on the Fujian PDFs with the XML names and page limits in BOOKS. Review the school subtotal audit by page. Use UTF-8 Shaanxi tables with paired .html and .url files named sn2018WS and sn2018LG and similarly for 2019, 2022 and 2023. The 2020 and 2021 pairs use sn20w, sn20l, sn21w and sn21l. The 2024 table comes from data/intakes.json. Keep source files outside the exported archive.


The second command rebuilds three additional tables from the core archive, the programme CSVs beside it and the separate historical release cache. The two manifests data/historical-inputs.json and data/programme-inputs.json record reviewed SHA-256 digests. The importer checks cached files, downloads missing entries only when --fetch is supplied, and uses pdftotext -layout for PDF tables. Hash or access failures stop the refresh. Archived links may change. The offline build uses reviewed aggregate JSON and needs no web requests. Release-specific publication rights still require review before public distribution.
