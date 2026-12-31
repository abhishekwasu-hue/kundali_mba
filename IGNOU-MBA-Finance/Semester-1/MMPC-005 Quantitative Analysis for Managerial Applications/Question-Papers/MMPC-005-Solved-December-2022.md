# MMPC-005: Quantitative Analysis for Managerial Applications — Solved Paper, December 2022

*3 hours · 100 marks · Section A: any four of six questions (15 marks each) · Section B: both questions compulsory (20 marks each) · calculator allowed · weightage 70%*

## Paper at a glance (या पेपरमध्ये काय विचारले)

| Q | Topic | Unit | Type | Asked in how many papers |
|---|---|---|---|---|
| 1 (Section A) | Arithmetic mean: comment and mathematical properties | U3 | Theory | 2 of 10 |
| 2 (Section A) | Exponential distribution: life of a bulb | U7 | Numerical | 3 of 10 |
| 3 (Section A) | Standard deviation of a grouped distribution | U4 | Numerical | 3 of 10 |
| 4 (Section A) | Correlation coefficient; types of association | U14 | Theory | 6 of 10 |
| 5 (Section A) | Chi-square distribution; independence; goodness of fit | U12 | Theory | 4 of 10 |
| 6 (a) (Section A) | Guidelines for choosing the classes | U2 | Short note | 2 of 10 |
| 6 (b) | Poisson distribution | U6 | Short note | 1 of 10 |
| 6 (c) | Two-tailed test | U11 | Short note | 2 of 10 |
| 6 (d) | Type I and Type II errors | U11 | Short note | 3 of 10 |
| 6 (e) | Rank correlation | U14 | Short note | 4 of 10 (as a sum 3 of 10) |
| 7 (Section B) | Karl Pearson's coefficient of correlation | U14 | Numerical | 6 of 10 |
| 8 (Section B) | Bernoulli process and binomial distribution | U6 | Theory with small sum | 4 of 10 |

*Table: Counted from the 10 question papers, December 2021 to June 2026.*

> **परीक्षेत लिहिताना:** Q7 आणि Q8 सक्तीचे आहेत, म्हणून ते आधी सोडवा. पहिल्या विभागातून Q2 आणि Q3 ही लहान गणिते घ्या; त्यांचे उत्तर तपासता येते. उरलेले दोन प्रश्न Q1, Q4, Q5, Q6 यांतून निवडा. वेळ अशी वाटा: प्रश्न निवडणे ५ मिनिटे, चार उत्तरे × २५ मिनिटे = १०० मिनिटे, दोन उत्तरे × ३५ मिनिटे = ७० मिनिटे, शेवटची तपासणी ५ मिनिटे; एकूण १८० मिनिटे.

## Q1. "The arithmetic mean is the most commonly used and readily understood measure of central tendency." Do you agree? Comment. Also, explain the mathematical properties of arithmetic mean. (सरासरी सर्वांत लोकप्रिय का, आणि तिचे गणिती नियम) [15 marks]

> **In short:** Yes, the mean is simple and uses every value, so it is used most. But extreme values can make it misleading. It has four useful mathematical properties.

### Introduction

A measure of central tendency (सर्व आकड्यांचा एकच प्रतिनिधी आकडा) is one value that represents the whole data. The common ones are the mean, the median (क्रमाने लावल्यावर मधला आकडा) and the mode (सर्वात जास्त वेळा येणारा आकडा).

### Meaning of arithmetic mean (सगळ्यांची बेरीज भागिले एकूण संख्या)

The **arithmetic mean** is the sum of all observations divided by their number.

| Data | Formula |
|---|---|
| Ungrouped | x̄ = ΣX ÷ N |
| Grouped, direct method | x̄ = ΣfX ÷ N |
| Grouped, short-cut method | x̄ = A + (Σfd ÷ N) × i, where d = (X − A) ÷ i |

*Table: Formulas of the mean (draw this in the exam)*

Here X = value or mid-point of a class (गटाचा मध्य), f = frequency (तो आकडा किती वेळा आला), N = total frequency, A = assumed mean (हिशेब सोपा करायला धरलेली सरासरी) and i = class width.

### Do I agree? Comment on the statement (विधान बरोबर आहे का)

Yes, I agree, but with some limits.

**Why it is used and understood the most**

1. **Easy.** Everyone knows the idea of an average, such as average marks or average daily sales.
2. **Uses every value.** No observation is left out.
3. **One definite answer.** It is rigidly defined (नियम ठरलेला, म्हणून उत्तर सर्वांचे सारखेच).
4. **Useful for further work.** Combined mean, standard deviation and correlation are built on it.
5. **Stable.** It changes less from sample to sample than the median or the mode.

**Where it can mislead**

1. **Extreme values pull it.** Nine clerks earn ₹20,000 each and one director earns ₹5,00,000. The mean is ₹6,80,000 ÷ 10 = ₹68,000, but nobody earns near it. The median, ₹20,000, is a better picture.
2. **Open-end classes** (पहिल्या किंवा शेवटच्या गटाला टोक नाही), such as "above 60", have no mid-point.
3. **It may be an impossible value,** such as 2.4 children per family.
4. **Speeds and growth rates** need the harmonic mean and the geometric mean.

### Mathematical properties of arithmetic mean (सरासरीबद्दल नेहमी खरे ठरणारे नियम)

1. **Sum of deviations is zero:** Σ(X − x̄) = 0. Plus and minus differences from the mean cancel each other. For 25, 27, 24, 23 and 26 the mean is 25. The deviations 0, +2, −1, −2 and +1 add to 0. So the mean is the point of balance of the data.
2. **Sum of squared deviations is the least:** Σ(X − x̄)² is smaller than the sum of squares taken from any other value. In the same example it is 0 + 4 + 1 + 4 + 1 = 10. From 24 it is 1 + 9 + 0 + 1 + 4 = 15. This is why the standard deviation is measured from the mean.
3. **Combined mean** (दोन गटांची मिळून एक सरासरी): means of two groups can be joined into one.

    **x̄₁₂ = (N₁x̄₁ + N₂x̄₂) ÷ (N₁ + N₂)**

    Suppose 40 workers earn ₹20,000 on average and 60 earn ₹25,000. Combined mean = (8,00,000 + 15,00,000) ÷ 100 = **₹23,000**.
4. **Change by a constant:** if ₹500 is added to every salary, the mean also rises by ₹500. If every value is doubled, the mean is doubled. The short-cut method is based on this.

### Example

*Example (hypothetical):* A shop sells goods of ₹8,000, ₹10,000, ₹9,000 and ₹13,000 on four days. Mean = 40,000 ÷ 4 = ₹10,000 a day. The deviations −2,000, 0, −1,000 and +3,000 add to zero, as property 1 says.

### Conclusion

The statement is correct for most ordinary data. The mean is simple, complete and suitable for further calculation. When the data have extreme values or open-end classes, the median or the mode should be used.

> **मराठीत समजून घ्या:** दुकानाची आठवड्याची विक्री सात दिवसांत सारखी वाटली, तर रोज किती झाली असती, ते सरासरी सांगते. म्हणून ती सर्वांना लगेच कळते. पण गावात एक कोट्यधीश राहायला आला की गावाचे सरासरी उत्पन्न अचानक वाढते, बाकीचे लोक मात्र तेवढेच गरीब राहतात. म्हणून टोकाचे आकडे असतील तेव्हा मधल्या माणसाचे उत्पन्न पाहणे जास्त योग्य ठरते.

<!-- -->

> **परीक्षेत लिहिताना:** (१) "Yes, I agree, with limits" असे स्पष्ट मत लिहा; फक्त फायदे लिहू नका. (२) प्रत्येक गणिती नियमासोबत ४-५ आकड्यांचे छोटे उदाहरण द्या. (३) नेहमीची चूक: फायदे-तोटे आणि गणिती नियम एकत्र मिसळणे; दोन्हींना वेगळी शीर्षके द्या.

*📘 Source: Block 1, Unit 3 "Measures of Central Tendency" — §3.2–3.5*

## Q2. The distribution of the total time a light bulb will burn from the moment it is first put into service is known to be exponential with mean time between failure of the bulbs equal to 1000 hrs. What is the probability that a bulb will burn more than 1000 hours? (Given e = 2.718) (बल्ब सरासरी आयुष्यापेक्षा जास्त टिकण्याची शक्यता) [15 marks]

> **In short:** For an exponential life, P(T > t) = e^(−mt). With m = 0.001 and t = 1,000 the answer is e⁻¹ = 0.368, or about 37%.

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

- Mean life = 1 ÷ m = 1,000 hours.
- Required: P(T > 1,000), the chance that a bulb burns for more than 1,000 hours.

### Solution (पायरी-पायरीने उत्तर)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Failure rate | m = 1 ÷ mean | 1 ÷ 1,000 | **0.001 per hour** |
| 2. Exponent | m × t | 0.001 × 1,000 | **1** |
| 3. Probability | P(T > t) = e^(−mt) | e⁻¹ = 1 ÷ 2.718 | **0.368** |

**Final answer:** the probability that a bulb burns for more than 1,000 hours is **0.368, or about 36.8%**.

```mermaid
xychart-beta
    x-axis "Burning time (hours)" ["0", "500", "1000", "1500", "2000", "2500", "3000"]
    y-axis "P(bulb lasts longer)" 0 --> 1
    line [1, 0.607, 0.368, 0.223, 0.135, 0.082, 0.050]
```

*Figure: Share of bulbs still burning after t hours; at 1,000 hours it is 0.368 (draw this in the exam)*

### Check and meaning of the answer (उत्तर बरोबर का, आणि त्याचा अर्थ)

- *Check:* P(T ≤ 1,000) = 1 − 0.368 = 0.632. The two chances add to 0.632 + 0.368 = 1 ✔
- About 37 bulbs in 100 burn beyond their average life. About 63 fail before it.
- The answer is not 50%, because the curve is not symmetrical. It is **positively skewed** (उजवीकडे लांब शेपूट असलेले). Many bulbs fail early, and a few last very long. These few pull the average up.

### Example

*Example (hypothetical):* A housing society fits 200 such bulbs. After 1,000 hours, about 200 × 0.368 ≈ 74 bulbs will still be burning. About 126 will have failed. So the society should keep about 126 spare bulbs for this period, if each failed bulb is replaced once.

The same formula can be used for the time between machine breakdowns, the gap between two customers, or the length of a telephone call.

### Conclusion

The chance that a bulb burns for more than its mean life of 1,000 hours is e⁻¹, or about 0.368. This result is true for every exponential distribution, whatever the mean is. It warns a manager not to treat the average life as a guaranteed life.

> **मराठीत समजून घ्या:** सरासरी आयुष्य १,००० तास म्हणजे प्रत्येक बल्ब तेवढा टिकतो असे नाही. बरेच बल्ब लवकर जातात आणि थोडे खूप काळ टिकतात; त्या थोड्यांमुळे सरासरी वर जाते. गावात बहुतेक शेतकऱ्यांकडे कमी जमीन आणि दोघा-तिघांकडे खूप जमीन असली, तर सरासरीपेक्षा जास्त जमीन असणारे लोक कमीच असतात. तसेच इथे शंभरपैकी साधारण ३७ बल्बच सरासरीच्या पुढे जातात.

<!-- -->

> **परीक्षेत लिहिताना:** (१) आधी m = १ ÷ सरासरी काढा; m साठी १,००० वापरणे ही नेहमीची चूक आहे. (२) "More than" साठी e^(−mt) आणि "at most" साठी 1 − e^(−mt). (३) पेपरमध्ये e = 2.718 दिले आहे, म्हणून 1 ÷ 2.718 ही पायरी दाखवा. (४) उतरत्या वक्राची आकृती काढून १,००० च्या उजवीकडचा भाग रंगवा.

*📘 Source: Block 2, Unit 7 "Continuous Probability Distributions" — §7.2–7.3*

## Q3. Calculate the standard deviation of the following distribution. (वयाचे आकडे सरासरीपासून साधारण किती दूर पसरले) [15 marks]

**The data (as given in the paper):**

| Age | 20–25 | 25–30 | 30–35 | 35–40 | 40–45 | 45–50 |
|---|---|---|---|---|---|---|
| No. of persons | 170 | 110 | 80 | 45 | 40 | 35 |

> **In short:** By the step-deviation method with A = 32.5 and i = 5, the mean age is 30.21 years and the standard deviation is 7.94 years.

### Introduction

**Standard deviation** (आकडे सरासरीपासून साधारण किती दूर पसरले), written σ, is the most widely used measure of variation. It is the square root of the average of the squared deviations from the mean. Its square is the variance (त्या अंतरांच्या वर्गांची सरासरी).

A small σ means the values lie close to the mean. A large σ means they are widely spread.

### Why this measure is preferred (फैलावाची इतर मापे असताना हेच का)

1. It uses every value, while the range uses only two values.
2. Squaring removes the minus signs in a proper way. Without squaring, the deviations always add to zero.
3. It is needed for the normal curve, sampling and correlation.

### Formula used (आधी सूत्र आणि चिन्हांचा अर्थ)

**σ = √[Σfd² ÷ N − (Σfd ÷ N)²] × i**, where **d = (X − A) ÷ i**

- X = mid-point of the class (गटाचा मध्य) and f = frequency.
- A = assumed mean (हिशेब सोपा करायला धरलेली सरासरी) = 32.5.
- i = class width (गटाची रुंदी) = 5, and N = total number of persons.
- d = step deviation (A पासून किती गट दूर).

This short-cut is used because it keeps the figures small. The mid-point of a middle class is taken as A, so that some d values are negative and some are positive.

### Working table (सूत्रासाठी लागणाऱ्या बेरजा)

| Age | X | f | d = (X − 32.5) ÷ 5 | fd | fd² |
|---|---|---|---|---|---|
| 20–25 | 22.5 | 170 | −2 | −340 | 680 |
| 25–30 | 27.5 | 110 | −1 | −110 | 110 |
| 30–35 | 32.5 | 80 | 0 | 0 | 0 |
| 35–40 | 37.5 | 45 | +1 | +45 | 45 |
| 40–45 | 42.5 | 40 | +2 | +80 | 160 |
| 45–50 | 47.5 | 35 | +3 | +105 | 315 |
| **Total** | | **N = 480** | | **Σfd = −220** | **Σfd² = 1,310** |

*Table: Step-deviation working (draw this in the exam)*

### Solution (पायरी-पायरीने उत्तर)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Mean of squares | Σfd² ÷ N | 1,310 ÷ 480 | 2.7292 |
| 2. Mean of d | Σfd ÷ N | −220 ÷ 480 | −0.4583 |
| 3. Its square | (Σfd ÷ N)² | (−0.4583)² | 0.2101 |
| 4. Difference | Step 1 − Step 3 | 2.7292 − 0.2101 | 2.5191 |
| 5. Square root | √ of Step 4 | √2.5191 | 1.5872 |
| 6. Standard deviation | Step 5 × i | 1.5872 × 5 | **7.94 years** |

**Final answer:** the standard deviation of age is **σ = 7.94 years**.

### Mean, variance and check (सरासरी, विचरण आणि ताळा)

| Item | Working | Answer |
|---|---|---|
| Mean | 32.5 + (−220 ÷ 480) × 5 = 32.5 − 2.29 | 30.21 years |
| Variance | 2.5191 × 25 | 62.98 |
| Coefficient of variation (फैलाव सरासरीच्या किती टक्के) | 7.94 ÷ 30.21 × 100 | 26.3% |

*Check by the direct method:* ΣfX = 14,500 and ΣfX² = 4,68,250. So σ = √(4,68,250 ÷ 480 − (14,500 ÷ 480)²) = √(975.52 − 912.54) = √62.98 = 7.94 ✔

### What the answer tells the manager (या आकड्याचा उपयोग)

- The average age is about 30 years. A typical person is about 8 years away from it.
- 280 of the 480 persons are below 30. So the group is young, with a longer tail on the older side.
- *Example (hypothetical):* Another branch has the same mean age but σ = 4 years. Its staff are closer in age. One common training plan would suit that branch better than this one.

### Conclusion

The ages have a mean of 30.21 years and a standard deviation of 7.94 years. The spread is about 26% of the mean, so the ages differ quite a lot. The step-deviation method gives the same answer as the direct method, with much smaller figures.

> **मराठीत समजून घ्या:** दोन बसथांबे घ्या. दोन्हीकडे बस सरासरी दहा मिनिटांनी येते. एका ठिकाणी ती नेहमी ९ ते ११ मिनिटांत येते, दुसऱ्या ठिकाणी कधी २ तर कधी २० मिनिटांनी. सरासरी सारखी असली तरी फैलाव वेगळा आहे. हा फैलाव एका आकड्यात सांगणारे माप म्हणजे प्रमाणित विचलन. इथे लोकांचे वय सरासरी ३० च्या आसपास साधारण ८ वर्षे कमी-जास्त आहे.

<!-- -->

> **परीक्षेत लिहिताना:** (१) fd² काढताना f × d × d करा; (fd)² करू नका. (२) शेवटी i = 5 ने गुणायला विसरू नका; ही सर्वांत नेहमीची चूक आहे. (३) (Σfd ÷ N)² नेहमी वजा होते, Σfd उणे असली तरीही. (४) उत्तरासोबत "years" हे एकक लिहा.

*📘 Source: Block 1, Unit 4 "Measures of Variation and Skewness" — §4.8–4.9*

## Q4. What do you understand by 'Correlation Coefficient'? Discuss the different types of association between variables. (दोन गोष्टींचे नाते किती घट्ट, आणि ते कोणकोणत्या प्रकारचे) [15 marks]

> **In short:** The correlation coefficient r measures how strongly two variables move together in a straight line. It lies from −1 to +1, and its sign shows the direction.

### Introduction

A manager often asks whether two things are related: advertising and sales, or price and demand. **Correlation** (दोन गोष्टी एकत्र कशा बदलतात) studies such an association. A scatter diagram (प्रत्येक जोडीचा एक ठिपका असलेला आलेख) shows it as a picture. The correlation coefficient gives it as a number.

### Meaning of correlation coefficient (नात्याची ताकद एका आकड्यात)

**Karl Pearson's coefficient of correlation, r,** measures the strength and the direction of a straight-line relation between X and Y.

**r = Σxy ÷ √(Σx² × Σy²)**, where x = X − X̄ and y = Y − Ȳ

Another form is covariance (दोन्ही आकडे सरासरीपासून एकत्र किती सरकतात) divided by the product of the two standard deviations.

**Properties of r**

1. It always lies between −1 and +1.
2. It is a pure number. It has no unit such as ₹ or kg.
3. It does not change if a constant is added to all values, or if all are multiplied by a positive constant.
4. The correlation of X with Y is the same as that of Y with X.
5. r = 0 means no *linear* relation. A curved relation may still exist.

### Types of association between variables (नात्याचे प्रकार, ठिपक्यांवरून)

```mermaid
flowchart TD
    A["Scatter diagram"] --> B["Dots rise: positive, r above 0"]
    A --> C["Dots fall: negative, r below 0"]
    A --> D["No pattern: zero, r = 0"]
    A --> E["Dots on a curve: non-linear"]
```

*Figure: Reading the type of association from a scatter diagram (in the exam, draw the dots for each type)*

| Type | Pattern of dots | Value of r | Example |
|---|---|---|---|
| Perfect positive (दोन्ही नेमके एकत्र वाढतात) | All on one rising line | +1 | Litres of petrol bought and the bill |
| High or low positive | Close to, or loosely around, a rising line | Between 0 and +1 | Advertising and sales |
| Zero correlation (सरळ नाते नाही) | Scattered everywhere | 0 | Shoe size and marks |
| High or low negative | Close to, or loosely around, a falling line | Between −1 and 0 | Price and demand |
| Perfect negative (एक वाढला की दुसरा नेमका घटतो) | All on one falling line | −1 | Amount spent and cash left from a fixed sum |

*Table: Types of association and the value of r*

1. **Positive association.** Both variables move in the same direction. Income and spending usually rise together.
2. **Negative association.** They move in opposite directions. When the price of tomatoes rises, people buy less.
3. **No association.** A change in one tells nothing about the other.
4. **Linear and non-linear association.** In a linear relation the dots lie around a straight line. In a non-linear one they lie around a curve. Crop yield rises with fertiliser, but falls after too much of it. There r may be near zero though the relation is strong.
5. **Spurious association** (काहीच नाते नसताना दिसणारा सहसंबंध). Two unrelated series may show a high r by chance, or because a third factor affects both.

### Caution in using r (आकडा मिळाल्यावर घ्यायची काळजी)

- **Correlation is not causation** (एकत्र बदलणे म्हणजे कारण असणे नव्हे). A high r does not prove that X causes Y.
- In a small sample a high r may be due to chance. It is tested with t = r√(n − 2) ÷ √(1 − r²), with n − 2 degrees of freedom.

### Example

*Example (hypothetical):* A two-wheeler dealer finds r = 0.88 between advertisements and scooters sold in 8 months. This is a high positive association. But both were high in the Dussehra and Diwali months. So the festival season may be the real cause.

### Conclusion

The correlation coefficient tells the direction and strength of a linear relation in one number. The scatter diagram shows its type. A manager should use both, and should look for the reason before taking a decision.

> **मराठीत समजून घ्या:** पावसाळ्यात पाऊस वाढला की छत्र्यांची विक्री वाढते; दोन्ही एकाच दिशेने जातात, हे धन नाते. थंडी वाढली की थंड पेयांची विक्री घटते; दिशा उलट, हे ऋण नाते. माणसाच्या चपलेचे माप आणि त्याचे गुण यांत काहीच नाते नसते. हे नाते किती घट्ट आहे ते −१ ते +१ या आकड्याने कळते. मात्र दोन गोष्टी एकत्र वाढल्या म्हणून एकीमुळे दुसरी झाली, असे लगेच म्हणता येत नाही.

<!-- -->

> **परीक्षेत लिहिताना:** (१) r चे सूत्र आणि −१ ते +१ ही मर्यादा सुरुवातीलाच लिहा. (२) +१, −१, ० आणि वक्र अशा चार छोट्या ठिपक्यांच्या आकृत्या काढा. (३) नेहमीची चूक: r = 0 म्हणजे "काहीच नाते नाही" असे लिहिणे. बरोबर वाक्य: "no linear relation".

*📘 Source: Block 4, Unit 14 "Correlation" — §14.1–14.3, §14.5*

## Q5. Explain the 'Chi-square distribution'. Explain how would you use it in testing independence of categorised data and testing the goodness of fit. (मोजलेल्या संख्या अपेक्षेशी जुळतात का ते तपासणे) [15 marks]

> **In short:** Chi-square is the distribution of a sum of squared standard normal values. It compares observed and expected counts, to test a relation between two attributes or the fit of a distribution.

### Introduction

Many business data are only counts: how many customers liked a brand, or how many defects came in each shift. The chi-square (χ²) test checks whether such counts differ from what we expect by more than chance.

### Chi-square distribution (वर्गांच्या बेरजेचे, कधीच उणे न होणारे वितरण)

If z is a standard normal variable (सरासरी ० आणि विचलन १ असलेली राशी), then z² has a chi-square distribution with 1 degree of freedom. The sum of v independent z² values has a chi-square distribution with **v degrees of freedom** (किती आकडे मोकळेपणाने बदलू शकतात).

1. It is never negative, because it is a sum of squares.
2. It has only one parameter, the degrees of freedom (df).
3. Its mean is v and its variance is 2v.
4. It is skewed to the right. As df increase, it becomes more like the normal curve.
5. If independent chi-square values are added, the sum is also chi-square, and their df are added.

### The test statistic (प्रत्यक्ष व अपेक्षित संख्यांतील एकूण तफावत)

**χ² = Σ (O − E)² ÷ E**

O = observed frequency (नमुन्यात प्रत्यक्ष मोजलेली संख्या) and E = expected frequency (H₀ खरे असते तर आलेली संख्या). A small χ² means that the counts agree with H₀. A large χ² goes against it. So the test is **right-tailed**: reject H₀ if calculated χ² is more than the table value.

| Point | Independence | Goodness of fit |
|---|---|---|
| Question | Are two attributes related? | Do the data follow a stated distribution? |
| H₀ | The two are independent | The data fit the distribution |
| E | Row total × Column total ÷ Grand total | n × probability of the class |
| df | (r − 1)(c − 1) | k − 1 − m |

*Table: The two chi-square tests (draw this in the exam)*

Here r = rows, c = columns, k = number of classes and m = number of parameters estimated from the sample.

### Testing independence of categorised data (दोन गुणधर्मांचा एकमेकांशी संबंध आहे का)

The counts are put in a **contingency table** (दोन गुणधर्मांनुसार मोजणी मांडलेला तक्ता). *Example (hypothetical):* A bank asks 200 customers which channel they use.

| Age | Mobile app: O (E) | Branch counter: O (E) | Total |
|---|---|---|---|
| Below 35 | 70 (55) | 30 (45) | 100 |
| 35 and above | 40 (55) | 60 (45) | 100 |
| **Total** | **110** | **90** | **200** |

- E of the first cell = 100 × 110 ÷ 200 = 55. The other cells are found in the same way.
- χ² = 15²/55 + 15²/45 + 15²/55 + 15²/45 = 4.09 + 5.00 + 4.09 + 5.00 = **18.18**
- df = (2 − 1)(2 − 1) = 1. The table value at 5% is 3.841.
- 18.18 > 3.841, so H₀ is rejected. The choice of channel depends on age.

### Testing the goodness of fit (आकडे गृहीत वितरणाशी जुळतात का)

*Example (from the book):* A worker produced 50 defective items in a week. In the four two-hour slots of the shift there were 8, 11, 16 and 15. Are all slots equally likely? H₀: each slot has probability 0.25, so each E = 50 × 0.25 = 12.5.

- χ² = (20.25 + 2.25 + 12.25 + 6.25) ÷ 12.5 = 41 ÷ 12.5 = **3.28**
- df = 4 − 1 = 3. The table value at 5% is 7.815.
- 3.28 < 7.815, so H₀ is accepted. Defects are equally likely in all slots.

The same method tests whether data follow a binomial, Poisson or normal distribution.

### Conditions (चाचणी वापरताना पाळायच्या गोष्टी)

- Use actual counts, not percentages.
- Each E should be 5 or more. If not, combine neighbouring classes.
- The test shows a relation, not its cause.

### Conclusion

The chi-square distribution lets a manager test data that are only counts. One formula serves both tests. Only the way of finding E and df is different.

> **मराठीत समजून घ्या:** दुकानदाराला वाटते की आठवड्याच्या सातही दिवशी सारखेच ग्राहक येतात. सात दिवसांत ७० ग्राहक आले तर रोज १० अपेक्षित होते. प्रत्यक्ष संख्या १० च्या जवळ असतील तर त्याचा अंदाज बरोबर; फार वेगळ्या असतील तर चूक. हा फरक योगायोगाचा की खरा, ते काय-वर्ग चाचणी सांगते. फरक जितका मोठा, तितका काय-वर्गाचा आकडा मोठा होतो.

<!-- -->

> **परीक्षेत लिहिताना:** (१) दोन चाचण्यांचा तुलना तक्ता काढा: H₀, E आणि df वेगळे दाखवा. (२) दोन्ही चाचण्यांना एकेक लहान उदाहरण द्या. (३) नेहमीची चूक: (O − E)² ला O ने भागणे; नेहमी E ने भागा. (४) टक्केवारी न वापरता प्रत्यक्ष संख्या वापरा.

*📘 Source: Block 3, Unit 12 "Chi-square Tests" — §12.1, §12.4–12.5; Unit 10 "Sampling Distributions" — §10.4*

## Q6. Write short notes on any three of the following: (a) Guidelines for choosing the class (b) Poisson distribution (c) Two-tailed test (d) Type I and Type II error (e) Rank correlation (पाचपैकी कोणत्याही तीन विषयांवर छोटी टीप) [15 marks]

> **In short:** These notes cover making classes, counting rare events, testing a change in either direction, the two wrong decisions in a test, and comparing two rankings.

*All five notes are given here. In the exam write any three (5 marks each).*

### (a) Guidelines for choosing the class (गट किती आणि केवढे ठेवायचे)

A **class** is a group of values, such as 10–20, in a frequency distribution (कोणत्या गटात किती आकडे ते दाखवणारा तक्ता). Good classes make the pattern of the data clear.

1. **Number of classes:** usually 5 to 15. Too few hide the details. Too many give a long table.
2. **Simple width:** use 5, 10 or 25. Avoid 3, 7 or 19.
3. **Equal width:** keep all classes equal. Unequal classes are used only when the values are spread very widely, as in incomes.
4. **Starting point:** begin at 0, 5, 10 or a multiple of these. If the smallest value is 3 and the width is 10, start with 0–10, not 3–13.
5. **Width from the range:** width ≈ (largest value − smallest value) ÷ number of classes.

*Example:* Salaries run from ₹1,100 to ₹5,900 and 5 classes are wanted. Width = (5,900 − 1,100) ÷ 5 = 960. So take ₹1,000.

### (b) Poisson distribution (ठरावीक काळात दुर्मिळ घटना किती वेळा घडेल)

The **Poisson distribution** gives the probability of a number of random, rare events in a fixed time or space. Accidents in a month, calls in a minute and defects in a metre of cloth are examples.

**P(r) = e^(−m) × m^r ÷ r!**, r = 0, 1, 2, …

- m = average number of events; e = 2.718.
- **Mean = Variance = m.** It has only one parameter.
- The events must be independent, and must come at a constant average rate.
- It is the limit of the binomial distribution (ठरलेल्या प्रयत्नांत किती यश याचे वितरण) when n is very large and p is very small, with m = np.

*Example (hypothetical):* A dealer sells 2 clutch plates a week on average. So P(no sale in a week) = e⁻² = 0.1353. The chance of selling 2 or fewer is 0.1353 + 0.2707 + 0.2707 = 0.6767. It helps him to decide his stock.

### (c) Two-tailed test (वाढ असो वा घट, कोणताही बदल तपासणे)

In a **two-tailed test** the rejection region (आकडा इथे आला तर H₀ नाकारायचे) lies on both sides of the curve. It is used when the alternative hypothesis (पुराव्याने सिद्ध करायचा नवा दावा) has the sign "≠".

- H₀: μ = 20 and H₁: μ ≠ 20. We only ask whether the mean has changed.
- The significance level α (खरे H₀ नाकारण्याचा चालणारा धोका) is divided into two halves. At 5% each tail has 2.5%.
- The critical values of z are ±1.96 at 5% and ±2.576 at 1%.

| Point | Two-tailed | One-tailed |
|---|---|---|
| Sign in H₁ | ≠ | > or < |
| Rejection area | α/2 in each tail | All α in one tail |
| Critical z at 5% | ±1.96 | 1.645 (or −1.645) |

*Example (from the book):* The mean hardness of castings should be 20, with σ = 2.5. A sample of 49 gives a mean of 19.5. z = (19.5 − 20) ÷ (2.5 ÷ 7) = −1.40. This lies between −1.96 and +1.96. So H₀ is accepted, and the hardness has not changed.

### (d) Type I and Type II error (खरे नाकारणे आणि खोटे स्वीकारणे)

A test uses only a sample. So its decision can be wrong in two ways.

| | Accept H₀ | Reject H₀ |
|---|---|---|
| **H₀ is true** | Correct | **Type I error** (α) |
| **H₀ is false** | **Type II error** (β) | Correct; its probability 1 − β is the power |

- **Type I error** is to reject a true H₀. Its probability is α, the significance level.
- **Type II error** is to accept a false H₀. Its probability is β.
- For a fixed sample size, reducing one increases the other. A larger sample can reduce both.
- Type I error is treated as more serious. So α is fixed first, usually at 5% or 1%.

*Example:* In a court H₀ is "the accused is innocent". Punishing an innocent person is a Type I error. Freeing a guilty person is a Type II error.

### (e) Rank correlation (दोन क्रमवारी किती जुळतात)

**Spearman's rank correlation coefficient, rₛ,** measures how far two sets of ranks agree. It is used when things can be ranked but not measured, such as taste, beauty or attitude.

**rₛ = 1 − 6Σd² ÷ [n(n² − 1)]**

- d = difference between the two ranks of the same item; n = number of items.
- rₛ lies between −1 and +1. A value of +1 means the same order, and −1 means the exactly opposite order.
- **Tied ranks** (दोघांना एकच क्रमांक): give each the average rank, and add (t³ − t) ÷ 12 to Σd² for each tie of t items.
- *Check:* Σd is always zero.

*Example (hypothetical):* Two judges rank 5 dishes as 1, 2, 3, 4, 5 and 2, 1, 3, 5, 4. Here Σd² = 1 + 1 + 0 + 1 + 1 = 4. So rₛ = 1 − 24 ÷ 120 = **0.80**. The judges agree to a large extent.

### Conclusion

Classes put data in order, and the Poisson distribution counts rare events. The two notes on tests show how to judge a claim and what can go wrong. Rank correlation compares opinions that cannot be measured.

> **मराठीत समजून घ्या:** बँकेचे उदाहरण घ्या. प्रामाणिक ग्राहकाला कर्ज नाकारले तर पहिल्या प्रकारची चूक; फसव्या ग्राहकाला कर्ज दिले तर दुसऱ्या प्रकारची चूक. नियम फार कडक केले की पहिली चूक वाढते, फार सैल केले की दुसरी. तपासणीसाठी जास्त माहिती घेतली तरच दोन्ही चुका कमी होतात. दोन अधिकाऱ्यांनी त्याच ग्राहकांना दिलेले क्रमांक किती जुळतात, ते क्रम सहसंबंध सांगतो.

<!-- -->

> **परीक्षेत लिहिताना:** (१) फक्त तीन टिपा लिहा आणि प्रत्येकीला सुमारे ८ मिनिटे द्या. (२) प्रत्येक टिपेत व्याख्या, सूत्र किंवा तक्ता, आणि एक छोटे उदाहरण हवे. (३) (d) मध्ये चार कप्प्यांचा तक्ता आणि (c) मध्ये दोन्ही टोके रंगवलेला घंटाकृती वक्र काढा. (४) नेहमीची चूक: α आणि β यांची अदलाबदल.

*📘 Source: Block 1, Unit 2 "Presentation of Data" — §2.7; Block 2, Unit 6 "Discrete Probability Distributions" — §6.5; Block 3, Unit 11 "Testing of Hypotheses" — §11.2; Block 4, Unit 14 "Correlation" — §14.4*

## Q7. Calculate the coefficient of correlation from the following data. (X आणि Y यांच्या नात्याची ताकद काढण्याचे गणित) [20 marks]

*Section B: this question is compulsory.*

**The data (as given in the paper):**

| X | 9 | 8 | 7 | 6 | 5 | 4 | 3 | 2 | 1 |
|---|---|---|---|---|---|---|---|---|---|
| Y | 15 | 16 | 14 | 13 | 11 | 12 | 10 | 8 | 9 |

> **In short:** The means are 5 and 12, and the sums give r = 57 ÷ 60 = 0.95. X and Y have a very high positive correlation.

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

The paper gives X in falling order, from 9 to 1. The order of the pairs does not matter, but each X must stay with its own Y.

### Step 1: The means (दोन्ही सरासरी)

n = 9 pairs. X̄ = 45 ÷ 9 = **5** and Ȳ = 108 ÷ 9 = **12**.

### Step 2: Working table (सूत्रासाठी लागणाऱ्या बेरजा)

| X | Y | x = X − 5 | y = Y − 12 | x² | y² | xy |
|---|---|---|---|---|---|---|
| 9 | 15 | +4 | +3 | 16 | 9 | 12 |
| 8 | 16 | +3 | +4 | 9 | 16 | 12 |
| 7 | 14 | +2 | +2 | 4 | 4 | 4 |
| 6 | 13 | +1 | +1 | 1 | 1 | 1 |
| 5 | 11 | 0 | −1 | 0 | 1 | 0 |
| 4 | 12 | −1 | 0 | 1 | 0 | 0 |
| 3 | 10 | −2 | −2 | 4 | 4 | 4 |
| 2 | 8 | −3 | −4 | 9 | 16 | 12 |
| 1 | 9 | −4 | −3 | 16 | 9 | 12 |
| **45** | **108** | **0** | **0** | **Σx² = 60** | **Σy² = 60** | **Σxy = 57** |

*Table: Deviation method. Σx and Σy must both be zero.*

### Step 3: The coefficient (आकडे सूत्रात ठेवणे)

| Step | Formula | Substitution | Answer |
|---|---|---|---|
| 1. Product of squares | Σx² × Σy² | 60 × 60 | 3,600 |
| 2. Square root | √(Σx² × Σy²) | √3,600 | 60 |
| 3. Coefficient | Σxy ÷ √(Σx² × Σy²) | 57 ÷ 60 | **0.95** |

**Final answer:** the coefficient of correlation is **r = +0.95**.

### Check by the raw-sum method (दुसऱ्या सूत्राने ताळा)

The sums are ΣX² = 285, ΣY² = 1,356 and ΣXY = 597.

**r = [nΣXY − ΣXΣY] ÷ √{[nΣX² − (ΣX)²] × [nΣY² − (ΣY)²]}**

| Part | Working | Value |
|---|---|---|
| Top | 9 × 597 − 45 × 108 = 5,373 − 4,860 | 513 |
| First bracket | 9 × 285 − 45² = 2,565 − 2,025 | 540 |
| Second bracket | 9 × 1,356 − 108² = 12,204 − 11,664 | 540 |
| r | 513 ÷ √(540 × 540) = 513 ÷ 540 | **0.95** ✔ |

Use this method when the means are not whole numbers. It needs no deviations, but the products are larger, so work slowly on the calculator.

### Interpretation (उत्तराचा अर्थ)

1. **Sign.** r is positive. So when X rises, Y also tends to rise.
2. **Strength.** 0.95 is very close to +1. The relation is very strong and almost a straight line.
3. **Coefficient of determination** (Y मधील किती बदल X शी जोडता येतो). r² = 0.95² = 0.9025. About 90% of the variation in Y goes with the variation in X.
4. **Significance** (नाते खरे की योगायोग). t = r√(n − 2) ÷ √(1 − r²) = 0.95 × 2.646 ÷ 0.3122 = 8.05. The table value at 5% for 7 degrees of freedom is 2.365. As 8.05 is larger, the relation is not due to chance.

5. **Direction of cause.** r only shows that the two move together. It does not say which one is the cause.

### Using the relation to estimate Y (X माहीत असताना Y चा अंदाज)

As the relation is strong, a line can be fitted to estimate Y.

- Slope of Y on X = Σxy ÷ Σx² = 57 ÷ 60 = 0.95. So Y rises by about 0.95 when X rises by 1.
- The line is Y = 12 + 0.95(X − 5) = 7.25 + 0.95X.
- If X = 10, the estimate of Y is 7.25 + 9.5 = 16.75.

This part is not asked. Write it only if time is left.

### Example of use

*Example (hypothetical):* Let X be the years of experience of nine salesmen, and Y the orders each one gets in a month. Then r = 0.95 tells the manager that experienced salesmen usually bring more orders. So it is worth keeping them in the firm. But r does not prove that experience is the only cause. Training or a better area may also matter.

### Conclusion

There is a very high positive correlation of 0.95 between X and Y. Both methods give the same answer. Such a strong relation can be used to estimate Y from X by regression (एकावरून दुसऱ्याचा अंदाज काढण्याचे सूत्र).

> **मराठीत समजून घ्या:** शेतात जितके जास्त पाणी तितके जास्त पीक, असे नऊ शेतांत दिसले तर दोन्हींचे नाते घट्ट आहे असे आपण म्हणतो. किती घट्ट, ते r सांगतो. आधी प्रत्येक आकडा आपल्या सरासरीपासून किती वर किंवा खाली आहे ते काढतात. दोन्ही आकडे एकाच वेळी वर किंवा खाली असतील तर गुणाकार धन येतो आणि r वाढतो. इथे ०.९५ आला, म्हणजे नाते जवळजवळ पूर्ण आहे.

<!-- -->

> **परीक्षेत लिहिताना:** (१) आधी सरासरी काढा; ती पूर्णांक असेल तरच ही लहान पद्धत वापरा. (२) Σx = 0 आणि Σy = 0 येतात का ते तपासा; न आल्यास तक्त्यात चूक आहे. (३) उणे × उणे = धन हे xy च्या स्तंभात लक्षात ठेवा. (४) शेवटी "very high positive correlation" असा अर्थ नक्की लिहा.

*📘 Source: Block 4, Unit 14 "Correlation" — §14.1–14.3*

## Q8. Explain the concept of Bernoulli process along with Binomial Distribution in detail. (दोनच निकालांचे सारखे प्रयत्न, आणि त्यांत किती यश मिळेल) [20 marks]

*Section B: this question is compulsory.*

> **In short:** A Bernoulli process repeats independent trials with two outcomes and a fixed chance of success. The binomial distribution gives the chance of r successes in n such trials.

### Introduction

Many business questions have only two answers. An item is good or defective. A customer buys or does not buy. When such a trial is repeated, we want to know how many successes will come. The Bernoulli process describes the trials. The binomial distribution counts the successes.

### Concept of Bernoulli process (दोनच निकाल, सारखी शक्यता, स्वतंत्र प्रयत्न)

An experiment repeated many times is a **Bernoulli process** if it meets three conditions:

1. **Two outcomes only.** Each trial ends in success or failure. The two are mutually exclusive (एक घडले की दुसरे घडू शकत नाही) and collectively exhaustive (दोन्ही मिळून सर्व शक्यता पूर्ण).
2. **Same probability.** The chance of success p is the same in every trial. The chance of failure is q = 1 − p.
3. **Independent trials** (एका प्रयत्नाचा दुसऱ्यावर परिणाम नाही). The result of one trial does not change the next one.

*Examples:* tossing a coin again and again, or testing pieces from a stable machine.

"Success" is only a name for the result we count. While counting defective items, a defective item is a "success".

Two questions arise from this process:

| Question | What is fixed | Distribution |
|---|---|---|
| How many successes in n trials? | Number of trials n | **Binomial** |
| How many trials for r successes? | Number of successes r | **Pascal** |

*Table: Two distributions from one Bernoulli process*

### Binomial distribution (ठरलेल्या प्रयत्नांत किती यश मिळेल)

The **binomial distribution** gives the probability of exactly r successes in n Bernoulli trials.

**P(r) = ⁿCᵣ × p^r × q^(n − r)**, r = 0, 1, 2, …, n

- n = number of trials, fixed in advance; r = number of successes wanted.
- p = probability of success in one trial; q = 1 − p.
- ⁿCᵣ = n! ÷ [r!(n − r)!] = the number of orders in which r successes can come in n trials.

**Why the formula works.** One particular order with r successes and n − r failures has the probability p^r × q^(n − r), because the trials are independent. There are ⁿCᵣ such orders. So we multiply.

The probabilities are the terms of the expansion of (q + p)ⁿ. That is why the name is "binomial", and why they add to 1.

### Features of the binomial distribution (या वितरणाची ओळख)

1. It is discrete (फक्त पूर्ण संख्यांची शक्यता सांगणारे). r can only be 0, 1, 2 and so on up to n.
2. It has two parameters, n and p.
3. **Mean = np**, **Variance = npq** and **Standard deviation = √(npq)**.
4. It is symmetrical when p = 0.5. It is skewed to the right when p is below 0.5, and to the left when p is above 0.5.
5. When n is large and p is very small, the Poisson distribution can replace it, with m = np. When n is large and p is not near 0 or 1, the normal curve can be used.

### Example

*Example (from the book):* A machine produces 80% good pieces. Five pieces are tested. Find the distribution of the number of good pieces. Here n = 5, p = 0.8 and q = 0.2.

| r (good pieces) | ⁵Cᵣ | p^r | q^(5 − r) | P(r) |
|---|---|---|---|---|
| 0 | 1 | 1 | 0.00032 | 0.00032 |
| 1 | 5 | 0.8 | 0.0016 | 0.00640 |
| 2 | 10 | 0.64 | 0.008 | 0.05120 |
| 3 | 10 | 0.512 | 0.04 | 0.20480 |
| 4 | 5 | 0.4096 | 0.2 | 0.40960 |
| 5 | 1 | 0.32768 | 1 | 0.32768 |
| **Total** | **32** | | | **1.00000** |

*Table: Binomial distribution for n = 5, p = 0.8*

```mermaid
xychart-beta
    x-axis "Good pieces r" ["0", "1", "2", "3", "4", "5"]
    y-axis "Probability" 0 --> 0.45
    bar [0.00032, 0.0064, 0.0512, 0.2048, 0.4096, 0.32768]
```

*Figure: Probability of r good pieces out of 5 (draw this in the exam)*

- Chance that at least 4 are good = 0.40960 + 0.32768 = **0.737**.
- Mean = np = 5 × 0.8 = 4 good pieces.
- Variance = npq = 5 × 0.8 × 0.2 = 0.8, and the standard deviation is 0.894.

### Uses in business (व्यवसायात उपयोग)

1. **Quality control:** the chance that a sample has more than a given number of defectives.
2. **Marketing:** the chance that at least a given number of contacted customers will buy.
3. **Lending:** the number of borrowers out of n who may not repay.
4. **Recruitment:** the number of selected candidates who may join.

**Limitation:** the model fails if p changes or if the trials affect each other. If one worn-out tool spoils many pieces in a row, the trials are not independent.

### Conclusion

The Bernoulli process gives the conditions: two outcomes, constant p and independent trials. The binomial distribution uses them to find the chance of any number of successes. Before using the formula, always check the three conditions.

> **मराठीत समजून घ्या:** फळविक्रेत्याकडे दहापैकी आठ आंबे चांगले निघतात. त्याने पाच आंबे काढले तर पाचही चांगले निघतील का? नेहमी नाही. प्रत्येक आंब्याचे दोनच निकाल असतात, चांगला किंवा खराब; आणि दरवेळी शक्यता तीच असते. अशा वेळी पाचपैकी नेमके किती चांगले निघतील याची शक्यता द्विपद सूत्राने काढतात. सरासरी चार चांगले निघतात, पण कधी तीन तर कधी पाचही निघू शकतात.

<!-- -->

> **परीक्षेत लिहिताना:** (१) बर्नूली प्रक्रियेच्या तीन अटी आधी क्रमांक देऊन लिहा. (२) सूत्र, चिन्हांचा अर्थ, आणि mean = np, variance = npq नक्की लिहा. (३) पाच प्रयत्नांचा पूर्ण तक्ता आणि बेरीज १ दाखवा. (४) नेहमीची चूक: "at least 4" साठी फक्त P(4) घेणे; P(4) + P(5) घ्या.

*📘 Source: Block 2, Unit 6 "Discrete Probability Distributions" — §6.2–6.5*
