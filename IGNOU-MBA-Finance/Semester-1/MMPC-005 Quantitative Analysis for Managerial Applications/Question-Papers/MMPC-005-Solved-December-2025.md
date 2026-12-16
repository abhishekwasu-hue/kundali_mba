# MMPC-005: Quantitative Analysis for Managerial Applications
## Solved Question Paper – Term-End Examination, December 2025

**Time:** 3 Hours | **Maximum Marks:** 100 (Weightage 70%)

**Note:**
- (i) Section A has six questions, each carrying 15 marks. Attempt any **four**.
- (ii) Section B is **compulsory** and carries 40 marks (two questions, 20 marks each).
- (iii) Use of calculator is permissible.

> Model answers prepared from the IGNOU MMPC-005 study material (Blocks 1–4). All numerical answers were re-checked with Python. Each answer has a diagram or table you can redraw, a real-life example and a conclusion.

<!-- -->

> **मराठीत समजून घ्या:** प्रत्येक उत्तराखाली हिरव्या चौकटीत मराठी स्पष्टीकरण दिले आहे. उत्तर इंग्रजीतच लिहायचे आहे; मराठी फक्त समजण्यासाठी.

---

# Section A

## Q1. What do you understand by time series? What are the four major components in a time series analysis? Is the relationship between these four components multiplicative or additive, or could it be either? Give the equations of the relationship.

### Introduction
**A time series (कालश्रेणी) is a set of values of a variable recorded at successive, usually equal, intervals of time.** Examples are monthly two-wheeler sales, quarterly GDP, the daily closing value of the NIFTY or yearly rainfall. **Time series analysis** finds the regular patterns in past data so that they can be carried forward for forecasting (पूर्वानुमान).

### Four components

```mermaid
flowchart TD
    A["Time series value X"] --> T["Trend T - long-term direction"]
    A --> S["Seasonal S - repeats within a year"]
    A --> C["Cyclical C - waves longer than a year"]
    A --> R["Random R - chance events"]
```
*Figure: Four components of a time series (draw as a tree in the exam)*

1. **Trend (T – दीर्घकालीन कल)** – the smooth, long-term rise or fall over many years, e.g. steady growth in mobile-data use in India. It may be linear, parabolic, exponential (constant % growth) or S-shaped (slow start, fast growth, then saturation).
2. **Seasonal variation (S – हंगामी चढउतार)** – regular ups and downs that repeat within a year because of weather, festivals and customs, e.g. umbrella sales in the monsoon, or consumer durables around Diwali.
3. **Cyclical variation (C – चक्रीय चढउतार)** – wave-like swings lasting more than a year, linked to the business cycle (व्यापारचक्र) of boom, recession, depression and recovery.
4. **Random / irregular variation (R – अनियमित चढउतार)** – unpredictable movements due to floods, strikes, pandemics or sudden policy changes. They cannot be forecast.

(IGNOU also notes that the patterns usually met are horizontal, trend, seasonal and cyclical, with randomness on top.)

### Relationship between the components

**(a) Multiplicative model (गुणाकार प्रतिमान)** – treated in the IGNOU unit as the usual case:

> **Xₜ = Tₜ × Sₜ × Cₜ × Rₜ**

T is in original units; S, C and R are indices or ratios (S = 1.20 means 20% above trend in that season). Seasonal swings grow with the level of the series – common in business data.

**(b) Additive model (बेरीज प्रतिमान):**

> **Xₜ = Tₜ + Sₜ + Cₜ + Rₜ**

All parts are in original units, and seasonal swings stay the same size whatever the level. IGNOU notes that additive models are less common in practice.

| Basis | Multiplicative | Additive |
|---|---|---|
| Equation | X = T × S × C × R | X = T + S + C + R |
| Units of S, C, R | Ratios / indices | Original units |
| Seasonal swing | Grows with the trend | Constant size |
| Use | Most economic and sales data | Stable series with fixed swings |

**Could it be either? – Yes.** The choice depends on the data. If seasonal swings grow with the trend, use the multiplicative form; if they stay constant, use the additive form. Mixed forms such as Xₜ = Tₜ × Sₜ × Cₜ + Rₜ are also possible.

### Use in decomposition
A moving average (चल सरासरी) of L periods (L = length of the season) removes seasonality and most randomness: Mₜ = Tₜ × Cₜ. Then Xₜ ÷ Mₜ = Sₜ × Rₜ gives seasonal indices; a fitted trend line separates T from C; and the forecast recombines the projected trend with the seasonal and cyclical factors.

> **Example:** Indian two-wheeler and car sales show a clear upward trend over the years, a strong seasonal peak around Navratri–Diwali every October–November, a cyclical dip in slow-economy years, and a random shock in 2020 from the COVID-19 lockdown (SIAM monthly sales reports). Because the festive jump grows as the market grows, a multiplicative model fits best.

### Conclusion
Time series analysis splits past data into trend, seasonal, cyclical and random parts. The multiplicative model is the usual choice for business data, but the additive model suits series with steady swings. Getting the model right is the first step to good sales, production and inventory forecasts.

> **मराठीत समजून घ्या:** कालश्रेणी म्हणजे वेळेनुसार (महिना, वर्ष) नोंदवलेले आकडे – उदा. दर महिन्याची विक्री. त्यात चार भाग असतात: (1) कल – वर्षानुवर्षे वाढ किंवा घट; (2) हंगामी – दरवर्षी ठराविक काळात येणारा चढउतार (दिवाळीत कपडे, पावसाळ्यात छत्र्या); (3) चक्रीय – तेजी-मंदीच्या एक वर्षापेक्षा मोठ्या लाटा; (4) अनियमित – पूर, संप, साथ यांसारखे अचानक धक्के.
> संबंध: गुणाकार प्रतिमान X = T × S × C × R (हंगामी फरक धंद्याच्या आकारासोबत वाढतो) किंवा बेरीज प्रतिमान X = T + S + C + R (फरक नेहमी तितकाच). आकड्यांच्या स्वभावानुसार दोन्ही वापरता येतात.
> साधे उदाहरण: कपड्याच्या दुकानाची विक्री दरवर्षी वाढते (कल), दिवाळीत जास्त (हंगामी), मंदीच्या वर्षी कमी (चक्रीय) आणि टाळेबंदीत अचानक बंद (अनियमित).
> **परीक्षेत लिहिताना:** (1) व्याख्या आणि चारही घटक प्रत्येकी उदाहरणासह लिहा. (2) दोन्ही समीकरणे ठळक लिहा आणि तुलनेचा तक्ता द्या. (3) "Could it be either?" ला स्पष्ट "होय – आकड्यांवर अवलंबून" असे उत्तर द्या.

*Source: Block 4, Unit 16 – Time Series Analysis (16.2 Decomposition Methods)*

---

## Q2. What is a frequency distribution? What are the general guidelines for forming a frequency distribution with particular reference to the choice of class intervals and number of classes?

### Introduction
**A frequency distribution (वारंवारता वितरण) is a table that groups raw data into classes and shows how many observations (frequency) fall in each class.** It condenses a large mass of figures into a short table that shows the pattern. For example, wages of 500 workers can be grouped as ₹10,000–15,000, ₹15,000–20,000 and so on.

**Types:** discrete (ungrouped) distributions for discrete variables such as number of children per family, and continuous (grouped) distributions for variables such as height or income. "Less than" and "more than" **cumulative distributions (संचयी वारंवारता)** are derived from them.

### Key terms
- **Class limits (वर्ग मर्यादा)** – lowest and highest values of a class.
- **Class interval / width (वर्गांतर)** – upper limit − lower limit.
- **Mid-point (मध्यबिंदू)** – (lower + upper limit) ÷ 2.
- **Exclusive method** – upper limit of one class is the lower limit of the next (10–20, 20–30); upper limit excluded. Best for continuous data.
- **Inclusive method** – both limits included (10–19, 20–29); for calculations convert to 9.5–19.5 etc.
- **Open-end classes** – "below 10" or "60 and above"; avoid where possible.

### Guidelines for choosing classes (IGNOU)
1. **Number of classes** – neither too few (detail lost) nor too many (no condensation); preferably **between 5 and 15**. Fewer classes for few observations, more for many. Sturges' rule, k ≈ 1 + 3.322 log₁₀N, is a handy guide (N = 44 gives k ≈ 6.5, so 6–7 classes).
2. **Simple widths** – use convenient widths such as 5, 10 or 25; avoid 3, 7 or 19.
3. **Equal widths** – preferably equal so that frequencies compare fairly; unequal classes only for a very wide range such as incomes.
4. **Starting point** – start at 0, 5, 10 or a multiple. If the minimum is 3 and width 10, start at 0–10, not 3–13.
5. **Width from range** – width ≈ (maximum − minimum) ÷ number of classes. If 20 incomes range from ₹1,100 to ₹5,900 and 5 classes are wanted, (5,900 − 1,100) ÷ 5 = 960, so use ₹1,000.
6. **Other good practices** – classes must be **mutually exclusive and exhaustive (परस्पर-अपवर्जी व सर्वसमावेशक)** – every value in exactly one class; prefer the exclusive method; keep values close to mid-points; count with tally marks.

### Steps

```mermaid
flowchart LR
    A["Find the range"] --> B["Decide number of classes"]
    B --> C["Fix a simple width"]
    C --> D["Set class limits"]
    D --> E["Tally the values"]
    E --> F["Total and check with N"]
```
*Figure: Steps in forming a frequency distribution (draw this as a simple box diagram in the exam)*

| Mistake | Better practice |
|---|---|
| 25 classes for 40 values | 5–7 classes |
| Width of 7 | Width of 5 or 10 |
| 3–13, 13–23 … | 0–10, 10–20 … |
| Overlapping 10–20, 15–25 | Non-overlapping, exhaustive classes |

> **Example:** The Census of India publishes population by age in five-year classes (0–4, 5–9, 10–14 …), with an open class at the top such as "80+" (Census of India 2011 tables). This follows the guidelines: equal, simple widths, a clear start at 0, and an open class only where the data thin out.

### Conclusion
A well-formed frequency distribution, with 5–15 classes of simple, equal width, turns raw data into a clear picture. It is the base for histograms, ogives, averages and measures of dispersion, so errors at this stage spoil all later analysis.

> **मराठीत समजून घ्या:** वारंवारता वितरण म्हणजे पसरलेले आकडे गटांत (वर्गांत) बसवून प्रत्येक गटात किती आकडे आले ते दाखवणारा तक्ता. उदा. 500 कामगारांचे पगार ₹10,000–15,000, ₹15,000–20,000 असे गट करून मोजणे.
> नियम: वर्गांची संख्या 5 ते 15; वर्गांतर सोपे (5, 10, 25) आणि शक्यतो सारखे; सुरुवात 0, 5, 10 अशा आकड्यापासून; प्रत्येक आकडा एकाच वर्गात बसला पाहिजे; खुले वर्ग टाळावेत. वर्गांतर ≈ (सर्वात मोठा − सर्वात लहान) ÷ वर्गसंख्या.
> साधे उदाहरण: शाळेत 40 मुलांचे गुण 0–10, 10–20 … 90–100 अशा 10 गटांत मोजले की वर्गाची एकूण कामगिरी एका नजरेत कळते.
> **परीक्षेत लिहिताना:** (1) व्याख्या, प्रकार आणि महत्त्वाच्या संज्ञा (class limits, width, mid-point, exclusive/inclusive) लिहा. (2) वर्गसंख्या व वर्गांतर यांचे नियम आकडी उदाहरणासह द्या – प्रश्नाचा हाच मुख्य भाग आहे. (3) पायऱ्यांचा फ्लोचार्ट काढा.

*Source: Block 1, Unit 2 – Presentation of Data (2.5–2.6 Construction of frequency distributions; 2.7 Guidelines for Choosing the Classes)*

---

## Q3. Seven methods of imparting business education were ranked by MBA students of two universities as follows. Calculate the rank correlation coefficient and interpret the results.

### Introduction
**Spearman's rank correlation coefficient (क्रम सहसंबंध गुणांक) measures how closely two sets of ranks agree.** It is used when data are qualitative – like preferences for teaching methods – and only ranks (क्रमांक) are available. Its value lies between −1 (complete disagreement) and +1 (complete agreement).

### Working

| Method | Rank by Univ. A (R₁) | Rank by Univ. B (R₂) | d = R₁ − R₂ | d² |
|---|---|---|---|---|
| I | 2 | 1 | 1 | 1 |
| II | 1 | 3 | −2 | 4 |
| III | 5 | 2 | 3 | 9 |
| IV | 3 | 4 | −1 | 1 |
| V | 4 | 7 | −3 | 9 |
| VI | 7 | 5 | 2 | 4 |
| VII | 6 | 6 | 0 | 0 |
| Total | | | 0 | Σd² = 28 |

Check: Σd = 0, as it must be.

> **rₛ = 1 − 6Σd² ÷ [n(n² − 1)]** (no tied ranks)

| Step | Working | Value |
|---|---|---|
| n | 7 methods | 7 |
| 6Σd² | 6 × 28 | 168 |
| n(n² − 1) | 7 × (49 − 1) | 336 |
| Ratio | 168 ÷ 336 | 0.5 |
| rₛ | 1 − 0.5 | **+0.50** |

**Answer: rₛ = +0.50**

### Interpretation

```mermaid
flowchart LR
    A["-1 complete disagreement"] --> B["0 no relation"]
    B --> C["+0.5 moderate agreement - our result"]
    C --> D["+1 complete agreement"]
```
*Figure: Where +0.5 lies on the scale of rank correlation (draw as a number line in the exam)*

- rₛ = +0.5 shows a **moderate positive correlation (मध्यम धन सहसंबंध)** between the rankings of the two universities.
- Students broadly agree: method VII is 6th in both, and methods I and II are near the top in both.
- But agreement is far from perfect: method III is 5th for A but 2nd for B; method V is 4th for A but 7th for B.
- With only 7 pairs, this value shows similarity of preference, not identical opinion.

**Why Spearman's method:** the data are preferences (qualitative), and only ranks are given.

> **Example:** Spearman's method is commonly used to compare two rankings of the same items – for instance, how closely two judges rank contestants in a competition, or how closely two different ranking lists of Indian business schools agree with each other.

### Conclusion
The rank correlation is +0.50, so the MBA students of the two universities moderately agree on which teaching methods work best. A university planning its pedagogy can rely on the shared views (methods I and II near the top, VII near the bottom) but should study methods III and V further, where opinions differ.

> **मराठीत समजून घ्या:** क्रम सहसंबंध म्हणजे दोन गटांनी दिलेले क्रमांक किती जुळतात हे मोजणे. +1 म्हणजे पूर्ण जुळले, 0 म्हणजे काहीच संबंध नाही, −1 म्हणजे पूर्ण उलटे.
> पायरी 1: प्रत्येक पद्धतीसाठी दोन क्रमांकांतील फरक d = R₁ − R₂ काढला (बेरीज 0 येते – ही पडताळणी). पायरी 2: फरकाचा वर्ग d² काढला कारण उणे-अधिक चिन्हे रद्द होऊ नयेत; Σd² = 28.
> पायरी 3: सूत्र 1 − 6 × 28 ÷ (7 × 48) = 1 − 168 ÷ 336 = 1 − 0.5 = 0.5.
> अर्थ: दोन विद्यापीठांतील विद्यार्थ्यांची मते मध्यम प्रमाणात जुळतात – काही पद्धतींवर एकमत, काहींवर (III, V) मतभेद.
> साधे उदाहरण: दोन परीक्षक गायन स्पर्धेत 7 स्पर्धकांना क्रमांक देतात; त्यांचे क्रमांक किती जुळतात ते हाच गुणांक सांगतो.
> **परीक्षेत लिहिताना:** (1) सूत्र आधी लिहा आणि d, d² चा पूर्ण तक्ता द्या. (2) Σd = 0 ही पडताळणी दाखवा. (3) उत्तरानंतर 3–4 ओळींचा अर्थ (interpretation) नक्की लिहा – त्याला वेगळे गुण असतात.

*Source: Block 4, Unit 14 – Correlation (Rank correlation)*

---

## Q4. Find the median and the 3rd quartile for the following distribution.

### Introduction
**The median (मध्यगा) is the middle value that splits the data into two equal halves; the third quartile Q₃ (तृतीय चतुर्थक) is the value below which 75% of the observations lie.** For grouped data, both are found from the **cumulative frequency (संचयी वारंवारता)** and an interpolation formula.

### Cumulative frequency table

| Class | f | Cumulative frequency (cf) |
|---|---|---|
| 50–60 | 1 | 1 |
| 60–70 | 4 | 5 |
| 70–80 | 5 | 10 |
| 80–90 | 3 | 13 |
| 90–100 | 5 | 18 |
| **100–110** | **6** | **24** ← median class |
| 110–120 | 4 | 28 |
| **120–130** | **6** | **34** ← Q₃ class |
| 130–140 | 4 | 38 |
| 140–150 | 4 | 42 |
| 150–160 | 2 | 44 |
| Total | N = 44 | |

> **Value = L + [(Position − cf) ÷ f] × h**
> L = lower limit of the class, cf = cumulative frequency of the class before it, f = frequency of the class, h = class width

```mermaid
flowchart LR
    A["Find N = 44"] --> B["Position: N/2 = 22, 3N/4 = 33"]
    B --> C["Locate class in cf column"]
    C --> D["Read L, cf, f, h"]
    D --> E["Apply formula"]
```
*Figure: Steps for median and quartiles of grouped data (draw this as a simple box diagram in the exam)*

### Median

| Item | Value |
|---|---|
| Position | N/2 = 44/2 = 22nd item |
| Class | 100–110 (cf first reaches 22 here) |
| L, cf, f, h | 100, 18, 6, 10 |
| Median | 100 + [(22 − 18) ÷ 6] × 10 = 100 + 6.67 |

**Median = 106.67**

### Third quartile (Q₃)

| Item | Value |
|---|---|
| Position | 3N/4 = 3 × 44/4 = 33rd item |
| Class | 120–130 (cf first reaches 33 here) |
| L, cf, f, h | 120, 28, 6, 10 |
| Q₃ | 120 + [(33 − 28) ÷ 6] × 10 = 120 + 8.33 |

**Q₃ = 128.33**

**Interpretation:** half of the observations are below 106.67, and three-quarters are below 128.33.

> **Example:** Official statistics often report the median, not the mean, for income or wages because a few very high values pull the mean up. Quartiles are used the same way – e.g., the top 25% of earners are those above Q₃ (general practice in labour-force and salary surveys).

### Conclusion
The median of the distribution is 106.67 and the third quartile is 128.33. The gap Q₃ − Median = 21.67 tells us how spread out the upper middle part of the data is. Both measures are positional, so they are not upset by extreme values.

> **मराठीत समजून घ्या:** मध्यगा म्हणजे सर्व आकडे क्रमाने लावल्यावर अगदी मधला आकडा; Q₃ म्हणजे असा आकडा ज्याच्या खाली 75% आकडे येतात.
> पायरी 1: संचयी वारंवारता (cf) काढली – वरून खाली बेरीज करत गेलो; शेवटी N = 44.
> पायरी 2: मध्यगेचे स्थान 44 ÷ 2 = 22 वा आकडा. cf पहिल्यांदा 22 पेक्षा जास्त (24) होते तो वर्ग 100–110. सूत्र: 100 + (22 − 18) ÷ 6 × 10 = 100 + 6.67 = 106.67. (18 = आधीच्या वर्गापर्यंतचे आकडे, 6 = या वर्गातील आकडे.)
> पायरी 3: Q₃ चे स्थान 3 × 44 ÷ 4 = 33 वा आकडा; वर्ग 120–130. सूत्र: 120 + (33 − 28) ÷ 6 × 10 = 128.33.
> साधे उदाहरण: 44 विद्यार्थ्यांना उंचीनुसार रांगेत उभे केले तर 22 व्या मुलाची उंची म्हणजे मध्यगा, 33 व्याची उंची म्हणजे Q₃.
> **परीक्षेत लिहिताना:** (1) cf चा पूर्ण तक्ता आणि सूत्र लिहा. (2) स्थान (position), वर्ग, L, cf, f, h स्पष्ट दाखवा. (3) अंतिम उत्तरे ठळक लिहा आणि एक ओळ अर्थ द्या.

*Source: Block 1, Unit 3 – Measures of Central Tendency (Median, Quartiles)*

---

## Q5. The customer accounts of a departmental store have an average balance of ₹120 and a standard deviation of ₹40. Assuming the balances are normally distributed, what proportion of the accounts is over ₹150? (Area between the mean and the calculated value = 0.2734.)

### Introduction
**The normal distribution (प्रसामान्य वितरण) is the bell-shaped, symmetrical curve in which the mean is at the centre and half of the area lies on each side.** To find a probability, we convert the value into a **Z-score (प्रमाणित गुण)** – the number of standard deviations (प्रमाणित विचलन) away from the mean – and read the area from the normal table.

### Given
μ = ₹120, σ = ₹40, X = ₹150; balances are normally distributed.

> **Z = (X − μ) ÷ σ**

### Working

| Step | Working | Result |
|---|---|---|
| 1. Standardise | (150 − 120) ÷ 40 = 30 ÷ 40 | Z = 0.75 |
| 2. Area from mean to Z = 0.75 | given | 0.2734 |
| 3. Area to the right of the mean | half the curve | 0.5000 |
| 4. Area beyond Z = 0.75 | 0.5000 − 0.2734 | **0.2266** |

P(X > 150) = P(Z > 0.75) = 0.5 − 0.2734 = **0.2266**

```mermaid
pie showData
    title "Share of accounts by balance"
    "Above Rs 150" : 22.66
    "Rs 150 or below" : 77.34
```
*Figure: About 23% of accounts lie in the right tail above ₹150 (in the exam, draw a bell curve with the area to the right of 150 shaded)*

**Answer:** about **22.66%** of the customer accounts have a balance of more than ₹150.

> **Example (hypothetical):** If the store has 1,000 accounts, about 227 of them would have balances above ₹150. A bank uses the same method to estimate how many savings accounts will fall below the minimum balance in a month.

### Conclusion
Converting ₹150 into Z = 0.75 lets us use the standard normal table. Since the area from the mean to 0.75 is 0.2734, the tail beyond it is 0.2266. So roughly 23 out of every 100 accounts carry a balance above ₹150.

> **मराठीत समजून घ्या:** प्रसामान्य वितरण म्हणजे घंटेच्या आकाराचा, दोन्ही बाजूंनी समान वक्र; मध्यभागी सरासरी आणि प्रत्येक बाजूला अर्धा (0.5) भाग.
> पायरी 1: ₹150 हा सरासरीपासून किती प्रमाणित विचलन दूर आहे? (150 − 120) ÷ 40 = 0.75 – यालाच Z म्हणतात. असे केल्यानेच तयार तक्ता (normal table) वापरता येतो.
> पायरी 2: सरासरी ते Z = 0.75 मधील क्षेत्रफळ 0.2734 दिले आहे. सरासरीच्या उजवीकडे एकूण 0.5 असतो, म्हणून 150 च्या पुढचा भाग = 0.5 − 0.2734 = 0.2266.
> अर्थ: सुमारे 22.66% खात्यांत ₹150 पेक्षा जास्त शिल्लक आहे – 1,000 खात्यांपैकी सुमारे 227.
> **परीक्षेत लिहिताना:** (1) दिलेले μ, σ, X आणि Z चे सूत्र लिहा. (2) घंटा-वक्र काढून 150 च्या उजवीकडील भाग छायांकित करा. (3) उत्तर दशांश व टक्के दोन्हीमध्ये लिहा.

*Source: Block 2, Unit 7 – Continuous Probability Distributions (Normal distribution, use of normal tables)*

---

## Q6. Write short notes on any three of the following.

*(All five are answered so that you can choose any three.)*

### (a) Precautions in the use of secondary data
**Secondary data (दुय्यम माहिती) are data already collected by someone else for another purpose** – Census, RBI bulletins, CMIE databases, company annual reports, published research. Before using them, check:
1. **Suitability (योग्यता)** – do definitions, units, coverage and period match the present study?
2. **Adequacy (पुरेसेपणा)** – is coverage enough? Data for one state cannot represent all India.
3. **Reliability (विश्वासार्हता)** – who collected them, how, and with what bias? Was the sample adequate?
4. **Accuracy and timeliness** – are they error-free and recent enough?
5. **Comparability** – have methods or base years changed?

> **Data point:** India's Consumer Price Index (Combined) moved to base year 2012 = 100 in January 2015 (MoSPI). Comparing old-base and new-base figures without linking them would be a classic misuse of secondary data.

Bowley's caution: never accept secondary data at face value – scrutinise and edit them first.
*Takeaway:* Secondary data save time and money, but only if they are checked for fit and reliability.

> **मराठीत समजून घ्या:** दुय्यम माहिती म्हणजे दुसऱ्याने आधी गोळा केलेली माहिती (जनगणना, RBI अहवाल). वापरण्याआधी ती आपल्या कामाला योग्य, पुरेशी, विश्वासार्ह, अचूक आणि ताजी आहे का, व्याख्या व आधारवर्ष बदलले का हे तपासावे. उदाहरण: बाजारभावाची जुनी यादी आजच्या खरेदीसाठी वापरली तर फसगत होते.
> **परीक्षेत लिहिताना:** पाच खबरदारी क्रमांकाने आणि Bowley चे वाक्य लिहा.

*Source: Block 1, Unit 1 – Collection of Data*

<!-- -->

### (b) Relative skewness
**Skewness (विषमता) means lack of symmetry in a distribution.** Absolute skewness (Mean − Mode) is in original units, so distributions cannot be compared with it. **Relative measures (coefficients)** are therefore used:
- **Karl Pearson's coefficient:** Sk = (Mean − Mode) ÷ σ, or Sk = 3(Mean − Median) ÷ σ when the mode is ill-defined. In theory ±3; in practice usually within ±1.
- **Bowley's coefficient** (quartile-based; suits open-end classes): Sk = (Q₃ + Q₁ − 2 Median) ÷ (Q₃ − Q₁), between −1 and +1.

| Value | Shape | Order of averages |
|---|---|---|
| 0 | Symmetrical | Mean = Median = Mode |
| Positive | Longer right tail | Mean > Median > Mode |
| Negative | Longer left tail | Mean < Median < Mode |

> **Example:** Income distributions are positively skewed – a few very rich people pull the mean above the median, which is why median income is often quoted.

*Takeaway:* Relative skewness is unit-free, so the shapes of different distributions can be compared.

> **मराठीत समजून घ्या:** विषमता म्हणजे वितरण एका बाजूला झुकलेले असणे. सापेक्ष विषमता गुणांक (Pearson, Bowley) एककरहित असल्याने वेगवेगळ्या वितरणांची तुलना करता येते. उदाहरण: गावातील उत्पन्न – बहुतेकांचे कमी, काहींचे खूप जास्त – म्हणून उजवीकडे झुकलेले (धन विषमता).
> **परीक्षेत लिहिताना:** दोन्ही सूत्रे, त्यांच्या मर्यादा (±3, ±1) आणि अर्थाचा तक्ता लिहा.

*Source: Block 1, Unit 4 – Measures of Variation and Skewness (4.11 Relative Skewness)*

<!-- -->

### (c) Cluster sampling
**Cluster sampling (गुच्छ नमुना निवड) divides the population into groups (clusters), usually by area, selects some clusters at random, and then studies all (or a sample of) units in the chosen clusters.**

```mermaid
flowchart LR
    A["City population"] --> B["Divide into wards - clusters"]
    B --> C["Randomly pick 20 wards"]
    C --> D["Survey every household in them"]
```
*Figure: Cluster sampling in a city household survey (draw as boxes in the exam)*

- **Merits:** needs only a list of clusters, not of every unit; cheaper and faster because fieldwork is concentrated.
- **Demerits:** less precise than simple random sampling of the same size, because units in a cluster tend to be alike.
- **Versus stratified sampling:** strata are internally similar and every stratum is sampled; clusters should ideally be internally mixed, and only some clusters are drawn. Multi-stage sampling is an extension.

> **Example:** NSSO / NSO household surveys use multi-stage sampling in which villages (rural) and urban blocks (urban) are the first-stage units – a form of cluster sampling (NSO survey design documents).

*Takeaway:* Cluster sampling trades a little precision for big savings in cost and time.

> **मराठीत समजून घ्या:** गुच्छ नमुना निवड म्हणजे लोकसंख्या गटांत (वॉर्ड, गावे) वाटून काही गट यादृच्छिक पद्धतीने निवडणे आणि त्या गटांतील सर्वांचा अभ्यास करणे. स्वस्त व जलद, पण अचूकता थोडी कमी. उदाहरण: जिल्ह्यातील सर्व घरांऐवजी 10 गावे निवडून त्यांतील प्रत्येक घराचे सर्वेक्षण.
> **परीक्षेत लिहिताना:** व्याख्या, उदाहरण, फायदे-तोटे आणि stratified sampling शी फरक लिहा.

*Source: Block 3, Unit 9 – Sampling Methods*

<!-- -->

### (d) Mode
**The mode (बहुलक) is the value that occurs most often in a distribution – the point of maximum concentration.**
- For discrete data: the value with the highest frequency.
- For grouped data:

> **Mode = L + [(f₁ − f₀) ÷ (2f₁ − f₀ − f₂)] × h**
> f₁ = frequency of modal class; f₀, f₂ = frequencies of the classes before and after it

- Empirical relation (moderately skewed data): Mode ≈ 3 Median − 2 Mean.
- **Merits:** easy to understand; not affected by extreme values; can be located from a histogram; works for qualitative data (most popular shirt size, commonest brand).
- **Demerits:** may be ill-defined or there may be two modes (bimodal); not based on all observations; not suited to further algebra.

> **Example:** A shoe shop stocks most pairs in size 8 if size 8 is the mode of its customers' sizes – the mean size (say 7.6) is of no use for stocking.

*Takeaway:* The mode is the "most popular" value – ideal for stocking and design decisions.

> **मराठीत समजून घ्या:** बहुलक म्हणजे सर्वात जास्त वेळा येणारा आकडा. उदाहरण: दुकानात सर्वात जास्त खपणारा शर्टचा आकार (M) – दुकानदार तोच जास्त ठेवतो. टोकाच्या आकड्यांचा परिणाम होत नाही, पण कधी दोन बहुलक असू शकतात.
> **परीक्षेत लिहिताना:** गटबद्ध माहितीचे सूत्र, 3 Median − 2 Mean हा संबंध आणि फायदे-तोटे लिहा.

*Source: Block 1, Unit 3 – Measures of Central Tendency*

<!-- -->

### (e) Two-tailed tests
**In a two-tailed test (द्विपुच्छ चाचणी) the alternative hypothesis has no direction, H₁: μ ≠ μ₀, so the rejection region is split equally between both tails of the curve.**
- At α = 5%, each tail has 2.5%; critical values are **Z = ±1.96** (±2.58 at 1%).
- Reject H₀ if |Z calculated| > 1.96.
- A **one-tailed test** (H₁: μ > μ₀ or μ < μ₀) puts all of α in one tail (critical Z = 1.645 at 5%), used when only one direction matters.

| Test | H₁ | Critical Z at 5% |
|---|---|---|
| Two-tailed | μ ≠ μ₀ | ±1.96 |
| Right-tailed | μ > μ₀ | +1.645 |
| Left-tailed | μ < μ₀ | −1.645 |

> **Example:** A machine is set to fill 500 g packets. Both over-filling (loss to the firm) and under-filling (legal trouble) are bad, so H₀: μ = 500 vs H₁: μ ≠ 500 is tested two-tailed.

*Takeaway:* Use a two-tailed test whenever a difference in either direction matters.

> **मराठीत समजून घ्या:** द्विपुच्छ चाचणीत आपण "फरक आहे का" एवढेच तपासतो – वाढ असो वा घट. म्हणून 5% धोका दोन्ही टोकांना 2.5% असा वाटला जातो आणि सीमा ±1.96. उदाहरण: तेलाचा डबा 1 लिटरपेक्षा कमी भरला तरी चूक आणि जास्त भरला तरी तोटा – म्हणून दोन्ही बाजू तपासतो.
> **परीक्षेत लिहिताना:** H₀, H₁, ±1.96 सीमा, आकृती आणि one-tailed शी फरकाचा तक्ता लिहा.

*Source: Block 3, Unit 11 – Testing of Hypotheses*

---

# Section B (Compulsory)

## Q7. Why is forecasting so important in business? Identify applications of forecasting for (a) long-term decisions, (b) medium-term decisions and (c) short-term decisions.

### Introduction
**Forecasting (पूर्वानुमान) is the scientific estimation of future values – demand, sales, prices, costs – using past data and a clear model.** IGNOU separates it from **prediction (भाकीत)**, which is a subjective guess based on a person's hunch. Forecasting is objective and repeatable, though judgement is often added.

### Why forecasting is important
1. **Basis of planning (नियोजनाचा पाया)** – every plan (production, finance, manpower, marketing) starts with a demand forecast.
2. **Long lead times** – a factory takes 1–5 years to build, so it must be designed for future demand; a wrong forecast means idle capacity or shortages.
3. **Managing uncertainty (अनिश्चितता)** – competitors, technology, policy, weather and tastes change; forecasting reduces, though it cannot remove, this risk.
4. **Resource allocation** – guides investment, raw-material purchase, recruitment and borrowing.
5. **Cost control** – avoids excess inventory (साठा), stock-outs, overtime and idle time.
6. **Pricing, distribution and promotion** – e.g. umbrella makers plan for the monsoon.
7. **Control** – comparing forecast with actual shows deviations early.

### Applications by planning horizon

```mermaid
flowchart TD
    A["Business forecasting"] --> L["Long term - years"]
    A --> M["Medium term - months to 2 years"]
    A --> S["Short term - days to months"]
    L --> L1["New plant, new product, markets - Delphi, technological forecasting"]
    M --> M1["Annual production, manpower, budgets - regression, decomposition"]
    S --> S1["Scheduling, inventory, cash - moving average, exponential smoothing"]
```
*Figure: Forecasting horizons, decisions and methods (draw as a tree in the exam)*

**(a) Long-term decisions (दीर्घकालीन निर्णय – several years)**
- *Decisions:* new or bigger plant, new product, entry into new markets, new technology, mergers, **capital budgeting (भांडवली अंदाजपत्रक)**, location.
- *Nature:* little past data; high uncertainty.
- *Methods:* **technological forecasting**, the **Delphi technique** (anonymous expert opinion in rounds until consensus – तज्ज्ञांचे एकमत), surveys, scenario building, growth curves, cross-impact analysis.
- *Example:* a car maker estimating electric-vehicle demand for 2032 before building a battery plant.

**(b) Medium-term decisions (मध्यमकालीन निर्णय – a few months to about two years)**
- *Decisions:* aggregate production planning for next year, manpower and recruitment, inventory policy, annual budgets, sales targets, supplier contracts.
- *Methods:* **regression (प्रतीपगमन)** and causal / econometric models (sales linked to income, price, advertising), time series decomposition (trend × seasonal), buyer-intention surveys.
- *Example:* an FMCG firm forecasting next year's quarterly demand to fix production and hire seasonal workers before the festive season.

**(c) Short-term decisions (अल्पकालीन निर्णय – days to a few months)**
- *Decisions:* daily or weekly production scheduling, job assignment, purchase orders, stock replenishment, cash management, shift staffing, dispatch.
- *Methods:* simple and weighted **moving averages**, **exponential smoothing (घातांकीय सपाटीकरण)**, short-term Box-Jenkins models.
- *Example:* a dairy forecasting tomorrow's milk demand zone-wise; a bank branch forecasting cash withdrawals before a long weekend.

| Horizon | Typical decisions | Data available | Typical methods |
|---|---|---|---|
| Long | Plant, product, market entry | Little | Delphi, technological forecasting, scenarios |
| Medium | Annual plan, budget, manpower | Moderate | Regression, decomposition, surveys |
| Short | Scheduling, inventory, cash | Plenty | Moving average, exponential smoothing |

### Choosing a method
The choice depends on the time horizon, data available, data pattern, accuracy needed, cost and ease of understanding. Forecasts must be tracked (forecast errors, tracking signal) and revised.

> **Example:** The India Meteorological Department issues a long-range monsoon forecast every April and updates it in late May or June (IMD). Fertiliser, tractor, two-wheeler and FMCG companies use it to plan rural supply, and the RBI's Monetary Policy Committee publishes inflation projections every policy meeting – forecasting at the national level (RBI Monetary Policy Statements).

### Conclusion
Forecasting turns past data and expert judgement into estimates of the future. Long-term forecasts guide strategy, medium-term forecasts guide tactical plans, and short-term forecasts guide daily operations. No forecast is perfect, but a firm that forecasts and revises regularly makes fewer costly mistakes than one that relies on guesswork.

> **मराठीत समजून घ्या:** पूर्वानुमान म्हणजे भूतकाळातील आकडे आणि ठराविक पद्धत वापरून भविष्यातील मागणी, विक्री किंवा खर्चाचा शास्त्रीय अंदाज. "मला वाटते" असा अंदाज म्हणजे भाकीत, तर पूर्वानुमान आकड्यांवर आधारित असते.
> महत्त्व: सर्व नियोजनाचा पाया, कारखाना उभारायला वर्षे लागतात, अनिश्चितता कमी होते, साठा व खर्च नियंत्रणात राहतो.
> दीर्घकालीन (वर्षे): नवीन कारखाना, नवीन उत्पादन – डेल्फी पद्धत (तज्ज्ञांची मते). मध्यमकालीन (महिने ते 2 वर्षे): वार्षिक उत्पादन, भरती, अंदाजपत्रक – प्रतीपगमन. अल्पकालीन (दिवस-आठवडे): रोजचे उत्पादन, साठा, रोकड – चल सरासरी.
> साधे उदाहरण: शेतकरी हवामान अंदाज पाहून कोणते पीक घ्यायचे (दीर्घ), खत कधी आणायचे (मध्यम) आणि उद्या पाणी द्यायचे का (अल्प) हे ठरवतो.
> **परीक्षेत लिहिताना:** (1) व्याख्या आणि forecasting vs prediction फरक लिहा. (2) महत्त्वाचे 6–7 मुद्दे द्या. (3) तिन्ही कालावधींसाठी निर्णय, पद्धती व उदाहरण लिहून शेवटी तुलनेचा तक्ता द्या – हा 20 गुणांचा प्रश्न आहे.

*Source: Block 4, Unit 13 – Business Forecasting (13.1 Introduction, 13.2 Long-term, 13.3 Medium and short-term decisions, 13.4 Choice of method)*

---

## Q8. A marketing manager wants to know if a display at the point of purchase helps increase sales. Unless there is strong evidence to the contrary, he believes such displays do not affect sales. Shops without display: n₁ = 70, mean = ₹6,000, S.D. = ₹1,004. Shops with display: n₂ = 36, mean = ₹6,500, S.D. = ₹1,200. What should he conclude at the 5% level? (Tabulated value = 1.645.)

### Introduction
**Hypothesis testing (गृहीतक चाचणी) is a method of deciding, from sample evidence, whether a claim about a population should be accepted or rejected.** Here we test whether shops with a point-of-purchase display have higher average sales. Both samples are large (n ≥ 30), so we use the **Z-test for the difference between two means**.

```mermaid
flowchart LR
    A["1 State H0 and H1"] --> B["2 Choose test and level 5%"]
    B --> C["3 Compute SE and Z"]
    C --> D["4 Compare with 1.645"]
    D --> E["5 Decide and interpret"]
```
*Figure: Steps of a hypothesis test (draw this as a simple box diagram in the exam)*

### Step 1 – Hypotheses
Let μ₁ = mean weekly sales without display, μ₂ = mean weekly sales with display.
- **H₀ (शून्य गृहीतक): μ₂ ≤ μ₁** – display does not increase sales (the manager's prior belief).
- **H₁ (पर्यायी गृहीतक): μ₂ > μ₁** – display increases sales.

This is a **right-tailed (one-tailed) test**, consistent with the given critical value 1.645.

### Step 2 – Test statistic

> **SE = √(s₁²/n₁ + s₂²/n₂)** and **Z = (x̄₂ − x̄₁) ÷ SE**

| Item | Working | Value |
|---|---|---|
| s₁²/n₁ | 1,004² ÷ 70 = 10,08,016 ÷ 70 | 14,400.23 |
| s₂²/n₂ | 1,200² ÷ 36 = 14,40,000 ÷ 36 | 40,000.00 |
| Sum | 14,400.23 + 40,000 | 54,400.23 |
| Standard error (प्रमाणित त्रुटी) | √54,400.23 | 233.24 |
| Difference in means | 6,500 − 6,000 | 500 |
| Z | 500 ÷ 233.24 | **2.14** |

### Step 3 – Decision rule
At α = 0.05 (right tail), Z critical = **1.645**. Reject H₀ if Z calculated > 1.645.

### Step 4 – Decision
Z calculated = 2.14 > 1.645, so **H₀ is rejected**.

*(Even with a two-tailed test at 5%, |Z| = 2.14 > 1.96, so the conclusion would be the same.)*

**Assumptions:** independent random samples; large samples, so the difference of means is approximately normal (central limit theorem – केंद्रीय सीमा प्रमेय); other factors such as location and season are comparable for both groups.

> **Example:** Supermarkets such as large Indian retail chains routinely run "end-cap" or counter displays for new products; tests like this one tell them whether the display earns more than its cost before rolling it out to all stores (general retail practice; figures in this question are the examiner's).

### Conclusion
There is significant evidence at the 5% level of significance (सार्थकता पातळी) that point-of-purchase displays increase weekly sales. The ₹500 difference in average sales is too large to be due to chance alone. The manager should use displays, after checking that the extra margin on ₹500 more weekly sales exceeds the cost of the display.

> **मराठीत समजून घ्या:** प्रश्न: दुकानात वस्तूचे प्रदर्शन (display) लावल्याने विक्री खरोखर वाढते का?
> पायरी 1: शून्य गृहीतक – "प्रदर्शनाने विक्री वाढत नाही" (व्यवस्थापकाचे मत); पर्यायी – "विक्री वाढते". फक्त वाढ तपासायची म्हणून उजव्या टोकाची चाचणी, सीमा 1.645.
> पायरी 2: दोन्ही नमुने मोठे (70 व 36), म्हणून Z चाचणी. प्रमाणित त्रुटी = √(1004² ÷ 70 + 1200² ÷ 36) = √54,400 ≈ 233.24 – म्हणजे नमुन्यांमुळे सरासरीत सहज किती फरक पडू शकतो याचे माप.
> पायरी 3: प्रत्यक्ष फरक 500; Z = 500 ÷ 233.24 = 2.14. म्हणजे हा फरक सहज येणाऱ्या फरकाच्या दुपटीपेक्षा जास्त आहे.
> पायरी 4: 2.14 > 1.645, म्हणून शून्य गृहीतक नाकारले – प्रदर्शनाने विक्री वाढते.
> साधे उदाहरण: किराणा दुकानात काउंटरजवळ चॉकलेट ठेवल्यावर विक्री वाढते का, हे दोन गटांतील दुकानांची तुलना करून याच पद्धतीने तपासता येते.
> **परीक्षेत लिहिताना:** (1) H₀ व H₁ स्पष्ट लिहा आणि one-tailed का ते सांगा. (2) SE व Z ची पूर्ण गणना तक्त्यात दाखवा. (3) निर्णय नियम, निर्णय आणि व्यवहारातील अर्थ (display वापरावे) असा निष्कर्ष लिहा.

*Source: Block 3, Unit 11 – Testing of Hypotheses (Test for difference between two population means, large samples); Unit 10 – Sampling Distributions*
