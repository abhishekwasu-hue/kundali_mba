# MMPC-005: Quantitative Analysis for Managerial Applications — Solved Paper, December 2023

*3 hours · 100 marks · attempt any five of seven questions · all questions carry equal marks (20 each) · calculator allowed · weightage 70%*

## Paper at a glance (या पेपरमध्ये काय विचारले)

| Q | Topic | Unit | Type | Asked in how many papers |
|---|---|---|---|---|
| 1 | Sampling: meaning and reasons | U9 | Theory | 2 of 10 |
| 2 | Median of grouped data | U3 | Numerical | 3 of 10 |
| 3 | Exponential distribution: life of a bulb | U7 | Numerical | 3 of 10 |
| 4 | Decision criteria when probabilities are not known | U8 | Theory with small sums | 1 of 10 (decision theory 4 of 10) |
| 5 | Estimating population mean and standard deviation | U10 | Numerical | 1 of 10 |
| 6 | Rank correlation: seven teaching methods | U14 | Numerical | 4 of 10 (as a sum 3 of 10) |
| 7 (a) | Histogram | U2 | Short note | 2 of 10 |
| 7 (b) | Pascal distribution | U6 | Short note | 2 of 10 |
| 7 (c) | Central Limit Theorem | U10 | Short note | 1 of 10 |
| 7 (d) | Variety of regression models | U15 | Short note | 1 of 10 |
| 7 (e) | Box-Jenkins model for time series | U16 | Short note | 1 of 10 (time series 4 of 10) |

*Table: Counted from the 10 question papers, December 2021 to June 2026.*

> **परीक्षेत लिहिताना:** Q2, Q3, Q5 आणि Q6 ही चार गणिते लहान आहेत आणि त्यांची उत्तरे तपासता येतात; सूत्रे येत असतील तर ती आधी सोडवा. पाचवा प्रश्न Q1 किंवा Q4 घ्या; Q4 मध्येही छोटी गणिते आहेत. वेळ अशी वाटा: प्रश्न निवडणे ५ मिनिटे, पाच उत्तरे × ३५ मिनिटे = १७५ मिनिटे; एकूण १८० मिनिटे. गणितातून वाचलेला वेळ सैद्धांतिक उत्तराला द्या.

## Q1. What do you understand by sampling? What are the various reasons that make sampling so attractive in drawing conclusions about the population? (सगळ्यांऐवजी थोडेच का तपासायचे) [20 marks]

> **In short:** Sampling means studying a part to learn about the whole. It is attractive because it saves time and money, is often the only possible way, and is reliable enough.

### Introduction

A manager often needs facts about a very large group, such as all users of a soap. Studying each one is slow and costly. So a small part is studied, and conclusions are drawn about the whole group.

### Meaning of sampling (सर्वांऐवजी थोड्यांची निवड करून अभ्यास)

**Sampling** is the process of selecting a part of a group, studying it, and using the result to draw conclusions about the whole group.

| Term | Meaning | Example |
|---|---|---|
| **Population** (अभ्यासाचा संपूर्ण समूह) | The whole group we want to know about | All bulbs made in a month |
| **Sample** (निवडलेला छोटा भाग) | The part that is studied | 200 bulbs taken for testing |
| **Census** (प्रत्येक घटकाची तपासणी) | A study of every member | Testing all the bulbs |
| **Parameter** (संपूर्ण समूहाचा खरा आकडा) | A figure of the population | True average life |
| **Statistic** (नमुन्यावरून काढलेला आकडा) | A figure of the sample | Average life of the 200 bulbs |

*Table: Basic terms (draw this in the exam)*

```mermaid
flowchart LR
    A["Population"] --> B["Select a sample"]
    B --> C["Study the sample"]
    C --> D["Find the statistic"]
    D --> E["Conclude about population"]
```

*Figure: How sampling works (draw this in the exam)*

Sampling is of two kinds. In **probability sampling** (निवड फक्त सोडतीने) chance decides who is selected. In non-probability sampling (निवड माणसाच्या मर्जीने) a person decides.

### Reasons that make sampling attractive (नमुना का घ्यावा याची कारणे)

1. **Less time.** A sample has fewer members, so results come faster. A company launching a new talcum powder cannot wait for months until every user in the country is asked.
2. **Lower cost.** Contacting 250 employees costs much less than contacting 30,000. A good sample design can reduce the cost still more.
3. **Physical impossibility of a census.** Some items are destroyed in the test. This is **destructive testing** (तपासणीतच वस्तू नष्ट होते). If every tube is burnt until it fails, nothing is left to sell.
4. **Practical difficulty.** Even if a census is possible in theory, it may fail in practice. During the study some people move house. Some stop using the product, and others start. So a complete list can never be kept up to date.
5. **Enough reliability** (उत्तर पुरेसे भरवशाचे). A well-chosen sample gives results nearly as correct as a census. A census costs much more, but adds very little. With probability sampling, the likely error can also be measured.
6. **Better quality of data.** A census needs a very large number of field workers, and many of them have little training. A sample needs only a few. They can be trained and supervised well. Missing answers can be followed up. So a sample may even be more correct than a census.

### When a census is better (कधी सगळ्यांनाच तपासावे)

- The population is small.
- Every unit is very important, such as each part of an aircraft.
- A mistake would be very costly.
- Information is needed for each member, such as salaries for the payroll.

### Precautions while drawing conclusions (निष्कर्ष काढताना घ्यायची काळजी)

Sampling is useful only if the sample represents the population.

- The sample should be selected by chance, and not by convenience.
- It should be large enough.
- Every sample has some **sampling error** (नमुना आणि संपूर्ण समूह यांतील फरक). This is natural and should be stated with the result.

### Example

*Example (hypothetical):* A factory makes 20,000 bulbs a month and claims an average life of 1,000 hours. It burns 200 bulbs until they fail, and finds an average of 1,010 hours. The test uses only 1% of the output. The remaining 19,800 bulbs can be sold. The cost and the time are small, and the factory gets a dependable idea of the quality.

### Conclusion

Sampling is quicker and cheaper than a census, and sometimes it is the only possible method. If the sample is chosen by chance and is large enough, its result is reliable and the error can be measured. That is why most business studies use samples.

> **मराठीत समजून घ्या:** डॉक्टर रक्ताची तपासणी करताना सगळे रक्त काढत नाहीत; थोडेसे रक्त पुरेसे असते. फटाक्यांचा कारखाना प्रत्येक फटाका फोडून पाहू शकत नाही, नाहीतर विकायला काहीच उरणार नाही. म्हणून थोडे नग तपासून सगळ्या मालाचा अंदाज घेतात. यामुळे वेळ आणि पैसा वाचतो. मात्र ते थोडे नग कोणतीही आवड-निवड न ठेवता निवडले पाहिजेत, नाहीतर निष्कर्ष चुकतो.

<!-- -->

> **परीक्षेत लिहिताना:** (१) आधी population, sample आणि census यांचे अर्थ तक्त्यात द्या. (२) सहाही कारणे ठळक शीर्षकासह आणि प्रत्येकी एका उदाहरणासह लिहा. (३) "Destructive testing" हे कारण विसरू नका. नेहमीची चूक: नमुना निवडीचे प्रकार विस्ताराने लिहिणे; प्रश्न कारणे विचारतो.

*📘 Source: Block 3, Unit 9 "Sampling Methods" — §9.1–9.3*

## Q2. Calculate the median from the following data. (वयानुसार रांगेत मधल्या व्यक्तीचे वय काढणे) [20 marks]

**The data (as given in the paper, in falling order):**

| Age | 55–60 | 50–55 | 45–50 | 40–45 | 35–40 | 30–35 | 25–30 | 20–25 |
|---|---|---|---|---|---|---|---|---|
| No. of persons | 7 | 13 | 15 | 20 | 30 | 33 | 28 | 14 |

> **In short:** After arranging the classes in rising order, N/2 = 80 falls in the class 35–40. The median age is 35.83 years.

### Introduction

The **median** (क्रमाने लावल्यावर बरोबर मध्ये येणारी किंमत) is the value that divides the arranged data into two equal halves. Half of the persons are below it, and half are above it. It depends on position, so very high or very low values do not disturb it.

### Formula used (आधी सूत्र आणि चिन्हांचा अर्थ)

**Median = L + [(N/2 − pcf) ÷ f] × i**

| Symbol | Meaning | Value here |
|---|---|---|
| N | Total frequency (एकूण व्यक्ती) | 160 |
| L | Lower limit of the median class | 35 |
| pcf | Cumulative frequency of the class before it (आधीच्या गटापर्यंतची चालू बेरीज) | 75 |
| f | Frequency of the median class | 30 |
| i | Width of the class (गटाची रुंदी) | 5 |

*Table: Symbols and values*

```mermaid
flowchart LR
    A["Arrange in rising order"] --> B["Find c.f."]
    B --> C["Find N ÷ 2"]
    C --> D["Mark the median class"]
    D --> E["Put in the formula"]
```

*Figure: Order of working (draw this in the exam)*

### Step 1: Arrange the classes and find c.f. (चढता क्रम आणि चालू बेरीज)

The paper gives the classes from 55–60 down to 20–25. The formula uses the lower limit and the "less than" cumulative frequency. So the classes are first put in **rising order**.

| Age (years) | No. of persons f | Cumulative frequency (c.f.) |
|---|---|---|
| 20–25 | 14 | 14 |
| 25–30 | 28 | 42 |
| 30–35 | 33 | 75 (pcf) |
| **35–40** | **30** | **105** (median class) |
| 40–45 | 20 | 125 |
| 45–50 | 15 | 140 |
| 50–55 | 13 | 153 |
| 55–60 | 7 | 160 |
| **Total** | **N = 160** | |

*Table: Less-than cumulative frequency (draw this in the exam)*

### Step 2: Find the median class (मधली व्यक्ती कोणत्या गटात)

N ÷ 2 = 160 ÷ 2 = 80. Up to age 35 there are only 75 persons. Up to age 40 there are 105. So the 80th person is in the class **35–40**.

### Step 3: Apply the formula (आकडे सूत्रात ठेवणे)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Persons still needed | N/2 − pcf | 80 − 75 | 5 |
| 2. Share of the class | ÷ f | 5 ÷ 30 | 0.1667 |
| 3. Years inside the class | × i | 0.1667 × 5 | 0.83 |
| 4. Median | L + Step 3 | 35 + 0.83 | **35.83 years** |

**Final answer:** the median age is **35.83 years**.

### Check from the upper side (दुसऱ्या बाजूने ताळा)

Count from the oldest person. Above age 40 there are 20 + 15 + 13 + 7 = 55 persons. We need 80 − 55 = 25 more from the class 35–40.

Median = 40 − (25 ÷ 30) × 5 = 40 − 4.17 = 35.83 years ✔

### Why the formula works (सूत्रामागचा विचार)

We do not know the exact age of each person in a class. So we assume that the 30 persons of the class are spread evenly over its 5 years. The 80th person is the 5th person inside this class. He is therefore 5/30 of the way from 35 to 40. This gives 0.83 year more than 35.

### Finding the median by a graph (आलेखावरून मध्यगा)

1. Mark the upper limits of the classes on the X-axis and the cumulative frequency on the Y-axis.
2. Join the points. This curve is the "less than" **ogive** (चालू बेरजेचा चढता आलेख).
3. From 80 on the Y-axis draw a flat line to the curve. From there drop a line to the X-axis. It meets the axis at about 35.8.

```mermaid
xychart-beta
    x-axis "Age: less than" ["20", "25", "30", "35", "40", "45", "50", "55", "60"]
    y-axis "Cumulative frequency" 0 --> 160
    line [0, 14, 42, 75, 105, 125, 140, 153, 160]
    line [80, 80, 80, 80, 80, 80, 80, 80, 80]
```

*Figure: Less-than ogive; the flat line at N/2 = 80 cuts it at the median (draw this in the exam)*

### Interpretation (उत्तराचा अर्थ)

- Half of the 160 persons (80) are younger than about 35 years and 10 months. The other half are older.
- The median suits this kind of data, because a few very old persons do not affect it.

### Example of use

*Example (hypothetical):* Suppose these 160 persons are the employees of a firm. The median tells the firm that half of its staff is below 36. It can plan training for the younger half and retirement advice for the older half.

### Conclusion

The median age is 35.83 years. The key step is to arrange the classes in rising order before finding the cumulative frequency. The check from the upper side gives the same answer.

> **मराठीत समजून घ्या:** १६० लोकांना वयानुसार रांगेत उभे करा, सर्वांत लहान पुढे आणि सर्वांत मोठा मागे. बरोबर मध्ये, म्हणजे ८० व्या जागी जो आहे त्याचे वय म्हणजे मध्यगा. ३५ वर्षांपर्यंत ७५ लोक होतात, म्हणून मधला माणूस पुढच्या ३५ ते ४० या गटात पाचवा आहे. म्हणून त्याचे वय ३५ पेक्षा थोडे जास्त, साधारण ३५.८ वर्षे येते.

<!-- -->

> **परीक्षेत लिहिताना:** (१) पेपरमध्ये वर्ग उलट्या क्रमाने दिले आहेत; आधी चढत्या क्रमात लावा, हीच खरी परीक्षा आहे. (२) pcf म्हणून ७५ घ्या, १०५ नाही. (३) वर्गांसाठी N/2 वापरा, (N + 1)/2 नको. (४) उत्तरासोबत "years" लिहा आणि वेळ असेल तर चालू बेरजेचा आलेख काढा.

*📘 Source: Block 1, Unit 3 "Measures of Central Tendency" — §3.7, §3.10*

## Q3. Past experience says that average life of a bulb (assumed to be continuous random variable following exponential distribution) is 110 hours, calculate the probability that the bulb will work for atmost 25 hours. (Given that e^(−0.23) = 0.7945.) (बल्ब पहिल्या २५ तासांतच बंद पडण्याची शक्यता) [20 marks]

> **In short:** For an exponential life, P(T ≤ t) = 1 − e^(−mt). Here mt = 25 ÷ 110 ≈ 0.23, so the answer is 1 − 0.7945 = 0.2055, or about 21%.

### Introduction

The life of a bulb is a waiting time: we wait until it fails. A waiting time can take any value, so it is a **continuous variable** (मोजमापातील कोणतीही किंमत घेणारी राशी). Such times often follow the exponential distribution (पुढची घटना घडेपर्यंतच्या वेळेची शक्यता सांगणारे सूत्र).

### The exponential distribution (पुढची घटना घडेपर्यंत किती वेळ जाईल)

If events happen at random at a constant average rate m, the time T until the next event is exponential. Its curve starts high and falls all the time. It has a long tail on the right.

| Item | Formula | Meaning |
|---|---|---|
| Density function (p.d.f.) | f(t) = m × e^(−mt), t ≥ 0 | Height of the curve at time t |
| Chance of failing by time t | P(T ≤ t) = 1 − e^(−mt) | Area to the left of t |
| Chance of lasting beyond t | P(T > t) = e^(−mt) | Area to the right of t |
| Mean | 1 ÷ m | Average life |
| Standard deviation | 1 ÷ m | Equal to the mean |

*Table: Formulas of the exponential distribution*

Here m = average failure rate per hour (एका तासात सरासरी किती बिघाड), t = time in hours and e = 2.718. **Mean time between failures** (दोन बिघाडांमधील सरासरी वेळ) is another name for the average life.

### Given data (पेपरमध्ये दिलेली माहिती)

- Mean life = 1 ÷ m = 110 hours.
- Required: P(T ≤ 25), the chance that the bulb works for 25 hours or less.
- Given value: e^(−0.23) = 0.7945.

### Solution (पायरी-पायरीने उत्तर)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Failure rate | m = 1 ÷ mean | 1 ÷ 110 | **0.00909 per hour** |
| 2. Exponent | m × t | 25 ÷ 110 = 0.227 | **≈ 0.23** |
| 3. Chance of lasting beyond 25 hours | P(T > 25) = e^(−mt) | e^(−0.23), given | **0.7945** |
| 4. Chance of at most 25 hours | P(T ≤ 25) = 1 − e^(−mt) | 1 − 0.7945 | **0.2055** |

**Final answer:** the probability that the bulb works for at most 25 hours is **0.2055, or about 20.6%**.

"At most 25 hours" (जास्तीत जास्त २५ तास) means that the bulb fails at or before 25 hours. So we need the left part of the curve, and e^(−mt) is subtracted from 1.

```mermaid
xychart-beta
    x-axis "Working time (hours)" ["0", "25", "50", "75", "100", "125", "150", "175", "200"]
    y-axis "P(bulb lasts longer)" 0 --> 1
    line [1, 0.797, 0.635, 0.506, 0.403, 0.321, 0.256, 0.204, 0.162]
```

*Figure: Share of bulbs still working after t hours. The fall up to 25 hours, about 0.20, is the required probability (draw this in the exam)*

### Check and note on rounding (उत्तर बरोबर का)

- *Check:* 0.2055 + 0.7945 = 1. A bulb either fails by 25 hours or lasts longer ✔
- The exact exponent is 0.2273. It gives 1 − 0.7967 = 0.2033. The small difference comes from rounding 0.2273 to 0.23. In the exam, use the value given in the paper: **0.2055**.

### Interpretation (उत्तराचा अर्थ)

1. About one bulb in five fails within the first 25 hours, though the average life is 110 hours.
2. This is because the curve is **positively skewed** (उजवीकडे लांब शेपूट असलेला). Many bulbs fail early, and a few last very long. These few pull the average up.
3. The chance of lasting beyond the average life of 110 hours is e⁻¹ = 0.368. So only about 37% of the bulbs reach their average life.

### When to use this distribution (हे वितरण कुठे वापरतात)

| Situation | What T measures |
|---|---|
| Machines and bulbs | Time until failure |
| Bank or shop counter | Time between two customers |
| Service desk | Time taken to serve one customer |

*Table: Common uses of the exponential distribution*

It is linked with the Poisson distribution (ठरावीक काळात घटना किती वेळा घडेल). Poisson counts the *number* of events in a period. The exponential measures the *time* until the next event.

### Example of use

*Example (hypothetical):* A shop sells 500 such bulbs and promises a free replacement if a bulb fails within 25 hours. It should expect about 500 × 0.2055 ≈ 103 claims. If one bulb costs ₹50, the cost is about 103 × 50 = ₹5,150. So the shop should add this cost to the price, or shorten the guarantee period.

### Conclusion

The chance that the bulb works for at most 25 hours is about 0.2055. A long average life does not mean that early failures are rare. A manager should use this probability, not the average alone, to fix a guarantee.

> **मराठीत समजून घ्या:** सरासरी आयुष्य ११० तास असले तरी प्रत्येक बल्ब तेवढा टिकत नाही. पाचपैकी साधारण एक बल्ब पहिल्या २५ तासांतच जातो. गाडीचे टायर सरासरी चार वर्षे टिकतात, पण एखादे पहिल्याच महिन्यात फुटते, तसेच हे आहे. "२५ तासांपेक्षा जास्त टिकेल" याची शक्यता ०.७९४५ दिली आहे. म्हणून "२५ तासांच्या आत जाईल" याची शक्यता १ मधून ती वजा करून मिळते.

<!-- -->

> **परीक्षेत लिहिताना:** (१) "At most" असेल तेव्हा 1 − e^(−mt); फक्त 0.7945 हे उत्तर लिहिणे ही नेहमीची चूक आहे. (२) m = 1 ÷ 110 ही पायरी दाखवा. (३) 25 ÷ 110 = 0.227 ≈ 0.23 लिहा, म्हणजे पेपरमधील किंमत का वापरली ते कळते. (४) एका ओळीत अर्थ लिहा: दर पाचपैकी एक बल्ब लवकर जातो.

*📘 Source: Block 2, Unit 7 "Continuous Probability Distributions" — §7.2–7.3*

## Q4. Explain the various criteria that are helpful in taking decisions, when the probability of occurrence of outcomes are not known. (शक्यता माहीत नसेल तेव्हा पर्याय कसा निवडायचा) [20 marks]

> **In short:** When probabilities are unknown, a manager can choose by pessimism, optimism, regret or equal likelihood. The choice depends on his temperament.

### Introduction

A decision maker selects one act (आपल्या हातातील पर्याय) out of many. The result depends on an outcome (पुढे प्रत्यक्ष घडणारी परिस्थिती) that he cannot control. If the probabilities are known, he can use the **expected monetary value** (शक्यतेनुसार काढलेला सरासरी फायदा).

For a new product or a new market, there may be no basis for any probability. Then other criteria are needed. All of them use only the **payoff table** (प्रत्येक पर्यायाचा प्रत्येक परिस्थितीतील फायदा).

### Example used for all criteria (सर्व निकषांसाठी एकच तक्ता)

*Example (from the book, Unit 8):* payoffs in ₹.

| Act | O1 | O2 | O3 | O4 | Minimum | Maximum | Average |
|---|---|---|---|---|---|---|---|
| A1 | 10 | 15 | 25 | 20 | 10 | 25 | 17.5 |
| A2 | 30 | 20 | 45 | 15 | **15** | 45 | 27.5 |
| A3 | 25 | 40 | 55 | 10 | 10 | **55** | **32.5** |

*Table: Payoff table with the figures needed (draw this in the exam)*

```mermaid
flowchart TD
    A["Probabilities not known"] --> B["Pessimism: maximin"]
    A --> C["Optimism: maximax, Hurwicz"]
    A --> D["Regret: minimax regret"]
    A --> E["Equal likelihood: Laplace"]
```

*Figure: Four criteria (draw this in the exam)*

### 1. Criterion of pessimism: maximin (वाईटात वाईट निकालांपैकी सर्वात बरा)

The decision maker believes that the worst will happen.

- *Rule:* find the minimum payoff of each act. Choose the act with the **largest minimum**.
- *Working:* minimums are 10, 15 and 10. The largest is 15, so choose **A2**.
- *Suits:* a careful person, or a small firm that cannot bear a loss. Its weakness is that good chances may be missed.

### 2. Criterion of optimism (चांगल्या निकालाला जास्त महत्त्व)

**(i) Maximax.** The decision maker believes that the best will happen.

- *Rule:* choose the act with the **largest maximum** payoff.
- *Working:* maximums are 25, 45 and 55. So choose **A3**.
- *Suits:* a person who is ready to take a large risk for a large gain. Its weakness is that it does not look at the possible loss.

**(ii) Hurwicz criterion.** Most people are neither fully hopeful nor fully fearful. So a **coefficient of optimism α** (आशावाद किती ते सांगणारा ० ते १ मधील आकडा) is used.

- *Rule:* weighted payoff = α × maximum + (1 − α) × minimum. Choose the highest.

| Act | Working with α = 0.6 | Weighted payoff |
|---|---|---|
| A1 | 0.6 × 25 + 0.4 × 10 | 19 |
| A2 | 0.6 × 45 + 0.4 × 15 | 33 |
| A3 | 0.6 × 55 + 0.4 × 10 | **37** |

So choose **A3**. If α = 1, it becomes maximax. If α = 0, it becomes maximin.

### 3. Criterion of regret: minimax regret (नंतरची हळहळ सर्वात कमी)

This was suggested by Savage. After the event we may feel sorry that we did not choose the best act.

- **Regret** (सर्वोत्तम निवड न केल्याने गमावलेला फायदा) = best payoff under that outcome − payoff actually received.
- *Rule:* find the maximum regret of each act. Choose the act with the **smallest maximum regret**.
- The best payoffs under O1 to O4 are 30, 40, 55 and 20.

| Act | O1 | O2 | O3 | O4 | Maximum regret |
|---|---|---|---|---|---|
| A1 | 20 | 25 | 30 | 0 | 30 |
| A2 | 0 | 20 | 10 | 5 | 20 |
| A3 | 5 | 0 | 0 | 10 | **10** |

The smallest is 10, so choose **A3**.

- *Suits:* a manager who will be judged later by what he could have earned.

### 4. Subjectivists' criterion: equal likelihood (सर्व निकाल सारखे शक्य मानणे)

This is linked with Laplace. We have no reason to think that one outcome is more likely than another. So all are given the same probability, here 1/4 each.

- *Rule:* find the simple average payoff of each act. Choose the highest.
- *Working:* 70 ÷ 4 = 17.5, 110 ÷ 4 = 27.5 and 130 ÷ 4 = 32.5. So choose **A3**.
- *Suits:* a manager who has no information at all about the future. Its weakness is that outcomes are rarely equally likely in real life.

### Comparison of the criteria (कोणता निकष कोणासाठी)

| Criterion | Attitude | Choice here |
|---|---|---|
| Maximin | Expects the worst | A2 |
| Maximax | Expects the best | A3 |
| Hurwicz, α = 0.6 | Between the two | A3 |
| Minimax regret | Wants the least regret | A3 |
| Equal likelihood | Treats all outcomes alike | A3 |

*Table: The same data can lead to different decisions*

### Conclusion

No criterion is right for everyone. Each has its own logic, and the choice depends on the temperament of the decision maker and on the loss he can bear. In our example four of the five rules choose A3, but a very careful person would choose A2.

> **मराठीत समजून घ्या:** शेतकऱ्याला पाऊस कसा पडेल ते माहीत नाही. भीती वाटणारा शेतकरी दुष्काळातही थोडे तरी उत्पन्न देणारे पीक घेतो. आशावादी शेतकरी चांगल्या पावसात सर्वात जास्त फायदा देणारे पीक घेतो. तिसरा विचार करतो की नंतर हळहळ कमी वाटेल असे पीक घ्यावे. चौथा सर्व प्रकारचा पाऊस सारखाच शक्य मानून सरासरी काढतो. म्हणून एकाच माहितीवर माणसांचे निर्णय वेगळे येतात.

<!-- -->

> **परीक्षेत लिहिताना:** (१) एकच छोटा तक्ता घेऊन सर्व निकष त्यावर लावून दाखवा. (२) Maximin म्हणजे सर्वांत लहान आकड्यांतील मोठा; maximax शी गोंधळ करू नका. (३) पश्चात्ताप तक्ता स्तंभानुसार काढा: त्या स्तंभातील सर्वोत्तम वजा तो आकडा. ओळीनुसार काढणे ही नेहमीची चूक आहे. (४) Hurwicz साठी α ची किंमत लिहा.

*📘 Source: Block 2, Unit 8 "Decision Theory" — §8.1–8.2, §8.6*

## Q5. The following observations constitute a random sample from an unknown population: 14, 19, 17, 20, 25. Estimate the mean and standard deviation of the population. (पाच आकड्यांवरून संपूर्ण समूहाचा अंदाज) [20 marks]

> **In short:** The sample mean, 19, estimates the population mean. Dividing by n − 1, s = √(66 ÷ 4) = 4.06 estimates the population standard deviation.

### Introduction

We do not know the population. We have only five observations from it. The true mean μ and the true standard deviation σ of the population are **parameters** (संपूर्ण समूहाचे खरे आकडे). The figures worked out from the sample are **statistics** (नमुन्यावरून काढलेले आकडे). We use the statistics to estimate the parameters. This is called **point estimation** (एकच आकडा सांगून केलेला अंदाज).

### Formulas used (अंदाजासाठी लागणारी सूत्रे)

| To estimate | Use | Formula |
|---|---|---|
| Population mean μ | Sample mean x̄ | x̄ = ΣX ÷ n |
| Population variance σ² (सरासरीपासूनच्या अंतरांच्या वर्गांची सरासरी) | Sample variance s² | s² = Σ(X − x̄)² ÷ (n − 1) |
| Population standard deviation σ | Sample standard deviation s | s = √s² |

*Table: Estimators (draw this in the exam)*

Here n = 5 is the sample size.

The sample is random, so each member of the population had a fair chance of being chosen. That is why these five values can speak for the whole population.

### Step 1: Estimate of the mean (संपूर्ण समूहाच्या सरासरीचा अंदाज)

x̄ = (14 + 19 + 17 + 20 + 25) ÷ 5 = 95 ÷ 5 = **19**

### Step 2: Working table (सरासरीपासूनची अंतरे आणि त्यांचे वर्ग)

| X | X − x̄ | (X − x̄)² |
|---|---|---|
| 14 | 14 − 19 = −5 | 25 |
| 19 | 19 − 19 = 0 | 0 |
| 17 | 17 − 19 = −2 | 4 |
| 20 | 20 − 19 = +1 | 1 |
| 25 | 25 − 19 = +6 | 36 |
| **ΣX = 95** | **0** | **66** |

*Table: Squared deviations (draw this in the exam)*

*Check:* the deviations add to zero, as they always must ✔

### Step 3: Estimate of the standard deviation (फैलावाचा अंदाज)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Degrees of freedom (किती आकडे मोकळेपणाने बदलू शकतात) | n − 1 | 5 − 1 | 4 |
| 2. Sample variance | Σ(X − x̄)² ÷ (n − 1) | 66 ÷ 4 | 16.5 |
| 3. Standard deviation | √s² | √16.5 | **4.06** |

**Final answer:** the estimated population mean is **19**, and the estimated population standard deviation is **4.06**.

### Why we divide by n − 1 and not by n (एकाने कमी का भागायचे)

1. The deviations should be taken from the true mean μ. But μ is not known, so we take them from x̄.
2. The sample mean is always in the middle of its own sample. So the deviations from it come out a little too small. The sum of their squares is the least possible for these five numbers.
3. If we divide by n, the variance is under-estimated. Dividing by the smaller number n − 1 corrects this.
4. So s² is an **unbiased estimate** (सरासरीने खऱ्या किमतीइतकाच येणारा अंदाज) of σ². Over many samples, its average is equal to σ².

| Divisor | Working | Result | When to use |
|---|---|---|---|
| n − 1 = 4 | √(66 ÷ 4) = √16.5 | **4.06** | To estimate σ of the population |
| n = 5 | √(66 ÷ 5) = √13.2 | 3.63 | Only if these five are the whole population |

The word "estimate" in the question tells us to use n − 1.

### How reliable is the estimate of the mean? (अंदाज किती भरवशाचा)

The **standard error** (नमुन्याची सरासरी साधारण किती हलते) of the mean = s ÷ √n = 4.06 ÷ √5 = 4.06 ÷ 2.236 = **1.82**.

So another sample of five may easily give a mean about 2 units higher or lower than 19. Five observations are very few. A larger sample would give a smaller standard error. If the sample is made four times as large, the standard error becomes about half. This is why a report should always state the sample size along with the estimate.

### Example of use

*Example (hypothetical):* The five numbers are the minutes taken by a bank clerk to serve five customers. The manager estimates that a customer needs 19 minutes on average, with a usual variation of about 4 minutes. For five customers in a row, he plans about 5 × 19 = 95 minutes. Before changing the number of counters, he should time more customers.

### Conclusion

The best single estimates from this sample are μ = 19 and σ = 4.06. The divisor n − 1 is used because the population mean itself is estimated from the same sample. The estimates are rough, as the sample is very small.

> **मराठीत समजून घ्या:** पोत्यातील तांदूळ कसा आहे हे पाहायला आपण मूठभर तांदूळ काढतो. इथेही पाच आकड्यांवरून संपूर्ण समूहाचा अंदाज घेतला आहे. मूठभर दाणे एकमेकांशी थोडे जास्त मिळतेजुळते असू शकतात, म्हणून त्यांचा फैलाव खऱ्यापेक्षा थोडा कमी दिसतो. ती कमी भरून काढण्यासाठी पाचऐवजी चारने भागतात. त्यामुळे फैलावाचा अंदाज खऱ्या आकड्याच्या जास्त जवळ जातो.

<!-- -->

> **परीक्षेत लिहिताना:** (१) "Estimate" हा शब्द आहे, म्हणून n − 1 = 4 ने भागा; 5 ने भागून 3.63 लिहिणे ही नेहमीची चूक आहे. (२) अंतरांची बेरीज शून्य येते हे दाखवा. (३) शेवटी वर्गमूळ घ्यायला विसरू नका: 16.5 हे विचरण आहे, उत्तर 4.06. (४) n − 1 का, ते दोन ओळींत नक्की लिहा.

*📘 Source: Block 3, Unit 10 "Sampling Distributions" — §10.2, §10.4, §10.7*

## Q6. Seven methods of imparting business education were ranked by the MBA students of two universities as follows. Calculate rank correlation coefficient. (दोन विद्यापीठांतील विद्यार्थ्यांच्या पसंतीचा क्रम किती जुळतो) [20 marks]

**The data (as given in the paper):**

| Method of teaching | I | II | III | IV | V | VI | VII |
|---|---|---|---|---|---|---|---|
| Rank by students of University A | 2 | 1 | 5 | 3 | 4 | 7 | 6 |
| Rank by students of University B | 1 | 3 | 2 | 4 | 7 | 5 | 6 |

> **In short:** The squared rank differences add to 28. So rₛ = 1 − 168 ÷ 336 = 0.5, a moderate positive agreement between the two universities.

### Introduction

Students of the two universities have not given marks. They have only put the seven methods in order. So the usual correlation coefficient of measured values does not suit this data. **Rank correlation** (दोन क्रमवारी किती जुळतात) is used. It shows how far two sets of ranks agree.

### Formula used (आधी सूत्र आणि चिन्हांचा अर्थ)

**Spearman's rank correlation coefficient: rₛ = 1 − 6Σd² ÷ [n(n² − 1)]**

- d = difference between the two ranks of the same method (दोन क्रमांकांतील फरक).
- Σd² = total of the squared differences.
- n = number of items ranked = 7 methods.

The value of rₛ lies between −1 and +1:

| Value of rₛ | Meaning |
|---|---|
| +1 | Both groups give exactly the same order |
| 0 | No agreement between the two orders |
| −1 | One order is exactly the reverse of the other |

*Table: How to read rₛ*

The differences are squared because plus and minus differences would cancel. Their simple total is always zero, whatever the ranks are.

### Working table (सूत्रासाठी लागणाऱ्या बेरजा)

| Method of teaching | Rank by University A (R₁) | Rank by University B (R₂) | d = R₁ − R₂ | d² |
|---|---|---|---|---|
| I | 2 | 1 | +1 | 1 |
| II | 1 | 3 | −2 | 4 |
| III | 5 | 2 | +3 | 9 |
| IV | 3 | 4 | −1 | 1 |
| V | 4 | 7 | −3 | 9 |
| VI | 7 | 5 | +2 | 4 |
| VII | 6 | 6 | 0 | 0 |
| **Total** | **28** | **28** | **Σd = 0** | **Σd² = 28** |

*Table: Rank differences (draw this in the exam)*

*Check:* the ranks 1 to 7 add to 28 for each university, and Σd = 0 ✔ No rank is repeated, so no correction for ties is needed.

### Solution (पायरी-पायरीने उत्तर)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Top of the fraction | 6Σd² | 6 × 28 | 168 |
| 2. Bottom of the fraction | n(n² − 1) | 7 × (49 − 1) = 7 × 48 | 336 |
| 3. Fraction | Step 1 ÷ Step 2 | 168 ÷ 336 | 0.5 |
| 4. Coefficient | 1 − Step 3 | 1 − 0.5 | **0.5** |

**Final answer:** the rank correlation coefficient is **rₛ = +0.5**.

### Interpretation (उत्तराचा अर्थ)

1. **Positive and moderate.** The two groups agree to some extent, but not strongly.
2. **Where they agree.** Method VII is 6th in both lists. Methods I and IV differ by only one place.
3. **Where they differ.** Methods III and V differ by three places. University B likes method III much more than A does, and method V much less.

### Is the agreement real or by chance? (जुळणी खरी की योगायोग)

**t = rₛ × √[(n − 2) ÷ (1 − rₛ²)]** = 0.5 × √(5 ÷ 0.75) = 0.5 × 2.582 = **1.29**

The table value of t at 5% for 7 − 2 = 5 degrees of freedom (मोकळेपणाने बदलू शकणारे आकडे) is 2.571. As 1.29 is smaller, the agreement is **not statistically significant** (योगायोगानेही एवढे येऊ शकते). With only seven methods, chance can give such a value. This step is not asked, so write it only if time is left.

### If two methods had the same rank (दोघांना एकच क्रमांक मिळाला तर)

In this data there are no ties. If two methods shared the 3rd and 4th places, each would get (3 + 4) ÷ 2 = 3.5. Then (t³ − t) ÷ 12 is added to Σd² for each tie, where t is the number of tied items. For two items it is (8 − 2) ÷ 12 = 0.5.

### Example of use

*Example (hypothetical):* A business school wants to choose teaching methods for students of both universities. It can use the methods that stand high in both lists, such as I and II. For methods III and V it should ask the students separately, because their views differ.

Rank correlation is also used in food tasting, beauty contests, interviews and attitude surveys, where things can be ranked but not measured.

### Conclusion

The rank correlation coefficient is 0.5. There is a moderate positive agreement between the students of the two universities. They broadly like the same methods, but there are clear differences about methods III and V.

> **मराठीत समजून घ्या:** घरातील दोन मुलांना सात भाज्या आवडीनुसार क्रमाने लिहायला सांगा. दोघांचा क्रम तोच आला तर उत्तर +१, अगदी उलट आला तर −१. प्रत्येक भाजीच्या दोन क्रमांकांत किती फरक आहे ते पाहतात, त्याचा वर्ग करतात आणि बेरीज सूत्रात टाकतात. फरक जितका मोठा, तितके उत्तर कमी. इथे उत्तर ०.५ आले, म्हणजे आवडीनिवडी काही प्रमाणात जुळतात, पूर्ण नाहीत.

<!-- -->

> **परीक्षेत लिहिताना:** (१) सूत्रातील "1 −" आणि "6" विसरू नका; 0.5 हे दोन्हीकडे सारखे येत असल्याने ही चूक लक्षात येत नाही. (२) Σd = 0 हा ताळा तक्त्याखाली लिहा. (३) n(n² − 1) = 7 × 48 = 336 वेगळे दाखवा. (४) शेवटी "moderate positive agreement" असा अर्थ लिहा.

*📘 Source: Block 4, Unit 14 "Correlation" — §14.4*

## Q7. Write short notes on any three of the following: (a) Histogram (b) Pascal Distribution (c) Central Limit Theorem (d) Variety of regression models (e) Box-Jenkins model for time series (पाचपैकी कोणत्याही तीन विषयांवर छोटी टीप) [20 marks]

> **In short:** These notes cover a chart of grouped data, trials needed for fixed successes, the normal shape of sample means, forms of regression, and a step-by-step forecasting method.

*All five notes are given here. In the exam write any three (about 6 to 7 marks each).*

### (a) Histogram (चिकटलेल्या खांबांचा आलेख, क्षेत्रफळ म्हणजे संख्या)

A **histogram** is a graph of a continuous frequency distribution (१०–२०, २०–३० अशा गटांत किती आकडे ते दाखवणारा तक्ता). It is made of rectangles that touch each other.

1. The class limits are marked on the X-axis, and the frequencies on the Y-axis.
2. The **area** of each rectangle is proportional to the frequency of its class.
3. If all classes have the same width, the height is simply the frequency.
4. If the widths are unequal, the height is adjusted: **(frequency ÷ class width) × smallest class width**.

*Example (hypothetical):* 24 workers earn between ₹20,000 and ₹40,000, and the smallest class width is ₹10,000. Height = (24 ÷ 20,000) × 10,000 = 12, not 24.

| Point | Histogram | Bar diagram |
|---|---|---|
| Bars | Touch each other | Stand apart |
| Value shown by | Area | Length |
| Used for | Continuous classes | Separate items or years |

*Uses:* it shows the shape of the data at one look. The mode (सर्वात जास्त वेळा येणारी किंमत) can be found from the tallest rectangle. A frequency polygon is drawn by joining the mid-points of the tops.

### (b) Pascal Distribution (ठरावीक यशासाठी किती प्रयत्न लागतील)

The **Pascal distribution** gives the probability that exactly n trials are needed to get r successes. The trials are Bernoulli trials (दोनच निकाल, सारखी शक्यता, स्वतंत्र प्रयत्न), each with the same chance of success p.

**f(n) = ⁽ⁿ⁻¹⁾C₍ᵣ₋₁₎ × p^r × q^(n − r)**, n = r, r + 1, r + 2, …

- *Why:* the last trial must be a success. The first n − 1 trials must have exactly r − 1 successes, in any order.
- **Mean = r ÷ p** and **Variance = rq ÷ p²**, where q = 1 − p.

| Point | Binomial | Pascal |
|---|---|---|
| Fixed | Number of trials n | Number of successes r |
| Random (नशिबावर ठरणारे) | Number of successes | Number of trials |
| Mean | np | r ÷ p |

*Example (hypothetical):* A machine makes good pieces with p = 0.8. The chance that the 5th good piece comes exactly on the 7th trial = ⁶C₄ × 0.8⁵ × 0.2² = 15 × 0.32768 × 0.04 = **0.1966**. On average 5 ÷ 0.8 = 6.25 pieces must be made to get 5 good ones.

*Use:* it helps to decide how many pieces to make, or how many customers to visit, to reach a target.

### (c) Central Limit Theorem (नमुना मोठा असला की सरासरी घंटाकृती पसरते)

Take many random samples of the same size n from a population with mean μ and standard deviation σ. Find the mean x̄ of each sample. The **Central Limit Theorem** says:

*If n is large, the sample mean x̄ is approximately normal, with mean μ and standard deviation σ ÷ √n, whatever the shape of the population.*

- σ ÷ √n is called the standard error (नमुन्याची सरासरी साधारण किती हलते).
- n above 30 is generally taken as large enough.
- If the population is itself normal, x̄ is normal for any n.

*Why it is important:*

1. We need not know the shape of the population.
2. Normal tables can be used for most business samples.
3. Large-sample confidence intervals and z tests are based on it.

*Example (hypothetical):* The incomes in a town are skewed (एका बाजूला झुकलेले), with mean ₹20,000 and σ = ₹6,000. For samples of 100 persons, the sample mean is nearly normal, with standard error 6,000 ÷ √100 = ₹600. So about 95% of such samples have a mean within 20,000 ± 1.96 × 600, that is ₹18,824 to ₹21,176.

### (d) Variety of regression models (सरळ रेषेशिवाय इतर सूत्रे)

**Regression** (एकावरून दुसऱ्याचा अंदाज काढणारे सूत्र) is not limited to a straight line. Least squares (चुकांच्या वर्गांची बेरीज सर्वात कमी ठेवणे) can fit many forms:

| Model | Form | Use |
|---|---|---|
| Straight line | Y = β₀ + β₁X + ε | One cause, steady change |
| Seasonal | F(t) = a + u cos(2πt/N) + v sin(2πt/N) | Woollens, desert coolers |
| Seasonal with trend | Adds the term bt | Seasonal sales that also grow |
| Multiple | Y = β₀ + β₁X₁ + β₂X₂ + … + ε | Many causes, such as tyre demand |
| Polynomial | Y = β₀ + β₁X + β₂X² + ε | Curved relation |
| Multiplicative | Y = aX₁^b X₂^c ε | Made linear by taking logs |

*Table: Common regression models (draw this in the exam)*

- "Linear" means linear in the unknown constants, not in X. So the polynomial model is also linear.
- The multiplicative model is **intrinsically linear** (लघुगणक घेतले की सरळ रेषेचे होणारे).
- Some models stay non-linear even after taking logs. They need repeated trial methods.

*Example (from the book):* tyre demand is linked to petrol sales three months ago, vehicle registrations six months ago and this month's vehicle production target.

### (e) Box-Jenkins model for time series (तपासत-सुधारत योग्य सूत्र निवडणे)

Box and Jenkins (1976) gave a method of choosing the best model for a **time series** (ठरावीक अंतराने नोंदलेले आकडे) and using it to forecast.

A series must first be **stationary** (ठरावीक सरासरीभोवतीच फिरणारी). If it has a trend, it is made stationary by differencing (लागोपाठच्या आकड्यांतील फरक घेणे).

| Model | The present value depends on |
|---|---|
| AR(p): auto-regressive | Its own p past values |
| MA(q): moving average | The present and q past random shocks |
| ARMA(p, q) | Both of these |
| ARIMA(p, d, q) | Both, after differencing d times |

```mermaid
flowchart TD
    A["Identify a model"] --> B["Estimate its constants"]
    B --> C["Check the model"]
    C -->|"Not good"| A
    C -->|"Good"| D["Use it to forecast"]
```

*Figure: The Box-Jenkins cycle (draw this in the exam)*

*Merit:* it usually gives good short-term forecasts. *Limit:* it needs much past data, a computer and skill.

*Example:* a dairy can use its daily sales of the past two years to forecast the next week.

### Conclusion

The histogram shows the shape of data, and the Central Limit Theorem explains why sample means can be treated as normal. The Pascal distribution plans the number of trials. Regression and Box-Jenkins models turn past data into forecasts.

> **मराठीत समजून घ्या:** एका शिंप्याकडे रोज कधी पाच तर कधी पन्नास शर्ट येतात; दिवसागणिक आकडा खूप बदलतो. पण दर महिन्याची रोजची सरासरी काढली तर ती जवळजवळ सारखीच येते, आणि अनेक महिन्यांच्या सरासरींचा आलेख घंटेसारखा दिसतो. हेच केंद्रीय सीमा प्रमेय. म्हणून मोठा नमुना असेल तर मूळ आकडे कसेही पसरलेले असले तरी सरासरीबद्दल खात्रीने बोलता येते.

<!-- -->

> **परीक्षेत लिहिताना:** (१) फक्त तीन टिपा लिहा; प्रत्येकीला सुमारे ११ मिनिटे द्या. (२) (a) मध्ये ३-४ खांबांची आकृती, (e) मध्ये पायऱ्यांचे चक्र काढा. (३) (b) मध्ये सूत्र, mean आणि variance तिन्ही द्या. (४) नेहमीची चूक: केंद्रीय सीमा प्रमेयात "मूळ समूह घंटाकृती होतो" असे लिहिणे; घंटाकृती होते ती नमुन्यांची सरासरी.

*📘 Source: Block 1, Unit 2 "Presentation of Data" — §2.9; Block 2, Unit 6 "Discrete Probability Distributions" — §6.5; Block 3, Unit 10 "Sampling Distributions" — §10.3; Block 4, Unit 15 "Regression" — §15.5; Unit 16 "Time Series Analysis" — §16.5*
