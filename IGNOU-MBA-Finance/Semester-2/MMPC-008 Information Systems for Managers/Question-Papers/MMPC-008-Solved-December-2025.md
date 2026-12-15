# MMPC-008: Information Systems for Managers
## Solved Question Paper – Term-End Examination, December 2025

**Programme:** MBA / MBA (HCHM) / MBA (LSCM) / MBA (CM)
**Time:** 3 Hours | **Maximum Marks:** 100

**Note:** Attempt any five questions. All questions carry equal marks (20 each).

> All seven questions are answered below, so you can pick any five.

---

## Q1. What are the various types of computers? What factors affect the speed of a computer?

### Introduction
A computer has the following components:
- input devices;
- a **Central Processing Unit (CPU)**, made up of the Arithmetic and Logic Unit (ALU), the Control Unit and registers;
- primary and secondary storage;
- output devices;
- communication devices.

Hardware has passed through four generations: vacuum tubes (1946–56), transistors (1957–63), integrated circuits (1964–79) and VLSI (1979 onwards). Computers can be classified in several ways.

### Types of computers

**A. By size and capability**
1. **Supercomputers:** The fastest and costliest machines. They are used for weather forecasting, scientific simulation, defence and space research.
2. **Mainframes:** Less powerful and less expensive than supercomputers. Large organisations use them as central database and file servers that handle thousands of users and transactions, e.g. bank core systems and airline reservations.
3. **Minicomputers (midrange):** Less powerful than mainframes. They are used for specific tasks such as scientific research and engineering.
   - Large firms may install several minicomputers instead of one mainframe and distribute applications across them for better reliability.
   - Small firms use them as servers.
4. **Workstations:** Usually built on a RISC architecture. They have high-resolution graphics and fast calculation, and are used for engineering design, animation and scientific work.
5. **Microcomputers (personal computers):** General-purpose machines such as desktops and laptops, including notebooks and tablets.
6. **Network computers (NC):** Desktop terminals with essentially no storage or CPU of their own. They have a keyboard and display and use the processing power and storage of a central computer.
7. **Smart devices:** Smartphones, smart watches and other IoT devices are now computers in their own right.

**B. By type of data handled:**
- *Analog* computers measure continuous quantities;
- *digital* computers work on discrete binary data;
- *hybrid* computers combine both, e.g. in hospital ICUs.

**C. By purpose:**
- *general-purpose* computers, such as PCs;
- *special-purpose or embedded* computers in calculators, cars, phones and microwave ovens.

### Factors affecting the speed of a computer
CPU speed is the number of machine instructions completed per second. It is measured in **MIPS** (millions of instructions per second) or **BIPS** (billions). The main factors are:
1. **Word length:** The number of bits the CPU processes in one cycle. A 64-bit machine is faster than a 32-bit machine.
2. **Clock speed:** The control unit's internal clock defines the machine cycle. Speeds have risen from kHz and MHz to GHz; the unit cites desktop processors of about 5.1 GHz. A faster clock means more cycles per second.
3. **Bus width:** The bus carries data, addresses and control signals.
   - If the data-bus width equals the word length, one word moves per cycle.
   - If it is half the word length, two cycles are needed to move one word.
4. **Instruction set:**
   - **RISC** (Reduced Instruction Set Computer) processors with simple instructions can finish one or more instructions per cycle.
   - Complex, long instructions take several cycles. An application that uses many long instructions (e.g. scientific computing) runs slower.
5. **Registers and cache:** Small, very fast memories inside or near the CPU hold intermediate results and frequently used data. More registers and more cache mean fewer slow trips to main memory.
6. **Main memory (RAM):** Its size and speed matter. Too little RAM forces virtual-memory paging to disk, which slows the system.
7. **Secondary storage:** Access time matters. Solid-state drives are much faster than magnetic hard disks.
8. **Number of processors or cores:** Multi-core processors and parallel processing run several tasks at once.
9. **Operating system and software efficiency:** Memory management, multitasking overheads and background programs all affect performance.

Clock frequency alone does not decide system speed. **Benchmark programs** are run to compare the real speed of computer systems.

**Source:** Block 1, Unit 2 (2.3 Components; 2.4 Central Processing Unit – Computer Speed; 2.5 Storage; 2.11 Types of Computers).

---

## Q2. Differentiate between Internet and Intranet. Describe TCP/IP protocol suite briefly. Give suitable examples of protocols.

### Internet vs Intranet
- The **Internet** is a "network of networks": thousands of networks linked worldwide so that a computer on one can talk to a computer on another, using routers or gateways.
- An **Intranet** links the internal computing resources of one organisation. It uses the same web tools (browsers, e-mail) to share information inside the firm, and it sits behind a firewall.

| Basis | Internet | Intranet |
|---|---|---|
| Scope | Global, public | Within one organisation |
| Users | Anyone with a connection | Employees (and authorised partners) |
| Ownership/control | No central owner; governed by common protocols | Owned and controlled by the organisation |
| Access | Open | Restricted by log-in and firewall |
| Security | Lower; exposed to many threats | Higher; firewall checks all traffic |
| Content | Information for the public, e-commerce, social media | Internal data: inventory levels, HR policies, e-mail, project files |
| Speed | Depends on public links | Usually faster (LAN based) |
| Example | Using Google or Amazon | A manager checking stock levels on the company portal |

An **extranet** extends the intranet to selected outsiders, such as suppliers and dealers.

### TCP/IP protocol suite
Network communication is divided into layers. The ISO's **OSI model** has seven layers: application, presentation, session, transport, network, data link and physical. **TCP/IP** is a simpler model.
- **Layers in the IGNOU unit:** application, network, data link and physical. Its "network" layer covers the OSI presentation, session, transport and network layers.
- **Layers in standard texts:** application, transport, Internet and network access.
- **Use:** TCP/IP is used on both intranets and the Internet. Every network on the Internet must follow it.

**How it works:**
- **TCP (Transmission Control Protocol):**
  - breaks large messages into **packets**;
  - each packet carries source and destination port numbers, a sequence number and error-checking information;
  - provides reliable, error-free stream delivery over a virtual connection, with lost packets re-sent;
  - reassembles packets at the destination.
- **IP (Internet Protocol):**
  - addresses and routes the packets;
  - every computer has a unique **IP address**, four numbers separated by dots, assigned by the administrator or the Internet registry;
  - addresses fall into classes A, B and C, and networks can be split into subnets;
  - packets may travel by different routes (connectionless routing).

### Examples of protocols in the suite
| Protocol | Function |
|---|---|
| **HTTP** (HyperText Transfer Protocol) | Communication between web browser and web server |
| **FTP** (File Transfer Protocol) | Sending/receiving files; closed (login) or anonymous transfer |
| **SMTP** (Simple Mail Transfer Protocol) | Sending and storing e-mail on the mail server |
| **POP3** (Post Office Protocol) | Downloading mail from server to local mailbox |
| **IMAP** (Internet Message Access Protocol) | Accessing mail kept on the server from any computer |
| **Telnet** | Logging on to a remote computer |
| **DNS** (Domain Name Service) | Translating names like www.ignou.ac.in into IP addresses |
| **ARP** (Address Resolution Protocol) | Converting an IP address into the hardware (MAC) address |
| **DHCP** (Dynamic Host Configuration Protocol) | Assigning IP addresses dynamically |
| **TCP / UDP** | Transport: reliable (TCP) or fast connectionless (UDP) delivery |
| **IP** | Addressing and routing of packets |

**Source:** Block 1, Unit 4 (4.4 Types of Networks – Internet, Intranet; 4.6 The Layered Architecture and Communication Protocol – TCP/IP, WWW, e-mail).

---

## Q3. "In the end, the information system is recognized only as a foundation for human judgment, insight and inventiveness." Do you agree with this statement? Discuss.

### Position
**Yes, the statement is largely true.** An information system (IS) collects, processes and presents data so that managers are better informed. The decision itself, especially a strategic or unstructured one, still needs human judgment, insight into context and creative thinking. An IS is the **foundation**, not the decision maker.

### Arguments in support
1. **Information supports decisions; it does not make them.**
   - Information is "data put into a meaningful and useful context and communicated to a recipient who uses it to make decisions". It reduces uncertainty and reveals alternatives, but a person still chooses.
   - Under the DIKW chain (Data → Information → Knowledge → Wisdom), wisdom remains a human quality.
2. **Structured vs unstructured decisions (Simon).**
   - *Programmed (structured)* decisions, such as reorder levels or optimal product mix, can be automated by TPS/MIS.
   - Most important managerial decisions are *non-programmed*: new markets, mergers, crisis response. They depend on heuristics, intuition and judgment.
   - Simon's intelligence–design–choice model shows that the IS helps in finding problems and building alternatives, while the choice belongs to the manager.
3. **DSS by definition supports rather than replaces judgment.**
   - Keen and Scott Morton define DSS as computer support to "assist managers in semi-structured tasks, **support rather than replace managerial judgment**, and improve the effectiveness of decision making".
   - DSS what-if analysis, goal seeking and simulation give insight, but the manager interprets the results.
4. **Top management needs vision.** EIS gives executives summarised internal and external information. Strategy formulation, however, rests on insight into competitors, people and the future, much of which cannot be put into data.
5. **Garbage in, garbage out (GIGO).** Information is only as good as the data entered and the assumptions in its models. Human scrutiny is needed to spot inaccurate, incomplete or biased output.
6. **IS success depends on people.** Success factors include:
   - clear objectives aligned with the organisation's goals;
   - management support;
   - user involvement;
   - a sound data policy;
   - training.

   These are human and organisational, not technical.
7. **Innovation is human.** Re-engineering and paradigm shifts (Laudon) use IT as an enabler. The idea of redesigning a process or a business model comes from human inventiveness.
8. **Ethics and accountability.** Decisions about privacy, fairness and the social impact of IS require human values. A system cannot be held accountable.
9. **Even AI augments rather than replaces.** The AI unit states: "Artificial intelligence is not to replace humans. It augments our abilities." Expert systems capture expert knowledge but cannot handle situations outside their rule base.

### A balancing view
The statement may understate the role of IS today:
- many operational decisions (credit scoring, fraud alerts, algorithmic trading, dynamic pricing) are now taken automatically;
- machine learning finds patterns humans would miss;
- IS can itself be a **source of competitive advantage**, not merely a support.

Even so, humans design these systems, set their rules and goals, monitor their output and intervene when they fail. Final responsibility still lies with managers.

### Conclusion
IS improves the speed, accuracy and breadth of information available to managers. It turns raw data into a sound foundation. Judgment, insight and inventiveness remain the manager's contribution, especially for unstructured, strategic and ethical decisions. The best results come from a partnership in which the IS informs and the human decides.

**Source:** Block 2, Unit 5 (5.4 Simon's model; 5.6 MIS as Decision Assisting Tool); Unit 6 (6.3 Data–Information–Knowledge; 6.7 IS Success and Failure); Unit 7 (7.6 Programmed and Non-programmed Decisions; 7.10 DSS and EIS); Block 4, Unit 14 (14.3 AI).

---

## Q4. What are integrated software applications? Discuss their advantages and business utility.

### Concept
"Integration" means combining things. In computing, integration software joins separate, usually existing, applications. **Integrated software applications** bring all of a firm's diverse information sources into **one framework**. All functions (finance, manufacturing, sales, HR, customer service) then share the same data, and reports are compiled automatically instead of being gathered from separate divisions.

**Main components:**
- **ERP (Enterprise Resource Planning):** A business process management system that integrates planning, manufacturing, sales, marketing, HR and finance (accounting, budgeting). The term was coined by Gartner around 1990. ERP is now used as the umbrella term for total integration of business processes.
- **CRM (Customer Relationship Management):** Covers all sales and service interactions with customers through web, e-mail, social media and messaging.
- **SCM (Supply Chain Management):** Manages the flow from supplier to manufacturer to wholesaler to retailer to consumer, together with the information that travels with the product. Its aims are lower inventory, faster transactions and higher revenue.
- **BPR (Business Process Re-engineering):** Radical redesign of workflows, supported by the integrated system.
- **BI (Business Intelligence)** and **PMS (Project Management Systems):** analytical tools and project monitoring.

**Examples:** SAP (Business One, S/4HANA), Oracle EBS, Microsoft Dynamics, NetSuite, Tally, Sage Intacct and Acumatica. Open-source options include Odoo, ERPNext and ERP5. Many are offered on the cloud.

**Illustration:** A customer places an order online. The integrated system:
1. passes the order to the plant;
2. orders raw materials based on stock levels;
3. updates accounts for suppliers and inventory;
4. informs the customer of order status and payment confirmation.

All of this happens without re-entering data.

### Advantages
1. **Single source of truth:** The same data is available to everyone, which ensures consistency and removes duplicate entry.
2. **Real-time information:** Faster, better decisions, and the ability to catch opportunities earlier.
3. **Lower costs and paperwork:** BPR removes non-value-adding steps. Automation lowers overheads.
4. **Better use of the 4 Ms:** Firms can plan and track materials, machines, men and money for best customer service at lowest cost.
5. **Transparency and control:** A holistic view of all activities. Reports highlight performance in every area.
6. **Improved customer service:** Order tracking, quick response and personalised online experiences through CRM.
7. **Supply chain efficiency:** Less inventory and real-time exchange of data with suppliers.
8. **Scalability and cloud delivery:** No in-house servers are needed; access over the Internet.
9. **Standardised best practices:** Packaged modules embody proven processes.

### Business utility
- **Survival and growth:** Firms must integrate processes to compete; "if you want your business to survive with low overheads and still run efficiently you have no choice".
- **E-business evolution:** Firms progress from a website (1st generation), to an online shop (2nd), to CRM and SCM linking suppliers and customers (3rd), to running the whole company on web-based ERP, BPR and PMS (4th).
- **Sector use:** Manufacturing, banking, hospitals, education and government all use integrated systems.
- **Analytics:** BI uses primary data and web data for forecasting and strategy.
- **Project control:** PMS tracks tasks, costs, deadlines and staff in complex projects.

### Implementation issues
- needs proper planning and documented As-Is and To-Be processes;
- process owners must be involved from start to acceptance;
- the right vendor must be selected through a comprehensive RFQ/RFP;
- customisation must be handled with care, since a small mistake can halt the business.

**Source:** Block 2, Unit 8 (8.3 Integrated Software Applications; 8.4 Advantages and Business Utility; 8.5 Issues in Implementing).

---

## Q5. Explain the different phases of system development life cycle. Discuss the importance of each step.

### SDLC
The **Systems Development Life Cycle (SDLC)** is the oldest and still most widely used method for building medium and large information systems. Like a living organism, a system has a beginning, middle and end.
- **Purpose:** keep the project under control and ensure the final system meets requirements.
- **Traditional four steps:** Initiation, Development, Implementation, and Operation & Maintenance.
- **The "waterfall" view used in the unit has seven phases.** Each produces deliverables that feed the next phase and marks a milestone.

### Phases and their importance

**1. Project identification and selection**
- **What happens:**
  - Users or planners recognise the need for a new or improved system ("Why do we need a new system? What do we want to accomplish?").
  - Requests arise from problems in current procedures, new tasks, or IT opportunities.
  - They are prioritised in an IS plan.
- **Why it matters:** Resources go only to projects that matter most and fit organisational goals, which prevents wasteful projects.

**2. Project initiation and planning**
- **What happens:**
  - The problem is investigated and the **scope** fixed.
  - The team prepares a **baseline project plan** giving time and resources.
  - It carries out **cost-benefit analysis** and decides whether to develop in-house or through a third party.
  - Management or a steering committee gives approval.
- **Why it matters:** A clear scope and plan prevent scope creep, cost overruns and delays. Unstable scope is a major cause of failure.

**3. Analysis**
- **What happens:**
  - **Requirements determination** with users through documents, observation, questionnaires and interviews.
  - Study of the current system's problems and design of alternative solutions.
  - **Feasibility study** (technical, economic, organisational).
  - Output: functional specification and **System Requirement Specification (SRS)**.
- **Why it matters:** Most system failures trace back to wrong or incomplete requirements. Fixing errors here is far cheaper than after coding.

**4. Logical design**
- **What happens:**
  - Describes **what** the system will do, independent of hardware: inputs, outputs, processing, business procedures, data models and controls.
  - Tools include DFDs, structure charts and system flowcharts.
- **Why it matters:** The system is checked against business needs before money is spent on technology, and it gives users a clear picture to validate.

**5. Physical design**
- **What happens:**
  - Converts the logical model into **how** it will be built: hardware, software, programming language, database and file structures, network and platform, screens, manual procedures and controls.
  - The design is broken into modules for programmers.
- **Why it matters:** Gives builders exact specifications and finalises hardware and software acquisition plans.

**6. Implementation**
- **What happens:**
  - **Coding**, then **testing** at three levels: unit, system and **acceptance testing** by users.
  - **Training** and documentation (SOPs).
  - **Conversion** from the old system, by one of four strategies: parallel (safest, costly), direct cutover (cheap, risky), pilot, or phased.
  - **Post-implementation audit.**
- **Why it matters:** This step turns design into a working system. Thorough testing and training prevent costly errors and rejection by users. Data conversion is often the most time-consuming activity.

**7. Operation and maintenance**
- **What happens:**
  - Ongoing operation and support: backups, reports, tuning, possibly IaaS or SaaS on the cloud.
  - **Maintenance** of three types:
    - *corrective* (removing errors);
    - *adaptive* (changes in rules or environment, e.g. a DA rate change);
    - *perfective* (improvements users ask for).
- **Why it matters:** This is the longest phase. It keeps the system useful as the business changes. When maintenance becomes too costly, the cycle begins again with a replacement system.

### Overall importance
- Outputs of one phase are inputs to the next. Formal deliverables and sign-offs give control.
- **Users are highly involved** in feasibility, requirements, implementation planning, training, conversion, acceptance testing and audit, so the system fits their work.
- **Limitation:** The traditional SDLC is lengthy and rigid. Newer variants use a shared repository, iteration (spiral) and parallel phases.

**Source:** Block 3, Unit 10 (10.4 Systems Development Life Cycle; 10.5.1–10.5.7 Phases of SDLC; Table 10.1).

---

## Q6. What do you understand by 'data' and 'information'? What do you understand by DBMS? Describe its components.

### Data and information
- **Data:** Raw facts (numbers, text, codes) with no meaning attached. For example, "1234 5000.00 2345 7000.00" is just data.
- **Information:** "Data that have been put into a meaningful and useful context and communicated to a recipient who uses it to make decisions". It reduces uncertainty, reveals alternatives, or helps eliminate poor ones.
  - For example, once arranged as *Account No. 1234 – ₹5,000 withdrawn today… Total ₹24,500*, the data becomes information.
  - A bank manager uses this total to decide how much cash to hold.

**Data** → processing (classify, sort, calculate, summarise) → **information** → **knowledge** → **wisdom** (DIKW).

**Qualities of good information:**
- accurate (avoid GIGO)
- complete
- economical
- flexible
- reliable and verifiable
- relevant
- simple
- timely
- accessible to authorised users and secure

| Data | Information |
|---|---|
| Raw, unorganised facts | Processed, organised data |
| No context or meaning by itself | Meaningful in context |
| Input to processing | Output of processing |
| Not directly useful for decisions | Directly supports decisions |
| e.g., individual sales slips | e.g., monthly sales by region |

### DBMS
A **Database Management System (DBMS)** is software that creates, accesses, monitors, stores and modifies a database.
- **Sharing and control:**
  - makes data available to all authorised users;
  - minimises or removes redundancy;
  - enforces security at different levels.
- **Data independence:** Users get data without knowing how it is physically stored. This is like ordering from a restaurant menu without knowing how the kitchen is arranged.
- **Examples:** Oracle, SQL Server, MySQL, Microsoft Access.

### Components of a DBMS
1. **DML pre-compiler (processor):** Converts Data Manipulation Language statements embedded in an application program into normal procedure calls in the host language. It works with the query processor.
2. **DDL compiler:** Converts Data Definition Language statements (definitions of tables and databases) into tables of metadata used by other components.
3. **File manager:** Manages file structure and disk space. It finds the block holding the required record and asks the disk manager for it.
4. **Disk manager:** Part of the operating system. It performs the physical input/output and supplies the requested block.
5. **Data (database) manager:** The core interface between stored data and user queries.
   - Responsible for storage, retrieval and update.
   - Enforces **integrity constraints**, e.g. a joining date cannot be before the date of birth.
   - Blocks unauthorised access.
6. **Query processor:** Translates users' DML queries (e.g. SQL) into a form the data manager can execute.
7. **Data dictionary:** "Data about data" (metadata).
   - Holds descriptions of the database, tables and attributes, which programs use which tables, and user authorisations.
   - Helps the DBA design and maintain the database, and helps managers in planning.

**Other elements:**
- users: end users, application programmers and the **Database Administrator (DBA)**;
- the stored database itself;
- the hardware.

**Source:** Block 2, Unit 6 (6.3 Data–Information–Knowledge); Unit 7 (7.3 Information from Data); Block 4, Unit 12 (12.5 DBMS and its Components; 12.9 DBA).

---

## Q7. Write short notes on the following:

### (a) Blockchain
- **What it is:** A **distributed database** or **digital ledger** shared among the nodes of a peer-to-peer network. It is also called **Distributed Ledger Technology (DLT)**.
- **How it stores data:**
  - Transactions are grouped into **blocks**, holding encrypted data, the digital key and a timestamp.
  - When a block is full it is closed and linked to the previous block, forming a **chain**.
  - This creates an irreversible timeline: records can be added and seen, but not edited or deleted.
- **Security:**
  - Each transaction is authorised by the owner's **digital signature**.
  - A public–private key pair protects identity.
  - Every node holds a copy, so there is no single point of failure and no need for a trusted third party.
- **Processing steps:**
  1. A transaction is entered.
  2. It is broadcast to the network.
  3. The network validates it.
  4. Valid transactions are grouped into a block.
  5. The block is chained to earlier blocks.
  6. The transaction is complete.
- **Applications:**
  - cryptocurrency;
  - supply-chain traceability (e.g. food);
  - trade finance;
  - cross-border payments;
  - land records;
  - smart contracts.

  IBM is a major blockchain services provider.
- **Benefits:** transparency, immutability, decentralisation, trust.
- **Issues:** energy use (proof-of-work), scalability, regulation.

**Source:** Block 4, Unit 15 (15.7 Blockchain Technology and Cryptocurrency).

### (b) Cryptocurrency
- **What it is:**
  - The digital currency used on blockchains. It exists only as entries in an online ledger, with no physical form.
  - It uses **cryptography** to secure peer-to-peer transfers without banks or a central regulator.
  - It is held in **digital wallets**. Owning it means holding a key that lets you transfer a unit to someone else.
- **How it is created:** New units are created by **mining**, in which computers solve complex mathematical problems (proof-of-work). Coins can also be bought from brokers or exchanges.
- **Examples:**
  - **Bitcoin** (2009): the first and best known; open source and controlled by no one.
  - **Litecoin** (2011), **Ripple** (2012) and **Ethereum** (2015).
  - Non-Bitcoin coins are called **altcoins**.
- **Advantages:**
  - fast, low-cost cross-border transfers;
  - no minimum or maximum amount;
  - transparency of the ledger.
- **Risks:**
  - extreme price volatility;
  - no legal-tender status in most countries;
  - use in fraud and money laundering;
  - loss of keys means loss of funds;
  - regulatory uncertainty. In India, crypto gains are taxed but crypto is not legal tender.

**Source:** Block 4, Unit 15 (15.7 Blockchain Technology and Cryptocurrency).

### (c) Algo trading
- **Meaning:** **Algorithmic trading** uses computer programs that follow a pre-defined set of rules (algorithms) for timing, price, quantity and other variables. The programs place buy and sell orders automatically, often at speeds and frequencies a human trader cannot match. High-frequency trading (HFT) is an extreme form.
- **How it works:**
  1. A strategy is coded, e.g. buy when the 50-day moving average crosses above the 200-day average.
  2. It is **back-tested** on historical data.
  3. It is connected to the exchange through broker APIs.
  4. It is monitored with risk limits.
- **Common strategies:**
  - trend-following;
  - arbitrage between markets;
  - index-fund rebalancing;
  - VWAP/TWAP execution, which splits large orders;
  - market making;
  - statistical and mean-reversion models, increasingly using **machine learning**.
- **Advantages:**
  - speed and accuracy;
  - best-price execution;
  - lower transaction costs;
  - no emotional bias;
  - ability to watch many markets at once;
  - more market liquidity.
- **Risks:**
  - technical glitches and runaway orders;
  - "flash crashes";
  - over-fitted models;
  - unequal access to speed;
  - systemic risk.

  Regulators such as SEBI in India therefore lay down approval, audit and risk-control rules for algo trading.
- **Link to the course:** The AI unit lists algorithmic trading, along with chatbots and machine learning, among the ways the finance industry uses AI. It is a decision system in which a programmed decision is executed automatically.

**Source:** Block 4, Unit 14 (14.3.3 Applications of AI – AI in Finance); Unit 15 (15.8 Machine Learning). The detailed mechanics above go beyond the IGNOU text and are general knowledge.
