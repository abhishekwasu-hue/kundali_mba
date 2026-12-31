# MMPC-005: Quantitative Analysis for Managerial Applications — Solved Paper, June 2023

*3 hours · 100 marks · attempt any five of seven questions · all questions carry equal marks (20 each) · calculator allowed · weightage 70%*

## Paper at a glance (या पेपरमध्ये काय विचारले)

| Q | Topic | Unit | Type | Asked in how many papers |
|---|---|---|---|---|
| 1 | Why forecasting; short-term and medium-term uses | U13 | Theory | 4 of 10 |
| 2 | Binomial distribution: at least 4 of 6 pass | U6 | Numerical | 4 of 10 (as a sum 2 of 10) |
| 3 | Bowley's measure of skewness | U4 | Numerical | 1 of 10 (skewness in any form 4 of 10) |
| 4 | Designing a questionnaire | U1 | Theory | 2 of 10 |
| 5 | Testing a population mean: z test | U11 | Numerical | 1 of 10 (tests of means 3 of 10) |
| 6 | Karl Pearson's coefficient of correlation | U14 | Numerical | 6 of 10 |
| 7 (a) | Mathematical properties of arithmetic mean | U3 | Short note | 2 of 10 |
| 7 (b) | Bernoulli's process | U6 | Short note | 2 of 10 |
| 7 (c) | Decision tree approach | U8 | Short note | 2 of 10 |
| 7 (d) | Non-probability sampling | U9 | Short note | 2 of 10 |
| 7 (e) | Least square criterion | U15 | Short note | 2 of 10 |

*Table: Counted from the 10 question papers, December 2021 to June 2026.*

> **परीक्षेत लिहिताना:** या पेपरमध्ये Q2, Q3, Q5 आणि Q6 ही चार गणिते आहेत. सूत्रे येत असतील तर ती चारही सोडवा, कारण प्रत्येकाचे उत्तर तपासता येते. पाचवा प्रश्न Q1, Q4 किंवा Q7 यांतून निवडा. वेळ अशी वाटा: प्रश्न निवडणे ५ मिनिटे, पाच उत्तरे × ३५ मिनिटे = १७५ मिनिटे; एकूण १८० मिनिटे. गणित लवकर संपले तर उरलेल्या वेळेत आकडे पुन्हा तपासा.

## Q1. Why is forecasting so important in business? Identify the application of forecasting for short-term and medium-term decisions. (पुढचा अंदाज का लागतो, आणि थोड्या व मध्यम काळाचे निर्णय) [20 marks]

> **In short:** Forecasting gives a reasoned estimate of future demand, on which all plans depend. Short-term forecasts guide daily work; medium-term forecasts guide the next year's production, manpower and stock.

### Introduction

Every plan is made today for a future that is not known. So a business must estimate what will happen, above all the demand for its products. **Forecasting** (जुन्या आकड्यांवरून पद्धतशीर अंदाज) is a scientific way to do this. It uses past data with a clear model or set of assumptions.

Forecasting is different from **prediction** (मनातला, व्यक्तीनुसार बदलणारा अंदाज). A prediction depends on one person's hunch. A forecast is objective: anyone who uses the same data and method gets the same answer. In practice, managers often adjust a forecast by their own judgement.

### Why forecasting is so important in business (मागणी आधीच माहीत असावी असे का)

A forecast of demand is needed for many planning decisions:

1. **Production targets.** It tells how much to make in each month.
2. **Machines and manpower.** It shows how many machines and workers will be needed.
3. **Budget allocation** (कोणत्या विभागाला किती पैसा). Money is given to departments according to expected production and sales.
4. **Inventory policy** (किती माल साठवायचा, कधी मागवायचा). Too much stock blocks money. Too little stock loses customers.
5. **Expansion and process change.** A new plant is planned only if future demand is enough.
6. **Product decisions.** The firm decides which products to develop and which to stop.
7. **Pricing, distribution and promotion.** Prices, dealers and advertising are planned with expected demand in mind.

**Two reasons make it even more necessary**

- **Long lead time** (सुरुवात ते प्रत्यक्ष वापर यांमधील काळ). A capital project may take 1 to 5 years. A factory planned today will serve the demand of later years.
- **Uncertainty.** Technology, government policy, drought or floods can change the market. An umbrella maker cannot know the rainfall. Still, he must forecast to plan for the next season.

### Applications for short-term decisions (रोजचे किंवा आठवड्याचे निर्णय)

1. **Daily or weekly production planning.** What to make today and in what quantity.
2. **Scheduling** (कोणते काम कधी आणि कोणत्या यंत्रावर). Jobs, machines and shifts are arranged for the coming days.
3. **Reordering of stock.** When to place the next purchase order.
4. **Daily cash and dispatch.** How much cash a branch needs, or how many delivery vans to send.

*Useful methods:* moving average (शेवटच्या काही महिन्यांची पुढे सरकणारी सरासरी), exponential smoothing (ताज्या आकड्यांना जास्त महत्त्व देणारी सरासरी) and time series models.

### Applications for medium-term decisions (साधारण पुढच्या वर्षाचे निर्णय)

1. **Production planning for the next year.** How much the plant should produce in each month.
2. **Manpower requirements** (किती व कसे कर्मचारी लागतील). Whether to hire, train or use overtime.
3. **Inventory policy.** The level of raw material and finished goods to be kept.
4. **Financial planning.** The money needed for next year's production and stock.

*Useful methods:* regression on past data (जुन्या आकड्यांतून काढलेली रेषा पुढे वाढवणे), causal models (मागणीची कारणे धरणारे सूत्र) and time series analysis.

### Medium-term and short-term decisions compared (दोन्हींतील फरक)

| Point | Medium term | Short term |
|---|---|---|
| Period | About the next year | Days, weeks or a few months |
| Typical decisions | Production level, manpower, stock policy | Daily production, scheduling |
| Past data | Available | Available and recent |
| Main methods | Regression, causal, time series | Moving average, smoothing, time series |

*Table: Forecasting by time horizon (draw this in the exam)*

Subjective methods (अनुभवी माणसांच्या मतावरून अंदाज) can be used for both. The views of salesmen, dealers and customers are collected and combined. They are useful for a new product that has no past data.

```mermaid
flowchart LR
    A["Past data"] --> B["Choose a method"]
    B --> C["Make the forecast"]
    C --> D["Plan and act"]
    D --> E["Compare with actual"]
```

*Figure: Forecasting in business planning (draw this in the exam)*

### Example

*Example (hypothetical):* A dairy sold 500, 520 and 540 litres in the last three days. By a 3-day moving average, tomorrow's forecast is 1,560 ÷ 3 = **520 litres**. It sends milk to the shops on this basis; this is a short-term use. The same dairy estimates its sales for the whole next year to decide how many workers and cold rooms it needs. This is a medium-term use.

The average of 520 is below the latest sale of 540. A moving average lags behind when demand is rising. So the manager may add a little by judgement.

### Limits of forecasting (अंदाज कुठे चुकू शकतो)

A forecast is an educated estimate, not a certainty. It can fail in a war, a flood or a sudden change in the market. So actual figures must be compared with the forecast regularly, and the method changed if the errors grow.

### Conclusion

Forecasting is the starting point of business planning. In the medium term it guides production levels, manpower and stock policy. In the short term it guides daily production and scheduling. The right method depends on the period and on the past data available.

> **मराठीत समजून घ्या:** दूधवाला मागच्या तीन दिवसांचा खप पाहून उद्या किती दूध आणायचे ते ठरवतो; हा थोड्या काळाचा अंदाज. पुढच्या वर्षी आणखी एक मुलगा कामाला ठेवायचा का, हे ठरवायला तो वर्षभराचा खप पाहतो; हा मध्यम काळाचा अंदाज. जास्त दूध आणले तर नासते आणि कमी आणले तर ग्राहक जातो. म्हणून आकड्यांवरून काढलेला अंदाज मनातल्या अंदाजापेक्षा जास्त भरवशाचा ठरतो.

<!-- -->

> **परीक्षेत लिहिताना:** (१) आधी forecasting ची व्याख्या आणि prediction शी फरक दोन ओळींत लिहा. (२) महत्त्वाचे किमान सहा मुद्दे, आणि दोन्ही काळांचे निर्णय वेगळ्या शीर्षकाखाली द्या. (३) फरकाचा तक्ता काढा. नेहमीची चूक: प्रश्नात न विचारलेले दीर्घकालीन निर्णय (Delphi वगैरे) विस्ताराने लिहिणे.

*📘 Source: Block 4, Unit 13 "Business Forecasting" — §13.1, §13.3–13.4*

## Q2. The overall % of failure in a certain examination is 40. What is the probability that out of a group of 6 candidates at least 4 passed the examination? (सहापैकी किमान चार पास होण्याची शक्यता) [20 marks]

> **In short:** This is a binomial problem with n = 6 and p = 0.6. P(at least 4 pass) = P(4) + P(5) + P(6) = 0.544, or about 54%.

### Introduction

Each candidate can only pass or fail. We want the chance of a given number of passes in 6 candidates. Such questions are solved by the **binomial distribution** (ठरलेल्या प्रयत्नांत किती यश मिळेल याची शक्यता).

### Why the binomial distribution fits (हेच वितरण का वापरायचे)

The situation is a Bernoulli process (दोनच निकालांचे, सारख्या शक्यतेचे स्वतंत्र प्रयत्न), because:

1. There are only two results for each candidate: pass or fail.
2. The chance of passing is the same for each candidate.
3. The result of one candidate does not affect another. We assume this, as the paper says nothing against it.
4. The number of candidates is fixed at 6.

### Formula used (आधी सूत्र आणि चिन्हांचा अर्थ)

**P(r) = ⁿCᵣ × p^r × q^(n − r)**

| Symbol | Meaning | Value here |
|---|---|---|
| n | Number of trials (candidates) | 6 |
| r | Number of successes wanted (passes) | 4, 5, 6 |
| q | Chance of failure in one trial | 40% = 0.4 |
| p | Chance of success = 1 − q | 0.6 |
| ⁿCᵣ | n! ÷ [r!(n − r)!] (किती वेगवेगळ्या प्रकारे r जण पास होतील) | 15, 6, 1 |

*Table: Symbols and values*

The paper gives the failure rate. But the question asks about passes. So "success" must mean **pass**, and p = 0.6.

"At least 4" (किमान चार, म्हणजे चार किंवा जास्त) means 4 or 5 or 6 passes. These cannot happen together, so their chances are added.

### Three questions to ask before using the formula (सूत्र लावण्याआधी विचारायचे प्रश्न)

1. *What is being counted?* Here we count the candidates who passed. So passing is the "success".
2. *How many trials are there?* There are 6 candidates, so n = 6. The figure 40% is not the number of trials.
3. *Which values of r are wanted?* "At least 4" means 4, 5 and 6. "At most 4" would mean 0, 1, 2, 3 and 4. "Exactly 4" would mean only 4.

If many values are wanted, it is shorter to find the unwanted ones and subtract their total from 1. Here only three values are wanted, so direct addition is quicker and there is less chance of a mistake.

### Solution (पायरी-पायरीने उत्तर)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. P(4 pass) | ⁶C₄ × p⁴ × q² | 15 × 0.1296 × 0.16 | 0.31104 |
| 2. P(5 pass) | ⁶C₅ × p⁵ × q¹ | 6 × 0.07776 × 0.4 | 0.18662 |
| 3. P(6 pass) | ⁶C₆ × p⁶ × q⁰ | 1 × 0.046656 × 1 | 0.04666 |
| 4. P(at least 4) | P(4) + P(5) + P(6) | 0.31104 + 0.18662 + 0.04666 | **0.54432** |

How ⁶C₄ is found: 6! ÷ (4! × 2!) = (6 × 5) ÷ (2 × 1) = 15.

**Final answer:** the probability that at least 4 of the 6 candidates passed is **0.544, or about 54.4%**.

### Check by the full distribution (सर्व शक्यतांची बेरीज १ येते का)

| Passes r | 0 | 1 | 2 | 3 | 4 | 5 | 6 | Total |
|---|---|---|---|---|---|---|---|---|
| ⁶Cᵣ | 1 | 6 | 15 | 20 | 15 | 6 | 1 | 64 |
| P(r) | 0.0041 | 0.0369 | 0.1382 | 0.2765 | 0.3110 | 0.1866 | 0.0467 | 1.0000 |

- P(0 to 3) = 0.0041 + 0.0369 + 0.1382 + 0.2765 = 0.4557.
- So P(at least 4) = 1 − 0.4557 = 0.5443 ✔

```mermaid
xychart-beta
    x-axis "Number of candidates who pass" ["0", "1", "2", "3", "4", "5", "6"]
    y-axis "Probability" 0 --> 0.35
    bar [0.0041, 0.0369, 0.1382, 0.2765, 0.3110, 0.1866, 0.0467]
```

*Figure: Binomial distribution, n = 6 and p = 0.6; the answer is the sum of the last three bars (draw this in the exam)*

### Mean and spread (सरासरी किती पास होतील)

| Measure | Formula | Working | Answer |
|---|---|---|---|
| Mean | np | 6 × 0.6 | 3.6 passes |
| Variance (फैलावाचे वर्गातील माप) | npq | 6 × 0.6 × 0.4 | 1.44 |
| Standard deviation | √(npq) | √1.44 | 1.2 |

The mean is 3.6 passes. So getting 4 or more is a little more likely than not. This agrees with the answer of 54.4%.

### Example of use

*Example (hypothetical):* A coaching class sends many groups of 6 students to this examination. In about 54 groups out of 100, four or more students will pass. In about 5 groups out of 100, all six will pass. So the class should not promise that all six students of a group will pass.

The same method works for defective items in a sample, customers who buy, or loans that are repaid.

### Conclusion

The chance that at least 4 of the 6 candidates pass is 0.544. The main step is to choose the right meaning of success. If 0.4 is used as p by mistake, the answer becomes the chance that at least 4 candidates *fail*, which is only 0.179.

> **मराठीत समजून घ्या:** शंभर मुलांत सरासरी साठ पास होतात. सहा मुलांचा गट घेतला तर दरवेळी नेमके ३.६ पास होतील असे नसते; कधी दोन, कधी चार, कधी सहाही पास होतात. "किमान चार" म्हणजे चार, पाच किंवा सहा. प्रत्येकाची शक्यता वेगळी काढून त्यांची बेरीज करतात. उत्तर ५४ टक्के आले, म्हणजे असे साधारण निम्म्यापेक्षा थोड्या जास्त वेळा घडते.

<!-- -->

> **परीक्षेत लिहिताना:** (१) पेपरमध्ये नापासांचे प्रमाण दिले आहे; आधी p = 1 − 0.40 = 0.60 काढा. (२) "At least 4" साठी तीन शक्यता मिळवा; फक्त P(4) लिहिणे ही नेहमीची चूक आहे. (३) n, r, p, q यांचे अर्थ आणि किमती सुरुवातीला लिहा. (४) वेळ असेल तर mean = np आणि ताळाही द्या.

*📘 Source: Block 2, Unit 6 "Discrete Probability Distributions" — §6.4–6.5*

## Q3. Calculate Bowley's measure of skewness from the following data. (मधल्या निम्म्या आकड्यांचा झुकाव कोणत्या बाजूला) [20 marks]

**The data (as given in the paper):**

| Payment of commission (₹) | No. of salesmen |
|---|---|
| 1,000–1,200 | 4 |
| 1,200–1,400 | 10 |
| 1,400–1,600 | 16 |
| 1,600–1,800 | 29 |
| 1,800–2,000 | 52 |
| 2,000–2,200 | 80 |
| 2,200–2,400 | 32 |
| 2,400–2,600 | 23 |
| 2,600–2,800 | 17 |
| 2,800–3,000 | 7 |

> **In short:** Q1 = ₹1,832.69, Median = ₹2,060 and Q3 = ₹2,271.88. Bowley's coefficient is −0.035, so the distribution is almost symmetrical.

### Introduction

**Skewness** (आकड्यांचे शेपूट कोणत्या बाजूला लांब) means lack of symmetry. A distribution is symmetrical when both sides of the centre look the same. If the longer tail is on the right, skewness is positive. If it is on the left, skewness is negative.

### Bowley's measure and its formula (चतुर्थक आणि मध्यगा यांवरून झुकाव)

Bowley's measure uses only the **quartiles** (आकडे चार समान भागांत विभागणाऱ्या किमती) and the **median** (बरोबर मधली किंमत). In a symmetrical distribution the median is exactly midway between Q1 and Q3.

**Sk(B) = (Q3 + Q1 − 2 × Median) ÷ (Q3 − Q1)**

Each quartile of grouped data is found by:

**Value = L + [(position − pcf) ÷ f] × i**

- L = lower limit of the class in which the position falls.
- pcf = cumulative frequency of the class before it (त्याआधीच्या गटापर्यंतची चालू बेरीज).
- f = frequency of that class, and i = class width = 200.
- Positions: N/4 for Q1, N/2 for the median and 3N/4 for Q3.

### Why the quartiles are used (टोकाचे आकडे का घेत नाहीत)

A few very high commissions can change the mean a lot. They do not change the quartiles, because quartiles depend only on position. So Bowley's measure gives a fair picture even if there are extreme values or open-end classes.

While finding each value, we assume that the salesmen in a class are spread evenly over the class. For example, 67.5 is 8.5 places beyond 59. The class has 52 salesmen. So Q1 lies 8.5 ÷ 52 of the way into the class 1,800–2,000.

### Step 1: Cumulative frequency table (चालू बेरजेचा तक्ता)

| Commission (₹) | f | Cumulative frequency (c.f.) |
|---|---|---|
| 1,000–1,200 | 4 | 4 |
| 1,200–1,400 | 10 | 14 |
| 1,400–1,600 | 16 | 30 |
| 1,600–1,800 | 29 | 59 |
| **1,800–2,000** | **52** | **111** (Q1 class) |
| **2,000–2,200** | **80** | **191** (median class) |
| **2,200–2,400** | **32** | **223** (Q3 class) |
| 2,400–2,600 | 23 | 246 |
| 2,600–2,800 | 17 | 263 |
| 2,800–3,000 | 7 | 270 |
| **Total** | **N = 270** | |

*Table: The class of each quartile is the first class whose c.f. reaches the position (draw this in the exam)*

### Step 2: Quartiles and median (तीन महत्त्वाच्या किमती)

| Measure | Position | Substitution | Answer (₹) |
|---|---|---|---|
| Q1 | 270 ÷ 4 = 67.5 | 1,800 + [(67.5 − 59) ÷ 52] × 200 = 1,800 + 32.69 | **1,832.69** |
| Median | 270 ÷ 2 = 135 | 2,000 + [(135 − 111) ÷ 80] × 200 = 2,000 + 60 | **2,060.00** |
| Q3 | 3 × 270 ÷ 4 = 202.5 | 2,200 + [(202.5 − 191) ÷ 32] × 200 = 2,200 + 71.88 | **2,271.88** |

### Step 3: Bowley's coefficient (तिन्ही किमती सूत्रात ठेवणे)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Top | Q3 + Q1 − 2 × Median | 2,271.88 + 1,832.69 − 4,120.00 | −15.43 |
| 2. Bottom | Q3 − Q1 | 2,271.88 − 1,832.69 | 439.19 |
| 3. Coefficient | Top ÷ Bottom | −15.43 ÷ 439.19 | **−0.035** |

**Final answer:** Bowley's measure of skewness is **−0.035**. The distribution is almost symmetrical, with a very slight negative skew.

### Check (दुसऱ्या मार्गाने ताळा)

- Q3 − Median = 2,271.88 − 2,060 = 211.88
- Median − Q1 = 2,060 − 1,832.69 = 227.31
- (211.88 − 227.31) ÷ (211.88 + 227.31) = −15.43 ÷ 439.19 = −0.035 ✔

The median is a little nearer to Q3 than to Q1. That is why the sign is negative.

### Interpretation (उत्तराचा अर्थ)

1. The value of Bowley's coefficient lies between −1 and +1. Zero means symmetry. So −0.035 is very small.
2. A quarter of the salesmen get less than ₹1,832.69. A quarter get more than ₹2,271.88. Half of them get between these two amounts.
3. Commission is therefore spread almost equally on both sides of ₹2,060.

### Bowley's and Karl Pearson's measures (दोन मापांतील फरक)

| Point | Bowley | Karl Pearson |
|---|---|---|
| Based on | Quartiles and median | Mean, mode and standard deviation |
| Uses all values? | No, only the middle 50% | Yes |
| Open-end classes | Suitable | Not suitable |

### Example of use

*Example (from the book):* For another set of sales figures, Q1 = 60, Median = 70 and Q3 = 78. So Sk(B) = (78 + 60 − 140) ÷ 18 = −2 ÷ 18 = −0.11. This is a slightly larger negative skew than in our problem. The coefficient has no unit. So the two distributions can be compared directly.

### Conclusion

Bowley's coefficient for the commission data is −0.035, which is very near zero. The commission is distributed almost equally on both sides of the median. The measure uses only the middle half of the data, so very high or very low commissions do not affect it.

> **मराठीत समजून घ्या:** शंभर मुलांना उंचीनुसार रांगेत उभे करा. पंचविसावा, पन्नासावा आणि पंचाहत्तरावा मुलगा पाहा. मधला मुलगा दोन्हींच्या बरोबर मध्ये असेल तर उंची दोन्ही बाजूंना सारखी पसरलेली आहे. तो एका बाजूला सरकलेला असेल तर झुकाव आहे. इथे विक्रेत्यांचे मधले कमिशन जवळजवळ मध्येच आहे, म्हणून उत्तर शून्याच्या अगदी जवळ आले.

<!-- -->

> **परीक्षेत लिहिताना:** (१) आधी चालू बेरजेचा स्तंभ काढा आणि Q1, मध्यगा, Q3 यांचे गट चिन्हांकित करा. (२) Q3 साठी 3N/4 = 202.5 घ्या. (३) pcf म्हणजे आधीच्या गटाची चालू बेरीज, त्याच गटाची नव्हे; इथेच सर्वाधिक चूक होते. (४) उणे चिन्ह सोडू नका आणि शेवटी अर्थ लिहा.

*📘 Source: Block 1, Unit 4 "Measures of Variation and Skewness" — §4.10–4.11; Unit 3 "Measures of Central Tendency" — §3.7, §3.9*

## Q4. "The success of collecting data through a questionnaire depends mainly on how skillfully and imaginatively the questionnaire has been designed." Explain in the view of the statement, designing of questionnaire. (लोक सहज आणि खरे उत्तर देतील असे प्रश्न कसे तयार करायचे) [20 marks]

> **In short:** Good answers come only from good questions. A questionnaire should be short, simple, polite, logically arranged and tested on a few people before the main survey.

### Introduction

**Primary data** (आपण स्वतः पहिल्यांदा गोळा केलेली माहिती) are often collected by a questionnaire (ठरलेल्या प्रश्नांचा अर्ज). It is a list of all the questions that are relevant to the study. The answers may be taken in a personal interview, by mail or by telephone.

### The statement explained (विधानाचा अर्थ)

The investigator meets the respondent (उत्तर देणारी व्यक्ती) only once, or not at all. The form has to do all the work. The statement is therefore true:

- If a question is unclear, different people will understand it differently.
- If the form is long, people leave it half-filled or answer carelessly.
- If a question is too personal, people refuse or give a false answer.

A badly designed questionnaire can never collect the right data. No later calculation can correct wrong answers. "Skilfully" refers to clear and correct questions. "Imaginatively" means seeing the form through the eyes of the respondent.

```mermaid
flowchart LR
    A["Decide what is needed"] --> B["Draft the questions"]
    B --> C["Arrange the order"]
    C --> D["Pre-test on few people"]
    D --> E["Correct the form"]
    E --> F["Main survey"]
```

*Figure: Steps in designing a questionnaire (draw this in the exam)*

### Points to be kept in mind in designing (प्रश्न तयार करताना पाळायचे नियम)

1. **Covering letter** (हेतू सांगणारे, गुप्ततेची हमी देणारे पत्र). It explains the purpose of the study. It promises that the answers will be kept secret. A small gift or some motivation improves the response.
2. **Few questions.** Fewer questions bring better answers. A rough guide is 15 to 40. If there are more than 25, divide the form into parts.
3. **Simple, short and clear questions** (एकच अर्थ निघेल असे प्रश्न). "Are you literate?" is not clear. It is better to ask the level passed: high school, graduation or post-graduation. Yes/No and multiple-choice questions are preferred. Open-ended questions (कितीही मोठे उत्तर देता येईल असे प्रश्न) should generally be avoided.
4. **No sensitive or personal questions.** Avoid questions on profits or private life. If they are necessary, promise strict secrecy.
5. **No calculations.** The respondent should not have to work out a figure. Ask for the monthly rent, not for the percentage of income spent on rent.
6. **Logical order** (आधी सोपे, मध्ये महत्त्वाचे, शेवटी हलके). Begin with easy questions. Put the important ones in the middle. End with light ones, so that the person is left with a good feeling.
7. **Cross-check questions** (दुसऱ्या उत्तराची खात्री करणारे प्रश्न). After asking income, ask "Are you an income-tax assessee?" The second answer checks the first.
8. **Footnotes.** They remove doubts. If the classes are 1,000–2,000 and 2,000–3,000, a note should say where a person earning exactly ₹2,000 belongs.

### Poor and improved questions (चुकीचा प्रश्न कसा सुधारायचा)

| Poor question | Problem | Better question |
|---|---|---|
| Are you literate? | More than one meaning | Which level have you passed? (tick one) |
| What are your views on our soap? | Open-ended | Do you like our soap? Yes / No |
| What per cent of your income goes on food? | Needs calculation | Monthly food expense: below ₹5,000 / ₹5,000–10,000 / above ₹10,000 |

*Table: Correcting poor questions (hypothetical, except the first)*

### Pre-testing the questionnaire (मुख्य पाहणीआधी थोड्यांवर चाचणी)

Even a careful form has hidden faults. So it is first tried on a small group. This is called **pre-testing** or a pilot survey (छोटी चाचणी पाहणी). It shows which questions are confusing, missing or not needed. The form is corrected before the main survey, so time and money are saved.

### Example

*Example (hypothetical):* A soap company in Pune wants to test a new herbal soap. Its short form asks:

1. Your age group? (tick one)
2. Which soap do you use now? (tick one)
3. What matters most to you: price, smell or skin care? (tick one)
4. Would you try a herbal soap at ₹40? Yes / No
5. Any suggestion? (optional)

The form begins with easy questions, keeps the main ones in the middle and ends with a light one. In a trial with 20 people, some asked what "herbal" means. So the company added a one-line footnote.

### Conclusion

The data can never be better than the questions asked. A short, clear, polite, well-arranged and pre-tested questionnaire brings more replies and truer answers. So the statement is correct: the design decides the success of the survey.

> **मराठीत समजून घ्या:** घरी आलेल्या पाहुण्याला लगेच "तुमचा पगार किती?" असे विचारले तर तो अवघडतो. आधी गावाची, प्रवासाची चौकशी केली की तो मोकळा होतो. प्रश्नांच्या अर्जाचेही तसेच असते. सोपे प्रश्न आधी, महत्त्वाचे मध्ये आणि हलके शेवटी ठेवतात. प्रश्नाचा एकच अर्थ निघाला पाहिजे. चुकीच्या प्रश्नाला मिळालेले उत्तर कितीही मोजले तरी त्यातून बरोबर निष्कर्ष निघत नाही.

<!-- -->

> **परीक्षेत लिहिताना:** (१) विधानाशी सहमती दोन-तीन कारणांसह सुरुवातीला लिहा. (२) आठही मुद्दे क्रमांक देऊन लिहा आणि "Are you literate?" व "income-tax assessee" ही पुस्तकातील उदाहरणे द्या. (३) शेवटी चार-पाच प्रश्नांचा छोटा नमुना द्या. नेहमीची चूक: प्रश्नावलीचे प्रकार (टपाल, दूरध्वनी) यांवरच जास्त लिहिणे.

*📘 Source: Block 1, Unit 1 "Collection of Data" — §1.3–1.5*

## Q5. A sample of 100 students is taken from a large population. The mean height of these students is 64 inches and S.D. of 4 inches. Can it be reasonably regarded that the population mean height is 66 inches? (Assume: At α = 0.05, the table cut off value of Z is −1.96.) (सर्व विद्यार्थ्यांची सरासरी उंची ६६ इंच मानता येईल का) [20 marks]

> **In short:** z = (64 − 66) ÷ 0.4 = −5. This is far beyond ±1.96. So H₀ is rejected, and the population mean cannot be taken as 66 inches.

### Introduction

We have only a sample of 100 students. From it we must judge a claim about the whole population. This is done by **hypothesis testing** (नमुन्यावरून दावा खरा का ते तपासणे). The question is whether the gap of 2 inches is only due to chance, or too large for that.

*Note:* the paper prints the cut-off as "−1.96". In a two-tailed test both −1.96 and +1.96 are used.

### Given data (पेपरमध्ये दिलेली माहिती)

| Item | Symbol | Value |
|---|---|---|
| Sample size | n | 100 |
| Sample mean | x̄ | 64 inches |
| Sample standard deviation | s | 4 inches |
| Claimed population mean | μ₀ | 66 inches |
| Significance level | α | 0.05 |
| Critical value | z | ±1.96 |

### Which test and why (z चाचणीच का)

- The claim is about one population mean.
- The population standard deviation σ is not known. But n = 100 is more than 30, so s = 4 can be used in its place, and the normal curve applies.
- We only ask whether the mean is 66 or not. So the test is **two-tailed** (वाढ असो वा घट, कोणताही फरक तपासणारी).

**z = (x̄ − μ₀) ÷ (s ÷ √n)**

Here s ÷ √n is the **standard error** (नमुन्याची सरासरी साधारण किती हलते) of the mean.

```mermaid
flowchart LR
    A["State H₀ and H₁"] --> B["Choose z test"]
    B --> C["Fix α = 0.05"]
    C --> D["Critical z = ±1.96"]
    D --> E["Calculate and decide"]
```

*Figure: Five steps of the test (draw this in the exam)*

### Solution in five steps (पाच पायऱ्यांत उत्तर)

| Step | Formula or rule | Substitution | Answer |
|---|---|---|---|
| 1. Null hypothesis (फरक नाही असे गृहीत) | H₀: μ = μ₀ | μ = 66 | Population mean is 66 |
| Alternative hypothesis (H₀ नाकारल्यास मान्य होणारा दावा) | H₁: μ ≠ μ₀ | μ ≠ 66 | Two-tailed |
| 2. Test statistic | z test, large sample | n = 100 > 30 | z |
| 3. Significance level | α | 0.025 in each tail | 0.05 |
| 4. Critical region (आकडा इथे आला तर H₀ नाकारायचे) | z below −1.96 or above +1.96 | from the paper | ±1.96 |
| 5a. Standard error | s ÷ √n | 4 ÷ √100 = 4 ÷ 10 | **0.4 inch** |
| 5b. Calculated z | (x̄ − μ₀) ÷ SE | (64 − 66) ÷ 0.4 | **−5.0** |
| 5c. Decision | Compare the size of z | 5.0 > 1.96 | **Reject H₀** |

**Final answer:** No. At the 5% level it **cannot** be reasonably regarded that the population mean height is 66 inches.

### Check by two other ways (तेच उत्तर दुसऱ्या मार्गांनी)

| Method | Working | Result |
|---|---|---|
| Acceptance limits for x̄ | 66 ± 1.96 × 0.4 = 66 ± 0.784 | 65.22 to 66.78; 64 is outside |
| 95% confidence interval for μ (खरी सरासरी असण्याचा पट्टा) | 64 ± 1.96 × 0.4 = 64 ± 0.784 | 63.22 to 64.78; 66 is outside |

Both checks agree with the decision ✔

### Why the difference is significant (फक्त २ इंचांचा फरक मोठा का)

One student may easily be 2 inches shorter than average, because heights differ by about 4 inches from person to person. But the average of 100 students is much steadier. Tall and short students balance each other. So it moves by only about 0.4 inch from sample to sample.

### Meaning of the result (निकालाचा अर्थ)

1. The sample mean is five standard errors below 66 inches. Chance alone would almost never give so large a gap.
2. The population mean is most likely between 63.22 and 64.78 inches. So it is below 66 inches.
3. The conclusion is also the same at the stricter 1% level, because 5.0 is more than 2.576.
4. The risk of rejecting a true H₀ (Type I error) is at most 5%.

### Example of use

*Example (hypothetical):* A uniform maker has planned sizes for an average height of 66 inches. This test tells him that the average is lower, about 64 inches. So he should make more small and medium sizes. If he ignores the result, many large uniforms will remain unsold.

### Conclusion

The calculated z of −5 lies far inside the rejection region. H₀ is rejected at the 5% level. The gap of 2 inches looks small, but it is significant because the standard error is only 0.4 inch.

> **मराठीत समजून घ्या:** भांड्यातील भात शिजला का, हे आपण चार शिते पाहून ठरवतो. इथेही शंभर मुलांवरून सर्व मुलांचा अंदाज घेतला आहे. खरी सरासरी ६६ असती, तर शंभर मुलांची सरासरी ६६ च्या अगदी जवळ, साधारण ६५.२ ते ६६.८ मध्ये आली असती. पण ती ६४ आली. एवढा फरक योगायोगाने पडत नाही, म्हणून ६६ हा दावा नाकारतात.

<!-- -->

> **परीक्षेत लिहिताना:** (१) H₀ आणि H₁ आधी लिहा; H₁ मध्ये "≠" चिन्ह वापरा. (२) s = 4 ला √100 = 10 ने भागा; थेट 4 ने भागणे ही नेहमीची चूक आहे. (३) z चे उणे चिन्ह सोडून त्याचा आकार 1.96 शी तुलना करा. (४) शेवटचे वाक्य उंचीच्या भाषेत लिहा, फक्त "Reject H₀" लिहून थांबू नका. घंटाकृती वक्रावर ±1.96 आणि −5 दाखवा.

*📘 Source: Block 3, Unit 11 "Testing of Hypotheses" — §11.2–11.4; Unit 10 "Sampling Distributions" — §10.7*

## Q6. Find the coefficient of correlation between the following given data. (X आणि Y यांच्या नात्याची ताकद काढण्याचे गणित) [20 marks]

**The data (as given in the paper):**

| X | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Y | 12 | 11 | 13 | 15 | 14 | 17 | 16 | 19 | 18 |

> **In short:** The means are 5 and 15, and the sums give r = 56 ÷ 60 = 0.933. X and Y have a high positive correlation.

### Introduction

**Correlation** (दोन गोष्टी एकत्र कशा बदलतात) studies whether two variables move together. Karl Pearson's coefficient r measures how strong the straight-line relation is, and in which direction it goes. It lies between −1 and +1.

### Formula used (आधी सूत्र आणि चिन्हांचा अर्थ)

**r = Σxy ÷ √(Σx² × Σy²)**, where **x = X − X̄** and **y = Y − Ȳ**

- X̄ and Ȳ are the means of X and Y.
- x and y are deviations from the means (प्रत्येक आकडा सरासरीपासून किती दूर).
- Σxy shows the joint movement (दोन्ही आकडे एकत्र किती सरकतात) of X and Y.

This deviation method is the shortest here, because both means are whole numbers.

```mermaid
flowchart LR
    A["Find the two means"] --> B["Find x and y"]
    B --> C["Fill x², y², xy"]
    C --> D["Add the columns"]
    D --> E["Put in the formula"]
```

*Figure: Order of working (draw this in the exam)*

### Properties of r to remember (r कसा वागतो)

1. r has no unit. It is the same whether X is in metres or in feet.
2. r is not affected if a constant is added to all values of X or Y.
3. r = +1 is a perfect positive relation, r = −1 is a perfect negative relation, and r = 0 is no linear relation.
4. X and Y may be interchanged. The value of r stays the same.

### Step 1: The means (दोन्ही सरासरी)

n = 9 pairs. X̄ = 45 ÷ 9 = **5** and Ȳ = 135 ÷ 9 = **15**.

### Step 2: Working table (सूत्रासाठी लागणाऱ्या बेरजा)

| X | Y | x = X − 5 | y = Y − 15 | x² | y² | xy |
|---|---|---|---|---|---|---|
| 1 | 12 | −4 | −3 | 16 | 9 | 12 |
| 2 | 11 | −3 | −4 | 9 | 16 | 12 |
| 3 | 13 | −2 | −2 | 4 | 4 | 4 |
| 4 | 15 | −1 | 0 | 1 | 0 | 0 |
| 5 | 14 | 0 | −1 | 0 | 1 | 0 |
| 6 | 17 | +1 | +2 | 1 | 4 | 2 |
| 7 | 16 | +2 | +1 | 4 | 1 | 2 |
| 8 | 19 | +3 | +4 | 9 | 16 | 12 |
| 9 | 18 | +4 | +3 | 16 | 9 | 12 |
| **45** | **135** | **0** | **0** | **Σx² = 60** | **Σy² = 60** | **Σxy = 56** |

*Table: Deviation method. Σx and Σy must both be zero.*

### Step 3: The coefficient (आकडे सूत्रात ठेवणे)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Product of squares | Σx² × Σy² | 60 × 60 | 3,600 |
| 2. Square root | √(Σx² × Σy²) | √3,600 | 60 |
| 3. Coefficient | Σxy ÷ √(Σx² × Σy²) | 56 ÷ 60 | **0.933** |

**Final answer:** the coefficient of correlation is **r = +0.933**.

### Check by the raw-sum method (दुसऱ्या सूत्राने ताळा)

The sums are ΣX² = 285, ΣY² = 2,085 and ΣXY = 731.

**r = [nΣXY − ΣXΣY] ÷ √{[nΣX² − (ΣX)²] × [nΣY² − (ΣY)²]}**

| Part | Working | Value |
|---|---|---|
| Top | 9 × 731 − 45 × 135 = 6,579 − 6,075 | 504 |
| First bracket | 9 × 285 − 45² = 2,565 − 2,025 | 540 |
| Second bracket | 9 × 2,085 − 135² = 18,765 − 18,225 | 540 |
| r | 504 ÷ √(540 × 540) = 504 ÷ 540 | **0.933** ✔ |

Use this method when the means are not whole numbers. It needs no deviations, but the products are larger.

### Interpretation (उत्तराचा अर्थ)

1. **Sign.** r is positive. So when X rises, Y also tends to rise.
2. **Strength.** 0.933 is close to +1. The relation is strong and nearly a straight line.
3. **Coefficient of determination** (Y मधील किती बदल X शी जोडता येतो). r² = (56 ÷ 60)² = 0.871. About 87% of the variation in Y goes with the variation in X.
4. **Significance** (नाते खरे की योगायोग). t = r√(n − 2) ÷ √(1 − r²) = 0.9333 × 2.646 ÷ 0.359 = 6.88. The table value at 5% for 7 degrees of freedom is 2.365. As 6.88 is larger, the relation is not due to chance.

5. **Direction of cause.** r only shows that the two move together. It does not say which one is the cause.

### Precautions in this sum (या गणितात घ्यायची काळजी)

- Keep the sign of every deviation. The product of two minus deviations is plus.
- Check that Σx and Σy are zero before going further.
- The denominator is always positive. So the sign of r comes only from Σxy.
- If the answer is more than 1 or less than −1, there is surely a mistake in the table. Then check the column of xy first.

### Using the relation to estimate Y (X माहीत असताना Y चा अंदाज)

- Slope of Y on X = Σxy ÷ Σx² = 56 ÷ 60 = 0.933.
- The line is Y = 15 + 0.933(X − 5) = 10.33 + 0.933X.
- If X = 10, the estimate of Y is 10.33 + 9.33 = 19.67 (from unrounded figures).

This part is not asked. Write it only if time is left.

### Example of use

*Example (hypothetical):* Let X be the number of advertisements in a week, and Y the number of scooters sold by nine dealers. Then r = 0.933 tells the manager that dealers who advertise more usually sell more. But r does not prove that advertising is the only cause. Location or a festival may also matter.

### Conclusion

There is a high positive correlation of 0.933 between X and Y. Both methods give the same answer. The relation is strong enough to estimate Y from X by regression (एकावरून दुसऱ्याचा अंदाज काढण्याचे सूत्र).

> **मराठीत समजून घ्या:** दुकानाच्या जाहिराती वाढल्या की विक्री वाढते, असे नऊ दुकानांत दिसले तर दोन्हींचे नाते घट्ट आहे असे आपण म्हणतो. किती घट्ट, ते r सांगतो. प्रत्येक आकडा आपल्या सरासरीपासून किती वर किंवा खाली आहे ते काढतात. दोन्ही एकाच बाजूला असतील तर गुणाकार धन येतो आणि r वाढतो. इथे ०.९३ आला, म्हणजे नाते बरेच घट्ट आहे, पण अगदी पूर्ण नाही.

<!-- -->

> **परीक्षेत लिहिताना:** (१) आधी सरासरी काढा; ती पूर्णांक असेल तरच ही लहान पद्धत वापरा. (२) Σx = 0 आणि Σy = 0 येतात का ते तपासा; न आल्यास तक्त्यात चूक आहे. (३) उणे × उणे = धन हे xy च्या स्तंभात लक्षात ठेवा. (४) शेवटी "high positive correlation" असा अर्थ नक्की लिहा.

*📘 Source: Block 4, Unit 14 "Correlation" — §14.1–14.3*

## Q7. Write short notes on any three of the following: (a) Mathematical properties of Arithmetic Mean (b) Bernoulli's process (c) Decision Tree Approach (d) Non-probability sampling (e) Least square criterion (पाचपैकी कोणत्याही तीन विषयांवर छोटी टीप) [20 marks]

> **In short:** These notes cover rules of the mean, repeated two-result trials, decisions taken in stages, samples chosen without a lottery, and the line with the smallest squared errors.

*All five notes are given here. In the exam write any three (about 6 to 7 marks each).*

### (a) Mathematical properties of Arithmetic Mean (सरासरीबद्दल नेहमी खरे ठरणारे नियम)

The **arithmetic mean** is the sum of all values divided by their number: x̄ = ΣX ÷ N. It has these properties:

1. **Sum of deviations is zero:** Σ(X − x̄) = 0. Plus and minus differences from the mean cancel each other. For 25, 27, 24, 23 and 26 the mean is 25. The deviations 0, +2, −1, −2 and +1 add to 0. So the mean is the point of balance of the data.
2. **Sum of squared deviations is the least:** Σ(X − x̄)² is smaller than the sum of squares taken from any other value. In the same example it is 0 + 4 + 1 + 4 + 1 = 10. From 24 it is 1 + 9 + 0 + 1 + 4 = 15. This is why the standard deviation is measured from the mean.
3. **Combined mean** (दोन गटांची मिळून एक सरासरी): means of two groups can be joined into one.

    **x̄₁₂ = (N₁x̄₁ + N₂x̄₂) ÷ (N₁ + N₂)**

    Suppose 40 workers earn ₹20,000 on average and 60 earn ₹25,000. Combined mean = (8,00,000 + 15,00,000) ÷ 100 = **₹23,000**.
4. **Change by a constant:** if ₹500 is added to every salary, the mean also rises by ₹500. If every value is doubled, the mean is doubled. The short-cut method is based on this.

*Use:* the combined mean gives the average of a whole company from the averages of its branches.

### (b) Bernoulli's process (दोनच निकाल, सारखी शक्यता, स्वतंत्र प्रयत्न)

An experiment repeated many times is a **Bernoulli process** if it meets three conditions:

1. **Two outcomes only.** Each trial ends in success or failure. The two are mutually exclusive (एक घडले की दुसरे घडू शकत नाही) and cover all possibilities.
2. **Same probability.** The chance of success p is the same in every trial. The chance of failure is q = 1 − p.
3. **Independent trials.** The result of one trial does not change the next one.

Two distributions come from it:

| Question | Distribution | Formula | Mean |
|---|---|---|---|
| How many successes in n trials? | Binomial | ⁿCᵣ × p^r × q^(n − r) | np |
| How many trials for r successes? | Pascal | ⁽ⁿ⁻¹⁾C₍ᵣ₋₁₎ × p^r × q^(n − r) | r ÷ p |

*Example:* A coin is tossed 6 times. Each toss has two results, p = 1/2 every time, and no toss affects another. So it is a Bernoulli process, and the expected number of heads is 6 × 1/2 = 3. Testing pieces from a stable machine is another example.

*When it fails:* if a tool wears out and p changes, or if one bad piece leads to the next, it is not a Bernoulli process.

### (c) Decision Tree Approach (एकामागून एक येणारे निर्णय फांद्यांनी मांडणे)

Many decisions come one after another. A **decision tree** is a diagram that shows them from left to right.

- A **square** (आपण निवड करतो ती जागा) is a decision point.
- A **circle** (नशिबावर अवलंबून असलेली जागा) is a chance point. Each branch from it has a probability.

*Steps:*

1. Draw the tree with all actions, outcomes, probabilities and money values.
2. Find the probabilities. If there is a test, revise them by Bayes' theorem (नव्या माहितीवरून जुनी शक्यता सुधारणे).
3. **Fold back** (शेवटच्या फांदीपासून मागे हिशेब करणे). At each circle, find the expected monetary value, EMV = Σ(probability × value). At each square, keep the action with the highest EMV.

*Example (hypothetical):* A firm may launch a new product. The chance of success is 0.5. Success gives ₹20 lakh and failure gives a loss of ₹8 lakh.

```mermaid
flowchart TD
    A["□ Decision"] -->|"Launch"| B["○ EMV ₹6 lakh"]
    A -->|"Do not launch"| C["₹0"]
    B -->|"0.5"| D["Success +₹20 lakh"]
    B -->|"0.5"| E["Failure −₹8 lakh"]
```

*Figure: A small decision tree (draw this in the exam)*

EMV = 0.5 × 20 − 0.5 × 8 = 10 − 4 = **₹6 lakh**. This is more than zero, so launch.

*Merit:* it makes a complicated decision clear. *Limit:* it needs probabilities, and EMV ignores the fear of risk.

### (d) Non-probability sampling (सोडत न काढता माणसाने केलेली निवड)

In **non-probability sampling**, a person decides who enters the sample, not chance. Some members have no chance, or an unknown chance, of being selected.

| Type | How the sample is chosen | Example |
|---|---|---|
| Convenience (सहज भेटतील त्यांनाच विचारणे) | Whoever is easy to reach | People standing outside a shop |
| Judgment (विषय जाणणाऱ्याने निवडणे) | An expert picks suitable members | Selected progressive farmers |
| Quota (प्रत्येक गटातून किती घ्यायचे ते आधी ठरवणे) | A fixed number from each group; the interviewer picks the persons | 80 high, 120 middle and 200 low income homes |

*Table: Types of non-probability sampling (draw this in the exam)*

Judgment and quota sampling are together called purposive sampling (ठरावीक हेतूने केलेली निवड).

- **Why it is used:** it is cheap and quick. It needs no list of the whole population. It is useful to study rare or extreme cases.
- **Limits:** the sample may be biased (एका बाजूला झुकलेला), and the size of the error cannot be measured.

### (e) Least square criterion (चुकांच्या वर्गांची बेरीज सर्वात कमी ठेवणारी रेषा)

A regression line Ŷ = b₀ + b₁X usually does not pass through all the points. The gap between the actual Y and the estimate Ŷ is the error. The **least square criterion** chooses the line for which the sum of squared errors is the smallest:

**S = Σ(Y − b₀ − b₁X)² is minimum**

Errors are squared so that plus and minus errors do not cancel. This gives two **normal equations** (b₀ व b₁ शोधून देणारी दोन समीकरणे):

- ΣY = nb₀ + b₁ΣX
- ΣXY = b₀ΣX + b₁ΣX²

*Example (hypothetical):* X = 1, 2, 3 and Y = 2, 4, 5. Here n = 3, ΣX = 6, ΣY = 11, ΣXY = 25 and ΣX² = 14.

- b₁ = [ΣXY − ΣXΣY ÷ n] ÷ [ΣX² − (ΣX)² ÷ n] = (25 − 22) ÷ (14 − 12) = 1.5
- b₀ = Ȳ − b₁X̄ = 3.667 − 1.5 × 2 = 0.667
- The line is Ŷ = 0.667 + 1.5X.

*Why it is preferred:* it is simple, its equations are easy to solve, and it also gives measures of fit and confidence limits.

### Conclusion

The mean and the least square line both keep squared errors as small as possible. The Bernoulli process and the decision tree deal with uncertain results. Non-probability sampling is quick, but its error cannot be measured.

> **मराठीत समजून घ्या:** बाजारात उभे राहून जो भेटेल त्याला प्रश्न विचारले, तर काम लवकर होते; पण घरी असणारे लोक सुटतात. ही सोयीची निवड झाली. निर्णयाच्या झाडात आधी शेवटच्या फांद्यांवरचे फायदे-तोटे पाहतात आणि मागे येत आजचा निर्णय ठरवतात; शेतकरी आधी अपेक्षित भाव पाहतो आणि मग कोणते पीक घ्यायचे ते ठरवतो, तसेच हे असते.

<!-- -->

> **परीक्षेत लिहिताना:** (१) फक्त तीन टिपा लिहा; प्रत्येकीला सुमारे ११ मिनिटे द्या. (२) (a), (b) आणि (e) मध्ये सूत्रासोबत छोटे आकड्यांचे उदाहरण द्या. (३) (c) मध्ये चौकोन आणि वर्तुळ यांचा फरक आकृतीत नीट दाखवा. (४) नेहमीची चूक: कोटा पद्धतीला संभाव्यता पद्धत समजणे; त्यात माणसांची शेवटची निवड सोडतीने होत नाही.

*📘 Source: Block 1, Unit 3 "Measures of Central Tendency" — §3.5; Block 2, Unit 6 "Discrete Probability Distributions" — §6.5; Unit 8 "Decision Theory" — §8.4; Block 3, Unit 9 "Sampling Methods" — §9.3, §9.5; Block 4, Unit 15 "Regression" — §15.2*
