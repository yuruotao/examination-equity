# Graduate programme data · 考研分专业数据

The two extracts cover **107 universities**. Fifteen appear in both. A shared institution alone does not make a retest group the denominator of an admissions table. Use `graduate-schools.csv` to see both sets of years side by side. The earlier search register records 145 university domains with results from targeted searches. Broader searches and links found other domains. The register counts unique URLs, including pages that yielded no usable data. Empty counts in it refer to this search round.

共涉及 107 所院校。报录统计与初复试两类均有资料的院校有 15 所，年份和范围未必一致。可先打开 `graduate-schools.csv` 查看每所院校两类数据的年份。搜索记录中的零表示本轮未收录对应资料，不能据此认定该校未公开数据。

The follow-up register `history-search.csv` lists 170 university domains returned in this search. It counts distinct results and downloads separately, including unsuccessful searches for usable tables. Publications linked from an index can appear in the manifests even if a search returned only the index. An empty cell does not establish that an institution has never published a table.

本轮新增 18 份院校年度表、1,207 行报录或人数记录。另有 127 份公示提供 468 个专业组、15,030 对初复试成绩，其中 42 个新增专业组符合录取结果分析条件。新增学校和年份见 `graduate-schools.csv`，各组的来源与口径见原表链接。

## Applications and intake · 硕士分专业报录

* `graduate-programmes.csv` has 27,676 source rows at 55 universities, spanning 252 school-year tables from 2006 to 2027 with gaps. Of these, 190 report both demand and an admission count, 41 have admission counts only and 21 have demand only for the main analysis. Applications, confirmed registrations, attendance, recommendations, first-choice and transfer intake are distinct fields. A school-year can contain missing rows even when it reports both sides. Some units are departments or combined codes. Demand and intake are not necessarily the same population.
* `graduate-coverage.csv` lists sources, notes and the measures allowed for each school-year. `programme-indices.csv` includes 393 comparisons. The weighted Gini and dissimilarity index use the same matched groups for each comparison. An intake-only or demand-only measure gives each programme equal weight and measures size concentration. A missing input never becomes a zero for ranking.
* The earlier archive contributes 5,393 rows across 55 school-years from 57 additional official reports at 13 universities. In [Fudan’s academic tables](https://gsao.fudan.edu.cn/d4/02/c1802a119810/page.htm) and [professional tables](https://gsao.fudan.edu.cn/d4/03/c1802a119811/page.htm) the year ranges overlap. Each track-year is selected once. For 2010 and 2011 only the academic series is retained because professional row sums differ from the published totals. Nanjing Forestry’s 2024 rows sum to 8,373 applications versus 8,353 in the footer. This year contributes intake only. A direction subtotal is counted just once. Shanghai University of Finance and Economics uses some joint attendance cells. The original programme codes remain grouped. [Nanjing University of Posts and Telecommunications](https://yzb.njupt.edu.cn/2021/0809/c7814a201454/page.htm) supplies separate admission totals and [UCASS](https://skdzs.ucass.edu.cn/info/1077/1986.htm) distinguishes first-choice and transfer admissions in 2021.

共收录 55 所院校的 252 份院校年度表，覆盖 2006 至 2027 年间的部分年份。其中 190 份提供需求和录取人数，41 份主要提供录取人数，21 份主要提供需求数据。各表的报考、确认、实考、一志愿及调剂口径不同。人数比可因调剂等因素超过 100%，不代表个人录取概率。复旦大学 2010、2011 年仅使用学术型表，南京林业大学 2024 年不采用有冲突的报考总数。跨专业共用一个实考人数时保留合并组。缺失字段保留为空。

The historical additions include [Central University of Finance and Economics](https://gs.cufe.edu.cn/info/1032/3012.htm) in 2006–14, Southeast University in 2008–10, Shanghai International Studies University in 2008–09, Shenyang Pharmaceutical University in 2010 and 2013, and China University of Petroleum (East China) in 2014–15. For uncoded directions, the source name is the grouping key. Planned places and observed intake are kept separate. At Shenyang, the 2013 programme totals already include the listed directions.

## Written and retest scores · 初试与复试

* `graduate-major-scores.csv` contains **95,337 paired score records** in 3,034 groups from 294 university disclosures at 67 universities. Years are 2014 and 2016–2026. Distinct reports can overlap, so a record count does not count unique people. The unit is a report, programme code and name, department if identified and pair of score columns. A programme can combine directions, study modes or different batches within a report. An unspecified code or department remains blank.
* HTML tables require an identifiable programme, numeric positive scores and unambiguous score columns. PDF layouts are specific to the university. The parser drops unrecognised lines, including some wrapped entries. Whole-university releases such as [Jilin University’s 2026 notice](https://gongkai.jlu.edu.cn/__local/7/89/9A/55738180C25754FFBEA58A590AA_272C2D43_15FAC1.pdf?e=.pdf) therefore yield partial samples. Only groups with five or more pairs are retained. The files have no names, candidate IDs, raw scores or individual joins.
* The score fields retain the university’s scale, which can differ between stages and institutions. Spearman’s rho is the correlation of the two within-group ranks. Ties take their mean rank. For a group of n pairs the mean absolute rank change is 100 × sum of absolute rank differences divided by n(n − 1), in percentile points. It compares the two stage scores, not a final merit ranking.
* **2,310** groups are identified as proposed admission lists and **629** other groups support scores alone. Only **95** groups across **15** universities support paired decision analysis. Both correlations use identical pairs with a known decision, covering 4,694 pairs in total. At least five explicitly positive and five explicitly negative outcomes are required per group. Waitlisted, ambiguous and empty outcomes do not count as unsuccessful. The point-biserial correlation uses the published outcome coded 1 or 0. Small groups are unstable. Published samples and selection rules preclude causal or discrimination claims.
* As a check, [Beijing Foreign Studies University’s 2023 ordinary first-choice release](https://graduate.bfsu.edu.cn/info/1048/2863.htm) lists 88 usable pairs in 新闻与传播 at 国际新闻与传播学院 with 62 positive decisions. The correlations with that decision are 0.2599 for the written score and 0.7285 for the retest. The decision itself can depend on the two scores.

初复试数据涉及 67 所院校、294 份公示，按公示、专业、可识别院系及分数字段分组。共计 95,337 对成绩、3,034 组，覆盖 2014 年及 2016 至 2026 年。专业组至少保留 5 对有效成绩。公示之间可能有重复考生，未跨表识别个人。受跨行、缺考和原表字段限制，统计只覆盖可辨认的部分。两项分数可能采用不同量表。ρ 表示初复试位次的相关性，位次变化为组内平均绝对百分位差。只有 15 校的 95 组满足明确录取和未录取各至少 5 例的条件，两项录取相关系数均使用同一组明确结果。候补、空白不判为未录取。拟录取名单无法提供未录取对照组。相关性不证明存在歧视。

## Rebuild and provenance

The earlier source manifests are `university-sources.json` and `score-sources.json`. The additional releases are pinned in `historical-inputs.json` and `paired-history-inputs.json`. The files list source URLs and SHA-256 checksums. HTML pins use the UTF-8 copy after any necessary transcoding. Install `requirements-archive.txt` and Poppler's `pdftotext`. Run commands at the repository root.

```sh
python -m scripts.university_archive /path/to/aggregate-cache --fetch
python -m scripts.major_scores /path/to/temporary-reviewed-notices
python -m scripts.history_supplement /path/to/temporary-reviewed-notices
node scripts/export-research.mjs /path/to/aggregate-exports
```

The first command checks cached copies and can fetch missing approved aggregate tables. The next two commands read local inputs named by source key with an HTML or PDF extension. They work offline and do not run in CI. Changed documents require review before pins change. Keep individual-level inputs outside the repository and the shared data folder. Retain only the aggregates and source metadata. The score thresholds here apply to the programme view. The separate original-study school samples use their previous rules.

`latest-equity.csv` reproduces the homepage with one row per covered province and exam. Each series uses its own cycle and reference. The 2025 college sample has 23 provinces. The 2024 graduate training locations and 2027 planned national civil service workplaces cover 31 each. Missing provinces are excluded from both shares. Ratios of one indicate proportional representation within that sample. The three indices refer to distinct resources and populations.
