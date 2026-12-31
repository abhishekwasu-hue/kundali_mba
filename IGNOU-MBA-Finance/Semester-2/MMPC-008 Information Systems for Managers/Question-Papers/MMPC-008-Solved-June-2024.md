# MMPC-008: Information Systems for Managers — Solved Paper, June 2024

*3 hours · 100 marks · attempt any five of seven questions · 20 marks each · weightage 70%*

## Paper at a glance (या पेपरमध्ये काय विचारले)

| Q | Topic | Unit | Type | Asked in how many papers |
|---|---|---|---|---|
| Q1 | Application software and system software | 3 | Theory | 2 of 9 |
| Q2 | Programmed and non-programmed decisions | 7 | Theory | 1 of 9 |
| Q3 | Outsourcing information systems | 9 | Theory | 2 of 9 |
| Q4 | Data warehouse: concept and characteristics | 13 | Theory | 4 of 9 |
| Q5 | Information system and its types | 1, 9 | Theory | 2 of 9 |
| Q6 | Control structures of a program | 11 | Theory | 1 of 9 |
| Q7 (a) | Computer aided decision making | 1 | Short notes | 2 of 9 |
| Q7 (b) | Business Process Re-engineering | 8, 9 | Short notes | 1 of 9 |
| Q7 (c) | Features of Java | 11 | Short notes | 3 of 9 |
| Q7 (d) | Goals of Artificial Intelligence | 14 | Short notes | 2 of 9 |
| Q7 (e) | Secondary memory | 2 | Short notes | 1 of 9 |

*Counted from all 9 papers, June 2022 to June 2026. A topic is counted once per paper, as a long question or a short note. Q4 counts every question on the data warehouse and its metadata.*

> **परीक्षेत लिहिताना:** आधी १० मिनिटे पेपर वाचा आणि सातपैकी पाच प्रश्न निवडा. प्रत्येक उत्तराला ३३ मिनिटे द्या आणि शेवटची ५ मिनिटे उत्तरे तपासायला ठेवा: १० + ५ × ३३ + ५ = १८० मिनिटे. Q1, Q2 आणि Q3 मध्ये तुलना आणि ठरलेले मुद्दे आहेत, म्हणून ते लिहायला सोपे आहेत. Q4 हा विषय चार पेपरमध्ये आला आहे. Q6 निवडला तर प्रत्येक प्रकाराची छोटी रचना (pseudo-code) लिहावी लागते.

## Q1. “System software and application software are computer programs.” Distinguish between application software and system software. (संगणक चालवणारे आणि आपले काम करणारे सॉफ्टवेअर यांतील फरक) [20 marks]

> **In short:** Both are computer programs. System software runs the computer and supports other programs; application software uses the computer to do the user's own work.

### Introduction

A computer without programs is only a machine. A **program** (संगणकाला क्रमाने दिलेल्या सूचना) is a set of instructions that tells it what to do. A group of programs is called software. System software and application software are both made of programs, as the statement says. But they do different jobs.

```mermaid
flowchart TD
    A["User"] --> B["Application software"]
    B --> C["System software"]
    C --> D["Computer hardware"]
```

*Figure: Place of the two kinds of software (draw this in the exam)*

### System software (संगणक चालवणारे प्रोग्राम)

**System software** coordinates the parts of the computer. It is a go-between for application software and hardware. It has three groups:

1. **Operating system** (यंत्र व वापरणारा यांतील मुख्य सॉफ्टवेअर). It manages memory, files, devices and security. Windows, Linux and Android are examples.
2. **Language translators** (प्रोग्राम यंत्राच्या भाषेत बदलणारे सॉफ्टवेअर). Assembler, compiler and interpreter change a program into machine language.
3. **Utility programs** (संगणकाच्या देखभालीची छोटी साधने). They do common jobs, such as copying and sorting files.

### Application software (वापरणाऱ्याचे काम करून देणारे प्रोग्राम)

**Application software** does a specific job directly for the user. It may be:

1. a single program, such as an image viewer;
2. a **package** (एकत्र काम करणाऱ्या काही प्रोग्रामचा गट), such as a spreadsheet;
3. a **suite** (समान स्वरूपाचा मोठा संच), such as Microsoft Office;
4. a larger system, such as a **database management system** (माहितीसाठा सांभाळणारे सॉफ्टवेअर).

Word processors, WhatsApp, Zoom, payroll software and ERP are common examples.

### Difference between the two (मुद्देसूद फरक)

| Basis | System software | Application software |
|---|---|---|
| Purpose | Runs and controls the computer | Solves a specific problem of the user |
| Works for | The machine and other programs | The user |
| Installation | Installed with the operating system | Installed when the user needs it |
| User contact | Mostly works in the background | User works with it directly |
| Dependence | Can run without application software | Cannot run without system software |
| Number on a machine | Usually one operating system | Many applications at the same time |
| Level | Low-level, close to hardware | High-level, close to the user |
| Update | Through the system, such as Windows Update | Usually by its own maker |
| Examples | OS, compiler, **device driver** (एखादे यंत्र चालवणारा छोटा प्रोग्राम) | Excel, Tally, CRM, media player |

*Table: System software and application software compared (draw this in the exam)*

### The main differences explained (तक्त्यातील महत्त्वाचे मुद्दे)

1. **Purpose.** If the job is "keep the computer working", it is system software. If the job is "prepare the salary sheet", it is application software.
2. **Dependence** (कोण कोणाशिवाय चालू शकत नाही). A computer can start with only an operating system. But no application can start without it.
3. **User contact.** We open an application by our own choice. System software starts with the computer and works quietly.
4. **Choice.** A firm may use one operating system on all computers. But the accounts, sales and stores departments need different applications.

### How they work together

System and application software are different, but they are partners. Suppose a user clicks "Print" in Word:

1. Word sends the request to the operating system.
2. The operating system calls the printer driver.
3. The driver gives detailed instructions to the printer.

The user sees only Word. The system software does the hidden work.

### Example

**Example** *(hypothetical)*. A medical shop in Sangli buys a new computer.

- It comes with Windows. This is system software. It starts the machine and controls the keyboard and printer.
- The owner installs billing software. This is application software. It makes bills and shows the stock.

One day the billing software stops working. Windows still runs, and he can play music or browse. Another day Windows fails. Now nothing works, not even billing. This shows that the application depends on the system software.

### Conclusion

System software makes the computer ready for work, and application software gets the work done. One is close to the machine; the other is close to the user. A manager must choose both carefully, because a good application cannot run well on unsuitable system software.

> **मराठीत समजून घ्या:** रेल्वेचे उदाहरण घ्या. रूळ, सिग्नल आणि नियंत्रण कक्ष म्हणजे system software. प्रवासी गाडी आणि मालगाडी म्हणजे application software. प्रवासी गाडीत बसतो, रूळ आणि सिग्नल यांचा तो विचारही करत नाही. गाड्या अनेक असतात, पण नियंत्रण व्यवस्था एकच असते. एक गाडी रद्द झाली तरी बाकी चालतात; पण सिग्नल बंद पडले तर सगळ्याच गाड्या थांबतात.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - प्रश्नात "Distinguish" आहे, म्हणून तुलनेचा तक्ता हा मुख्य भाग आहे; किमान सात मुद्दे लिहा.
> - दोन्हींची व्याख्या आणि तीन-तीन उदाहरणे आधी द्या.
> - Compiler आणि device driver हे system software आहे; त्यांना application software मध्ये टाकू नका.

*📘 Source: Block 1, Unit 3 "Computer Software" — §3.3–3.5*

## Q2. “Managerial decisions are classified into programmed and non-programmed categories.” Explain both the decisions in brief. (नियमाने घ्यायचे आणि अनुभवाने घ्यायचे निर्णय) [20 marks]

> **In short:** Programmed decisions are routine and follow a fixed rule, so a computer can take them. Non-programmed decisions are new and need the manager's judgment.

### Introduction

A manager takes many decisions. Some come every day, such as how much stock to order. Some come once in many years, such as where to build a new factory. The first type can follow a rule; the second type cannot. This is why decisions are put into two categories. They are also called structured and unstructured decisions.

```mermaid
flowchart TD
    A["Managerial decisions"] --> B["Programmed"]
    A --> C["Non-programmed"]
    B --> D["Routine, fixed rule"]
    C --> E["New, needs judgment"]
```

*Figure: Two categories of managerial decisions (draw this in the exam)*

### Programmed decisions (पुन्हा पुन्हा येणारे, नियमाने घेता येणारे निर्णय)

A **programmed decision** is a routine decision that can be automated. The steps are clear, so they can be written as a computer program.

**Features:**

1. The problem is clear and comes again and again.
2. It is solved by an **algorithm** (उत्तरापर्यंत नेणाऱ्या ठरलेल्या पायऱ्या). When the best answer exists, the algorithm finds it.
3. It uses a large amount of data and only a few rules.
4. **Linear programming** (मर्यादित साधनांतून सर्वाधिक नफा काढण्याचे गणित) and other mathematical tools can be used.
5. It is mostly taken at the operational level.

**Examples:** best product mix, lowest-cost production schedule, reorder level and payroll.

### Non-programmed decisions (नवे, नियम नसलेले निर्णय)

A **non-programmed decision** is a new or unusual decision for which no ready rule exists. It cannot be fully automated.

**Features:**

1. The problem is unclear, or it has not come before.
2. It needs experience and judgment.
3. It uses **heuristics** (अनुभवावरून पटकन निर्णय घेण्याचे नियम). They give a good answer, but not always the best one.
4. It often needs information from outside the firm.
5. It is mostly taken by top management.

**Steps (Dewey):** identify the problem, identify the alternatives, and select the best one.

**Examples:** setting up a new plant, starting a new product, entering a new market.

### Difference between the two (दोघांची तुलना)

| Basis | Programmed | Non-programmed |
|---|---|---|
| Nature | Routine, repeated | New, one-time |
| Structure | Structured | Unstructured |
| Method | Algorithm, formula | Judgment, heuristics |
| Result | Best answer, if it exists | Good answer, not guaranteed best |
| Level | Mostly operational | Mostly top |
| Computer support | TPS, MIS | **Decision support system** (पर्याय तपासायला मदत करणारी प्रणाली), EIS |
| Example | Reorder of stock | New plant |

*Table: Programmed and non-programmed decisions compared (draw this in the exam)*

### Example of a programmed decision: a small trader

**Example** *(hypothetical figures, method from the IGNOU book)*. A trader buys food packets at ₹20 and sells them at ₹30. He returns unsold packets at ₹10. He orders 100 packets. So the gain is ₹10 on each packet sold, and the loss is ₹10 on each packet returned.

| Demand | Formula | Substitution | Profit |
|---|---|---|---|
| 120 packets | Gain × packets ordered | 10 × 100 | ₹1,000 |
| 80 packets | Gain × sold − Loss × returned | 10 × 80 − 10 × 20 | ₹600 |
| 50 packets | Gain × sold − Loss × returned | 10 × 50 − 10 × 50 | ₹0 |

*Table: Profit for an order of 100 packets*

The rule is clear, so a computer can calculate the profit for any order quantity. Anyone in the shop can use it. This makes it a programmed decision.

### Example of a non-programmed decision

The same trader thinks of opening a second shop in another town. No formula gives the answer. He studies the place, talks to people, compares two or three towns and uses his experience. A computer can show costs and expected sales, but he must judge.

### Why the difference matters for information systems

- For programmed decisions, the system can decide automatically and only report to the manager. This saves his time.
- For non-programmed decisions, the system must be flexible. It needs easy access to data, graphs and **what-if analysis** (एक आकडा बदलून निकाल कसा बदलतो ते पाहणे).
- Some decisions are between the two. They are called semi-structured: one part follows a rule, and the rest needs judgment.

### Conclusion

Programmed decisions need a good rule; non-programmed decisions need a good manager. Simon predicted in the 1950s that more decisions would become programmable, and this has largely come true. This leaves managers more time for the difficult, new decisions.

> **मराठीत समजून घ्या:** घरात गॅस सिलिंडर संपत आला की लगेच नवा मागवतात. यासाठी विचार करावा लागत नाही; नियम ठरलेला आहे. हा programmed निर्णय. पण मुलाला पुढे कोणते शिक्षण द्यायचे, हा निर्णय रोज येत नाही. त्यासाठी आवड, खर्च आणि भविष्य यांचा विचार करावा लागतो, मोठ्यांचा सल्ला घ्यावा लागतो. तो non-programmed निर्णय. पहिला निर्णय यंत्र घेऊ शकते; दुसऱ्यात यंत्र फक्त माहिती देते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - दोन्ही प्रकारांना सारखी जागा द्या: अर्थ, पाच वैशिष्ट्ये, उदाहरणे. मग तुलनेचा तक्ता काढा.
> - Algorithm उत्तम उत्तर देते, heuristic पुरेसे चांगले उत्तर देते; हे उलट लिहू नका.
> - व्यापाऱ्याचा छोटा हिशेब (१००० आणि ६०० रुपये) लिहिला तर programmed निर्णय स्पष्ट होतो.

*📘 Source: Block 2, Unit 7 "Transaction Processing Systems, DSS, and EIS" — §7.6*

## Q3. What do you understand by outsourcing information systems? Explain advantages and disadvantages of outsourcing. (संगणक प्रणालीचे काम बाहेर देणे: अर्थ, फायदे आणि तोटे) [20 marks]

> **In short:** Outsourcing means giving information system work to an outside specialist. It saves money and gives flexibility, but may cause loss of control, leakage of secrets and dependency.

### Introduction

A firm can run its computer work in two ways. It can keep its own IT department, or it can hire an outside expert. The second way is outsourcing. It has clear gains and also real risks, so a manager must know both.

### Meaning of outsourcing information systems (माहिती प्रणालीचे काम बाहेर देणे)

**Outsourcing** (बाहेरच्या तज्ज्ञ कंपनीकडून काम करून घेणे) means handing over information system work to an outside **vendor** (सेवा विकणारी बाहेरची कंपनी) who specialises in it. Three kinds of work can be given:

1. running the computer centre;
2. managing the telecommunication network;
3. developing applications.

It is not a new idea. In 1963, Electronic Data Systems (EDS) already processed data for Frito-Lay and Blue Cross. Outsourcing grew because IT became a very large part of the spending of big firms. Managers began to look for ways to control this cost.

### Advantages of outsourcing (काम बाहेर दिल्याने काय मिळते)

```mermaid
flowchart TD
    A["Advantages of outsourcing"] --> B["Economy"]
    A --> C["Service quality"]
    A --> D["Predictability"]
    A --> E["Flexibility"]
    A --> F["Variable cost"]
    A --> G["Free resources"]
```

*Figure: Six advantages of outsourcing (draw this in the exam)*

1. **Economy.** The vendor serves many clients with the same skills and machines. This gives **economies of scale** (खूप ग्राहकांमुळे प्रत्येकामागचा खर्च कमी होणे). So it can give the same service for less money.
2. **Service quality.** A vendor that gives poor service loses the client. So the firm has more control over a vendor than over its own staff. It may get better service at the same cost or less.
3. **Predictability** (खर्च किती येईल ते आधीच कळणे). A contract fixes the price and the level of service. The firm knows its cost in advance.
4. **Flexibility.** When business grows, the vendor supplies more capacity. The firm need not rebuild its own computer centre.
5. **Fixed costs become variable.** In some contracts the firm pays per unit, for example per salary cheque processed. It pays only for what it uses.
6. **People and money become free.** Skilled staff can move to more important work. Sometimes the firm also sells its computers to the vendor and gets cash.

### Disadvantages of outsourcing (काम बाहेर दिल्याने कोणते धोके)

1. **Loss of control** (बाहेरची कंपनी सांगेल ते मान्य करावे लागणे). The firm may have to accept the technology, service and fees that the vendor offers. If this vendor becomes the only choice, costs can rise. The firm also loses control over its technical future.
2. **Vulnerability of strategic information** (धंद्याची गुपिते बाहेर जाण्याची भीती). Outsiders run or build the systems. Trade secrets may reach competitors. This is most harmful in systems that give the firm its special strength.
3. **Dependency** (बाहेरची कंपनी अडचणीत आली तर आपणही अडकणे). The firm depends on the life and health of the vendor. If the vendor has money problems or its service falls, the client also suffers.

### Advantages and disadvantages side by side (फायदे आणि तोटे समोरासमोर)

| Point | Advantage | Disadvantage | What the manager can do |
|---|---|---|---|
| Cost | Lower, and known in advance | Can rise if only one vendor is left | Compare vendors before renewal |
| Control | Poor vendor can be changed | Vendor may decide the technology | Keep technology planning inside |
| Information | Handled by experts | Secrets may leak | Give out only non-secret work |
| Continuity | Extra capacity when needed | Work stops if the vendor fails | Keep a backup plan in the contract |

*Table: Two sides of outsourcing (draw this in the exam)*

### When is it suitable?

- **Suitable:** payroll, cafeteria accounts and employee insurance claims. They give no special advantage, and a short delay does no great harm.
- **Not suitable:** airline reservation or plant scheduling. They are **mission-critical** (बंद पडले तर संस्थाच थांबेल असे काम). Even a few hours of failure can cause a heavy loss.

### Example

**Example** *(hypothetical)*. A garment firm in Solapur has 500 workers. Its own payroll section costs ₹45,000 a month. A vendor charges ₹60 per worker, so the bill is 500 × 60 = ₹30,000. The firm saves ₹15,000 a month. This is the advantage of economy.

After a year the vendor closes suddenly, and salaries are late by ten days. This is the disadvantage of dependency. The firm then signs with a new vendor and also keeps a monthly copy of all salary data.

### Conclusion

Outsourcing is neither fully good nor fully bad. It is useful for routine work and risky for secret or critical work. A firm should hand over the work but keep the control, with a clear contract and regular checking.

> **मराठीत समजून घ्या:** शाळेची बस स्वतः घ्यायची की गाडीवाल्याला ठेका द्यायचा, हा प्रश्न अनेक शाळांना पडतो. ठेका दिला तर बस विकत घेणे, चालक आणि दुरुस्ती यांची काळजी नसते, आणि महिन्याचा खर्च आधीच कळतो. पण गाडीवाल्याने अचानक दर वाढवला किंवा काम बंद केले, तर सगळी मुले अडकतात. Outsourcing मध्येही असेच फायदे आणि धोके असतात. म्हणून साधे काम बाहेर द्यावे आणि करार पक्का करावा.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - सहा फायदे आणि तीन तोटे क्रमांकासह लिहा; प्रत्येकाला दोन-तीन वाक्ये द्या.
> - समोरासमोर तक्ता काढा.
> - Payroll बाहेर देता येते, airline reservation नाही; हे उदाहरण आणि EDS, 1963 लक्षात ठेवा.

*📘 Source: Block 3, Unit 9 "Building Information Systems" — §9.6*

## Q4. Explain the concept of data warehousing. Also, describe the various characteristics of a data warehouse. (निर्णयासाठी वेगळा माहितीसाठा उभारणे आणि त्याची चार लक्षणे) [20 marks]

> **In short:** A data warehouse is a separate store of old and new data for management decisions. It is subject-oriented, integrated, time-variant and non-volatile.

### Introduction

A bank's daily database is busy with deposits and withdrawals. If the head office asks it to compare five years of deposits, daily work may become slow. Also, old data may not be there. So firms build a separate store for study and decisions. This is a data warehouse.

### Concept of data warehousing (निर्णयासाठी जुनी माहिती एकत्र ठेवणे)

Bill Inmon, called the father of data warehousing, defined it as follows: *"A data warehouse is a subject-oriented, integrated, time-variant, non-volatile collection of data in support of management's decisions."*

**Data warehousing** is the whole work of collecting data from many places, cleaning it, storing it and giving it to managers. It does not replace the daily database. It takes data from it.

### How it works (माहिती कुठून येते आणि कुठे जाते)

```mermaid
flowchart LR
    A["Daily systems, outside data"] --> B["Extract, transform, load"]
    B --> C["Data warehouse"]
    C --> D["Query manager"]
    D --> E["Reports, OLAP, data mining"]
```

*Figure: From daily data to decisions (draw this in the exam)*

1. **Sources.** Data comes from billing, stock and accounts systems. Outside data, such as weather or census figures, can be added.
2. **ETL: extract, transform, load** (माहिती काढणे, स्वच्छ करून जुळवणे आणि भरणे). The **load manager** takes the data, removes errors, makes all codes the same and stores it.
3. **Warehouse.** It keeps detailed data, summaries and **metadata** (माहितीची ओळख सांगणारी माहिती).
4. **Query manager.** It sends each user's question to the right table.
5. **Users.** Managers study the data with OLAP and data mining tools.

### Characteristics of a data warehouse (साठ्याची चार ओळखचिन्हे)

```mermaid
flowchart TD
    A["Data warehouse"] --> B["Subject-oriented"]
    A --> C["Integrated"]
    A --> D["Time-variant"]
    A --> E["Non-volatile"]
```

*Figure: Four characteristics given by Inmon (draw this in the exam)*

**1. Subject-oriented** (ग्राहक, उत्पादन अशा विषयांनुसार माहिती). Data is arranged by subjects, such as customer, product and region. A daily system is arranged by process, such as invoice and payment. *Example:* a manager can see sales by product, by region or by salesman.

**2. Integrated** (वेगवेगळ्या ठिकाणची माहिती एकाच पद्धतीत). Different systems write the same thing in different ways. One writes a phone number as 033-29-70701, another as 0332970701. One writes Y/N, another 0/1. The warehouse changes all of them to one form. So the whole firm gets one view.

**3. Time-variant** (प्रत्येक आकड्यासोबत त्याचा काळ). A daily system shows the present position. A warehouse keeps data of many years, and every record has a time. *Example:* sales of March can be compared for the last five years.

**4. Non-volatile** (जुनी माहिती बदलत किंवा पुसत नाही). In a daily system, stock changes with every sale. In a warehouse, data once stored is not changed. New data is only added. By policy, very old data, for example older than ten years, may be moved out.

### Daily database and data warehouse compared (रोजचा साठा आणि निर्णयाचा साठा)

| Point | Daily (operational) database | Data warehouse |
|---|---|---|
| Purpose | Daily transactions | Management decisions |
| Arranged by | Process | Subject |
| Time | Present data | Data of many years |
| Change | Updated all the time | Only additions |
| Form of data | Different in each system | One common form |
| Users | Clerks | Managers and analysts |

*Table: Operational database and data warehouse compared (draw this in the exam)*

### Benefits

- Managers get one correct view of the whole firm.
- They can study trends over many years.
- Heavy questions do not disturb daily work.
- Managers can make their own reports without waiting for the IT department.

### Example

**Example** *(hypothetical)*. A chain has 40 shops in Maharashtra. Its warehouse stores product-wise sales with dates (subject-oriented, time-variant). Some shops write "Sugar 1kg" and others "SGR-1". Both become one name (integrated). Old bills are not changed (non-volatile). The manager finds that sugar sales rise every year before Diwali. So he orders extra stock in September.

### Conclusion

A daily database runs the business; a data warehouse helps to improve it. Its four characteristics make the data clear, uniform, historical and stable. Such data is a strong base for analysis and long-term decisions.

> **मराठीत समजून घ्या:** दुकानात रोजचा गल्ला आणि उधारीची वही असते; तिच्यात दिवसभर नोंदी बदलत राहतात. पण मालक दर महिन्याचा हिशेब एका मोठ्या वहीत स्वच्छ लिहून ठेवतो. त्यात प्रत्येक मालाचे वेगळे पान, सगळीकडे एकच नाव, प्रत्येक नोंदीला महिना, आणि जुने आकडे तो कधी खोडत नाही. दहा वर्षांची ती वही पाहून तो ठरवतो की कोणता माल कधी जास्त भरायचा. ही मोठी वही म्हणजे data warehouse.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - Inmon ची व्याख्या लिहा; तिच्यातच चारही लक्षणे येतात.
> - प्रत्येक लक्षणासाठी एक उदाहरण द्या आणि रोजच्या database शी तुलना करा.
> - Non-volatile म्हणजे "माहिती बदलत नाही, फक्त नवी भर पडते"; "माहिती कधीच हलवत नाहीत" असे लिहू नका.

*📘 Source: Block 4, Unit 13 "Data Warehousing and Data Mining" — §13.3–13.4*

## Q5. What is meant by the term information system? Explain the various types of information system. (माहिती प्रणाली म्हणजे काय आणि कोणत्या पातळीला कोणती प्रणाली) [20 marks]

> **In short:** An information system collects and processes data and gives useful information. Its main types are TPS, MIS, DSS, EIS, workflow, ERP and expert systems.

### Introduction

Every firm has data: bills, attendance, stock and payments. But data alone does not help a manager. It must be changed into information and reach the right person in time. The arrangement that does this is an information system.

### Meaning of information system (कच्च्या आकड्यांतून उपयोगी माहिती देणारी व्यवस्था)

An **information system** collects, stores and processes data and gives information for work and decisions. It has these parts:

- **Hardware:** computers and other machines.
- **Software:** programs that process the data.
- **Database** (एकमेकांशी जोडलेल्या नोंदींचा नीट मांडलेला साठा): related data kept together.
- **Network:** joins the computers.
- **People and processes:** users and their way of working.

```mermaid
flowchart LR
    A["Data"] --> B["Processing"]
    B --> C["Information"]
    C --> D["Decision"]
```

*Figure: Work of an information system (draw this in the exam)*

*Example:* "₹45,000, 12 March, Nashik branch" is data. "Nashik sales fell by 20% this week" is information.

### Types of information system (सात मुख्य प्रकार)

Different levels of a firm need different systems. The IGNOU book describes seven types.

**1. Transaction Processing System, TPS** (रोजचे प्रत्येक व्यवहार नोंदवणारी प्रणाली). It records daily transactions such as sales orders, payroll and deposits. It is the base, because other systems use its data. *Example:* entry of a cash deposit in a bank.

**2. Management Information System, MIS** (व्यवस्थापकांना नियमित सारांश अहवाल देणारी प्रणाली). It takes data from TPS and makes regular summary reports. Its aim is efficient daily work. *Example:* monthly sales by region.

**3. Decision Support System, DSS** (अवघड निर्णयासाठी पर्याय तपासायला मदत करणारी प्रणाली). It helps a manager to study a specific, complex problem. It has analysis tools and can use outside data. It helps the decision but does not make it. *Example:* "If we raise the price by 5%, what will the profit be?"

**4. Executive Information System, EIS** (वरिष्ठांना सारांश व कल दाखवणारी प्रणाली). It is for senior managers. It is very easy to use and shows graphs and trends. The user can open a total and see its details. *Example:* a chairman's screen showing sales of all states.

**5. Workflow system** (काम एका व्यक्तीकडून पुढच्याकडे आपोआप पाठवणारी प्रणाली). It moves a task from one person to the next by fixed rules. *Example:* a loan form goes from the clerk to the loan officer and then to the credit unit on screen.

**6. Enterprise Resource Planning, ERP** (सर्व विभाग एकाच माहितीसाठ्यावर चालवणारे सॉफ्टवेअर). All departments share one database. *Example:* one sales order changes stock, production plan and accounts together.

**7. Expert system** (तज्ज्ञासारखा सल्ला देणारा प्रोग्राम). It has a store of expert knowledge in one field and gives advice. *Example:* a system that suggests the cause of a machine fault.

### Types and levels of management (कोण कोणती प्रणाली वापरतो)

| Type | Main user | Main output |
|---|---|---|
| TPS | Operations staff | Records of transactions, exception reports |
| MIS | Middle managers | Regular summary reports |
| DSS | Managers and analysts | Comparison of alternatives |
| EIS | Top management | Trends and graphs |
| Workflow | Staff of a joined process | Task moved to the next person |
| ERP | All departments | One common set of data |
| Expert system | Staff who need advice | Expert suggestion |

*Table: Types of information system and their users (draw this in the exam)*

The book's Unit 9 also lists two more groups. **Office automation systems**, such as word processors and spreadsheets, help in office work. **Communication systems**, such as e-mail and video meetings, help people to work together.

### Example

**Example** *(hypothetical)*. Think of one sugar factory.

- TPS records the cane received from each farmer.
- MIS gives the monthly crushing report.
- DSS shows the profit at three different cane prices.
- EIS shows the chairman stock and market price in one graph.
- The workflow system moves the cane bill from table to table.

The same data goes up from the gate to the chairman and becomes shorter at each level.

### Conclusion

An information system joins people, machines and data to give useful information. No single type is enough for the whole firm. TPS records, MIS summarises, DSS analyses and EIS shows the direction. Together they support work and decisions at every level.

> **मराठीत समजून घ्या:** रुग्णालयाचे उदाहरण घ्या. प्रत्येक रुग्णाची नोंद आणि पावती म्हणजे TPS. महिन्यात किती रुग्ण आले याचा अहवाल म्हणजे MIS. "दहा खाटा वाढवल्या तर खर्च आणि उत्पन्न किती?" हा हिशेब म्हणजे DSS. संचालकांना एका पडद्यावर दिसणारी स्थिती म्हणजे EIS. लक्षणे पाहून संभाव्य आजार सुचवणारा प्रोग्राम म्हणजे expert system. संस्था एकच, पण प्रत्येक पातळीला वेगळी माहिती लागते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - आधी व्याख्या आणि पाच भाग, मग सात प्रकार. प्रत्येक प्रकारासाठी अर्थ, वापरणारा आणि एक उदाहरण लिहा.
> - TPS खाली आणि EIS वर, असा क्रम ठेवा.
> - DSS निर्णय घेत नाही, फक्त मदत करते; MIS आणि DSS यांची गल्लत करू नका.

*📘 Source: Block 1, Unit 1 "Information Technology: An Overview" — §1.3–1.4; Block 3, Unit 9 "Building Information Systems" — §9.3*

## Q6. “To change the sequential execution of a program we need control structures.” Explain these control structures in brief. (सूचनांचा नेहमीचा क्रम बदलणाऱ्या पद्धती) [20 marks]

> **In short:** A program normally runs line by line. Control structures change this order in three ways: branching chooses a path, looping repeats work and jumping skips lines.

### Introduction

A computer carries out the first line of a program, then the second, then the third. This is **sequential execution** (वरून खाली, एक एक ओळ चालणे). But real work is not so simple. A bank must check whether the balance is enough. A shop must repeat the same work for every bill. For this, the order of lines must change.

### Meaning of control structures (सूचनांचा क्रम ठरवणाऱ्या पद्धती)

**Control structures** are statements that decide which line runs next. They are of three kinds.

```mermaid
flowchart TD
    A["Control structures"] --> B["Branching"]
    A --> C["Looping"]
    A --> D["Jump"]
    B --> E["If, Case"]
    C --> F["For, While, Repeat"]
    D --> G["Goto, Break, Continue"]
```

*Figure: Three kinds of control structures (draw this in the exam)*

### 1. Branching or selection (अट पाहून एक मार्ग निवडणे)

Branching selects one group of statements out of many. The choice depends on a **condition** (जिचे उत्तर हो किंवा नाही असते), which is true or false.

**If–Then–Else** is used when there are two paths.

```text
If balance >= amount Then
    Pay the money
Else
    Print "Balance is low"
End If
```

**Case** is used when there are many paths. The value is matched with each case. If nothing matches, the *default* part runs.

```text
Case (day)
    Case Sunday   : Print "Closed"
    Case Saturday : Print "Half day"
    Default       : Print "Open"
End Case
```

### 2. Looping or iteration (तेच काम पुन्हा पुन्हा करणे)

A **loop** repeats a group of statements. The repeated part is called the body. A loop that never stops is an *infinite loop*. There are three types.

**For loop:** used when we know the number of repeats in advance.

```text
For month = 1 To 12 Step 1
    Print salary slip
End
```

**While loop:** used when the number is not known. The condition is checked **first**. If it is false at the start, the body does not run even once.

```text
While customers are waiting
    Serve the next customer
End
```

**Repeat–Until loop:** the condition is checked **at the end**. So the body runs at least once.

```text
Repeat
    Ask for the PIN
Until the PIN is correct
```

In a While or Repeat loop, something inside the body must change the condition. Otherwise the loop will never end.

| Point | For | While | Repeat–Until |
|---|---|---|---|
| Number of repeats | Known | Not known | Not known |
| Condition checked | Before each pass | Before each pass | After each pass |
| Minimum runs | Zero | Zero | One |
| Stops when | Count is complete | Condition becomes false | Condition becomes true |

*Table: Three loops compared (draw this in the exam)*

### 3. Jump statements (मधल्या सूचना सोडून दुसरीकडे जाणे)

1. **Goto** sends control to another marked line. It is used rarely, because it makes a program hard to follow.
2. **Break** ends the loop at once.
3. **Continue** leaves the present round and starts the next round.

### Functions and modules (मोठ्या प्रोग्रामचे छोटे भाग)

A large program is divided into small **sub-programs** (एकच काम करणारे छोटे प्रोग्राम), called functions or modules. When one is called, control goes to it and then returns. This makes the program easier to write and test.

### Example: all structures together

**Example** *(hypothetical)*. A program checks the marks of 3 students. The pass mark is 40.

```text
passed = 0
For i = 1 To 3 Step 1
    Read marks
    If marks >= 40 Then
        passed = passed + 1
    End If
End
Print passed
```

| Round | Marks | Is marks ≥ 40? | Passed |
|---|---|---|---|
| 1 | 55 | Yes | 1 |
| 2 | 32 | No | 1 |
| 3 | 70 | Yes | 2 |

*Table: Working of the program step by step*

The output is **2**. The For loop repeats the work, and the If statement makes the choice. Without them, we would have to write separate lines for every student.

### Conclusion

Sequence alone can do only simple work. Branching gives a program the power to choose, looping gives it the power to repeat, and jumps let it leave the normal path. With these structures, a short program can handle thousands of records.

> **मराठीत समजून घ्या:** भाकरी करतानाचा विचार करा. "पीठ कोरडे असेल तर थोडे पाणी घाला" हे If. "दहा भाकऱ्या करा" हे For, कारण संख्या माहीत आहे. "पाहुणे जेवत आहेत तोपर्यंत वाढत राहा" हे While. "एक घास खाऊन पाहा, चव जमेपर्यंत मीठ घाला" हे Repeat–Until, कारण आधी करून मग तपासतो. गॅस संपला की लगेच थांबणे म्हणजे Break. प्रोग्राममध्येही सूचनांचा क्रम अशाच पद्धतीने बदलतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - तीन प्रकारांची आकृती काढा आणि प्रत्येक रचनेची ४–५ ओळींची pseudo-code लिहा.
> - While मध्ये अट आधी, Repeat मध्ये अट शेवटी; हा सर्वात महत्त्वाचा फरक आहे.
> - While अट खोटी झाली की थांबतो, Repeat–Until अट खरी झाली की थांबतो; हे उलट लिहू नका.

*📘 Source: Block 3, Unit 11 "Computer Programming and Languages" — §11.4*

## Q7. Write short notes on any three of the following: (a) Computer Aided Decision Making (b) Business Process Re-engineering (c) Features of Java (d) Goals of Artificial Intelligence (e) Secondary Memory (पाचपैकी तीन छोट्या टिपा) [20 marks]

> **In short:** Computers help decisions, BPR redesigns work, Java runs anywhere, AI tries to act like humans and secondary memory keeps data permanently.

### (a) Computer Aided Decision Making (संगणक निर्णयाला मदत कशी करतो)

**Meaning.** A **computer aided decision system** (अवघड निर्णयासाठी पर्याय तपासायला मदत करणारी प्रणाली) helps a manager in all stages of a specific decision. It is also called a decision support system (DSS). It aids the decision; it never makes the decision.

**Why it is needed.** Time is short, the data is huge and it may be spread over many branches. A manager cannot compare all alternatives by hand.

**Three components.**

1. **Model** (खऱ्या परिस्थितीची सोपी नक्कल), such as a set of equations.
2. **Database** of facts.
3. **User interface**, the screen through which the manager works.

**Three kinds of variables.**

| Variable | Meaning | Example: a bank fixing its deposit rate |
|---|---|---|
| Uncontrollable | Outside the manager's control | RBI policy rate |
| Decision | The manager can change it | The bank's own deposit rate |
| Result | Follows from the decision | Profit |

*Table: Variables in a decision model (draw this in the exam)*

**How it is built.** The analyst talks to the manager, defines the problem and builds a model. The requirements are written down. Then a **prototype** (तपासण्यासाठी आधी केलेली छोटी नमुना प्रणाली) is shown to the manager and improved with his feedback.

**Use.** The manager changes a decision variable and watches the result. This is **what-if analysis** (एक आकडा बदलून निकाल कसा बदलतो ते पाहणे). It also helps in risk analysis, trend analysis and exception reports.

**Takeaway:** it joins human judgment with computer information.

*📘 Source: Block 1, Unit 1 "Information Technology: An Overview" — §1.7*

### (b) Business Process Re-engineering (जुनी कामपद्धत मोडून नव्याने आखणे)

**Meaning.** A **business process** (एखादे काम पूर्ण करणाऱ्या जोडलेल्या पायऱ्या) is a set of linked tasks that gives a result, such as paying an insurance claim. **Business Process Re-engineering, BPR**, means studying such a process and redesigning it from the root. It is a radical change, not a small repair.

**Main points.**

1. **Aim.** To cut cost and improve speed, service and quality.
2. **Method.** Steps are joined, repeated paper work is removed, and some tasks are done at the same time.
3. **Role of IT.** Shared data lets many people work on one case together. BPR is often done with ERP.
4. **Risk.** Deep change is difficult. The book quotes experts who say that about 70% of such efforts fail.

| Point | Automation | Re-engineering |
|---|---|---|
| Change | Same steps, faster | New design of steps |
| Risk | Low | High |
| Possible gain | Small | Large |

*Table: Automation and re-engineering compared (draw this in the exam)*

**Example** *(hypothetical)*. In a bank, a loan file goes to five tables one after another and takes 15 days. The bank puts the file online. All five officers see it together, and the loan is decided in 4 days. If the bank had only typed the same file on a computer, that would be automation.

**Takeaway:** first improve the process, then computerise it.

*📘 Source: Block 2, Unit 8 "Integrated Applications" — §8.3; Block 3, Unit 9 "Building Information Systems" — §9.4*

### (c) Features of Java (जावा भाषेची वैशिष्ट्ये)

**Meaning.** Java is a high-level, general-purpose, object-oriented language. Sun Microsystems developed it from 1991 and released it in 1995. Oracle bought Sun in 2010.

**Features.**

1. **Simple and familiar.** It is based on C and C++, but drops their difficult parts.
2. **Compiled and interpreted.** The compiler turns the program into **bytecode** (कोणत्याही यंत्रावर चालणारे मधले रूप). The **Java Virtual Machine, JVM** (बाइटकोड चालवणारा संगणकातील आभासी संगणक) then runs it.
3. **Platform-independent.** The same bytecode runs on Windows, Linux or Mac. The slogan is "Write Once, Run Anywhere".
4. **Object-oriented.** Data and the code that uses it are kept together inside a class.
5. **Secure and robust.** Bytecode is checked before it runs. Errors are handled, and unused memory is freed automatically.
6. **Distributed.** A program can use objects on another computer as easily as local ones.
7. **Multithreaded** (एकाच प्रोग्राममध्ये अनेक कामे एकाच वेळी). It can play music while the user scrolls the page.
8. **High performance and extensible.** A **Just-In-Time compiler** translates only the parts being used. New classes can be linked while it runs.

```mermaid
flowchart LR
    A["Source code .java"] --> B["javac compiler"]
    B --> C["Bytecode .class"]
    C --> D["JVM of any computer"]
    D --> E["Output"]
```

*Figure: Why Java runs anywhere (draw this in the exam)*

**Example** *(hypothetical)*. A bank writes its loan program once in Java. Head office runs it on Linux and the branches run it on Windows, without any change.

**Takeaway:** bytecode plus JVM makes Java independent of the machine.

*📘 Source: Block 3, Unit 11 "Computer Programming and Languages" — §11.6*

### (d) Goals of Artificial Intelligence (AI कडून काय साधायचे आहे)

**Meaning.** **Artificial Intelligence, AI** (यंत्राला माणसासारखा विचार करायला शिकवणे) makes machines do work that needs intelligence when people do it.

**Five goals in the IGNOU book.**

```mermaid
flowchart TD
    A["Goals of AI"] --> B["Emulate humans"]
    A --> C["Solve hard problems"]
    A --> D["Build expert systems"]
    A --> E["Improve interaction"]
    A --> F["Learn and advise"]
```

*Figure: Five goals of AI (draw this in the exam)*

1. **Emulate humans** (माणसासारखे वागणे). The machine should solve unusual problems like a person, and if possible do it better.
2. **Solve problems that need intelligence.** A chess program is an example.
3. **Build expert systems** (तज्ज्ञासारखा सल्ला देणाऱ्या प्रणाली) for real-life problems.
4. **Improve interaction.** People should be able to use voice, images and virtual reality, not only a keyboard.
5. **Create systems that learn and advise.** Such a system learns new things by itself, explains its reasons and advises the user.

**Example.** We ask a phone aloud, "Will it rain tomorrow?" and it answers in voice. This shows the fourth goal.

**Takeaway:** AI should think, learn, explain and help.

*📘 Source: Block 4, Unit 14 "Artificial Intelligence Application in Decision Making" — §14.3.2*

### (e) Secondary Memory (माहिती कायम ठेवणारी मोठी साठवण)

**Meaning.** Main memory is small and loses data when power goes. **Secondary memory** keeps large amounts of data permanently. It is **non-volatile** (वीज गेली तरी माहिती टिकवणारी), cheaper and bigger, but slower than main memory.

**Two ways of access.**

- **Sequential access** (आधीचे सगळे ओलांडूनच हवे ते मिळणे). To reach record 20, records 1 to 19 must be passed. *Example:* magnetic tape.
- **Direct access** (हव्या त्या जागी सरळ पोहोचणे). Any record can be reached at once. *Example:* magnetic disk.

| Type | How it stores | Use |
|---|---|---|
| Magnetic tape | On a coated plastic film | Backup and old records |
| Magnetic disk | On circular tracks divided into sectors | Daily storage in computers |
| Optical disk (CD, DVD) | A laser makes tiny pits | Films, software, records |
| Solid state drive (addition, not in the IGNOU book) | On memory chips with no moving parts | Fast storage in new laptops |

*Table: Types of secondary memory (draw this in the exam)*

**RAID** (अनेक डिस्क एकत्र जोडून एक मोठी, सुरक्षित डिस्क करणे) joins many disks into one. If data is copied on two disks, work continues even when one disk fails.

**Example** *(hypothetical)*. A school keeps this year's marks on a hard disk and the last 20 years' records on tape.

**Takeaway:** main memory is for the work of the moment; secondary memory is for keeping.

*📘 Source: Block 1, Unit 2 "Computer Systems and Smart Devices" — §2.5*

### Conclusion

The five topics show different sides of computer use. Secondary memory keeps the data, and Java programs use it. BPR improves the process. Decision systems and AI help people to choose better. In every case, the final responsibility stays with people.

> **मराठीत समजून घ्या:** एका सहकारी दूध संघाने ठरवले की कागदी नोंदी बंद करून कामाची पद्धतच नव्याने आखायची; हे BPR. दहा वर्षांच्या नोंदी डिस्कवर जपून ठेवल्या; ही secondary memory. एकच प्रोग्राम सगळ्या केंद्रांवर चालतो; हे Java. "भाव एक रुपयाने वाढवला तर?" हा हिशेब संगणक दाखवतो; ही निर्णयाला मदत. आणि दुधातील भेसळ ओळखायला स्वतः शिकणारे यंत्र म्हणजे AI. पण अंतिम निर्णय संचालकच घेतात.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - फक्त तीन टिपा लिहा; प्रत्येकीला ११ मिनिटे द्या.
> - AI ची पाच उद्दिष्टे विचारली आहेत; AI चे उपयोग किंवा इतिहास लिहून जागा भरू नका.
> - RAM ही secondary memory नाही; tape, disk आणि optical disk हे प्रकार लिहा.
