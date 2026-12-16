# MMPC-008: Information Systems for Managers
## Solved Question Paper – Term-End Examination, June 2026

**Programme:** MBA / MBA (HCHM) / MBA (LSCM) / MBA (CM)
**Time:** 3 Hours | **Maximum Marks:** 100

**Note:** (i) Attempt any five questions. (ii) All questions carry equal marks (20 each).

> All seven questions are answered below, so you can pick any five. Each answer is written in simple words, with a diagram you can redraw in the exam, a real-life example or data point, and a conclusion.

---

## Q1. Define the Internet, Intranet and e-commerce. What are the advantages of e-commerce over conventional business?

### Introduction
Networks have changed how firms talk to staff, sell to customers and get paid. Three terms sit at the centre of this change: **Intranet** (inside the firm), **Internet** (the whole world) and **e-commerce** (business done over these networks).

### Definitions
- **Intranet** – **a private network that links an organisation's own computers and resources and serves only its staff.** Firms use it for e-mail, document sharing, financial planning and project management.
- **Internet** – **"a network of networks": a global network that links the computers of universities, businesses, governments, hospitals and others.** Every network on it uses the **TCP/IP** protocol. It is robust: one network can join or leave without hurting the rest. It carries data, voice, video and transactions over telephone lines, Ethernet, optical fibre or microwave links.
- **E-commerce** – **buying and selling goods and services electronically over telecom networks, mainly the Internet.** Related work such as marketing, customer support, delivery and payment is also handled online.

```mermaid
flowchart TD
    E["E-commerce by parties involved"] --> A["B2C: business to consumer, e.g. Amazon"]
    E --> B["B2B: firm buys raw material from firm"]
    E --> C["C2C: consumer to consumer, site only facilitates"]
    E --> D["G2C: government to citizens"]
```
*Figure: Four types of e-commerce (draw as a tree in the exam)*

### Advantages of e-commerce over conventional business

| Basis | Conventional business | E-commerce |
|---|---|---|
| Reach | Only the local **catchment area** | Customers **anywhere** |
| Timing | Fixed shop hours | Open **24×7**, with chatbots |
| Information cost | Printed catalogues and forms | Digital catalogues – **much cheaper** |
| Inventory | Stock for walk-in demand | Make or stock to **actual orders** |
| Payment cycle | Cash or cheque, slower | **Instant** – card, net banking, **UPI**, wallets |
| Middlemen | Wholesaler, retailer | **Disintermediation** – direct to buyer |
| Marketing | Same offer for all | **Personalised** recommendations |

*Table: Conventional vs. e-commerce at a glance*

1. **Lower cost of information** – creating, storing and sending information costs far less.
2. **Lower inventories and overheads** – fewer shops and less stock are needed.
3. **Shorter cycle time** – the gap between payment and delivery shrinks.
4. **Wider reach** – a virtual store such as BigBasket or Swiggy serves a whole city or country.
5. **Always open** – virtual assistants and live chat give round-the-clock service.
6. **Convenience and comparison** – buyers compare prices, order from home and track delivery.
7. **Disintermediation** – makers sell directly; B2B buyers skip middlemen.
8. **Personalisation** – **click-stream** and **collaborative-filtering** tools tailor offers, building loyalty.
9. **New business models** – online auctions, content portals, payment portals (Razorpay, Paytm, Google Pay).
10. **Resilience** – during **Covid-19**, online sales and deliveries kept many businesses alive.

> **Data point:** India's **UPI** handled **over 18,000 crore transactions in FY 2024-25** (NPCI data). This instant, low-cost payment layer is one big reason why Indian e-commerce and quick-commerce could grow so fast compared with cash-based shops.

**Weak points to remember:** buyers cannot touch the goods, and there are **security and privacy** worries. Many e-businesses failed for lack of a sound model. Good navigation, simple design and trust-building are essential.

### Conclusion
The Intranet connects people inside a firm, the Internet connects the world, and e-commerce uses both to trade. E-commerce beats conventional business on **cost, reach, speed and personalisation**. It is a new business paradigm, not just a website, and it succeeds only with a sound model and customer trust.

**Source:** Block 1, Unit 1 (1.6 Internet and its Business Application); Unit 4 (4.5 Advantages of using Intranet and Internet); Block 4, Unit 15 (15.5 E-Commerce).

---

## Q2. What are the main functions of operating system? What are the advantages of open-source software?

### Introduction
**An operating system (OS) is a set of programs that controls the computer's hardware and acts as the link between the hardware and application programs.**
Its core is the **kernel**, which controls the most critical processes. Examples are **Windows, Linux, UNIX, macOS** and **iOS**. Small devices such as washing machines and car engine controllers have their operating instructions built into their circuits.

```mermaid
flowchart TD
    U["User"] --> A["Application programs: Excel, Tally, browser"]
    A --> O["Operating system and kernel"]
    O --> H["Hardware: CPU, memory, disk, printer"]
```
*Figure: The OS sits between applications and hardware (draw as stacked layers in the exam)*

### Main functions of an OS
1. **Common hardware functions** – keyboard input, disk read/write, screen and printer output. The OS turns a simple request into detailed hardware steps and warns about device errors.
2. **User interface** – lets people command the computer.
   - **Command-based**: typed commands such as COPY, RENAME, or Job Control Language on mainframes.
   - **GUI**: icons, menus and windows. The idea was pioneered at **Xerox PARC** and made computers easy for everyone.
3. **Hardware independence** – programs ask for OS services through an **Application Program Interface (API)**. So hardware upgrades need little change in applications.
4. **Memory management** – maps logical to physical addresses, protects the OS's memory, and supports **virtual memory** (disk used as extra RAM through paging).
5. **Processing (task) management** – **multitasking** (one user, many programs), **time-sharing** (many users share the CPU in small time slices), and **scalability**.
6. **Networking** – built-in features connect to networks and the Internet.
7. **Access control and security** – log-on with user ID and password, usage logs (also used for billing), and reports of attempted breaches.
8. **File management** – tracks where files are, their size, creator and date; gives them to the CPU; blocks unauthorised users; settles conflicts when many users want the same file.

### Open-source software (OSS)
**OSS is software that can be freely shared and comes with its source code.** In **proprietary** software the code is guarded and only a non-modifiable program is sold. OSS uses licences such as **GNU GPL**, LGPL, AGPL, **MIT**, BSD, **Apache 2.0** and Mozilla Public License. It is also called **FOSS** or **FLOSS** (Free/Libre Open Source Software).

| Basis | Open-source | Proprietary |
|---|---|---|
| Source code | **Available** to all | Kept secret |
| Cost | Usually **free** | Licence fee |
| Changes | User can **customise** | Only the vendor can |
| Bug fixing | Large **community** | Vendor's team only |
| Dependence | **No vendor lock-in** | Tied to one supplier |
| Examples | Linux, Apache, MySQL, LibreOffice, Firefox, Python | Windows, MS Office, Tally |

*Table: Open-source vs. proprietary software*

### Advantages of OSS
1. **Cost-effective** – no licence fees for individuals or firms.
2. **Customisable** – the code can be adapted; the licence guarantees this right.
3. **More secure** – many eyes check the code, so flaws are found and fixed faster.
4. **User participation** – users add features or fix bugs instead of waiting for a vendor.
5. **No vendor lock-in** – freedom from one supplier's prices, upgrades or survival.
6. **Easy availability** – download and try without purchase formalities.

> **Data point:** **Android**, which is built on the open-source **Linux kernel**, runs on **about 95% of smartphones in India** (StatCounter, 2024). The Government of India's **Policy on Adoption of Open Source Software (2015)** also asks ministries to prefer OSS in new e-governance systems.

```mermaid
pie title Mobile OS share in India, approx. 2024 (StatCounter)
    "Android (Linux-based)" : 95
    "iOS" : 4
    "Others" : 1
```
*Figure: Open-source-based Android dominates Indian phones (rounded figures)*

### Conclusion
The OS is the **manager of the computer** – it handles hardware, memory, tasks, files, networks and security, and gives the user an easy interface. Open-source software adds **low cost, flexibility and security** through community effort. Today most firms use a mix of open-source and proprietary tools.

**Source:** Block 1, Unit 3 (3.3.1 Operating System; 3.6 Open Source Software).

---

## Q3. "There is a two-way relationship between organization and information systems." Justify the statement.

### Introduction
**A system is a set of parts that work together for common objectives.** An organisation is a system, and so is an **information system (IS)**. The statement is true because each shapes the other: the organisation decides what IS is built, and the IS then changes how the organisation works.

```mermaid
flowchart LR
    O["Organisation: people, tasks, structure, culture"] -- "sets needs and design" --> I["Information system"]
    I -- "changes tasks, structure, power" --> O
```
*Figure: The two-way relationship – a continuous loop (draw two boxes with arrows both ways)*

### Direction 1: The organisation shapes the IS
**H. J. Leavitt** saw the organisation as a **socio-technical system** with five parts – **people, tasks, technology, culture and structure** – all aimed at goals. It is an **open system** that adapts to its environment. So the IS must be designed to fit it:
- **People and culture** – an IS that ignores the human side will be resisted.
- **Power centres** – reports must reach the people who actually decide.
- **Structure** – a tall, centralised firm needs control reports for top management; a **functional** firm needs marketing, finance, HR and production subsystems.
- **Standard procedures** – existing rules and policies become part of the IS logic.
- **Levels of decision** – **Anthony's framework** (strategic planning, management control, operational control) and **Simon's model** (intelligence, design, choice) decide what information each level gets and how often, and whether a TPS/MIS (programmed) or DSS (non-programmed) is needed.
- **Changing goals** – when goals change, the IS must be revised.

### Direction 2: The IS reshapes the organisation
A new IS is a form of **planned organisational change**. It decides the nature and speed of tasks, the level of supervision, and who knows what. **Laudon** gives four levels of IT-enabled change:

```mermaid
flowchart LR
    A["Automation: same tasks, faster"] --> B["Rationalisation: remove bottlenecks"]
    B --> C["Re-engineering: redesign processes"]
    C --> D["Paradigm shift: rethink the business"]
```
*Figure: Laudon's four levels – risk and reward rise from left to right*

1. **Automation** – e.g. payroll, bank tellers seeing accounts online.
2. **Rationalisation of procedures** – fixing bottlenecks that automation exposes.
3. **Business process re-engineering (BPR)** – radical redesign, combining steps, removing paper; may cut jobs.
4. **Paradigm shift** – e.g. a bank moving from branches to Internet banking.

**Other effects of IS on the organisation:**
- **Flatter structures** – digital firms have fewer levels; junior staff get more data and authority.
- **New locus of decisions** – information can be centralised at head office or spread to field staff.
- **New work patterns** – workflow systems, online teams across locations, electronic reporting.
- **Strategic value** – IS can change products and the way the firm competes.
- **Risk** – experts quoted in the course believe deep re-engineering **fails about 70% of the time**, so **change management** is vital.

> **Example:** **IRCTC** online ticketing is a paradigm shift for Indian Railways. Today **well over 80% of reserved tickets are booked online** (Indian Railways / IRCTC statements). This cut queues at counters, changed staff roles, and created new needs – such as dynamic pricing and Tatkal load handling – which in turn forced further IS upgrades. The loop keeps turning.

### Conclusion
The organisation sets the **needs, structure and culture** within which an IS is designed. The IS then changes **tasks, structure, power and even the business model**. Each change creates new information needs and a new redesign. This continuous mutual adjustment proves the relationship is truly two-way.

**Source:** Block 2, Unit 5 (5.4 Anthony's Framework and Simon's Model; 5.5 Organization and Information System – Two-way Relationship); Block 3, Unit 9 (9.4 Redesigning the Organization with Information Systems; 9.5 Business Values); Block 1, Unit 1 (1.6, digital firms).

---

## Q4. What do you understand by feasibility studies? What are the three major areas of feasibility which are addressed in system analysis?

### Introduction
**A feasibility study checks whether a proposed information system is practical and worth building, before big money is spent on design and construction.**
It is like a doctor's check-up before an operation. It protects the firm from building a system that cannot work, will not pay, or will not be used.

### Where it sits in the SDLC

```mermaid
flowchart LR
    A["Project initiation"] --> B["Gather requirements"]
    B --> C["Develop alternative solutions"]
    C --> D["Feasibility study of each"]
    D -->|"Feasible"| E["Functional specification and project plan"]
    D -->|"Not feasible"| F["Reject or redefine project"]
    E --> G["Design and build"]
```
*Figure: The feasibility study as a go/no-go gate in the analysis phase*

- It is part of the **analysis phase**. Requirements are gathered from documents, observation, questionnaires and interviews; then alternatives are tested.
- **Output:** a **functional specification** and a **project plan** for the chosen alternative.
- **User involvement:** rated **"High"** in the traditional life-cycle table.

**Purposes:** avoid wasting money; compare alternatives on common criteria; give management a sound **go/no-go** basis; fix scope, constraints and the **cost-benefit** baseline.

### The three major areas of feasibility

```mermaid
flowchart TD
    F["Feasibility study"] --> T["Technical: can we build it?"]
    F --> E["Economic: is it worth the cost?"]
    F --> O["Organisational: will people use it?"]
```
*Figure: The three tests every project must pass*

**1. Technical feasibility – can it be built and run with available technology?**
- Do the needed **hardware, software and network** exist, and are they mature?
- Does the firm have the **skills**, or can it acquire them?
- Can it handle the expected **volumes, response time and security**, and connect to existing systems?

**2. Economic feasibility – is it worth the cost?**
- Can the firm **afford** it, and do **benefits exceed costs**?
- Costs: development, hardware, licences, training, conversion, maintenance.
- Benefits: **tangible** (cost savings, more sales) and **intangible** (better decisions, service).
- Tools: **cost-benefit analysis, payback period, NPV**. Does it have priority over other investments?

**3. Organisational (operational) feasibility – will it be accepted and used?**
- Is there support from **management and users**?
- Is the change too large? Can the firm absorb it, given its **culture, skills, power structure** and likely **resistance**?
- It also covers **schedule feasibility**: can it be delivered in time?

### Illustration – economic test (hypothetical)
A cooperative bank studies a new loan-tracking system.

| Item | Amount (₹ lakh) |
|---|---|
| One-time cost (software, hardware, training) | 50 |
| Annual savings (less paperwork, fewer defaults) | 20 |
| Annual running cost | 0 (included in savings, net) |
| **Payback period = 50 ÷ 20** | **2.5 years** |

> **Payback period = Initial investment ÷ Annual net cash saving.** If the bank's limit is 3 years, the project passes the economic test. It must still pass the technical and organisational tests.

> **Example:** When Indian **Regional Rural Banks** moved to **Core Banking Solutions**, technology was available and costs were justified, but success depended on **training rural staff** and winning their acceptance – the organisational test. This shows why all three areas must be checked together.

### Conclusion
A project should go ahead only if it passes **all three tests**. A technically brilliant system that users reject, or a popular one that costs more than it saves, fails. A good feasibility study saves money, time and later embarrassment.

**Source:** Block 3, Unit 10 (10.5.2 Project Initiation and Planning; 10.5.3 Analysis; Table 10.1).

---

## Q5. Explain the concept of programming language and differentiate among HTML, XML and XHTML in detail.

### Introduction
**A programming language is an artificial language used to write the instructions (programs) that tell a computer what to do.**
Unlike natural languages such as Hindi or English, it has strict rules. It is the only way we can instruct a computer. Both system software and application software are written in such languages.

### Elements of a programming language
- **Syntax** – grammar rules.
- **Semantics** – meaning of each statement.
- **Keywords** – reserved words such as if-then-else, repeat-until, input, print.
- **Identifiers** – names of variables and functions.
- **Variables, constants, expressions, library functions.**
- **Control structures** – **sequence, selection, iteration**.

### Generations of languages

```mermaid
flowchart LR
    A["1GL: machine code 0 and 1"] --> B["2GL: assembly, ADD SUB"]
    B --> C["3GL: high-level, C COBOL"]
    C --> D["4GL: SQL, report generators"]
    D --> E["Object-oriented: Java, C++, Python"]
```
*Figure: From machine code to object-oriented languages – easier for humans at each step*

| Generation | Features | Examples |
|---|---|---|
| **1GL** – Machine | Binary 0s and 1s; machine-dependent | Each processor's instruction set |
| **2GL** – Assembly | Mnemonics; machine-dependent | Assembly |
| **3GL** – High-level | English-like, procedural, machine-independent | FORTRAN, COBOL, BASIC, Pascal, C |
| **4GL** | Non-procedural; say *what* output is wanted | SQL, RPG, report generators |
| **Object-oriented** | Data and functions in **objects**; inheritance, reuse | Java, C++, Smalltalk, Python |

High-level code must be translated into machine code by a **compiler** or **interpreter**.
**Markup languages** such as HTML and XML are not programming languages in the strict sense. They hold no logic; they use **tags** to describe structure or meaning.

### HTML, XML and XHTML
- **HTML (HyperText Markup Language)** – built to **display** web pages in any browser. A subset of **SGML**. "Hypertext" means links to other places or documents. Uses predefined **tags** and **attributes**; skeleton `<HTML><HEAD><TITLE>…</TITLE></HEAD><BODY>…</BODY></HTML>`, saved as .htm or .html. The IGNOU text dates it to **1989**; the latest version is **HTML5**.
- **XML (eXtensible Markup Language)** – built to **store and transport data**, not to display it. Users make their own **self-describing tags**. Platform-independent: data from a SQL database can be turned into XML and shared with other programs and devices.
- **XHTML (eXtensible HTML)** – HTML rewritten to obey **XML's strict rules**, developed by the **W3C**. A bridge between HTML and XML that suits many net devices.

```mermaid
timeline
    title Markup languages over time
    1989 : HTML idea - Tim Berners-Lee web proposal
    1998 : XML 1.0 - W3C Recommendation
    2000 : XHTML 1.0 - HTML as XML
    2014 : HTML5 - W3C Recommendation
```
*Figure: Timeline of HTML, XML and XHTML*

| Basis | HTML | XML | XHTML |
|---|---|---|---|
| Purpose | **Display** data | **Store and carry** data | Display, in well-formed XML form |
| Tags | **Predefined** | **User-defined** | HTML's predefined tags |
| Focus | How data **looks** | What data **is** | Looks, with strict structure |
| Strictness | **Lenient** | **Strict** – well-formed | **Strict** – XML rules |
| Case | Not case-sensitive | Case-sensitive | **Lower-case** tags |
| Closing tags | Some optional (`<p>`, `<br>`) | Every element closes | Every element closes, e.g. `<br />` |
| Nesting | Errors tolerated | Proper nesting compulsory | Proper nesting compulsory |
| Root element | Not strictly needed | Exactly **one root** | `<html>` root with DOCTYPE and namespace |
| Example use | Web pages | Data exchange, config files, feeds | Pages for varied devices |

*Table: HTML vs. XML vs. XHTML*

> **Example:** India's **Ministry of Corporate Affairs** requires certain companies to file financial statements in **XBRL**, a reporting language built on **XML**. Each figure carries a tag such as "Revenue", so regulators' computers can read and compare thousands of balance sheets automatically. The same data shown on the company's website would use HTML.

### Conclusion
A programming language is the tool for giving instructions to a computer, and languages have evolved from machine code to object-oriented forms. Among markup languages, **HTML presents data, XML describes and transports data, and XHTML is HTML written to XML's stricter rules** – a bridge between the two.

**Source:** Block 1, Unit 3 (3.4.1 Programming Languages); Block 3, Unit 11 (11.1 Introduction; 11.3 Programming Vocabulary; 11.7 Overview and Features of HTML, XML and XHTML).

---

## Q6. Define artificial intelligence and discuss some of its current popular applications.

### Introduction
**Artificial intelligence (AI) is the branch of computer science that builds machines able to solve problems in ways we would call "intelligent" if a human did them.**
- **John McCarthy**, who coined the term: intelligence is "the computational part of the ability to achieve goals in the world."
- **Patterson:** AI creates systems that **learn**, **reason**, understand **natural language** or **perceive a visual scene**.
- **Konar:** AI simulates human intelligence so that a machine can pick and use the **right knowledge** at each step of a problem.

AI is meant to **augment**, not replace, human ability – adding speed, precision and scale.

```mermaid
flowchart TD
    AI["AI techniques"] --> E["Expert systems"]
    AI --> N["Neural networks"]
    AI --> G["Genetic algorithms"]
    AI --> F["Fuzzy logic"]
    AI --> M["Machine learning and deep learning"]
```
*Figure: Main techniques of AI (draw as a tree in the exam)*

### Current popular applications

```mermaid
mindmap
  root(("AI applications"))
    Banking
      Fraud detection
      Credit scoring
      Chatbots
      Algo trading
    Healthcare
      Scan reading
      Early warning
      Robotic surgery
    Language
      Voice assistants
      Translation
      Generative AI
    Vision
      Face recognition
      Quality inspection
    Business
      Recommendations
      Scheduling
      Cyber security
    Others
      Self-driving cars
      Agri-robotics
      Chess - Deep Blue
```
*Figure: Mind map of AI applications by sector*

1. **Finance and banking** – **fraud detection** on cards, fast **credit scoring**, chatbots, algorithmic trading, robo-advisory.
2. **Healthcare** – faster diagnosis from CT and MRI images, early warning when a patient worsens, robot-assisted surgery.
3. **Natural language processing** – speech recognition, **voice assistants**, machine translation, grammar checking.
4. **Computer vision** – **face recognition** in phones and banks, handwriting reading, baggage and factory inspection.
5. **Expert systems** – medical and pathology diagnosis, weather forecasting, customer help desks.
6. **E-commerce and social media** – **product recommendations**, personalised pages, trend and hashtag analysis.
7. **Automotive** – in-car assistants and **self-driving cars**.
8. **Robotics** – humanoid robots such as Sophia that learn from experience.
9. **Agriculture** – agri-robots, soil and crop monitoring, predictions for farmers.
10. **Data security** – spotting software bugs and **cyber-attacks**.
11. **Scheduling and planning** – timetables, factory schedules, airline rerouting, logistics.
12. **Intelligent control** – fuzzy-logic and neural controllers in plants.
13. **Game playing** – IBM's **Deep Blue** beat world champion **Garry Kasparov** (1997).
14. **Generative AI** – tools such as ChatGPT that draft text and answer questions *(a current development beyond the course material)*.

> **Data point:** In March 2024 the Union Cabinet approved the **IndiaAI Mission** with an outlay of about **₹10,372 crore** over five years (PIB, Government of India) to build computing capacity, datasets and AI start-ups. The IGNOU unit itself quotes a forecast that by 2030 **around 70% of businesses** will use at least one type of AI.

### Conclusion
AI has moved from chess and theorem proving into **almost every industry** – banking, health, retail, transport and farming. For managers its value lies in **automating routine judgements and supporting complex decisions**. Its growth also calls for care about bias, privacy and jobs.

**Source:** Block 4, Unit 14 (14.3 Artificial Intelligence; 14.3.3 Applications of AI); Unit 15 (15.8 Machine Learning).

---

## Q7. Write short notes on the following:

### (a) Machine learning
**Machine learning (ML) is the branch of AI in which machines learn from data, find patterns and improve on their own, without being programmed for every case.**
- **Purpose:** ML algorithms use data from inside and outside the firm to **identify patterns, find insights and make predictions**.
- **Deep learning** – a branch of ML using **multi-layer neural networks**. Ordinary ML usually needs human review; deep learning checks and improves its own accuracy over time.

```mermaid
flowchart LR
    A["Data"] --> B["Information base"]
    B --> C["Knowledge base"]
    C --> D["Wisdom for decisions"]
```
*Figure: How ML turns data into decisions*

- **Business uses:**
  - **big-data** management;
  - smart **IoT** devices – wearables, drones, self-driving cars;
  - personalised search, voice assistants, recommendations;
  - banking – **fraud detection**, credit scoring, cyber-threat alerts;
  - manufacturing – scheduling, root-cause analysis, inventory;
  - healthcare – e.g. **Infervision**'s AI reads CT scans for early lung-cancer signs.

> **Example:** When a bank's app flags an unusual card payment within seconds, an ML model has compared it with the customer's past pattern.

*Takeaway: ML lets systems get smarter with experience, turning raw data into predictions.*

**Source:** Block 4, Unit 15 (15.8 Machine Learning, Big Data and Data Analytics).

### (b) Python
**Python is a high-level, general-purpose programming language known for its simple, readable style.**
- **Origin:** developed by **Guido van Rossum** in the late 1980s–early 1990s at the National Research Institute for Mathematics and Computer Science, Netherlands. It borrows from ABC, Modula, C, C++, Algol, Smalltalk and Unix shell. It is named after the BBC comedy **"Monty Python's Flying Circus"**.
- **Features:**
  - English-like syntax; **indentation** marks blocks;
  - **interpreted** – runs line by line;
  - **dynamically typed**;
  - supports procedural, **object-oriented** and functional styles;
  - huge standard library; **open source** and cross-platform.
- **Uses:** with R, Scala and SQL, a leading tool for **data analytics, ML and AI** (pandas, NumPy, scikit-learn); also web development, automation and scientific computing.
- **For managers:** easy to learn, so finance and marketing analysts can write their own scripts for analysis and reports.

> **Data point:** Python has been ranked the **No. 1 language on the TIOBE popularity index since 2021** (TIOBE Software).

*Takeaway: Python is the easiest entry point into data analytics and AI for a manager.*

**Source:** Block 1, Unit 3 (3.4.1 Programming Languages – Python); Block 3, Unit 11 (11.1); Block 4, Unit 15 (15.8, analytics tools).

### (c) ChatGPT
**ChatGPT is an AI chatbot developed by OpenAI and released to the public in November 2022.**
- **GPT** = **Generative Pre-trained Transformer**, a type of **large language model (LLM)**. It is a deep-learning neural network trained on huge volumes of text to predict and generate language, then refined with **human feedback** to answer helpfully.
- **What it does:** answers questions in plain language; drafts e-mails, reports and code; summarises and translates; brainstorms; acts as a virtual assistant.
- **Business uses:** customer-support chat, marketing copy, first drafts, coding help, training and knowledge search, data-analysis support.
- **Limits and concerns:**
  - confident but wrong answers (**"hallucinations"**);
  - a knowledge **cut-off date**;
  - possible **bias**;
  - **data privacy** when company data is entered;
  - copyright and academic-integrity issues; over-dependence.

  So **human review** and clear usage policies are needed.

> **Data point:** ChatGPT reached an estimated **100 million users within about two months** of launch – then the fastest-growing consumer app ever (UBS study, February 2023).

*Takeaway: ChatGPT applies the course's AI ideas – natural language understanding, neural networks and deep learning – in a generative form; it is a powerful assistant, not a replacement for judgement.*

**Source:** Block 4, Unit 14 (14.3 AI – natural language understanding, virtual assistants; 14.5 Neural Networks) and Unit 15 (15.8 Deep Learning). ChatGPT itself is not named in the IGNOU blocks; the product facts above are general knowledge.
