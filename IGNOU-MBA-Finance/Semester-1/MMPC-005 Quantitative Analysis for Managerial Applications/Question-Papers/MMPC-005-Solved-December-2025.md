# MMPC-005: Quantitative Analysis for Managerial Applications — Solved Paper, December 2025

*3 hours · 100 marks · Section A: any four of six (15 marks each) · Section B: compulsory, two questions (20 marks each) · calculator allowed · weightage 70%*

## Paper at a glance (या पेपरमध्ये काय विचारले)

| Q | Topic | Unit | Type | Asked in how many papers |
|---|---|---|---|---|
| 1 | Time series: components and models | U16 | Theory | 4 of 10 |
| 2 | Frequency distribution and choice of classes | U2 | Theory | 2 of 10 |
| 3 | Rank correlation | U14 | Numerical | 4 of 10 (this sum 3 of 10) |
| 4 | Median and third quartile | U3 | Numerical | 3 of 10 |
| 5 | Normal distribution, account balances | U7 | Numerical | 6 of 10 (this sum 1 of 10) |
| 6 (a) | Precautions in use of secondary data | U1 | Short note | 2 of 10 |
| 6 (b) | Relative skewness | U4 | Short note | 4 of 10 |
| 6 (c) | Cluster sampling | U9 | Short note | 3 of 10 |
| 6 (d) | Mode | U3 | Short note | 1 of 10 |
| 6 (e) | Two-tailed tests | U11 | Short note | 2 of 10 |
| 7 (Section B) | Forecasting: importance and applications | U13 | Theory | 4 of 10 |
| 8 (Section B) | z test for two means | U11 | Numerical | 2 of 10 |

*Table: Counted from the 10 question papers, December 2021 to June 2026.*

> **परीक्षेत लिहिताना:** Q7 आणि Q8 सक्तीचे आहेत; त्यांसाठी ७० मिनिटे आधीच बाजूला ठेवा. विभाग A मध्ये Q3, Q4 आणि Q5 ही तीन छोटी गणिते आहेत; सूत्रे येत असतील तर ती तिन्ही घ्या आणि चौथा प्रश्न Q1, Q2 किंवा Q6 मधून निवडा. वेळ: प्रश्न निवडणे ५ मिनिटे, १५ गुणांची चार उत्तरे × २५ = १०० मिनिटे, २० गुणांची दोन उत्तरे × ३५ = ७० मिनिटे, तपासणी ५ मिनिटे; एकूण १८० मिनिटे.

## Q1. What do you understand by time series? What are the four major components in a time series analysis? Is the relationship between these four components multiplicative or additive or could be any of them? Give the equations of the relationship. (काळानुसार बदलणाऱ्या आकड्यांतील चार घटक आणि त्यांची दोन सूत्रे) [15 marks]

> **In short:** A time series is a set of values recorded at equal time intervals. Its components are trend, seasonal, cyclical and random. They may be multiplied or added, but business data usually follow the multiplicative model.

### Introduction

Every shop and factory keeps figures by day, month or year. These figures go up and down, but not without order. Time series analysis finds the order in them, so that the future can be estimated.

### Meaning of time series (ठरावीक अंतराने नोंदलेले आकडे)

A **time series** is a set of values of one variable recorded at equal intervals of time. Monthly sales, quarterly production and yearly profit are examples. *Time series analysis* studies how these values depend on each other over time. It is mostly used for short-term forecasting.

### Four components (आकड्यांत मिसळलेल्या चार गोष्टी)

```mermaid
flowchart TD
    A["Time series X"] --> B["Trend T"]
    A --> C["Seasonal S"]
    A --> D["Cyclical C"]
    A --> E["Random R"]
```

*Figure: Four components of a time series (draw this in the exam)*

1. **Trend (T)** (अनेक वर्षांची वाढ किंवा घट). This is the long-term rise or fall over many years. *Example:* the steady rise in demand for mobile data.
2. **Seasonal variation (S)** (दरवर्षी त्याच काळात होणारा बदल). This pattern repeats within a year because of weather, festivals or customs. *Example:* umbrellas in the monsoon and woollens in winter.
3. **Cyclical variation (C)** (तेजी-मंदीमुळे अनेक वर्षांची लाट). These are waves that last more than a year. They come from the business cycle: boom, recession, depression and recovery.
4. **Random variation (R)** (आधी सांगता न येणारे अचानक बदल). These are sudden changes due to strikes, floods or epidemics. They cannot be forecast.

### Relationship between the components (गुणाकार की बेरीज)

It can be **either** of the two. The choice depends on the data.

**(a) Multiplicative model:** X = T × S × C × R

**(b) Additive model:** X = T + S + C + R

Here X is the observed value, and all values belong to the same time t.

| Point | Multiplicative | Additive |
|---|---|---|
| T is in | Original unit, such as ₹ lakh | Original unit |
| S, C and R are | Ratios around 1; S = 1.15 means 15% above normal | Amounts in the same unit; S = +3 lakh |
| Seasonal swing | Grows as the trend grows | Stays the same size |
| Suitable for | Most business data | Steady series with a fixed swing |
| Use in practice | Usual choice | Less common |

*Table: The two models compared (draw this in the exam)*

**How to choose:** Plot the data. If the festival jump becomes bigger every year along with sales, use the multiplicative model. If the jump is of about the same amount every year, use the additive model.

### Example (एकाच महिन्याचे दोन्ही सूत्रांनी उत्तर)

*Hypothetical:* A sweet shop's trend value for October is ₹10 lakh.

| Model | Seasonal | Cyclical | Random | Observed value X |
|---|---|---|---|---|
| Multiplicative | 1.20 | 0.95 | 1.01 | 10 × 1.20 × 0.95 × 1.01 = **₹11.51 lakh** |
| Additive | +2.0 | −0.5 | +0.1 | 10 + 2.0 − 0.5 + 0.1 = **₹11.60 lakh** |

If the trend doubles to ₹20 lakh, the seasonal rise in the first model becomes ₹4 lakh. In the second model it stays at ₹2 lakh. This is the main difference.

### Use in forecasting (घटक वेगळे केल्याचा उपयोग)

In *decomposition* the four parts are separated. A moving average gives T × C. Actual value ÷ moving average gives S × R. Averaging these ratios gives the seasonal index. Then forecast = trend × seasonal index.

### Conclusion

A time series has trend, seasonal, cyclical and random components. They may be joined by multiplication or by addition. For most business data the multiplicative model is suitable, because seasonal changes grow with the size of the business.

> **मराठीत समजून घ्या:** कापडाच्या दुकानाची विक्री पाहा. गाव वाढत आहे म्हणून विक्री दरवर्षी थोडी वाढते, हा कल. दिवाळी आणि लग्नसराईत ती उसळते, हा हंगाम. बाजारात मंदी आली की दोन-तीन वर्षे कमी राहते, हे चक्र. एखाद्या दिवशी पूर आला आणि दुकान बंद राहिले, हा अचानक बदल. दुकान मोठे झाले तशी दिवाळीची वाढही मोठी होत असेल तर गुणाकाराचे सूत्र वापरायचे; वाढ दरवर्षी तेवढीच असेल तर बेरजेचे.

<!-- -->

> **परीक्षेत लिहिताना:** (१) चारही घटकांना प्रत्येकी एक उदाहरण द्या. (२) "multiplicative or additive?" याला स्पष्ट उत्तर द्या: दोन्ही शक्य, पण व्यवसायात बहुतेक वेळा multiplicative. (३) दोन्ही समीकरणे वेगळ्या ओळीत लिहा; गुणाकारात S, C, R हे गुणोत्तर असतात, रुपये नव्हेत.

*📘 Source: Block 4, Unit 16 "Time Series Analysis" — §16.1–16.2*

## Q2. What is a frequency distribution? What are the general guidelines of forming a frequency distribution with particular reference to the choice of class intervals and number of classes? (आकड्यांचे गट किती आणि केवढे ठेवायचे याचे नियम) [15 marks]

> **In short:** A frequency distribution is a table showing how many items fall in each class. Use 5 to 15 classes of simple, equal width, starting at 0, 5, 10 or a multiple.

### Introduction

A long list of raw figures tells us nothing at first sight. When the same figures are put into groups, the pattern becomes clear. This grouped table is a frequency distribution.

### Meaning of frequency distribution (प्रत्येक गटात किती आकडे ते दाखवणारा तक्ता)

A **frequency distribution** arranges data into classes and shows the number of items in each class. The groups are called *classes*. The number of items in a class is its *frequency*. There are two types:

- **Discrete:** each value is listed separately, such as 1, 2, 3 children per family.
- **Continuous:** values are put into class intervals, such as ages 20–30, 30–40.

**Terms to know:**

| Term | Meaning | For class 20–30 |
|---|---|---|
| Class limits (गटाचा सर्वात लहान व मोठा आकडा) | Smallest and largest value of the class | 20 and 30 |
| Class interval (गटाची रुंदी) | Upper limit − lower limit | 10 |
| Mid-point (गटाच्या बरोबर मधला आकडा) | (Lower + upper) ÷ 2 | 25 |

### Guidelines on number of classes (गट किती ठेवायचे)

1. **Take 5 to 15 classes.** Too few classes hide the details. Too many classes do not shorten the data.
2. **Look at the number of observations.** With few items stay near 5 classes. With many items move towards 15.

*Sturges' rule* can be used as a rough guide: number of classes = 1 + 3.322 log N (not in the IGNOU book — addition).

### Guidelines on class intervals (गट केवढे आणि कुठून सुरू करायचे)

3. **Keep simple widths.** Use 5, 10 or 25. Avoid odd widths such as 3, 7 or 19.
4. **Keep equal widths.** Then frequencies can be compared directly. Use unequal widths only when the range is very wide, as in incomes.
5. **Choose a proper starting point.** Start at 0, 5, 10 or a multiple. If the smallest value is 3 and the width is 10, begin with 0–10 and not 3–13.
6. **Find the width from the range.** Approximate width = (Largest value − Smallest value) ÷ Number of classes. For salaries from ₹1,100 to ₹5,900 in 5 classes, (5,900 − 1,100) ÷ 5 = 960. So take ₹1,000.
7. **Every value must fit in one class only.** Two methods are used:
    - *Exclusive method* (वरचे टोक पुढच्या गटात मोजायचे): 20–30, 30–40. The value 30 goes into 30–40.
    - *Inclusive method* (वरचे टोक त्याच गटात मोजायचे): 20–29, 30–39. The value 29 stays in the first class.
8. **Avoid open-end classes**, such as "60 and above", unless a few values are very far from the rest.

### Steps in forming the table (तक्ता करण्याचा क्रम)

```mermaid
flowchart LR
    A["Find range"] --> B["Fix number of classes"]
    B --> C["Fix width"]
    C --> D["Write classes"]
    D --> E["Tally marks"]
    E --> F["Total = N"]
```

*Figure: Steps in forming a frequency distribution (draw this in the exam)*

### Example (पुस्तकातील ५० कर्मचाऱ्यांची वये)

The ages of 50 employees run from 21 to 65. We want 5 classes. Width = (65 − 21) ÷ 5 = 8.8, so we take 10. We start at 20.

| Age (years) | Number of employees |
|---|---|
| 20–30 | 7 |
| 30–40 | 16 |
| 40–50 | 15 |
| 50–60 | 9 |
| 60–70 | 3 |
| **Total** | **50** |

Now one look shows that most employees (31 of 50) are between 30 and 50 years.

### Common mistakes (या चुका टाळा)

| Wrong | Right |
|---|---|
| 25 classes for 40 values | 5 to 7 classes |
| Overlapping classes 10–20, 15–25 | 10–20, 20–30 |
| Width of 7 | Width of 5 or 10 |

### Conclusion

A good frequency distribution has 5 to 15 classes with simple and equal widths. It is the base for charts, averages and measures of variation. If the classes are badly chosen, all later results suffer.

> **मराठीत समजून घ्या:** धान्याच्या दुकानात तांदूळ, डाळ, साखर वेगवेगळ्या डब्यांत ठेवतात, म्हणून लगेच सापडते. दोनच डबे ठेवले तर सगळे मिसळते, आणि शंभर डबे ठेवले तर शोधत बसावे लागते. आकड्यांच्या गटांचेही तसेच आहे: फार थोडे नकोत, फार जास्त नकोत. गट सारख्या आकाराचे असावेत आणि एक वस्तू एकाच डब्यात जावी. सुरुवातही ० किंवा १० अशा सोप्या आकड्यापासून करावी, म्हणजे तक्ता वाचणे सोपे होते.

<!-- -->

> **परीक्षेत लिहिताना:** (१) नियम दोन शीर्षकांखाली लिहा: number of classes आणि class intervals; प्रश्नात तेच विचारले आहे. (२) रुंदी काढण्याचे सूत्र ₹960 → ₹1,000 या आकड्यांसह द्या. (३) एक छोटा वारंवारता तक्ता काढा आणि बेरीज N इतकी येते ते दाखवा.

*📘 Source: Block 1, Unit 2 "Presentation of Data" — §2.5–2.7*

## Q3. Seven methods of imparting business education were ranked by MBA students of two universities as follows. Calculate Rank Correlation Coefficient and interpret the results. (दोन विद्यापीठांतील विद्यार्थ्यांची पसंती किती जुळते) [15 marks]

**Data (as given in the paper):**

| Method of teaching | I | II | III | IV | V | VI | VII |
|---|---|---|---|---|---|---|---|
| Rank by students of Univ. A | 2 | 1 | 5 | 3 | 4 | 7 | 6 |
| Rank by students of Univ. B | 1 | 3 | 2 | 4 | 7 | 5 | 6 |

> **In short:** Σd² = 28 and n = 7, so the rank correlation is +0.50. The two groups of students agree only to a moderate extent.

### Introduction

The students have only given ranks, not marks. For such data we use **Spearman's rank correlation coefficient, rₛ** (दोन क्रमवारी किती जुळतात ते सांगणारा आकडा). It lies between −1 (exactly opposite rankings) and +1 (exactly the same rankings).

### Formula (आधी हे सूत्र लिहा)

**rₛ = 1 − [6 Σd²] ÷ [n (n² − 1)]**

- d = difference between the two ranks of the same method
- n = number of methods ranked = 7

No two methods have the same rank, so no correction for ties (दोघांना एकच जागा मिळणे) is needed.

```mermaid
flowchart LR
    A["Write both ranks"] --> B["Find d"]
    B --> C["Find d²"]
    C --> D["Add d²"]
    D --> E["Apply formula"]
```

*Figure: Order of working (draw this in the exam)*

### Step 1: Working table (d आणि d² चा तक्ता)

| Method | Rank by A (R₁) | Rank by B (R₂) | d = R₁ − R₂ | d² |
|---|---|---|---|---|
| I | 2 | 1 | +1 | 1 |
| II | 1 | 3 | −2 | 4 |
| III | 5 | 2 | +3 | 9 |
| IV | 3 | 4 | −1 | 1 |
| V | 4 | 7 | −3 | 9 |
| VI | 7 | 5 | +2 | 4 |
| VII | 6 | 6 | 0 | 0 |
| **Total** | **28** | **28** | **0** | **28** |

*Check:* Σd must always be 0. Here +1 − 2 + 3 − 1 − 3 + 2 + 0 = 0 ✔

### Step 2: Calculation (सूत्रात आकडे भरणे)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Top part | 6 Σd² | 6 × 28 | 168 |
| 2. Bottom part | n (n² − 1) | 7 × (49 − 1) = 7 × 48 | 336 |
| 3. Ratio | Step 1 ÷ Step 2 | 168 ÷ 336 | 0.50 |
| 4. rₛ | 1 − ratio | 1 − 0.50 | **+0.50** |

**Final answer:** Rank correlation coefficient = **+0.50**.

### Interpretation (या उत्तराचा अर्थ काय)

| Value of rₛ | Meaning |
|---|---|
| +1 | Complete agreement |
| **+0.50 (our result)** | **Moderate agreement** |
| 0 | No relation between the rankings |
| −1 | Complete disagreement |

1. The sign is **plus**, so a method liked in one university tends to be liked in the other also.
2. The size is only **0.50**, so the agreement is moderate and not strong.
3. **Where they agree:** Method VII has rank 6 in both. Methods I and II are among the first three in both.
4. **Where they differ:** Method III is 5th for A but 2nd for B. Method V is 4th for A but 7th for B. Each gives d² = 9. Together they make 18 of the total 28.
5. **Caution:** Only 7 methods are ranked. With so few items, a value of 0.50 may arise by chance.

The caution can be checked by the t test: t = rₛ × √[(n − 2) ÷ (1 − rₛ²)] = 0.5 × √(5 ÷ 0.75) = **1.29**. The table value at 5% for 5 degrees of freedom is 2.571. As 1.29 is smaller, the relation is **not significant** (योगायोगाने येऊ शकणारा).

*Example (hypothetical):* Two judges rank ten singers in a contest. If rₛ is 0.9, their tastes match and the result is fair. If rₛ is near 0, the organiser should call a third judge.

### Conclusion

The rank correlation is +0.50. Students of the two universities agree in part about the best teaching methods. Methods I and II can be used in both places, but Methods III and V need a separate decision in each university.

> **मराठीत समजून घ्या:** गावच्या पाककला स्पर्धेत दोन परीक्षक सात पदार्थांना क्रमांक देतात. दोघांचे क्रमांक अगदी सारखे असतील तर उत्तर +१ येते, अगदी उलटे असतील तर −१. इथे उत्तर अर्धे, म्हणजे ०.५ आले. याचा अर्थ काही पदार्थांबाबत दोघांचे मत जुळते, काहींबाबत नाही. फरकाचा वर्ग करतात, कारण साधी बेरीज घेतली तर अधिक आणि उणे फरक रद्द होऊन नेहमी शून्यच येते.

<!-- -->

> **परीक्षेत लिहिताना:** (१) Σd = 0 ही तपासणी तक्त्याखाली दाखवा. (२) सूत्रातील "1 −" विसरू नका; 168 ÷ 336 हे उत्तर नाही, ते 1 मधून वजा करायचे आहे. (३) अर्थही विचारला आहे: +0.50 म्हणजे मध्यम सहमती, आणि कोणत्या पद्धतींवर मतभेद आहे ते नावासह लिहा.

*📘 Source: Block 4, Unit 14 "Correlation" — §14.4*

## Q4. Find the median and 3rd quartile for the following distribution. (मधला आकडा आणि ७५% आकड्यांची वरची मर्यादा) [15 marks]

**Data (as given in the paper):**

| Class | 50–60 | 60–70 | 70–80 | 80–90 | 90–100 | 100–110 | 110–120 | 120–130 | 130–140 | 140–150 | 150–160 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Frequency | 1 | 4 | 5 | 3 | 5 | 6 | 4 | 6 | 4 | 4 | 2 |

> **In short:** N = 44. The median is 106.67 and the third quartile is 128.33.

### Introduction

The **median** (क्रमाने लावल्यावर बरोबर मधला आकडा) divides arranged data into two equal halves. The **third quartile, Q₃**, is the value below which 75% of the items lie. Both are positional values (रांगेतील जागेवरून ठरणारे आकडे).

### Formulae used (आधी ही सूत्रे लिहा)

| Measure | Position | Formula |
|---|---|---|
| Median | N ÷ 2 | L + [(N/2 − pcf) ÷ f] × i |
| Q₃ | 3N ÷ 4 | L + [(3N/4 − pcf) ÷ f] × i |

- L = lower limit of the class in which the position falls
- pcf = cumulative frequency (वरून खाली वाढत जाणारी बेरीज) of the class before it
- f = frequency of that class, i = class width = 10

```mermaid
flowchart LR
    A["Find c.f."] --> B["Find position"]
    B --> C["Locate class"]
    C --> D["Note L, pcf, f, i"]
    D --> E["Apply formula"]
```

*Figure: Order of working (draw this in the exam)*

### Step 1: Cumulative frequency table (चालू बेरजेचा तक्ता)

| Class | f | c.f. | Remark |
|---|---|---|---|
| 50–60 | 1 | 1 | |
| 60–70 | 4 | 5 | |
| 70–80 | 5 | 10 | |
| 80–90 | 3 | 13 | |
| 90–100 | 5 | 18 | pcf for median |
| **100–110** | **6** | **24** | **Median class** |
| 110–120 | 4 | 28 | pcf for Q₃ |
| **120–130** | **6** | **34** | **Q₃ class** |
| 130–140 | 4 | 38 | |
| 140–150 | 4 | 42 | |
| 150–160 | 2 | 44 | |
| **Total** | **44** | | |

### Step 2: Calculation (दोन्ही आकडे शेजारी-शेजारी)

| Step | Median | Third quartile Q₃ |
|---|---|---|
| 1. Position | 44 ÷ 2 = 22nd item | 3 × 44 ÷ 4 = 33rd item |
| 2. Class (c.f. first reaches it) | 100–110 | 120–130 |
| 3. L, pcf, f, i | 100, 18, 6, 10 | 120, 28, 6, 10 |
| 4. Substitution | 100 + [(22 − 18) ÷ 6] × 10 | 120 + [(33 − 28) ÷ 6] × 10 |
| 5. Working | 100 + 6.67 | 120 + 8.33 |
| 6. Answer | **106.67** | **128.33** |

**Final answer:** Median = **106.67** and Q₃ = **128.33**.

### Check (उत्तर बरोबर आहे का ते पाहणे)

- The last c.f. is 44, equal to N ✔
- The median 106.67 lies inside its class 100–110 ✔
- Q₃ = 128.33 lies inside its class 120–130 and is larger than the median ✔

### What the answers mean (या आकड्यांचा अर्थ)

1. **Median = 106.67.** Half of the items (22 of 44) are below 106.67, and half are above it.
2. **Q₃ = 128.33.** Three-fourths of the items (33 of 44) are below 128.33. Only one-fourth (11 items) are above it.
3. Between the two values, about 106.67 to 128.33, lies the third quarter of the items (11 items).
4. A few very large or very small values do not disturb these measures. So they are preferred for incomes and wages.

*Example (hypothetical):* Suppose the figures are the daily sales (₹ hundred) of 44 shops. The owner wants to reward the top 25% of shops. Q₃ gives the cut-off: every shop with daily sales above ₹12,833 gets the reward.

The same answers can be read from a less-than ogive (चालू बेरजेचा चढता आलेख). Mark 22 and 33 on the Y-axis, go across to the curve and come down to the X-axis.

### Conclusion

The median is 106.67 and the third quartile is 128.33. Together they show the middle point and the upper quarter point of the data. The same formula gives any quartile, decile or percentile when only the position is changed.

> **मराठीत समजून घ्या:** चव्वेचाळीस शेतकऱ्यांना त्यांच्या उत्पन्नाप्रमाणे कमी ते जास्त असे रांगेत उभे केले. बाविसाव्याचे उत्पन्न म्हणजे मध्यगा. तेहतिसाव्याचे उत्पन्न म्हणजे तिसरे चतुर्थक; त्याच्यापुढे फक्त अकरा जण जास्त कमावणारे राहतात. एखाद्या मोठ्या शेतकऱ्याचे उत्पन्न दुप्पट झाले तरी हे दोन्ही आकडे बदलत नाहीत, कारण रांगेतील मधली माणसे तीच राहतात. सरासरी मात्र लगेच वर गेली असती.

<!-- -->

> **परीक्षेत लिहिताना:** (१) c.f. चा पूर्ण तक्ता द्या आणि दोन्ही वर्ग ठळक करा. (२) pcf म्हणजे आधीच्या वर्गाची बेरीज: मध्यगेसाठी 18, Q₃ साठी 28. (३) Q₃ चे स्थान 3N ÷ 4 = 33 आहे, 11 नाही; 11 हे Q₁ चे स्थान आहे.

*📘 Source: Block 1, Unit 3 "Measures of Central Tendency" — §3.7–3.10*

## Q5. The customer accounts of a certain departmental store have an average balance of ₹120 and a standard deviation of ₹40. Assuming that the account balances are normally distributed, what proportion of the accounts is over ₹150? (₹१५० पेक्षा जास्त शिल्लक असलेल्या खात्यांचा वाटा) [15 marks]

**Given in the paper:** The area between the mean and the required value for the calculated statistic is 0.2734.

> **In short:** Z = 0.75, so the proportion above ₹150 is 0.5 − 0.2734 = 0.2266, or about 22.7% of the accounts.

### Introduction

The balances follow the **normal distribution** (सरासरीभोवती घंटेसारखा वक्र). In this curve the area shows probability. The total area is 1, and half of it (0.5) lies on each side of the mean. So the share of accounts above ₹150 is the area to the right of 150.

### Given data (पेपरमध्ये दिलेली माहिती)

| Item | Symbol | Value |
|---|---|---|
| Average balance | μ | ₹120 |
| Standard deviation (आकडे सरासरीपासून साधारण किती दूर पसरले) | σ | ₹40 |
| Required value | X | ₹150 |
| Area from mean to Z | | 0.2734 |

### Formulae used (आधी ही सूत्रे लिहा)

| No. | Formula |
|---|---|
| 1 | Z = (X − μ) ÷ σ |
| 2 | P(X above 150) = 0.5 − area between the mean and Z |

**Z** tells how many standard deviations X is away from the mean. It lets us use one table for every normal curve.

### Working (पायरी-पायरीने आकडेमोड)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Z value | (X − μ) ÷ σ | (150 − 120) ÷ 40 = 30 ÷ 40 | **0.75** |
| 2. Area, mean to Z | Given | Z = 0 to 0.75 | 0.2734 |
| 3. Area right of the mean | Half the curve | | 0.5000 |
| 4. Area beyond Z | 0.5 − area | 0.5000 − 0.2734 | **0.2266** |
| 5. In percentage | × 100 | 0.2266 × 100 | 22.66% |

```mermaid
xychart-beta
    x-axis "Account balance (₹)" 0 --> 240
    y-axis "Height of curve" 0 --> 100
    bar [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 71.7, 64.8, 57.6, 50.5, 43.5, 36.9, 30.8, 25.4, 20.5, 16.4, 12.9, 9.9, 7.6, 5.7, 4.2, 3.0, 2.2, 1.5, 1.1]
    line [1.1, 1.5, 2.2, 3.0, 4.2, 5.7, 7.6, 9.9, 12.9, 16.4, 20.5, 25.4, 30.8, 36.9, 43.5, 50.5, 57.6, 64.8, 71.7, 78.1, 83.8, 88.5, 92.1, 94.3, 95.0, 94.3, 92.1, 88.5, 83.8, 78.1, 71.7, 64.8, 57.6, 50.5, 43.5, 36.9, 30.8, 25.4, 20.5, 16.4, 12.9, 9.9, 7.6, 5.7, 4.2, 3.0, 2.2, 1.5, 1.1]
```

*Figure: Normal curve with mean ₹120; the shaded right tail is the share of accounts above ₹150 (draw this in the exam)*

**Final answer:** About **0.2266, or 22.7%**, of the accounts have a balance over ₹150.

### Which rule to use (०.५ मध्ये मिळवायचे की वजा करायचे)

| Asked in the question | Rule | Answer here |
|---|---|---|
| Over ₹150 | 0.5 − area | 0.2266 |
| Up to ₹150 | 0.5 + area | 0.7734 |
| Between ₹120 and ₹150 | Area itself | 0.2734 |

*Check:* 0.2266 + 0.7734 = 1.0000 ✔

### What the answer means (दुकानाला याचा उपयोग)

1. Nearly 23 out of every 100 accounts have balances above ₹150.
2. *Example (hypothetical):* If the store has 2,000 accounts, about 2,000 × 0.2266 = **453 accounts** are above ₹150.
3. The store can plan credit limits and reminders for this group, without checking every account.
4. The curve is symmetrical (दोन्ही बाजू आरशासारख्या सारख्या). So the share below ₹90, which is also ₹30 away from the mean, is the same 0.2266.

**Assumption:** The answer is right only if the balances are really normal. In practice a few customers may have very large balances, and then the true share will differ.

### Conclusion

By changing ₹150 into Z = 0.75, we can read the area from one standard table. The proportion of accounts over ₹150 is 0.2266. This quick method needs only the mean and the standard deviation.

> **मराठीत समजून घ्या:** किराणा दुकानात अनेक गिऱ्हाइकांचे उधारीचे खाते असते. बहुतेकांची बाकी सरासरी १२० रुपयांच्या आसपास असते. खूप कमी किंवा खूप जास्त बाकी असलेले थोडेच असतात. आलेख काढला तर घंटेसारखा दिसतो. १५० च्या पुढे किती जण आहेत हे विचारले, तर उजव्या अर्ध्या भागातून १२० ते १५० मधला भाग काढून टाकायचा. जे उरते ते उत्तर: शंभरात सुमारे तेवीस गिऱ्हाईक.

<!-- -->

> **परीक्षेत लिहिताना:** (१) 0.2734 हे अंतिम उत्तर नाही; ते 0.5 मधून वजा करा. (२) घंटाकृती वक्रावर 120 आणि 150 दाखवून उजवे टोक रंगवा. (३) उत्तर दशांश आणि टक्के अशा दोन्ही रूपांत लिहा: 0.2266, म्हणजे 22.66%.

*📘 Source: Block 2, Unit 7 "Continuous Probability Distributions" — §7.3*

## Q6. Write short notes on any three of the following: (a) Precautions in the use of secondary data (b) Relative Skewness (c) Cluster Sampling (d) Mode (e) Two-tailed tests (पाचपैकी कोणत्याही तीन विषयांवर छोटी टीप) [15 marks]

> **In short:** These notes cover checks before using others' data, a unit-free measure of lopsidedness, sampling by whole groups, the most frequent value, and tests in both directions.

*All five notes are given here. In the exam write any three (5 marks each, about 8 minutes each).*

### (a) Precautions in the use of secondary data (आयते आकडे वापरण्याआधी काय तपासायचे)

**Secondary data** (दुसऱ्याने वेगळ्या कामासाठी गोळा केलेली माहिती) are collected by another agency for its own purpose. They may contain bias, a small sample, different definitions or calculation errors. So they must never be accepted at face value. Check three things:

| Test | Question to ask | Example |
|---|---|---|
| **Suitability** | Do purpose, definitions and units match our study? | "Income" may be of a person or of a family |
| **Reliability** | Was the agency unbiased and the sample fair? | A trade body may favour its members |
| **Adequacy** | Does it cover our full area and period? | Data of one state cannot speak for India |

*Example:* Ten-year-old data of Pune are not adequate for a decision about Nashik today. The data should be used only when all three tests are passed.

### (b) Relative skewness (झुकाव किती आहे ते एका आकड्यात सांगणे)

**Skewness** means lack of symmetry (एका बाजूला लांब शेपूट). Mean − Mode is an absolute measure. It has a unit, so two series cannot be compared by it. A **relative** measure, called the coefficient of skewness, has no unit.

| Point | Karl Pearson | Bowley |
|---|---|---|
| Formula | (Mean − Mode) ÷ σ | (Q₃ + Q₁ − 2 Median) ÷ (Q₃ − Q₁) |
| If mode is not clear | 3 (Mean − Median) ÷ σ | Not needed |
| Usual range | −1 to +1 (median form −3 to +3) | −1 to +1 |
| Best for | Closed classes | Open-end classes |

*Reading:* Zero means symmetry, plus means a longer right tail, and minus means a longer left tail.

*Example:* Q₁ = 60, Median = 70, Q₃ = 78. Bowley's coefficient = (78 + 60 − 140) ÷ 18 = **−0.11**, a slight negative skewness.

### (c) Cluster sampling (काही गट सोडतीने निवडून त्यांतील सर्वांना तपासणे)

The population is divided into many groups called **clusters**. A few clusters are chosen at random. Then **every member** of each chosen cluster is studied.

```mermaid
flowchart LR
    A["Divide into clusters"] --> B["Pick few at random"]
    B --> C["Study everyone in them"]
```

*Figure: Cluster sampling (draw this in the exam)*

- *Example:* A colony has 11 blocks. Two blocks are picked at random and all families in them are surveyed. When clusters are places, it is called area sampling.
- *Merits:* There is less travel. A list is needed only for the chosen clusters.
- *Limit:* Members of one cluster tend to be alike. So for the same sample size it is less precise than simple random sampling.
- A good cluster is mixed inside, like a small population. A stratum is similar inside, and every stratum is sampled.

### (d) Mode (सर्वात जास्त वेळा येणारा आकडा)

The **mode** is the value that occurs most often. In 3, 4, 5, 5, 6, 7, 8, 8, 8, 9 the mode is 8.

For grouped data: **Mode = L + [d₁ ÷ (d₁ + d₂)] × i**

Here L is the lower limit of the modal class (सर्वात जास्त आकडे असलेला गट) and i is its width. d₁ and d₂ are the differences between its frequency and that of the class before it and after it.

*Example:* The modal class is 30–40 with f = 15. The class before has 9 and the class after has 11. So d₁ = 6 and d₂ = 4. Mode = 30 + (6 ÷ 10) × 10 = **36**.

- *Merits:* It is easy to understand and is not affected by extreme values. It can be found for open-end classes and even for qualities such as colour.
- *Limits:* There may be two modes or none. It is not based on all values and has no algebraic use.
- *Use:* A shoe shop keeps the largest stock of the size that sells most.

### (e) Two-tailed tests (वाढ किंवा घट, कोणताही बदल तपासणे)

In a **two-tailed test** the alternative hypothesis has no direction. H₀: μ = μ₀ and H₁: μ ≠ μ₀. So H₀ is rejected if the sample result is too high **or** too low.

| Test | H₁ | Critical z at 5% |
|---|---|---|
| Two-tailed | μ ≠ μ₀ | ±1.96 |
| Right-tailed | μ > μ₀ | +1.645 |
| Left-tailed | μ < μ₀ | −1.645 |

- The level α (चुकून खरे H₀ नाकारण्याचा किती धोका चालेल) is divided equally. At 5%, each tail has 2.5%.
- *Example:* A machine should fill 500 g in each packet. Over-filling is a loss to the firm. Under-filling cheats the customer. Both are bad, so H₁ is μ ≠ 500 and the test is two-tailed. If z = 2.3, then 2.3 is more than 1.96, so H₀ is rejected.

### Conclusion

Each note needs a definition, a formula or table, and one example. These ideas help a manager to choose safe data, describe its shape, sample at low cost and test a claim correctly.

> **मराठीत समजून घ्या:** शेजाऱ्याच्या वहीतील जुने भाव पाहून खरेदी केली तर फसगत होते, म्हणून आयती माहिती आधी तपासावी. सर्वात जास्त खपणारा शर्टाचा आकार म्हणजे बहुलक; दुकानदार तोच जास्त ठेवतो. तालुक्यातील सर्व गावांऐवजी सोडतीने चार गावे निवडून प्रत्येक घर पाहणे म्हणजे समूह नमुना. दुधाची पिशवी कमी भरली तरी चूक आणि जास्त भरली तरी तोटा; दोन्ही बाजू तपासणारी चाचणी म्हणजे द्विपुच्छ चाचणी.

<!-- -->

> **परीक्षेत लिहिताना:** (१) तीनच टिपा लिहा, प्रत्येकी ८ ते १० ओळी. (२) (a) मध्ये suitability, reliability, adequacy हे तीन शब्द आलेच पाहिजेत. (३) (b) आणि (d) मध्ये सूत्र व छोटे गणित द्या. (४) (e) मध्ये दोन्ही टोके रंगवलेला वक्र काढून ±1.96 लिहा.

*📘 Source: Block 1, Unit 1 — §1.8; Block 1, Unit 3 — §3.11–3.12; Block 1, Unit 4 — §4.10–4.11; Block 3, Unit 9 — §9.4; Block 3, Unit 11 — §11.2*

## Q7. Why is forecasting so important in business? Identify applications of forecasting for the following: (a) Long-term decisions (b) Medium-term decisions (c) Short-term decisions. (पुढची मागणी आधीच का अंदाजायची आणि तो अंदाज कुठे वापरायचा) [20 marks]

> **In short:** Forecasting matters because every plan depends on future demand, which is uncertain. Long-term forecasts guide new plants and products, medium-term forecasts guide next year's plan, and short-term forecasts guide daily scheduling.

### Introduction

**Forecasting** (जुने आकडे आणि ठरलेली पद्धत वापरून काढलेला अंदाज) means estimating a future value, such as demand, from past data and a stated method. *Prediction* (मनातला अंदाज) is different. It is a personal hunch, so it changes from person to person. Forecasting is objective, because the same method gives the same answer to everyone.

### Why forecasting is important in business (मागणी आधीच माहीत असावी असे का)

A business must act today for a demand that comes later. The forecast of demand is needed for these decisions:

1. **Production targets.** How much should be produced in each month or quarter?
2. **Equipment and manpower.** How many machines and workers will be needed?
3. **Budget.** Money for each department depends on expected sales.
4. **Inventory policy** (किती माल साठवायचा, कधी मागवायचा). Too much stock blocks money. Too little stock loses customers.
5. **Expansion.** Should capacity be added or the process be changed?
6. **Products.** Which products should be developed, and which should be stopped?
7. **Pricing, distribution and promotion.** Price, depots and advertising are planned for the expected demand.

**Two more reasons:**

- **Long lead time** (प्रकल्प सुरू करण्यापासून तो चालू होईपर्यंतचा काळ). A capital project needs 1 to 5 years. So a factory planned today will serve the demand of a later year.
- **Uncertain future.** Technology, government policy, competitors and weather keep changing. A forecast cannot remove this uncertainty, but it reduces surprises.

### Applications by time horizon (किती पुढच्या काळासाठी कोणता निर्णय)

```mermaid
flowchart TD
    A["Uses of forecasting"] --> B["Long term: new plant, product"]
    A --> C["Medium term: next year's plan"]
    A --> D["Short term: daily schedule"]
```

*Figure: Three time horizons of forecasting (draw this in the exam)*

### (a) Long-term decisions (अनेक वर्षांवर परिणाम करणारे निर्णय)

These decisions affect the firm for many years and need large money.

- **Applications:** building or expanding a plant, choosing its location, developing a new product, and adopting a new technology.
- **Nature:** past data are scarce. So expert opinion plays a big role.
- **Methods:**
    - *Technological forecasting* studies growth trends, S-curves (वाढ आधी मंद, मग जलद, शेवटी पुन्हा मंद) and scenarios.
    - The *Delphi method* (तज्ज्ञांना नावे न सांगता अनेक फेऱ्यांत विचारणे) collects expert opinion in rounds, until the answers become stable.
    - *Opinion polls* collect the views of many people.
- *Example:* A two-wheeler company estimates the demand for electric scooters ten years ahead before it builds a battery plant.

### (b) Medium-term decisions (साधारण पुढच्या वर्षाचे निर्णय)

These decisions fix how the present capacity will be used over about the next year.

- **Applications:** production level for next year, manpower needs, yearly budget, inventory policy and purchase contracts.
- **Nature:** past data are available, and the product is well known.
- **Methods:**
    - *Regression* fits a line to past demand and carries it forward.
    - *Causal or econometric models* (मागणी तिच्या कारणांशी जोडणारे सूत्र) link demand to its causes. For example, demand for tyres depends on vehicle production and petrol sales.
    - *Subjective methods* combine the estimates of salesmen, distributors and executives.
- *Example:* A biscuit company forecasts next year's demand to decide how many workers to recruit.

### (c) Short-term decisions (रोजचे किंवा आठवड्याचे निर्णय)

These are routine decisions, taken again and again.

- **Applications:** daily or weekly production schedule, stock replenishment, staff duty chart, cash needed, and dispatch.
- **Nature:** plenty of recent data are available. The forecast must be quick and cheap.
- **Methods:**
    - *Moving average* (शेवटच्या काही महिन्यांची पुढे सरकणारी सरासरी).
    - *Exponential smoothing* (ताज्या आकड्यांना जास्त महत्त्व देणारी सरासरी).
    - *Time series methods*, such as decomposition and Box-Jenkins models.
- *Example:* The demand of the last three months was 200, 210 and 220 units. The 3-month moving average is 630 ÷ 3 = **210 units**. This is the forecast for the next month.

### The three horizons compared (तिन्ही एका तक्त्यात)

| Point | Long term | Medium term | Short term |
|---|---|---|---|
| Period | Many years | About the next year | Days, weeks, a few months |
| Main use | Plant, product, technology | Yearly production, manpower, budget | Schedule, stock, cash |
| Past data | Scarce | Available | Plenty |
| Main methods | Delphi, polls, S-curves | Regression, causal models | Moving average, smoothing |

*Table: Forecasting for three kinds of decisions (draw this in the exam)*

### Forecast control (अंदाज किती चुकतो यावर लक्ष)

No forecast is perfect. The firm should compare the forecast with the actual demand every month. If the error grows, the method must be changed. Managers also adjust the figure by their judgment before using it.

### Conclusion

Forecasting is the first step of all planning. Long-term forecasts guide investment, medium-term forecasts guide the yearly plan, and short-term forecasts guide daily work. A firm that forecasts regularly and checks its errors wastes less and serves customers better.

> **मराठीत समजून घ्या:** शेतकरी तीन प्रकारचे अंदाज बांधतो. विहीर खोदायची की फळबाग लावायची, हा पुढच्या अनेक वर्षांचा विचार; त्यासाठी तो जाणकारांना विचारतो. यंदा किती एकरात सोयाबीन घ्यायचे, हा वर्षाचा विचार; त्यासाठी मागील वर्षांचे भाव पाहतो. उद्या पाणी द्यायचे की नाही, हा रोजचा विचार. अंदाज चुकू शकतो, पण अंदाजच बांधला नाही तर बियाणे, खत आणि मजूर वेळेवर मिळत नाहीत.

<!-- -->

> **परीक्षेत लिहिताना:** (१) प्रश्नाचे दोन भाग आहेत: महत्त्व आणि तीन कालावधींतील उपयोग; दोन्हींना जागा द्या. (२) प्रत्येक कालावधीसाठी निर्णय, पद्धत आणि एक उदाहरण लिहा. (३) Delphi दीर्घकालीन, moving average अल्पकालीन; हे उलट लिहू नका. (४) शेवटी तुलनेचा तक्ता द्या.

*📘 Source: Block 4, Unit 13 "Business Forecasting" — §13.1–13.4*

## Q8. A marketing manager wants to know if display at point of purchase helps in increasing the sales of his product. What should he conclude at a significance level of 5%? (दुकानात वस्तू मांडल्याने विक्री खरोखर वाढते का) [20 marks]

**The case (as given in the paper):** Unless there is strong evidence to the contrary, the manager is likely to believe that such displays do not affect sales. He picks up 70 retail shops where there is no display and finds that the weekly sale in these shops has a mean of ₹6,000 and S.D. of ₹1,004. Similarly, he picks up a second sample of 36 retail shops with display at point of purchase and finds that the weekly sale in these shops has a mean of ₹6,500 and S.D. of ₹1,200. (Given the tabulated value of test statistic is 1.645.)

> **In short:** The calculated z is −2.14, which is beyond −1.645. So H₀ is rejected. Display at the point of purchase does increase sales.

### Introduction

The shops with display sold ₹500 more on average. But samples always differ a little. The question is whether ₹500 is a real difference or only chance. We use the **z test for the difference between two means** (दोन गटांच्या सरासरीत खरा फरक आहे का), because both samples are large and independent (दोन वेगवेगळ्या गटांतून घेतलेले).

### Given data (पेपरमध्ये दिलेली माहिती)

| Item | Without display (1) | With display (2) |
|---|---|---|
| Number of shops, n | 70 | 36 |
| Mean weekly sales, x̄ | ₹6,000 | ₹6,500 |
| Standard deviation, s | ₹1,004 | ₹1,200 |

Significance level α = 5%. Table value of z = 1.645 (one-tailed).

```mermaid
flowchart LR
    A["State H₀ and H₁"] --> B["Choose z test"]
    B --> C["α = 5%"]
    C --> D["Critical z = −1.645"]
    D --> E["Compute z and decide"]
```

*Figure: Five steps of the test (draw this in the exam)*

### Step 1: Hypotheses (जुनी समजूत आणि नवा दावा)

| Hypothesis | Statement | Meaning |
|---|---|---|
| H₀ (null) | μ₁ ≥ μ₂ | Display does **not** increase sales. This is the manager's present belief. |
| H₁ (alternative) | μ₁ < μ₂ | Display **does** increase sales |

The manager asks only about an increase. So it is a **one-tailed test** (फक्त एका दिशेचा बदल तपासणे). H₁ has the sign "<", so the whole rejection area is in the left tail.

### Step 2: Test statistic (वापरायची सूत्रे)

| No. | Formula |
|---|---|
| 1 | Standard error, SE (योगायोगाने फरक साधारण किती पडू शकतो) = √(s₁² ÷ n₁ + s₂² ÷ n₂) |
| 2 | z = (x̄₁ − x̄₂) ÷ SE |

### Steps 3 and 4: Significance level and critical region (कुठे नकार द्यायचा)

At α = 5% in one tail, the critical value is −1.645. **Rule:** reject H₀ if the calculated z is less than −1.645.

### Step 5: Calculation and decision (z काढून निर्णय)

| Step | Working | Answer |
|---|---|---|
| 1. s₁² ÷ n₁ | 1,004² ÷ 70 = 10,08,016 ÷ 70 | 14,400.23 |
| 2. s₂² ÷ n₂ | 1,200² ÷ 36 = 14,40,000 ÷ 36 | 40,000.00 |
| 3. Sum | 14,400.23 + 40,000 | 54,400.23 |
| 4. Standard error | √54,400.23 | **₹233.24** |
| 5. Difference of means | 6,000 − 6,500 | −₹500 |
| 6. z | −500 ÷ 233.24 | **−2.14** |
| 7. Compare | −2.14 is less than −1.645 | In the critical region |

```mermaid
xychart-beta
    x-axis "Value of Z" -3.5 --> 3.5
    y-axis "Height of curve" 0 --> 100
    bar [0.2, 0.3, 0.4, 0.6, 0.8, 1.1, 1.4, 1.9, 2.5, 3.2, 4.2, 5.3, 6.7, 8.4, 10.5, 12.9, 15.6, 18.8, 22.4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    line [0.2, 0.3, 0.4, 0.6, 0.8, 1.1, 1.4, 1.9, 2.5, 3.2, 4.2, 5.3, 6.7, 8.4, 10.5, 12.9, 15.6, 18.8, 22.4, 26.4, 30.8, 35.7, 40.8, 46.2, 51.9, 57.6, 63.4, 69.0, 74.4, 79.4, 83.8, 87.7, 90.8, 93.1, 94.5, 95.0, 94.5, 93.1, 90.8, 87.7, 83.8, 79.4, 74.4, 69.0, 63.4, 57.6, 51.9, 46.2, 40.8, 35.7, 30.8, 26.4, 22.4, 18.8, 15.6, 12.9, 10.5, 8.4, 6.7, 5.3, 4.2, 3.2, 2.5, 1.9, 1.4, 1.1, 0.8, 0.6, 0.4, 0.3, 0.2]
```

*Figure: The shaded left tail is the rejection region below −1.645; our z = −2.14 falls inside it (draw this in the exam)*

**Decision:** H₀ is **rejected** at the 5% level of significance.

**Final answer:** z = −2.14. The manager should conclude that display at the point of purchase **does increase sales**.

### The other way of writing it (फरक उलट घेतला तर)

If we take x̄₂ − x̄₁, then z = 500 ÷ 233.24 = **+2.14**, H₁ is μ₂ > μ₁, and we compare with +1.645. The conclusion is the same. Use one way only, and keep the signs the same throughout.

### Check with the critical difference (रुपयांतही तपासून पाहू)

Critical difference = 1.645 × 233.24 = **₹383.68**. By chance alone, a gap larger than this would come only 5 times in 100. The actual gap is ₹500, which is more than ₹383.68. So the result is confirmed ✔

### What it means for the manager (व्यवस्थापकाने काय करावे)

1. **Use the display.** The evidence is strong enough to change his old belief.
2. **Compare with its cost.** The best estimate of the gain is ₹500 of sales per shop per week. *Example (hypothetical):* If the margin is 20%, the extra profit is ₹100 a week. The display is useful only if it costs less than ₹100 a week.
3. **Remember the risk.** At the 5% level there is a small chance of a Type I error, that is, rejecting an H₀ which is true.
4. **Compare like with like.** The two groups of shops should be similar in size and area. Otherwise the difference may come from the shops and not from the display.

### Conclusion

The calculated z of −2.14 lies beyond the critical value of −1.645. So the increase of ₹500 in average weekly sales is significant and not a chance result. The manager should use point-of-purchase displays, after checking that the extra profit covers their cost.

> **मराठीत समजून घ्या:** किराणा दुकानदार बिस्किटे काउंटरजवळ मांडतो आणि विक्री वाढली असे म्हणतो. पण ती वाढ मांडणीमुळे की नुसता योगायोग? आधी मानायचे की मांडणीचा काही उपयोग नाही. मग पाहायचे की नुसत्या योगायोगाने किती फरक पडू शकतो. इथे योगायोगाने सुमारे ३८४ रुपयांपर्यंत फरक समजून घेता आला असता, पण प्रत्यक्ष फरक ५०० रुपये आहे. म्हणून जुनी समजूत सोडायची: मांडणीमुळे विक्री वाढते.

<!-- -->

> **परीक्षेत लिहिताना:** (१) H₀ आणि H₁ स्पष्ट लिहा; ही one-tailed चाचणी आहे, म्हणून 1.645 दिले आहे, 1.96 नाही. (२) SE काढताना S.D. चा वर्ग करायला विसरू नका. (३) z ऋण घेतला तर −1.645 शी, धन घेतला तर +1.645 शी तुलना करा. (४) शेवटचे वाक्य व्यवसायाच्या भाषेत लिहा: display मुळे विक्री वाढते.

*📘 Source: Block 3, Unit 11 "Testing of Hypotheses" — §11.2–11.3, §11.6*
