# MMPC-008: Information Systems for Managers
## Solved Question Paper – Term-End Examination, December 2025

**Programme:** MBA / MBA (HCHM) / MBA (LSCM) / MBA (CM)
**Time:** 3 Hours | **Maximum Marks:** 100

**Note:** Attempt any five questions. All questions carry equal marks (20 each).

> All seven questions are answered below, so you can pick any five. Each answer is written in simple words, with a diagram you can redraw in the exam, a real-life example and a conclusion.

<!-- -->

> **मराठीत समजून घ्या:** प्रत्येक उत्तराखाली हिरव्या चौकटीत मराठी स्पष्टीकरण दिले आहे. उत्तर इंग्रजीतच लिहायचे आहे; मराठी फक्त समजण्यासाठी.

---

## Q1. What are the various types of computers? What factors affect the speed of a computer?

### Introduction
**A computer is an electronic machine that accepts data, processes it under a stored program and gives useful output.** Its parts are input devices, the **Central Processing Unit (केंद्रीय प्रक्रिया एकक)** – made of the Arithmetic and Logic Unit (गणिती व तार्किक एकक), the Control Unit (नियंत्रण एकक) and registers – primary and secondary storage (साठवण), output devices and communication devices. Hardware has passed through four generations (पिढ्या): vacuum tubes (1946–56), transistors (1957–63), integrated circuits (1964–79) and VLSI (1979 onwards).

### Types of computers

```mermaid
flowchart TD
    A["Types of computers (संगणकाचे प्रकार)"] --> B["By size and capability"]
    A --> C["By data handled"]
    A --> D["By purpose"]
    B --> B1["Super, mainframe, mini, workstation, micro, network computer, smart device"]
    C --> C1["Analog, digital, hybrid"]
    D --> D1["General-purpose, special-purpose / embedded"]
```
*Figure: Three ways of classifying computers (draw this as a simple box diagram in the exam)*

**A. By size and capability**
1. **Supercomputers (महासंगणक)** – the fastest and costliest machines; used for weather forecasting, scientific simulation, defence and space research.
2. **Mainframes (मोठे केंद्रीय संगणक)** – less powerful than supercomputers. Large organisations use them as central database and file servers for thousands of users, e.g., bank core systems and airline reservations.
3. **Minicomputers (midrange)** – smaller than mainframes; used for scientific and engineering tasks. Large firms may install several minicomputers instead of one mainframe for better reliability (विश्वसनीयता); small firms use them as servers.
4. **Workstations** – usually built on RISC architecture, with high-resolution graphics and fast calculation; used for engineering design and animation.
5. **Microcomputers (वैयक्तिक संगणक)** – desktops, laptops, notebooks and tablets.
6. **Network computers** – terminals with almost no storage or CPU of their own; they use a central computer's power.
7. **Smart devices** – smartphones, smart watches and other IoT devices are now computers in their own right.

**B. By type of data** – analog computers measure continuous (सलग) quantities; digital computers work on binary (द्विमान) data; hybrid computers combine both, e.g., in hospital ICUs.

**C. By purpose** – general-purpose PCs, and special-purpose or embedded (यंत्रात बसवलेले) computers in cars, phones and microwave ovens.

### Factors affecting the speed of a computer
CPU speed is the number of machine instructions finished per second, measured in MIPS (million instructions per second) or BIPS (billion).

| Factor | What it means | Effect on speed |
|---|---|---|
| Word length (शब्द-लांबी) | Bits processed in one cycle | 64-bit faster than 32-bit |
| Clock speed (घड्याळ वेग) | Machine cycles per second; about 5.1 GHz in desktop chips cited by the unit | Faster clock, more cycles |
| Bus width (डेटा वाहून नेणाऱ्या मार्गाची रुंदी) | Bits moved at once | Half the word length needs two cycles per word |
| Instruction set | RISC (simple) vs complex instructions | RISC can finish one or more instructions per cycle |
| Registers and cache (जलद तात्पुरती स्मृती) | Fast memory near the CPU | Fewer slow trips to RAM |
| Main memory (RAM) | Size and speed | Too little RAM forces slow paging to disk |
| Secondary storage | Access time | SSD much faster than hard disk |
| Cores / processors | Parallel processing (समांतर प्रक्रिया) | Several tasks at once |
| OS and software | Memory management, background programs | Efficient software runs faster |

*Table: Nine factors that decide how fast a computer works*

Clock frequency alone does not decide system speed. **Benchmark programs (तुलनात्मक चाचणी प्रोग्राम)** are run to compare the real speed of systems.

> **Data point:** In 2018 India commissioned the supercomputers Pratyush (IITM Pune) and Mihir (NCMRWF, Noida), with a combined capacity of about 6.8 petaflops, mainly for weather and climate forecasting (Ministry of Earth Sciences). Banks such as SBI, on the other hand, run their core banking on large server and mainframe-class systems.

### Conclusion
Computers range from supercomputers to smart watches, and can be grouped by size, data type or purpose. Speed depends on the whole system – word length, clock, bus, instruction set, memory, storage, cores and software – not on clock speed alone. A manager buying IT should match the type and speed to the business need.

> **मराठीत समजून घ्या:** संगणकाचे प्रकार आकार व क्षमतेनुसार (महासंगणक, मेनफ्रेम, मिनी, वर्कस्टेशन, वैयक्तिक संगणक, नेटवर्क संगणक, स्मार्ट उपकरणे), माहितीच्या प्रकारानुसार (ॲनालॉग, डिजिटल, हायब्रिड) आणि उपयोगानुसार (सर्वसाधारण व विशिष्ट कामासाठी) पडतात.
> संगणकाचा वेग फक्त GHz वर नाही; एका वेळी किती बिट्स (word length), डेटा मार्गाची रुंदी, कॅशे, RAM, SSD, कोअर्सची संख्या आणि सॉफ्टवेअर – हे सगळे मिळून वेग ठरवतात.
> साधे उदाहरण: मोठा रस्ता (bus width), वेगवान गाडी (clock) आणि जवळ ठेवलेले सामान (cache) – तिन्ही असतील तरच माल लवकर पोहोचतो.
> **परीक्षेत लिहिताना:** (1) संगणकाचे घटक आणि चार पिढ्या थोडक्यात लिहा. (2) प्रकारांची आकृती आणि सात प्रकारांचे वर्णन द्या. (3) वेगाच्या घटकांचा तक्ता, MIPS आणि benchmark लिहून निष्कर्ष द्या.

**Source:** Block 1, Unit 2 (2.3 Components; 2.4 Central Processing Unit – Computer Speed; 2.5 Storage; 2.11 Types of Computers).

---

## Q2. Differentiate between Internet and Intranet. Describe TCP/IP protocol suite briefly. Give suitable examples of protocols.

### Introduction
**A network (जाळे) links computers so that they can share data and resources.** The Internet and the intranet use the same technology but serve very different users. Both work because every computer follows a common set of rules called protocols (संवादाचे नियम), the most important being TCP/IP.

### Internet vs Intranet
- The **Internet (आंतरजाल)** is a "network of networks": thousands of networks linked worldwide through routers or gateways (प्रवेशद्वार).
- An **intranet (संस्थेअंतर्गत जाळे)** links the internal computing resources of one organisation, using the same web tools (browser, e-mail), and sits behind a firewall (सुरक्षा भिंत).

| Basis | Internet | Intranet |
|---|---|---|
| Scope | Global, public | Within one organisation |
| Users | Anyone with a connection | Employees (and authorised partners) |
| Ownership/control | No central owner; governed by common protocols | Owned and controlled by the organisation |
| Access | Open | Restricted by log-in and firewall |
| Security | Lower; exposed to many threats | Higher; firewall checks all traffic |
| Content | Public information, e-commerce, social media | Internal data: stock levels, HR policies, project files |
| Speed | Depends on public links | Usually faster (LAN based) |
| Example | Using Google or Amazon | A manager checking stock on the company portal |

*Table: Internet vs intranet*

An **extranet (बाह्य भागीदारांसाठी खुले जाळे)** extends the intranet to selected outsiders such as suppliers and dealers.

### TCP/IP protocol suite
Network communication is divided into layers (स्तर). The ISO's OSI model has seven layers. TCP/IP is a simpler model.
- **IGNOU unit:** application, network, data link and physical; its "network" layer covers the OSI presentation, session, transport and network layers.
- **Standard texts:** application, transport, Internet and network access.
- TCP/IP is used on intranets and the Internet; every network on the Internet must follow it.

```mermaid
flowchart LR
    A["Message"] --> B["TCP splits into packets (पॅकेट)"]
    B --> C["IP adds address and routes"]
    C --> D["Packets travel by different routes"]
    D --> E["TCP reassembles and checks errors"]
    E --> F["Message delivered"]
```
*Figure: How TCP and IP share the work (draw this as a simple box diagram in the exam)*

- **TCP (Transmission Control Protocol)** – breaks messages into packets with port numbers, a sequence number and error checks; gives reliable delivery over a virtual connection; re-sends lost packets; reassembles them at the destination.
- **IP (Internet Protocol)** – addresses and routes packets. Every computer has a unique IP address (four numbers separated by dots); addresses fall into classes A, B and C and can be split into subnets (उप-जाळे). Packets may take different routes (connectionless routing).

### Examples of protocols in the suite

| Protocol | Function |
|---|---|
| HTTP (HyperText Transfer Protocol) | Browser–web server communication |
| FTP (File Transfer Protocol) | Sending/receiving files; login or anonymous |
| SMTP (Simple Mail Transfer Protocol) | Sending and storing e-mail on the mail server |
| POP3 (Post Office Protocol) | Downloading mail to the local mailbox |
| IMAP (Internet Message Access Protocol) | Reading mail kept on the server from any computer |
| Telnet | Logging on to a remote computer |
| DNS (Domain Name Service) | Turning www.ignou.ac.in into an IP address |
| ARP (Address Resolution Protocol) | IP address to hardware (MAC) address |
| DHCP (Dynamic Host Configuration Protocol) | Assigning IP addresses dynamically |
| TCP / UDP | Reliable (TCP) or fast connectionless (UDP) transport |
| IP | Addressing and routing of packets |

*Table: Common protocols and their jobs*

> **Data point:** India had about 95 crore internet subscribers at the end of March 2024 (TRAI). Every one of these connections, from a UPI payment to a Google search, runs on TCP/IP. **Example:** Large Indian banks run intranet portals where staff read circulars and HR policies that are not visible on the public Internet.

### Conclusion
The Internet is public and global; an intranet is private and protected, though both use the same web tools. TCP/IP is the common language that makes them work – TCP ensures reliable delivery and IP handles addressing and routing – supported by protocols such as HTTP, SMTP and DNS.

> **मराठीत समजून घ्या:** इंटरनेट म्हणजे जगभरातील सर्वांसाठी खुले जाळे; इंट्रानेट म्हणजे फक्त कंपनीच्या कर्मचाऱ्यांसाठीचे, फायरवॉलने सुरक्षित केलेले अंतर्गत जाळे. पुरवठादार व विक्रेत्यांना थोडा प्रवेश दिला तर ते एक्स्ट्रानेट.
> TCP/IP हे नेटवर्कचे नियम आहेत: TCP संदेशाचे छोटे तुकडे (पॅकेट) करतो आणि शेवटी पुन्हा जोडतो, तर IP प्रत्येक तुकड्यावर पत्ता लिहून योग्य मार्गाने पाठवतो. HTTP (वेबसाइट), SMTP (ई-मेल पाठवणे), DNS (नावाचे IP पत्त्यात रूपांतर) ही उदाहरणे.
> साधे उदाहरण: पोस्टाने मोठे पुस्तक पाठवताना पानांचे गठ्ठे करून प्रत्येकावर क्रमांक व पत्ता लिहिला, तर सगळे गठ्ठे वेगवेगळ्या गाड्यांनी गेले तरी घरी पुन्हा क्रमाने जोडता येतात.
> **परीक्षेत लिहिताना:** (1) फरकाचा तक्ता किमान 7–8 मुद्द्यांचा द्या आणि extranet उल्लेख करा. (2) TCP/IP चे स्तर आणि TCP व IP चे काम आकृतीसह लिहा. (3) प्रोटोकॉलचा तक्ता देऊन निष्कर्ष लिहा.

**Source:** Block 1, Unit 4 (4.4 Types of Networks – Internet, Intranet; 4.6 The Layered Architecture and Communication Protocol – TCP/IP, WWW, e-mail).

---

## Q3. "In the end, the information system is recognized only as a foundation for human judgment, insight and inventiveness." Do you agree with this statement? Discuss.

### Introduction
**An information system (माहिती प्रणाली) collects, processes and presents data so that managers are better informed.** Yes, the statement is largely true. The decision itself – especially a strategic or unstructured one – still needs human judgment (विवेकबुद्धी), insight (अंतर्दृष्टी) and creativity. An IS is the foundation, not the decision maker.

```mermaid
flowchart LR
    A["Data (कच्ची माहिती)"] --> B["Information (अर्थपूर्ण माहिती)"]
    B --> C["Knowledge (ज्ञान)"]
    C --> D["Wisdom (शहाणपण)"]
    S["IS does this part"] -.-> B
    H["Human judgment does this part"] -.-> D
```
*Figure: The DIKW chain – the IS supplies information, people supply wisdom (draw this as a simple box diagram in the exam)*

### Arguments in support
1. **Information supports decisions; it does not make them** – information reduces uncertainty (अनिश्चितता) and reveals alternatives, but a person still chooses. In the DIKW chain, wisdom stays human.
2. **Structured vs unstructured decisions (Simon)** – programmed decisions (ठरावीक, नेहमीचे निर्णय) such as reorder levels can be automated by TPS/MIS. Key decisions – new markets, mergers, crises – are non-programmed and rest on intuition (अंतःप्रेरणा). In Simon's intelligence–design–choice model, the IS helps find problems and build options; the choice is the manager's.
3. **DSS supports rather than replaces judgment** – Keen and Scott Morton define DSS as computer support that helps managers in semi-structured tasks and "support[s] rather than replace[s] managerial judgment". What-if analysis and simulation (प्रतिरूपण) give insight; the manager interprets the results.
4. **Top management needs vision** – an EIS gives summary information, but strategy rests on insight into competitors, people and the future, much of which cannot be put into data.
5. **Garbage in, garbage out** – output is only as good as the input data and model assumptions (गृहीतके). Humans must spot wrong or biased output.
6. **IS success depends on people** – clear objectives, management support, user involvement, a sound data policy and training are human, not technical, factors.
7. **Innovation is human** – re-engineering and paradigm shifts use IT as an enabler, but the idea of a new process or business model comes from human inventiveness (कल्पकता).
8. **Ethics and accountability (उत्तरदायित्व)** – privacy and fairness need human values; a system cannot be held accountable.
9. **Even AI augments** – the AI unit says AI "is not to replace humans. It augments our abilities." Expert systems fail outside their rule base.

### A balancing view

| Where IS now decides | Where humans still decide |
|---|---|
| Credit scoring, fraud alerts | Entering a new market, mergers |
| Algorithmic trading, dynamic pricing | Crisis response, layoffs |
| Pattern-finding by machine learning | Ethical and social trade-offs |

*Table: The line between automated and human decisions*

Many operational decisions are now automated, and IS can itself be a source of competitive advantage (स्पर्धात्मक लाभ). Even so, humans design these systems, set their goals, monitor them and step in when they fail.

> **Example:** In November 2021 the US property firm Zillow shut down its home-buying business, Zillow Offers, after its pricing algorithm repeatedly overpaid for houses in a changing market (Zillow shareholder letter, Q3 2021). The model was powerful, but human judgment was needed to see when the market had shifted.

### Conclusion
IS improves the speed, accuracy and reach of the information available to managers and turns raw data into a sound foundation. Judgment, insight and inventiveness remain the manager's contribution, especially for unstructured, strategic and ethical decisions. So I agree: the best results come when the IS informs and the human decides.

> **मराठीत समजून घ्या:** माहिती प्रणाली आकडे गोळा करून, प्रक्रिया करून व्यवस्थापकासमोर अहवाल ठेवते; पण अंतिम निर्णय माणूसच घेतो. नेहमीचे, ठरावीक निर्णय (उदा. माल किती उरला की पुन्हा मागवायचा) संगणक करू शकतो, पण नवीन बाजारपेठ, विलीनीकरण, संकटकाळ यांसारख्या निर्णयांना अनुभव, अंतःप्रेरणा आणि कल्पकता लागते.
> चुकीची माहिती आत गेली तर चुकीचे उत्तर बाहेर येते (GIGO), म्हणून माणसाने तपासणे आवश्यक. आज AI अनेक निर्णय घेते, तरी त्याचे नियम माणूस ठरवतो आणि जबाबदारीही माणसाचीच.
> साधे उदाहरण: शेतकऱ्याला मोबाइलवर हवामानाचा अंदाज मिळतो (माहिती), पण कधी पेरणी करायची हा निर्णय तो स्वतःच्या अनुभवाने घेतो.
> **परीक्षेत लिहिताना:** (1) "Yes, largely agree" ही भूमिका सुरुवातीला स्पष्ट लिहा. (2) DIKW आकृती, Simon चे मॉडेल आणि DSS ची व्याख्या यांसह मुद्दे द्या. (3) दुसरी बाजू (automation, AI) तक्त्याने मांडून संतुलित निष्कर्ष लिहा.

**Source:** Block 2, Unit 5 (5.4 Simon's model; 5.6 MIS as Decision Assisting Tool); Unit 6 (6.3 Data–Information–Knowledge; 6.7 IS Success and Failure); Unit 7 (7.6 Programmed and Non-programmed Decisions; 7.10 DSS and EIS); Block 4, Unit 14 (14.3 AI).

---

## Q4. What are integrated software applications? Discuss their advantages and business utility.

### Introduction
"Integration" means joining things together. **Integrated software applications (एकात्मिक सॉफ्टवेअर) bring all of a firm's information sources into one framework, so that finance, manufacturing, sales, HR and customer service share the same data.** Reports are then produced automatically instead of being collected from separate divisions.

### Main components

```mermaid
flowchart TD
    E["ERP core - shared database (सामायिक माहितीसाठा)"] --> F["Finance and accounts"]
    E --> M["Manufacturing"]
    E --> H["HR"]
    E --> C["CRM - customers"]
    E --> S["SCM - suppliers"]
    E --> B["BI and PMS - analysis, projects"]
```
*Figure: One shared database serves every function (draw this as a simple box diagram in the exam)*

- **ERP (उद्योगाच्या सर्व संसाधनांचे एकत्रित नियोजन)** – integrates planning, manufacturing, sales, marketing, HR and finance. The term was coined by Gartner around 1990 and is now the umbrella term for total integration.
- **CRM (ग्राहक संबंध व्यवस्थापन)** – all sales and service contacts with customers through web, e-mail, social media and messaging.
- **SCM (पुरवठा साखळी व्यवस्थापन)** – the flow from supplier to manufacturer to wholesaler to retailer to consumer, with the information that travels with the product; aims at lower inventory (साठा) and faster transactions.
- **BPR (व्यवसाय प्रक्रियांची मूलगामी पुनर्रचना)** – radical redesign of workflows, supported by the integrated system.
- **BI and PMS** – analytical tools and project monitoring.

Examples: SAP (Business One, S/4HANA), Oracle EBS, Microsoft Dynamics, NetSuite, Tally, Sage Intacct, Acumatica; open source Odoo, ERPNext and ERP5. Many are offered on the cloud.

**Illustration:** A customer orders online. The system passes the order to the plant, orders raw materials based on stock levels, updates supplier and inventory accounts, and informs the customer of order status and payment – all without re-entering data.

### Advantages
1. **Single source of truth (एकच खात्रीशीर माहितीस्रोत)** – the same data for everyone; no duplicate entry.
2. **Real-time information (तत्काळ माहिती)** – faster, better decisions.
3. **Lower costs and paperwork** – BPR removes non-value-adding steps.
4. **Better use of the 4 Ms** – materials, machines, men and money planned for best service at lowest cost.
5. **Transparency and control (पारदर्शकता)** – a holistic view of all activities.
6. **Better customer service** – order tracking and quick response through CRM.
7. **Supply chain efficiency** – less inventory, real-time data exchange with suppliers.
8. **Scalability (गरजेनुसार वाढवता येणे) and cloud delivery** – no in-house servers needed.
9. **Standard best practices** – packaged modules carry proven processes.

### Business utility
- **Survival and growth** – firms must integrate to compete with low overheads (अप्रत्यक्ष खर्च).
- **E-business evolution** – from a website (1st generation) to an online shop (2nd), to CRM and SCM linking partners (3rd), to running the whole company on web-based ERP, BPR and PMS (4th).
- **Sector use** – manufacturing, banking, hospitals, education and government.
- **Analytics and project control** – BI for forecasting; PMS for tasks, costs and deadlines.

### Implementation issues
- Proper planning with documented As-Is and To-Be processes.
- Process owners involved from start to acceptance.
- Vendor chosen through a full RFQ/RFP; careful customisation, since a small mistake can halt the business.

> **Example:** In 1999 the US chocolate maker Hershey went live on a new ERP, CRM and SCM system in a rush before the Halloween season; order-processing problems meant it could not deliver millions of dollars of confirmed orders (widely reported case, Hershey 1999 annual report). In India, small traders use integrated packages such as Tally, where one sales entry updates stock, accounts and GST returns together.

### Conclusion
Integrated software applications turn separate departments into one information system with shared, real-time data. They cut costs, improve control and customer service, and support growth. Their benefits come only with careful planning, user involvement and disciplined implementation.

> **मराठीत समजून घ्या:** एकात्मिक सॉफ्टवेअर म्हणजे कंपनीचे सगळे विभाग – हिशोब, उत्पादन, विक्री, कर्मचारी – एकाच संगणक प्रणालीवर आणि एकाच माहितीसाठ्यावर चालणे. ERP हा मुख्य भाग; CRM ग्राहकांसाठी, SCM पुरवठादारांसाठी.
> फायदे: एकदाच नोंद, सर्वांना तीच माहिती, तत्काळ अहवाल, कमी कागदपत्रे, कमी साठा आणि चांगली ग्राहकसेवा. पण घाईने राबवले तर व्यवसायच ठप्प होऊ शकतो (Hershey उदाहरण).
> साधे उदाहरण: किराणा दुकानात बिलिंग सॉफ्टवेअरमध्ये विक्रीची एक नोंद केली की साठा कमी होतो, हिशोब वाढतो आणि GST चा हिशोबही आपोआप तयार होतो.
> **परीक्षेत लिहिताना:** (1) व्याख्या आणि ERP-CRM-SCM-BPR ची आकृती द्या. (2) नऊ फायदे आणि व्यावसायिक उपयोग (चार पिढ्या) मुद्देसूद लिहा. (3) अंमलबजावणीच्या अडचणी आणि Hershey/Tally उदाहरण देऊन निष्कर्ष लिहा.

**Source:** Block 2, Unit 8 (8.3 Integrated Software Applications; 8.4 Advantages and Business Utility; 8.5 Issues in Implementing).

---

## Q5. Explain the different phases of system development life cycle. Discuss the importance of each step.

### Introduction
**The Systems Development Life Cycle (प्रणाली विकासाचे जीवनचक्र) is a step-by-step method for building an information system, from the first idea to its daily use.** It is the oldest and still most widely used method for medium and large systems. Like a living organism, a system has a beginning, a middle and an end. SDLC keeps the project under control (नियंत्रण) and makes sure the final system meets requirements. The traditional view has four steps; the "waterfall" view in the unit has seven phases, each producing deliverables (ठरलेले फलित) for the next.

```mermaid
flowchart TD
    A["1. Identification and selection"] --> B["2. Initiation and planning"]
    B --> C["3. Analysis"]
    C --> D["4. Logical design"]
    D --> E["5. Physical design"]
    E --> F["6. Implementation"]
    F --> G["7. Operation and maintenance"]
    G -->|"New need"| A
```
*Figure: The seven-phase waterfall SDLC (draw this as a simple box diagram in the exam)*

### Phases and their importance

**1. Project identification and selection (प्रकल्पाची ओळख व निवड)**
- *What happens:* users or planners see the need for a new system; requests from problems, new tasks or IT opportunities are prioritised in an IS plan.
- *Why it matters:* money goes only to projects that fit organisational goals.

**2. Project initiation and planning (नियोजन)**
- *What happens:* the problem is studied and the scope (व्याप्ती) fixed; a baseline project plan, cost-benefit analysis (खर्च-लाभ विश्लेषण) and make-or-buy decision; management approval.
- *Why it matters:* a clear scope prevents scope creep, cost overruns and delays.

**3. Analysis (विश्लेषण)**
- *What happens:* requirements are collected through documents, observation, questionnaires and interviews; the current system is studied; a feasibility study (व्यवहार्यता अभ्यास) – technical, economic, organisational – is done; output is the System Requirement Specification (SRS).
- *Why it matters:* most failures trace back to wrong requirements, and errors are cheapest to fix here.

**4. Logical design (तार्किक आराखडा)**
- *What happens:* describes **what** the system will do – inputs, outputs, processing, data models and controls – using DFDs and flowcharts.
- *Why it matters:* the design is checked against business needs before money is spent on technology.

**5. Physical design (प्रत्यक्ष आराखडा)**
- *What happens:* decides **how** it will be built – hardware, software, language, database, network, screens and manual procedures – broken into modules for programmers.
- *Why it matters:* builders get exact specifications; hardware and software purchases are finalised.

**6. Implementation (अंमलबजावणी)**
- *What happens:* coding; unit, system and acceptance testing (वापरकर्त्यांची स्वीकृती चाचणी); training and documentation; conversion (जुन्या प्रणालीतून नव्यात जाणे) by parallel, direct cutover, pilot or phased method; post-implementation audit.
- *Why it matters:* testing and training prevent costly errors and user rejection; data conversion is often the longest activity.

**7. Operation and maintenance (देखभाल)**
- *What happens:* daily operation and support, backups, tuning; maintenance is corrective (चुका दुरुस्त करणे), adaptive (नव्या नियमांनुसार बदल, e.g., a DA rate change) or perfective (सुधारणा).
- *Why it matters:* the longest phase; it keeps the system useful. When maintenance becomes too costly, the cycle starts again.

| Conversion method | Cost | Risk |
|---|---|---|
| Parallel | High | Lowest |
| Direct cutover | Low | Highest |
| Pilot | Medium | Low |
| Phased | Medium | Medium |

*Table: Choosing a conversion strategy*

> **Example (illustrative):** A district co-operative bank moving to core banking would: list the need (1), fix the budget and scope (2), interview clerks and managers for requirements (3), design screens and reports (4–5), run old and new systems in parallel for a month while training staff (6), and keep updating the software for new RBI rules (7).

### Overall importance
- Each phase's output is the next phase's input; formal sign-offs give control.
- Users are involved in feasibility, requirements, testing, training and conversion, so the system fits their work.
- **Limitation:** the traditional SDLC is long and rigid; newer variants use iteration (spiral) and parallel phases.

### Conclusion
The SDLC breaks a large, risky project into seven manageable steps, each with clear outputs and checks. Every step matters: a weak early step leads to costly errors later. Used with user involvement and some flexibility, it delivers systems that are on time, within budget and actually used.

> **मराठीत समजून घ्या:** SDLC म्हणजे नवीन संगणक प्रणाली तयार करण्याच्या सात पायऱ्या: गरज ओळखणे, नियोजन (खर्च-लाभ, व्याप्ती), विश्लेषण (वापरकर्त्यांची गरज लिहून काढणे), तार्किक आराखडा (प्रणाली "काय" करेल), प्रत्यक्ष आराखडा (ती "कशी" बनेल), अंमलबजावणी (कोडिंग, चाचणी, प्रशिक्षण, जुन्यातून नव्यात जाणे) आणि देखभाल.
> प्रत्येक पायरीचे महत्त्व: सुरुवातीला झालेली चूक नंतर सुधारायला खूप महाग पडते; म्हणून प्रत्येक टप्प्यावर तपासणी व मंजुरी घेतात.
> साधे उदाहरण: घर बांधताना – गरज ठरवणे, बजेट, कुटुंबाच्या गरजा, नकाशा, बांधकामाचे साहित्य, प्रत्यक्ष बांधकाम आणि नंतर दुरुस्ती-देखभाल.
> **परीक्षेत लिहिताना:** (1) व्याख्या आणि सात टप्प्यांची आकृती आधी द्या. (2) प्रत्येक टप्प्यात "What happens" आणि "Why it matters" असे दोन भाग लिहा. (3) conversion चे चार प्रकार आणि मर्यादा लिहून निष्कर्ष द्या.

**Source:** Block 3, Unit 10 (10.4 Systems Development Life Cycle; 10.5.1–10.5.7 Phases of SDLC; Table 10.1).

---

## Q6. What do you understand by 'data' and 'information'? What do you understand by DBMS? Describe its components.

### Introduction
Every business decision starts from facts. **Data are raw facts; information is data put into a meaningful context for a decision-maker.** A Database Management System (DBMS) is the software that stores such data safely and gives it to authorised users when they need it.

### Data and information
- **Data (कच्ची माहिती / आकडे)** – raw facts (numbers, text, codes) with no meaning attached, e.g., "1234 5000.00 2345 7000.00".
- **Information (अर्थपूर्ण माहिती)** – "data that have been put into a meaningful and useful context and communicated to a recipient who uses it to make decisions". It reduces uncertainty, e.g., *Account No. 1234 – ₹5,000 withdrawn today … Total ₹24,500*; the bank manager uses the total to decide how much cash to hold.

**Data** → processing (classify, sort, calculate, summarise) → **information** → knowledge → wisdom (DIKW).

**Qualities of good information:** accurate (avoid GIGO), complete, economical, flexible, reliable and verifiable (पडताळणीयोग्य), relevant (संबंधित), simple, timely (वेळेवर), accessible to authorised users and secure.

| Data | Information |
|---|---|
| Raw, unorganised facts | Processed, organised data |
| No context or meaning by itself | Meaningful in context |
| Input to processing | Output of processing |
| Not directly useful for decisions | Directly supports decisions |
| e.g., individual sales slips | e.g., monthly sales by region |

*Table: Data vs information*

### DBMS
A **DBMS (माहितीसाठा व्यवस्थापन प्रणाली)** is software that creates, accesses, monitors, stores and modifies a database.
- It makes data available to all authorised users, reduces redundancy (एकच माहिती पुन्हा पुन्हा साठवणे) and enforces security at different levels.
- **Data independence (माहितीची साठवण-पद्धतीपासून स्वतंत्रता)** – users get data without knowing how it is physically stored, like ordering from a restaurant menu without seeing the kitchen.
- Examples: Oracle, SQL Server, MySQL, Microsoft Access.

### Components of a DBMS

```mermaid
flowchart TD
    U["Users and programs"] --> Q["Query processor"]
    U --> P["DML pre-compiler"]
    U --> L["DDL compiler"]
    Q --> DM["Data manager (मुख्य व्यवस्थापक)"]
    P --> DM
    L --> DD["Data dictionary - metadata"]
    DM --> FM["File manager"]
    DM --> DD
    FM --> DK["Disk manager"]
    DK --> DB["Stored database"]
```
*Figure: How a query flows through the DBMS components (draw this as a simple box diagram in the exam)*

1. **DML pre-compiler** – converts Data Manipulation Language statements inside an application program into normal procedure calls; works with the query processor.
2. **DDL compiler** – converts Data Definition Language statements (table definitions) into metadata (माहितीविषयी माहिती) tables.
3. **File manager (फाइल व्यवस्थापक)** – manages file structure and disk space; finds the block holding the record.
4. **Disk manager** – part of the operating system; does the physical input/output.
5. **Data (database) manager** – the core link between stored data and user queries; handles storage, retrieval and update; enforces integrity constraints (सचोटीचे नियम), e.g., a joining date cannot be before the date of birth; blocks unauthorised access.
6. **Query processor (प्रश्न-प्रक्रियक)** – translates queries (e.g., SQL) into a form the data manager can execute.
7. **Data dictionary (माहिती-कोश)** – descriptions of tables and attributes, which programs use which tables, and user authorisations; helps the DBA design and maintain the database.

**Other elements:** users – end users, application programmers and the **Database Administrator (माहितीसाठा प्रशासक)** – the stored database and the hardware.

> **Data point:** UIDAI's Aadhaar database holds over 130 crore Aadhaar numbers (UIDAI, 2024) and answers crores of authentication requests every month – only possible with a well-designed DBMS that controls access and keeps data consistent.

### Conclusion
Data are raw facts; information is what managers act on. A DBMS stores data once, protects it and delivers it in useful form through components such as the query processor, data manager and data dictionary. Good data management is therefore the base of every management information system.

> **मराठीत समजून घ्या:** डेटा म्हणजे कच्चे आकडे (उदा. खाते क्रमांक व रक्कम), आणि त्यांची मांडणी करून निर्णयासाठी उपयोगी केले की ती माहिती होते (उदा. आज एकूण किती पैसे काढले). चांगली माहिती अचूक, पूर्ण, वेळेवर आणि संबंधित असावी.
> DBMS हे सॉफ्टवेअर माहितीसाठा तयार करते, सुरक्षित ठेवते आणि अधिकृत लोकांना देते. त्याचे घटक: DML व DDL कंपायलर, फाइल व डिस्क व्यवस्थापक, डेटा व्यवस्थापक (मुख्य), प्रश्न-प्रक्रियक आणि डेटा डिक्शनरी (माहितीविषयी माहिती). प्रशासक (DBA) हे सर्व सांभाळतो.
> साधे उदाहरण: ग्रंथालयात पुस्तके (डेटा) कपाटात असतात, कॅटलॉग (डेटा डिक्शनरी) सांगतो कुठे काय आहे, आणि ग्रंथपाल (DBMS) फक्त सभासदांना पुस्तक देतो.
> **परीक्षेत लिहिताना:** (1) डेटा व माहितीची व्याख्या, उदाहरण आणि फरकाचा तक्ता द्या. (2) DBMS ची व्याख्या आणि data independence समजावा. (3) सात घटक आकृतीसह लिहून निष्कर्ष द्या.

**Source:** Block 2, Unit 6 (6.3 Data–Information–Knowledge); Unit 7 (7.3 Information from Data); Block 4, Unit 12 (12.5 DBMS and its Components; 12.9 DBA).

---

## Q7. Write short notes on the following:

### (a) Blockchain
**Blockchain is a distributed database or digital ledger (डिजिटल खातेवही) shared among the nodes of a peer-to-peer network; it is also called Distributed Ledger Technology (वितरित खातेवही तंत्रज्ञान).**

```mermaid
flowchart LR
    A["Transaction entered"] --> B["Broadcast to network"]
    B --> C["Network validates (पडताळणी)"]
    C --> D["Grouped into a block"]
    D --> E["Block chained to earlier blocks"]
    E --> F["Transaction complete"]
```
*Figure: Six steps in a blockchain transaction (draw this as a simple box diagram in the exam)*

- **Storage** – transactions are grouped into blocks with encrypted data, a digital key and a timestamp. A full block is closed and linked to the previous one, forming an irreversible (बदलता न येणारी) chain: records can be added and seen, not edited.
- **Security** – each transaction is authorised by the owner's digital signature (डिजिटल स्वाक्षरी) using a public–private key pair; every node has a copy, so there is no single point of failure and no need for a trusted middleman.
- **Applications** – cryptocurrency, supply-chain traceability, trade finance, cross-border payments, land records, smart contracts; IBM is a major provider.
- **Benefits / issues** – transparency, immutability, decentralisation (विकेंद्रीकरण); but energy use, scalability and regulation are concerns.

> **Example:** In a 2018 pilot with IBM Food Trust, Walmart cut the time to trace the farm source of sliced mangoes from about 7 days to 2.2 seconds (Walmart / IBM, 2018).

**Takeaway:** Blockchain builds trust without a middleman, which is why it reaches far beyond cryptocurrency.

> **मराठीत समजून घ्या:** ब्लॉकचेन म्हणजे सगळ्यांकडे एकसारखी प्रत असलेली डिजिटल खातेवही. व्यवहार "ब्लॉक"मध्ये जमा होतात आणि प्रत्येक ब्लॉक आधीच्या ब्लॉकला साखळीसारखा जोडला जातो, त्यामुळे जुनी नोंद कोणी बदलू शकत नाही. मध्ये बँकेसारख्या मध्यस्थाची गरज नाही.
> साधे उदाहरण: गावातील प्रत्येक घरात जमिनीच्या व्यवहारांची एकच वही असेल तर एकट्याने खोटी नोंद करणे शक्य नाही.
> **परीक्षेत लिहिताना:** (1) व्याख्या (DLT) आणि सहा पायऱ्यांची आकृती द्या. (2) सुरक्षा, उपयोग, फायदे-अडचणी मुद्देसूद लिहा. (3) Walmart उदाहरण देऊन एक-ओळीचा निष्कर्ष लिहा.

**Source:** Block 4, Unit 15 (15.7 Blockchain Technology and Cryptocurrency).

### (b) Cryptocurrency
**Cryptocurrency (आभासी / क्रिप्टो चलन) is a digital currency used on blockchains; it exists only as entries in an online ledger and has no physical form.** It uses cryptography (गुप्तलेखन तंत्र) to secure peer-to-peer transfers without banks or a central regulator, and is held in digital wallets.

| Point | Details |
|---|---|
| Creation | Mining (खाणकाम – संगणकाने कठीण गणिते सोडवणे) under proof-of-work, or buying from exchanges |
| Examples | Bitcoin (2009, the first), Litecoin (2011), Ripple (2012), Ethereum (2015); others are called altcoins |
| Advantages | Fast, low-cost cross-border transfers; no minimum or maximum amount; transparent ledger |
| Risks | Price volatility (किमतीतील मोठे चढ-उतार); not legal tender (कायदेशीर चलन नाही); fraud and money laundering; lost keys mean lost funds |

*Table: Cryptocurrency at a glance*

> **Data point:** From April 2022, India taxes gains on virtual digital assets at a flat 30%, with 1% TDS on transfers (Finance Act, 2022), while crypto is not legal tender.

**Takeaway:** Cryptocurrency shows the power of blockchain, but high risk and regulatory uncertainty (नियामक अनिश्चितता) make it a speculative asset, not money.

> **मराठीत समजून घ्या:** क्रिप्टो चलन म्हणजे फक्त संगणकावर अस्तित्वात असलेले पैसे – नाणी किंवा नोटा नाहीत. ते ब्लॉकचेनवर चालते, बँकेशिवाय थेट एकमेकांना पाठवता येते आणि "वॉलेट"मध्ये ठेवले जाते. बिटकॉइन (2009) हे पहिले. भारतात त्यावरील नफ्यावर 30% कर आहे, पण ते कायदेशीर चलन नाही.
> साधे उदाहरण: सोन्यासारखे भाव रोज खूप वर-खाली होतात, आणि चावी (पासवर्ड) हरवली तर पैसे कायमचे गेले.
> **परीक्षेत लिहिताना:** (1) व्याख्या आणि mining लिहा. (2) उदाहरणे, फायदे व धोके तक्त्यात द्या. (3) भारतातील 30% कर नियम लिहून संपवा.

**Source:** Block 4, Unit 15 (15.7 Blockchain Technology and Cryptocurrency).

### (c) Algo trading
**Algorithmic trading (संगणकीय नियमांवर आधारित स्वयंचलित व्यापार) uses computer programs that follow pre-defined rules for timing, price and quantity to place buy and sell orders automatically**, often faster than any human. High-frequency trading (अतिवेगवान व्यापार) is an extreme form.

```mermaid
flowchart LR
    A["Code a strategy"] --> B["Back-test on past data (भूतकाळातील माहितीवर चाचणी)"]
    B --> C["Connect to exchange via broker API"]
    C --> D["Live trading with risk limits"]
    D -->|"Monitor and refine"| A
```
*Figure: Life cycle of an algo strategy (draw this as a simple box diagram in the exam)*

- **Strategy example** – buy when the 50-day moving average (चल सरासरी) crosses above the 200-day average.
- **Common strategies** – trend-following, arbitrage (दोन बाजारांतील किमतीचा फरक साधणे), index rebalancing, VWAP/TWAP execution, market making, statistical and machine-learning models.
- **Advantages** – speed, accuracy, best-price execution, lower costs, no emotional bias, more liquidity (तरलता).
- **Risks** – technical glitches, runaway orders, flash crashes, over-fitted models, unequal access to speed, systemic risk (संपूर्ण व्यवस्थेला धोका). SEBI therefore sets approval, audit and risk-control rules.
- **Link to the course** – the AI unit lists algorithmic trading among AI uses in finance; it is a programmed decision executed automatically.

> **Example:** On 6 May 2010, US stock indices plunged and recovered within minutes – the Dow fell nearly 1,000 points intraday – in the "Flash Crash", in which automated selling and high-frequency trading played a major role (SEC–CFTC report, 2010).

**Takeaway:** Algo trading makes markets faster and cheaper, but needs strong controls because a coding error can move a whole market in seconds.

> **मराठीत समजून घ्या:** अल्गो ट्रेडिंग म्हणजे माणसाऐवजी संगणक ठरवलेल्या नियमांनुसार शेअर्स आपोआप खरेदी-विक्री करतो – उदा. 50 दिवसांची सरासरी 200 दिवसांच्या सरासरीच्या वर गेली की खरेदी. आधी जुन्या आकड्यांवर चाचणी (back-test) करतात.
> फायदे: वेग, अचूकता, भावनांचा प्रभाव नाही. धोके: तांत्रिक बिघाड, क्षणात बाजार कोसळणे (2010 Flash Crash). म्हणून SEBI नियम घालते.
> साधे उदाहरण: शेतकऱ्याने व्यापाऱ्याला सांगून ठेवले "भाव ₹30 किलोच्या वर गेला की लगेच कांदा विक; खाली गेला तर थांब" – तसेच संगणक नियम पाळतो.
> **परीक्षेत लिहिताना:** (1) व्याख्या आणि HFT उल्लेख करा. (2) काम करण्याच्या पायऱ्यांची आकृती, धोरणे, फायदे व धोके लिहा. (3) SEBI नियंत्रण आणि Flash Crash उदाहरण देऊन संपवा.

**Source:** Block 4, Unit 14 (14.3.3 Applications of AI – AI in Finance); Unit 15 (15.8 Machine Learning). The detailed mechanics above go beyond the IGNOU text and are general knowledge.
