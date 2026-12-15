# MMPC-008: Information Systems for Managers
## Solved Question Paper – Term-End Examination, December 2024

**Programme:** MBA / MBA (HCHM) / MBA (LSCM) / MBA (CM)
**Time:** 3 Hours | **Maximum Marks:** 100

**Note:** Attempt any five questions. All questions carry equal marks (20 each).

> All seven questions, including all five short-note options in Q7, are answered below.

---

## Q1. Define an information system and list its major components. Also, describe how information system can support a business.

### Definition
A **system** is a group of interrelated components working together towards a common goal. It accepts inputs and produces outputs through an organised transformation process, with **feedback and control** to keep it on course.

A **computer-based information system (IS)** uses the resources of **people, hardware, software, data and networks** to perform **input, processing, output, storage and control** activities. These activities convert data resources into information products for decision making (O'Brien).

Information itself is "data that have been put into a meaningful and useful context and communicated to a recipient who uses it to make decisions."

### Major components (resources) of an IS
| Resource | Includes | Examples |
|---|---|---|
| **People** | *End users* (anyone who uses the IS) and *IS specialists* (systems analysts, programmers, network experts, operators) | Sales clerk, manager, DBA |
| **Hardware** | *Machines* and *media* | Computers, monitors, printers, scanners, switches, routers; hard disks, optical disks, USB drives, smart cards, cables |
| **Software** | *Programs* and *procedures* | OS, spreadsheets, payroll, ERP/CRM/SCM; data-entry and error-correction procedures |
| **Data** | Data, model and knowledge bases | Customer records, product descriptions, employee files, databases, websites |
| **Networks** | Communication media and network support | LAN/WAN, Internet, intranet, routers, NOS |
| **Information products** (output) | Reports and documents | Management reports, dashboards, invoices, audio/video responses |

**IS activities:**
1. **Input** of data resources (e.g. recording sales).
2. **Processing** into information (calculating, sorting, summarising).
3. **Output** of information products (reports, screens).
4. **Storage** of data resources.
5. **Control** of system performance through feedback.

### How an IS supports a business
Every IS, whatever its type, supports a business in three ways (O'Brien's three business values):

1. **Support of business operations.**
   - Transaction Processing Systems record sales, keep track of inventory, pay employees, buy merchandise and process orders. A retail store would "grind to a halt" without them.
   - Office automation, workflow and communication systems raise clerical productivity.
2. **Support of managerial decision making.**
   - **MIS** gives routine summary and exception reports for control.
   - **DSS** provides what-if, goal-seeking and simulation analysis for semi-structured problems, such as which product lines to add or drop.
   - **EIS** gives executives drill-down dashboards and trend analysis using internal and external data.
   - Expert systems give specialist advice.
3. **Support of strategic competitive advantage.**
   - Strategic IS create new products and services and new channels such as e-commerce and touch-screen ordering.
   - They build customer loyalty (CRM), cut costs (SCM, ERP) and change the basis of competition.

**Function-wise support:**
- **Finance and accounting:** forecasting revenue, managing cash, investment analysis, audit.
- **Sales and marketing:** product and price analysis, choosing locations, advertising effectiveness.
- **Manufacturing:** order processing, inventory control, scheduling, quality monitoring, CAD/CAM and CIM.
- **HRM:** screening applicants, testing, payroll, training.
- **Project management:** schedules, milestones and progress monitoring.

**Organisational support:**
- **Integration:** ERP gives a single view across the enterprise.
- **Process redesign:** automation, rationalisation, BPR and paradigm shift.
- **Reach:** e-business extends the firm beyond its physical location.

**Source:** Block 1, Unit 1 (1.3 Definitions; 1.4 Types of IS; 1.5 Business Perspective of IT); Block 3, Unit 9 (9.3 Computer Based Information Systems – Figure 9.1 and Table 9.1; 9.5 Business Values of Information System).

---

## Q2. Describe the main components of a network including hardware and software.

### Introduction
A computer network links computers and devices so they can share data, software and hardware. A network has **hardware components** and **software components**.

### Hardware components
1. **Server (host):** The computer that holds data or services and transmits them, e.g. file, print, database, web and mail servers.
2. **Client:** The computer at the other end that requests and receives data from the server, e.g. a user's PC or phone.
3. **Network Interface Card (NIC):** The interface between the computer and the network cable or wireless link. It is now built into most systems. Each NIC has a unique hardware (MAC) address.
4. **Circuit (transmission medium):** The path data travels on.
   - *Guided:* twisted-pair and coaxial copper cables, and increasingly **optical fibre**, which has much higher bandwidth and better resistance to heat (fibre-to-home).
   - *Unguided:* microwave, radio (Wi-Fi), satellite.
5. **Hub:**
   - A simple, cheap device that **broadcasts** incoming data to every port, earning the name "dumb switch".
   - Half-duplex; usually 4–16 ports.
   - Stores no MAC or IP addresses and has no routing.
   - Suits small LANs.
6. **Switch:**
   - Connects many devices in a LAN.
   - Learns the **MAC address** on each port and delivers data only to the intended device.
   - Full-duplex.
   - Divides the LAN into separate domains, giving more bandwidth and speed than a hub.
7. **Router:**
   - Connects two or more **different networks** (LAN, MAN, WAN, Internet) using **IP addresses**.
   - Finds the best path for each packet and forwards packets from router to router until they reach the destination.
   - Full-duplex.
   - Also called a gateway when it joins networks of different architectures.
8. **Firewall:**
   - A security system (hardware or software) that monitors and controls incoming and outgoing traffic against set rules.
   - Forms a barrier between a trusted internal network and an untrusted one such as the Internet.
9. **Other devices:**
   - modems (to convert digital and analog signals);
   - repeaters (to boost signals);
   - wireless access points;
   - bridges.

### Software components
1. **Network Operating System (NOS):**
   - The special software that controls the network. It has server and client parts.
   - It connects multiple devices and lets them share resources (files, printers, applications) securely.
   - It manages users, rights and traffic.
   - Examples: Microsoft Windows Server, UNIX/Linux, Cisco IOS (on Cisco routers and switches), SONiC (an open-source, Linux-based NOS from Microsoft), Artisoft LANtastic.
2. **Protocols:** Agreed rules for communication, organised in layers (the OSI seven-layer model and the TCP/IP model).
   - **TCP/IP** handles packetising, addressing and routing.
   - Application protocols include HTTP (web), FTP (files), SMTP, POP3 and IMAP (e-mail), Telnet (remote log-in), DNS (name to IP), ARP (IP to MAC) and DHCP (dynamic IP).
3. **Application and client software:** Web browsers, e-mail clients, FTP clients and other client/server applications.
4. **Security and management software:**
   - firewall software, antivirus and intrusion detection;
   - encryption and VPN;
   - network-monitoring tools.

### How they work together
A client application sends a request. The TCP/IP stack breaks it into packets. The NIC puts them on the circuit. Switches deliver them within the LAN, and routers forward them across networks while the firewall checks them. The server's NOS and application respond.

**Source:** Block 1, Unit 4 (4.3 Components of a Network; 4.6 Layered Architecture and Protocols; 4.7 Client/Server Architecture).

---

## Q3. Comment on the statement, "IT projects require investments in advance, before getting its outcomes. Many times it becomes difficult for organizations to take decisions on such investments."

### Meaning
IT projects (ERP, CRM, a new MIS, digital platforms) need large **up-front spending** on hardware, software, people and process change. The benefits arrive **later**, spread over years, and many are **intangible**. This mismatch of time, together with uncertainty, makes IT investment decisions difficult.

### Why the decision is difficult
1. **Costs come before benefits:** Cash goes out immediately; returns are delayed and uncertain.
2. **Hidden costs:** Besides the obvious direct costs, there are large **indirect costs**:
   - *Direct costs:* hardware (servers, PCs, printers, backup and network devices), software (OS, RDBMS, security), installation and configuration (wiring, customisation, re-engineering), overheads (power, UPS, air-conditioning, consumables), training, and annual maintenance and upgrades.
   - *Indirect human costs*, often larger than direct costs and "very elusive": management time and effort, training and retraining, personnel issues, employee time and motivation, and cost of ownership.
   - *Indirect organisational costs:* productivity loss during changeover, strain on resources, opportunity cost and risk, BPR and integration effort, and **covert resistance**.
3. **Intangible benefits:** A 5% sales rise worth ₹50,000 against information costing ₹20,000 gives a measurable value of ₹30,000. Many benefits, however, cannot be valued in money: better image, higher morale, lower attrition, customer satisfaction and better decisions.
4. **Attribution problem:** It is hard to separate the effect of IT from other factors such as market growth or management changes.
5. **Rapid technology change:** Systems may become obsolete before they pay back.
6. **Implementation risk:** Scope creep, user resistance and failed re-engineering can wipe out benefits.

### How organisations can decide
The unit describes methods for assessing the value of an IS:
1. **Cost-benefit analysis / Total Cost of Ownership (TCO):**
   - List all direct and indirect costs and all benefits: reduced head count, manufacturing and inventory cost and downtime; better quality control; new customers and more sales; better image and morale; lower attrition; easier recruitment; no data duplication.
   - TCO often exposes under-used or mismanaged systems.
2. **Return on Investment (ROI):**
   - Formula: ROI = additional profit ÷ investment.
   - Example from the unit: an IS investment of ₹5 crore that adds ₹50 lakh in benefits gives 50,00,000 ÷ 5,00,00,000 = **10%**.
   - ROI can be checked before and after installation.
3. **Earnings growth:** If sales growth rose from 7% to 15% after the IS, and nothing else changed, 8 percentage points are attributed to the IS.
4. **Market share** gained through the IS.
5. **Customer awareness and satisfaction:** For example, online order tracking, measured through surveys.
6. **Capital budgeting techniques:** Payback period, NPV and IRR can also be applied to the cash flows.

### Reducing the difficulty
- Cloud services (IaaS, SaaS) convert large capital spending into pay-as-you-go costs, and infrastructure can be built **in phases**.
- A **feasibility study** (technical, economic, organisational) and a baseline project plan are carried out before committing funds.
- Pilot projects and phased rollout limit risk.
- Planning all resources, especially human resources (training, change management, top-management support), makes IT projects "less risky".
- A post-implementation audit checks whether the promised benefits actually came.

### Conclusion
The statement is valid. IT investment is front-loaded, partly invisible and uncertain in payoff, so management often hesitates. Structured evaluation (TCO-based cost-benefit analysis, ROI, earnings and market-share measures) together with careful planning, phased or cloud-based deployment and attention to people turns the decision from an act of faith into a reasoned business case.

**Source:** Block 2, Unit 6 (6.4 Value and Cost of Information – Cost-benefit analysis, TCO, ROI, Earning Growth, Market Share, Customer Satisfaction; 6.7 IS Success and Failure); Block 3, Unit 10 (10.5.2–10.5.3 feasibility).

---

## Q4. What is the role of Group DSS in arriving at decisions? Name two such softwares which facilitate group meetings over internet.

### Group Decision Support System (GDSS)
A **GDSS** is an interactive computer-based system that helps a group of decision makers work together to solve an **unstructured problem**. It combines **computer, communication and decision technologies** to support problem identification, formulation and solution generation in group meetings. Its basic goal is to support the **exchange of ideas, opinions and preferences** within the group.

### Role of GDSS in arriving at decisions
1. **Communication and coordination:**
   - Members communicate, collaborate and coordinate through computers, even from different places.
   - They keep track of ongoing projects.
   - Typical tools include e-mail, awareness and notification systems, video-conferencing, chat, negotiation systems and group games.
2. **Brainstorming:** Members enter ideas simultaneously and often **anonymously**. More ideas are produced, and shy or junior members participate without fear of the boss.
3. **Voting and ranking:** GDSS mechanises voting, rating and ranking of alternatives, which builds consensus quickly and objectively.
4. **Structuring the meeting:**
   - Planning sessions and setting agendas (members can propose items).
   - Organising and structuring members' comments.
   - Recording everything as **organisational memory** for later use.
5. **Decision models:** Shared access to databases and models (what-if analysis, forecasting, multi-criteria evaluation) during the meeting.
6. **Better outcomes:** GDSS improves decision quality by **maximising process gains** (things that improve the outcome, such as more information and synergy) and **minimising process losses** (things that delay or reduce it, such as domination by a few, digressions and fear of evaluation).
7. **Avoiding groupthink:** Anonymous input and structured evaluation reduce conformity pressure.
8. **The "war room" or decision room:**
   - An electronic meeting room in which each participant has a networked computer.
   - A large shared screen is visible to everyone.
   - A **facilitator** controls the display and can access all members' computers.

**Limitations:**
- cost of setting up;
- need for a skilled facilitator;
- lack of face-to-face richness;
- technology hurdles for some members.

### Software that facilitates group meetings over the Internet
Any two of:
1. **Zoom:** video meetings, screen sharing, chat, polls, breakout rooms, recording.
2. **Microsoft Teams:** meetings, chat, file collaboration, whiteboard, polls.
3. **Google Meet:** video meetings integrated with Google Workspace documents.
4. **Cisco Webex:** meetings, webinars, polling, whiteboard.
5. **Skype:** video and voice calls with screen sharing.
6. **MilanSetu:** an Indian conferencing tool listed in the unit.

**Source:** Block 2, Unit 7 (7.10.2 Decision Support System – Group DSS); Block 1, Unit 3 (Table 3.1 Examples of Application Software – Virtual Conferences).

---

## Q5. In which phase of system life cycle the following are performed: Defining the problem and identifying the information requirements?

### Answer
**Defining the problem and identifying the information requirements are done in the Systems Analysis phase**, which begins with problem definition in the initiation stage.
- In the seven-phase SDLC, problem recognition starts in *project identification and selection* and *project initiation and planning* ("Why do we need a new system?"). The detailed **definition of the problem and determination of information requirements** form the core of the **Analysis** phase (phase 3).
- In the traditional four-step life cycle, these activities fall under **Initiation** (feasibility study, giving a "statement of what the problem is and how the IS should help") and **detailed requirements analysis**. In Table 10.1, user participation is **High** for both steps.

### What happens in the analysis phase
1. **Defining the problem:**
   - Study the existing system (manual or automated) in detail.
   - Identify its problems, their causes and the objectives a solution must achieve.
   - Fix the scope, i.e. what is in and out of the project.
2. **Requirements determination (identifying information requirements):**
   - Find out *who needs what information, when, where and how*.
   - Fact-finding techniques:
     - review of existing **documents**, forms, reports and procedures;
     - **observation** of work;
     - **questionnaires**;
     - **interviews** with users and managers;
     - joint sessions and prototyping where useful.
   - Output requirements are fixed first: reports, screens, frequency and level of detail. Input, processing, storage and control requirements follow from them.
3. **Generating alternative solutions:** In-house build, package purchase, customised package or outsourcing.
4. **Feasibility study of alternatives:**
   - **technical**: does the technology exist, and do we have experience with it?
   - **economic**: do benefits exceed costs?
   - **organisational**: will it be accepted?
   - **schedule**: can it be delivered in the time required?
5. **Recommendation and documentation:**
   - A **functional specification** of the recommended solution.
   - The **System Requirement Specification (SRS)**, used by both users and developers in later phases.
   - Plans to acquire IT resources.

### Why this phase matters
- Most system failures trace back to a wrongly defined problem or incomplete requirements. Fixing them here is far cheaper than after coding.
- It ensures that the system serves real business needs and has user commitment.
- The SRS becomes the benchmark for design, testing and acceptance.

**Source:** Block 3, Unit 10 (10.4 SDLC – Figure 10.1 and Table 10.1; 10.5.1 Project Identification and Selection; 10.5.2 Project Initiation and Planning; 10.5.3 Analysis).

---

## Q6. In the context of a data warehouse (a) what is a concept hierarchy? (b) what do you mean by factual information?

### Background: the star schema
- **Why a different design is needed:** A data warehouse is designed to support **business analysis**, not fixed queries. Most queries ask about some essential **fact** analysed in different ways, e.g. average light bulbs sold per store last month, top-spending customers last quarter, or customers with average card balances above ₹50,000.
- **What a star schema is:** A physical database structure with **fact data in the centre**, surrounded by **reference (dimension) data** such as time, product, store and customer.
- **Snowflake schema:** When dimensions are broken into concept hierarchies, the schema becomes a **snowflake schema**.

### (a) Concept hierarchy
A **concept hierarchy** is an ordered set of levels within a **dimension**, running from detailed (low-level) concepts up to general (high-level) concepts. It is used for **analysis and for designing aggregations** in a data warehouse.

**Examples:**
- **Product dimension (retail chain):** Product (item) → Style/Size/Colour → Line → Department.
- **Location dimension:** Store → City → Region → Country.
- **Time dimension:** Day/Date → Week → Month → Quarter → Year.

**Key points:**
1. **Several hierarchies per dimension:** One dimension can have more than one hierarchy. The day/date in a retail warehouse can roll up into week and six-week period, or into month and year. It can also be grouped into **single-level groupings** such as "Easter" or "Summer" sales periods (multiple hierarchies).
2. **Drill-down and roll-up:** Concept hierarchies make OLAP operations possible. Users roll up from store to region totals or drill down from year to month to day.
3. **Pre-computed aggregates:** They guide which summary tables to build for performance, e.g. monthly sales by region.
4. **Where they live:** Dimension tables are small and often de-normalised into a single table. Adding hierarchies to a star schema gives it the appearance of a **snowflake schema**.
5. **Benefit:** Data can be analysed "from various angles" without restructuring the voluminous fact data.

### (b) Factual information (fact data)
**Factual information** is the data about the **business transactions or events that have actually occurred** at some point in the past. It is the core measurable content of the warehouse and is stored in **fact tables**.

**Characteristics:**
1. **Transactional:** Each fact records an event, e.g. sales of light bulbs (a transaction in a period), a pay-per-view channel transaction, a loyalty-card purchase, or account transactions.
2. **Historical and stable:** Facts have occurred in the past and are **unlikely to change**. They can therefore be treated as **read-only**, while reference (dimension) data may change over time.
3. **Few attributes:** Facts carry measures and keys only, with no operational overhead.
   - *Light bulb sales:* quantity sold, product ID, store ID, date and time, revenue.
   - *Account transactions:* customer ID, account number, type and amount of transaction, destination account.
4. **Bulk of volume:** The **majority of a warehouse's data volume** comes from factual information.
5. **Analysed by cross-referencing:** Facts are analysed by linking them with reference information, e.g. sales by store, by region or by product.
6. **Content stays the same:** The content of a fact does not change, whatever the analysis. So if reference data changes, the huge fact tables need not be restructured. This lets the design stay effective for three to five years.

**Summary:** Facts are *what happened* (the measures). Dimensions, organised into concept hierarchies, describe *by what* we analyse the facts.

**Source:** Block 4, Unit 13 (13.5 Data Warehouse Schema – fact tables, star schema, concept hierarchies, snowflake schema; 13.8 OLAP).

---

## Q7. Write short notes on any three of the following:

### (a) Object Oriented Languages
- **Concept:**
  - In object-oriented programming (OOP), programmers define data types and data structures together with the operations (functions or methods) that act on them.
  - Data and functions bundled together form an **object**. Objects are created from **classes**, which act as templates.
  - Programmers can create relationships between objects, and objects can **inherit** characteristics from others.
- **Key features:**
  - **Encapsulation:** data and code are wrapped together, with data hidden from outside access.
  - **Inheritance:** new classes reuse features of existing classes.
  - **Polymorphism:** the same operation behaves differently for different objects.
  - **Abstraction:** only essential features are shown.
  - **Message passing** between objects.
- **Advantages over procedural languages:**
  - New object types can be added without changing existing modules; a new object simply inherits from existing ones.
  - Programs are easier to modify, extend and maintain.
  - Code is reusable, which saves development time.
  - Programs model real-world entities naturally.
- **Examples:** **Java** (a true OOL: everything is in classes), **C++**, **Smalltalk**, Python, C# and VB.NET.
- **Business relevance:** Most modern enterprise applications, GUIs, web and mobile apps are built with OOLs. Object-oriented data models are used in multimedia databases.

**Source:** Block 1, Unit 3 (3.4.1 Programming Languages – Object Oriented Languages); Block 3, Unit 11 (11.5 VB.NET; 11.6 Java).

### (b) Data Models
- **Meaning:**
  - A **data model** shows the different views of data and the relationships among them.
  - **Data modelling** is the process of creating a visual representation of an information system's data: what data is stored, how it is grouped, its formats and attributes, and how it relates.
  - It is built around business rules collected from stakeholders. It works like an architect's blueprint.
- **Three levels:**
  1. **Conceptual model:** What the system contains: entities, relationships and business rules (e.g. Time, Product, Store, Sales).
  2. **Logical model:** Attributes, data types and relationships, without technical storage details.
  3. **Physical model:** The actual database schema: tables, columns, primary and foreign keys, DBMS-specific settings.
- **Classification:**
  - **Record-based models:**
    - *Hierarchical:* tree structure, e.g. IBM's IMS, once common in banking.
    - *Network:* many-to-many links, e.g. IDMS and ADABAS.
    - *Relational:* tables, e.g. Oracle, SQL Server, MySQL, designed through ER diagrams and normalisation.
  - **Object-oriented models:** Objects and classes, suited to multimedia and hypertext data.
  - **Dimensional models:** Fact and dimension tables (star and snowflake), designed for fast retrieval in data warehouses and OLAP.
- **ER model concepts:** entity, attribute, relationship.
- **Benefits:**
  - fewer development errors;
  - consistent design and documentation;
  - better performance;
  - easier data mapping;
  - better communication between developers and business teams.
- **Tools:** erwin, ER/Studio, Enterprise Architect.

**Source:** Block 4, Unit 12 (12.6 Data Modelling).

### (c) Cyber Crime
- **Meaning:** Criminal activity that **targets or uses** a computer, network or networked device, by individuals or organised groups.
- **Types:**
  - e-mail fraud;
  - **phishing** and spam;
  - theft and misuse of personal or corporate data and identity;
  - **cyber-extortion and ransomware**;
  - **cyber-espionage** against government or company data;
  - **Denial-of-Service (DoS)** attacks;
  - spreading viruses and malware (Trojans, worms);
  - hacking and unauthorised access;
  - financial fraud;
  - online harassment.

  A successful attack can halt a business as credentials are lost and systems fall under criminals' control.
- **Legal framework in India:**
  - The **IT Act 2000** (amended) makes unauthorised access, data copying, introducing viruses, damaging or disrupting systems, denial of access and similar acts punishable and liable for compensation.
  - Companies Rules 2014 require secure electronic records.
  - RBI and SEBI require ISO/IEC 27001/27002 (and COBIT 5 for market institutions).
  - **CERT-In** (operational since January 2004) is the national agency for collecting and analysing cyber incidents, issuing alerts, taking emergency measures and coordinating response.
  - Cyber-crime cells accept complaints.
- **Cyber security** means the technologies, processes and controls used to protect systems, networks, programs, devices and data from attack:
  - firewalls and intrusion detection;
  - strong authentication (biometrics, OTP);
  - encryption;
  - patching;
  - antivirus;
  - access zones;
  - audit trails;
  - user awareness;
  - backup and disaster recovery.

**Source:** Block 2, Unit 6 (6.5 Ethics – IT Act 2000; 6.6 Protecting Computer Resources – Cyber Crime and Cyber Security, CERT-In).

### (d) Features of HTML
**HyperText Markup Language (HTML)** is the standard markup language for creating web pages. It was created in 1989; the latest version is HTML5. It is a subset of **SGML**. Its features are:
1. **Hypertext:** Documents contain **hyperlinks** that let the reader jump to another part of the page or to another document or site.
2. **Markup with tags and attributes:** Tags (e.g. `<p>`, `<h1>`, `<a>`) describe the structure of a document. Attributes (e.g. `href`, `src`) refine them.
3. **Simple to create:** Pages can be written in any plain ASCII text editor (unlike general SGML) and saved as `.htm` or `.html`.
4. **Platform-independent:** Any browser on any computer can read and display HTML.
5. **Command categories:**
   - *structural*: `<HTML>`, `<HEAD>`, `<TITLE>`, `<BODY>`;
   - *paragraph formatting*: paragraphs and headings;
   - *character formatting*: bold and italic;
   - *lists*: bulleted, numbered and definition lists;
   - *hyperlinking*;
   - *asset interaction*: images, sound, video, and Java applets.
6. **Multimedia integration:** Images, audio and video (native in HTML5).
7. **Forms:** Collect user input for e-commerce and portals.
8. **Works with other technologies:** CSS for styling and JavaScript for interactivity. XML and XHTML extend its ideas to data and stricter syntax.
9. **Not case-sensitive and forgiving:** Browsers tolerate minor errors.

Basic structure:
```
<HTML>
<HEAD><TITLE>Document title</TITLE></HEAD>
<BODY> Document text </BODY>
</HTML>
```

**Source:** Block 3, Unit 11 (11.7 Overview and Features of HTML).

### (e) Genetic Algorithms
- **Meaning:**
  - **Stochastic** search and optimisation algorithms, first proposed by **John Holland (1975)**.
  - Based on biological evolution and Darwin's "**survival of the fittest**": members that adapt well are selected to reproduce, and poor performers die without offspring.
- **Process:**
  1. Start with a population of candidate solutions (data structures, e.g. bit strings).
  2. Let each perform the task and **rate its fitness**.
  3. **Discard** poor performers.
  4. **Mate** the better ones to produce offspring, forming a new generation.
  5. Repeat until only the highest-performing structures remain.
- **Genetic operators:**
  - **Mating (crossover):** Pick a random bit position and join the head of one parent to the tail of the other. With crossover after bit 5, `xxxxxxxx` and `yyyyyyyy` give `xxxxxyyy` and `yyyyyxxx`.
  - **Inversion:** Move the tail of a string to its head. Inversion at bit 6 of `abcdefgh` gives `ghabcdef`.
  - **Mutation:** Randomly alter bits so that the whole search space is reachable and the search does not get stuck in local optima.
- **Business applications:**
  - intelligent search: games, VLSI circuit routing, robot navigation planning;
  - **optimisation:** travelling salesman (vehicle routing), job-shop scheduling, timetabling, portfolio selection;
  - machine learning with neural networks (adaptive control);
  - **data mining:** hypothesis testing and refinement, decision-tree induction, event prediction;
  - classification and evaluating the fitness of other algorithms.
- **Strength:** Finds good, near-optimal solutions to complex problems where exact methods are impractical.

**Source:** Block 4, Unit 14 (14.7 Genetic Algorithms).
