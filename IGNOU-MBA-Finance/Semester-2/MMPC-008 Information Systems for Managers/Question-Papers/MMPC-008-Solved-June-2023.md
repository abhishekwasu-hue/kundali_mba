# MMPC-008: Information Systems for Managers
## Solved Question Paper – Term-End Examination, June 2023

**Programme:** Management Programme (MP)
**Time:** 3 Hours | **Maximum Marks:** 100

**Note:** (i) Attempt any five questions. (ii) All questions carry equal marks.

> All seven questions, including all five short-note options in Q7, are answered below.

---

## Q1. "A network system consists of hardware components as well as software components." Explain, in view of the statement, some of the hardware components.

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

### How the hardware fits together
In a typical office LAN:
1. Client PCs and servers each have a NIC.
2. They are cabled (or connected by Wi-Fi access points) to a **switch**.
3. The switch connects to a **router**, which links the LAN to other branches (MAN/WAN) and to the Internet through a modem or leased line.
4. A **firewall** sits at the boundary to filter traffic.

This hardware is controlled by software components: the network operating system, the protocols (TCP/IP) and client/server applications. Hardware and software together make the network work.

### Conclusion
The choice of servers, media, switches, routers and security devices decides a network's speed, reach, reliability and security. Managers should match these components to the organisation's size, traffic and security needs.

**Source:** Block 1, Unit 4 (4.3 Components of a Network; 4.4 Types of Networks; 4.7 Client/Server Architecture).

---

## Q2. What do you understand by integrated software applications? Write some of its advantages and business utility.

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

## Q3. Write a brief note on Java environment. Also, explain the structure of Java program.

### Java in brief
Java is a high-level, general-purpose, **object-oriented** language. It was developed by Sun Microsystems in 1991 and released in 1995; Oracle acquired Sun in 2010. Its key feature is **platform independence**:
- The compiler turns source code into **bytecode**.
- The **Java Virtual Machine (JVM)** on any platform interprets that bytecode.
- So a program "Writes Once, Runs Anywhere" (WORA).

### The Java environment
The Java environment is the set of tools, libraries and runtime software used to develop and run Java programs. It has three main parts.

**1. Java Runtime Environment (JRE)**
- Also called the Java Runtime, JVM, Java Add-on or Java Plug-in.
- A software layer that runs on top of the operating system. It provides the class libraries and other resources a Java program needs to run.
- At its heart is the **JVM**, which interprets bytecode into machine code for the particular computer. The **Just-In-Time (JIT) compiler** improves performance.

**2. Java Development Kit (JDK): development tools**
| Tool | Purpose |
|---|---|
| **javac** | Java compiler: translates source code (.java) into bytecode (.class) |
| **java** | Java interpreter: runs applications and applets by reading bytecode |
| **appletviewer** | Runs and debugs applets without a web browser |
| **javadoc** | Generates HTML documentation from source code |
| **javah** | Produces header files for native methods |
| **javap** | Disassembler: converts bytecode into a program description |
| **jdb** | Java debugger: finds errors |
| **jar** | Creates and manages Java Archive (JAR) files |
| apt, extcheck | Annotation processing; detecting JAR conflicts |

How a program is built and run:
1. Write the source code.
2. Compile it with **javac** into a class file (bytecode).
3. Run it with **java** (the JVM) to get the output.
4. Use **javadoc** to produce documentation and **jdb** to debug.

**3. Java Standard Library (JSL): Application Programming Interface**
Hundreds of classes and methods are grouped into functional packages:
1. **Language support package:** classes for the basic features of Java.
2. **Utilities package:** utility functions such as date and time.
3. **Input/output package:** input and output handling.
4. **Networking package:** communication over intranets and the Internet.
5. **AWT package:** the Abstract Window Toolkit, for platform-independent GUIs.
6. **Applet package:** for creating **applets**, small programs downloaded from a server and run in a Java-enabled browser on the client.

### Structure of a Java program
| Section | Use | Required? |
|---|---|---|
| **Documentation section** | Comments giving the program name, author, date, purpose. The compiler ignores them. | Optional (recommended) |
| **Package statement** | Declares the package the class belongs to, e.g. `package payroll;`. Placed just after the documentation. | Optional |
| **Import statements** | Bring in classes from other packages, e.g. `import java.util.Scanner;` | Optional |
| **Interface statement** | Declares an interface (constants and method declarations only), using `interface`. | Optional |
| **Class definitions** | The heart of the program. No Java program can exist without a class. | Essential |
| **Class variables and constants** | Declared just after the class definition. | As needed |
| **Main method class** | `public static void main(String[] args)`. Execution of every Java application starts here. | Essential |
| **Methods and behaviours** | Define the functionality: the instructions executed at run time. | As needed |

**Example:**
```java
/* Documentation: Program to display interest; Author: Student; Date: ... */
package finance;                 // package statement
import java.util.Scanner;        // import statement

public class Interest {          // class definition
    static double rate = 0.08;   // class variable

    static double interest(double p, int years) {   // method
        return p * rate * years;
    }

    public static void main(String[] args) {        // main method
        System.out.println("Interest = " + interest(10000, 2));
    }
}
```
Rules to note:
- Source files have the extension **.java**.
- If a file contains several classes, the file name must match the class that contains `main()`. Here it is `Interest.java`.
- After compilation, the bytecode is in `Interest.class`.
- Running the program prints `Interest = 1600.0` (10,000 × 0.08 × 2).

**Source:** Block 3, Unit 11 (11.6 Overview and Features of Java – Java Environment, Table 11.2 Java Development Tools, Java Standard Library, Structure of Java Program).

---

## Q4. "Neural network is a set of connected input-output units where each connection has a weight associated with it." Explain the concept of neural networks. Also, write some business applications of neural networks.

*(The printed paper says "neutral network". The question is about **neural** networks, as the quoted definition shows.)*

### Concept of a neural network
- **Meaning:** A neural network is a set of connected input/output units (nodes) in which **each connection has a weight** attached to it. It is a mathematical structure that can **learn** from data. Neural networks are mainly used for **prediction and classification**.
- **Biological analogy:** The nervous system is made of neurons joined by nerve fibres. Each neuron receives signals from its neighbours, processes them and passes them on. An **artificial neural network (ANN)** is the electrical analogue: nodes receive inputs, combine them with weights and pass the result forward.
- **Single node:** Inputs x₁, x₂ … xₙ are multiplied by weights w₁, w₂ … wₙ. A **combination function** sums them, Y = Σ xᵢwᵢ, and an activation function turns the sum into the node's output.
- **Multilayer network:**
  1. The measured attributes of the training data form the **input layer**.
  2. Their weighted outputs feed one or more **hidden layers**.
  3. The weighted outputs of the last hidden layer go to the **output layer**, which gives the network's prediction.
  - The weights between layers are written wᵢⱼ.
  - A network with **one** hidden layer is called a **two-layer** network; with **two** hidden layers, a **three-layer** network.
- **Training (learning):** The network is shown past data whose outcomes are known. The weights are repeatedly adjusted until the network predicts the target variable as well as possible. The trained network is then used on new cases.
- **How it differs from statistical modelling:** A neural network finds its rules **from the data**. A statistical model assumes a **pre-specified functional form**, e.g. linear regression.
- **Strengths:**
  - derives meaning from complicated or imprecise data;
  - finds patterns and trends that humans and other techniques may miss;
  - well suited to forecasting.
- **Limitations (Berry and Linoff):**
  - The model is a set of complex equations that is **opaque** to humans (a "black box"). Neural networks are a good choice when results matter more than understanding how the model works.
  - They do not work well with hundreds or thousands of input features. **Decision trees** can first pick out the important variables.
  - They need large, good-quality training data and computing power.

### Business applications
1. **Investment analysis:** Predicting movements in stock prices and currencies from past data. Neural networks have become successors to linear models here.
2. **Engine and machine monitoring:** Vibration and sound levels of aircraft engines are used to forecast faults (predictive maintenance).
3. **Targeted marketing:** A mapping is learnt from customer data to past responses and used to direct further mail-shots, which raises response rates and cuts cost.
4. **Medical diagnosis:** Diagnostic expert systems recommend treatment.
5. **Criminal investigation:** Classifying voices from speech features of suspects.
6. **Robotics and control:** Path planning, automation and scheduling.
7. **Knowledge acquisition** for expert systems (fuzzy neural nets), **face recognition** and **computer vision**.
8. **Finance and banking:** Credit scoring and loan-default prediction, credit-card **fraud detection** and customer-churn prediction. These are standard data-mining uses of the technique.
9. **Machine learning and deep learning:** Networks with many hidden layers ("deep learning") power speech recognition, image recognition, chatbots and recommendation engines.

### Conclusion
Neural networks let a computer learn from experience, much as people do. They are a core technique of artificial intelligence and data mining wherever large historical datasets exist and accurate prediction matters more than explaining the model.

**Source:** Block 4, Unit 14 (14.5 Neural Networks – Figures 14.3 and 14.4; Business applications of Neural Networks); Unit 13 (13.10 Data Mining Techniques); Unit 15 (15.8 Machine Learning).

---

## Q5. "Information handling in an organization should be a systematic process." Explain in view of statement, the role of information system in management.

### Information handling as a systematic process
Every system has three components: **input → processing → output**. The components are connected and interdependent. In a business information system:
- **Input:** data and instructions, from data files, the Internet or manual entry.
- **Processing:** done according to defined instructions.
- **Output:** information that supports operational and managerial decisions.

Generating, processing, managing and communicating information on time are linked activities. They therefore need a **systematic approach**. Since business decisions rest on the information available, care must be taken to have the right information.

### Why managers must understand information systems
- The money spent on IS should have a positive effect on profit.
- IS increases business awareness, promotes **business re-engineering** and supports **total quality management**.
- Managers who do not understand IS may waste large sums automating ineffective processes. At the extreme, poor management of IS can cause a company to fail.

### Role of information systems in management
1. **Supporting decision-making:** Management is mainly decision-making. Planning, organising, coordinating, directing and controlling all involve decisions. IS helps managers take **right decisions at the right time** to achieve organisational objectives.
2. **Serving each level of management (Figure 7.4):**
   - *Operational level:* handles large volumes of internal data, mostly through transaction processing and office automation systems, e.g. daily scheduling, payroll, leave records, sales analysis.
   - *Middle (tactical) level:* needs less but summarised information, through MIS reports, e.g. production bottlenecks, variance analysis, performance appraisal, advertising decisions.
   - *Top (strategic) level:* needs a few vital internal figures and much **external** information, through DSS and EIS, e.g. new plant location, alternative financing, welfare policy, competitor surveys (Table 7.1).
3. **Integrating functional areas:** A **centralised master database** serves marketing (order entry, billing, forecasting), finance (budgets, cost accounting, receivables, payroll), HRM (recruitment, training, compensation) and operations (inventory, capacity and requirement planning). The database should be networked and shared, normalised, automatically updated and quick to query. This **information flow** links all levels.
4. **Meeting competition:** IS helps the organisation respond to competitive challenges and seize business opportunities, whatever its size.
5. **Integrating strategy with past knowledge:** Knowledge from past experience helps managers align business strategy.
6. **Environmental awareness:** IS brings in information on external factors (economic, market, environmental, labour) so managers can react in time.
7. **Knowledge creation and innovation:** Information management builds the information capabilities of individuals. Its effectiveness is measured by the knowledge and innovation it produces.
8. **Control:** Comparing actual results with plans (budgets, variances, exception reports) lets managers take corrective action.

### Perspectives on information
- **Managers** use information as an *object* (explicit knowledge) and as a *construct* (tacit knowledge).
- **The organisation** treats information as a *resource*, a *commodity*, a *perception of patterns* and a *constitutive force* for meeting internal and external change.

### Conclusion
"The organisation expands in the direction of information expansion." A systematic IS turns scattered data into timely, relevant information for every level and function. It thereby improves decisions, coordination, control and competitiveness.

**Source:** Block 2, Unit 7 (7.4 Information in Managerial Functions; 7.5 Information Systems in Management – Figures 7.4, 7.5 and Table 7.1).

---

## Q6. What are data models? How would you classify the data models? Explain them with the help of an example.

### Meaning
- **Data model:** A representation of the **different views of data and the underlying relationships among them**.
- **Data modelling:** The process of creating such a model for an information system. It gives a visual picture of the whole system or part of it, showing:
  - what data is used and stored;
  - how data elements relate;
  - how data is grouped and organised;
  - formats and attributes.
- **How it is built:** Around **business needs and rules**, gathered from stakeholders and users, which are translated into data structures and then into a database design. It is like an architect's blueprint or a roadmap.
- **Benefits:**
  - fewer errors in software and database development;
  - consistent documentation and design across the enterprise;
  - better application and database performance;
  - easier data mapping;
  - better communication between developers and business teams.
- **Tools:** erwin Data Modeler, ER/Studio, Enterprise Architect, Open ModelSphere.

### Classification 1: by level of abstraction
1. **Conceptual data model:**
   - The highest-level view. It shows *what* the system will contain, how it is organised, and which business rules apply.
   - Includes entity classes, their characteristics and constraints, relationships, and security and integrity requirements.
   - Created while gathering initial requirements.
   - Example: entities *Time, Product, Store, Sales*.
2. **Logical data model:**
   - More detail: attributes, data types and lengths, and relationships among entities, without technical storage details.
   - Example: Product has Product ID, Description, Category, Unit Price. Sales has Product ID (FK), Store ID (FK), Date (FK), Items Sold, Sales Amount.
3. **Physical data model:**
   - The least abstract. It gives the actual **schema**: tables, columns, data types (e.g. INTEGER(10), VARCHAR(30)), primary and foreign keys, associative tables, and DBMS-specific settings such as performance tuning.
   - Ready to implement in a relational database.

The process moves from conceptual to logical to physical.

### Classification 2: by data structure
**A. Record-based models**
1. **Hierarchical model:**
   - The early model of the 1970s. Data is organised as a **tree** (parent–child, one-to-many).
   - Example: IBM's **IMS**, widely used in banking.
   - Less efficient for complex relationships, but the hierarchical idea survives in XML and GIS.
2. **Network model:**
   - Developed because the hierarchical model could not represent items that exist at two levels.
   - Allows **many-to-many** links: a record can have several parents.
   - Examples: IDMS, ADABAS, DBMS-10. Used in telecom and manufacturing.
   - Powerful but complex.
3. **Relational model:**
   - Data is held in **tables (relations)** of rows and columns, linked by keys.
   - Simple and elegant, and the basis of almost all commercial DBMS (RDBMS): dBase, Oracle (11g–19c), SQL Server, MySQL.
   - Designed in two steps: **ER modelling** (entities, attributes and relationships in ER diagrams) and **normalisation** (removing redundancy).

**B. Object-oriented data model**
- Became popular in the mid-1990s with object-oriented programming.
- Data is stored as **objects**, abstractions of real-world entities with attributes and methods, grouped in **class hierarchies** with inheritance.
- Supports complex relationships and is used for multimedia and hypertext databases.
- Removes more redundancy, so it uses less storage, but is less simple than ER modelling.
- **Object-relational** databases combine the two approaches.

**C. Dimensional data model**
- Designed for **fast retrieval and analysis** in data warehouses and OLAP.
- **Fact tables** (measures) are surrounded by **dimension tables** (time, product, location), in **star** or **snowflake** schemas.
- Deliberately accepts redundancy for reporting speed, whereas ER and OO models aim at efficient storage.

### Illustration with an example: a retail sales system
Take a retailer that records sales of products in its stores.
- **Conceptual model:** entities *Product*, *Store*, *Time* and *Sales*. Rule: a store sells many products, and a product is sold in many stores.
- **Logical model:**
  - Product (Product ID, Description, Category, Unit Price)
  - Store (Store ID, City, Region)
  - Sales (Product ID, Store ID, Date, Items Sold, Sales Amount)
- **Physical model:** `PRODUCT(product_id INTEGER(10) PRIMARY KEY, description VARCHAR(30), ...)`, and `SALES` with foreign keys to PRODUCT and STORE, implemented in a particular RDBMS.

The same data under each structural model:
- **Hierarchical:** Region → Store → Sales records, a tree. A product sold in many stores must be repeated under each store.
- **Network:** A Sales record has two "parents", Store and Product, which removes that repetition.
- **Relational:** Three tables linked by keys. A query such as "total sales of Category X in Region Y" is a simple join.
- **Object-oriented:** A *Product* object holds its attributes and methods such as `applyDiscount()`. A *PerishableProduct* subclass inherits from it.
- **Dimensional:** A *Sales* fact table (items sold, amount) is surrounded by Product, Store and Time dimension tables in a star schema. This allows fast "sales by month by region" analysis in the warehouse.

### ER model concepts
- **Entity:** a real-world object, e.g. Employee.
- **Attribute:** a property, e.g. name or date of birth.
- **Relationship:** an association, e.g. *works in* a department, with cardinality 1:1, 1:N or M:N.

**Source:** Block 4, Unit 12 (12.6 Data Modelling; 12.7 Attributes in Tables; 12.8 Developments in Database).

---

## Q7. Write short notes on any three of the following: (a) Computer Aided Decision-Making (b) Executive Information System (c) Intranets and Extranets (d) Online Analytical Processing (OLAP) (e) Cyber crime

### (a) Computer Aided Decision-Making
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

### (b) Executive Information System (EIS)
- **Meaning:** An EIS is a support system for an organisation's **senior executives**. It is a kind of decision support system. It gives easy access to the key internal and external data needed to achieve **strategic goals**. It is used to monitor organisational performance and to spot opportunities and problems.
- **Nature of decisions:** It supports unscheduled, often **unstructured**, strategic decisions that affect the direction of the organisation. Much of the information it needs is external, unstructured and uncertain.
- **Key characteristics:**
  1. **Detailed data:** It can draw on the existing database. Executives can drill down from summaries to details.
  2. **Integrates internal and external data:** Summary data from internal systems (TPS, MIS) is combined with external intelligence on markets, competitors and the economy.
  3. **Presents information graphically:** Charts, dashboards and exception indicators make analysis easy.
  4. **Trend analysis:** It helps executives make predictions from trend data.
  5. **Easy to use:** Minimal training is needed, and senior managers use it directly.
- **EIS vs MIS vs DSS:**
  - MIS gives structured, periodic reports for tactical managers.
  - DSS supports semi-structured or unstructured problems with models and what-if analysis.
  - EIS serves top management with summarised, external-oriented, graphical information.
- **Technology:** Corporate intranets and the Internet now connect all branches, so executives and employees can reach company data from anywhere.
- **Examples:** CEO dashboards showing sales, margins, cash and market share, with alerts for exceptions.

**Source:** Block 2, Unit 7 (7.10.3 Executive Information System; 7.10.4 Difference between MIS, DSS and EIS).

### (c) Intranets and Extranets
- **Intranet:**
  - A **private** network that connects an organisation's internal computing resources. It uses Internet technology (TCP/IP, web browsers) but is accessible only to authorised employees and others the firm allows.
  - It runs **behind the company firewall**, which acts as a gatekeeper. Employees can go out to the Internet, but outsiders cannot come in.
  - **Uses:**
    - corporate news, product information, employee manuals and policies;
    - telephone directories, health-insurance and benefit details, calendars;
    - e-mail and collaboration, project management;
    - self-service, e.g. changing benefit choices;
    - checking inventory levels from one's desk;
    - increasingly, a front end to TPS and MIS.
- **Extranet:**
  - A private network that works like an intranet but is opened to selected **outsiders**: customers, suppliers, dealers and partners.
  - Access is secure and password-controlled.
  - **Uses:**
    - giving customers detailed product descriptions, FAQs, maintenance and warranty information, and service and sales contacts at a single interactive site, replacing scattered and outdated paper manuals;
    - letting suppliers and dealers check orders, inventory and payments (B2B and supply-chain collaboration).
- **Comparison:**

| Basis | Intranet | Extranet | Internet |
|---|---|---|---|
| Users | Employees | Employees plus authorised partners and customers | Anyone |
| Access | Internal, behind the firewall | Controlled external access | Public |
| Purpose | Internal communication and sharing | Inter-organisational collaboration and customer service | Global information and commerce |

- **Benefits:** low cost (standard web tools), faster communication, less paper, up-to-date information and better coordination. The main concern is security.

**Source:** Block 3, Unit 9 (9.3.2 Communication Systems – Intranets and Extranets); Block 1, Unit 4 (4.4 Types of Networks – Intranet; 4.5 Advantages of using Intranet and Internet).

### (d) Online Analytical Processing (OLAP)
- **Meaning:**
  - The term was coined by **E. F. Codd (1993)** for applications that let users **interactively analyse data in a multidimensional format**, often across time periods, to uncover the business information hidden in it.
  - It converts raw data into business information through multidimensional analysis, showing strengths, weaknesses, trends and their causes.
  - It is the "intelligence" that works on the data warehouse, which is the enterprise's "memory".
- **Key features:**
  - multidimensional views of data (e.g. product × region × time);
  - calculation-intensive capability;
  - **time intelligence**;
  - easy GUI with drill-down, roll-up and slice-and-dice;
  - client/server architecture.
- **Architecture:** An OLAP engine (analytical processing logic plus data-processing logic) acts as a front end to the data warehouse. Spreadsheet plug-ins, query tools and other GUIs access it.
- **Types:**
  - **MOLAP:** data stored in a multidimensional cube.
  - **ROLAP:** works directly on a relational data warehouse through metadata.
  - **HOLAP:** a hybrid of the two.
  - **Desktop OLAP:** limited analysis on the user's machine.
- **OLAP vs data mining:** OLAP **reports on the past** ("What were sales by territory last quarter versus target?"). Data mining **predicts the future** ("What are anticipated sales next year?").
- **OLAP vs OLTP:** OLAP is for analysis of historical, aggregated data. OLTP handles day-to-day transactions.

**Source:** Block 4, Unit 13 (13.8 On-Line Analytical Processing; 13.10 Data Mining).

### (e) Cyber Crime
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
