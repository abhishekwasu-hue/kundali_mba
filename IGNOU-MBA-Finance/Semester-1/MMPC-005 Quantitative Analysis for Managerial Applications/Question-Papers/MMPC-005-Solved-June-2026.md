# MMPC-005: Quantitative Analysis for Managerial Applications
## Solved Question Paper – Term-End Examination, June 2026

**Time:** 3 Hours | **Maximum Marks:** 100 (Weightage 70%)

**Note:** Section A has six questions of 15 marks each; attempt any four. Section B is compulsory (40 marks); attempt both questions. Calculators are allowed.

> All six Section-A questions are solved below so the student can choose. Every number in the numericals has been re-checked. Each answer is written in simple words, with a table or diagram you can redraw in the exam, a real-life example and a conclusion.

---

# SECTION A

## Q1. Discuss the validity of the statement: "A secondary source is not as reliable as a primary source". Also discuss the various sources of secondary data. Point out the precautions to be taken while using such data.

### Introduction
**Primary data** is data that the investigator collects first-hand, for the study in hand. **Secondary data** is data that someone else collected for another purpose, and we now reuse it. The line between them is thin: the Census is **primary** for the Registrar General but **secondary** for a marketing student who uses it.

| Point | Primary data | Secondary data |
|---|---|---|
| Collected by | The investigator | Some other agency |
| Purpose | Fits the present study | Collected for another purpose |
| Cost and time | High | Low |
| Control over method | Full | None |
| Example | Own customer survey | RBI bulletin, Census tables |

*Table: Primary vs secondary data (draw as a two-column comparison in the exam)*

### Is the statement valid?
The statement is **broadly true, but not always true**.

**Why secondary data is often less reliable**
1. **Different purpose** – its definitions, coverage and units may not match our needs.
2. **No control** – we cannot see hidden bias, a weak sample or calculation errors.
3. **Out of date** – it may relate to another period or another region.
4. **Already summarised** – the detail we need may have been lost.

**Why the statement is not always true**
1. **Reputed agencies** such as the **Census of India**, **NSO (formerly NSSO)** and the **RBI** use trained staff and scientific sampling. Their data is often better than a small, hurried personal survey.
2. **Internal records** – payroll, cash book, stock register – are authentic and cheap.
3. A **badly designed questionnaire** gives poor primary data.

So reliability depends on **who collected the data, how, and why** — not on the label "primary" or "secondary".

### Sources of secondary data

```mermaid
flowchart TD
    A["Secondary data"] --> B["Published sources"]
    A --> C["Unpublished sources"]
    B --> D["National: Census, NSO, RBI, Labour Bureau"]
    B --> E["International: UN, IMF, World Bank, ILO, WHO"]
    B --> F["Others: committee reports, trade bodies, journals, annual reports, newspapers"]
    C --> G["Internal records: payroll, cash book, stock registers"]
    C --> H["Records of researchers and trade bodies"]
```
*Figure: Sources of secondary data (draw this as a simple tree in the exam)*

- **Published – national:** CSO/NSO, NSSO, Registrar General and Census Commissioner, Labour Bureau, RBI, FICCI, ICAR, and business papers like *The Economic Times*.
- **Published – international:** UNO, WHO, ILO, IMF, World Bank.
- **Unpublished:** internal files of government and private bodies. They are **authentic and cheap**, but access is often hard.

### Precautions while using secondary data
Never accept secondary data at face value. Test it on three points:

| Test | Question to ask | Simple illustration |
|---|---|---|
| **Suitability** | Do purpose, scope, definitions and units match? | "Income" may be family or individual, monthly or yearly |
| **Reliability** | Was the agency unbiased and competent? Was the sample fair? | A trade body's survey may favour its members |
| **Adequacy** | Does it cover the full area, period and detail? | Data for one state cannot speak for all India |

*Table: The three tests for secondary data*

Also check the **time period**, the **accuracy level** and any **change in definitions or base year** over time.

> **Example:** In January 2015, India's CSO changed the GDP **base year** from 2004-05 to 2011-12 and also changed the method (MoSPI press release, 2015). Growth figures from the old and new series are therefore not directly comparable. A student who joins the two series without noticing this would draw wrong conclusions — a classic secondary-data trap.

### Conclusion
Secondary data is not unreliable by nature; it becomes unreliable when used without checking. If it passes the tests of **suitability, reliability and adequacy**, it saves time and money. If it fails, the investigator should collect primary data.

*Source: Block 1, Unit 1 – Collection of Data (Sections 1.2, 1.7, 1.8)*

---

## Q2. What do you understand by measuring variability? Discuss the importance of measuring variability for managerial decision-making.

### Introduction
An **average** gives one typical value, but it hides how the data is spread. **Variability (dispersion)** means the **spread or scatter of values around the central value**. Measuring it tells us how far the average can be trusted.

### The idea in one table
The IGNOU book gives daily sales of three firms. All have the **same mean**, but very different spread. (Range is from the book; SD and CV are worked out here.)

| Day | Firm A (₹) | Firm B (₹) | Firm C (₹) |
|---|---|---|---|
| 1 | 5000 | 5050 | 4900 |
| 2 | 5000 | 5025 | 3100 |
| 3 | 5000 | 4950 | 2200 |
| 4 | 5000 | 4835 | 1800 |
| 5 | 5000 | 5140 | 13000 |
| **Mean** | **5000** | **5000** | **5000** |
| Range | 0 | 305 | 11,200 |
| Standard deviation (σ) | 0 | 102.4 | 4,140 |
| **CV = σ/x̄ × 100** | **0%** | **2.05%** | **82.8%** |

*Table: Same average, very different risk*

Firm A has no variation, Firm B very little, Firm C a great deal. The mean alone cannot show this.

### Measures of variation

```mermaid
flowchart TD
    A["Measures of variation"] --> B["Absolute: in units of data"]
    A --> C["Relative: unit-free, for comparison"]
    B --> D["Range"]
    B --> E["Quartile deviation"]
    B --> F["Mean deviation"]
    B --> G["Standard deviation"]
    C --> H["Coefficient of range, QD, MD"]
    C --> I["Coefficient of variation"]
```
*Figure: Absolute and relative measures (draw this as a simple tree in the exam)*

A good measure is **rigidly defined**, easy to compute, **based on all values**, fit for **further algebra** and little affected by extreme values. The **standard deviation** meets most of these, so it is the most used.

> **Formula:** CV = (σ / x̄) × 100. The **lower** the CV, the **more consistent** the series.

### Importance for managerial decision-making
1. **Reliability of the average** – small spread means the mean is a safe basis. Planning output on mean demand is safe for Firm A, risky for Firm C.
2. **Quality control** – control charts use **±3σ limits** to judge whether a process is in control.
3. **Comparing consistency** – **CV** compares two salesmen, two plants or two funds with different averages.
4. **Risk in finance** – the **SD of returns** is the basic measure of risk; used in portfolio choice and the **Sharpe ratio**.
5. **Base for inference** – sampling, estimation, testing, correlation and regression all rest on variability.
6. **Inventory and staffing** – **safety stock** depends on how much demand and lead time vary; bank counters are staffed for peaks, not averages.
7. **Wage and income policy** – spread of wages shows inequality and guides HR policy.

> **Data point:** India's monetary policy itself targets variability. Under the flexible inflation-targeting framework (RBI Act amended 2016), the RBI must keep CPI inflation at **4%** within a band of **±2%** (RBI / Government of India notification, 2016). The band is a tolerance for spread around the target, not just the average.

### Conclusion
The average tells us **where** the data is centred. Variability tells us **how much we can trust it** and **how much risk** we carry. A good manager always reads the mean and the dispersion together before deciding.

*Source: Block 1, Unit 4 – Measures of Variation and Skewness (Sections 4.1–4.4, 4.8, 4.9)*

---

## Q3. The means of two large samples of sizes 1000 and 2000 are 67.5 and 68.0 respectively. Test the equality of the means of the two samples, each with a standard deviation of 2.5. (Tabulated value of the test statistic at the required level = 1.96.)

### Introduction
This is a **Z-test for the difference between two means** of **large, independent samples**. We check whether a gap of 0.5 is real or just sampling chance.

### Given

| Sample | Size (n) | Mean (x̄) | SD (σ) |
|---|---|---|---|
| 1 | 1000 | 67.5 | 2.5 |
| 2 | 2000 | 68.0 | 2.5 |

Level of significance **5%** (two-tailed); **Z table = 1.96**.

### Steps of the test

```mermaid
flowchart LR
    A["Set H0 and H1"] --> B["Find standard error"]
    B --> C["Compute Z"]
    C --> D["Compare with 1.96"]
    D --> E["Accept or reject H0"]
```
*Figure: Five steps of a hypothesis test (draw this as a simple box diagram in the exam)*

**Step 1 – Hypotheses**
- **H₀:** μ₁ = μ₂ (no real difference)
- **H₁:** μ₁ ≠ μ₂ (two-tailed)

**Step 2 – Standard error of the difference**

> **Formula:** SE(x̄₁ − x̄₂) = √(σ₁²/n₁ + σ₂²/n₂)

| Term | Working | Value |
|---|---|---|
| σ₁²/n₁ | 6.25 ÷ 1000 | 0.006250 |
| σ₂²/n₂ | 6.25 ÷ 2000 | 0.003125 |
| Sum | | 0.009375 |
| **SE** | √0.009375 | **0.0968** |

**Step 3 – Test statistic**

> **Formula:** Z = (x̄₁ − x̄₂) / SE

| Item | Value |
|---|---|
| x̄₁ − x̄₂ | 67.5 − 68.0 = −0.5 |
| Z | −0.5 ÷ 0.0968 = **−5.16** |
| \|Z\| calculated | **5.16** |
| Z table (5%) | 1.96 |

**Step 4 – Decision**
|Z| = 5.16 **>** 1.96, so **H₀ is rejected** at the 5% level.

> **Example (hypothetical):** A bank compares the average loan-processing time at two regional hubs using large samples of files. A Z-test like this tells the head office whether one hub is truly slower, or whether the gap is just chance, before it moves staff.

### Conclusion
The gap of 0.5 is more than **five times its standard error**, far too large to be sampling chance. The two samples **do not come from populations with the same mean**; the means **differ significantly**. With large samples, even a small gap can be significant.

**Final answer: Z = −5.16; |Z| > 1.96, so the difference between the means is significant.**

*Source: Block 3, Unit 11 – Testing of Hypotheses (Section 11.6 Testing for Difference between Means – large independent samples)*

---

## Q4. A card is drawn from a pack of 52. What is the probability that it is a diamond or a jack?

### Introduction
This uses the **addition rule** for events that are **not mutually exclusive**. A diamond and a jack can happen together — the **jack of diamonds** — so we must not count it twice.

> **Formula:** P(A or B) = P(A) + P(B) − P(A and B)

### Working
Let **A** = card is a diamond and **B** = card is a jack.

| Event | Favourable cards | Probability |
|---|---|---|
| A (diamond) | 13 | 13/52 |
| B (jack) | 4 | 4/52 |
| A and B (jack of diamonds) | 1 | 1/52 |
| **A or B** | 13 + 4 − 1 = **16** | **16/52 = 4/13** |

P(A ∪ B) = 13/52 + 4/52 − 1/52 = 16/52 = **4/13 ≈ 0.3077**

### Picture of the pack

```mermaid
pie
    "Diamonds other than jack" : 12
    "Jack of diamonds" : 1
    "Other three jacks" : 3
    "Neither diamond nor jack" : 36
```
*Figure: The 52 cards split by our events — 16 are favourable (12 + 1 + 3) — draw as a Venn diagram of two overlapping circles in the exam*

**Check:** 13 diamonds + 3 non-diamond jacks = 16 cards.

> **Example:** The same rule is used in credit risk. If a lender knows the share of borrowers who are "late payers" and the share who are "over-leveraged", the share who are either is the sum **minus** those who are both — otherwise risky borrowers are double-counted.

### Conclusion
**The probability that the card is a diamond or a jack is 4/13 (about 30.8%).** The key step is subtracting the overlap, because the events are not mutually exclusive.

*Source: Block 2, Unit 5 – Basic Concepts of Probability (Section 5.4 Calculating probabilities – addition rule)*

---

## Q5. Assume the mean height of soldiers to be 68.22 inches with a variance of 10.8 (sq.) inches. How many soldiers in a regiment of 1000 would you expect to be over 6 ft tall? Assume a normal distribution. (The area between the mean and the calculated value is 0.3749.)

### Introduction
Heights follow the **normal distribution** — a bell-shaped, symmetric curve. We convert 6 ft into a **Z-score**, read the area, and multiply by 1000.

### Given

| Item | Value |
|---|---|
| Mean μ | 68.22 inches |
| Variance σ² | 10.8 |
| **SD σ = √10.8** | **3.286 inches** |
| 6 ft | 72 inches |
| N | 1000 soldiers |

### Working

> **Formula:** Z = (X − μ) / σ

| Step | Working | Result |
|---|---|---|
| 1. Standardise | (72 − 68.22) ÷ 3.286 = 3.78 ÷ 3.286 | **Z = 1.15** |
| 2. Area mean to Z | given | 0.3749 |
| 3. Area beyond Z | 0.5 − 0.3749 | **0.1251** |
| 4. Expected number | 1000 × 0.1251 | **125.1 ≈ 125** |

```mermaid
pie
    "Up to 6 ft, 875 soldiers" : 875
    "Over 6 ft, 125 soldiers" : 125
```
*Figure: Regiment of 1000 soldiers, expected split — in the exam, draw a bell curve and shade the right tail beyond Z = 1.15*

> **Example:** Garment and footwear makers use the same normal-curve method. They estimate what share of customers fall in each size band, then plan how many pieces of each size to produce, so fewer odd sizes are left unsold.

### Conclusion
About **12.5%** of soldiers lie above 6 ft. **So about 125 soldiers out of 1000 are expected to be taller than 6 feet.** The normal curve lets us turn a mean and SD into a practical head-count.

*Source: Block 2, Unit 7 – Continuous Probability Distributions (Section 7.3 Normal Distribution – probability calculation)*

---

## Q6. Write short notes on any three of the following
(All five are given.)

### (a) Types of classification of data
**Classification** means arranging data into groups by their **similarities**, just as a post office sorts letters by area. It **condenses** data, brings out key features, eases **comparison** and prepares data for **tabulation**.

```mermaid
mindmap
  root(("Classification"))
    Geographical
      State-wise wheat output
    Chronological
      Sales year by year
    Qualitative
      Simple - employed or not
      Manifold - level of education
    Quantitative
      Discrete - number of machines
      Continuous - age, weight
```
*Figure: Four bases of classification*

1. **Geographical** – by place or region.
2. **Chronological** – by time.
3. **Qualitative** – by attributes that cannot be measured; **simple (dichotomous)** or **manifold**.
4. **Quantitative** – by measurable size; the base of the **frequency distribution**.

**Takeaway:** the right classification turns a heap of raw figures into a clear story.

*Source: Block 1, Unit 2 – Presentation of Data (Sections 2.2–2.4)*

### (b) Bayes' Theorem
**Bayes' Theorem** revises **prior probabilities** in the light of **new information**, giving **posterior probabilities**. If A and B are mutually exclusive and exhaustive and C is observed:

> **Formula:** P(A|C) = P(C|A)·P(A) / [P(C|A)·P(A) + P(C|B)·P(B)]

**IGNOU illustration:** a machine is set **correctly** with probability 0.6 and **incorrectly** with 0.4. A correct set-up gives 10% defectives; an incorrect one 60%. The first unit is **defective**.

```mermaid
flowchart LR
    M["Machine set-up"] --> A["Correct, 0.6"]
    M --> B["Incorrect, 0.4"]
    A --> C1["Defective, 0.1 → 0.06"]
    B --> C2["Defective, 0.6 → 0.24"]
```
*Figure: Probability tree — total P(defective) = 0.30*

| Set-up | Prior | P(defective given set-up) | Joint | **Posterior** |
|---|---|---|---|---|
| Correct | 0.6 | 0.1 | 0.06 | 0.06/0.30 = **0.20** |
| Incorrect | 0.4 | 0.6 | 0.24 | 0.24/0.30 = **0.80** |

One defective item cuts the chance of a correct set-up from **0.6 to 0.2**. **Uses:** test marketing, oil exploration with seismic tests, quality control, credit scoring, medical tests.

**Takeaway:** Bayes' theorem is the formula for "learning from evidence".

*Source: Block 2, Unit 5 – Basic Concepts of Probability (Section 5.5)*

### (c) Systematic Sampling
**Systematic sampling** picks **every k-th unit** from a list, where **k = N/n**. Only the **first unit is random**, chosen from the first k units.

```mermaid
flowchart LR
    A["List N units"] --> B["Find k = N/n"]
    B --> C["Random start between 1 and k"]
    C --> D["Take every k-th unit"]
```
*Figure: Steps in systematic sampling*

**Example:** N = 100, n = 10, so k = 10. With a random start of 7, the sample is 7, 17, 27, …, 97.

- **Merits:** very easy and quick; if similar units sit together in the list, it acts like a **proportional stratified sample**.
- **Limitation – periodicity:** if the list repeats in a cycle equal to k, bias is serious. A 1-in-7 sample of daily bank data always picks the **same weekday**.
- With a ranked list, **multiple random starts** reduce the effect of the starting point.

**Takeaway:** simple and efficient, as long as the list has no hidden cycle.

*Source: Block 3, Unit 9 – Sampling Methods (Section 9.4)*

### (d) Chi-square distribution
If Z is a **standard normal** variable, Z² follows a **chi-square (χ²)** distribution with 1 degree of freedom. Sums of independent χ² variables are also χ².

| Feature | Value |
|---|---|
| Parameter | **Degrees of freedom (v)** only |
| Values | Never negative (0 to ∞) |
| Shape | **Positively skewed**; more symmetric as v rises |
| **Mean** | **v** |
| **Variance** | **2v** |

From a normal population, (n − 1)s²/σ² follows χ² with (n − 1) d.f.

> **Formula:** χ² = Σ (O − E)² / E

**Uses:** testing a **population variance**; testing equality of several **proportions**; **goodness of fit** (binomial, Poisson, normal); **independence of attributes** in contingency tables.

**Takeaway:** χ² is the main tool for testing counts and attributes.

*Source: Block 3, Unit 12 – Chi-square Tests (Section 12.1); Unit 10 (Section 10.4)*

### (e) Opinion polls
An **opinion poll** is a **subjective forecasting method**. It gathers views on **consumer tastes**, response to a **new product**, a leader's popularity or likely **election results**.

```mermaid
flowchart LR
    A["Decide information needed"] --> B["Define target population"]
    B --> C["Choose method: interview, questionnaire, meeting"]
    C --> D["Ask short, clear questions"]
    D --> E["Summarise: 80% A, 10% B..."]
```
*Figure: Running an opinion poll*

- The two key choices are the **information sought** and the **target population**.
- Methods: **personal interviews**, mailed **questionnaires**, group meetings, seminars.
- **Sales-force opinion** and **expert opinion** are business forms of polling.
- **Merit:** pools many views and reduces one person's bias. **Limit:** quality depends on sample design and honest replies.

> **Example:** Before Lok Sabha elections, media houses in India publish exit polls and opinion polls. Their mixed record shows how much the result depends on sample design.

**Takeaway:** a well-designed poll is a cheap window into future demand.

*Source: Block 4, Unit 13 – Business Forecasting (Section 13.2)*

---

# SECTION B

## Q7. What is correlation? Mention its properties. Explain the implication of positive and negative correlation. Show, by means of scatter diagrams, the presence of perfect positive, perfect negative and zero correlation.

### Introduction
**Correlation measures the degree and direction of the relationship between two variables** that move naturally, such as advertising and sales, or price and demand. The usual measure is **Karl Pearson's coefficient of correlation (r)**.

> **Formula:** r = Σ(X − X̄)(Y − Ȳ) / (n·σₓ·σᵧ) = Σxy / √(Σx² · Σy²)

The top part divided by n is the **covariance** of X and Y.

### Properties of r
1. **Range** – always between **−1 and +1**.
2. **Pure number** – no units, so different units can be compared.
3. **Independent of origin and scale** – subtracting or dividing by a constant does not change r (why short-cut methods work).
4. **Symmetric** – rₓᵧ = rᵧₓ.
5. **Geometric mean of regression coefficients** – r = ±√(bᵧₓ · bₓᵧ).
6. **r² (coefficient of determination)** – share of variation in Y explained by X.
7. **Linear only** – r = 0 means no *straight-line* link; a curved link may still exist.
8. **Not causation** – a high r may be chance or due to a third factor.
9. **Significance test** – t = r√(n − 2) / √(1 − r²) with (n − 2) d.f.

### Implication of positive and negative correlation

| Feature | Positive correlation | Negative correlation |
|---|---|---|
| Value of r | 0 < r ≤ +1 | −1 ≤ r < 0 |
| Direction | Both move the **same way** | They move in **opposite ways** |
| Examples | Ad spend and sales; income and consumption | Price and demand; interest rate and bond price |
| Manager's reading | Raising X should raise Y | Raising X will tend to lower Y |

*Table: Positive vs negative correlation*

**Strength:** |r| near 1 = strong; around 0.5 = moderate; near 0 = weak or none.

### Scatter diagrams

```mermaid
quadrantChart
    title Perfect positive correlation, r = +1
    x-axis Low X --> High X
    y-axis Low Y --> High Y
    P1: [0.1, 0.1]
    P2: [0.3, 0.3]
    P3: [0.5, 0.5]
    P4: [0.7, 0.7]
    P5: [0.9, 0.9]
```
*Figure (i): All points lie on a straight line rising to the right*

```mermaid
quadrantChart
    title Perfect negative correlation, r = -1
    x-axis Low X --> High X
    y-axis Low Y --> High Y
    P1: [0.1, 0.9]
    P2: [0.3, 0.7]
    P3: [0.5, 0.5]
    P4: [0.7, 0.3]
    P5: [0.9, 0.1]
```
*Figure (ii): All points lie on a straight line falling to the right*

```mermaid
quadrantChart
    title Zero correlation, r = 0
    x-axis Low X --> High X
    y-axis Low Y --> High Y
    P1: [0.1, 0.7]
    P2: [0.2, 0.2]
    P3: [0.35, 0.85]
    P4: [0.45, 0.4]
    P5: [0.6, 0.15]
    P6: [0.65, 0.75]
    P7: [0.8, 0.5]
    P8: [0.9, 0.25]
```
*Figure (iii): Points scattered with no trend; no line fits them*

In the exam, draw three small X–Y graphs side by side. The closer the dots hug a line, the higher |r|.

> **Example:** India's two main stock indices, the **Nifty 50** (NSE) and the **Sensex** (BSE), track large, overlapping sets of companies. Their daily movements show a correlation very close to **+1**. On the other hand, when the RBI raises interest rates, **bond prices fall** — a clear negative relationship.

### Conclusion
Correlation tells a manager **whether** two variables move together, **in which direction** and **how strongly**. It does not prove cause and effect. It is the first step before **regression**, which then estimates the exact relationship for forecasting.

*Source: Block 4, Unit 14 – Correlation (Sections 14.1, 14.2, 14.3); Unit 15 – Regression*

---

## Q8. In trying to evaluate the effectiveness of its advertisement campaign, a firm compiled the following information. Calculate the regression equation of sales on advertisement expenditure. Estimate the probable sales when advertisement expenditure is ₹60 thousand.

| Year | Ad. expenditure X (₹ '000) | Sales Y (₹ lakh) |
|---|---|---|
| 2015 | 12 | 5.0 |
| 2016 | 15 | 5.6 |
| 2017 | 15 | 5.8 |
| 2018 | 23 | 7.0 |
| 2019 | 24 | 7.2 |
| 2020 | 38 | 8.8 |
| 2021 | 42 | 9.2 |
| 2022 | 48 | 9.5 |

### Introduction
**Regression** estimates the average change in one variable (**sales, Y**) for a unit change in another (**advertising, X**). We fit the line of **Y on X** by the **least-squares method**.

> **Formula:** Ŷ = a + bX, where b = [nΣXY − ΣXΣY] / [nΣX² − (ΣX)²] and a = Ȳ − bX̄

### Step 1: Calculation table

| X | Y | X² | XY |
|---|---|---|---|
| 12 | 5.0 | 144 | 60.0 |
| 15 | 5.6 | 225 | 84.0 |
| 15 | 5.8 | 225 | 87.0 |
| 23 | 7.0 | 529 | 161.0 |
| 24 | 7.2 | 576 | 172.8 |
| 38 | 8.8 | 1444 | 334.4 |
| 42 | 9.2 | 1764 | 386.4 |
| 48 | 9.5 | 2304 | 456.0 |
| **ΣX = 217** | **ΣY = 58.1** | **ΣX² = 7211** | **ΣXY = 1741.6** |

n = 8; **X̄ = 217/8 = 27.125**; **Ȳ = 58.1/8 = 7.2625**

### Step 2: Slope b and intercept a

| Item | Working | Value |
|---|---|---|
| Numerator | 8 × 1741.6 − 217 × 58.1 = 13,932.8 − 12,607.7 | 1,325.1 |
| Denominator | 8 × 7211 − 217² = 57,688 − 47,089 | 10,599 |
| **b** | 1,325.1 ÷ 10,599 | **0.1250** |
| **a** | 7.2625 − 0.1250 × 27.125 = 7.2625 − 3.3913 | **3.8713** |

(Check by deviations: Σxy = 165.6375 and Σx² = 1324.875, so b = 0.1250.)

### Step 3: Regression equation of sales on advertising

> **Ŷ = 3.871 + 0.125 X** (Y in ₹ lakh, X in ₹ thousand)

**Meaning:** each extra **₹1,000** of advertising goes with about **₹0.125 lakh (₹12,500)** more sales. With zero advertising, base sales would be about **₹3.87 lakh**.

### Step 4: Estimate for X = 60

Ŷ = 3.871 + 0.125 × 60 = 3.871 + 7.501 = **₹11.37 lakh (approx.)**

### How well does the line fit?

```mermaid
quadrantChart
    title Sales vs ad spend, X scaled to 50 and Y to 10
    x-axis "Ad spend low" --> "Ad spend high"
    y-axis "Sales low" --> "Sales high"
    Y2015: [0.24, 0.50]
    Y2016: [0.30, 0.56]
    Y2017: [0.30, 0.58]
    Y2018: [0.46, 0.70]
    Y2019: [0.48, 0.72]
    Y2020: [0.76, 0.88]
    Y2021: [0.84, 0.92]
    Y2022: [0.96, 0.95]
```
*Figure: Scatter of the eight years — points climb steadily but flatten at the top (draw as a scatter diagram with the fitted line in the exam)*

| X | Actual Y | Fitted Ŷ = 3.871 + 0.125X | Error (Y − Ŷ) |
|---|---|---|---|
| 12 | 5.0 | 5.37 | −0.37 |
| 15 | 5.6 | 5.75 | −0.15 |
| 15 | 5.8 | 5.75 | +0.05 |
| 23 | 7.0 | 6.75 | +0.25 |
| 24 | 7.2 | 6.87 | +0.33 |
| 38 | 8.8 | 8.62 | +0.18 |
| 42 | 9.2 | 9.12 | +0.08 |
| 48 | 9.5 | 9.87 | −0.37 |

*Table: Actual vs fitted sales*

- Correlation **r = 165.6375 / √(1324.875 × 21.2188) ≈ 0.988**, so **r² ≈ 0.976**: about 98% of the variation in sales is explained by advertising.
- X = 60 lies **outside** the observed range (12–48), so the estimate is an **extrapolation**. The negative error at X = 48 hints at **diminishing returns**, so the true figure may be a little lower.

> **Example:** Indian consumer firms such as FMCG companies track "advertising-to-sales" ratios every year in their annual reports. A regression like this helps the marketing team justify the ad budget to the board — and warns them when extra spending stops paying back.

### Conclusion
The regression equation of sales on advertising is **Ŷ = 3.871 + 0.125X**. **Probable sales at ₹60 thousand of advertising ≈ ₹11.37 lakh.** The fit is very strong, but because ₹60 thousand is beyond the data, the manager should treat the figure as a guide and watch for diminishing returns.

*Source: Block 4, Unit 15 – Regression (Sections 15.2 Fitting a straight line, 15.4 Example of calculations); Unit 14 – Correlation*
