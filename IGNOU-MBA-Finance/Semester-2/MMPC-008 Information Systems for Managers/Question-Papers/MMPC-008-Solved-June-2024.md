# MMPC-008: Information Systems for Managers
## Solved Question Paper – Term-End Examination, June 2024

**Programme:** MBA / MBA (HCHM) / MBA (LSCM) / MBA (CM)
**Time:** 3 Hours | **Maximum Marks:** 100

**Note:** (i) This paper contains seven questions. (ii) Attempt any five questions. (iii) All questions carry equal marks (20 each).

> All seven questions, including all five short-note options in Q7, are answered below.

---

## Q1. "System software and application software are computer programs." Distinguish between application software and system software.

### Introduction
**Software** is the set of programs that tell the hardware what to do. A program is a sequence of instructions the computer can interpret and execute. Software is stored on disk and loaded into RAM when run. Programs permanently stored in ROM are called **firmware**. Both system software and application software are programs, but they serve different purposes.

### System software
System software coordinates the parts of the computer system and **mediates between application software and hardware**. It consists of:
1. **Operating system:** manages hardware, memory, processes, files, security and the user interface. Examples: Windows, Linux, macOS, Android.
2. **Language translators:** convert programs into machine language.
   - **Assemblers** translate assembly language into machine code.
   - **Compilers** translate a whole program into object code.
   - **Interpreters** translate and execute line by line.
3. **Utility programs:** routine support tasks such as antivirus, disk checking and repair, compression, backup, copying and diagnostics. Examples: Norton Utilities, SeaTools.
4. **Device drivers, system libraries, configuration files, debuggers and file-management tools.**

System software is installed along with the OS and updated through tools like "Windows Update". It runs in the background and is sometimes called **low-level software**.

### Application software
Application software is a complete, self-contained program that performs a **specific function directly for the user**. It may take the form of:
- a single program, e.g. an image viewer;
- a **package**, e.g. a spreadsheet;
- a **suite** with a common interface and shared data, e.g. Microsoft Office, where a spreadsheet can be embedded in a document;
- a larger system serving many applications.

**Examples:**
- word processing: MS Word, Google Docs;
- spreadsheets: Excel, Google Sheets;
- graphics: Photoshop, CorelDRAW;
- desktop publishing: InDesign, Publisher;
- social media: WhatsApp, LinkedIn;
- virtual conferencing: Zoom, Google Meet, Webex;
- business applications: ERP, CRM, SCM, PMS;
- web browsers and media players.

Application software may be developed in-house, contracted out, bought off the shelf, or bought and customised.

### Differences
| Basis | System software | Application software |
|---|---|---|
| Purpose | Operates and controls the computer; provides a platform for applications | Performs specific user tasks |
| Installation | Installed with the operating system | Installed as per user requirement |
| User interaction | Generally not used directly; runs in background | Users interact with it directly |
| Dependency | Can run independently of applications | Cannot run without system software |
| Number | A computer usually needs one OS (one set of system software) | Many applications can be installed at once |
| Level | Low-level; close to hardware | High-level; close to user |
| Development | Written in low-level/system languages (C, assembly); needs hardware knowledge | Written in high-level languages (Java, Python, VB.NET etc.) |
| Running time | Runs from boot to shutdown | Runs when the user opens it |
| Examples | OS, compilers, interpreters, assemblers, drivers, utilities | MS Office, browsers, Tally, SAP, WhatsApp, games |

### Conclusion
System software is the foundation that makes the hardware usable. Application software is built on it to deliver business value. Managers deal mainly with application decisions (buy, build or customise), but these depend on choosing a compatible system-software platform.

**Source:** Block 1, Unit 3 (3.1 Introduction; 3.3 System Software; 3.4 Application Software; 3.5 Difference between Application Software and System Software; 3.7 Acquiring Application Software).

---

## Q2. "Managerial decisions are classified into programmed and non-programmed categories." Explain both the decisions in brief.

### Introduction
Herbert Simon described decision making in three phases: **intelligence** (finding problems and opportunities), **design** (developing alternatives) and **choice** (selecting a course of action). He also classified decisions by how far they can be reduced to rules. In some situations analytical methods work; in others intuition and judgment are needed.

### Programmed (structured) decisions
- **Meaning:** Routine, repetitive decisions with a clear structure. They can be expressed as an **algorithm**: step-by-step, unambiguous instructions that lead to the best answer. They can therefore be coded as a computer program and **automated**.
- **Characteristics:**
  - well-defined problem;
  - known decision rules, formulas or optimisation models, using large amounts of formal data;
  - repetitive, frequent and short-term;
  - mostly taken at **operational and lower-middle levels**;
  - information needs can be specified in advance, so information support is easy to design.
- **Examples:**
  - optimal product mix and minimum-cost production schedule (linear programming);
  - sequencing machines to minimise mean flow time;
  - reorder levels and economic order quantity;
  - process control limits;
  - payroll and billing calculations;
  - credit approval within set limits.
- **Information systems used:**
  - **TPS and MIS**, which produce scheduled and exception reports;
  - operations research and optimisation models;
  - expert systems;
  - fully automated systems.

### Non-programmed (unstructured) decisions
- **Meaning:** Novel, complex, one-time decisions for which there is no established procedure. The problem itself may be poorly defined, and no algorithm guarantees an optimal answer.
- **Characteristics:**
  - uncertain or incomplete information, much of it external and qualitative;
  - rely on **judgment, intuition, creativity and experience**;
  - solved through **heuristics** (rules of thumb), which give good or near-optimal solutions without guaranteeing optimality. For many complex optimisation problems no efficient optimal algorithm is known, so heuristics are necessary;
  - long-term impact;
  - mostly taken by **top management**.
- **Examples:**
  - entering a new market;
  - mergers and acquisitions;
  - launching a new product;
  - responding to a crisis;
  - large capital investments;
  - choosing a strategic IT platform.
- **Information systems used:**
  - **Decision Support Systems** (what-if analysis, goal seeking, simulation);
  - Group DSS;
  - Executive Information Systems with drill-down and external data;
  - AI tools.

  These **support, not replace**, the decision maker.

### Comparison
| Basis | Programmed | Non-programmed |
|---|---|---|
| Nature | Routine, repetitive | Novel, unique |
| Structure | Well-structured | Unstructured / semi-structured |
| Method | Algorithms, rules, procedures, OR models | Heuristics, judgment, intuition |
| Level | Operational/middle | Top management |
| Information | Internal, detailed, predictable | External + internal, summarised, ad hoc |
| Time horizon | Short-term | Long-term, strategic |
| IS support | TPS, MIS, expert systems | DSS, GDSS, EIS |
| Example | Reorder point for inventory | Opening a plant abroad |

### Semi-structured decisions
Many decisions fall in between. Part of the problem can be modelled and part needs judgment, e.g. budget allocation or sales forecasting. These are the main target of DSS.

### Importance for IS design
IS designers must keep this distinction in mind:
- programmed decisions can be automated, freeing managers' time;
- non-programmed decisions need flexible, interactive and presentation-rich support.

Simon's prediction that more decisions would become programmable has largely come true, as many DSS now automate decisions such as reorder levels.

**Source:** Block 2, Unit 7 (7.6 Programmed and Non-programmed Decisions; 7.10.1 Decision Making Process); Unit 5 (5.4 Simon's Model; 5.6 MIS as Decision Assisting Tool).

---

## Q3. What do you understand by outsourcing information systems? Explain advantages and disadvantages of outsourcing.

### Meaning
**Outsourcing** of information systems means handing over an organisation's computer centre operations, telecommunication networks, or applications development and maintenance to **external vendors** who specialise in these services, instead of using internal resources.
- **Not new:** As early as 1963, Perot's Electronic Data Systems (EDS) handled data processing for Frito-Lay and Blue Cross. Programming, mainframe operation, time-sharing and packaged software have been outsourced since the 1960s.
- **Why it has grown:** IT has become a large share of capital spending in big firms (the unit cites about half). Managers treat IT as an investment and look for ways to control its cost.
- **Modern forms:**
  - Business Process Outsourcing (BPO);
  - offshore IT services (a major industry in India);
  - **cloud services**: IaaS, PaaS and SaaS.

### Advantages
1. **Economy:** Vendors are specialists and enjoy **economies of scale**, since the same knowledge, skills and capacity serve many clients. They deliver the same service for less money than an internal department.
2. **Service quality:** Vendors lose clients if service is poor, so the firm has **more leverage** over a vendor than over its own staff. It can get better service for the same or lower cost.
3. **Predictability:** A fixed-price contract for a specified service level reduces cost uncertainty.
4. **Flexibility:** Business growth can be accommodated without major changes to in-house infrastructure. Capacity and cost can be adjusted to changing needs.
5. **Making fixed costs variable:** Pricing per unit of work (e.g. per payroll cheque processed) means firms pay only for what they use. They avoid an under-used computer centre in off-peak periods.
6. **Freeing human and financial resources:**
   - Scarce talent can focus on higher-value, core work instead of "running a technology factory".
   - Some deals include selling the firm's IT assets to the vendor for cash.
7. **Access to new technology and skills:** This helps when internal staff cannot keep pace with technological change, or when the firm wants to modernise its architecture quickly.

### Disadvantages
1. **Loss of control:**
   - The firm may have to accept whatever technology, service and fees the vendor imposes.
   - If the vendor becomes the only option, costs may rise and the firm loses control over its technological direction.
2. **Vulnerability of strategic information:** Trade secrets and proprietary information may leak to competitors. This is especially harmful for applications that give competitive advantage.
3. **Dependency:** The firm depends on the vendor's viability. Financial trouble or deteriorating service at the vendor creates severe problems for the client.
4. **Loss of in-house know-how:** Future innovation may suffer if internal IT skills wither.
5. **Hidden costs:** Contract management, transition, monitoring and renegotiation.
6. **Communication and cultural issues:** Especially with offshore vendors.

### When to outsource
- Applications that offer **little competitive advantage**, such as payroll or cafeteria accounting. Critical, high-reward systems such as airline reservations or plant scheduling should stay in-house.
- When **uninterrupted service is not critical**, e.g. employee insurance claims.
- When outsourcing does **not strip the company of the technical know-how** it needs for future innovation.
- When existing IS capabilities are **limited, ineffective or technically inferior**.

### Managing outsourcing
- Divide IS activities into parts and outsource the non-critical ones. Keep mission-critical applications, key people and **technology strategy** in-house.
- Build a trusting partnership.
- Define performance measures (response time, volumes, security, disaster recovery and backup).
- Write flexible contracts.
- Manage the vendor as actively as an internal IS department.

**Source:** Block 3, Unit 9 (9.6 Outsourcing Information Systems; 9.6.1 Advantages and Disadvantages; 9.6.2 When to Use Outsourcing).

---

## Q4. Explain the concept of data warehousing. Also, describe the various characteristics of a data warehouse.

### Concept
Operational (transaction) databases support day-to-day processing. They hold current, detailed, frequently updated data organised around processes. Managers making strategic decisions need **integrated, historical, subject-wise data** drawn from across the organisation and from outside. A **data warehouse** meets this need.

**Definition (Bill Inmon, "father of data warehousing"):** "A data warehouse is a **subject-oriented, integrated, time-variant, non-volatile** collection of data in support of management's decisions."

**Data warehousing** is the overall process of:
- extracting data from operational and external sources;
- cleaning and transforming it;
- loading it into the warehouse;
- managing it;
- making it available to query, reporting, OLAP and data-mining tools.

### Architecture
- **Load manager:** Extracts data from operational databases, archives and **external sources** (e.g. weather data for a gas utility's demand forecasting, financial indicators), transforms it and loads it.
- **Warehouse manager:**
  - manages detailed and **summary** data and **metadata** (data about data);
  - creates aggregations and indexes;
  - backs up and archives data.
- **Query manager:** Directs user queries to the right data. Users include analysts using query and reporting tools, **OLAP** tools and **data miners**.
- **Data marts:** Subject-specific subsets for departments.
- **Schema:** A **star or snowflake schema**, with fact tables in the centre and dimension tables around them.

### Characteristics
1. **Subject-oriented:**
   - Data is organised around **subjects** of business interest (sales, customers, products, regions, promotions, finance) rather than around processes such as invoicing or payments.
   - Example: sales can be viewed by product, division, manager or region.
2. **Integrated:**
   - Data from many diverse sources and formats is consolidated into one **unified view** with common definitions.
   - Inconsistencies are resolved, e.g. telephone numbers stored as 033-29-70701 vs 0332970701, conditions coded T/F vs 0/1 vs Y/N, or sales in thousands vs millions.
   - This effort is time-consuming but gives an organisation-wide picture.
3. **Time-variant:**
   - Data is stored with a historical perspective and a **time dimension** (e.g. 5–10 years), allowing trend analysis and comparisons over time.
   - Operational data, by contrast, shows only the current position.
   - The warehouse may even include projected data generated by models.
4. **Non-volatile:**
   - Once loaded, data is **not changed or deleted** by routine transactions; new data is only **added** periodically.
   - The environment is therefore relatively static, and the warehouse keeps growing to multi-gigabyte or terabyte size.
   - Old data may be purged or archived after a policy period, e.g. 10 years.
5. **Summarised as well as detailed:** It holds detailed and aggregated (rolled-up) data, defined by concept hierarchies, for fast analysis.
6. **Supports decision making, not transactions:** It is optimised for complex, ad hoc, read-mostly queries by managers and analysts, not for high-volume updates.
7. **Metadata-driven:** Metadata describes sources, transformations, structures and summaries, much as a data dictionary does for a database.
8. **Large and scalable:** Needs strong DBMS and multiprocessor hardware.

### Operational database vs data warehouse
| Characteristic | Operational DB | Data warehouse |
|---|---|---|
| Purpose | Run daily transactions | Support management decisions |
| Orientation | Process/function | Subject |
| Data | Current, detailed | Historical, detailed + summarised |
| Updates | Frequent, fluid | Periodic additions; read-only |
| Integration | Same data may be represented differently | Unified definitions |
| Users | Clerks, operational staff | Managers, analysts |

### Benefits
- single version of the truth;
- historical trend analysis;
- faster, better strategic decisions;
- a basis for OLAP, data mining and BI;
- recognition of strategic opportunities.

**Source:** Block 4, Unit 13 (13.3 Operational and Informational Databases; 13.4 The Data Warehouse – Figure 13.1, Table 13.2, Figure 13.2; 13.5 Schema; 13.6 Metadata); Unit 12 (12.10 Database and Data Warehousing).

---

## Q5. What is meant by the term information system? Explain the various types of information system.

### Information system
A **system** is a set of interrelated components working together towards a goal. It takes inputs, processes them and produces outputs, with feedback and control.

An **information system (IS)** is an organised combination of **people, hardware, software, data and networks**. It performs **input, processing, output, storage and control** activities that convert data into **information products** used to run operations, support decisions and gain competitive advantage.

Information is "data put into a meaningful and useful context and communicated to a recipient who uses it to make decisions."

### Types of information systems
1. **Transaction Processing System (TPS):**
   - Records the routine transactions needed to conduct business: sales order entry, payroll, shipping records, reservations, banking deposits and withdrawals.
   - Produces scheduled, on-demand and exception reports.
   - Gives immediate feedback and creates the database for all other systems.
   - Used at the operational level.
2. **Office Automation System (OAS):** Tools for individuals to process personal and organisational data, prepare documents and presentations, and perform calculations, e.g. word processors, spreadsheets and presentation software.
3. **Communication systems:** Help people work together by sharing information in many forms: e-mail, voice mail, teleconferencing, virtual meetings, social media and workflow control.
4. **Management Information System (MIS):**
   - Consolidates TPS data into **routine summary and exception reports** on sales, production, finance and so on.
   - Used by middle managers for monitoring and control.
   - Aims to increase operational efficiency. Can be organised by function: marketing, production, finance, HR.
5. **Decision Support System (DSS):**
   - An interactive system with data, models and sophisticated analysis tools (what-if, goal seeking, simulation) for **semi-structured or unstructured problems**.
   - May use external data, e.g. current stock prices.
   - Built with decision makers. It aids the decision and does not make it.
   - **Group DSS** supports group decisions.
6. **Executive Information System (EIS) / Executive Support System:**
   - Easy-to-use systems for senior managers, offering trend analysis, exception reporting, **drill-down**, graphical dashboards, and broad internal and external data.
7. **Workflow system:**
   - A rule-based system that directs, coordinates and monitors an interrelated set of tasks forming a business process, e.g. a bank's loan-sanction process. Also called a document image management system.
   - **Types:** administrative (expense reports, travel requests), ad hoc (sales proposals, strategic plans) and production (mortgage loans, insurance claims).
8. **Execution systems (functional area systems):** Directly support people doing value-adding work, e.g. surgeons planning operations, lawyers finding precedents, engineers maintaining machines.
9. **Expert Systems:**
   - A type of execution system arising from AI.
   - Consist of a knowledge base and an inference engine. They give expert-level advice in a narrow area: diagnosing disease, configuring computers, credit evaluation.
10. **Enterprise Resource Planning (ERP) and other integrated systems:**
    - **ERP:** a set of integrated programs managing all vital business operations of a multi-site, global organisation through a common database. It is a **hybrid** IS.
    - **Related systems:** CRM and SCM extend integration to customers and suppliers.
11. **Knowledge management and business intelligence systems:** Data warehouses, OLAP, data mining and analytics, which turn organisational data into knowledge.

### By management level (Anthony's framework)
| Level | Decisions | Typical IS |
|---|---|---|
| Strategic planning (top) | Unstructured, long-term | EIS, DSS |
| Management control (middle) | Semi-structured | MIS, DSS |
| Operational control (lower) | Structured, routine | TPS, OAS |

Modern systems are often **hybrids** combining features of several categories.

**Source:** Block 1, Unit 1 (1.3 Definitions; 1.4 Types of Information System); Block 3, Unit 9 (9.3 Computer Based Information Systems and its Classification – 9.3.1 to 9.3.7); Block 2, Unit 5 (5.4 Anthony's Framework).

---

## Q6. "To change the sequential execution of a program we need control structures." Explain these control structures in brief.

### Introduction
By default a program executes **sequentially**: the statement written first is executed first. Real problems require choosing between alternatives, repeating steps and jumping out of loops. **Control structures** (control statements) change the normal flow. They fall into three categories:
- **branching or selection statements**;
- **looping or iterative statements**;
- **jump statements**.

Together with plain **sequence**, these are the building blocks of structured programming.

### 1. Branching (selection) statements
These select one statement or group of statements from several, based on a **Boolean condition**.

**(a) If–then–else:** Chooses between two groups.
```
If <Boolean expression>
    S1 statement(s)        ← executed if TRUE
Else
    S2 statement(s)        ← executed if FALSE
```
Example: If marks ≥ 40 then print "Pass" else print "Fail". Simple *if* (no else) and nested *if* are variations.

**(b) Case (switch) statement:** Chooses among **many** groups according to the value of an expression.
```
Case (Expression R)
   Case X : S1
   Case Y : S2
   Case W : S3
   Case Z : S4
   default : Sn
```
If R equals Y, S2 is executed. If R matches none of the values, the default Sn runs. Example: a menu choice or a discount rate by customer category.

### 2. Looping (iterative) statements
These repeat a block of statements, from zero to many times. A loop that never ends is an *infinite loop*; one that stops after a set number of iterations is a *finite loop*.

**(a) For loop:** Used when the number of iterations is **known in advance**.
```
For X = value1 to value2 step value3
    body of loop
End
```
X starts at value1. If it has not passed value2, the body executes and X increases by value3. Example: computing interest for each of 12 months.

**(b) While loop:** Used when the number of iterations is **not known**. The condition is tested **before** each iteration, so the body may execute zero times.
```
While <Boolean expression>
    body (must alter the condition)
End
```

**(c) Repeat–until loop:** The condition is tested **after** the body, so the body executes **at least once**. The loop repeats until the condition becomes true.
```
Repeat
    body (must alter the condition)
Until <Boolean expression>
```
Example: the factorial program, where FACT = FACT × N and N = N − 1 are repeated until N reaches 1.

### 3. Jump statements
- **Goto:** Transfers control to a labelled statement elsewhere in the program. It is discouraged because it makes programs hard to follow.
- **Break:** Terminates the loop immediately.
- **Continue:** Skips the remaining statements of the current iteration and moves to the next iteration.
- **Return:** Exits a function. This is common in most languages.

### Functions and subroutines (modular programming)
Large programs are broken into smaller **functions, subroutines or modules**, each solving part of the problem. Calling a module also transfers control and returns after completion. This makes programs easier to write, test, reuse and maintain.

### Importance
Control structures give programs **decision-making ability** and the power to perform **repetitive tasks tirelessly**, which is the essence of computing. Sequence, selection and iteration together can express any algorithm.

**Source:** Block 3, Unit 11 (11.3 Programming Vocabulary; 11.4 Control Statement or Control Structure).

---

## Q7. Write short notes on any three of the following:

### (a) Computer Aided Decision Making
- **Meaning:**
  - A **Computer-Aided Decision System (CADS)**, also called a **Decision Support System (DSS)**, is an IS that helps a manager make decisions.
  - It is used when a problem is complex and the information needed for the best decision is hard to obtain and use, because of time limits, data volume, data spread over branches, or the need for statistical analysis.
  - It **aids** the decision and does not make it.
- **Components:**
  - a **model** of the real world;
  - a **database** of facts;
  - a **user interface**.
- **Building a CADS:**
  1. The analyst studies the manager's requirements and the existing system, using domain knowledge.
  2. The problem is identified and defined; a complex problem is simplified.
  3. A model is built: scale, mathematical or analog (e.g. blueprints or maps). It contains **uncontrollable variables**, **decision variables** (the manager's alternatives) and **result variables** that depend on the decisions.
  4. Requirements are documented in an SRS using DFDs, flowcharts and ER diagrams.
  5. A **prototype** is built and refined with the manager's feedback.
- **Uses:**
  - **what-if analysis** (changing decision variables to see the effect on results);
  - project risk analysis;
  - trend analysis for executives;
  - exception reports so nothing unusual is missed.
- **Value:** It brings together **human judgment and computerised information**.

**Source:** Block 1, Unit 1 (1.7 Computer Aided Decision Making).

### (b) Business Process Re-engineering
- **Meaning:** The **fundamental rethinking and radical redesign** of business processes to achieve dramatic improvements in cost, quality, service and speed. A business process is a set of logically related tasks that produce a defined outcome, e.g. developing a product, ordering from a supplier, or processing an insurance claim.
- **Role of IT:** IT is the key enabler.
  - Internet, intranet, workflow systems and ERP allow steps to be combined, paperwork removed and tasks done in parallel.
  - Information is made available to employees, who can then decide more independently.
- **Place among types of change (Laudon):**
  1. automation;
  2. rationalisation of procedures;
  3. **re-engineering**;
  4. paradigm shift.

  Re-engineering is much more ambitious than rationalisation and needs a new vision of how the process should work. It carries **high risk and high reward**: re-engineering and paradigm shifts often fail (the unit cites an expert estimate of about 70%), but successes bring order-of-magnitude gains.
- **Benefits:**
  - shorter cycle time and time-to-market;
  - lower operating costs;
  - better customer service;
  - global competitiveness.
- **Risks:**
  - resistance;
  - job losses;
  - disruption.

  Top-management support and change management are essential.
- **Link to integrated systems:** BPR is part of integrated business solutions (ERP, SCM, CRM, PMS). It removes non-value-adding processes, usually through **As-Is → To-Be** process mapping.

**Source:** Block 1, Unit 1 (1.1 Introduction – BPR); Block 2, Unit 8 (8.3 Integrated Software Applications – BPR; 8.4); Block 3, Unit 9 (9.4 Redesigning the Organization with Information Systems).

### (c) Features of Java
**Java** is a high-level, general-purpose, **object-oriented** language developed by Sun Microsystems in 1991 and released in 1995. Sun was acquired by Oracle in 2010. Its features:
1. **Simple and familiar:** Based on C/C++ but without their complexities, such as pointers.
2. **Compiled and interpreted:** A two-stage system. The compiler turns source code into **bytecode**, which the **Java Virtual Machine (JVM)** interprets on any machine.
3. **Platform-independent, portable, architecture-neutral:** "**Write Once, Run Anywhere (WORA)**". The same bytecode runs on Windows, Linux, Mac or Solaris wherever a JVM exists.
4. **Object-oriented:** Everything is in classes and objects, with strict encapsulation, inheritance and polymorphism.
5. **Secure:** A bytecode verifier checks for illegal code. Memory-access checks guard against viruses.
6. **Robust:**
   - strong memory management with automatic **garbage collection**;
   - **exception handling**;
   - checking at both compile time and run time.
7. **Distributed:** Built for networked applications. Programs can access remote objects on the Internet as easily as local ones.
8. **Multi-threaded and interactive:** Handles several tasks at once, e.g. playing audio while scrolling and downloading.
9. **High performance:** The **Just-In-Time (JIT) compiler** and optimised bytecode give good speed.
10. **Dynamic and extensible:** New classes, methods and libraries can be linked at run time.

**Uses:** enterprise applications, Android apps, web servers, banking systems.

**Source:** Block 3, Unit 11 (11.6 Overview and Features of Java).

### (d) Goals of Artificial Intelligence
AI aims to build machines that solve problems in ways that would be called intelligent if done by humans. Its goals, as given in the unit, are:
1. **Emulate humans:** Identify and solve unusual information-processing problems, emulating human intelligence and, if possible, doing better.
2. **Solve problems that require intelligence:** Tackle knowledge-intensive problems needing a high degree of intelligence, from chess programs to systems with the knowledge of a dictionary.
3. **Develop expert systems for real-life problems:** Simulate real-world problems and solve them automatically, e.g. diagnosis, forecasting and financial decisions.
4. **Enhance interaction:** Improve human–human, human–computer and computer–computer interaction through new interfaces such as **voice, vision and virtual reality**.
5. **Create systems that exhibit intelligent behaviour:** Systems that **learn new things by themselves**, demonstrate, **explain**, and **advise** users.

**Supporting goals:**
- reasoning and problem solving;
- knowledge representation;
- planning;
- natural language processing;
- perception (vision, speech);
- learning.

AI's purpose is to **augment** human abilities, not to replace humans.

**Source:** Block 4, Unit 14 (14.3 Artificial Intelligence; 14.3.2 Goals of AI).

### (e) Secondary Memory
- **Meaning:**
  - Main memory (RAM) is small, fast and **volatile**.
  - **Secondary memory** is **non-volatile**, large-capacity, cheaper per byte and slower. It stores data and programs permanently.
- **Access methods:**
  - **Sequential access** (SASD): data is read in stored order. To reach record 20 you pass records 1–19. Example: magnetic tape.
  - **Direct access** (DASD): any block can be reached directly. Examples: magnetic disk, optical disk, SSD.
- **Types:**
  1. **Magnetic tape:**
     - Mylar film coated with iron oxide; sequential.
     - Inexpensive, long-lasting, holds terabytes.
     - Used for **backup and archival** storage.
  2. **Magnetic disk (hard disk):**
     - Circular platters with concentric **tracks** divided into **sectors**. A **cylinder** is the set of same-diameter tracks across the surfaces of a disk pack.
     - Read/write heads on an actuator arm.
     - Direct access; used for online storage.
  3. **RAID (Redundant Array of Independent Disks):**
     - Several disks act as one for capacity, fault tolerance and speed.
     - **Levels:** RAID 0 (striping, no fault tolerance), RAID 1 (mirroring), RAID 5 (distributed parity, the most popular) and RAID 6 (double parity, survives two disk failures).
  4. **Optical disks** (CD, DVD, Blu-ray):
     - A laser burns pits that represent bits.
     - Direct access, compact, resistant to deterioration.
  5. **Flash storage:** USB drives, memory cards and **solid-state drives (SSDs)**. These are fast, have no moving parts and are increasingly common.
  6. **Cloud storage:** Data held on providers' servers and accessed over the Internet.
- **Storage units:** Byte, KB (1,024 bytes), MB, GB, TB.

**Source:** Block 1, Unit 2 (2.5 Storage and Storage Devices – Secondary Memory, RAID, Optical Disks).
