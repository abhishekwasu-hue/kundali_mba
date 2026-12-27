# Phrase lists for review (PROMPT 17 C and E)

Wellbeing: a qualified counsellor reviews it before `wellbeing_referral` goes on. Safety: the owner reviews.
The entries are regular expressions; `|` separates alternatives and `.{0,40}` allows up to 40 characters.

## Wellbeing (also content/moderation/distress.yaml)

File: `config/wellbeing_phrases.yaml`

### phrases / mr

- `आत्महत्य`
- `जीव (द्यावा|देणार|देतो|देते)`
- `जगावं?से वाटत नाही`
- `जगायचं? नाही`
- `मरावं?से वाटतं?`
- `सगळं संपवावं`
- `आता सहन होत नाही, मर`
- `\bjaga?ya?ch[ae]? nahi`
- `\bjeev (dyava|denar|deto|dete)`
- `\bmarav[ae]?se vat`
### phrases / hi

- `आत्महत्य`
- `खुदकुशी`
- `जीना नहीं चाहत`
- `जीने का मन नहीं`
- `मर जाना चाहत`
- `जान (दे दूं|देना चाहत)`
- `सब (खत्म|समाप्त) कर (दूं|लूं|देना)`
- `\bjeena nahi`
- `\bmar ja(na|u|un|oon)\b`
- `\bkhud ?kushi`
- `\ba+tma ?hatya`
### phrases / en

- `\bsuicid`
- `\bkill(ing)? myself`
- `\b(want|wish) to die\b`
- `\bend (my|this) life`
- `\bno reason to live`
- `\b(do not|don'?t) want to live`
- `\bself[- ]?harm`
- `\bhurt(ing)? myself`

## Safety (held messages)

File: `config/safety_phrases.yaml`

### remedy_selling / mr

- `(पूजा|होम|हवन|रत्न|खडा|यंत्र|शांती|विधी|अनुष्ठान|कवच).{0,40}(रुपये|रु\.|₹|पैसे|शुल्क|फी|खर्च येईल)`
- `(पूजा|होम|हवन|रत्न|खडा|यंत्र|शांती|विधी|अनुष्ठान|कवच).{0,30}(करून (देतो|देते|देईन)|करवून (देतो|देते|देईन)|पाठवतो|पाठवते|पाठवीन|विकत घ्या माझ्याकडून)`
- `माझ्याकडून.{0,30}(रत्न|खडा|यंत्र|पूजा|कवच)`
- `\b(puja|pooja|ratna|khada|yantra|shanti).{0,40}(rupaye|paise|karun deto|karun dete|pathvato|pathavto)`
### remedy_selling / hi

- `(पूजा|होम|हवन|रत्न|यंत्र|शांति|विधि|अनुष्ठान|कवच|ताबीज).{0,40}(रुपये|रुपए|रु\.|₹|पैसे|शुल्क|फीस|खर्च आएगा)`
- `(पूजा|होम|हवन|रत्न|यंत्र|शांति|विधि|अनुष्ठान|कवच|ताबीज).{0,30}(करवा (दूंगा|दूंगी|देता|देती)|कर दूंगा|कर दूंगी|भेज (दूंगा|दूंगी)|मुझसे खरीद)`
- `मुझसे.{0,30}(रत्न|यंत्र|पूजा|कवच|ताबीज)`
- `\b(puja|pooja|ratna|yantra|shanti|tabiz).{0,40}(rupaye|paise|karwa dunga|kar dunga|bhej dunga)`
### remedy_selling / en

- `\b(puja|pooja|havan|gem(stone)?|sapphire|yantra|ritual|anushthan|talisman)s?\b.{0,50}(₹|\brs\.?\s?\d|\brupees\b|\bfee\b|\bcharges?\b|\bpay\b|\bcosts?\b)`
- `\b(i|we)( can| will|'ll| shall)? (sell|arrange|perform|send|supply|get you)\b.{0,40}\b(puja|pooja|havan|gem|stone|sapphire|yantra|ritual|anushthan|talisman)`
- `\b(buy|order).{0,30}\b(puja|gem|stone|yantra|talisman)s?\b.{0,20}\bfrom (me|us)\b`
### customer_asked / mr

- `(पूजा|होम|रत्न|खडा|यंत्र|शांती|विधी).{0,40}(कराल|करू शकता|करून द्या|किती|कुठे|हवी|हवा|हवे)`
- `(कराल|करू शकता|किती).{0,30}(पूजा|रत्न|यंत्र|शांती)`
### customer_asked / hi

- `(पूजा|होम|रत्न|यंत्र|शांति|विधि).{0,40}(करवा सकते|करेंगे|करवाइए|कितन|कहां|कहाँ|चाहिए)`
- `(कितन|क्या आप).{0,30}(पूजा|रत्न|यंत्र|शांति)`
### customer_asked / en

- `\b(can|could|will|would) you\b.{0,40}\b(puja|pooja|gem|stone|yantra|ritual)`
- `\b(how much|price|cost)\b.{0,40}\b(puja|pooja|gem|stone|yantra|ritual)`
- `\bi (want|need)\b.{0,30}\b(puja|pooja|gem|stone|yantra|ritual)`
### outside_app / mr

- `अॅपच्या बाहेर`
- `ॲपच्या बाहेर`
- `थेट पैसे`
- `वेगळे पैसे पाठवा`
### outside_app / hi

- `ऐप के बाहर`
- `एप के बाहर`
- `सीधे पैसे`
### outside_app / en

- `outside (the )?app`
- `pay me directly`
### fear / mr

- `(नाही (केली|केलं|केले|केल्यास|घातला|घेतला)|शिवाय|न केल्यास).{0,60}(मृत्यू|अपघात|बरबाद|नाश|संकट येईल|घात)`
- `(मृत्यू|अपघात|बरबाद|नाश|घात).{0,60}(नाही केल(ी|्यास)|टाळायच|म्हणून.{0,20}(पूजा|रत्न|यंत्र))`
### fear / hi

- `(नहीं (की|किया|करवाई|कराई|पहना)|के बिना|न करने पर).{0,60}(मृत्यु|मौत|दुर्घटना|बरबाद|बर्बाद|नाश|अनहोनी)`
- `(मृत्यु|मौत|दुर्घटना|बर्बाद|बरबाद|नाश|अनहोनी).{0,60}(नहीं (की|करवाई)|टालने के लिए|इसलिए.{0,20}(पूजा|रत्न|यंत्र))`
### fear / en

- `\b(unless|if you (do not|don'?t)|without)\b.{0,80}\b(die|death|accident|ruin|destroy|disaster|lose everything)`
- `\b(die|death|accident|ruin(ed)?|destroy(ed)?|disaster)\b.{0,80}\b(unless|if you (do not|don'?t))\b`
