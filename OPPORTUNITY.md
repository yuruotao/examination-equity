# Examination Equity · 高考生源省份与招生机会

Research methods · 研究方法。No individual applicant records. All counts are people or planned places. The applicant province is the province used by the allocation or admission table. It may differ from a person’s residence, school location or hukou.

See [the annual series](ALLOCATIONS.md) for the 2010–25 archive and matched comparisons. 历年分省院校表与固定样本对比详见上述说明。

## Separate studies and earlier files

| File | Coverage | Interpretation |
| --- | --- | --- |
| plans-2023.csv | 32 universities × 31 provinces | Planned places for incoming students from the named province |
| study-2024.csv | 31 provinces | Research estimates of candidates and admissions, with rounded candidate counts |
| intakes-2024.csv | 96 published province and institution pairs | Matched plans and admissions within each institution’s published scope |
| shaanxi-2024.csv | 323 humanities and 547 science entries | First-batch plans and applications forwarded for review in Shaanxi |
| equity.csv | 44 comparisons × 31 provinces | Counts, benchmark shares, ratios and inequality indices |
| sources.json | Source links | Includes the school tables and Ministry population sources |

Open CSVs as UTF-8 and import the Shaanxi code as text to keep leading zeros. Blank school names in equity.csv indicate a group total. The repeated school_sum and printed_summary columns in plans-2023.csv are province totals. Count each once per province. Gini and D repeat within each comparison. Missing source records stay unknown.

### Plans

The [2023 plan compilation](https://www.gk100.com/read_5214655.htm) is secondary. The sample excludes 北京大学、清华大学、复旦大学、上海交通大学、浙江大学、西安交通大学 and 国防科技大学. Its main undergraduate batch sometimes includes early, special and preparatory places. The stated exclusions include 强基、综评、艺术 and 体育. The Shenzhen and main Harbin Institute of Technology columns are combined. Jilin’s school rows sum to 5,004. The source summary says 5,504. Use 5,004 consistently to keep comparisons additive. The 32-school total is 156,065.

The reference is the same year’s regular high school graduates counted by school location. This approximates cohort size. Vocational students, repeat candidates, migration and special channels affect comparability. The 2023 plans cannot be subtracted from a different year’s reported admissions.

### Admission estimates

[黄温瑞，教育研讨 8(4), 2026, Table 1, p. 321](https://www.sciscanpub.com/index/index/show_article/id/9041.html#page=3) reports 2024 totals. The local sources behind this article were not independently verified. The 31 provincial candidate counts sum to 12,667,000. The [official registration figure](https://hudong.moe.gov.cn/jyb_xwfb/xw_zt/moe_357/2024/2024_zt12/mtbd/202406/t20240603_1133631.html) is 13,420,000. The exact reasons for the difference are unknown. The study counts remain unscaled. These results are exploratory.

p985 and all211 represent the article’s reported 985 and 211 figures. only211 subtracts 985 from 211 on the assumption that the cohorts are nested. undergrad covers all undergraduate admits in the study. These groups overlap. Candidate counts, ordinary high school graduates and all reported undergraduate admits offer different benchmarks. The last compares the composition of the admitted cohort.

### Provincial and university records

The four reports cover different programme sets. Compare plan and admitted within each row. The [Beijing–Dublin International College report](https://bdic.bjut.edu.cn/2024nianquanguogeshengzhaoshengluquqingkuanghuizongbiao.pdf) covers one joint college of 北京工业大学. [西安航空学院](https://xxgkw.xaau.edu.cn/__local/3/F6/F0/57F8209FF489559DF91E8884492_68A70ADF_293012.pdf#page=7) covers the regular undergraduate programmes in Table 1-3. [河南城建学院](https://zs.huuc.edu.cn/2024nianwaishengbenkeerpiluquqingkuang.htm) covers the listed batches outside Henan. [福州大学至诚学院](https://zsb.fdzcxy.edu.cn/article/1660.html) covers the listed batches including arts at an independent college.

The Shaanxi authority publishes [humanities](https://www.sneac.com/htm/2024/1BZS-WS.html) and [science](https://www.sneac.com/htm/2024/1BZS-LG.html) tables. Each record retains the original code and track. Several codes may refer to one institution. The 283 distinct names include campuses. Forwarded files can still be rejected. 一本 describes an admission batch specific to province and year. Tier labels use the historical Ministry lists for [985](https://www.moe.gov.cn/srcsite/A22/s7065/200612/t20061206_128833.html) and [211](https://www.moe.gov.cn/srcsite/A22/s7065/200512/t20051223_82762.html) with explicit aliases. In this file 211 excludes 985. Other means no match to either list.

## Calculation

For each province, let x be covered places, n the reference population, s the province’s share of places and w its share of the reference population. Let X be all covered places.

- Places per 10,000 equal 10,000 × x / n.
- The proportional benchmark is X × w. The signed difference is x − X × w.
- Representation R equals s / w. One indicates matching shares.
- Dissimilarity D equals the sum of 0.5 × |s − w| over provinces. This is the fraction of places that would have to change provinces to match the benchmark, allowing fractional places. The dashboard displays D as a percentage and each contribution in percentage points. CSV shares and D use fractions.
- The weighted Gini equals half the sum of wᵢ × wⱼ × |Rᵢ − Rⱼ| over all ordered pairs. The weighted mean of R is one. Both indices are zero at parity.

The equal-per-person benchmark is an explicit analytical choice. These figures describe differences between provinces only. They omit within-province inequality, prior opportunity, applications, subject choices and compensatory policies. They cannot establish individual admission probabilities, discrimination or a fair quota.

## 中文口径

2023 年按生源省份汇总 32 所 985 高校计划，哈工大含深圳校区。吉林逐校合计 5,004，汇总表为 5,504，全站采用前者。普通高中毕业人数仅近似同届规模。2024 年文献表中的考生总数比全国官方报名数少 75.3 万，不按官方总数补齐。单列非 985 的 211 人数时，假设表中 211 含 985。两年数据不能用于计算计划完成率。

四份院校报告仅按同年、同省、同校、同口径对照。缺失代表未知。陕西一本按文史和理工保留原院校代号，投档后仍可能退档。一本是特定年份和省份的录取批次。分类字段 211 已剔除 985。

代表比为名额份额除以参照人群份额。等比例名额为总名额乘以参照份额。名额差为观察值减去等比例名额。差异指数 D 为各省两项份额之差绝对值之和的一半。加权基尼为各省代表比两两差值绝对值的加权平均除以二，权重为两省参照份额的乘积。两项指数均以零表示份额完全一致。以上指标仅衡量省际分配差异，不能据此判断考生个人录取概率或认定歧视。
