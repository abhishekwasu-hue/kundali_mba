# MMPC-008: Information Systems for Managers — Solved Paper, December 2023

*3 hours · 100 marks · attempt any five of seven questions · 20 marks each · weightage 70%*

## Paper at a glance (या पेपरमध्ये काय विचारले)

| Q | Topic | Unit | Type | Asked in how many papers |
|---|---|---|---|---|
| Q1 | Main memory: meaning and types | 2 | Theory | 1 of 9 |
| Q2 | Value of information: ways to assess it | 6 | Theory | 4 of 9 |
| Q3 | SDLC: seven phases | 10 | Theory | 6 of 9 |
| Q4 | Data models and their classification | 12 | Theory | 3 of 9 |
| Q5 | Two-way relationship of organisation and IS | 5 | Theory | 3 of 9 |
| Q6 | Metadata and its types | 13 | Theory | 2 of 9 |
| Q7 (a) | Metropolitan Area Network | 4 | Short notes | 2 of 9 |
| Q7 (b) | MIS as decision assisting tool | 5 | Short notes | 2 of 9 |
| Q7 (c) | Features of VB.NET | 11 | Short notes | 2 of 9 |
| Q7 (d) | Neural networks | 14 | Short notes | 2 of 9 |
| Q7 (e) | Teleconferencing | 9 | Short notes | 1 of 9 |

*Counted from all 9 papers, June 2022 to June 2026. A topic is counted once per paper. Q2 counts all questions on the value of information and IT investment. Q3 counts every question on the system life cycle.*

> **परीक्षेत लिहिताना:** आधी १० मिनिटे पेपर वाचा आणि सातपैकी पाच प्रश्न निवडा. प्रत्येक उत्तराला ३३ मिनिटे द्या आणि शेवटची ५ मिनिटे उत्तरे तपासायला ठेवा: १० + ५ × ३३ + ५ = १८० मिनिटे. Q2, Q3, Q4 आणि Q5 हे विषय इतर पेपरमध्येही आले आहेत, म्हणून ते आधी पाहा. Q2 मधील छोटी गणिते (₹३०,००० आणि १०%) लक्षात ठेवा. Q7 मधील तीन टिपा नीट येत असतील तरच तो निवडा.

## Q1. “Main memory holds the programs and data required by the CPU for carrying out its operations.” Explain, in view of the statement, the meaning and types of main memory. (चालू कामाची माहिती ठेवणारी स्मृती आणि तिचे प्रकार) [20 marks]

> **In short:** Main memory holds the programs and data the CPU is using now. RAM can be read and written but loses data without power; ROM keeps its contents.

### Introduction

A computer works like an office. The worker is the **CPU** (सूचना पाळून काम करणारा संगणकाचा मेंदू). The worker needs a table on which the present papers are kept. Main memory is this table. The hard disk is the cupboard where all papers are stored.

### Meaning of main memory (सध्या चालू असलेल्या कामाची स्मृती)

**Main memory** is the part of the computer that holds the programs and data needed by the CPU at this moment. It is made of a **semiconductor chip** (लाखो छोटे विद्युत-घटक असलेली पातळ पट्टी).

The statement can be explained in three steps:

```mermaid
flowchart LR
    A["Hard disk: stored program"] --> B["Main memory: program in use"]
    B --> C["CPU: carries out instructions"]
    C --> D["Main memory: result"]
    D --> E["Screen or disk"]
```

*Figure: Main memory works between the disk and the CPU (draw this in the exam)*

1. The program and data are copied from the disk to main memory.
2. The CPU takes each instruction from main memory and carries it out.
3. The result comes back to main memory. Then it is shown on the screen or saved.

The CPU is very fast. If it had to wait for the slow disk each time, the whole computer would be slow. That is why main memory is needed.

### How data is stored (० आणि १ मध्ये माहिती)

Main memory stores everything in **binary form** (फक्त ० आणि १ वापरणारी पद्धत). One 0 or 1 is a bit, and 8 bits make a byte. One byte can store one character.

| Unit | Size |
|---|---|
| Kilobyte (KB) | 1,024 bytes |
| Megabyte (MB) | 1,024 KB, about one million bytes |
| Gigabyte (GB) | 1,024 MB, about one billion bytes |

*Table: Units of memory*

### Types of main memory (RAM, ROM आणि त्यांचे उपप्रकार)

```mermaid
flowchart TD
    A["Main memory"] --> B["RAM: read and write"]
    A --> C["ROM: read only"]
    B --> D["DRAM"]
    B --> E["SRAM"]
    B --> F["SDRAM, DDR"]
    C --> G["PROM"]
    C --> H["EPROM"]
```

*Figure: Types of main memory (draw this in the exam)*

**1. RAM, random access memory** (कुठलीही जागा थेट वाचता-लिहिता येणारी स्मृती). The CPU can read from it and write to it. Any place in it can be reached directly in the same time. It is **volatile** (वीज गेली की रिकामी होणारी): its contents are lost when power goes. It has three types:

- **DRAM (dynamic RAM).** Each bit is kept as a small electric charge. The charge leaks, so it must be refreshed every few milliseconds. It has been the most common RAM.
- **SRAM (static RAM).** It needs no refreshing. It is faster but costlier, so it is used for **cache** (पुन्हा लागणारी माहिती हाताशी ठेवणारी छोटी, वेगवान स्मृती).
- **SDRAM (synchronous DRAM).** It works in step with the computer's clock. Its DDR form came in 1998. It has improved up to DDR5 (2020).

**2. ROM, read only memory** (फक्त वाचता येणारी, सहसा न बदलणारी स्मृती). Its contents cannot normally be changed. It is **non-volatile** (वीज गेली तरी माहिती टिकवणारी). It stores the **boot program** (संगणक सुरू होताना सर्वात आधी चालणारा प्रोग्राम). Programs kept permanently in ROM are called firmware. It has two types:

- **PROM (programmable ROM).** It can be written only once.
- **EPROM (erasable PROM).** It can be erased and written again many times.

### RAM and ROM compared (दोघांतील फरक)

| Point | RAM | ROM |
|---|---|---|
| Work | Read and write | Only read |
| Power off | Contents are lost | Contents remain |
| Holds | Programs and data now in use | Start-up program |
| Change | Changes every moment | Normally never changes |
| Types | DRAM, SRAM, SDRAM | PROM, EPROM |

*Table: RAM and ROM compared (draw this in the exam)*

Two other memories are often confused with main memory. Cache is a small, very fast memory near the CPU; it helps RAM. **Secondary memory** (कायमची, मोठी व स्वस्त साठवण), such as a hard disk, keeps data permanently.

### Example

**Example** *(hypothetical)*. Anita switches on her computer to prepare a bill.

1. ROM gives the start-up instructions, and the operating system is loaded.
2. She opens the billing program. It is copied from the disk to RAM.
3. She types ten items. They are in RAM only.
4. The power fails before she clicks "Save". The ten items are lost, because RAM is volatile. The program is still safe on the disk, and ROM is also unchanged.

### Conclusion

Main memory is the working space of the CPU. RAM keeps the present work, and ROM keeps the start-up program. If RAM is too small, the computer becomes slow with many programs. So a manager should check the RAM size before buying a computer.

> **मराठीत समजून घ्या:** स्वयंपाक करताना कपाटातील सगळे डबे ओट्यावर ठेवत नाहीत. आज लागणारे पीठ, मीठ आणि भाजी एवढेच ओट्यावर घेतात. ओटा म्हणजे RAM आणि कपाट म्हणजे hard disk. काम झाले की ओटा रिकामा होतो. ओटा मोठा असेल तर एकाच वेळी जास्त पदार्थ करता येतात. गॅस कसा पेटवायचा ही भिंतीवर कायम लावलेली सूचना म्हणजे ROM; ती रोज बदलत नाही आणि पुसलीही जात नाही.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - Main memory चे मुख्य प्रकार दोनच: RAM आणि ROM. Hard disk हा main memory चा प्रकार नाही; ती secondary memory आहे.
> - प्रकारांची आकृती आणि RAM–ROM तक्ता काढा.
> - Volatile आणि non-volatile हे शब्द उदाहरणासह लिहा: वीज गेली तर काय होते.

*📘 Source: Block 1, Unit 2 "Computer Systems and Smart Devices" — §2.5*

## Q2. What are the various ways of assessing the value of information? Explain any four methods in brief. (माहितीवर केलेला खर्च वसूल होतो का हे मोजण्याच्या पद्धती) [20 marks]

> **In short:** The value of information is its benefit minus its cost. It is measured by cost-benefit analysis, ROI, earnings growth, market share and customer satisfaction.

### Introduction

Information is not free. A firm spends on computers, software and people to get it. So a manager must ask: is the benefit more than the cost? The answer is the value of information.

### Meaning of the value of information (माहितीमुळे निर्णय सुधारून झालेला फायदा)

The **value of information** is measured by the benefit it gives to the organisation.

**Value of information = Benefit from information − Cost of getting it**

The book gives this example. Information helps a firm to raise sales by 5%, worth ₹50,000. The information cost ₹20,000. So its value is 50,000 − 20,000 = **₹30,000**.

Benefits are of two kinds:

- **Tangible benefits** (रुपयांत मोजता येणारे फायदे), such as higher sales or lower stock cost.
- **Intangible benefits** (जाणवणारे, पण रुपयांत न मोजता येणारे फायदे), such as happy customers and employees who feel respected.

### Ways of assessing the value (पाच पद्धती)

```mermaid
flowchart TD
    A["Value of information"] --> B["Cost-benefit analysis"]
    A --> C["Return on investment"]
    A --> D["Earnings growth"]
    A --> E["Market share"]
    A --> F["Customer satisfaction"]
```

*Figure: Five ways of assessing the value of information (draw this in the exam)*

The question asks for any four. The first four are explained here, and the fifth is given in one line.

### Method 1: Cost-benefit analysis (सर्व खर्च आणि सर्व फायदे यांची तुलना)

All costs are listed on one side and all benefits on the other. The costs are:

- **Direct costs:** hardware, software, installation, electricity and paper, training, maintenance.
- **Indirect human costs:** time and effort of managers and staff. These are often larger than direct costs and hard to see.
- **Indirect organisational costs:** loss of work during the change, and hidden opposition of staff.

When every cost is counted in this way, the total is called **Total Cost of Ownership, TCO** (खरेदीपासून देखभालीपर्यंतचा सगळा खर्च).

**Example** *(hypothetical)*. A Pune distributor studies a billing system for five years.

| Item | ₹ |
|---|---|
| Hardware, software, installation | 12,00,000 |
| Training, maintenance, electricity and paper | 6,00,000 |
| Indirect cost: time of managers and staff | 4,00,000 |
| **Total cost of ownership** | **22,00,000** |
| Benefit: lower stock cost | 15,00,000 |
| Benefit: saving in clerks' salary | 12,00,000 |
| **Total benefit** | **27,00,000** |
| **Net benefit = 27,00,000 − 22,00,000** | **5,00,000** |

*Table: Cost-benefit analysis of a billing system (draw this in the exam)*

The benefit is more than the cost, so the system is worth buying.

### Method 2: Return on Investment, ROI (लावलेल्या पैशावर किती टक्के फायदा)

This method shows the extra benefit as a percentage of the money invested.

| Step | Working (book's example) |
|---|---|
| Formula | ROI = Additional benefit ÷ Investment × 100 |
| Substitution | ₹50,00,000 ÷ ₹5,00,00,000 × 100 |
| Answer | **10%** |

*Table: ROI for an investment of ₹5 crore and an extra benefit of ₹50 lakh*

ROI can be estimated before buying the system. It can be checked again after installation, to see whether the promise came true.

### Method 3: Earnings growth (विक्री किंवा नफा वाढण्याचा वेग)

Here we compare the growth rate before and after the system. In the book's example, sales growth was 7% in 2015. After the information system it became 15%. The gain is 15 − 7 = **8 percentage points**.

*Caution:* this is correct only if nothing else changed. A new product or a good season can also raise sales.

### Method 4: Market share (एकूण बाजारातील आपला वाटा)

**Market share** is the firm's part of the total sales in the market. Good information helps in better pricing, delivery and service. So customers move from competitors to the firm. The rise in market share after the system can be credited to it. The same caution applies: other reasons must be checked.

### The fifth method: customer awareness and satisfaction

Online systems let customers check stock and track orders. Surveys before and after the system show whether customers are happier. This is the most valued intangible benefit.

### Which method is better?

| Method | Good point | Weak point |
|---|---|---|
| Cost-benefit | Most complete | Hidden costs are hard to find |
| ROI | One simple figure | Ignores intangible benefits |
| Earnings growth | Easy to calculate | Other causes also affect it |
| Market share | Shows competitive strength | Other causes also affect it |

*Table: Methods compared (simple judgement — addition, not in the IGNOU book)*

### Conclusion

No single method tells the whole story. A manager should use money measures such as TCO and ROI, and also see customer satisfaction. The value should be checked before the system is bought and again after it is used.

> **मराठीत समजून घ्या:** भाजीवाला मोबाईलवर बाजारभाव पाहण्यासाठी महिन्याला तीनशे रुपये देतो. त्या माहितीमुळे तो माल योग्य बाजारात नेतो आणि दोन हजार रुपये जास्त मिळवतो. म्हणजे त्या माहितीचे मूल्य सतराशे रुपये. हाच साधा हिशेब मोठ्या कंपनीत करायचा असतो. फक्त तेथे प्रशिक्षण, देखभाल आणि लोकांचा वेळ हा लपलेला खर्चही मोजावा लागतो, आणि समाधानी ग्राहकासारखा न मोजता येणारा फायदाही लक्षात घ्यावा लागतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - आधी पाचही पद्धतींची नावे लिहा, मग चार पद्धती समजावा.
> - तीन आकडेवारीची उदाहरणे लिहा: मूल्य ₹३०,०००, ROI १०% आणि वाढ ७% वरून १५%.
> - ROI मध्ये investment खाली येते, वर नाही. ७% वरून १५% ही वाढ "८ percentage points" आहे, "८%" नाही.

*📘 Source: Block 2, Unit 6 "Information Systems Economics and Security" — §6.4*

## Q3. “System development life cycle mainly consists of seven phases.” Name them. Explain any two phases in brief. (प्रणाली उभारण्याचे सात टप्पे आणि त्यांपैकी दोन सविस्तर) [20 marks]

> **In short:** The seven phases run from identifying the project to operation and maintenance. Analysis decides what the system must do; implementation puts the working system into use.

### Introduction

A new information system is a big and costly project. If the work starts without a plan, time and money are wasted. The **systems development life cycle, SDLC** (प्रणाली टप्प्याटप्प्याने उभारण्याची पद्धत) divides the work into clear phases. The output of one phase becomes the input of the next.

### Names of the seven phases (सात टप्प्यांची नावे)

```mermaid
flowchart LR
    A["1. Identification and selection"] --> B["2. Initiation and planning"]
    B --> C["3. Analysis"]
    C --> D["4. Logical design"]
    D --> E["5. Physical design"]
    E --> F["6. Implementation"]
    F --> G["7. Operation and maintenance"]
```

*Figure: Seven phases of the SDLC (draw this in the exam)*

This picture is also called the **waterfall model** (पाणी वरून खाली पडते तसे टप्पे पुढे जातात). When a system becomes too old, the cycle starts again.

| Phase | Question it answers | Main output |
|---|---|---|
| 1. Project identification and selection | Why do we need a new system? | List of approved projects |
| 2. Project initiation and planning | What is the scope? Is the benefit more than the cost? | **Baseline project plan** (प्रगती ज्याच्याशी ताडून पाहायची तो आराखडा) |
| 3. Analysis | What must the system do? Is it possible? | Requirement document, SRS |
| 4. Logical design | What inputs, outputs and processes will it have? | Diagrams and layouts |
| 5. Physical design | How will it be built? | Specification for programmers |
| 6. Implementation | Does it work in real conditions? | Tested system, trained users |
| 7. Operation and maintenance | Is it still useful? | Running and updated system |

*Table: Seven phases at a glance (draw this in the exam)*

Two phases, Analysis and Implementation, are explained below. Users are highly involved in both.

### Phase 3: Analysis (वापरणाऱ्याला काय हवे ते शोधणे)

**Aim.** To study the present system and decide what the new one must do.

**Step 1: Find the requirements.** Analysts collect facts in four ways: they read present documents, watch the work, send questionnaires and take interviews.

**Step 2: Arrange the requirements.** Related needs are grouped, and repeated ones are removed.

**Step 3: Compare alternatives.** Different solutions are compared on cost and effort. The best is chosen.

**Step 4: Check feasibility.** A **feasibility study** (प्रकल्प शक्य व परवडणारा आहे का याची तपासणी) looks at three areas:

- *Technical:* do the technology and skill exist?
- *Economic:* are the benefits more than the costs?
- *Organisational:* will people accept the change, and can it be done in time?

**Output.** All needs are written in the **System Requirement Specification, SRS** (प्रणालीकडून हव्या असलेल्या गोष्टींचा लेखी दस्तऐवज). Users and developers use it in all later phases. A mistake here spreads to every later phase.

### Phase 6: Implementation (प्रणाली बनवून वापरात आणणे)

**Aim.** To turn the design into a working system and put it into use.

1. **Coding.** Programmers write the programs.
2. **Testing** (चुका शोधण्यासाठी प्रणाली चालवून पाहणे). It has three levels:
    - *unit testing:* each program separately;
    - *system testing:* all programs together;
    - *acceptance testing:* users check the system and accept it.
3. **Training and documentation.** Users are trained, and manuals are prepared.
4. **Conversion** (जुन्या प्रणालीकडून नव्या प्रणालीकडे जाणे). It can be done in four ways, shown in the table below.
5. **Post-implementation audit.** The firm checks whether the expected benefits came and what can be learnt.

| Way | Meaning | Good / weak point |
|---|---|---|
| Parallel | Old and new run together | Safest, but costly |
| Direct cutover | Old stops, new starts on one day | Looks cheap, but very risky |
| Pilot | First in one department | Small problems, but slow |
| Phased | One part at a time | Gradual, but takes long |

*Table: Four ways of conversion*

### Example

**Example** *(hypothetical)*. A college in Nagpur wants an online admission system.

- *Analysis:* the analyst watches the queue, talks to clerks and finds that marks are checked by hand three times. The SRS says that the new system must check marks automatically.
- *Implementation:* the program is written and tested with last year's 500 forms. Clerks are trained for three days. The system starts first for B.Com. only (pilot), and next year for all courses.

### Conclusion

The seven phases bring order, control and clear records to system building. Analysis makes sure that the right system is chosen. Implementation makes sure that it works and is used. The method is slow, but it is still the standard for large projects.

> **मराठीत समजून घ्या:** घर बांधण्याचा क्रम आठवा. घर का हवे, किती खर्च करायचा, किती खोल्या हव्यात, नकाशा, साहित्याची यादी, बांधकाम आणि शेवटी दरवर्षीची डागडुजी. माहिती प्रणालीचे सात टप्पे याच क्रमाने येतात. घरच्यांना न विचारता नकाशा काढला तर स्वयंपाकघर चुकीच्या जागी येते; म्हणून analysis महत्त्वाचे. घर तयार झाल्यावर नळ, वीज तपासून मगच राहायला जातात; ते implementation.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - सात टप्प्यांची नावे क्रमाने लिहा आणि साखळी काढा; नावे चुकली तर पुढचे उत्तर कमकुवत होते.
> - दोनच टप्पे सविस्तर लिहा; बाकी पाच फक्त तक्त्यात एका ओळीत द्या.
> - Analysis मध्ये तीन feasibility आणि Implementation मध्ये चार conversion पद्धती विसरू नका.

*📘 Source: Block 3, Unit 10 "System Analysis and Design" — §10.4–10.5 (10.5.1–10.5.7)*

## Q4. What are data models? How would you classify the data models? Explain them briefly. (माहितीच्या मांडणीचे आराखडे आणि त्यांचे प्रकार) [20 marks]

> **In short:** A data model is a plan of data and its links. Models are record-based (hierarchical, network, relational), object-oriented or dimensional.

### Introduction

A map shows roads and how they join. A data model shows data and how it is joined. It is prepared before the database is made, so mistakes are found early and corrected at low cost.

### Meaning of data model (माहिती साठवण्याआधी काढलेला तिचा आराखडा)

A **data model** (कोणती माहिती व तिची नाती दाखवणारा आराखडा) is a picture of the data that an information system will hold. It also shows how the data items are related. The work of making this picture is called **data modelling**.

The model is built from business needs. Managers and users first tell the rules of their work. The designer turns these rules into data structures, and then into a database.

A data model is useful because it:

- reduces errors in the software and the database;
- gives everyone the same design to follow;
- helps developers and business users understand each other;
- makes the database faster to design and to use.

### Classification of data models (नोंदी एकमेकींना जोडण्याच्या पद्धती)

The IGNOU book groups data models into three families: record-based, object-oriented and dimensional.

```mermaid
flowchart TD
    A["Data models"] --> R["Record-based"]
    A --> O["Object-oriented"]
    A --> D["Dimensional"]
    R --> H["Hierarchical"]
    R --> N["Network"]
    R --> L["Relational"]
```

*Figure: Classification of data models (draw this in the exam)*

**A. Record-based models** (ठरावीक आकाराच्या नोंदींत माहिती ठेवणे). There are three types.

1. **Hierarchical model** (झाडासारखी रचना: एका वरच्याखाली अनेक). Data is arranged like a family tree. One parent can have many children, but a child has only one parent. IBM's IMS, used in banking in the 1970s, is an example. *Limit:* data that belongs to two parents is hard to show.
2. **Network model** (एका नोंदीला अनेक वरच्या नोंदी चालतात). A record can have more than one parent, so the links look like a web. IDMS is an example. *Limit:* it is powerful but complex.
3. **Relational model** (माहिती तक्त्यांत, समान रकान्याने जोडलेली). Data is kept in simple tables of rows and columns. A common column, called a **key** (नोंद ओळखणारा रकाना), links the tables. Oracle, SQL Server and MySQL use it. It is the most common model today.

**B. Object-oriented model** (माहिती व तिच्यावरचे काम एकत्र साठवणे). An object represents a real thing. It keeps the data and the work done on that data together. Similar objects are grouped into classes. It became popular in the mid-1990s and is used mostly for multimedia databases.

**C. Dimensional model** (काळ, ठिकाण, वस्तू अशा बाजूंनी आकडे मांडणे). It is made for fast analysis in a data warehouse. A central table of figures is joined to tables such as time, place and product. It allows some repetition of data so that reports run faster.

### All five models compared (पाचही प्रकार एका नजरेत)

| Model | Arrangement | Good point | Weak point | Example or use |
|---|---|---|---|---|
| Hierarchical | Tree | Simple, clear order | Only one parent | IMS, banking |
| Network | Web | Many parents possible | Complex | IDMS, telecom |
| Relational | Tables | Simple, most used | Repetition must be removed | MySQL, Oracle |
| Object-oriented | Objects and classes | Handles pictures, sound | Harder to design | Multimedia |
| Dimensional | Figures with time, place, product | Fast reports | Some data is repeated | Data warehouse |

*Table: Five data models compared (draw this in the exam)*

### Three levels of a data model (कल्पनेपासून प्रत्यक्ष साठवणुकीपर्यंत)

Data modelling moves through three levels, from a simple idea to the real database.

| Level | What it shows | Shop example |
|---|---|---|
| Conceptual (फक्त मुख्य गोष्टी व नाती) | Main things and their links | Product, Store, Time, Sales |
| Logical (सर्व तपशील, पण साठवणूक नाही) | Details of each thing and the keys | Product: Product ID, Description, Category, Unit Price |
| Physical (संगणकात प्रत्यक्ष कसे साठवायचे) | Exact tables, columns and data types | PRODUCT_ID INTEGER(10), UNIT_PRICE FLOAT |

*Table: Three levels of a data model*

In the relational model, the designer uses two tools. The **ER model** (वस्तू व त्यांचे नाते दाखवणारी आकृती) shows things, their details and their links. **Normalisation** (तीच माहिती पुन्हा साठवली जाणार नाही अशी रचना) then removes repeated data.

### Example

**Example** *(hypothetical)*. A college keeps data of students and courses.

- *Hierarchical:* Course is the parent and students are its children. A student who joins two courses must be written twice.
- *Network:* the student can have two parents, so he is written once.
- *Relational:* there are three tables: Student, Course and Enrolment. The roll number and course code link them.

A clerk can now easily find all courses of roll number 25. This is why the relational model suits most offices.

### Conclusion

Data models changed with the needs of users, from trees and webs to simple tables. For daily work, the relational model is the usual choice. For analysis, the dimensional model is better. A good model at the start saves much correction later.

> **मराठीत समजून घ्या:** घरातील कागद ठेवण्याच्या वेगवेगळ्या पद्धती असतात. प्रत्येक माणसाची एक फाईल केली तर ती hierarchical मांडणी; पण घराच्या संयुक्त कर्जाचा कागद दोघांपैकी कोणाच्या फाईलमध्ये ठेवायचा? Network मांडणीत तो कागद दोन्ही फाईलशी जोडता येतो. Relational मांडणीत माणसे, कर्जे आणि हप्ते यांचे तीन तक्ते करतात आणि क्रमांकाने जोडतात. म्हणून हवी ती माहिती पटकन सापडते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - वर्गीकरणाची आकृती आधी काढा: तीन गट, आणि record-based चे तीन उपप्रकार.
> - "Explain briefly" म्हटले आहे, म्हणून प्रत्येक model ला ३–४ ओळी आणि शेवटी तुलनेचा तक्ता पुरेसा आहे.
> - Conceptual, logical, physical या पातळ्या आहेत; त्यांना record-based प्रकारांत मिसळू नका.

*📘 Source: Block 4, Unit 12 "Database Resource Management" — §12.6*

## Q5. Explain the following statement, “There is a two-way relationship between organization and information systems.” (संस्था प्रणालीला घडवते आणि प्रणाली संस्थेला बदलते) [20 marks]

> **In short:** The organisation decides what kind of system is built. Then the system changes the organisation's work, structure and skills. So both must be planned together.

### Introduction

An **information system** (माहिती गोळा करून निर्णयासाठी देणारी व्यवस्था) is not like a fan or a table, which any office can buy and use in the same way. It is built around the work of one organisation. After it starts, the work itself changes. The effect moves in both directions, and so the relationship is called two-way.

```mermaid
flowchart LR
    A["Organisation: goals, structure, culture"] --> B["Design of information system"]
    B --> C["System in daily use"]
    C --> D["Changed work, structure, skills"]
    D --> A
```

*Figure: The two-way relationship is a continuous cycle (draw this in the exam)*

### Organisation as a socio-technical system (माणसे आणि तंत्र दोन्ही मिळून चालणारी संस्था)

H. J. Leavitt said that an organisation is a **socio-technical system**. It has people, tasks, technology, structure and culture, all joined around its goals. If one part changes, the others must adjust. An information system is part of technology, so it affects the other parts and is affected by them.

```mermaid
flowchart TD
    G["Goals of the organisation"] --> P["People"]
    G --> T["Tasks"]
    G --> E["Technology and IS"]
    G --> S["Structure"]
    G --> C["Culture"]
```

*Figure: Leavitt's model: five parts joined around the goals (draw this in the exam)*

### Direction 1: the organisation shapes the information system (संस्था जशी, तशी तिची प्रणाली)

1. **Structure.** The designer finds out who takes the main decisions. Reports are then sent to those people.
2. **Centralisation** (सगळे मोठे निर्णय वरच्या पातळीवर घेणे). In a tall, centralised firm, the MIS sends control information to top management.
3. **Functional design.** If the firm works through marketing, finance and production departments, the MIS also has these parts.
4. **Standard procedures.** Rules and policies of the firm are written into the MIS.
5. **Culture and environment.** If the firm rewards efficiency, the MIS reports efficiency. When the market changes, the goals change, and the MIS must change too.

### Direction 2: the information system changes the organisation (प्रणाली आली की काम बदलते)

1. **Processes become faster.** In the IGNOU book's loan example, a paper file moves from table to table and takes two weeks. With a good MIS, officers work on it at the same time, and it takes less than a week.
2. **Structure becomes flatter** (वरिष्ठ-कनिष्ठ पातळ्या कमी होणे). Data reaches the top directly, so fewer middle levels are needed.
3. **Decisions move down.** Branch staff see the same data as head office, so they can decide more. This is **decentralisation** (निर्णयाचा अधिकार खालच्या पातळीपर्यंत देणे).
4. **Jobs and skills change.** Some routine work ends, and people need training for new work.
5. **New services start.** Banks could offer mobile banking only after they had such systems.

*(Points 2 to 5 are not in the IGNOU book's section — addition.)*

| Point | Organisation → system | System → organisation |
|---|---|---|
| Structure | Decides who gets which report | Reduces levels |
| Work | Rules are built into the system | Steps are removed or done together |
| People | Their needs decide the design | They need new skills |
| Culture | Decides what is measured | Moves towards decisions based on data |

*Table: The two directions compared*

### How deep can the change be? (बदलाच्या चार पायऱ्या)

The IGNOU book gives four levels of change, following Laudon and Laudon. Both risk and return rise from level 1 to level 4.

| Level | Meaning | Bank example |
|---|---|---|
| 1. Automation (जुनेच काम यंत्राने जलद करणे) | Same work, but faster | Passbook is printed, not written |
| 2. Rationalisation (कामातील अडथळे काढणे) | Slow and extra steps are removed | One form instead of three |
| 3. Re-engineering (जुनी कामपद्धत नव्याने आखणे) | The process is designed again | Loan file goes online; officers work together |
| 4. Paradigm shift (व्यवसायाची कल्पनाच बदलणे) | The business itself is changed | A bank with only a mobile app |

*Table: Four levels of organisational change (bank examples are additions)*

### Example

**Example** *(hypothetical)*. A cloth company in Ichalkaranji has separate sales, stock and accounts departments.

1. *Organisation → system:* it first buys three separate programs, one for each department. The structure decided the system.
2. *System → organisation:* later it installs one joined system. Now one sales entry changes the stock and the accounts too. The clerks who carried papers between departments get new work, and the three departments start working as one team.
3. *Again organisation → system:* the new team asks for a new report. The cycle continues.

### What a manager should do

- Study the structure and culture before choosing the system.
- Involve users, so that they accept the change.
- Give training for new skills.
- Review the system when goals change.

### Conclusion

The statement is true. The organisation is the maker of the system, and it is also changed by the system. If a firm sees only one side, it may get a system that nobody uses or a change that nobody expected. A manager must keep the two in balance.

> **मराठीत समजून घ्या:** शेतकरी आपल्या शेताच्या आकाराप्रमाणे आणि पिकाप्रमाणे अवजार घेतो; म्हणजे शेत अवजार ठरवते. पण ट्रॅक्टर आला की शेतीची पद्धतच बदलते. बैल लागत नाहीत, नांगरणी एका दिवसात होते, आणि घरच्या मुलाला ट्रॅक्टर चालवायला शिकावे लागते. म्हणजे अवजार शेतीला बदलते. संस्था आणि माहिती प्रणाली यांच्यातही असाच दोन्ही बाजूंनी परिणाम होतो, आणि तो पुन्हा पुन्हा होत राहतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - दोन दिशांना दोन वेगळी शीर्षके द्या आणि प्रत्येकीत चार-पाच मुद्दे लिहा.
> - Leavitt चे पाच भाग (people, tasks, technology, structure, culture) आणि मध्यभागी goals दाखवा.
> - शेवटी स्वतःचे मत लिहा: विधान बरोबर आहे, आणि त्याचे एक उदाहरण द्या.

*📘 Source: Block 2, Unit 5 "MIS and Control Systems" — §5.4–5.5; Block 3, Unit 9 "Building Information Systems" — §9.4*

## Q6. “Metadata in a data warehouse is similar to the data dictionary in the context of a database.” Explain, in view of statement, the various types of metadata. (साठ्यातील माहितीची ओळख सांगणारी माहिती आणि तिचे तीन प्रकार) [20 marks]

> **In short:** Metadata is data about data. Its three types tell where warehouse data came from, how it was changed and how users can find it.

### Introduction

A large library is useless without a catalogue. A **data warehouse** (निर्णयासाठी जुनी माहिती एकत्र ठेवलेला मोठा साठा) also holds a huge amount of data from many places. Users need a guide to understand it. This guide is called metadata.

### Meaning of the statement (metadata आणि data dictionary सारखे कसे)

**Metadata** (माहितीची ओळख सांगणारी माहिती) means "data about data". It does not give the sales figure itself. It tells what the figure means, where it came from and when it was loaded.

A **data dictionary** (माहितीसाठ्यात काय व कुठे आहे याची सूची) does the same work in an ordinary database. It lists the tables, columns and their meaning. So the two are similar. Metadata does more, because a warehouse is bigger and older.

| Point | Data dictionary | Metadata in a warehouse |
|---|---|---|
| Used with | Daily working database | Data warehouse |
| Describes | Tables, columns, keys | Tables, and also source, changes and business meaning |
| Sources of data | Usually one system | Many different systems |
| Time | Present structure | Old structures are also kept |
| Main users | Database staff | Technical staff and business users |

*Table: Data dictionary and metadata compared*

### Types of metadata (आकडा कुठून आला, कसा बदलला, कसा शोधायचा)

```mermaid
flowchart TD
    A["Metadata"] --> B["Operational: source of data"]
    A --> C["Extraction and transformation: changes made"]
    A --> D["End-user: how to find data"]
```

*Figure: Three types of metadata (draw this in the exam)*

**1. Operational metadata** (माहिती मूळ कोणत्या प्रणालीतून आली). Warehouse data comes from many daily systems. Each system has its own field length, data type and codes. While loading, records are split or joined. Operational metadata records all this. So any figure can be traced back to its first source.

*Example:* "Customer name in the warehouse = first name + last name from the billing system."

**2. Extraction and transformation metadata** (माहिती कशी काढली व कशी बदलली). It has two parts:

- **Extraction:** how often data is taken out, by which method and by which business rule.
- **Transformation:** what changes were made in the **staging area** (भरण्याआधी माहिती स्वच्छ करण्याची मधली जागा). For example, errors are removed and one common code is used.

*Example:* "Sales data is taken every night at 11. M and F are changed to Male and Female."

**3. End-user metadata** (वापरकर्त्याला माहिती शोधायला मदत करणारी). It is the map of the warehouse for ordinary users. They can search in their own business words. They need not know technical table names.

*Example:* the table is named "MF-STATS", but the user sees "Widgets produced by each factory".

| Type | Question it answers | Helps mostly |
|---|---|---|
| Operational | Where did this data come from? | Technical staff, auditors |
| Extraction and transformation | How was it taken and changed? | Technical staff |
| End-user | How do I find it and what does it mean? | Managers and analysts |

*Table: Three types of metadata at a glance (draw this in the exam)*

### Why metadata is important (सूची नसेल तर साठा निरुपयोगी)

1. It is the **glue** that joins all parts of the warehouse.
2. It tells developers about the contents and structure.
3. It opens the door for users, because the contents are explained in their own words.
4. It shows how much data there is, so users do not ask for unrealistic reports.

Inmon says that a new user wants to know: Which tables are there? Where did the data come from? How was it changed? How often is it loaded? Metadata answers all these questions.

### Example

**Example** *(hypothetical)*. A manager of a shop chain sees "Net sales, Nashik, March: ₹12 lakh". He asks whether returned goods are included. Metadata gives the answers:

- *Operational:* the figure came from the billing system of eight Nashik shops.
- *Extraction and transformation:* it is loaded every night, and returns are subtracted.
- *End-user:* "Net sales" means sales after returns and before tax.

Now the manager can trust and use the figure.

### Conclusion

The statement is correct, but metadata goes further than a data dictionary. It also gives the history of the data and its meaning for business users. Without metadata, a warehouse is only a large store in which nobody can find or trust anything.

> **मराठीत समजून घ्या:** औषधाच्या बाटलीवरील चिठ्ठी आठवा. औषध म्हणजे data आणि चिठ्ठी म्हणजे metadata. कोणत्या कंपनीत बनले, हे operational metadata. कोणते घटक कसे मिसळले, हे extraction and transformation metadata. कोणत्या आजारावर आणि किती घ्यायचे, हे साध्या भाषेत लिहिलेले असते; ते end-user metadata. चिठ्ठी फाटलेली असेल तर औषध चांगले असूनही कोणी वापरणार नाही. Metadata नसलेल्या साठ्याचेही तसेच होते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - सुरुवात "data about data" आणि data dictionary शी तुलना यांनी करा; विधान तेच आहे.
> - तीन प्रकारांची आकृती काढा आणि प्रत्येकासाठी एक वेगळे उदाहरण द्या.
> - Transformation म्हणजे माहिती स्वच्छ करून एकसारखी करणे; ती operational metadata मध्ये लिहू नका.

*📘 Source: Block 4, Unit 13 "Data Warehousing and Data Mining" — §13.6*

## Q7. Write short notes on any three of the following: (a) Metropolitan Area Network (MAN) (b) MIS as decision assisting tool (c) Features of Visual Basic (VB.NET) (d) Neutral Networks (e) Teleconferencing (पाचपैकी तीन छोट्या टिपा) [20 marks]

> **In short:** A MAN joins a city, MIS supports decisions, VB.NET builds applications easily, neural networks learn from examples and teleconferencing joins people in different places.

### (a) Metropolitan Area Network (MAN) (एका शहरातील नेटवर्क जोडणारे मोठे नेटवर्क)

**Meaning.** A **MAN** (एका शहरापुरते पसरलेले नेटवर्क) is bigger than the LAN of one building but smaller than a WAN. It usually covers 5 to 50 km, that is, a city or a large area.

**Main points.**

1. **Structure.** It is generally several LANs joined by a fast **backbone** (सर्व नेटवर्कना जोडणारी मुख्य वेगवान वाहिनी).
2. **Links used.** Ethernet, optical fibre, point-to-point Wi-Fi, wireless LAN or microwave.
3. **Owner.** One organisation with many buildings, several organisations in one area, or the city itself as a public network.
4. **Campus network.** If all the buildings stand on one continuous property, the MAN is called a campus network.

| Basis | LAN | MAN | WAN |
|---|---|---|---|
| Area | One building, few km | City, 5–50 km | Many cities, countries |
| Speed | Highest | High | Lower |
| Owner | One organisation | One or a few organisations, or the city | Many carriers working together |

*Table: MAN compared with LAN and WAN (draw this in the exam)*

**Example** *(hypothetical)*. A university in Pune has ten colleges in the city. Each college has its own LAN. Optical fibre joins all ten LANs, so every college can use the central library database.

**Takeaway:** a MAN joins the LANs of one city into one fast network.

*📘 Source: Block 1, Unit 4 "Networking Technologies" — §4.4*

### (b) MIS as decision assisting tool (MIS निर्णय घेणाऱ्याला कसा मदत करतो)

**Meaning.** A **Management Information System, MIS** (व्यवस्थापकांना निर्णयासाठी माहिती देणारी व्यवस्था) gives facts, alternatives and analysis. The manager takes the final decision. How much it helps depends on the type of problem.

| Type of problem | How the system helps | Example |
|---|---|---|
| **Structured** (पायऱ्या व नियम स्पष्ट असलेली समस्या) | Applies a rule and reports to the person | Reorder when stock falls to 100 units |
| **Unstructured** (ठरलेली उत्तर-पद्धत नसलेली समस्या) | A decision support system helps to compare alternatives | Should we open a new branch? |

*Table: Help for two types of problems (draw this in the exam)*

**Tools for difficult decisions.**

1. **Drill-down and roll-up:** see the details of a total, or the total of details.
2. **Statistical analysis:** separate a seasonal rise from a real rise in demand.
3. **What-if analysis** (एक आकडा बदलून निकाल कसा बदलतो ते पाहणे): change cost or price and see the best and worst results.
4. **Simulation** (खऱ्या परिस्थितीची संगणकावर नक्कल करून पाहणे): test many situations on the computer.
5. **Goal seeking** (हवा तो निकाल धरून काय लागेल ते काढणे): fix the target first and find what is needed to reach it.

**Example** *(hypothetical)*. A shop owner has only ₹2,00,000 for stock. Goal seeking shows the right order size within this limit. He then decides, using his own experience of the festival season.

**Takeaway:** the system assists; human judgment decides.

*📘 Source: Block 2, Unit 5 "MIS and Control Systems" — §5.6*

### (c) Features of Visual Basic (VB.NET) (VB.NET भाषेची वैशिष्ट्ये)

**Meaning.** **VB.NET** is a programming language of Microsoft, launched in 2002. It followed classic Visual Basic, whose last version was VB6. It is used to make Windows, web and mobile applications on the **.NET framework** (प्रोग्राम बनवण्यासाठी तयार साधने व नियम यांचा संच).

**Features in the IGNOU book.**

1. **Modern and general-purpose.** It is used worldwide for many kinds of applications.
2. **Object-oriented** (माहिती व तिच्यावरचे काम एकाच वस्तूत बांधणारी). Programs are built from objects.
3. **Easy to learn.** It is based on BASIC and VB6, and its words are close to English.
4. **Structured language.** The programmer can make his own data type, called Structure.
5. **Efficient programs.** They use processing time and memory well.
6. **Cross-platform** (वेगवेगळ्या प्रकारच्या संगणकांवर चालणारी). Programs can run on Windows, Linux, Mac and mobiles.

*Caution:* it is not **backward-compatible** (जुन्या आवृत्तीचा प्रोग्राम तसाच चालणे). An old VB6 program does not run directly in VB.NET.

**Example** *(hypothetical)*. A small program for a school result:

```vbnet
If marks >= 40 Then
    Console.WriteLine("Pass")
Else
    Console.WriteLine("Fail")
End If
```

Even a beginner can read this code. For marks = 55, it prints "Pass".

**Takeaway:** VB.NET is an easy but complete language for business applications.

*📘 Source: Block 3, Unit 11 "Computer Programming and Languages" — §11.5*

### (d) Neutral Networks (उदाहरणांवरून शिकणारे मेंदूसारखे जाळे)

*Note: the paper prints "Neutral"; the correct term is **neural** network.*

**Meaning.** A **neural network** is a set of connected input and output units. Each connection has a **weight** (ती माहिती किती महत्त्वाची याचे प्रमाण). It copies the idea of nerve cells in the brain and can learn from past data. It is used for prediction and classification.

```mermaid
flowchart LR
    A["Input layer: facts"] --> B["Hidden layer: weighs and adds"]
    B --> C["Output layer: answer"]
```

*Figure: Three layers of a neural network (draw this in the exam)*

**How it learns.** It is given past cases with known answers. It compares its own answer with the real one and changes the weights. This is repeated until the error is small. It is called **training** (जुन्या उदाहरणांवरून जाळ्याला शिकवणे).

**Strength.** It finds patterns in complex data that people may miss.

**Limits.** It cannot explain its answer, so it is called a "black box". It also works poorly with hundreds of inputs.

**Business uses.** Share and currency prediction, choosing customers for an offer, fault warning in aircraft engines, medical diagnosis, and face or voice recognition.

**Example** *(hypothetical)*. A finance company trains a network on 10,000 old loans. For a new applicant, it predicts whether the loan is likely to be repaid.

**Takeaway:** it learns the rule from examples instead of being given the rule.

*📘 Source: Block 4, Unit 14 "Artificial Intelligence Application in Decision Making" — §14.5*

### (e) Teleconferencing (वेगवेगळ्या ठिकाणांहून एकाच वेळी बैठक)

**Meaning.** **Teleconferencing** is the use of electronic transmission for a meeting at the same time but in different places. It is one type of communication system.

**Three forms.**

| Form | How it works | Best use |
|---|---|---|
| Audio conferencing | One call with three or more people from at least two places | Quick discussion |
| Audio-graphic conferencing | Voice, and everyone sees the same picture or sheet | Discussing a table or model |
| Video conferencing | Groups see and hear each other on screens | Full meetings, interviews |

*Table: Three forms of teleconferencing (draw this in the exam)*

**Benefits.**

1. It saves travel time and money.
2. Decisions are faster, because people need not wait for a visit.
3. Experts from any place can join.
4. Customers can also be served from a distance.

**Limits.** It works less well when people do not know each other, for example in a first sales meeting. It also needs a good network.

**Example.** The book says that a customer can open a bank account by a video call with staff in another place. RBI allowed video-based KYC in January 2020. (RBI point: not in the IGNOU book — addition)

**Takeaway:** it joins people without moving them.

*📘 Source: Block 3, Unit 9 "Building Information Systems" — §9.3.2*

### Conclusion

These topics show one idea: technology joins people, places and data. A MAN and teleconferencing join places and people. MIS and neural networks turn data into decisions. Languages such as VB.NET help to build these systems.

> **मराठीत समजून घ्या:** शहरातील एका रुग्णालयाच्या पाच शाखा आहेत. त्या वेगवान तारेने जोडलेल्या आहेत; हे MAN. तज्ज्ञ डॉक्टर घरून पडद्यावर दुसऱ्या शाखेतील डॉक्टरांशी बोलतात; हे teleconferencing. कोणत्या औषधाचा साठा संपत आला आहे हे MIS सांगते आणि किती मागवायचे हे व्यवस्थापक ठरवतो. हजारो जुने क्ष-किरण फोटो पाहून आजार ओळखायला शिकलेला संगणक म्हणजे neural network. हे सगळे चालवणारे प्रोग्राम VB.NET सारख्या भाषेत लिहिता येतात.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - फक्त तीन टिपा लिहा; प्रत्येकीला ११ मिनिटे द्या.
> - VB.NET मध्ये सहा वैशिष्ट्ये क्रमांकासह लिहा; .NET वगळून फक्त जुन्या Visual Basic विषयी लिहू नका.
> - Teleconferencing चे तीन प्रकार आणि "same time, different place" हे शब्द नक्की लिहा.
