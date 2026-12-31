# MMPC-008: Information Systems for Managers — Solved Paper, June 2023

*3 hours · 100 marks · attempt any five of seven questions · 20 marks each · weightage 70%*

## Paper at a glance (या पेपरमध्ये काय विचारले)

| Q | Topic | Unit | Type | Asked in how many papers |
|---|---|---|---|---|
| Q1 | Hardware components of a network | 4 | Theory | 2 of 9 |
| Q2 | Integrated software applications: advantages, business utility | 8 | Theory | 4 of 9 |
| Q3 | Java environment and structure of a Java program | 11 | Theory | 3 of 9 |
| Q4 | Neural networks: concept and business applications | 14 | Theory | 2 of 9 |
| Q5 | Role of information systems in management | 7 | Theory | 2 of 9 |
| Q6 | Data models and their classification | 12 | Theory | 3 of 9 |
| Q7 (a) | Computer aided decision making | 1 | Short notes | 2 of 9 |
| Q7 (b) | Executive Information System | 7 | Short notes | 1 of 9 |
| Q7 (c) | Intranets and extranets | 4, 9 | Short notes | 3 of 9 |
| Q7 (d) | OLAP | 13 | Short notes | 2 of 9 |
| Q7 (e) | Cyber crime | 6 | Short notes | 2 of 9 |

*Counted from all 9 papers, June 2022 to June 2026. A topic is counted once per paper, as a long question or a short note.*

> **परीक्षेत लिहिताना:** आधी १० मिनिटे पेपर वाचा आणि सातपैकी पाच प्रश्न निवडा. प्रत्येक उत्तराला ३३ मिनिटे द्या आणि शेवटची ५ मिनिटे उत्तरे तपासायला ठेवा: १० + ५ × ३३ + ५ = १८० मिनिटे. Q2 आणि Q6 हे विषय अनेक पेपरमध्ये आले आहेत, म्हणून ते आधी पाहा. Q3 मध्ये छोटा प्रोग्राम लिहावा लागतो; तो पाठ असेल तरच निवडा. Q7 मधील तीन टिपा नीट येत असतील तर तोही चांगला पर्याय आहे.

## Q1. “A network system consists of hardware components as well as software components.” Explain, in view of the statement, some of the hardware components. (संगणक एकमेकांना जोडायला लागणारी यंत्रे आणि त्यांची कामे) [20 marks]

> **In short:** A network needs devices that send, carry, direct and protect data. The main ones are server, client, NIC, cable or wireless link, hub, switch, router and firewall.

### Introduction

A **network** (एकमेकांना जोडलेले संगणक व साधने) is a group of computers and other devices joined together. They share data, printers and software. As the statement says, a network needs both hardware and software. Hardware is the part we can touch. Software tells this hardware how to work.

### The two parts of a network (यंत्रे आणि ती चालवणारे सॉफ्टवेअर)

- **Hardware components:** server, client, network card, cables, hub, switch, router and firewall.
- **Software component:** the **network operating system, NOS** (नेटवर्कवरील वापरणारे व साधने सांभाळणारे सॉफ्टवेअर). It controls the network and lets users share resources. Microsoft Windows Server and Linux are examples.

If the hardware is good but there is no NOS, the devices cannot share anything. If the NOS is good but the cable is cut, no data can move. So both are needed. This answer explains the hardware.

```mermaid
flowchart LR
    A["Client with NIC"] --> B["Switch"]
    B --> C["Router"]
    C --> D["Firewall"]
    D --> E["Internet"]
```

*Figure: Path of data from an office computer to the Internet; the server is also joined to the switch (draw this in the exam)*

### Main hardware components (प्रत्येक यंत्राचे काम)

1. **Server or host** (इतरांना माहिती व सेवा देणारा संगणक). It keeps the data and services that others need. A file server stores common files, and a print server controls a shared printer.
2. **Client** (सेवा मागणारा, वापरणाऱ्याचा संगणक). It asks the server for data and shows it to the user. An office computer or a phone can be a client.
3. **Network interface card, NIC** (संगणकाला नेटवर्कशी जोडणारे कार्ड). It is the link between the computer and the cable. It is now built into almost every computer.
4. **Circuit or medium** (संदेश ज्या तारेतून किंवा लहरीतून जातो). This is the path of the data. It can be copper wire, **optical fibre** (प्रकाशाने अतिवेगाने माहिती नेणारी काचेची तार), microwave or wireless. Optical fibre carries much more data than copper.
5. **Hub.** It joins the computers of a small network. It sends every message to all connected devices, even if only one needs it. So it is cheap but slow. It is called a "dumb switch".
6. **Switch** (संदेश फक्त योग्य संगणकाला देणारे यंत्र). It also joins computers in one network. But it knows the hardware address of each device, called the **MAC address**. It sends the message only to the right device, so the network is faster.
7. **Router** (संदेशाला योग्य मार्ग दाखवणारे यंत्र). It joins two or more different networks. It reads the **IP address** (नेटवर्कवरील यंत्राचा पत्ता) and chooses the best path. Data can pass through many routers before it reaches its place.
8. **Firewall** (नको असलेल्यांना बाहेर रोखणारा पहारेकरी). It stands between the firm's network and the Internet. It checks incoming and outgoing data by fixed rules and stops what is not allowed. It can be a device or software.

### Hub, switch and router compared (तिघांतील फरक)

Students often mix up these three devices, so a table is useful.

| Point | Hub | Switch | Router |
|---|---|---|---|
| Sends data to | All devices | Only the right device | The next network |
| Address used | None | MAC address | IP address |
| Direction | Half duplex (एका वेळी एकाच बाजूने) | Full duplex (दोन्ही बाजूंनी एकाच वेळी) | Full duplex |
| Joins | Devices in a small LAN | Devices in a LAN | Different networks |
| Speed | Lowest | High | High, on the best path |

*Table: Hub, switch and router compared (draw this in the exam)*

### Example

**Example** *(hypothetical)*. A co-operative bank in Satara has one head office and 12 branches.

- In every branch, five computers (clients) have a NIC and are joined by cable to one switch.
- The switch is joined to a router. The router sends data to the head office by optical fibre.
- The head office has a server with all account data.
- A firewall protects the server from outsiders.

When a clerk opens a customer's account, the request goes from client to switch, router, firewall and server. The answer returns by the same kind of path within seconds.

### How a manager chooses the hardware

1. **Size:** a small office needs one switch; a firm with branches also needs routers.
2. **Amount of data:** video and heavy files need optical fibre.
3. **Safety:** any network joined to the Internet needs a firewall.
4. **Growth:** the switch should have spare ports for new computers.

### Conclusion

Each hardware component has one clear job: to ask, serve, connect, direct or protect. The speed and safety of the network depend on choosing them well. But hardware alone is not a network. The network operating system must control it, just as the statement says.

> **मराठीत समजून घ्या:** पोस्टाची व्यवस्था आठवा. पत्र लिहिणारा म्हणजे client आणि माहिती देणारे कार्यालय म्हणजे server. रस्ता म्हणजे तार किंवा optical fibre. गावातील पोस्टमन पत्र फक्त योग्य घरात देतो; तो switch. पत्र कोणत्या शहरातून पुढे पाठवायचे हे ठरवणारे मोठे कार्यालय म्हणजे router. संशयास्पद पाकीट तपासून थांबवणारा रक्षक म्हणजे firewall. यांपैकी एक जरी नसेल तरी पत्र नीट किंवा सुरक्षित पोहोचत नाही.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - किमान सात hardware components लिहा आणि प्रत्येकाचे काम एका वाक्यात सांगा.
> - Hub, switch, router यांचा तक्ता काढा. Switch MAC address वापरतो आणि router IP address वापरतो; हे उलट लिहू नका.
> - Software component म्हणून NOS चा उल्लेख दोन ओळींत करा; मुख्य भर hardware वर ठेवा.

*📘 Source: Block 1, Unit 4 "Networking Technologies" — §4.3; Unit 2 "Computer Systems and Smart Devices" — §2.7*

## Q2. What do you understand by integrated software applications? Write some of its advantages and business utility. (सर्व विभागांचे एकच सॉफ्टवेअर: अर्थ, फायदे आणि व्यवसायातील उपयोग) [20 marks]

> **In short:** Integrated software joins all departments on one shared database. It gives real-time information, lower cost, better control and faster decisions.

### Introduction

In many firms, each department once had its own software. Sales, stock and accounts figures did not match, and reports came late. To solve this, firms joined their separate programs into one system. Such software is called integrated software.

### Meaning of integrated software applications (वेगळे प्रोग्राम एकत्र जोडणे)

"Integration" means joining parts into one whole. **Integrated software applications** (सर्व विभागांना एकाच माहितीसाठ्यावर जोडणारे सॉफ्टवेअर) bring all the information of a business into one framework. Data is entered once and shared by every department.

The main parts are:

1. **ERP, Enterprise Resource Planning** (सर्व विभाग एकाच माहितीसाठ्यावर चालवणारे सॉफ्टवेअर). It joins planning, production, sales, finance and human resources. The research firm Gartner coined the term around 1990.
2. **CRM, Customer Relationship Management** (ग्राहकाची माहिती ठेवून त्याच्याशी नाते टिकवणे). It records every contact with a customer, in sales or service.
3. **SCM, Supply Chain Management** (कच्च्या मालापासून ग्राहकापर्यंतचा प्रवास सांभाळणे). It controls the flow of goods and information from supplier to customer.
4. **BPR, Business Process Re-engineering** (जुनी कामपद्धत मोडून नव्याने आखणे). It redesigns old work steps before or while the system is installed.

Two more tools support them. **Business intelligence** (आकड्यांतून धंद्याला उपयोगी अर्थ काढणारी साधने) helps in forecasts. Project management systems track tasks, time and cost.

```mermaid
flowchart TD
    A["ERP: one shared database"] --> B["CRM: customers"]
    A --> C["Finance"]
    A --> D["Production and stock"]
    A --> E["SCM: suppliers"]
    A --> F["Human resources"]
    A --> G["BI: reports"]
```

*Figure: All departments joined to one database (draw this in the exam)*

SAP S/4HANA, Oracle E-Business Suite, Microsoft Dynamics 365 and Tally are examples.

### Advantages (एकत्र जोडल्याने होणारे फायदे)

1. **One correct set of data.** Data is entered once. There is no repeated work, and figures of all departments match.
2. **Real-time information** (घटना घडताच मिळणारी माहिती). Managers do not wait for monthly reports, so decisions are faster.
3. **Lower cost.** Steps that add no value and extra paper work are removed.
4. **Better use of the four Ms:** materials, machines, men and money. The firm sees all four together and plans them well.
5. **Better customer service.** Customers get order status and payment messages at once.
6. **Transparency and control.** Every activity can be seen, and an **audit trail** (कोणी, कधी, काय बदलले याची नोंद) remains.
7. **Simple maintenance on the cloud.** The supplier looks after the servers, so the firm needs less equipment.

### Business utility (व्यवसायात नेमका कुठे उपयोग होतो)

| Area | How integrated software is used |
|---|---|
| Finance | Accounts and budgets are updated with every sale and purchase |
| Production | The production plan follows actual orders and stock |
| Purchase and stores | Material is ordered before it runs out |
| Sales and marketing | Orders, prices and customer history are on one screen |
| Human resources | Attendance, payroll and training records are together |
| Top management | One view of the whole business for strategy |

*Table: Business utility of integrated applications*

It also helps a firm to grow in **e-business** (सर्व व्यवसाय-प्रक्रिया इंटरनेटवरून चालवणे). The book gives four generations:

| Generation | What the firm does |
|---|---|
| 1st | Puts up a website |
| 2nd | Runs an online shop |
| 3rd | Links suppliers and customers through SCM and CRM |
| 4th | Runs the whole company on web-based ERP, BPR and project systems |

*Table: Four generations of e-business (draw this in the exam)*

### Example

**Example** *(hypothetical)*. A customer orders 20 chairs from a furniture maker's website.

1. CRM records the order and sends a message to the customer.
2. ERP checks the stock. Only 12 chairs are ready, so 8 are added to the production plan.
3. SCM orders the wood that is needed.
4. Finance prepares the invoice.

One entry by the customer starts all this work. Without integration, four departments would enter the same order four times.

### Points to take care of

The firm must plan well, involve users of every department and choose the right supplier. In a joined system, one small mistake can affect the whole business.

### Conclusion

Integrated software turns separate departments into one connected business. Its value lies in correct, shared and timely information. It is costly and needs planning. Yet a growing firm needs it to reduce cost and compete.

> **मराठीत समजून घ्या:** एका घरात आई, वडील आणि मुलगा प्रत्येकजण खर्चाची वेगळी वही ठेवतो. महिनाअखेर तिन्ही वह्या जुळत नाहीत आणि भांडण होते. मग सगळे एकच वही वापरू लागतात. कोणी दूध आणले की ते लगेच सर्वांना दिसते. कंपनीत विक्री, साठा, हिशेब आणि पगार यांची अशी एकच वही म्हणजे ERP. एकदाच नोंद करायची आणि सर्वांनी वापरायची, हीच यातील मुख्य कल्पना आहे.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - ERP मध्यभागी आणि सहा विभाग भोवती अशी आकृती काढा.
> - Advantages आणि business utility यांना वेगळी शीर्षके द्या; प्रश्नात दोन्ही विचारले आहेत.
> - ERP, CRM, SCM, BPR यांची पूर्ण नावे लिहा.

*📘 Source: Block 2, Unit 8 "Integrated Applications" — §8.3–8.5*

## Q3. Write a brief note on Java environment. Also, explain the structure of Java program. (जावा प्रोग्राम लिहायला-चालवायला लागणारी साधने आणि प्रोग्रामचे भाग) [20 marks]

> **In short:** The Java environment has tools (JDK), a running layer (JRE with JVM) and a ready library. A Java program has fixed sections, and a class and main() are essential.

### Introduction

**Java** is a high-level, object-oriented language. Sun Microsystems developed it and released it in 1995. Oracle bought Sun in 2010. Its best-known feature is "Write Once, Run Anywhere". This is possible because of the Java environment.

### The Java environment (जावासाठी लागणारी तीन साधने)

The **Java environment** is the set of tools, library and running software needed for a Java program. It has three parts.

**1. Java Development Kit, JDK** (प्रोग्राम लिहिण्याची व तपासण्याची साधने). It contains tools for the programmer.

| Tool | Use |
|---|---|
| javac | Compiler: changes the program into bytecode |
| java | Interpreter: runs the bytecode |
| appletviewer | Runs an applet without a browser |
| javadoc | Makes documents from the program's comments |
| jdb | Debugger: helps to find errors |
| jar | Joins many files into one archive file |

*Table: Main tools of the JDK*

**2. Java Runtime Environment, JRE** (प्रोग्राम चालवण्यासाठी लागणारा थर). It is a layer above the operating system. It gives the program all it needs to run. Its heart is the **Java Virtual Machine, JVM** (बाइटकोड चालवणारा संगणकातील आभासी संगणक).

**3. Java Standard Library** (आधीच लिहिलेले, लगेच वापरता येणारे प्रोग्रामचे भाग). It has hundreds of ready classes in six groups: language support, utilities, input/output, networking, AWT (for windows and buttons) and applet. An **applet** (वेब पानाच्या आत चालणारा छोटा जावा प्रोग्राम) runs inside a browser. (Modern browsers no longer run applets: not in the IGNOU book — addition.)

### How a Java program runs (लिहिण्यापासून निकालापर्यंत)

```mermaid
flowchart LR
    A["Source code .java"] --> B["javac compiler"]
    B --> C["Bytecode .class"]
    C --> D["JVM"]
    D --> E["Output"]
```

*Figure: From source code to output (draw this in the exam)*

The compiler does not make machine code directly. It makes **bytecode** (कोणत्याही यंत्रावर चालणारे मधले रूप). Windows, Linux and Mac each have their own JVM. Each JVM can run the same bytecode. So the program need not be written again.

### Structure of a Java program (प्रोग्राममध्ये कोणता भाग कुठे येतो)

| Section, in order | Use | Needed? |
|---|---|---|
| 1. Documentation | Comments: name, author, date, purpose | Optional |
| 2. Package statement (वर्गांच्या गटाचे नाव) | Names the group to which the class belongs | Optional |
| 3. Import statements | Bring in ready classes from other packages | As needed |
| 4. Interface statement (कामांची फक्त नावे सांगणारी यादी) | Lists constants and method names only | Optional |
| 5. Class definition (माहिती व काम यांचा साचा) | The body of the program | **Essential** |
| 6. Class variables | Values used by the class | As needed |
| 7. Main method | The program starts from here | **Essential** |
| 8. Other methods | Do the separate tasks | As needed |

*Table: Structure of a Java program (draw this in the exam)*

Two sections need special attention:

- **Class definition.** No Java program can exist without a class.
- **Main method.** `public static void main(String[] args)` is the starting point. The computer begins to work from this line.

### Example

**Example** *(hypothetical)*. This program finds simple interest on ₹50,000 at 8% for 2 years.

```java
// Documentation: finds simple interest
public class Interest {                         // class definition
    static double rate = 8;                     // class variable

    static double find(double p, double t) {    // method
        return p * rate * t / 100;
    }

    public static void main(String[] args) {    // main method
        System.out.println("Interest = " + find(50000, 2));
    }
}
```

**Output:** Interest = 8000.0, because 50,000 × 8 × 2 ÷ 100 = ₹8,000.

How the parts work here:

1. The first line is the documentation. The compiler ignores it.
2. `Interest` is the class. So the file name must be `Interest.java`.
3. `rate` is a class variable, and `find` is a method that calculates.
4. `main()` starts the program, calls `find` and prints the answer.

There is no package, import or interface line, because this small program does not need them.

### Conclusion

The JDK helps to write a program, the library gives ready parts, and the JRE runs the result on any computer. The structure keeps every program in a clear order. A manager need not write Java, but should know why one Java program can serve all branches.

> **मराठीत समजून घ्या:** स्वयंपाकघराचे उदाहरण घ्या. भांडी आणि सुरी म्हणजे JDK; त्यांनी पदार्थ बनवतो. तयार मसाले म्हणजे library; ते दर वेळी वाटावे लागत नाहीत. शेगडी म्हणजे JVM; ती गॅसची असो की विजेची, तीच पाककृती चालते. पाककृतीतही ठरलेला क्रम असतो: नाव, साहित्य, मग कृती. Java प्रोग्राममध्येही भाग ठरलेल्या क्रमाने येतात, आणि काम main() या ओळीपासून सुरू होते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - Source code, compiler, bytecode, JVM, output ही साखळी काढा.
> - Structure चे आठ भाग क्रमाने लिहा आणि class व main() हे दोन भाग आवश्यक आहेत असे स्पष्ट लिहा.
> - छोटाच प्रोग्राम लिहा आणि प्रत्येक ओळीपुढे तो कोणता भाग आहे ते लिहा. फाईलचे नाव main() असलेल्या class चेच असते.

*📘 Source: Block 3, Unit 11 "Computer Programming and Languages" — §11.6, Table 11.2*

## Q4. “Neutral network is a set of connected input-output units where each connection has a weight associated with it.” Explain the concept of neutral networks. Also, write some business applications of neutral networks. (उदाहरणांवरून शिकणारे मेंदूसारखे जाळे आणि त्याचे व्यवसायातील उपयोग) [20 marks]

> **In short:** A neural network learns from past examples by adjusting weights. Business uses it for prediction and recognition, such as loan risk, share prices and customer response.

*Note: the paper prints "neutral". The correct term is **neural** network, from "neuron", a nerve cell. Write "neural" in the exam.*

### Introduction

A small child learns to know a mango by seeing many mangoes. Nobody gives the child a formula. A neural network lets a computer learn in the same way, from examples. It is a part of **artificial intelligence** (यंत्राला माणसासारखा विचार करायला शिकवणे).

### Concept of a neural network (मेंदूच्या पेशींची संगणकीय नक्कल)

Our brain has nerve cells called neurons. Each neuron receives signals from others, processes them and passes them on. An artificial **neural network** (उदाहरणांवरून शिकणारे, जोडलेल्या बिंदूंचे जाळे) copies this idea with connected points called **nodes** (जाळ्यातील छोटे हिशेब करणारे बिंदू).

The statement has two main ideas:

1. **Connected input and output units.** Data enters at one side. It passes through the nodes, and an answer comes out at the other side.
2. **Weight of each connection** (ती माहिती किती महत्त्वाची याचे प्रमाण). An important input gets a large weight. A less important input gets a small one.

It is mainly used for **prediction** (पुढे काय होईल याचा अंदाज) and **classification** (कोणत्या गटात बसते ते ठरवणे).

### Structure of the network (तीन थर)

```mermaid
flowchart LR
    A["Input layer: known facts"] --> B["Hidden layer: weighs and adds"]
    B --> C["Output layer: the answer"]
```

*Figure: Three layers of a neural network; every link carries a weight (draw this in the exam)*

- **Input layer:** receives facts, such as income or age.
- **Hidden layer** (आतला, हिशेब करणारा थर): multiplies each fact by its weight and adds the results. There can be more than one hidden layer.
- **Output layer:** gives the prediction.

### How it learns (चुकीतून शिकणे)

1. The network gets past cases whose answers are known.
2. It gives its own answer for each case.
3. Its answer is compared with the real answer.
4. The weights are changed to reduce the error.
5. These steps are repeated many times, until the answers are good enough.

This is called **training** (जुन्या उदाहरणांवरून जाळ्याला शिकवणे). Then the network is used for new cases.

### Example of one node (एका बिंदूचा हिशेब)

**Example** *(hypothetical)*. A bank uses one node to judge a small loan. The rule is: approve if the total is 0.5 or more.

| Input (scale 0 to 1) | Value | Weight | Value × weight |
|---|---|---|---|
| Income score | 0.8 | 0.5 | 0.40 |
| Repayment history | 0.9 | 0.4 | 0.36 |
| Existing debt | 0.3 | −0.6 | −0.18 |
| **Total** | | | **0.58** |

*Table: Working of one node (draw this in the exam)*

The total is 0.40 + 0.36 − 0.18 = 0.58. It is more than 0.5, so the answer is "approve". Debt has a minus weight because it increases risk.

### Strengths and limits

- **Strength:** it finds patterns in complex data that people may miss. It finds the rule from the data itself.
- **Limit 1:** it cannot explain its answer. So it is called a **black box** (उत्तर मिळते, पण कारण कळत नाही).
- **Limit 2:** it does not work well with hundreds of inputs. A decision tree can first choose the important ones.

### Business applications (व्यवसायात कुठे वापरतात)

1. **Investment analysis.** It predicts the movement of shares and currencies from past data.
2. **Marketing.** It studies which customers replied to past letters. The next offer goes only to likely buyers.
3. **Machine monitoring.** It listens to the sound and vibration of aircraft engines and warns before a fault.
4. **Medical diagnosis.** It helps to identify a disease and suggest treatment.
5. **Face and voice recognition.** It is used in security and in crime investigation.
6. **Robots.** It helps a moving robot to find its path.
7. **Expert systems.** It gathers knowledge from old records for systems that give advice.
8. **Banking.** It is used for loan scoring and for finding card fraud. (not in the IGNOU book — addition)

### Conclusion

A neural network learns from experience, somewhat as people do. It is very useful where much past data exists and a good prediction matters most. But it cannot give reasons, so an important decision, such as refusing a loan, should also be checked by a person.

> **मराठीत समजून घ्या:** नवा भाजीवाला पहिल्या दिवशी चुकीची टोमॅटो घेतो. काही खराब निघाली की पुढच्या वेळी तो रंगापेक्षा कडकपणाला जास्त महत्त्व देतो. अनेक महिन्यांनंतर तो पाहताच सांगतो की हा टोमॅटो किती दिवस टिकेल. तो जे महत्त्व बदलत गेला तेच weight, आणि चुकांमधून शिकणे म्हणजे training. पण "तुला कसे कळले?" असे विचारले तर त्याला नेमके सांगता येत नाही; neural network चेही तसेच असते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - Input, hidden, output हे तीन थर काढा आणि बाणांवर "weight" लिहा.
> - एका node चा छोटा हिशेब लिहिला की कल्पना लगेच स्पष्ट होते.
> - किमान सहा उपयोग लिहा, प्रत्येकी एक ओळ. "Neutral" असे लिहू नका; योग्य शब्द "Neural" आहे.

*📘 Source: Block 4, Unit 14 "Artificial Intelligence Application in Decision Making" — §14.5*

## Q5. “Information handling in an organization should be a systematic process.” Explain in view of statement, the role of information system in management. (माहिती पद्धतशीर हाताळणे आणि व्यवस्थापनात माहिती प्रणालीची भूमिका) [20 marks]

> **In short:** Information must pass through planned steps of input, processing and output. Then the information system can give each level of management what it needs to decide and control.

### Introduction

Managers decide all day: what to buy, whom to hire, how much to produce. Every decision needs information. If information is late, wrong or scattered, the decision will also be poor. So handling information cannot be left to chance. It must be a planned process.

### Why information handling must be systematic (माहिती ठरलेल्या पायऱ्यांनी का हाताळायची)

A **system** (एका उद्देशासाठी एकत्र काम करणारे भाग) has three basic parts: input, processing and output. A business **information system** (माहिती गोळा करून निर्णयासाठी देणारी व्यवस्था) works in the same way.

```mermaid
flowchart LR
    A["Input: data"] --> B["Processing: fixed rules"]
    B --> C["Output: information"]
    C --> D["Manager's decision"]
```

*Figure: Systematic handling of information (draw this in the exam)*

1. **Input:** data comes from files, the Internet or manual entry. It must be collected properly by trained staff.
2. **Processing:** the data is worked on by defined instructions, not by guess.
3. **Output:** the result reaches the right manager in a useful form.

If one step is careless, the next steps also fail. Managers who do not understand this may spend money on computers and only make a bad process faster.

### Role at each level of management (कोणत्या पातळीला कोणती माहिती)

| Level | Kind of information needed | System used | Examples |
|---|---|---|---|
| Top: **strategic** (दीर्घकालीन दिशा ठरवणे) | Few internal figures, much external information | EIS, DSS | New plant location, competitor survey |
| Middle: **tactical** (योजना राबवणे व तपासणे) | Summary reports | MIS, DSS | Difference between budget and actual, staff appraisal |
| Operational: daily work | Large amount of detailed internal data | TPS | Scheduling, payroll, leave records |

*Table: Information needs of three levels (draw this in the exam)*

Detailed data goes up from the bottom and becomes shorter at each level. This movement is called **information flow** (संस्थेत माहिती एकाकडून दुसऱ्याकडे जाणे). It joins all levels.

### Role of the information system in management (व्यवस्थापनात प्रत्यक्ष उपयोग)

1. **Supports decisions.** It gives the right information at the right time, so managers can compare options.
2. **Helps planning.** Past sales and market data help to fix targets and budgets.
3. **Helps control** (ठरल्याप्रमाणे काम होते का पाहणे). It compares actual work with the plan and shows where action is needed.
4. **Joins the departments.** One **centralised database** (सर्व विभाग वापरतात असा एकच साठा) serves all four areas:
    - marketing: order entry, billing, sales forecast;
    - finance: budgets, accounts receivable, payroll;
    - human resources: recruitment, training, pay;
    - operations: stock, capacity, purchase needs.
5. **Helps to meet competition.** The firm notices market changes early and reacts.
6. **Uses past experience.** Stored knowledge helps to shape business strategy.
7. **Watches the outside world.** It brings news of the economy, customers and labour matters.
8. **Supports improvement.** It helps in re-engineering and in **total quality management** (सर्वांनी मिळून सतत गुणवत्ता सुधारणे).

### What managers must do

- See information as a resource, like money and machines.
- Check that the money spent on the system increases profit.
- Correct a poor process first, and then computerise it.
- Teach staff to create and use information properly.

### Example

**Example** *(hypothetical)*. A dairy in Kolhapur collects milk from 200 villages.

- *Operational level:* a machine records the litres and fat of every farmer. This is input.
- *Middle level:* the system adds the figures and shows that milk from 15 villages fell by 20%. The area manager visits them.
- *Top level:* the chairman sees the trend of three years and the prices of competitors. He decides to open a cattle-feed centre.

The same data helped three levels, because it was collected and processed in a fixed way.

### Conclusion

Information is useful only when it is handled step by step: collected, processed and delivered in time. A good information system does this for every level and department. It supports the manager but does not replace his judgment.

> **मराठीत समजून घ्या:** गावातील सार्वजनिक गणेशोत्सवाचा विचार करा. प्रत्येक वर्गणीची पावती लगेच वहीत लिहिली, रोज बेरीज केली आणि खर्चाशी ताडून पाहिली, तर अध्यक्षांना किती पैसे उरले हे कधीही सांगता येते. पावत्या खिशात ठेवल्या आणि शेवटी हिशेब केला, तर गोंधळ होतो. संस्थेत माहितीचेही तसेच आहे. नोंद, बेरीज आणि अहवाल हा क्रम पाळला तरच व्यवस्थापकाला योग्य वेळी योग्य निर्णय घेता येतो.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - विधानाचा अर्थ आधी सांगा: input, processing, output.
> - तीन पातळ्यांचा तक्ता काढा आणि प्रत्येकीसमोर TPS, MIS, EIS यांपैकी योग्य प्रणाली लिहा.
> - फक्त प्रणालींची यादी देऊ नका; प्रश्न management मधील भूमिका विचारतो, म्हणून planning, control आणि decisions यांवर लिहा.

*📘 Source: Block 2, Unit 7 "Transaction Processing Systems, DSS, and EIS" — §7.4–7.5, Table 7.1*

## Q6. What are data models? How you would classify the data models? Explain them with the help of an example. (माहितीच्या मांडणीचे आराखडे, त्यांचे प्रकार आणि एक उदाहरण) [20 marks]

> **In short:** A data model is a plan of data and its links. Models are record-based (hierarchical, network, relational), object-oriented or dimensional.

### Introduction

Before a house is built, an architect draws a plan. Before a database is built, the designer also makes a plan. It shows what data will be kept and how it is connected. This plan is the data model.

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

### Three levels of a data model (कल्पनेपासून प्रत्यक्ष साठवणुकीपर्यंत)

Data modelling moves through three levels, from a simple idea to the real database.

| Level | What it shows | Shop example |
|---|---|---|
| Conceptual (फक्त मुख्य गोष्टी व नाती) | Main things and their links | Product, Store, Time, Sales |
| Logical (सर्व तपशील, पण साठवणूक नाही) | Details of each thing and the keys | Product: Product ID, Description, Category, Unit Price |
| Physical (संगणकात प्रत्यक्ष कसे साठवायचे) | Exact tables, columns and data types | PRODUCT_ID INTEGER(10), UNIT_PRICE FLOAT |

*Table: Three levels of a data model*

### Example: one shop chain in every model

**Example** *(hypothetical)*. A chain sells products in many stores. It wants to record every sale. The relational model keeps three tables:

| Table | Columns | One row |
|---|---|---|
| Product | Product ID, Description, Unit Price | P1, Soap, ₹40 |
| Store | Store ID, City | S1, Nashik |
| Sales | Product ID, Store ID, Date, Items Sold, Sales Amount | P1, S1, 1 June, 10, ₹400 |

*Table: The relational model of a shop chain (draw this in the exam)*

The Sales row has P1 and S1. These keys lead us to the Product and Store tables. So we know that 10 soaps were sold in Nashik for 10 × 40 = ₹400.

The same data looks different in the other models:

- **Hierarchical:** Store is the parent and Sales is the child. Soap must be written again under every store.
- **Network:** each sale has two parents, Store and Product. So soap is written only once.
- **Object-oriented:** a "Product" object keeps its price and also the work "give discount".
- **Dimensional:** sales figures are in the centre, with product, store and time around them. The manager can quickly see soap sales by city and month.

### Conclusion

A data model turns business rules into a clear plan for storage. The relational model suits daily work because it is simple. The dimensional model suits analysis. The right choice depends on how the firm will use its data.

> **मराठीत समजून घ्या:** लग्नाच्या पाहुण्यांची यादी करायची आहे. गावाच्या नावाखाली पाहुण्यांची नावे लिहिली तर ती hierarchical मांडणी; दोन गावांशी संबंध असलेला पाहुणा कुठे लिहायचा हा प्रश्न पडतो. पाहुणे, गावे आणि आहेर असे तीन तक्ते केले आणि प्रत्येक पाहुण्याला क्रमांक दिला, तर ती relational मांडणी. क्रमांकावरून कोणत्या पाहुण्याने काय दिले हे लगेच सापडते. माहिती तीच असते, फक्त मांडण्याची पद्धत वेगळी असते.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - वर्गीकरणाची आकृती आधी काढा: तीन गट, आणि record-based चे तीन उपप्रकार.
> - एकच उदाहरण (Product, Store, Sales) घेऊन सर्व models समजावा; "with the help of an example" असे विचारले आहे.
> - Hierarchical मध्ये एकच parent आणि network मध्ये अनेक parents, हा फरक उलट लिहू नका.

*📘 Source: Block 4, Unit 12 "Database Resource Management" — §12.6*

## Q7. Write short notes on any three of the following: (a) Computer Aided Decision-Making (b) Executive Information System (c) Intranets and Extranets (d) Online Analytical Processing (OLAP) (e) Cyber crime (पाचपैकी तीन छोट्या टिपा) [20 marks]

> **In short:** DSS, EIS and OLAP help managers to decide. Intranets and extranets share information safely, and cyber crime is the danger to all of them.

### (a) Computer Aided Decision-Making (संगणक निर्णयाला मदत कशी करतो)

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

### (b) Executive Information System (वरिष्ठांना एका नजरेत संस्थेची स्थिती दाखवणे)

**Meaning.** An **Executive Information System, EIS** (वरिष्ठांना सारांश व कल दाखवणारी प्रणाली) gives senior managers easy access to key information. It uses data from inside and outside the firm. It helps in strategic decisions that are not routine.

**Key characteristics.**

1. **Detailed data.** The executive sees a total and can open its details. This is called **drill-down** (एकूण आकड्यावरून त्यामागचा तपशील पाहणे).
2. **Internal and external data.** Sales figures are joined with news of customers, competitors and the economy.
3. **Graphs.** Information is shown as charts, so it is quick to understand.
4. **Trend analysis** (आकडे वाढताहेत की घटताहेत हे पाहणे). It helps to predict the future.
5. **Easy to use.** A senior manager can use it without help.

| Point | MIS | DSS | EIS |
|---|---|---|---|
| User | Middle and lower managers | Analysts and managers | Senior executives |
| Use | Regular reports | Compare alternatives | See the overall position |
| Decision | Structured | Semi-structured, unstructured | Unstructured, strategic |

*Table: EIS compared with MIS and DSS (draw this in the exam)*

**Example** *(hypothetical)*. The chairman of a sugar factory opens one screen. He sees today's cane crushing, stock and market price as graphs. One graph is falling. He clicks it and finds that one section is slow.

**Takeaway:** EIS shows what is happening; DSS then helps to decide what to do.

*📘 Source: Block 2, Unit 7 "Transaction Processing Systems, DSS, and EIS" — §7.10.3–7.10.4*

### (c) Intranets and Extranets (आतले नेटवर्क आणि भागीदारांसाठी खुले नेटवर्क)

**Meaning.** An **intranet** (फक्त संस्थेतील लोकांसाठीचे नेटवर्क) is a private network that works like the web, but only for authorised people of the firm. An **extranet** (ठरावीक ग्राहक व भागीदारांनाही खुले केलेले खासगी नेटवर्क) works in the same way, but selected outsiders can also enter.

**Uses of an intranet:** company news, staff manuals, policies, phone lists, calendars and product information. A **firewall** protects it from outsiders.

**Uses of an extranet:** product details, common questions, warranty and maintenance information, and contact details for customers, dealers and suppliers. It replaces scattered paper manuals.

| Point | Intranet | Extranet | Internet |
|---|---|---|---|
| Users | Authorised staff | Staff and selected outsiders | Everyone |
| Owner | One firm | One firm | Nobody centrally |
| Main use | Internal sharing | Work with partners and customers | Public information |

*Table: Intranet, extranet and Internet compared (draw this in the exam)*

**Benefits:** less paper, lower cost, quick communication and up-to-date information.

**Example** *(hypothetical)*. In a tractor company, staff see leave rules on the intranet. Dealers log in to the extranet to check stock and warranty rules. A farmer sees only the public website.

**Takeaway:** the technology is the same; the difference is who is allowed in.

*📘 Source: Block 3, Unit 9 "Building Information Systems" — §9.3.2; Block 1, Unit 4 "Networking Technologies" — §4.4*

### (d) Online Analytical Processing (OLAP) (एकाच आकड्याकडे अनेक बाजूंनी पाहणे)

**Meaning.** **OLAP** is a method of looking at data from many sides, quickly and interactively. E. F. Codd coined the term in 1993. It works on the data of a **data warehouse** (निर्णयासाठी जुनी माहिती एकत्र ठेवलेला मोठा साठा).

**Three key features.**

1. **Multidimensional view** (काळ, ठिकाण, वस्तू अशा अनेक बाजू): for example, sales by product, region and month.
2. **Heavy calculation:** it adds and compares large volumes of figures.
3. **Time intelligence:** it compares one period with another easily.

**Common operations.**

- *Drill down:* go from a total to its details, such as state to city to shop.
- *Roll up:* go from details to a total.
- *Slice and dice:* take out only the needed part, such as October sales of two cities.

| Type | How data is kept |
|---|---|
| MOLAP | In a ready multidimensional cube |
| ROLAP | In relational tables |
| HOLAP | Both together |
| Desktop OLAP | On the user's own computer, for small analysis |

*Table: Four types of OLAP (draw this in the exam)*

**Example** *(hypothetical)*. A manager sees that Maharashtra sales fell by 10%. He drills down and finds that the fall is only in Nagpur, only in soap.

**Takeaway:** OLAP explains the past. To predict the future, a firm uses data mining.

*📘 Source: Block 4, Unit 13 "Data Warehousing and Data Mining" — §13.8, 13.10*

### (e) Cyber crime (संगणक किंवा इंटरनेट वापरून केलेले गुन्हे)

**Meaning.** **Cyber crime** is criminal activity that targets or uses a computer, a network or a networked device.

**Main types.**

1. **E-mail fraud and phishing** (बँकेच्या नावाने खोटा संदेश पाठवून माहिती काढणे).
2. **Data theft:** stealing or misusing personal or company data.
3. **Ransomware** (फाईल कुलूपबंद करून पैसे मागणारा प्रोग्राम).
4. **Cyber spying** on government or company data.
5. **Denial-of-Service attack** (खोट्या मागण्यांचा पूर आणून सेवा बंद पाडणे).

**Effect.** The business may stop, money and secrets are lost, and customers lose trust.

**Protection.**

- *In the firm:* strong passwords, firewall, antivirus, backup and staff training.
- *In India:* the **IT Act, 2000** (ऑनलाइन व्यवहार व गुन्ह्यांचा कायदा) punishes such acts. **CERT-In**, working since January 2004, collects reports of attacks, sends alerts and guides firms. RBI and SEBI also have security rules.
- *For citizens:* complaints can be made on cybercrime.gov.in or by calling 1930. (not in the IGNOU book — addition)

**Example** *(hypothetical)*. Ramesh gets a message: "Your account will close today, click here." He enters his password on a false page and loses ₹40,000. This is phishing. He calls 1930 at once.

**Takeaway:** most attacks begin with one careless click, so awareness is the first protection.

*📘 Source: Block 2, Unit 6 "Information Systems Economics and Security" — §6.5–6.6*

### Conclusion

The five topics are connected. An intranet carries the data, and OLAP, DSS and EIS turn it into decisions. Cyber crime can damage all of them. So a good information system must be both useful and safe.

> **मराठीत समजून घ्या:** एका मोठ्या कापड दुकानाचा विचार करा. मालक मोबाईलवर सर्व शाखांची विक्री आलेखात पाहतो; हे EIS. "भाव पाच टक्के कमी केला तर नफा किती?" हा जर-तर हिशेब म्हणजे DSS. पुण्याची साड्यांची दिवाळीतील विक्री वेगळी काढून पाहणे म्हणजे OLAP. कर्मचाऱ्यांचे नियम आतल्या संकेतस्थळावर असतात; ते intranet. व्यापाऱ्यांना साठा पाहू दिला तर extranet. आणि कोणी खोटा संदेश पाठवून पासवर्ड चोरला तर तो cyber crime.

<!-- -->

> **परीक्षेत लिहिताना:**
>
> - फक्त तीन टिपा लिहा; प्रत्येकीला ११ मिनिटे द्या.
> - EIS, OLAP आणि intranet/extranet या टिपांत छोटा तक्ता काढा.
> - DSS निर्णय घेत नाही, फक्त मदत करते; हे वाक्य (a) मध्ये नक्की लिहा.
