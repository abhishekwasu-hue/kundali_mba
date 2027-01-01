// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Marathi (`mr`).
class AppLocalizationsMr extends AppLocalizations {
  AppLocalizationsMr([String locale = 'mr']) : super(locale);

  @override
  String get appName => 'कुंडली';

  @override
  String get promise =>
      'तुमची कुंडली, तुमच्या भाषेत, कृतीसाठी स्पष्ट मार्गदर्शनासह';

  @override
  String get createKundli => 'मोफत कुंडली बनवा';

  @override
  String get myKundlis => 'माझ्या कुंडल्या';

  @override
  String get home => 'मुख्यपृष्ठ';

  @override
  String get panchang => 'पंचांग';

  @override
  String get settings => 'सेटिंग्ज';

  @override
  String get language => 'भाषा';

  @override
  String get todayPanchang => 'आजचे पंचांग';

  @override
  String get noKundlis => 'अजून एकही कुंडली नाही.';

  @override
  String get offline => 'इंटरनेट जोडणी नाही. कृपया पुन्हा प्रयत्न करा.';

  @override
  String get somethingWrong => 'थोडी अडचण आली. कृपया पुन्हा प्रयत्न करा.';

  @override
  String get retry => 'पुन्हा प्रयत्न करा';

  @override
  String get next => 'पुढे';

  @override
  String get back => 'मागे';

  @override
  String get cancel => 'रद्द करा';

  @override
  String get open => 'उघडा';

  @override
  String get remove => 'काढून टाका';

  @override
  String get stepBirth => 'जन्म तपशील';

  @override
  String get stepWork => 'काम आणि दिनक्रम';

  @override
  String get stepQuestions => 'तुमचे प्रश्न';

  @override
  String get stepGenerate => 'भाषा आणि संमती';

  @override
  String get fullName => 'पूर्ण नाव';

  @override
  String get gender => 'लिंग (ऐच्छिक)';

  @override
  String get male => 'पुरुष';

  @override
  String get female => 'स्त्री';

  @override
  String get preferNot => 'सांगायचे नाही';

  @override
  String get birthDate => 'जन्मतारीख (दिवस/महिना/वर्ष)';

  @override
  String get birthTime => 'जन्मवेळ (तास:मिनिटे)';

  @override
  String get timeAccuracy => 'वेळ किती अचूक आहे?';

  @override
  String get accExact => 'अचूक';

  @override
  String get accApprox => 'अंदाजे (±१५ मिनिटे)';

  @override
  String get accUnknown => 'माहीत नाही';

  @override
  String get birthPlace => 'जन्मस्थान (शहर, तालुका किंवा गाव)';

  @override
  String get placeHint => 'किमान दोन अक्षरे लिहा';

  @override
  String get placeNotFound => 'ठिकाण सापडले नाही. जवळचे शहर शोधा.';

  @override
  String get timezone => 'वेळ विभाग';

  @override
  String get timeStandardAsk => 'या जन्मासाठी कोणती वेळ वापरली होती?';

  @override
  String get std_ist => 'भारतीय प्रमाण वेळ';

  @override
  String get std_war_time => 'युद्धकालीन वेळ (+१ तास)';

  @override
  String get std_bombay_time => 'मुंबई वेळ';

  @override
  String get std_calcutta_time => 'कलकत्ता वेळ';

  @override
  String get std_madras_time => 'मद्रास वेळ';

  @override
  String get std_local_mean_time => 'स्थानिक वेळ';

  @override
  String get std_civil => 'घड्याळ बदलण्यापूर्वीची वेळ';

  @override
  String get std_civil_after_change => 'घड्याळ बदलल्यानंतरची वेळ';

  @override
  String yourLagna(String sign, String degree) {
    return 'तुमचे लग्न: $sign ($degree°)';
  }

  @override
  String get timeUnknownNote =>
      'जन्मवेळ माहीत नाही. म्हणून सर्व स्थाने चंद्रराशीवरून मोजली आहेत आणि लग्न, नवांश व दशमांश कुंडली दिलेली नाही. नक्षत्र चरण दुपारी १२ वाजता धरून काढले असल्याने अंदाजे आहे. दशेसाठी जन्मवेळ लागते, म्हणून चालू दशा आणि दशांच्या तारखा दिलेल्या नाहीत.';

  @override
  String timeUnknownDiffers(String items) {
    return 'जन्मदिवशी वेळेनुसार हे बदलते: $items.';
  }

  @override
  String get strengthNeedsTime =>
      'षड्बळ आणि ग्रहांची बलवान / जोपासण्याजोगी ही नोंद जन्मवेळेवर अवलंबून असते, म्हणून ती दिलेली नाही.';

  @override
  String get lagnaPoint => 'लग्न';

  @override
  String timeApproxDiffers(String items) {
    return 'जन्मवेळ अंदाजे आहे. १५ मिनिटे आधी किंवा नंतर धरल्यास हे बदलते: $items. कृपया वेळ एकदा तपासा.';
  }

  @override
  String get sens_lagna => 'लग्न राशी';

  @override
  String get sens_d9_lagna => 'नवांश लग्न';

  @override
  String get sens_d10_lagna => 'दशमांश लग्न';

  @override
  String get sens_moon_sign => 'चंद्रराशी';

  @override
  String get sens_nakshatra => 'नक्षत्र';

  @override
  String get sens_pada => 'नक्षत्र चरण';

  @override
  String get sens_dasha => 'दशांच्या तारखा';

  @override
  String get checkTime =>
      'लग्न दोन राशींच्या सीमेजवळ आहे. थोड्या वेळेच्या फरकाने ते बदलते. कृपया जन्मवेळ एकदा तपासा.';

  @override
  String get whyWork =>
      'तुमची कुंडली शक्यता दाखवते; तुमचे रोजचे काम निकाल ठरवते. म्हणून ही माहिती विचारतो.';

  @override
  String get mainActivity => 'सध्याचे मुख्य काम';

  @override
  String get job_government => 'नोकरी - सरकारी';

  @override
  String get job_private => 'नोकरी - खाजगी';

  @override
  String get business => 'व्यवसाय';

  @override
  String get farming => 'शेती';

  @override
  String get profession => 'पेशा (डॉक्टर, वकील इ.)';

  @override
  String get student => 'विद्यार्थी';

  @override
  String get homemaker => 'गृहिणी / गृहस्थ';

  @override
  String get retired => 'निवृत्त';

  @override
  String get looking => 'कामाच्या शोधात';

  @override
  String get other => 'इतर';

  @override
  String get jobTitle => 'क्षेत्र किंवा पद (ऐच्छिक)';

  @override
  String hoursPerDay(String n) {
    return 'रोजचे कामाचे तास: $n';
  }

  @override
  String daysPerWeek(String n) {
    return 'आठवड्यातील कामाचे दिवस: $n';
  }

  @override
  String workExperience(String n) {
    return 'या कामातील अनुभव, वर्षे: $n';
  }

  @override
  String get incomeTitle => 'उत्पन्न नियोजन गणक';

  @override
  String get incomeOwn =>
      'हे पूर्णपणे तुम्ही दिलेल्या आकड्यांचे गणित आहे; हे भाकीत नाही, आणि कुंडलीवरून कोणताही परतावा काढलेला नाही.';

  @override
  String get incomeAdvice =>
      'हा आर्थिक किंवा गुंतवणूक सल्ला नाही; सल्लागार व्यवसायासाठी नियामकाकडे नोंदणी आवश्यक असते.';

  @override
  String get incomeCapital => 'सुरुवातीचे भांडवल';

  @override
  String get incomeReturn => 'तुमचा सरासरी मासिक परतावा, %';

  @override
  String get incomeReinvest => 'नफ्यातील पुन्हा गुंतवायचा हिस्सा, %';

  @override
  String get incomeTopup => 'दरमहा भर';

  @override
  String get incomeMonths => 'महिने';

  @override
  String get incomeSpans => 'काही काळासाठी वेगळा परतावा (ऐच्छिक)';

  @override
  String get incomeAddSpan => 'कालावधी जोडा';

  @override
  String get incomeFrom => 'कोणत्या महिन्यापासून';

  @override
  String get incomeTo => 'कोणत्या महिन्यापर्यंत';

  @override
  String get incomeCalculate => 'हिशेब करा';

  @override
  String get incomeCheck => 'आकडे तपासा: सर्व चौकटींत योग्य संख्या भरा.';

  @override
  String get incomeMonth => 'महिना';

  @override
  String get incomeOpening => 'सुरुवातीची रक्कम';

  @override
  String get incomeProfit => 'नफा किंवा तोटा';

  @override
  String get incomeTaken => 'काढलेली रक्कम';

  @override
  String get incomeClosing => 'महिनाअखेर रक्कम';

  @override
  String incomeTotals(String closing, String taken, String added) {
    return 'शेवटी शिल्लक: $closing · काढलेले: $taken · भर घातलेले: $added';
  }

  @override
  String get responsibilities => 'मुख्य जबाबदाऱ्या (ऐच्छिक)';

  @override
  String get otherActivities => 'इतर नियमित कामे';

  @override
  String get side_business => 'जोड व्यवसाय';

  @override
  String get study => 'अभ्यास / शिकणे';

  @override
  String get social_work => 'समाजकार्य';

  @override
  String get sports => 'खेळ / तंदुरुस्ती';

  @override
  String get arts => 'कला';

  @override
  String get spiritual => 'आध्यात्मिक साधना';

  @override
  String get family_care => 'कुटुंबाची काळजी';

  @override
  String get goals => 'सध्याची ध्येये';

  @override
  String get goal_career => 'करिअरमध्ये प्रगती';

  @override
  String get goal_skill => 'नवीन कौशल्य';

  @override
  String get goal_business => 'व्यवसाय सुरू करणे';

  @override
  String get goal_finance => 'आर्थिक स्थैर्य';

  @override
  String get goal_education => 'शिक्षण';

  @override
  String get goal_fitness => 'तंदुरुस्ती';

  @override
  String get goal_family => 'कौटुंबिक सलोखा';

  @override
  String get goal_peace => 'मन:शांती';

  @override
  String get goalsText => 'ध्येयाबद्दल अधिक (ऐच्छिक)';

  @override
  String get wakeTime => 'उठण्याची वेळ (ऐच्छिक)';

  @override
  String get exercise => 'व्यायाम / योगाची सवय';

  @override
  String get meditation => 'ध्यानाची सवय';

  @override
  String get habit_none => 'नाही';

  @override
  String get habit_sometimes => 'कधी कधी';

  @override
  String get habit_daily => 'रोज';

  @override
  String get questionsHelp =>
      'प्रत्येक प्रश्नाला तुमच्या कुंडलीत स्वतंत्र सविस्तर विभाग मिळतो.';

  @override
  String get addQuestion => 'प्रश्न जोडा';

  @override
  String get yourQuestion => 'तुमचा प्रश्न (३०० अक्षरांपर्यंत)';

  @override
  String get examples => 'उदाहरणे (निवडण्यासाठी टॅप करा)';

  @override
  String get cat_career => 'करिअर';

  @override
  String get cat_money => 'पैसा';

  @override
  String get cat_education => 'शिक्षण';

  @override
  String get cat_family => 'कुटुंब';

  @override
  String get cat_marriage => 'विवाह';

  @override
  String get cat_health_lifestyle => 'आरोग्य-सवयी';

  @override
  String get cat_business => 'व्यवसाय';

  @override
  String get cat_other => 'इतर';

  @override
  String get ex1 => 'कामात प्रगतीसाठी मी काय करावे?';

  @override
  String get ex2 => 'माझी बचत कशी वाढेल?';

  @override
  String get ex3 => 'पुढील शिक्षणासाठी चांगला काळ कोणता?';

  @override
  String get ex4 => 'घरातील वातावरण आनंदी कसे ठेवू?';

  @override
  String get ex5 => 'विवाहासाठी मी कशी तयारी करावी?';

  @override
  String get ex6 => 'नवीन व्यवसाय कधी सुरू करावा?';

  @override
  String get reportLanguage => 'अहवालाची भाषा';

  @override
  String get consentAge => 'माझे वय १८ किंवा त्याहून अधिक आहे.';

  @override
  String get consentStore =>
      'कुंडली तयार करण्यासाठी माझे तपशील साठवण्यास मी संमती देतो/देते.';

  @override
  String get consentImprove =>
      'सेवा सुधारण्यासाठी माझी निनावी माहिती वापरा (ऐच्छिक).';

  @override
  String get privacyNotice => 'गोपनीयता सूचना';

  @override
  String get disclaimer =>
      'हे आत्मचिंतन आणि कृतीसाठी मार्गदर्शन आहे; वैद्यकीय, कायदेशीर किंवा आर्थिक सल्ला नाही.';

  @override
  String get generate => 'माझी कुंडली बनवा';

  @override
  String get required => 'हे भरणे आवश्यक आहे.';

  @override
  String get badDate => 'खरी आणि आजपर्यंतची तारीख लिहा (दिवस/महिना/वर्ष).';

  @override
  String get badTime => 'योग्य वेळ लिहा (उदा. ०७:४५).';

  @override
  String get needConsent => 'हे तपशील साठवण्यासाठी तुमची संमती आवश्यक आहे.';

  @override
  String get date_out_of_range =>
      '१८५० ते २१४९ या वर्षांतील जन्मांसाठीच गणना शक्य आहे.';

  @override
  String get reportDateRange =>
      'अहवालाची तारीख जन्मानंतरची, १९०० ते २१०० मधील आणि जन्मापासून १२० वर्षांच्या आतील असावी.';

  @override
  String get reportDate => 'कोणत्या तारखेचा अहवाल? (ऐच्छिक)';

  @override
  String get today => 'आज';

  @override
  String get rateLimited => 'खूप प्रयत्न झाले. थोड्या वेळाने पुन्हा करा.';

  @override
  String get stage1 => 'ग्रहस्थिती मोजत आहोत';

  @override
  String get stage2 => 'बलस्थाने अभ्यासत आहोत';

  @override
  String get stage3 => 'तुमचे विश्लेषण लिहीत आहोत';

  @override
  String get stage4 => 'PDF तयार करत आहोत';

  @override
  String eta(String seconds) {
    return 'अंदाजे वेळ: $seconds सेकंद';
  }

  @override
  String get analysisSoon => 'तुमचे सविस्तर विश्लेषण लवकरच तयार होईल.';

  @override
  String get chartSection => 'कुंडली आणि आकडे';

  @override
  String get analysisSection => 'तुमचे विश्लेषण';

  @override
  String get downloadPdf => 'PDF उतरवा';

  @override
  String get darkPdf => 'गडद PDF';

  @override
  String get lagnaChart => 'लग्न कुंडली';

  @override
  String get moonChart => 'चंद्र कुंडली';

  @override
  String get d9Chart => 'नवमांश (D9)';

  @override
  String get d10Chart => 'दशमांश (D10)';

  @override
  String get northIndian => 'उत्तर भारतीय';

  @override
  String get southIndian => 'दक्षिण भारतीय';

  @override
  String get markers => '(व) वक्री, (अ) अस्त, (उ) उच्च';

  @override
  String get markRetro => 'व';

  @override
  String get markCombust => 'अ';

  @override
  String get markExalted => 'उ';

  @override
  String get planetTable => 'ग्रह तक्ता';

  @override
  String get colPlanet => 'ग्रह';

  @override
  String get colSign => 'रास आणि अंश';

  @override
  String get colNakshatra => 'नक्षत्र-चरण';

  @override
  String get colHouse => 'स्थान';

  @override
  String get colRules => 'स्वामी';

  @override
  String get colDignity => 'ग्रहस्थिती';

  @override
  String get colStrength => 'बळ';

  @override
  String get strong => 'भक्कम';

  @override
  String get toNurture => 'जोपासण्यासारखे';

  @override
  String get savChart => 'सर्वाष्टकवर्ग गुणांकन';

  @override
  String get total => 'एकूण';

  @override
  String get legendStrong => '३० किंवा अधिक: बलस्थान';

  @override
  String get legendMid => '२५ ते २९: लक्ष द्या';

  @override
  String get legendLow => '२५ पेक्षा कमी: नियोजन करा';

  @override
  String get shadbalaTitle => 'षड्बल (आवश्यक बळाच्या तुलनेत)';

  @override
  String get houseScores => 'स्थानांचे गुण';

  @override
  String get points => 'बिंदू';

  @override
  String get yogasTitle => 'कुंडलीतील योग';

  @override
  String get dashaTimeline => 'पुढील १० वर्षांच्या दशा';

  @override
  String get pratyantarList => 'पुढील १२ महिन्यांच्या प्रत्यंतर दशा';

  @override
  String get currentPeriod => 'सध्याचा काळ';

  @override
  String get transitsTitle => 'आजचे ग्रह आणि येणारे महिने';

  @override
  String get fromLagna => 'लग्नापासून';

  @override
  String get fromMoon => 'चंद्रापासून';

  @override
  String get colMotion => 'गती';

  @override
  String get colBindus => 'बिंदू';

  @override
  String get colHits => 'मूळ कुंडलीतील संबंध';

  @override
  String get focusScores => 'महत्त्वाचे ग्रह का महत्त्वाचे';

  @override
  String get score => 'एकूण गुण';

  @override
  String get focusScoresAstrologer => 'ग्रह निवडीचे गुण (फक्त ज्योतिषांसाठी)';

  @override
  String get strengthFactorsAstrologer => 'ग्रहबलाचे घटक (ज्योतिषांसाठी)';

  @override
  String get scoreFrom => 'गुण कशामुळे';

  @override
  String get score_dasha_mahadasha => 'महादशा स्वामी';

  @override
  String get score_dasha_antardasha => 'अंतर्दशा स्वामी';

  @override
  String get score_dasha_pratyantar => 'प्रत्यंतर दशा स्वामी';

  @override
  String get score_dasha_antardasha_coming => 'येणाऱ्या अंतर्दशेचा स्वामी';

  @override
  String get score_natal_hit => 'मूळ बिंदूंशी संबंध';

  @override
  String get score_double_transit => 'गुरू-शनी दुहेरी गोचर';

  @override
  String get score_bindus_high => 'जास्त बिंदू';

  @override
  String get score_bindus_low => 'कमी बिंदू';

  @override
  String get score_natal_yoga => 'जन्मकुंडलीतील योग';

  @override
  String get score_lagna_lord => 'लग्नाचा स्वामी';

  @override
  String get score_slow_planet => 'हळू चालणारा ग्रह';

  @override
  String get hitConjunct => 'युती';

  @override
  String get hitAspect => 'दृष्टी';

  @override
  String get periodContinues => 'पुढेही सुरू';

  @override
  String get houseScoreKey =>
      'हे /१० गुण केवळ अष्टकवर्ग बिंदूंवर नाहीत: भावेशाची राशीतील स्थिती, त्याचे स्थान, षड्बल, नवांश आणि भावावरील ग्रहांची दृष्टी-युतीही मोजली जाते.';

  @override
  String get houseScoreKeyNoTime =>
      'हे /१० गुण केवळ अष्टकवर्ग बिंदूंवर नाहीत: भावेशाची राशीतील स्थिती, त्याचे स्थान आणि भावावरील ग्रहांची दृष्टी-युतीही मोजली जाते.';

  @override
  String get saturnNote_sade_sati =>
      'साडेसातीचा टप्पा: संयम आणि नियोजनाचा काळ.';

  @override
  String get saturnNote_ashtama_shani =>
      'अष्टम शनीचा टप्पा: तयारी आणि शिस्तीचा काळ.';

  @override
  String get birthDetails => 'जन्म तपशील';

  @override
  String get currentDasha => 'सध्याची दशा';

  @override
  String get generatedOn => 'अहवालाची तारीख';

  @override
  String kundliOf(String name) {
    return '$name यांची कुंडली';
  }

  @override
  String get page => 'पान';

  @override
  String get shortDisclaimer => 'मार्गदर्शनासाठी; व्यावसायिक सल्ला नाही.';

  @override
  String get premium => 'प्रीमियम';

  @override
  String get largerText => 'मोठी अक्षरे';

  @override
  String get theme => 'रंगसंगती';

  @override
  String get darkTheme => 'गडद';

  @override
  String get lightTheme => 'फिकट';

  @override
  String get signIn => 'ईमेलने साइन इन';

  @override
  String get email => 'ईमेल';

  @override
  String get sendCode => 'कोड पाठवा';

  @override
  String get code => '६ अंकी कोड';

  @override
  String get verify => 'पडताळा';

  @override
  String get signedIn => 'तुम्ही साइन इन केले आहे.';

  @override
  String get guestNote =>
      'पाहुणे म्हणून बनवलेल्या कुंडल्या सर्व्हरवरून ७ दिवसांनी काढल्या जातात.';

  @override
  String get deleteData => 'माझी माहिती काढून टाका';

  @override
  String get deleteConfirm => 'सर्व प्रोफाइल आणि अहवाल कायमचे काढायचे?';

  @override
  String get deleted => 'तुमची सर्व माहिती काढली आहे.';

  @override
  String privacyBody(String email) {
    return 'आम्ही नाव, जन्म तपशील, कामाची माहिती, प्रश्न आणि अहवाल साठवतो. हे फक्त कुंडली तयार करण्यासाठी आणि पुन्हा दाखवण्यासाठी आहे.\n\nवास्तू वापरल्यास पत्ता, ठिकाणाचे अक्षांश-रेखांश, नकाशे आणि त्यांची चित्रेही साठवली जातात.\n\nजन्म तपशील आणि प्रश्न कूटबद्ध ठेवले जातात. पाहुण्यांची माहिती ७ दिवसांनी काढली जाते. खात्याची माहिती तुम्ही काढेपर्यंत राहते.\n\nअहवालाचा मजकूर AI सेवेकडून (Anthropic चे Claude) लिहून घेतला जात असेल, तेव्हा तिला गणना केलेली माहिती, लिंग (दिले असल्यास), तुमचे काम, जबाबदाऱ्या, दिनक्रम, उद्दिष्टे आणि टाइप केलेले प्रश्न पाठवले जातात. नाव पाठवले जात नाही. तुम्ही लिहिलेल्या मजकुरातील नावे, जन्म तारीख, वेळ व ठिकाण, फोन आणि ईमेल पाठवण्यापूर्वी आपोआप काढले जातात; पण हे पूर्णपणे अचूक नसते, म्हणून ते तिथे लिहू नका.\n\nसेटिंग्जमधील गोपनीयता केंद्रातून सर्व माहिती काढता येते: पाहुण्याची माहिती लगेच, तर साइन इन केलेले खाते काही दिवसांच्या मुदतीनंतर. त्या मुदतीत तुम्ही रद्द करू शकता.\n\nबीजके आणि पैशांची खातेवही यांसारख्या काही नोंदी वैयक्तिक तपशिलांशिवाय ठेवल्या जातात. बॅकअप प्रती १४ दिवसांत संपतात.\n\nतुमच्या कुंडलीची अपलोड केलेली फाइल, तिच्यातून तुम्ही भरलेल्या राशी आणि त्यांचे विवेचन कूटबद्ध साठवले जाते. ती फाइल फक्त तुम्हाला दाखवण्यासाठी आणि समजावण्यासाठी वापरली जाते (PDF मधील मजकूर आमच्या सर्व्हरवर वाचून जन्म तपशीलांचा फॉर्म भरला जातो); ती बाहेरच्या कोणत्याही सेवेकडे पाठवली जात नाही. अपलोड पानावरील यादीतून ती कधीही काढता येते; खाते काढल्यावर किंवा साठवलेली माहिती पुसल्यावरही ती काढली जाते.\n\nसंपर्क: $email';
  }

  @override
  String get dataCredits =>
      'स्थान माहिती: GeoNames (CC BY 4.0). वेळ विभाग सीमा: OpenStreetMap योगदानकर्ते (ODbL). ग्रहगणित: NASA JPL DE440.';

  @override
  String get tapPlanet => 'माहितीसाठी ग्रहावर टॅप करा';

  @override
  String get about_sun => 'रवी आत्मविश्वास आणि नेतृत्व दर्शवतो.';

  @override
  String get about_moon => 'चंद्र मन आणि भावना दर्शवतो.';

  @override
  String get about_mars => 'मंगळ धैर्य आणि कृती दर्शवतो.';

  @override
  String get about_mercury => 'बुध बुद्धी आणि संवाद दर्शवतो.';

  @override
  String get about_jupiter => 'गुरू ज्ञान आणि वाढ दर्शवतो.';

  @override
  String get about_venus => 'शुक्र नाती आणि कला दर्शवतो.';

  @override
  String get about_saturn => 'शनी शिस्त आणि सातत्य दर्शवतो.';

  @override
  String get about_rahu => 'राहू नवीन आणि वेगळ्या वाटा दर्शवतो.';

  @override
  String get about_ketu => 'केतू चिंतन आणि साधेपणा दर्शवतो.';

  @override
  String get badCode => 'कोड चुकीचा आहे किंवा त्याची वेळ संपली आहे.';

  @override
  String get tooManyQuestions => 'जास्तीत जास्त ५ प्रश्न विचारता येतात.';

  @override
  String get pickDate => 'दिनदर्शिकेतून निवडा';

  @override
  String get day => 'दिवस';

  @override
  String get month => 'महिना';

  @override
  String get year => 'वर्ष';

  @override
  String get hour => 'तास';

  @override
  String get minute => 'मिनिट';

  @override
  String get am => 'सकाळी (AM)';

  @override
  String get pm => 'दुपारी/रात्री (PM)';

  @override
  String get use24h => '२४ तासांचे घड्याळ';

  @override
  String get savedPeople => 'जतन केलेल्या व्यक्ती';

  @override
  String get fillFrom => 'जतन केलेला तपशील वापरा';

  @override
  String get newForPerson => 'याच व्यक्तीसाठी नवी कुंडली';

  @override
  String get status_queued => 'विश्लेषण तयार होत आहे';

  @override
  String get status_delayed => 'विश्लेषण थोड्या वेळाने मिळेल';

  @override
  String get status_ready => 'तयार';

  @override
  String get panchangPlace => 'पंचांगाचे ठिकाण';

  @override
  String get sunrise => 'सूर्योदय';

  @override
  String get sunset => 'सूर्यास्त';

  @override
  String get close => 'बंद करा';

  @override
  String chartDescription(String house, String sign, String planets) {
    return '$house: $sign. ग्रह: $planets';
  }

  @override
  String get noPlanets => 'नाही';

  @override
  String get kundliReady => 'तुमची कुंडली तयार आहे.';

  @override
  String get openKundli => 'कुंडली पाहा';

  @override
  String get needLagna => 'जन्मस्थान यादीतून निवडा.';

  @override
  String get topic_career => 'काम आणि करिअर';

  @override
  String get topic_money => 'पैसा आणि बचत';

  @override
  String get topic_trading => 'व्यापार आणि गुंतवणूक';

  @override
  String get topic_education => 'शिक्षण';

  @override
  String get topic_marriage => 'विवाह आणि भागीदारी';

  @override
  String get topic_children => 'मुले';

  @override
  String get topic_home => 'घर आणि मालमत्ता';

  @override
  String get topic_health => 'आरोग्यदायी दिनक्रम';

  @override
  String get topic_travel => 'प्रवास';

  @override
  String get topic_spiritual => 'आध्यात्मिक साधना';

  @override
  String get topic_timing => 'योग्य वेळ';

  @override
  String get chooseTopic => 'तुमचा प्रश्न कशाबद्दल आहे?';

  @override
  String get featureOff => 'ही सुविधा सध्या बंद आहे.';

  @override
  String get needPermission =>
      'दुसऱ्या व्यक्तीचे तपशील ठेवण्यासाठी त्यांची परवानगी असल्याचे निवडा.';

  @override
  String get badIdToken =>
      'साइन इन पडताळता आले नाही. कृपया पुन्हा प्रयत्न करा.';

  @override
  String get recentSignInNeeded => 'सुरक्षिततेसाठी पुन्हा एकदा साइन इन करा.';

  @override
  String get identityInUse => 'हे आधीच दुसऱ्या खात्याला जोडलेले आहे.';

  @override
  String get identityAlreadySet => 'या खात्यात असा तपशील आधीच जोडलेला आहे.';

  @override
  String get signInFirst => 'आधी साइन इन करा.';

  @override
  String get forbidden => 'हे करण्याची तुम्हाला परवानगी नाही.';

  @override
  String get exportReady => 'तुमच्या माहितीची प्रत तयार आहे.';

  @override
  String deletionScheduled(String date) {
    return 'तुमचे खाते $date रोजी हटवले जाईल. त्याआधी तुम्ही रद्द करू शकता.';
  }

  @override
  String get signInTitle => 'साइन इन';

  @override
  String get signInWithPhone => 'मोबाईल नंबरने साइन इन करा';

  @override
  String get addPhone => 'मोबाईल नंबर जोडा';

  @override
  String get phoneNumber => 'मोबाईल नंबर, +91 सह';

  @override
  String get badPhone => 'देश कोडसह योग्य मोबाईल नंबर लिहा.';

  @override
  String get badEmail => 'योग्य ईमेल पत्ता लिहा.';

  @override
  String get signOut => 'साइन आउट';

  @override
  String signedInAs(String who) {
    return '$who म्हणून साइन इन केले आहे.';
  }

  @override
  String get acceptNotice =>
      'माझे वय १८ किंवा अधिक आहे आणि मी गोपनीयता सूचना वाचून मान्य केली आहे.';

  @override
  String get needAccept => 'पुढे जाण्यासाठी ही चौकट निवडा.';

  @override
  String get profiles => 'प्रोफाइल';

  @override
  String get profilesHelp => 'कुटुंबीय आणि मित्रांचे जन्म तपशील येथे ठेवा.';

  @override
  String get noProfiles => 'अजून एकही प्रोफाइल नाही.';

  @override
  String get addProfile => 'प्रोफाइल जोडा';

  @override
  String get editProfile => 'प्रोफाइल बदला';

  @override
  String get save => 'जतन करा';

  @override
  String get saved => 'जतन झाले.';

  @override
  String get relation => 'तुमच्याशी नाते';

  @override
  String get rel_self => 'मी स्वतः';

  @override
  String get rel_spouse => 'पती / पत्नी';

  @override
  String get rel_child => 'मुलगा / मुलगी';

  @override
  String get rel_parent => 'आई / वडील';

  @override
  String get rel_sibling => 'भाऊ / बहीण';

  @override
  String get rel_relative => 'नातेवाईक';

  @override
  String get rel_friend => 'मित्र / मैत्रीण';

  @override
  String get rel_other => 'इतर';

  @override
  String get permission =>
      'या व्यक्तीचे तपशील येथे ठेवण्यास त्यांनी परवानगी दिली आहे.';

  @override
  String get dailyHoroscope => 'या व्यक्तीचे रोजचे राशिभविष्य हवे';

  @override
  String get horoscopeFor => 'माझे रोजचे राशिभविष्य कोणासाठी';

  @override
  String get nobody => 'निवडलेले नाही';

  @override
  String get history => 'आधीचे बदल';

  @override
  String get noHistory => 'जन्म तपशीलात अजून बदल केलेला नाही.';

  @override
  String changedOn(String date) {
    return 'बदलल्याची तारीख: $date';
  }

  @override
  String get deleteProfile => 'प्रोफाइल हटवा';

  @override
  String get deleteProfileAsk => 'ही प्रोफाइल आणि तिचा इतिहास हटवायचा?';

  @override
  String get consents => 'संमती';

  @override
  String get consentsHelp => 'कोणत्याही वेळी संमती देऊ किंवा मागे घेऊ शकता.';

  @override
  String get con_privacy => 'गोपनीयता सूचना';

  @override
  String get con_privacy_help => 'तुमची माहिती कशी वापरली जाते हे मान्य करणे.';

  @override
  String get con_storage => 'माहिती साठवणे';

  @override
  String get con_storage_help =>
      'कुंडली तयार करून पुन्हा दाखवण्यासाठी तपशील साठवणे.';

  @override
  String get con_improve => 'सेवा सुधारण्यासाठी वापर';

  @override
  String get con_improve_help =>
      'ओळख काढून टाकलेली माहिती सेवा सुधारण्यासाठी वापरणे.';

  @override
  String get con_marketing => 'ऑफर आणि बातम्या';

  @override
  String get con_marketing_help => 'नवीन सुविधा आणि ऑफरबद्दल संदेश पाठवणे.';

  @override
  String get privacyCentre => 'गोपनीयता केंद्र';

  @override
  String get exportData => 'माझ्या माहितीची प्रत';

  @override
  String get exportHelp => 'तुमची माहिती आणि अहवाल एका झिप फाईलमध्ये मिळतील.';

  @override
  String get exportAsk => 'प्रत मागवा';

  @override
  String get exportPreparing => 'प्रत तयार होत आहे. थोड्या वेळाने तपासा.';

  @override
  String get exportFailed => 'प्रत तयार होऊ शकली नाही. पुन्हा मागवा.';

  @override
  String get exportDownload => 'तपासा आणि डाउनलोड करा';

  @override
  String get deleteAccount => 'माझे खाते हटवा';

  @override
  String get deleteAccountHelp =>
      'काही दिवसांच्या मुदतीनंतर खाते आणि सर्व माहिती कायमची हटवली जाते. त्या मुदतीत तुम्ही रद्द करू शकता.';

  @override
  String get deleteAccountAsk => 'खाते हटवण्याची विनंती करायची?';

  @override
  String get cancelDeletion => 'हटवणे रद्द करा';

  @override
  String get deletionCancelled => 'खाते हटवणे रद्द केले.';

  @override
  String get inbox => 'संदेश';

  @override
  String get emptyInbox => 'अजून कोणताही संदेश नाही.';

  @override
  String get loadMore => 'आणखी दाखवा';

  @override
  String get unread => 'न वाचलेला';

  @override
  String get otherMessage => 'तुमच्यासाठी एक सूचना.';

  @override
  String get notificationSettings => 'सूचना सेटिंग्ज';

  @override
  String get nc_account => 'खाते आणि सुरक्षा (नेहमी चालू)';

  @override
  String get nc_reports => 'अहवाल';

  @override
  String get nc_horoscope => 'राशिभविष्य';

  @override
  String get nc_alerts => 'ग्रहस्थिती सूचना';

  @override
  String get nc_consultations => 'सल्ला सत्रे';

  @override
  String get nc_offers => 'ऑफर';

  @override
  String get quietHours => 'शांत वेळ';

  @override
  String get quietHelp => 'या वेळेत फोनवर सूचना येणार नाहीत.';

  @override
  String quietFrom(String time) {
    return 'पासून: $time';
  }

  @override
  String quietTo(String time) {
    return 'पर्यंत: $time';
  }

  @override
  String get needBoxes => 'पुढे जाण्यासाठी दोन्ही संमती आवश्यक आहेत.';

  @override
  String get storageAsk =>
      'हे पुन्हा दाखवता यावे म्हणून नाव आणि जन्म तपशील आमच्या सर्व्हरवर साठवले जातील. तुमची संमती आहे का? ती कधीही मागे घेता येईल.';

  @override
  String get agree => 'संमती द्या';

  @override
  String get unknownNotice =>
      'संमतीची सूचना बदलली आहे. कृपया पुन्हा प्रयत्न करा.';

  @override
  String get emailSignInNeeded =>
      'या ईमेलचे खाते आधीच आहे. आधी ईमेलवर येणाऱ्या कोडने साइन इन करा.';

  @override
  String get storageWithdrawn =>
      'माहिती साठवण्याची संमती तुम्ही मागे घेतली आहे. साठवलेल्या प्रोफाइल आणि कुंडल्या हटवायच्या असल्यास येथे दाबा.';

  @override
  String get withdrawStorageAsk =>
      'यापुढे काहीही साठवले जाणार नाही. आधी साठवलेल्या प्रोफाइल आणि कुंडल्या ठेवायच्या की हटवायच्या?';

  @override
  String get keepData => 'ठेवा';

  @override
  String get eraseStored => 'साठवलेली माहिती हटवा';

  @override
  String get eraseStoredAsk =>
      'साठवलेल्या सर्व प्रोफाइल आणि कुंडल्या कायमच्या हटवायच्या?';

  @override
  String get profileNeeded => 'आधी एक प्रोफाइल निवडा.';

  @override
  String get dateRange => 'ही तारीख किंवा कालावधी चालत नाही. कृपया बदलून पहा.';

  @override
  String get noSunrise =>
      'या ठिकाणी त्या दिवशी सूर्योदय किंवा सूर्यास्त होत नाही.';

  @override
  String get birthTimeNeeded => 'यासाठी जन्मवेळ लागते.';

  @override
  String get transitAlert => 'ग्रह गोचरातील एक बदल जवळ येत आहे.';

  @override
  String get linkExpired => 'ही लिंक आता चालत नाही. ॲपमधून पुन्हा डाउनलोड करा.';

  @override
  String get deletePerson => 'व्यक्ती हटवा';

  @override
  String get deletePersonAsk =>
      'ही जतन केलेली व्यक्ती आणि या उपकरणावरील तिचे अहवाल हटवायचे?';

  @override
  String get busy =>
      'सर्व्हर सध्या व्यस्त आहे. थोड्या वेळाने पुन्हा प्रयत्न करा.';

  @override
  String get freeTools => 'आणखी मोफत सेवा';

  @override
  String get horoscope => 'राशिभविष्य';

  @override
  String get horoscopeOf => 'कोणासाठी';

  @override
  String get periodDay => 'आज';

  @override
  String get periodWeek => 'आठवडा';

  @override
  String get periodMonth => 'महिना';

  @override
  String get periodYear => 'वर्ष';

  @override
  String get festivals => 'सण आणि व्रते';

  @override
  String get matching => 'गुणमिलन';

  @override
  String get muhurta => 'मुहूर्त';

  @override
  String get learn => 'शिका';

  @override
  String get annualChart => 'वर्षफळ';

  @override
  String get upcoming => 'आगामी तारखा';

  @override
  String get dashaExplorer => 'दशा क्रम';

  @override
  String get chartViewer => 'वर्ग कुंडल्या';

  @override
  String get profileTools => 'या व्यक्तीसाठी';

  @override
  String get monthView => 'महिन्याचे पंचांग';

  @override
  String get previous => 'मागील';

  @override
  String get nextOne => 'पुढील';

  @override
  String get tithi => 'तिथी';

  @override
  String get nakshatra => 'नक्षत्र';

  @override
  String get yogaName => 'योग';

  @override
  String get karana => 'करण';

  @override
  String get moonSign => 'चंद्र रास';

  @override
  String get moonrise => 'चंद्रोदय';

  @override
  String get moonset => 'चंद्रास्त';

  @override
  String get dayTimings => 'दिवसातील वेळा';

  @override
  String get choghadiya => 'चौघडिया';

  @override
  String upto(String time) {
    return '$time पर्यंत';
  }

  @override
  String get traditionMr => 'मराठी पद्धत (अमान्त)';

  @override
  String get traditionHi => 'हिंदी पद्धत (पौर्णिमान्त)';

  @override
  String get personGroom => 'पहिली व्यक्ती (वर)';

  @override
  String get personBride => 'दुसरी व्यक्ती (वधू)';

  @override
  String get useProfile => 'साठवलेली प्रोफाइल';

  @override
  String get typeDetails => 'तपशील भरा';

  @override
  String get checkMatch => 'गुण जुळवा';

  @override
  String get matchingNoteHeading => 'लक्षात घ्या';

  @override
  String get matchingStarUncertain =>
      'जन्मवेळ नक्की नसल्याने जन्मनक्षत्र किंवा चंद्रराशी बदलू शकते. म्हणून हे गुण अंदाजे आहेत. जन्मवेळ तपासून पुन्हा गुणमिलन करा.';

  @override
  String get savedMatches => 'साठवलेली गुणमिलने';

  @override
  String get needBothPeople => 'दोन्ही व्यक्तींचा तपशील पूर्ण करा.';

  @override
  String get deleteItemAsk => 'हे हटवायचे?';

  @override
  String get muhKind => 'कशासाठी';

  @override
  String get muh_marriage => 'विवाह';

  @override
  String get muh_griha_pravesh => 'गृहप्रवेश';

  @override
  String get muh_vehicle => 'वाहन खरेदी';

  @override
  String get muh_business_start => 'व्यवसाय आरंभ';

  @override
  String get muh_naming => 'नामकरण';

  @override
  String get muh_travel => 'प्रवास';

  @override
  String get muh_property => 'मालमत्ता खरेदी';

  @override
  String dateFrom(String date) {
    return 'पासून: $date';
  }

  @override
  String dateTo(String date) {
    return 'पर्यंत: $date';
  }

  @override
  String get forProfiles => 'कोणाच्या चंद्रबळासह (जास्तीत जास्त ४)';

  @override
  String get findTimes => 'मुहूर्त शोधा';

  @override
  String get saveSearch => 'हा शोध साठवा';

  @override
  String get savedSearches => 'साठवलेले शोध';

  @override
  String get placeNeeded => 'आधी ठिकाण निवडा.';

  @override
  String get dashaVimshottari => 'विंशोत्तरी';

  @override
  String get dashaYogini => 'योगिनी';

  @override
  String get dashaChar => 'चर';

  @override
  String get runningNow => 'सध्या सुरू';

  @override
  String get yogini_mangala => 'मंगला';

  @override
  String get yogini_pingala => 'पिंगला';

  @override
  String get yogini_dhanya => 'धान्या';

  @override
  String get yogini_bhramari => 'भ्रामरी';

  @override
  String get yogini_bhadrika => 'भद्रिका';

  @override
  String get yogini_ulka => 'उल्का';

  @override
  String get yogini_siddha => 'सिद्धा';

  @override
  String get yogini_sankata => 'संकटा';

  @override
  String get chalitChart => 'भाव चलित';

  @override
  String get division => 'वर्ग';

  @override
  String get chalitShifted => 'राशी कुंडलीपेक्षा स्थान बदलले';

  @override
  String get placeLabel => 'ठिकाण (शहर, तालुका किंवा गाव)';

  @override
  String get ageNeeded =>
      'हे खरेदी करण्यासाठी तुमचे वय १८ वर्षे किंवा अधिक असल्याची खात्री द्या.';

  @override
  String get priceUnavailable => 'हे सध्या विक्रीसाठी उपलब्ध नाही.';

  @override
  String get paymentsUnavailable =>
      'पेमेंट सध्या उपलब्ध नाही. थोड्या वेळाने पुन्हा प्रयत्न करा.';

  @override
  String get paymentPathBlocked => 'या डिव्हाइसवर ही खरेदी करता येत नाही.';

  @override
  String get purchaseRefunded =>
      'ही खरेदी पूर्ण करता आली नाही. तुमचे पैसे परत केले जातील.';

  @override
  String get paymentCancelled => 'पेमेंट पूर्ण केले नाही.';

  @override
  String get paymentFailed => 'पेमेंट होऊ शकले नाही. पुन्हा प्रयत्न करा.';

  @override
  String get paymentPending =>
      'पेमेंट अजून बाकी आहे. पूर्ण झाल्यावर खरेदी आपोआप दिसेल.';

  @override
  String get paymentConfirming => 'पेमेंटची खात्री झाल्यावर ते येथे दिसेल.';

  @override
  String get quoteExpired =>
      'किंमत पुन्हा तपासण्याची गरज आहे. कृपया पुन्हा प्रयत्न करा.';

  @override
  String get badCoupon => 'हा कूपन कोड लागू होत नाही.';

  @override
  String get badAmount => 'ही रक्कम चालणार नाही.';

  @override
  String get badSignature => 'विनंतीची खात्री करता आली नाही.';

  @override
  String get tryAgain => 'थोड्या वेळाने पुन्हा प्रयत्न करा.';

  @override
  String get idempotencyKeyNeeded =>
      'विनंती अपूर्ण आहे. कृपया अ‍ॅप अद्ययावत करा.';

  @override
  String get idempotencyKeyReused =>
      'ही विनंती आधीच वेगळ्या तपशिलांसह पाठवली होती.';

  @override
  String get purchaseNotVerified => 'खरेदीची खात्री झाली नाही.';

  @override
  String get alreadyProcessed => 'हा व्यवहार आधीच नोंदवला आहे.';

  @override
  String get refundTooLarge => 'परताव्याची रक्कम शिल्लक रकमेपेक्षा जास्त आहे.';

  @override
  String get storeRefundOnly => 'या खरेदीचा परतावा अ‍ॅप स्टोअरमधूनच मिळतो.';

  @override
  String get refundPending => 'एक परतावा अजून प्रक्रियेत आहे.';

  @override
  String get adjustmentTooLarge => 'ही रक्कम ठरवलेल्या मर्यादेबाहेर आहे.';

  @override
  String get walletBalanceLow => 'वॉलेटमध्ये या खरेदीसाठी पुरेशी शिल्लक नाही.';

  @override
  String get walletBalance =>
      'खाते हटवण्यापूर्वी वॉलेटमधील शिल्लक वापरा किंवा परतावा मागा.';

  @override
  String get activeSubscription => 'तुमची सदस्यता आधीच सुरू आहे.';

  @override
  String get planUnavailable => 'ही योजना सध्या उपलब्ध नाही.';

  @override
  String get cancelInStore => 'ही सदस्यता अ‍ॅप स्टोअरमधून रद्द करा.';

  @override
  String get reportNotReady => 'अहवाल अजून तयार होत आहे.';

  @override
  String get questionNeeded => 'या अहवालासाठी किमान एक प्रश्न लिहा.';

  @override
  String get paymentReceived => 'तुमचे पेमेंट मिळाले.';

  @override
  String get refundDone => 'तुमचा परतावा पाठवला आहे.';

  @override
  String get reportReady => 'तुमचा अहवाल तयार आहे.';

  @override
  String get walletRecharge => 'वॉलेट रिचार्ज';

  @override
  String get refundTermsDigital => 'अहवाल तयार न झाल्यास पूर्ण परतावा मिळतो.';

  @override
  String get refundTermsSubscription =>
      'सदस्यता कधीही रद्द करता येते; भरलेल्या कालावधीपर्यंत ती सुरू राहते.';

  @override
  String get refundTermsWallet => 'वापरलेली नसलेली रक्कम परत मागता येते.';

  @override
  String get reportCareer => 'करिअर अहवाल';

  @override
  String get reportCareerAbout =>
      'काम, पैसा आणि शिकणे यांवर सविस्तर मार्गदर्शन.';

  @override
  String get reportFamily => 'कुटुंब अहवाल';

  @override
  String get reportFamilyAbout => 'कुटुंब, मन आणि दिनक्रम यांवर मार्गदर्शन.';

  @override
  String get reportYear => 'पुढील वर्ष अहवाल';

  @override
  String get reportYearAbout =>
      'सध्याचे ग्रहमान आणि पुढील बारा महिन्यांची योजना.';

  @override
  String get reportQuestions => 'प्रश्नोत्तर अहवाल';

  @override
  String get reportQuestionsAbout =>
      'तुमच्या पाच प्रश्नांपर्यंत कुंडलीनुसार उत्तरे.';

  @override
  String get reportVastu => 'वास्तु अहवाल';

  @override
  String get planMonthly => 'मासिक सदस्यता';

  @override
  String get planYearly => 'वार्षिक सदस्यता';

  @override
  String get reportPending =>
      'तुमचा पैसे भरलेला अहवाल अजून मिळालेला नाही. तो तयार झाल्यावर किंवा परतावा मिळाल्यावर खाते हटवता येईल.';

  @override
  String get reportOrdered =>
      'या मालमत्तेचा पैसे भरलेला अहवाल अजून तयार व्हायचा आहे. तो मिळाल्यावर नवीन घेता येईल.';

  @override
  String get notYourself => 'स्वतःच्या खात्यावर हा व्यवहार करता येत नाही.';

  @override
  String get refundNotPending => 'हा परतावा प्रलंबित नाही.';

  @override
  String get paidReports => 'सशुल्क अहवाल';

  @override
  String get myReports => 'माझे अहवाल';

  @override
  String get orderReport => 'हा अहवाल मागवा';

  @override
  String get taxAtCheckout => 'कराचा तपशील पुढील पायरीवर दिसेल';

  @override
  String get chooseProfile => 'कोणाचा अहवाल?';

  @override
  String get noProfileForReport =>
      'अहवालासाठी आधी जन्म तपशीलांचे प्रोफाइल जतन करा.';

  @override
  String get questionShort => 'प्रत्येक प्रश्न किमान ३ अक्षरांचा असावा.';

  @override
  String get couponOptional => 'कूपन कोड (ऐच्छिक)';

  @override
  String get seePrice => 'किंमत पाहा';

  @override
  String get priceSummary => 'किंमत तपशील';

  @override
  String get price => 'किंमत';

  @override
  String get discount => 'सवलत';

  @override
  String taxIncluded(String percent) {
    return 'कर $percent% (किंमतीत समाविष्ट)';
  }

  @override
  String taxAdded(String percent) {
    return 'कर $percent%';
  }

  @override
  String get refundTerms => 'परताव्याच्या अटी';

  @override
  String get paymentsNotYet =>
      'पेमेंट अजून सुरू झालेले नाही. तुमच्याकडून कोणतीही रक्कम घेतलेली नाही.';

  @override
  String payAmount(String amount) {
    return '$amount भरा';
  }

  @override
  String payFromWallet(String balance) {
    return 'वॉलेटमधून भरा (शिल्लक $balance)';
  }

  @override
  String get ageTitle => 'वयाची खात्री';

  @override
  String get ageAsk =>
      'खरेदी करण्यासाठी तुमचे वय १८ वर्षे किंवा अधिक असणे आवश्यक आहे.';

  @override
  String get ageYes => 'माझे वय १८ किंवा अधिक आहे';

  @override
  String get noReports => 'अजून एकही अहवाल मागवलेला नाही.';

  @override
  String get refresh => 'ताजे करा';

  @override
  String get orderAwaitingPayment => 'पेमेंटची प्रतीक्षा';

  @override
  String get orderPreparing => 'तयार होत आहे';

  @override
  String get orderReady => 'तयार';

  @override
  String get orderFailed => 'तयार करता आला नाही';

  @override
  String get orderRefunded => 'परतावा दिला';

  @override
  String get wallet => 'वॉलेट';

  @override
  String get walletBalanceTitle => 'शिल्लक';

  @override
  String get addMoney => 'रक्कम जमा करा';

  @override
  String get creditPromo => 'भेट रक्कम';

  @override
  String get creditPlay => 'Google Play मधून जमा';

  @override
  String get creditAdded => 'जमा केलेली रक्कम';

  @override
  String get invoices => 'पावत्या';

  @override
  String get invoice => 'कर पावती';

  @override
  String get noInvoices => 'अजून एकही पावती नाही.';

  @override
  String get invoiceNumber => 'पावती क्रमांक';

  @override
  String get date => 'तारीख';

  @override
  String get seller => 'विक्रेता';

  @override
  String get buyer => 'ग्राहक';

  @override
  String get taxableValue => 'करपात्र रक्कम';

  @override
  String get creditNote => 'परतावा पावती';

  @override
  String get refunded => 'परत केलेली रक्कम';

  @override
  String get plans => 'सदस्यता योजना';

  @override
  String everyDays(String days) {
    return 'दर $days दिवसांनी';
  }

  @override
  String get choosePlan => 'ही योजना निवडा';

  @override
  String get mySubscription => 'माझी सदस्यता';

  @override
  String get noSubscription => 'तुमची सध्या कोणतीही सदस्यता नाही.';

  @override
  String get subActive => 'सुरू आहे';

  @override
  String get subCancelled => 'रद्द झाली';

  @override
  String get subEnded => 'संपली आहे';

  @override
  String get subHalted => 'पेमेंट न झाल्याने थांबली आहे';

  @override
  String renewsOn(String date) {
    return 'पुढील नूतनीकरण: $date';
  }

  @override
  String endsOn(String date) {
    return '$date रोजी संपेल';
  }

  @override
  String get cancelSubscription => 'सदस्यता रद्द करा';

  @override
  String get cancelSubscriptionAsk =>
      'नूतनीकरण थांबेल. भरलेल्या कालावधीपर्यंत सदस्यता सुरू राहील.';

  @override
  String get sessionNotRequested => 'ही विनंती आता उपलब्ध नाही.';

  @override
  String get sessionNotActive => 'सल्ला सत्र सध्या सुरू नाही.';

  @override
  String get badMessage => 'हा संदेश पाठवता आला नाही.';

  @override
  String get notAstrologer => 'ही सोय फक्त ज्योतिषांसाठी आहे.';

  @override
  String get alreadyApplied => 'तुमचा अर्ज आधीच आला आहे.';

  @override
  String get badSkill => 'विषयाचे नाव ओळखता आले नाही.';

  @override
  String get contentNotAllowed =>
      'यात संपर्क तपशील, हमी किंवा उपचाराचा दावा असू शकत नाही.';

  @override
  String get wrongStatus => 'सध्याच्या टप्प्यावर हे करता येत नाही.';

  @override
  String get badTest => 'तिन्ही कुंडल्यांची उत्तरे द्या.';

  @override
  String get agreementNeeded => 'सध्याचा करार वाचून स्वीकारा.';

  @override
  String get rateOutOfRange => 'दर ठरवलेल्या मर्यादेत ठेवा.';

  @override
  String get notApproved => 'मान्यता आणि KYC पूर्ण झाल्यावरच हे करता येईल.';

  @override
  String get badSlot => 'वेळेची सुरुवात शेवटापूर्वी असावी.';

  @override
  String get sessionBusy => 'तुमचे किंवा ज्योतिषांचे दुसरे सत्र सुरू आहे.';

  @override
  String get astrologerOffline => 'ज्योतिषी सध्या ऑनलाइन नाहीत.';

  @override
  String get deletionCancelledByStaff =>
      'आमच्या टीमने सुरू केलेली खाते हटवण्याची विनंती रद्द केली आहे.';

  @override
  String get previewNoticeOutdated =>
      'संमतीचा मजकूर बदलला आहे. कृपया ॲप अद्ययावत करा.';

  @override
  String get shareConsentNeeded => 'कुंडली दाखवण्यासाठी तुमची संमती हवी.';

  @override
  String get disputeNotAllowed => 'या सत्रावर आता तक्रार नोंदवता येत नाही.';

  @override
  String get disputeResolved => 'या तक्रारीवर निर्णय झाला आहे.';

  @override
  String get payoutNotPending => 'ही देय रक्कम आता बदलता येत नाही.';

  @override
  String get payoutNotReady => 'देय रक्कम पाठवण्यासाठी मान्यता आणि KYC हवी.';

  @override
  String get reviewNotAllowed => 'पैसे भरलेल्या सत्रानंतरच अभिप्राय देता येतो.';

  @override
  String get alreadyReviewed => 'या सत्राचा अभिप्राय आधीच दिला आहे.';

  @override
  String get alreadyReplied => 'उत्तर आधीच दिले आहे.';

  @override
  String get summaryNotAllowed => 'आता सारांश पाठवता येत नाही.';

  @override
  String get approvalIncomplete => 'चाचणी, मुलाखत आणि करार पूर्ण व्हायला हवेत.';

  @override
  String get badScores => 'प्रत्येक निकषाचे गुण मर्यादेत द्या.';

  @override
  String get badSetting => 'ही सेटिंग चुकीची आहे.';

  @override
  String get sessionOpen => 'सल्ला सत्र संपल्यावर खाते हटवता येईल.';

  @override
  String get disputeOpen => 'तक्रारीवर निर्णय झाल्यावर खाते हटवता येईल.';

  @override
  String get earningsPending => 'तुमची देय रक्कम मिळाल्यावर खाते हटवता येईल.';

  @override
  String get sessionAccepted => 'ज्योतिषांनी तुमची विनंती स्वीकारली आहे.';

  @override
  String get sessionDeclined => 'ज्योतिषांना सध्या वेळ नाही.';

  @override
  String get sessionExpired =>
      'विनंतीला उत्तर मिळाले नाही. पैसे कापलेले नाहीत.';

  @override
  String get sessionEnded => 'सल्ला सत्र संपले आहे.';

  @override
  String get consultRequest => 'सल्ल्यासाठी नवीन विनंती आली आहे.';

  @override
  String get summaryReady => 'तुमच्या सत्राचा सारांश तयार आहे.';

  @override
  String get payoutPaid => 'तुमची देय रक्कम पाठवली आहे.';

  @override
  String get astrologerStatus => 'तुमच्या अर्जाची स्थिती बदलली आहे.';

  @override
  String get interviewScheduled => 'तुमच्या मुलाखतीची वेळ ठरली आहे.';

  @override
  String get summaryTemplateGuidance =>
      'आज आपण हे विषय पाहिले. तुमच्यासाठी पुढील कृती: …';

  @override
  String get summaryTemplateFollowUp =>
      'पुढच्या भेटीपर्यंत हे करून पाहा आणि काय बदलले ते नोंदवा: …';

  @override
  String get nothingToSettle => 'द्यायची कोणतीही रक्कम बाकी नाही.';

  @override
  String get consultTitle => 'ज्योतिषांशी बोला';

  @override
  String get consultHistory => 'माझी सल्ला सत्रे';

  @override
  String get forAstrologers => 'ज्योतिषी म्हणून काम करा';

  @override
  String get consultOff => 'सल्ला सेवा सध्या बंद आहे.';

  @override
  String get filters => 'गाळणी';

  @override
  String get searchName => 'नावाने शोधा';

  @override
  String get anyLanguage => 'कोणतीही भाषा';

  @override
  String get anySkill => 'कोणताही विषय';

  @override
  String get anyPrice => 'कोणताही दर';

  @override
  String upToRate(String rate) {
    return '$rate/मिनिट पर्यंत';
  }

  @override
  String get anyRating => 'कोणतेही रेटिंग';

  @override
  String ratingAtLeast(String stars) {
    return '$stars★ आणि वर';
  }

  @override
  String get onlineOnly => 'फक्त ऑनलाइन';

  @override
  String get favouritesOnly => 'आवडते';

  @override
  String get sortBy => 'क्रम';

  @override
  String get sortRating => 'रेटिंग';

  @override
  String get sortPriceLow => 'कमी दर आधी';

  @override
  String get sortPriceHigh => 'जास्त दर आधी';

  @override
  String get sortExperience => 'अनुभव';

  @override
  String get noAstrologers => 'या निवडीत कोणी ज्योतिषी नाही.';

  @override
  String get statusOnline => 'ऑनलाइन';

  @override
  String get statusBusy => 'व्यस्त';

  @override
  String get statusOffline => 'ऑफलाइन';

  @override
  String get verified => 'पडताळलेले';

  @override
  String perMinute(String rate) {
    return '$rate प्रति मिनिट';
  }

  @override
  String yearsExperience(String years) {
    return 'अनुभव: $years वर्षे';
  }

  @override
  String get noRating => 'अजून रेटिंग नाही';

  @override
  String get addFavourite => 'आवडत्यांत जोडा';

  @override
  String get removeFavourite => 'आवडत्यांतून काढा';

  @override
  String get reviews => 'अभिप्राय';

  @override
  String get noReviews => 'अजून एकही अभिप्राय नाही.';

  @override
  String get replyFromAstrologer => 'ज्योतिषांचे उत्तर';

  @override
  String get availability => 'उपलब्ध वेळा (भारतीय वेळ)';

  @override
  String get day0 => 'सोमवार';

  @override
  String get day1 => 'मंगळवार';

  @override
  String get day2 => 'बुधवार';

  @override
  String get day3 => 'गुरुवार';

  @override
  String get day4 => 'शुक्रवार';

  @override
  String get day5 => 'शनिवार';

  @override
  String get day6 => 'रविवार';

  @override
  String get skill_vedic => 'वैदिक';

  @override
  String get skill_kp => 'के.पी. पद्धत';

  @override
  String get skill_jaimini => 'जैमिनी';

  @override
  String get skill_lal_kitab => 'लाल किताब';

  @override
  String get requestChat => 'चॅटची विनंती करा';

  @override
  String minimumNeeded(String minutes, String amount) {
    return 'सुरू करण्यासाठी किमान $minutes मिनिटांची रक्कम ($amount) लागते.';
  }

  @override
  String get shareChart => 'कुंडली शेअर करा';

  @override
  String get shareNone => 'शेअर करू नका';

  @override
  String get shareConsent =>
      'या सत्रासाठी ही जन्म माहिती आणि कुंडली ज्योतिषांना दाखवायला मी संमती देतो/देते.';

  @override
  String get stopSharing => 'शेअर करणे थांबवा';

  @override
  String get sharedNow => 'तुमची कुंडली ज्योतिषांना दिसते आहे.';

  @override
  String get previewConsent =>
      'ज्योतिषांनी विनंती स्वीकारण्यापूर्वी माझा प्रश्न आणि, कुंडली शेअर करत असल्यास, तिचे लग्न, राशी, नक्षत्र व चालू दशा त्यांना दाखवायला मी संमती देतो/देते. प्रश्नात नाव, फोन नंबर किंवा जन्म तपशील लिहू नका; ते लपवण्याचा प्रयत्न केला जातो, पण पूर्ण खात्री देता येत नाही.';

  @override
  String get previewTitle => 'विनंतीचा आढावा';

  @override
  String get previewNotShared =>
      'स्वीकारण्यापूर्वी दाखवायला ग्राहकाने संमती दिलेली नाही.';

  @override
  String get previewSharedNow => 'तुमचा आढावा ज्योतिषांना दिसत आहे.';

  @override
  String get stopPreview => 'आढावा दाखवणे थांबवा';

  @override
  String get consultQuestion => 'तुमचा प्रश्न (ऐच्छिक)';

  @override
  String get waitingForAstrologer => 'ज्योतिषांच्या उत्तराची वाट पाहत आहोत...';

  @override
  String get waitingToStart => 'दोघे जोडले की सत्र सुरू होईल.';

  @override
  String get sessionPaused => 'जोडणी तुटली आहे. तोपर्यंत पैसे कापले जात नाहीत.';

  @override
  String get reconnecting => 'पुन्हा जोडत आहोत...';

  @override
  String get cancelRequest => 'विनंती रद्द करा';

  @override
  String get acceptRequest => 'स्वीकारा';

  @override
  String get declineRequest => 'नाकारा';

  @override
  String get endSession => 'सत्र संपवा';

  @override
  String get endSessionAsk => 'हे सत्र आता संपवायचे?';

  @override
  String get billedTime => 'वेळ';

  @override
  String get runningCost => 'खर्च';

  @override
  String get balanceLeft => 'उपलब्ध रक्कम';

  @override
  String lowBalance(String time) {
    return 'शिल्लक कमी आहे. अंदाजे $time बाकी.';
  }

  @override
  String get topUp => 'रक्कम भरा';

  @override
  String get typingNow => 'लिहीत आहेत...';

  @override
  String get messageHint => 'संदेश लिहा';

  @override
  String get sendMessage => 'पाठवा';

  @override
  String get msgSending => 'पाठवत आहे';

  @override
  String get msgSent => 'पाठवले';

  @override
  String get msgDelivered => 'पोहोचले';

  @override
  String get msgRead => 'वाचले';

  @override
  String get endedBy_userEnded => 'वापरकर्त्याने सत्र संपवले.';

  @override
  String get endedBy_astrologerEnded => 'ज्योतिषांनी सत्र संपवले.';

  @override
  String get endedBy_balanceExhausted => 'शिल्लक संपल्याने सत्र संपले.';

  @override
  String get endedBy_graceExpired => 'जोडणी परत न आल्याने सत्र संपले.';

  @override
  String get endedBy_slotEnded => 'ठरलेली वेळ संपल्याने सत्र संपले.';

  @override
  String get endedBy_reservedUsed => 'आगाऊ भरलेली रक्कम संपल्याने सत्र संपले.';

  @override
  String get endedBy_noAnswer =>
      'ज्योतिषांनी उत्तर दिले नाही. पैसे कापले नाहीत.';

  @override
  String get endedBy_cancelled => 'विनंती रद्द झाली.';

  @override
  String get endedBy_declined => 'विनंती स्वीकारली नाही. पैसे कापले नाहीत.';

  @override
  String get endedBy_other => 'सत्र संपले.';

  @override
  String get transcript => 'संवाद';

  @override
  String get noMessages => 'या सत्रात संदेश नाहीत.';

  @override
  String get summaryTitle => 'ज्योतिषांचा सारांश';

  @override
  String get noSummary => 'सारांश अजून आलेला नाही.';

  @override
  String get writeSummary => 'सारांश लिहा';

  @override
  String get sendSummary => 'सारांश पाठवा';

  @override
  String get useTemplate => 'नमुना वापरा';

  @override
  String get rateSession => 'तुमचा अनुभव सांगा';

  @override
  String starsN(String stars) {
    return '$stars तारे';
  }

  @override
  String get reviewText => 'अभिप्राय (ऐच्छिक)';

  @override
  String get sendReview => 'अभिप्राय पाठवा';

  @override
  String get reviewSent => 'अभिप्राय तपासणीनंतर दिसेल.';

  @override
  String get replyToReview => 'अभिप्रायाला उत्तर';

  @override
  String get reportSession => 'तक्रार नोंदवा';

  @override
  String get disputeSession => 'शुल्कावर आक्षेप';

  @override
  String get reasonLabel => 'कारण (किमान ३ अक्षरे)';

  @override
  String get reportSent => 'तक्रार मिळाली.';

  @override
  String get disputeSent => 'आक्षेप नोंदवला.';

  @override
  String get disputeStatus_open => 'आक्षेप तपासणीत आहे.';

  @override
  String get disputeStatus_rejected =>
      'आक्षेपावर निर्णय झाला आहे. परतावा दिलेला नाही.';

  @override
  String disputeStatus_resolved(String amount) {
    return 'आक्षेप निकाली निघाला. परतावा: $amount';
  }

  @override
  String get blockPerson => 'ब्लॉक करा';

  @override
  String get blockAsk => 'यानंतर तुम्ही एकमेकांना सापडणार नाही. ब्लॉक करायचे?';

  @override
  String get blocked => 'ब्लॉक केले.';

  @override
  String get chartTab => 'कुंडली';

  @override
  String get chatTab => 'चॅट';

  @override
  String get notesTab => 'टिपणे';

  @override
  String get notShared => 'वापरकर्त्याने कुंडली शेअर केलेली नाही.';

  @override
  String get questionsAsked => 'विचारलेले प्रश्न';

  @override
  String get findings => 'निष्कर्ष';

  @override
  String get privateNotes => 'खाजगी टिपणे (फक्त तुम्हाला दिसतात)';

  @override
  String get dashboard => 'ज्योतिषी दालन';

  @override
  String get applyTitle => 'ज्योतिषी अर्ज';

  @override
  String get displayName => 'दाखवायचे नाव';

  @override
  String get experienceYears => 'अनुभव (वर्षे)';

  @override
  String get systemsLabel => 'पद्धती';

  @override
  String get languagesLabel => 'भाषा';

  @override
  String get skillsLabel => 'विषय';

  @override
  String get sampleWork => 'तुमच्या कामाचा नमुना (किमान २० अक्षरे)';

  @override
  String get submitApplication => 'अर्ज पाठवा';

  @override
  String get checkFields => 'सर्व माहिती पूर्ण भरा.';

  @override
  String get skillsTest => 'कौशल्य चाचणी';

  @override
  String get testHelp =>
      'प्रत्येक कुंडलीचे तुमचे विश्लेषण लिहा (किमान २० अक्षरे).';

  @override
  String get submitTest => 'चाचणी पाठवा';

  @override
  String get agreementTitle => 'करार';

  @override
  String get agreementText =>
      'मी प्लॅटफॉर्मचे आचारनियम पाळेन: संपर्क माहिती मागणार नाही, भीती दाखवणार नाही, खात्रीचे दावे करणार नाही. (नमुना: वकिलाकडून तपासणी बाकी.)';

  @override
  String get acceptAgreement => 'करार मान्य करा';

  @override
  String get appStatus_applied => 'अर्ज मिळाला. चाचणी आणि करार पूर्ण करा.';

  @override
  String get appStatus_test => 'चाचणी तपासणीत आहे.';

  @override
  String get appStatus_interview => 'मुलाखत ठरली आहे.';

  @override
  String get appStatus_approved => 'तुम्ही मान्यताप्राप्त ज्योतिषी आहात.';

  @override
  String get appStatus_rejected =>
      'अर्ज मान्य झाला नाही. पुन्हा अर्ज करू शकता.';

  @override
  String get appStatus_suspended => 'खाते स्थगित आहे.';

  @override
  String interviewAt(String when) {
    return 'मुलाखत: $when';
  }

  @override
  String get payoutSetup => 'मानधन खाते (KYC)';

  @override
  String get payoutHelp =>
      'ओळख आणि बँक तपशील पेमेंट गेटवेकडे दिले जातात, आमच्याकडे नाहीत.';

  @override
  String get phoneLabel => 'फोन (१०-१३ अंक)';

  @override
  String get emailAddress => 'ईमेल';

  @override
  String get kyc_none => 'KYC बाकी';

  @override
  String get kyc_pending => 'KYC तपासणीत';

  @override
  String get kyc_verified => 'KYC पूर्ण';

  @override
  String get goOnline => 'ऑनलाइन रहा';

  @override
  String get incoming => 'आलेल्या विनंत्या आणि सुरू सत्रे';

  @override
  String get noIncoming => 'सध्या कोणतीही विनंती नाही.';

  @override
  String get ratesTitle => 'तुमचा दर';

  @override
  String get rateRupees => 'चॅट दर (रुपये प्रति मिनिट)';

  @override
  String get profileTitle => 'सार्वजनिक प्रोफाइल';

  @override
  String bioIn(String language) {
    return 'ओळख ($language)';
  }

  @override
  String get photoLink => 'फोटोची https लिंक (ऐच्छिक)';

  @override
  String get addSlot => 'वेळ जोडा';

  @override
  String get slotFrom => 'पासून (तास:मिनिटे)';

  @override
  String get slotTo => 'पर्यंत (तास:मिनिटे)';

  @override
  String get earningsTitle => 'कमाई';

  @override
  String get outstanding => 'येणे बाकी';

  @override
  String get noEarnings => 'अजून कमाई नाही.';

  @override
  String get grossAmount => 'एकूण शुल्क';

  @override
  String get commissionAmount => 'कमिशन';

  @override
  String get netAmount => 'तुमचा वाटा';

  @override
  String get reversedAmount => 'परत घेतलेले';

  @override
  String get payoutsTitle => 'देयके';

  @override
  String get payoutStatus_pending => 'प्रलंबित';

  @override
  String get payoutStatus_paid => 'दिले';

  @override
  String get payoutStatus_reversed => 'परत घेतले';

  @override
  String get chooseMonth => 'महिना निवडा';

  @override
  String get statementMonth => 'महिन्याचे विवरण';

  @override
  String tdsTcs(String tds, String tcs) {
    return 'TDS $tds · TCS $tcs';
  }

  @override
  String get noConsults => 'अजून एकही सल्ला सत्र नाही.';

  @override
  String get disputeWindowOpen =>
      'काही सत्रांची तक्रार नोंदवण्याची मुदत अजून संपलेली नाही.';

  @override
  String get callsUnavailable => 'कॉल सेवा सध्या उपलब्ध नाही.';

  @override
  String get notACall => 'हे सत्र कॉलचे नाही.';

  @override
  String get recordingConsentNeeded => 'कॉलपूर्वी रेकॉर्डिंगला संमती लागेल.';

  @override
  String get slotTaken => 'ही वेळ आता उपलब्ध नाही.';

  @override
  String get slotNotOffered => 'ज्योतिषी या वेळी उपलब्ध नाहीत.';

  @override
  String get payModeNotAllowed => 'हा पेमेंट पर्याय उपलब्ध नाही.';

  @override
  String get appointmentClosed => 'ही भेट आता बदलता येत नाही.';

  @override
  String get appointmentNotNow => 'हे फक्त भेटीच्या वेळेच्या आसपास करता येते.';

  @override
  String get rescheduleNotAllowed => 'या भेटीची वेळ आता बदलता येत नाही.';

  @override
  String get userNotHere => 'ग्राहक अजून आलेले नाहीत.';

  @override
  String get appointmentOpen =>
      'ठरलेली भेट पूर्ण झाल्यावर किंवा रद्द केल्यावर खाते हटवता येईल.';

  @override
  String get appointmentBooked => 'भेटीची वेळ ठरली आहे.';

  @override
  String get appointmentReminder => 'तुमची भेट लवकरच आहे.';

  @override
  String get appointmentCancelled => 'भेट रद्द झाली आहे.';

  @override
  String get appointmentMoved => 'भेटीची वेळ बदलली आहे.';

  @override
  String get appointmentNoShow => 'ठरलेली भेट झाली नाही. तपशील पाहा.';

  @override
  String get typeChat => 'चॅट';

  @override
  String get typeVoice => 'ऑडिओ कॉल';

  @override
  String get typeVideo => 'व्हिडिओ कॉल';

  @override
  String get requestVoice => 'ऑडिओ कॉलची विनंती';

  @override
  String get requestVideo => 'व्हिडिओ कॉलची विनंती';

  @override
  String get voiceRateRupees => 'ऑडिओ कॉल दर (रुपये प्रति मिनिट)';

  @override
  String get videoRateRupees => 'व्हिडिओ कॉल दर (रुपये प्रति मिनिट)';

  @override
  String get joinCall => 'कॉलमध्ये सामील व्हा';

  @override
  String get leaveCall => 'कॉलमधून बाहेर पडा';

  @override
  String get muteMic => 'माइक बंद करा';

  @override
  String get unmuteMic => 'माइक सुरू करा';

  @override
  String get cameraOff => 'कॅमेरा बंद करा';

  @override
  String get cameraOn => 'कॅमेरा सुरू करा';

  @override
  String get callConnecting => 'कॉल जोडत आहोत...';

  @override
  String get callJoined => 'तुम्ही कॉलमध्ये आहात.';

  @override
  String get callBillingNote => 'दोघे कॉलमध्ये असतील तेव्हाच पैसे कापले जातात.';

  @override
  String get callFailed =>
      'कॉल जोडता आला नाही. माइक आणि कॅमेऱ्याची परवानगी व इंटरनेट तपासा.';

  @override
  String get recordingTitle => 'कॉल रेकॉर्डिंग';

  @override
  String get recordingNotice =>
      'हा कॉल रेकॉर्ड होऊ शकतो. तुम्हाला मान्य आहे का?';

  @override
  String get recordingAgree => 'मान्य आहे';

  @override
  String get bookAppointment => 'भेटीची वेळ ठरवा';

  @override
  String get myAppointments => 'माझ्या भेटी';

  @override
  String get calendarTitle => 'माझे वेळापत्रक';

  @override
  String get noAppointments => 'अजून एकही भेट ठरलेली नाही.';

  @override
  String get chooseSlot => 'वेळ निवडा';

  @override
  String get noSlots => 'सध्या मोकळी वेळ नाही.';

  @override
  String payHold(String amount) {
    return 'आत्ता $amount राखून ठेवा';
  }

  @override
  String payPrepay(String amount) {
    return 'पूर्ण वेळेचे $amount आगाऊ भरा';
  }

  @override
  String termsCancel(String hours, String percent) {
    return 'भेटीच्या $hours तास आधीपर्यंत रद्द करणे मोफत. त्यानंतर राखलेल्या रकमेचा $percent% कापला जातो.';
  }

  @override
  String termsNoShow(String minutes, String percent) {
    return 'वेळेनंतर $minutes मिनिटांत तुम्ही आला नाहीत तर राखलेल्या रकमेचा $percent% कापला जातो.';
  }

  @override
  String get confirmBooking => 'वेळ पक्की करा';

  @override
  String get reschedule => 'वेळ बदला';

  @override
  String get cancelAppointment => 'भेट रद्द करा';

  @override
  String cancelAppointmentAsk(String amount) {
    return 'ही भेट रद्द करायची? कापली जाणारी रक्कम: $amount';
  }

  @override
  String get iAmHere => 'मी आलो/आले आहे';

  @override
  String get startSession => 'सत्र सुरू करा';

  @override
  String get openSession => 'सत्र उघडा';

  @override
  String reservedAmount(String amount) {
    return 'राखलेली रक्कम: $amount';
  }

  @override
  String chargedFee(String amount) {
    return 'कापलेले शुल्क: $amount';
  }

  @override
  String get apptStatus_booked => 'ठरलेली';

  @override
  String get apptStatus_started => 'सुरू';

  @override
  String get apptStatus_completed => 'पूर्ण';

  @override
  String get apptStatus_cancelled => 'रद्द';

  @override
  String get apptStatus_no_show_user => 'ग्राहक आले नाहीत';

  @override
  String get apptStatus_no_show_astrologer => 'ज्योतिषी आले नाहीत';

  @override
  String get apptStatus_missed => 'भेट झाली नाही';

  @override
  String prepaidEndsAt(String time) {
    return 'आगाऊ भरलेले सत्र $time वाजता संपेल.';
  }

  @override
  String get extendSession => '१० मिनिटे वाढवा';

  @override
  String extendAsk(String amount) {
    return 'आणखी १० मिनिटांसाठी वॉलेटमधून $amount पर्यंत कापले जातील. वाढवायचे?';
  }

  @override
  String get extendNotAllowed => 'हे सत्र आता वाढवता येत नाही.';

  @override
  String extendWaiting(String minutes) {
    return 'ज्योतिषांच्या होकाराची वाट पाहत आहोत ($minutes मिनिटे).';
  }

  @override
  String extendRequest(String minutes) {
    return 'ग्राहकाला आणखी $minutes मिनिटे हवी आहेत.';
  }

  @override
  String get extendClash => 'पुढील भेट ठरलेली असल्याने सत्र वाढवता येत नाही.';

  @override
  String get toBeFilled => 'भरायचे आहे';

  @override
  String get ticketAnswered => 'तुमच्या तिकिटाला उत्तर आले आहे.';

  @override
  String get helpTitle => 'मदत आणि सहाय्य';

  @override
  String get faqTitle => 'नेहमीचे प्रश्न';

  @override
  String get legalTitle => 'अटी आणि धोरणे';

  @override
  String get legal_terms => 'वापराच्या अटी';

  @override
  String get legal_privacy => 'गोपनीयता धोरण';

  @override
  String get legal_refunds => 'परतावा आणि रद्दीकरण';

  @override
  String get legal_astrologerTerms => 'ज्योतिषांची आचारसंहिता';

  @override
  String get legal_disclaimer => 'अस्वीकरण';

  @override
  String get legal_grievance => 'तक्रार निवारण अधिकारी';

  @override
  String get legal_contact => 'संपर्क';

  @override
  String get myTickets => 'माझी तिकिटे';

  @override
  String get newTicket => 'नवीन तिकीट';

  @override
  String get noTickets => 'अजून तिकीट नाही.';

  @override
  String get ticketCategory => 'प्रकार';

  @override
  String get ticketSubject => 'विषय';

  @override
  String get ticketMessage => 'तुमचा संदेश';

  @override
  String get ticketSend => 'पाठवा';

  @override
  String get ticketFromYou => 'तुम्ही';

  @override
  String get ticketFromUs => 'सहाय्य टीम';

  @override
  String get ticketTooShort => 'विषय आणि संदेश किमान ३ अक्षरांचे लिहा.';

  @override
  String get ticketCat_account => 'खाते';

  @override
  String get ticketCat_payment => 'पेमेंट';

  @override
  String get ticketCat_consultation => 'सल्लामसलत';

  @override
  String get ticketCat_report => 'अहवाल';

  @override
  String get ticketCat_privacy => 'गोपनीयता';

  @override
  String get ticketCat_grievance => 'तक्रार';

  @override
  String get ticketCat_other => 'इतर';

  @override
  String get ticketStatus_open => 'खुले';

  @override
  String get ticketStatus_answered => 'उत्तर आले';

  @override
  String get ticketStatus_closed => 'बंद';

  @override
  String get askTitle => 'माझ्या कुंडलीबद्दल विचारा';

  @override
  String get askAutomated =>
      'हे स्वयंचलित मार्गदर्शन आहे; हा ज्योतिषाचा सल्ला नाही.';

  @override
  String get askHint => 'तुमचा प्रश्न एक-दोन वाक्यांत लिहा';

  @override
  String get askSend => 'उत्तर पाहा';

  @override
  String askRemaining(String count) {
    return 'आज शिल्लक प्रश्न: $count';
  }

  @override
  String get askLimit => 'आजचे प्रश्न संपले. उद्या पुन्हा विचारा.';

  @override
  String get askChoose => 'तुमचा प्रश्न कोणत्या विषयाचा आहे?';

  @override
  String get askAiConsent => 'उत्तराची मांडणी करण्यासाठी AI वापरा';

  @override
  String get askAiConsentHelp =>
      'कुंडलीचे निष्कर्ष आणि तुम्ही लिहिलेले शब्द AI सेवेकडे (Anthropic) पाठवले जाऊ शकतात. जन्म किंवा संपर्क तपशील दिसल्यास तुमचे शब्द पाठवत नाही, पण ही ओळख पूर्ण अचूक नसते; म्हणून प्रश्नात वैयक्तिक तपशील लिहू नका.';

  @override
  String get askByAi => 'AI ने मांडणी केलेले';

  @override
  String get askByRules => 'कुंडलीच्या नियमांवरून';

  @override
  String get askAstrologer => 'ज्योतिषाशी बोला';

  @override
  String get askClear => 'जुने प्रश्न काढून टाका';

  @override
  String get con_ai_assistant => 'AI कडून उत्तराची मांडणी';

  @override
  String get con_ai_assistant_help =>
      'कुंडलीचे निष्कर्ष आणि तुम्ही लिहिलेले शब्द AI सेवेकडे पाठवणे.';

  @override
  String get con_whatsapp => 'WhatsApp वर सूचना';

  @override
  String get con_whatsapp_help => 'तुमच्या फोन नंबरवर WhatsApp सूचना पाठवणे.';

  @override
  String get shareCard => 'चित्र म्हणून शेअर करा';

  @override
  String get shareChartTitle => 'लग्न कुंडली';

  @override
  String get shareWhat => 'चित्रावर काय दाखवायचे?';

  @override
  String get shareName => 'नावासह';

  @override
  String get shareBirth => 'नाव आणि जन्मतपशीलासह';

  @override
  String get referTitle => 'मित्राला बोलवा';

  @override
  String get referHelp =>
      'हा कोड मित्राला पाठवा. नवीन खाते उघडल्यावर सात दिवसांत त्यांनी तो इथे लिहावा. सध्या कोणतेही बक्षीस दिले जात नाही.';

  @override
  String referJoined(String count) {
    return 'तुमच्या कोडने आलेले: $count';
  }

  @override
  String get referEnter => 'मित्राचा कोड';

  @override
  String get referApply => 'कोड वापरा';

  @override
  String get referDone => 'कोड नोंदवला.';

  @override
  String get codeNotAllowed => 'या खात्यावर हा कोड वापरता येत नाही.';

  @override
  String get web_home => 'मुख्यपृष्ठ';

  @override
  String get web_tagline => 'मराठी, हिंदी आणि इंग्रजीत मोफत कुंडली आणि पंचांग';

  @override
  String get web_kundli => 'कुंडली';

  @override
  String get web_kundliIntro =>
      'जन्मतारीख, वेळ आणि ठिकाणावरून लग्न, ग्रहस्थिती, नवमांश आणि दशा यांची गणना होते. मजकूर आत्मचिंतन आणि कृतीसाठी मार्गदर्शन म्हणून दिला जातो.';

  @override
  String get web_matching => 'गुणमिलन';

  @override
  String get web_matchingIntro =>
      'अष्टकूट पद्धतीत वर्ण, वश्य, तारा, योनी, ग्रहमैत्री, गण, भकूट आणि नाडी या आठ कूटांचे मिळून ३६ गुण तपासले जातात; सोबत मंगळ दोषही पाहिला जातो. गुण हा निर्णयाचा फक्त एक भाग आहे.';

  @override
  String get web_panchang => 'आजचे पंचांग';

  @override
  String get web_panchangFor =>
      'पुणे येथील पंचांग, भारतीय प्रमाण वेळ. इतर ठिकाणांसाठी ॲप वापरा.';

  @override
  String get web_horoscope => 'राशीभविष्य';

  @override
  String get web_horoscopeIntro => 'चंद्र राशीनुसार आजचे भविष्य';

  @override
  String get web_astrologers => 'ज्योतिषी';

  @override
  String web_years(String count) {
    return 'अनुभव: $count वर्षे';
  }

  @override
  String get web_learn => 'शिका';

  @override
  String get web_openApp => 'ॲप उघडा';

  @override
  String get web_noTracking =>
      'या पानांवर कोणताही मागोवा किंवा कुकी वापरली जात नाही.';

  @override
  String get badReferral => 'हा कोड बरोबर नाही.';

  @override
  String get shareChartOnly => 'फक्त कुंडली';

  @override
  String get signInNeeded => 'यासाठी आधी साइन इन करा.';

  @override
  String get careMessage =>
      'तुम्ही खूप कठीण काळातून जात आहात असे वाटते. तुम्ही एकटे नाही आहात. अशा वेळी कुंडली पाहण्यापेक्षा कोणाशी तरी बोलणे महत्त्वाचे आहे. तुम्ही तातडीच्या धोक्यात असाल तर आत्ताच तुमच्या भागातील आपत्कालीन सेवेशी संपर्क करा, किंवा विश्वासातील एखाद्या व्यक्तीला सांगा आणि त्यांच्यासोबत राहा.';

  @override
  String careHelpline(String helpline) {
    return 'मदत क्रमांक: $helpline';
  }

  @override
  String get helplineNeeded => 'आधी मदत क्रमांक (ASSISTANT_HELPLINE) भरा.';

  @override
  String get publicListing => 'माझे नाव सार्वजनिक वेबसाइटवर दाखवा';

  @override
  String get publicListingHelp =>
      'नाव, विषय आणि अनुभव लॉग इन न केलेल्या लोकांनाही दिसतील.';

  @override
  String get storeTitle => 'दुकान';

  @override
  String get pujaTitle => 'मंदिरातील पूजा';

  @override
  String get liveTitle => 'थेट सत्रे';

  @override
  String get storeOrders => 'माझ्या खरेदी आणि मंदिर पूजा ऑर्डर';

  @override
  String get storeEmpty => 'सध्या येथे काहीही उपलब्ध नाही.';

  @override
  String get storeSoldOut => 'साठा संपला आहे';

  @override
  String get storeQty => 'नग';

  @override
  String get storePlaces => 'जागा';

  @override
  String get storeLess => 'कमी करा';

  @override
  String get storeMore => 'वाढवा';

  @override
  String get storeSlot => 'वेळ निवडा';

  @override
  String get storeNoSlot => 'सध्या कोणतीही वेळ उपलब्ध नाही.';

  @override
  String get storeAddress => 'पाठवण्याचा पत्ता';

  @override
  String get storeDevotee => 'पूजेसाठी तपशील';

  @override
  String get storeName => 'पूर्ण नाव';

  @override
  String get storePhone => 'मोबाइल क्रमांक (१० अंक)';

  @override
  String get storeLine1 => 'घर आणि रस्ता';

  @override
  String get storeLine2 => 'परिसर (ऐच्छिक)';

  @override
  String get storeCity => 'शहर किंवा गाव';

  @override
  String get storeState => 'राज्य';

  @override
  String get storePincode => 'पिन कोड';

  @override
  String get storeNote => 'सूचना (ऐच्छिक)';

  @override
  String get storeFill => 'कृपया आवश्यक तपशील भरा.';

  @override
  String get storeTracking => 'ट्रॅकिंग क्रमांक';

  @override
  String get storeCancel => 'ऑर्डर रद्द करा';

  @override
  String get storeCancelAsk => 'हे रद्द करायचे? भरलेली रक्कम परत केली जाईल.';

  @override
  String get storeReturn => 'वस्तू परत करा';

  @override
  String get storeReturnReason => 'परत करण्याचे कारण';

  @override
  String get st_awaiting_payment => 'पेमेंटची वाट पाहत आहे';

  @override
  String get st_paid => 'नोंद झाली';

  @override
  String get st_shipped => 'पाठवले';

  @override
  String get st_delivered => 'पोहोचले';

  @override
  String get st_done => 'पूर्ण';

  @override
  String get st_cancelled => 'रद्द';

  @override
  String get st_return_requested => 'परत करण्याची विनंती';

  @override
  String get st_refunded => 'रक्कम परत केली';

  @override
  String get storeGoods => 'दुकानातील वस्तू';

  @override
  String get pujaBooking => 'पूजा बुकिंग';

  @override
  String get liveSession => 'थेट सत्र';

  @override
  String get refundTermsGoods =>
      'पाठवण्याआधी रद्द केल्यास पूर्ण परतावा; पोहोचल्यावर ठरलेल्या मुदतीत परत करता येते.';

  @override
  String get refundTermsPuja =>
      'पूजेच्या ठरलेल्या मुदतीआधी रद्द केल्यास पूर्ण परतावा.';

  @override
  String get refundTermsLive =>
      'सत्र सुरू होण्याआधी रद्द केल्यास, सत्र रद्द झाल्यास किंवा वेळेवर सुरू न झाल्यास पूर्ण परतावा.';

  @override
  String get liveFree => 'मोफत';

  @override
  String get liveRegister => 'जागा राखा';

  @override
  String get liveJoin => 'सत्रात सामील व्हा';

  @override
  String get liveStart => 'सत्र सुरू करा';

  @override
  String get liveEnd => 'सत्र संपवा';

  @override
  String get liveHosting => 'तुम्ही घेणार असलेली सत्रे';

  @override
  String get liveNoRecording => 'हे सत्र रेकॉर्ड केले जात नाही.';

  @override
  String get liveFull => 'जागा भरल्या आहेत';

  @override
  String get liveBooked => 'तुमची जागा राखली आहे. ऑर्डरमधून सामील व्हा.';

  @override
  String get outOfStock => 'इतका साठा उपलब्ध नाही.';

  @override
  String get slotFull => 'या वेळी जागा शिल्लक नाही.';

  @override
  String get priceChanged => 'किंमत बदलली आहे. कृपया पुन्हा पाहा.';

  @override
  String get badOrder => 'ऑर्डर पूर्ण नाही.';

  @override
  String get addressNeeded => 'पूर्ण पत्ता भरा.';

  @override
  String get orderState => 'या टप्प्यावर हे करता येत नाही.';

  @override
  String get cancelTooLate => 'रद्द करण्याची मुदत संपली आहे.';

  @override
  String get returnTooLate => 'परत करण्याची मुदत संपली आहे.';

  @override
  String get alreadyBooked => 'तुमची जागा आधीच राखलेली आहे.';

  @override
  String get ticketNeeded => 'आधी या सत्रासाठी जागा राखा.';

  @override
  String get sessionNotLive => 'सत्र अजून सुरू नाही किंवा संपले आहे.';

  @override
  String get orderPending => 'एक ऑर्डर अजून पूर्ण व्हायची आहे.';

  @override
  String get claimNotAllowed =>
      'मजकुरात उपचार, चमत्कार, हमी किंवा भीती दाखवणारे दावे चालत नाहीत.';

  @override
  String get badHost => 'मंजूर ज्योतिषी निवडा.';

  @override
  String get pastTime => 'भविष्यातील वेळ निवडा.';

  @override
  String get cancelOrderInStore => 'ही खरेदी अ‍ॅप स्टोअरमधूनच रद्द करा.';

  @override
  String get tooManyOrders =>
      'तुमच्या पेमेंट न झालेल्या ऑर्डर जास्त आहेत. आधी त्या पूर्ण करा किंवा रद्द करा.';

  @override
  String get storeShippingFee => 'वाहतूक शुल्क';

  @override
  String get couponNotHere =>
      'इथे अ‍ॅप स्टोअरमार्फत पैसे भरले जातात; कूपन वापरता येत नाही.';

  @override
  String get serverTitle => 'सर्व्हर पत्ता';

  @override
  String get serverHint =>
      'https:// ने सुरू होणारा पत्ता लिहा. पत्ता बदलल्यास पुन्हा साइन इन करावे लागेल.';

  @override
  String get serverSave => 'तपासा आणि जतन करा';

  @override
  String get serverNotSet => 'सर्व्हर पत्ता दिलेला नाही.';

  @override
  String get serverUnreachable =>
      'सर्व्हरशी संपर्क होत नाही. इंटरनेट आणि पत्ता तपासा.';

  @override
  String get serverBadAddress => 'हा https पत्ता नाही.';

  @override
  String get bankTitle => 'बँक खाते (थेट हस्तांतरण)';

  @override
  String get bankHelp =>
      'तुमचे मानधन थेट बँक किंवा UPI ने पाठवले जाते. खाते क्रमांक व IFSC, किंवा UPI आयडी द्या (दोन्ही नाही). नाव बँकेत आहे तसे इंग्रजी अक्षरांत लिहा. आधार देऊ नका.';

  @override
  String get bankChangeNote =>
      'तपशील बदलल्यास तपासणी होईपर्यंत नवीन सल्लामसलत आणि देयके थांबतात.';

  @override
  String get bankSavedAlready =>
      'बँक तपशील नोंदवले आहेत. बदलण्यासाठी पुन्हा सर्व भरा.';

  @override
  String get accountHolder => 'खातेदाराचे नाव';

  @override
  String get accountNumber => 'खाते क्रमांक';

  @override
  String get ifscCode => 'IFSC कोड';

  @override
  String get upiId => 'UPI आयडी';

  @override
  String get panNumber => 'PAN (ऐच्छिक)';

  @override
  String get panKept => 'PAN नोंदवलेला आहे. रिकामे ठेवल्यास तोच राहील.';

  @override
  String utrLabel(String utr) {
    return 'UTR: $utr';
  }

  @override
  String get payoutStatus_processing => 'पाठवणे सुरू';

  @override
  String get payoutStatus_failed => 'अयशस्वी';

  @override
  String get payoutStatus_held => 'राखून ठेवले';

  @override
  String get bankPayoutsOff => 'बँक हस्तांतरणाने देयके सध्या बंद आहेत.';

  @override
  String get bankDetailsSet =>
      'तुमचे मानधन बँक हस्तांतरणाने दिले जाते; गेटवे खाते लागू नाही.';

  @override
  String get vastuRptTitle => 'वास्तु अहवाल';

  @override
  String get vastuRptProperty => 'मालमत्तेची माहिती';

  @override
  String get vastuRptName => 'नाव';

  @override
  String get vastuRptType => 'प्रकार';

  @override
  String get vastuRptAddress => 'पत्ता';

  @override
  String get vastuRptPlace => 'गाव / शहर';

  @override
  String get vastuRptYear => 'बांधकामाचे वर्ष';

  @override
  String get vastuRptFloor => 'मजला';

  @override
  String get vastuRptFacing => 'मुख्य दाराची दिशा';

  @override
  String get vastuRptSummary => 'सारांश';

  @override
  String get vastuRptStrengths => 'जमेच्या बाजू';

  @override
  String get vastuRptLookAt => 'लक्ष देण्याच्या गोष्टी';

  @override
  String get vastuRptPlan => 'नकाशा आणि वास्तुपुरुष मंडल';

  @override
  String get vastuRptNoPlan =>
      'नकाशा काढलेला नाही. नकाशा आणि उत्तर दिशा भरल्यास हा भाग तयार होईल.';

  @override
  String get vastuRptCompass => 'दिशा मोजणी';

  @override
  String get vastuRptMagnetic => 'चुंबकीय दिशा';

  @override
  String get vastuRptDeclination => 'चुंबकीय विचलन';

  @override
  String get vastuRptTrue => 'खरी दिशा';

  @override
  String get vastuRptNoCompass => 'दिशा मोजणी नोंदलेली नाही.';

  @override
  String get vastuRptChecks => 'विभागानुसार तपासणी';

  @override
  String vastuRptNotChecked(String count) {
    return 'माहिती नसल्यामुळे न तपासलेले नियम: $count.';
  }

  @override
  String get vastuRptAyadi => 'आयादी गणित';

  @override
  String vastuRptAyadiNote(String length, String breadth) {
    return 'नकाशाच्या बाह्य आयतावरून: लांबी $length, रुंदी $breadth.';
  }

  @override
  String get vastuRptNoStar =>
      'जन्मनक्षत्राची तुलना करण्यासाठी मालकाची कुंडली जोडा.';

  @override
  String get vastuRptMuhurta => 'मुहूर्त';

  @override
  String get vastuRptNoMuhurta =>
      'या अहवालासाठी मुहूर्त काढलेला नाही. अ‍ॅपमधील मुहूर्त विभागात तारखा निवडून पाहा.';

  @override
  String get vastuRptLadder => 'सुचवलेला क्रम';

  @override
  String get vastuRptLadder1 =>
      'आधी खर्च नसलेले बदल: कोणती खोली कशासाठी, फर्निचरची मांडणी, जागा स्वच्छ आणि मोकळी ठेवणे.';

  @override
  String get vastuRptLadder2 =>
      'नंतर कमी खर्चाचे आणि बांधकामाला हात न लावणारे बदल.';

  @override
  String get vastuRptLadder3 =>
      'बांधकामातील बदलासाठी पात्र वास्तुविशारद किंवा अभियंत्याचा सल्ला घ्या आणि स्थानिक बांधकाम नियम पाळा.';

  @override
  String get vastuRptAppendix => 'ग्रंथ संदर्भ';

  @override
  String get vastuRptChapter => 'अध्याय';

  @override
  String get vastuRptVerse => 'श्लोक';

  @override
  String get vastuRptVerified => 'मूळ ग्रंथात पडताळले';

  @override
  String get vastuRptTraditional => 'पारंपरिक मार्गदर्शक तत्त्व';

  @override
  String get vastuRptUnit_ft => 'फूट';

  @override
  String get vastuRptUnit_m => 'मीटर';

  @override
  String vastuRptAyadiHasta(String length, String breadth, String cm) {
    return 'मोजणी पूर्ण हस्तांत: $length × $breadth हस्त (१ हस्त = $cm सेंमी).';
  }

  @override
  String vastuRptAyaMore(String aya, String vyaya) {
    return 'आय ($aya) व्ययापेक्षा ($vyaya) जास्त आहे.';
  }

  @override
  String vastuRptAyaNotMore(String aya, String vyaya) {
    return 'आय ($aya) व्ययापेक्षा ($vyaya) जास्त नाही.';
  }

  @override
  String get vastuRptAyaVyaya => 'आय आणि व्यय';

  @override
  String vastuRptBirthStar(String birth, String house) {
    return 'जन्मनक्षत्र: $birth; घराचे नक्षत्र: $house.';
  }

  @override
  String get vastuRptBirthRelation => 'जन्मनक्षत्राशी तुलना';

  @override
  String get vastuRptFormulaNote =>
      'ही सूत्रे पारंपरिक संकेत आहेत; मूळ ग्रंथात पडताळलेली नाहीत.';

  @override
  String vastuRptAyadiCounts(
    String favourable,
    String neutral,
    String attention,
  ) {
    return 'वरील मोजणीत आयादि तपासण्या धरल्या आहेत: अनुकूल $favourable, सामान्य $neutral, लक्ष द्या $attention.';
  }

  @override
  String vastuRptAyadiLook(String what) {
    return 'आयादि गणितात लक्ष देण्यासारखे: $what.';
  }

  @override
  String vastuRptCornerCut(String corner) {
    return '$corner कोपरा कमी';
  }

  @override
  String vastuRptCornerExtended(String corner) {
    return '$corner कोपरा वाढलेला';
  }

  @override
  String get vastuRptCentre => 'मंडलाचा मध्य भाग';

  @override
  String get vastuRptMarma => 'मर्म स्थाने';

  @override
  String get vastuRptCategory => 'विभाग';

  @override
  String vastuRptPage(String page) {
    return 'पान $page';
  }

  @override
  String get vastuRptMiddle => 'मध्यभाग';

  @override
  String vastuRptNoRuleRooms(String what) {
    return 'या खोल्यांबद्दल ग्रंथांतील कोणताही नियम या अ‍ॅपमध्ये नाही: $what.';
  }

  @override
  String vastuRptSilentRooms(String what) {
    return 'या खोल्या आता जिथे आहेत त्या जागेबद्दल कोणताही नियम नाही: $what.';
  }

  @override
  String vastuRptSilentTrees(String what) {
    return 'ही झाडे आता जिथे आहेत त्या बाजूबद्दल कोणताही नियम नाही: $what.';
  }

  @override
  String get vastuRptSubject => 'विषय';

  @override
  String get vastuRptClosing =>
      'घर स्वच्छ, मोकळे आणि आनंदी ठेवण्यासाठी तुमची स्वतःची काळजी आणि प्रयत्न सर्वात महत्त्वाचे आहेत.';

  @override
  String get vastuRptText_brihat_samhita => 'बृहत्संहिता';

  @override
  String get vastuRptText_mayamata => 'मयमत';

  @override
  String get vastuRptText_manasara => 'मानसार';

  @override
  String get vastuRptText_samarangana_sutradhara => 'समरांगण सूत्रधार';

  @override
  String get vastuRptText_muhurta_tradition => 'प्रचलित मुहूर्त परंपरा';

  @override
  String get vastuRptText_modern_convention => 'आधुनिक प्रघात';

  @override
  String get vastuRptBand_favourable => 'अनुकूल';

  @override
  String get vastuRptBand_neutral => 'सामान्य';

  @override
  String get vastuRptBand_needs_attention => 'लक्ष द्या';

  @override
  String get vastuRptBand_not_checked => 'तपासले नाही';

  @override
  String get vastuRptType_house => 'घर';

  @override
  String get vastuRptType_flat => 'सदनिका (फ्लॅट)';

  @override
  String get vastuRptType_plot => 'भूखंड';

  @override
  String get vastuRptType_shop => 'दुकान';

  @override
  String get vastuRptType_office => 'कार्यालय';

  @override
  String get vastuRptType_factory => 'कारखाना / गोदाम';

  @override
  String get vastuRptDir_N => 'उत्तर';

  @override
  String get vastuRptDir_NE => 'ईशान्य';

  @override
  String get vastuRptDir_E => 'पूर्व';

  @override
  String get vastuRptDir_SE => 'आग्नेय';

  @override
  String get vastuRptDir_S => 'दक्षिण';

  @override
  String get vastuRptDir_SW => 'नैऋत्य';

  @override
  String get vastuRptDir_W => 'पश्चिम';

  @override
  String get vastuRptDir_NW => 'वायव्य';

  @override
  String get vastuRptCat_site => 'जागा';

  @override
  String get vastuRptCat_slope => 'उतार';

  @override
  String get vastuRptCat_soil_test => 'माती परीक्षा (परंपरागत)';

  @override
  String get vastuRptCat_shape => 'आकार';

  @override
  String get vastuRptCat_mandala => 'मंडल';

  @override
  String get vastuRptCat_entrance => 'मुख्य प्रवेश';

  @override
  String get vastuRptCat_room_placement => 'खोल्यांची मांडणी';

  @override
  String get vastuRptCat_water => 'पाणी';

  @override
  String get vastuRptCat_trees => 'झाडे';

  @override
  String get vastuRptCat_ayadi => 'आयादी';

  @override
  String get vastuRptCat_muhurta => 'मुहूर्त';

  @override
  String get vastuRptCat_construction_order => 'बांधकामाचा क्रम';

  @override
  String get vastuPlanNeeded => 'आधी नकाशाची बाह्य रेषा आणि उत्तर दिशा भरा.';

  @override
  String get vastuOrderWaiting =>
      'पेमेंट निश्चित होण्याची प्रतीक्षा आहे. तुम्ही पैसे भरले नसतील तर काही वेळाने पुन्हा खरेदी करता येईल.';

  @override
  String get vastuVersionConflict =>
      'हा नकाशा दुसरीकडून बदलला आहे. पुन्हा उघडून बदल करा.';

  @override
  String get vastuPlaceNeeded => 'आधी या मालमत्तेचे ठिकाण निवडा.';

  @override
  String get vastuLimit =>
      'जास्तीत जास्त मालमत्ता जोडून झाल्या आहेत. नवीन जोडण्यासाठी एखादी काढा.';

  @override
  String get vastuImageLimit =>
      'साठवलेल्या नकाशा-फाइलींची मर्यादा पूर्ण झाली आहे. नवीन जोडण्यासाठी एखादी काढा.';

  @override
  String get vastuReadings => 'दिशेची नोंद जुळत नाही. पुन्हा मोजा.';

  @override
  String get vastuDimensions => 'ही मापे वापरता येत नाहीत. बदलून पहा.';

  @override
  String get vastuSessionClosed =>
      'सुरू असलेल्या सल्लासत्रातच मालमत्ता दाखवता येते.';

  @override
  String get vastuExpertNeeded => 'वास्तू तज्ज्ञ निवडा.';

  @override
  String get vastuAlreadyShared => 'या सत्रात दुसरी मालमत्ता आधीच दाखवली आहे.';

  @override
  String get vastu => 'वास्तु';

  @override
  String get vastuIntro =>
      'घर, फ्लॅट किंवा दुकानाचा नकाशा काढा आणि परंपरेनुसार काय जुळते ते पाहा.';

  @override
  String get vastuDisclaimer =>
      'पारंपरिक मार्गदर्शन; अभियांत्रिकी, वैद्यकीय, कायदेशीर किंवा आर्थिक सल्ला नाही आणि कोणत्याही निकालाचे आश्वासन नाही.';

  @override
  String get vastuAddProperty => 'नवीन वास्तू जोडा';

  @override
  String get vastuEditProperty => 'वास्तूची माहिती बदला';

  @override
  String get vastuDeleteProperty => 'ही वास्तू हटवा';

  @override
  String get vastuNoProperties =>
      'अजून एकही वास्तू नाही. पहिली जोडून सुरुवात करा.';

  @override
  String get vastuSiteGuide => 'जागा निवड आणि माती चाचणी';

  @override
  String get vastuType => 'प्रकार';

  @override
  String get vastuType_house => 'घर';

  @override
  String get vastuType_flat => 'फ्लॅट';

  @override
  String get vastuType_plot => 'प्लॉट';

  @override
  String get vastuType_shop => 'दुकान';

  @override
  String get vastuType_office => 'कार्यालय';

  @override
  String get vastuType_factory => 'कारखाना किंवा गोदाम';

  @override
  String get vastuName => 'नाव (उदा. आमचे घर)';

  @override
  String get vastuPlace => 'शहर किंवा ठिकाण';

  @override
  String get vastuOwner => 'मालकाची प्रोफाइल';

  @override
  String get vastuSpouse => 'जोडीदाराची प्रोफाइल (ऐच्छिक)';

  @override
  String get vastuNobody => 'निवडलेली नाही';

  @override
  String get vastuYear => 'बांधकामाचे किंवा नियोजित वर्ष';

  @override
  String get vastuFloorOfHome => 'मजला क्रमांक (ऐच्छिक)';

  @override
  String get vastuFacing => 'मुख्य दाराची दिशा';

  @override
  String get vastuNotKnown => 'माहीत नाही';

  @override
  String get vastuHistory => 'बदलांचा इतिहास';

  @override
  String get vastuField_type => 'प्रकार';

  @override
  String get vastuField_name => 'नाव';

  @override
  String get vastuField_place => 'ठिकाण';

  @override
  String get vastuField_lat => 'अक्षांश';

  @override
  String get vastuField_lon => 'रेखांश';

  @override
  String get vastuField_owner_profile_id => 'मालकाची प्रोफाइल';

  @override
  String get vastuField_spouse_profile_id => 'जोडीदाराची प्रोफाइल';

  @override
  String get vastuField_year => 'वर्ष';

  @override
  String get vastuField_floor => 'मजला';

  @override
  String get vastuField_facing => 'दाराची दिशा';

  @override
  String get vastuZone_N => 'उत्तर';

  @override
  String get vastuZone_NE => 'ईशान्य';

  @override
  String get vastuZone_E => 'पूर्व';

  @override
  String get vastuZone_SE => 'आग्नेय';

  @override
  String get vastuZone_S => 'दक्षिण';

  @override
  String get vastuZone_SW => 'नैऋत्य';

  @override
  String get vastuZone_W => 'पश्चिम';

  @override
  String get vastuZone_NW => 'वायव्य';

  @override
  String get vastuZone_center => 'मध्यभाग';

  @override
  String get vastuFloor => 'मजला निवडा';

  @override
  String get vastuGroundFloor => 'तळमजला';

  @override
  String vastuFloorN(String n) {
    return 'मजला $n';
  }

  @override
  String get vastuTabPlan => 'नकाशा';

  @override
  String get vastuTabCompass => 'दिशा';

  @override
  String get vastuTabMandala => 'मंडल';

  @override
  String get vastuTabChecks => 'तपासणी';

  @override
  String get vastuTabAyadi => 'आयादी';

  @override
  String get vastuToolSelect => 'निवडा / हलवा';

  @override
  String get vastuToolOutline => 'बाह्य रेषा';

  @override
  String get vastuToolRoom => 'खोली';

  @override
  String get vastuDoor => 'मुख्य दार';

  @override
  String get vastuToolWater => 'पाणी';

  @override
  String get vastuToolTree => 'झाड';

  @override
  String get vastuToolNorth => 'उत्तर दिशा';

  @override
  String get vastuNorthShort => 'उ';

  @override
  String get vastuRectangle => 'आयताकार रेषा';

  @override
  String get vastuFinishOutline => 'रेषा पूर्ण करा';

  @override
  String get vastuWidth => 'रुंदी (डावी-उजवी)';

  @override
  String get vastuDepth => 'लांबी (वर-खाली)';

  @override
  String get vastuUndo => 'मागे घ्या';

  @override
  String get vastuRedo => 'पुन्हा करा';

  @override
  String get vastuZoomIn => 'मोठे करा';

  @override
  String get vastuZoomOut => 'लहान करा';

  @override
  String get vastuFit => 'पूर्ण नकाशा दाखवा';

  @override
  String get vastuSnap => 'जाळीला जुळवा';

  @override
  String get vastuDetails => 'जागेचा तपशील';

  @override
  String get vastuRoomList => 'खोल्यांची यादी';

  @override
  String get vastuUpload => 'नकाशाचे चित्र जोडा';

  @override
  String get vastuRemoveImage => 'चित्र हटवा';

  @override
  String get vastuImageSmaller => 'चित्र लहान करा';

  @override
  String get vastuImageLarger => 'चित्र मोठे करा';

  @override
  String get vastuPdfStored =>
      'PDF जतन झाली; पार्श्वभूमीसाठी PNG किंवा JPG जोडा.';

  @override
  String get vastuBadFile => '५ MB पर्यंतची PNG, JPG किंवा PDF फाइल निवडा.';

  @override
  String get vastuSaving => 'जतन होत आहे';

  @override
  String get vastuUnsaved => 'जतन व्हायचे आहे';

  @override
  String get vastuSaveFailed => 'जतन झाले नाही';

  @override
  String get vastuConflict => 'नकाशा दुसरीकडे बदलला आहे';

  @override
  String get vastuReload => 'नवीन आवृत्ती घ्या';

  @override
  String get vastuHintSelect =>
      'खोलीवर टॅप करा; ओढून हलवा. दोन बोटांनी मोठे-लहान करा.';

  @override
  String get vastuHintOutline =>
      'कोपऱ्यांवर क्रमाने टॅप करा (किमान ३), किंवा आयत निवडा.';

  @override
  String get vastuHintRoom => 'ओढून खोली काढा किंवा टॅप करा.';

  @override
  String get vastuHintPoint => 'योग्य जागी टॅप करा.';

  @override
  String vastuHintNorth(String deg) {
    return 'उत्तर दिशेकडे ओढा ($deg°).';
  }

  @override
  String get vastuNoRooms => 'अजून खोली काढलेली नाही.';

  @override
  String vastuPlanSummary(String corners, String rooms, String north) {
    return 'नकाशा: $corners कोपरे; खोल्या: $rooms; उत्तर $north°';
  }

  @override
  String get vastuRoom_entrance => 'प्रवेश';

  @override
  String get vastuRoom_kitchen => 'स्वयंपाकघर';

  @override
  String get vastuRoom_puja => 'देवघर';

  @override
  String get vastuRoom_master_bedroom => 'मुख्य शयनकक्ष';

  @override
  String get vastuRoom_bedroom => 'शयनकक्ष';

  @override
  String get vastuRoom_toilet => 'शौचालय';

  @override
  String get vastuRoom_bathroom => 'स्नानगृह';

  @override
  String get vastuRoom_living => 'बैठक खोली';

  @override
  String get vastuRoom_dining => 'भोजन खोली';

  @override
  String get vastuRoom_store => 'धान्य कोठार';

  @override
  String get vastuRoom_staircase => 'जिना';

  @override
  String get vastuRoom_overhead_tank => 'वरची पाण्याची टाकी';

  @override
  String get vastuRoom_underground_tank => 'भूमिगत टाकी किंवा बोअरवेल';

  @override
  String get vastuRoom_septic_tank => 'सेप्टिक टाकी';

  @override
  String get vastuRoom_balcony => 'बाल्कनी';

  @override
  String get vastuRoom_open_space => 'मोकळी जागा';

  @override
  String get vastuRoom_parking => 'पार्किंग';

  @override
  String get vastuRoom_study => 'अभ्यासिका किंवा कार्यालय';

  @override
  String get vastuRoom_guest_room => 'पाहुण्यांची खोली';

  @override
  String get vastuRoom_utensil_store => 'भांड्यांची खोली';

  @override
  String get vastuRoom_treasury => 'तिजोरीची खोली';

  @override
  String get vastuTree_peepal => 'पिंपळ';

  @override
  String get vastuTree_banyan => 'वड';

  @override
  String get vastuTree_udumbara => 'औदुंबर';

  @override
  String get vastuTree_plaksha => 'प्लक्ष';

  @override
  String get vastuTree_thorny => 'काटेरी झाड';

  @override
  String get vastuTree_milky => 'चीक असलेले झाड';

  @override
  String get vastuTree_fruit => 'फळझाड';

  @override
  String get vastuUnits => 'मोजमापाचे एकक';

  @override
  String get vastuUnit_ft => 'फूट';

  @override
  String get vastuUnit_m => 'मीटर';

  @override
  String get vastuUnit_hasta => 'हस्त';

  @override
  String get vastuNorthDegrees => 'नकाशाच्या वरच्या बाजूपासून उत्तर (अंश)';

  @override
  String get vastuSlope => 'जमिनीचा उतार';

  @override
  String get vastuLevel => 'सपाट';

  @override
  String get vastuSiteTests => 'जागेच्या चाचण्या';

  @override
  String get vastuTest_pit_refill => 'खड्डा भरण्याची चाचणी';

  @override
  String get vastuTest_pit_water => 'पाण्याची चाचणी';

  @override
  String get vastuTest_flower => 'फुलांची चाचणी';

  @override
  String get vastuTest_soil_colour => 'मातीचा रंग';

  @override
  String get vastuTest_soil_smell => 'मातीचा वास';

  @override
  String get vastuResult_surplus => 'माती उरते';

  @override
  String get vastuResult_equal => 'खड्डा नेमका भरतो';

  @override
  String get vastuResult_deficit => 'माती कमी पडते';

  @override
  String get vastuResult_full => 'पाणी जवळपास तसेच राहते';

  @override
  String get vastuResult_partial => 'पाणी थोडे कमी होते';

  @override
  String get vastuResult_dry => 'खड्डा कोरडा होतो';

  @override
  String get vastuResult_fresh => 'फुले ताजी राहतात';

  @override
  String get vastuResult_faded => 'फुले कोमेजतात';

  @override
  String get vastuResult_white => 'पांढरा';

  @override
  String get vastuResult_red => 'लाल';

  @override
  String get vastuResult_yellow => 'पिवळा';

  @override
  String get vastuResult_black => 'काळा';

  @override
  String get vastuResult_mixed => 'मिश्र';

  @override
  String get vastuResult_pleasant => 'सुखद';

  @override
  String get vastuResult_unpleasant => 'अप्रिय';

  @override
  String get vastuObstructions => 'दारासमोर काय आहे';

  @override
  String get vastuObstruction_tree => 'झाड';

  @override
  String get vastuObstruction_road => 'रस्ता';

  @override
  String get vastuObstruction_corner => 'इमारतीचा कोपरा';

  @override
  String get vastuObstruction_well => 'विहीर';

  @override
  String get vastuObstruction_pillar => 'खांब';

  @override
  String get vastuObstruction_temple => 'मंदिर';

  @override
  String get vastuObstruction_water_drain => 'गटार किंवा पाणी जाण्याची जागा';

  @override
  String get vastuObstruction_mud => 'चिखल';

  @override
  String get vastuObstruction_crossroad => 'चौक';

  @override
  String get vastuDoorFaults => 'दाराबद्दल निरीक्षण';

  @override
  String get vastuDoorFault_self_opening => 'आपोआप उघडते';

  @override
  String get vastuDoorFault_self_closing => 'आपोआप बंद होते';

  @override
  String get vastuDoorFault_too_large => 'प्रमाणापेक्षा मोठे';

  @override
  String get vastuDoorFault_too_low => 'उंची कमी';

  @override
  String get vastuDoorFault_door_over_door => 'दारावर दार';

  @override
  String get vastuDoorFault_narrow => 'अरुंद';

  @override
  String get vastuDoorFault_not_closing => 'नीट बंद होत नाही';

  @override
  String get vastuDoorFault_crooked => 'वाकडे';

  @override
  String get vastuDoorFault_bent_in => 'आत वाकलेले';

  @override
  String get vastuDoorFault_bent_out => 'बाहेर वाकलेले';

  @override
  String get vastuDoorFault_centre => 'भिंतीच्या अगदी मध्यावर';

  @override
  String get vastuObstructionDistance => 'दारासमोरील वस्तूचे अंतर';

  @override
  String get vastuBuildingHeight => 'इमारतीची उंची';

  @override
  String get vastuCompassHow =>
      'नकाशाच्या वरच्या बाजूकडे फोनचे टोक करा आणि फोन सपाट धरा. दोन-तीन ठिकाणी नोंद घ्या.';

  @override
  String get vastuFigure8 =>
      'अचूकतेसाठी फोन हवेत आठच्या आकारात काही वेळा फिरवा.';

  @override
  String get vastuWaiting => 'होकायंत्र सुरू होत आहे';

  @override
  String vastuAccuracy(String deg) {
    return 'अंदाजे अचूकता: ±$deg°';
  }

  @override
  String get vastuMetalWarning =>
      'जवळ धातू किंवा विद्युत उपकरण दिसते; थोडे बाजूला जा.';

  @override
  String get vastuMetalHint =>
      'लोखंड, फ्रिज, मोटर आणि चुंबकांपासून दूर उभे राहा.';

  @override
  String get vastuDegrees => 'होकायंत्राचे अंश (० ते ३६०)';

  @override
  String get vastuDegreesHelp =>
      'नकाशाच्या वरच्या बाजूची दिशा होकायंत्रावर वाचून लिहा. किंवा नकाशा टॅबमध्ये उत्तर बाण फिरवा.';

  @override
  String get vastuBadDegrees => '० ते ३६० मधील अंश लिहा.';

  @override
  String get vastuTakeReading => 'नोंद घ्या';

  @override
  String vastuReadingN(String n, String deg) {
    return 'नोंद $n: $deg';
  }

  @override
  String get vastuMoreReadings => 'आणखी एका ठिकाणी नोंद घेतल्यास अधिक भरवशाचे.';

  @override
  String get vastuCalculate => 'हिशोब करा';

  @override
  String get vastuDirection => 'दिशा';

  @override
  String vastuMagnetic(String deg) {
    return 'चुंबकीय: $deg';
  }

  @override
  String vastuDeclination(String deg) {
    return 'चुंबकीय विचलन: $deg';
  }

  @override
  String vastuTrue(String deg) {
    return 'खरी दिशा (भौगोलिक): $deg';
  }

  @override
  String vastuSpread(String deg) {
    return 'नोंदींमधील फरक: $deg';
  }

  @override
  String vastuZone8(String zone) {
    return '८ दिशांनुसार: $zone';
  }

  @override
  String vastuZone16(String zone) {
    return '१६ दिशांनुसार: $zone';
  }

  @override
  String get vastuUseNorthHelp =>
      'फोन नकाशाच्या वरच्या बाजूकडे धरला असेल तर ही दिशा नकाशावर लावा.';

  @override
  String get vastuUseNorth => 'नकाशावर लावा';

  @override
  String get vastuNorthSet => 'नकाशावर उत्तर दिशा लावली.';

  @override
  String vastuGrid(String n) {
    return '$n पदांचा';
  }

  @override
  String get vastuLayer_grid => 'जाळी';

  @override
  String get vastuLayer_deities => 'देवता';

  @override
  String get vastuLayer_brahma => 'ब्रह्मस्थान';

  @override
  String get vastuLayer_marmas => 'मर्म बिंदू';

  @override
  String get vastuLayer_diagonals => 'कर्णरेषा';

  @override
  String get vastuLayer_rooms => 'खोल्या';

  @override
  String get vastuNeedOutline => 'आधी नकाशा टॅबमध्ये बाह्य रेषा काढा.';

  @override
  String vastuSquare(String row, String col) {
    return 'ओळ $row, स्तंभ $col';
  }

  @override
  String get vastuTapSquare =>
      'पद (चौकोन) चा तपशील पाहण्यासाठी टॅप करा; दोन बोटांनी मोठे करा.';

  @override
  String get vastuInSquares => 'कोणत्या पदांत काय';

  @override
  String vastuEntrancePada(String pada) {
    return 'मुख्य दाराचे पद (चौकोन): $pada';
  }

  @override
  String vastuRoomSquares(String room, String count) {
    return '$room: $count पदे';
  }

  @override
  String get vastuBand_favourable => 'अनुकूल';

  @override
  String get vastuBand_needs_attention => 'लक्ष द्या';

  @override
  String get vastuBand_neutral => 'सामान्य';

  @override
  String get vastuBand_not_checked => 'तपासले नाही';

  @override
  String get vastuStrengths => 'तुमच्या वास्तूची बलस्थाने';

  @override
  String get vastuLookAt => 'या गोष्टींकडे लक्ष द्या';

  @override
  String get vastuSteps => 'उपायांचा क्रम';

  @override
  String get vastuStep_no_cost => 'खर्चाशिवाय';

  @override
  String get vastuStep_low_cost => 'कमी खर्चात';

  @override
  String get vastuStep_professional =>
      'अभियंता किंवा वास्तुविशारदाचा सल्ला घ्या';

  @override
  String get vastuCategory_site => 'जागा';

  @override
  String get vastuCategory_slope => 'उतार';

  @override
  String get vastuCategory_soil_test => 'माती चाचणी';

  @override
  String get vastuCategory_shape => 'आकार';

  @override
  String get vastuCategory_mandala => 'मंडल';

  @override
  String get vastuCategory_entrance => 'प्रवेशद्वार';

  @override
  String get vastuCategory_room_placement => 'खोल्यांची जागा';

  @override
  String get vastuCategory_water => 'पाणी';

  @override
  String get vastuCategory_trees => 'झाडे';

  @override
  String get vastuCategory_ayadi => 'आयादी';

  @override
  String get vastuCategory_muhurta => 'मुहूर्त';

  @override
  String get vastuCategory_construction_order => 'बांधकामाचा क्रम';

  @override
  String get vastuFact_north => 'उत्तर दिशा';

  @override
  String get vastuFact_outline => 'बाह्य रेषा';

  @override
  String get vastuFact_rooms => 'खोल्या';

  @override
  String get vastuFact_entrance => 'मुख्य दार';

  @override
  String get vastuFact_obstructions => 'दारासमोरील गोष्टी';

  @override
  String get vastuFact_door_faults => 'दाराचे निरीक्षण';

  @override
  String get vastuFact_water => 'पाण्याची जागा';

  @override
  String get vastuFact_trees => 'झाडे';

  @override
  String get vastuFact_slope_down => 'जमिनीचा उतार';

  @override
  String get vastuFact_site_tests => 'जागेच्या चाचण्या';

  @override
  String vastuMissing(String facts) {
    return 'यासाठी भरा: $facts';
  }

  @override
  String get vastuSource => 'आधार';

  @override
  String get vastuTraditional => 'पारंपरिक संकेत';

  @override
  String get vastuText_brihat_samhita => 'बृहत्संहिता';

  @override
  String get vastuText_mayamata => 'मयमत';

  @override
  String get vastuText_samarangana_sutradhara => 'समरांगण सूत्रधार';

  @override
  String get vastuText_manasara => 'मानसार';

  @override
  String get vastuText_muhurta_tradition => 'मुहूर्त परंपरा';

  @override
  String get vastuText_open_point => 'अजून निश्चित नसलेला मुद्दा';

  @override
  String vastuChapter(String n) {
    return 'अध्याय $n';
  }

  @override
  String vastuVerse(String n) {
    return 'श्लोक $n';
  }

  @override
  String vastuPageNo(String n) {
    return 'पान $n';
  }

  @override
  String vastuVariant(String text) {
    return 'दुसरे मत: $text';
  }

  @override
  String get vastuAyadiIntro =>
      'लांबी आणि रुंदीवरून पारंपरिक सात आयादी मूल्ये पाहा.';

  @override
  String get vastuLength => 'लांबी (मोठी बाजू)';

  @override
  String get vastuBreadth => 'रुंदी';

  @override
  String get vastuStar => 'मालकाचे जन्मनक्षत्र';

  @override
  String get vastuStarFromKundli => 'कुंडलीतून घ्या';

  @override
  String get vastuFindSizes => 'योग्य मापे शोधा';

  @override
  String get vastuNoSizes =>
      'जवळच्या मोजमापांत सर्व अटी जुळत नाहीत; थोडे वेगळे आकार वापरून पाहा.';

  @override
  String vastuSize(String length, String breadth) {
    return '$length × $breadth';
  }

  @override
  String get vastuSizeNeeded => 'लांबी आणि रुंदी लिहा.';

  @override
  String get vastuResult => 'निकाल';

  @override
  String get vastuNoVerdict => 'ग्रंथांत निर्णय दिलेला नाही';

  @override
  String get vastuAyaMore => 'आय व्ययापेक्षा जास्त';

  @override
  String get vastuAyaNotMore => 'आय व्ययापेक्षा जास्त नाही; दुसरे मोजमाप पाहा';

  @override
  String vastuStarRelation(String value) {
    return 'नक्षत्र संबंध: $value';
  }

  @override
  String get vastuAllFavourable => 'सर्व अटी अनुकूल';

  @override
  String get vastuAyadi_aya => 'आय';

  @override
  String get vastuAyadi_vyaya => 'व्यय';

  @override
  String get vastuAyadi_riksha => 'गृहनक्षत्र';

  @override
  String get vastuAyadi_yoni => 'योनी';

  @override
  String get vastuAyadi_vara => 'वार';

  @override
  String get vastuAyadi_tithi => 'तिथी';

  @override
  String get vastuAyadi_amsha => 'अंश';

  @override
  String get vastuMuhurtaIntro => 'बांधकामाच्या शुभ कामांसाठी वेळ शोधा.';

  @override
  String get vastuMuhurta_bhoomi_puja => 'भूमिपूजन';

  @override
  String get vastuMuhurta_door_fixing => 'दार बसवणे';

  @override
  String get vastuMuhurta_griha_pravesh => 'गृहप्रवेश';

  @override
  String get vastuMuhurta_griha_pravesh_renovation => 'नूतनीकरणानंतर गृहप्रवेश';

  @override
  String get vastuReport => 'अहवाल';

  @override
  String get vastuReportHelp => 'नकाशा, दिशा, तपासणी आणि उपायांसह PDF अहवाल.';

  @override
  String get vastuDownloadReport => 'PDF अहवाल घ्या';

  @override
  String get vastuShareExpert => 'वास्तू तज्ज्ञाला दाखवा';

  @override
  String get vastuShareHelp =>
      'सल्ल्याच्या एका सत्रासाठी नकाशा आणि निकाल दाखवता येतात.';

  @override
  String get vastuNoSession => 'आधी एखाद्या तज्ज्ञाशी सल्लामसलत सुरू करा.';

  @override
  String get vastuSession => 'सल्ला सत्र';

  @override
  String get vastuShareConsent =>
      'या सत्रातील तज्ज्ञाला माझा नकाशा आणि निकाल दाखवण्यास माझी संमती आहे.';

  @override
  String get vastuShared => 'तज्ज्ञाला माहिती पाठवली.';

  @override
  String get vastuSharedTitle => 'शेअर केलेली वास्तू';

  @override
  String get vastuNothingShared =>
      'या सल्ल्यासाठी कोणतीही वास्तू शेअर केलेली नाही.';

  @override
  String get vastuChooseSession => 'सल्ला निवडा';

  @override
  String get vastuExpertNotes => 'तज्ज्ञांच्या नोंदी';

  @override
  String get vastuOutlineSaved => 'बाह्य रेषा पूर्ण करून जतन केली.';

  @override
  String get vastuLeaveTitle => 'जतन न करता बाहेर पडायचे?';

  @override
  String get vastuLeaveAsk =>
      'तुमचे अलीकडचे बदल अजून जतन झालेले नाहीत. बाहेर पडल्यास ते जातील.';

  @override
  String get vastuLeaveYes => 'बाहेर पडा';

  @override
  String get vastuReloadAsk => 'या स्क्रीनवरील न जतन झालेले बदल जातील.';

  @override
  String get vastuConflictHelp =>
      'नकाशा दुसरीकडे बदलला आहे. इथले तुमचे बदल जतन झालेले नाहीत.';

  @override
  String get vastuShowsSaved =>
      'सर्व बदल जतन झालेले नाहीत. येथे जतन झालेला नकाशा दाखवला आहे.';

  @override
  String get vastuAyadiNote =>
      'ही सूत्रे पारंपरिक संकेत आहेत; मूळ ग्रंथात पडताळलेली नाहीत.';

  @override
  String vastuPadaName(String side, String n) {
    return '$side बाजू, क्रमांक $n';
  }

  @override
  String get vastuZone_NNE => 'उत्तर-ईशान्य';

  @override
  String get vastuZone_ENE => 'पूर्व-ईशान्य';

  @override
  String get vastuZone_ESE => 'पूर्व-आग्नेय';

  @override
  String get vastuZone_SSE => 'दक्षिण-आग्नेय';

  @override
  String get vastuZone_SSW => 'दक्षिण-नैऋत्य';

  @override
  String get vastuZone_WSW => 'पश्चिम-नैऋत्य';

  @override
  String get vastuZone_WNW => 'पश्चिम-वायव्य';

  @override
  String get vastuZone_NNW => 'उत्तर-वायव्य';

  @override
  String vastuShortPage(String n) {
    return 'पृ. $n';
  }

  @override
  String get vastuNoRuleTitle => 'ज्यांबद्दल काही सांगितलेले नाही';

  @override
  String vastuNoRuleRooms(String rooms) {
    return 'या खोल्यांबद्दल नियम नाही: $rooms';
  }

  @override
  String vastuSilentHere(String name) {
    return '$name: या जागेबद्दल काही सांगितलेले नाही.';
  }

  @override
  String get vastuLengthShorter =>
      'लांबी म्हणजे मोठी बाजू. इथे लांबी रुंदीपेक्षा कमी दिली आहे; दोन्ही मापे उलटसुलट झाली नाहीत ना, ते तपासा.';

  @override
  String get vastuEntranceUnclear =>
      'दाराची जागा अजून सांगता येत नाही: दाराची भिंत दोन दिशांच्या जवळजवळ मधोमध आहे, किंवा दार कोपऱ्यावर नोंदवले आहे. दाराचा बिंदू आणि दिशा पुन्हा तपासा.';

  @override
  String get vastuHeightRange =>
      'उंची ० पेक्षा जास्त आणि १०००० पेक्षा जास्त नसावी.';

  @override
  String get vastuDistanceRange =>
      'अंतर ० किंवा त्यापेक्षा जास्त, पण १००००० पर्यंत असावे.';

  @override
  String get vastuMaxRooms =>
      'एका मजल्यावर जास्तीत जास्त ४० खोल्या ठेवता येतात. नवीन घालण्यासाठी एक काढा.';

  @override
  String get vastuMaxWater =>
      'एका मजल्यावर जास्तीत जास्त १० पाण्याचे बिंदू ठेवता येतात. नवीन घालण्यासाठी एक काढा.';

  @override
  String get vastuMaxTrees =>
      'एका मजल्यावर जास्तीत जास्त ४० झाडे ठेवता येतात. नवीन घालण्यासाठी एक काढा.';

  @override
  String get vastuMaxCorners =>
      'बाह्यरेषेला जास्तीत जास्त ६० कोपरे असू शकतात. आता बाह्यरेषा पूर्ण करा.';

  @override
  String get vastuOutlineCrosses =>
      'बाह्यरेषेच्या बाजू एकमेकांना छेदतात. रेषा न छेदता पुन्हा काढा.';

  @override
  String vastuNotAccepted(String part) {
    return 'सर्व्हरने हा भाग स्वीकारला नाही: $part. तो बदला; मग नकाशा आपोआप जतन होईल.';
  }

  @override
  String get vastuPartOther => 'नकाशातील माहिती';

  @override
  String vastuFloorNotSaved(String floor, String reason) {
    return '$floor: बदल जतन झालेले नाहीत. $reason';
  }

  @override
  String get vastuFact_entrance_unclear => 'दाराची अस्पष्ट दिशा';

  @override
  String get myAccount => 'माझे खाते';

  @override
  String get book_bphs => 'बृहत्पाराशरहोराशास्त्र';

  @override
  String get book_saravali => 'सारावली';

  @override
  String get book_phaladeepika => 'फलदीपिका';

  @override
  String get book_brihat_jataka => 'बृहज्जातक';

  @override
  String get book_chapter => 'अध्याय';

  @override
  String get book_verse => 'श्लोक';

  @override
  String get book_and => 'आणि';

  @override
  String get loading => 'लोड होत आहे';

  @override
  String get web_notFound => 'हे पान सापडले नाही.';

  @override
  String get uploadTitle => 'माझी कुंडली समजावून द्या';

  @override
  String get uploadIntro =>
      'तुमच्याकडे आधीच कुंडली असेल, तर तिचा फोटो किंवा PDF जोडा आणि तिचे सोप्या भाषेत विवेचन मिळवा. फाइल आमच्या सर्व्हरवर कूटबद्ध (encrypted) ठेवली जाते, बाहेर कुठेही पाठवली जात नाही, आणि तुम्ही ती कधीही काढून टाकू शकता.';

  @override
  String get uploadChoose => 'फोटो किंवा PDF निवडा (५ MB पर्यंत)';

  @override
  String get uploadWithoutFile => 'फाइल न जोडता राशी भरा';

  @override
  String get uploadYourFile => 'तुमची फाइल';

  @override
  String get uploadPage => 'पान';

  @override
  String get uploadKnowBirth => 'जन्मतपशील माहीत आहेत';

  @override
  String get uploadOnlyChart => 'फक्त कुंडली आहे';

  @override
  String get uploadBirthIntro =>
      'जन्मतारीख, वेळ आणि ठिकाण दिल्यास आम्ही कुंडली स्वतः गणित करून पूर्ण विवेचन देतो.';

  @override
  String get uploadPrefilled =>
      'तुमच्या PDF मधील मजकुरावरून काही तपशील भरले आहेत. कृपया प्रत्येक तपासा आणि खात्री करा.';

  @override
  String get uploadNoPrefill => 'फाइलमधील तपशील पाहून खाली भरा.';

  @override
  String get uploadHour24 => 'तास (०-२३)';

  @override
  String get uploadAlsoSigns =>
      'माझ्या कुंडलीतील राशीसुद्धा भरतो/भरते (फरक पाहण्यासाठी)';

  @override
  String get uploadSignsIntro =>
      'तुमच्या कुंडलीत पाहून लग्न रास आणि प्रत्येक ग्रहाची रास निवडा. अंश लागत नाहीत.';

  @override
  String get uploadSignsOnlyNote =>
      'फक्त राशींवरून काळ, दशा आणि गोचर सांगता येत नाहीत; स्वभाव, स्थाने आणि योग सांगता येतात.';

  @override
  String get uploadAllSigns => 'लग्न आणि सर्व नऊ ग्रहांची रास निवडा.';

  @override
  String get uploadExplain => 'विवेचन करा';

  @override
  String get uploadMake => 'माझी कुंडली तयार करा';

  @override
  String get uploadDiffTitle => 'तुमच्या कुंडलीत आणि आमच्या गणितात फरक';

  @override
  String get uploadDiffNone => 'तुम्ही भरलेल्या राशी आमच्या गणिताशी जुळतात.';

  @override
  String uploadDiffRow(String point, String yours, String ours) {
    return '$point: तुमच्या कुंडलीत $yours, आमच्या गणितात $ours.';
  }

  @override
  String get uploadDiffWhy =>
      'असा फरक पुढील कारणांमुळे पडू शकतो; याचा अर्थ कोणतीही एक कुंडली चुकीची आहे असा नाही:';

  @override
  String get uploadWhyTime => 'जन्मवेळेतील थोडा फरक';

  @override
  String get uploadWhyPlace => 'जन्मस्थळ वेगळे धरलेले असणे';

  @override
  String get uploadWhyDate => 'तारीख वेगळी असणे (उदा. मध्यरात्रीजवळचा जन्म)';

  @override
  String get uploadWhyAyanamsa => 'वेगळा अयनांश (आम्ही लाहिरी अयनांश वापरतो)';

  @override
  String get uploadContinue => 'आमच्या गणिताने कुंडली तयार करा';

  @override
  String get uploadSaved => 'जोडलेल्या कुंडल्या';

  @override
  String get uploadFileOnly => 'फक्त फाइल';

  @override
  String get uploadReadingTitle => 'तुमच्या कुंडलीचे विवेचन';

  @override
  String get uploadBadFile =>
      '५ MB पर्यंतची आणि १० पानांपर्यंतची, पासवर्ड नसलेली PDF, JPG, PNG किंवा WebP फाइल निवडा.';

  @override
  String get uploadLimit =>
      'फाइल्सची मर्यादा पूर्ण झाली आहे. जुनी एखादी काढून टाका.';

  @override
  String get uploadNodes =>
      'राहू आणि केतू नेहमी एकमेकांसमोर (सातव्या राशीत) असतात. तुमच्या कुंडलीत पुन्हा पाहा.';

  @override
  String get uploadMercury =>
      'बुध रवीपासून एका राशीपेक्षा दूर जात नाही. तुमच्या कुंडलीत पुन्हा पाहा.';

  @override
  String get uploadVenus =>
      'शुक्र रवीपासून दोन राशींपेक्षा दूर जात नाही. तुमच्या कुंडलीत पुन्हा पाहा.';

  @override
  String get pastHouse1 => 'स्वतःचे आरोग्य किंवा व्यक्तिमत्त्व';

  @override
  String get pastHouse4 => 'घर, मालमत्ता, वाहन किंवा आई';

  @override
  String get pastHouse5 => 'संतती, शिक्षण किंवा कलागुण';

  @override
  String get pastHouse5Child => 'अभ्यास किंवा कलागुण';

  @override
  String get pastHouse7 => 'विवाह किंवा भागीदारी';

  @override
  String get pastHouse7Child => 'मैत्री किंवा सहकारी';

  @override
  String get pastHouse9 => 'नशिबाची साथ, वडील, उच्च शिक्षण किंवा दूरचा प्रवास';

  @override
  String get pastHouse10 => 'नोकरी, व्यवसाय किंवा प्रतिष्ठा';

  @override
  String get pastHouse10Child => 'शाळेतील यश किंवा कौतुक';

  @override
  String get pastYogakaraka => 'प्रगतीची संधी';

  @override
  String get pastAtmakaraka => 'जीवनाची दिशा ठरवणारा अनुभव';

  @override
  String pastQuestion(String topics) {
    return 'कुंडलीनुसार या काळात पुढीलपैकी एखाद्या बाबतीत महत्त्वाची घडामोड सूचित होते: $topics. असे काही घडले होते का?';
  }

  @override
  String get pastTitle => 'मागील काळ पडताळा';

  @override
  String get pastIntro =>
      'प्रत्येक काळासाठी होय किंवा नाही सांगा. आठवत नसल्यास उत्तर देऊ नका. उत्तर काढण्यासाठी पुन्हा दाबा.';

  @override
  String get pastYes => 'होय';

  @override
  String get pastNo => 'नाही';

  @override
  String pastPeriodSpan(String start, String end, String age) {
    return '$start ते $end · वय $age';
  }

  @override
  String get pastNone => 'पडताळण्यासाठी अजून मागील काळ नाही.';

  @override
  String get pastNotFlagged =>
      'जन्मवेळेत थोडा फरक पडला तरी मुख्य निष्कर्ष बदलत नाहीत असे दिसते. तुमची उत्तरे जतन केली जातात.';

  @override
  String get pastRankTitle => 'उत्तरांशी जुळणाऱ्या संभाव्य जन्मवेळा';

  @override
  String get pastRankNote =>
      'हा फक्त अंदाज आहे. तुमची जन्मवेळ आपोआप बदलली जात नाही. खात्री करण्यासाठी जन्म नोंद पाहा किंवा ज्योतिषाला विचारा.';

  @override
  String pastNeedMore(String count) {
    return 'अधिक भरवशासाठी किमान $count उत्तरे द्या.';
  }

  @override
  String pastCandidate(String time, String match) {
    return 'वेळ $time · जुळणी $match%';
  }

  @override
  String pastLagnas(String d1, String d9, String d10) {
    return 'लग्न $d1 · नवमांश $d9 · दशमांश $d10';
  }

  @override
  String pastAvailable(String charts) {
    return 'जुळणाऱ्या वेळा ज्या वर्ग कुंडल्यांवर एकमत आहेत आणि म्हणून वाचता येतात: $charts';
  }

  @override
  String get pastAvailableNone => 'अजून कोणत्याही वर्ग कुंडलीवर एकमत नाही.';

  @override
  String get reportDetailed => 'विस्तृत जन्मपत्रिका';

  @override
  String get reportDetailedAbout =>
      'संपूर्ण पत्रिका: सर्व वर्ग कुंडल्या, बल, दशा, जैमिनी आणि घरनिहाय वाचन, संदर्भासह.';

  @override
  String get reportComplete => 'संपूर्ण महापत्रिका';

  @override
  String get reportCompleteAbout =>
      'विस्तृत पत्रिकेसोबत करिअर, उत्पन्न, विवाह, संपत्ती, तुमचे प्रश्न आणि पंधरा वर्षांचा कालपट; सुमारे शंभर पाने.';

  @override
  String get dpContents => 'अनुक्रमणिका';

  @override
  String get dpWhatTells => 'हे पान काय सांगते';

  @override
  String get dpSeparateSystem =>
      'ही स्वतंत्र पद्धती आहे; मागील पाराशरी विश्लेषणापेक्षा वेगळी वाचावी.';

  @override
  String get dpSupports => 'पूरक';

  @override
  String get dpWeakens => 'विरोधी';

  @override
  String get dpNet => 'एकूण';

  @override
  String get dpMet => 'आधार';

  @override
  String get dpPartly => 'संमिश्र';

  @override
  String get dpNotMet => 'लक्ष द्या';

  @override
  String get dpGood => 'अनुकूल';

  @override
  String get dpMixed => 'मिश्र';

  @override
  String get dpCare => 'काळजी घ्या';

  @override
  String get dpToneGood => 'बलवान';

  @override
  String get dpToneMid => 'मध्यम';

  @override
  String get dpToneLow => 'कमी बल';

  @override
  String get dpRefMark => 'आवश्यक किमान';

  @override
  String get dpSource => 'संदर्भ';

  @override
  String get dpRetro => 'वक्री';

  @override
  String get dpCombust => 'अस्त';

  @override
  String get dpExalted => 'उच्च';

  @override
  String get dpDebilitated => 'नीच';

  @override
  String get dpLagnaShort => 'ल';

  @override
  String get dpChartStyle => 'कुंडलीची पद्धत';

  @override
  String get dpNorth => 'उत्तर भारतीय';

  @override
  String get dpSouth => 'दक्षिण भारतीय';

  @override
  String get dpEast => 'पूर्व भारतीय';

  @override
  String get dpIncludeKp => 'के.पी. विभाग जोडा';

  @override
  String get dpIncludeLalKitab => 'लाल किताब विभाग जोडा';

  @override
  String get dpOpenReport => 'अहवाल वाचा';

  @override
  String get dpMore => 'सविस्तर';

  @override
  String get karmaNatureTitle => 'तुमचा स्वभाव, बलस्थाने आणि क्षमता';

  @override
  String get karmaCardWhat => 'काय कमकुवत आहे';

  @override
  String get karmaCardWatch => 'काय लक्षात ठेवावे';

  @override
  String get karmaCardWhy => 'कुंडली असे का सांगते';

  @override
  String get karmaCardDaily => 'रोजच्या जीवनात';

  @override
  String get karmaCardReduces => 'काय कमी होऊ शकते किंवा उशीर होऊ शकतो';

  @override
  String get karmaCardActions => 'तुम्ही काय करू शकता';

  @override
  String get karmaCardPractice => 'पूरक पारंपरिक उपासना (ऐच्छिक)';

  @override
  String get karmaCardImproves => 'काळानुसार काय सुधारते';

  @override
  String get karmaCardPointer =>
      'याचे सविस्तर मार्गदर्शन या अहवालात आधी दिले आहे.';

  @override
  String get karmaWhyComputed =>
      'तुमच्या कुंडलीतील ग्रहस्थितीच्या गणनेतून हा मुद्दा समोर येतो.';

  @override
  String karmaWeakPlanet(String planet) {
    return '$planet कमकुवत आहे, म्हणजे त्याची फळे कमी, उशिरा किंवा जास्त प्रयत्नानंतर मिळतात; ती नाकारली जात नाहीत.';
  }

  @override
  String get karmaConsolidate =>
      'आव्हानात्मक: बळकटी आणण्याचा आणि हळूहळू वाढण्याचा काळ';

  @override
  String get karmaCondCurrentLevel =>
      'सध्याची पातळी टिकवून घाईने वाढ न केल्यास हे लागू होते.';

  @override
  String get karmaCondOwnRules =>
      'स्वतः ठरवलेले नियम आणि नोंदी पाळत राहिल्यास हे लागू होते.';

  @override
  String get karmaCondRest =>
      'झोप, आहार आणि विश्रांती यांची काळजी घेतल्यास हे लागू होते.';

  @override
  String get karmaOffsetNote =>
      'तुमची सहनशक्ती आणि अनुभव या काळजीचा बराच भार हलका करू शकतात; तरीही सावधगिरी लागू राहते.';

  @override
  String get karmaOffsetResilience =>
      'तुमची सावरण्याची क्षमता या काळजीचा बराच भार हलका करू शकते; तरीही सावधगिरी लागू राहते.';

  @override
  String get karmaOffsetTrack =>
      'तुमचा अनुभव आणि आतापर्यंतची वाटचाल या काळजीचा बराच भार हलका करू शकतात; तरीही सावधगिरी लागू राहते.';

  @override
  String get karmaResilienceTitle => 'सावरण्याची क्षमता';

  @override
  String get karmaResilienceHigh => 'चांगली';

  @override
  String get karmaResilienceMedium => 'मध्यम';

  @override
  String get karmaResilienceLow => 'जपून वाढवण्यासारखी';

  @override
  String get karmaTrackTitle => 'तुमचा आजवरचा अनुभव';

  @override
  String get karmaTrackNotGiven =>
      'तुम्ही अनुभवाची माहिती दिलेली नाही, म्हणून त्याबद्दल कोणतेही गृहीतक धरलेले नाही.';

  @override
  String karmaExperienceNote(String years) {
    return 'या काळाच्या सुरुवातीला तुमच्याकडे सुमारे $years वर्षांचा अनुभव असेल.';
  }

  @override
  String get karmaNaisargikaTitle => 'सध्याची नैसर्गिक दशा';

  @override
  String get karmaMaturityTitle => 'ग्रहांची परिपक्वता वये';

  @override
  String get karmaMaturityNote =>
      'पारंपरिक प्रथा, याला बृहत्पाराशर होरेत श्लोक नाही.';

  @override
  String get karmaTrackYears => 'या क्षेत्रातील अनुभव (वर्षे, ऐच्छिक)';

  @override
  String get karmaTrackResults => 'आतापर्यंतचे निकाल (ऐच्छिक)';

  @override
  String get karmaTrackGood => 'चांगले';

  @override
  String get karmaTrackMixed => 'संमिश्र';

  @override
  String get karmaTrackPoor => 'कमकुवत';

  @override
  String get karmaTrackSystems => 'तुमच्याकडे असलेल्या व्यवस्था (ऐच्छिक)';

  @override
  String get karmaTrackSavings => 'बचत';

  @override
  String get karmaTrackRecords => 'लेखी नोंदी';

  @override
  String get karmaTrackRoutine => 'ठरावीक दिनक्रम';

  @override
  String get karmaTrackRiskLimit => 'जोखीम मर्यादा';

  @override
  String get karmaTrackMentor => 'मार्गदर्शक';

  @override
  String get karmaTrackHardTimes => 'मागील कठीण काळ कसा गेला? (ऐच्छिक)';

  @override
  String get karmaTrackStronger => 'सावरलो आणि अधिक बळकट झालो';

  @override
  String get karmaTrackRecovered => 'सावरलो';

  @override
  String get karmaTrackRecovering => 'अजून सावरत आहे';

  @override
  String get karmaTrackNoneYet => 'अजून तसा काळ आला नाही';

  @override
  String get karmaTrackNote => 'थोडक्यात सांगा (ऐच्छिक)';

  @override
  String get planSeva => 'सेवा';

  @override
  String get planSevaPlus => 'सेवा प्लस';

  @override
  String get planFamily => 'कुटुंब';

  @override
  String get updateMessage => 'तुमच्या कुंडलीसाठी नवीन मार्गदर्शन आले आहे.';

  @override
  String get preDebitNotice =>
      'तुमच्या सदस्यतेची पुढील रक्कम लवकरच घेतली जाणार आहे.';

  @override
  String get renewalReminder => 'तुमची वार्षिक सदस्यता लवकरच संपणार आहे.';

  @override
  String get paymentReceipt => 'तुमच्या पेमेंटची पावती तयार आहे.';

  @override
  String get renewalSkipped => 'पुढील नूतनीकरण वगळले आहे.';

  @override
  String get sampleEnding =>
      'तुमचा मोफत महिना लवकरच संपतो. पुढे चालू ठेवायचे असेल तर योजना निवडा.';

  @override
  String get sampleEnded =>
      'तुमचा मोफत महिना संपला आहे. पुढे चालू ठेवायचे असेल तर योजना निवडा.';

  @override
  String get questionAnswered => 'तुमच्या प्रश्नाचे उत्तर तयार आहे.';

  @override
  String get memberInvite =>
      'तुम्हाला कुटुंब योजनेत सहभागी होण्याचे आमंत्रण आले आहे.';

  @override
  String get dataDeletionNotice => 'तुमची माहिती ४८ तासांनंतर हटवली जाईल.';

  @override
  String upd_in_preDebit(String amount, String plan, String date) {
    return '$date रोजी $plan योजनेसाठी $amount घेतले जातील.';
  }

  @override
  String upd_in_renewal(String plan, String date) {
    return '$plan वार्षिक सदस्यता $date रोजी पूर्ण होते.';
  }

  @override
  String upd_in_receipt(String amount, String number) {
    return '$amountची पावती तयार आहे (क्रमांक $number).';
  }

  @override
  String get upd_inviteWithdraw => 'माझी संमती मागे घ्या';

  @override
  String get upd_inviteWithdrawn =>
      'तुमची संमती मागे घेतली आहे. या कुंडलीसाठी आता संदेश तयार होणार नाहीत.';

  @override
  String get upd_inviteKeep =>
      'संमती कधीही मागे घेण्यासाठी हाच दुवा पुन्हा उघडा.';

  @override
  String get whatsappQualityLow =>
      'WhatsApp गुणवत्ता कमी झाली आहे; विपणन संदेश थांबवले आहेत.';

  @override
  String get sampleUsed => 'मोफत महिना या खात्याने आधीच वापरला आहे.';

  @override
  String get skipInStore =>
      'ही सदस्यता Play Store किंवा App Store मधून आहे; तेथूनच बदल करा.';

  @override
  String get nothingToSkip => 'वगळण्यासारखे पुढील नूतनीकरण नाही.';

  @override
  String get skipRefused =>
      'पेमेंट सेवेने हे नूतनीकरण वगळू दिले नाही. गरज असल्यास सदस्यता रद्द करा.';

  @override
  String get noPlan => 'यासाठी चालू योजना हवी.';

  @override
  String get questionQuota => 'या वर्षीचे लेखी प्रश्न संपले आहेत.';

  @override
  String get noFamilyPlan => 'यासाठी कुटुंब योजना हवी.';

  @override
  String get ownProfile => 'ही तुमची स्वतःची कुंडली आहे.';

  @override
  String get ageMismatch => 'वयाची निवड कुंडलीतील जन्मतारखेशी जुळत नाही.';

  @override
  String get parentNeeded =>
      '१८ वर्षांखालील सदस्यासाठी पालकाचे नाव आणि नाते द्या.';

  @override
  String get familyFull => 'कुटुंब योजनेत जास्तीत जास्त ४ व्यक्ती असू शकतात.';

  @override
  String get inviteExpired =>
      'हा आमंत्रण दुवा कालबाह्य झाला आहे. नवीन दुवा मागा.';

  @override
  String get con_email_updates => 'ईमेलवर मार्गदर्शन';

  @override
  String get con_email_updates_help =>
      'तुमच्या कुंडलीतील दशा आणि गोचर बदलांचे संदेश ईमेलने पाठवणे.';

  @override
  String get con_whatsapp_updates => 'WhatsApp वर मार्गदर्शन';

  @override
  String get con_whatsapp_updates_help =>
      'तुमच्या फोन नंबरवर दशा आणि गोचर बदलांचे WhatsApp संदेश पाठवणे. कधीही STOP लिहून बंद करा.';

  @override
  String get upd_title => 'माझे मार्गदर्शन';

  @override
  String get upd_plan => 'माझी योजना';

  @override
  String get upd_noPlan => 'सध्या कोणतीही योजना सुरू नाही.';

  @override
  String upd_sampleRunning(String date) {
    return 'मोफत महिना $date पर्यंत सुरू आहे. आपोआप कोणतीही रक्कम घेतली जाणार नाही.';
  }

  @override
  String get upd_sampleStart => 'एक महिना मोफत वापरून पाहा';

  @override
  String get upd_sampleNote =>
      'पैसे देण्याची माहिती लागत नाही. महिना संपल्यावर आम्ही विचारू; आपोआप शुल्क लागत नाही.';

  @override
  String upd_nextDebit(String amount, String date) {
    return 'पुढील रक्कम $amount, $date रोजी (GST सह).';
  }

  @override
  String get upd_skip => 'पुढील नूतनीकरण वगळा';

  @override
  String get upd_skipAsk => 'पुढील रक्कम घेतली जाणार नाही.';

  @override
  String get upd_skipDone => 'पुढील नूतनीकरण वगळले जाईल.';

  @override
  String upd_questionsLeft(String used, String quota) {
    return 'लेखी प्रश्न: $quota पैकी $used वापरले.';
  }

  @override
  String get upd_settings => 'मार्गदर्शन सेटिंग्ज';

  @override
  String get upd_family => 'कुटुंब सदस्य';

  @override
  String get upd_questions => 'लेखी प्रश्न';

  @override
  String get upd_notice => 'तुमच्या माहितीबद्दल सूचना';

  @override
  String get upd_messages => 'संदेश';

  @override
  String get upd_noMessages => 'अजून कोणताही संदेश नाही.';

  @override
  String upd_source(String source) {
    return 'आधार: $source';
  }

  @override
  String get upd_topics => 'विषय';

  @override
  String get upd_channels => 'संदेश कुठे पाठवायचे';

  @override
  String get upd_ch_app => 'अ‍ॅप';

  @override
  String get upd_ch_email => 'ईमेल';

  @override
  String get upd_ch_whatsapp => 'WhatsApp';

  @override
  String get upd_t_career => 'नोकरी आणि करिअर';

  @override
  String get upd_t_business => 'व्यापार आणि व्यवसाय';

  @override
  String get upd_t_money => 'धन';

  @override
  String get upd_t_family => 'कुटुंब';

  @override
  String get upd_t_health_routine => 'आरोग्य दिनक्रम';

  @override
  String get upd_t_education => 'शिक्षण';

  @override
  String get upd_t_property => 'मालमत्ता';

  @override
  String get upd_maxPerMonth => 'महिन्याला जास्तीत जास्त संदेश';

  @override
  String get upd_mercury => 'बुध वक्री-मार्गी सूचना';

  @override
  String get upd_pause => '३० दिवस थांबवा';

  @override
  String upd_pausedUntil(String date) {
    return '$date पर्यंत संदेश थांबवले आहेत.';
  }

  @override
  String get upd_resume => 'पुन्हा सुरू करा';

  @override
  String get upd_deleteData => 'सदस्यता संपल्यावर माझी माहिती हटवा';

  @override
  String get upd_deleteAsk => '४८ तासांच्या सूचनेनंतर तुमची माहिती हटवली जाईल.';

  @override
  String upd_deleteOn(String date) {
    return 'तुमची माहिती $date रोजी हटवली जाईल.';
  }

  @override
  String get upd_keepMine => 'हटवणे रद्द करा';

  @override
  String get upd_memberAdd => 'या सदस्यासाठी मार्गदर्शन सुरू करा';

  @override
  String get upd_memberPermission =>
      'या व्यक्तीची माहिती वापरण्याची परवानगी माझ्याकडे आहे.';

  @override
  String get upd_memberMinor => 'सदस्य १८ वर्षांखालील आहे';

  @override
  String get upd_memberContact => 'सदस्याचा ईमेल किंवा फोन';

  @override
  String get upd_parentName => 'पालकाचे नाव';

  @override
  String get upd_parentRelation => 'सदस्याशी नाते';

  @override
  String get upd_parentNote => 'पालक म्हणून मी या मुलासाठी संमती देतो/देते.';

  @override
  String get upd_memberInvited => 'आमंत्रण पाठवले; सदस्याच्या संमतीची वाट आहे.';

  @override
  String get upd_memberActive => 'मार्गदर्शन सुरू आहे.';

  @override
  String get upd_memberDeclined => 'सदस्याने नकार दिला.';

  @override
  String get upd_memberWithdrawn => 'संमती मागे घेतली.';

  @override
  String get upd_noMembers => 'आधी कुटुंबातील व्यक्तीची कुंडली जतन करा.';

  @override
  String get upd_inviteSent =>
      'आमंत्रण सदस्याच्या ईमेलवर किंवा फोनवर पाठवले आहे.';

  @override
  String upd_inviteBy(String inviter, String about) {
    return '$inviter यांनी $about यांच्या कुंडलीसाठी तुम्हाला आमंत्रित केले आहे.';
  }

  @override
  String get upd_sendCode => 'मला सांकेतांक पाठवा';

  @override
  String get upd_codeSent => 'सांकेतांक पाठवला आहे.';

  @override
  String get upd_inviteCode => '६ अंकी सांकेतांक';

  @override
  String get upd_inviteTitle => 'कुटुंब आमंत्रण';

  @override
  String upd_inviteAgree(String inviter) {
    return 'माझ्या कुंडलीवर आधारित संदेश तयार होऊन $inviter यांना पाठवले जातील, याला मी संमती देतो/देते.';
  }

  @override
  String get upd_inviteDone => 'धन्यवाद. तुमची संमती नोंदवली.';

  @override
  String get upd_ask => 'प्रश्न विचारा';

  @override
  String get upd_askHint => 'तुमचा प्रश्न';

  @override
  String get upd_answerEngine => 'संगणक प्रणालीने लिहिलेले उत्तर';

  @override
  String get upd_answerAstrologer => 'ज्योतिषाने तपासलेले उत्तर';

  @override
  String get upd_answerWaiting => 'उत्तर तपासणीत आहे.';

  @override
  String get upd_answerFailed => 'उत्तर देता आले नाही.';

  @override
  String get upd_gst => 'दाखवलेल्या किमतीत GST समाविष्ट आहे.';

  @override
  String get upd_planSeva_about => 'अ‍ॅप आणि ईमेलवर मार्गदर्शन, मासिक सारांश.';

  @override
  String get upd_planSevaPlus_about =>
      'सेवा योजनेसह WhatsApp, वाढदिवस वर्षफळ, वर्षाला ६ लेखी प्रश्न आणि मुहूर्त.';

  @override
  String get upd_planFamily_about => 'एकाच खात्यात ४ व्यक्तींपर्यंत सेवा प्लस.';

  @override
  String get contactNeeded => 'सदस्याचा ईमेल पत्ता किंवा फोन क्रमांक द्या.';

  @override
  String get ownContact =>
      'हा तुमचाच ईमेल किंवा फोन आहे; सदस्याचा स्वतःचा द्या.';

  @override
  String get contactUnreachable => 'या पत्त्यावर आता संदेश पाठवता आला नाही.';

  @override
  String get codeNeeded => 'तुम्हाला पाठवलेला सांकेतांक भरा.';

  @override
  String get cpTitle => 'अधिक माहिती (ऐच्छिक)';

  @override
  String get cpHelp =>
      'दिलेली माहिती प्रोफाइलमध्ये जतन होते आणि महापत्रिका तुमच्या परिस्थितीनुसार लिहिली जाते.';

  @override
  String get cpBadValue => 'ही नोंद तपासा';

  @override
  String get cpNotGiven => 'दिलेले नाही';

  @override
  String get cpFix => 'अधिक माहितीतील चिन्हांकित नोंदी दुरुस्त करा.';

  @override
  String get cpWork => 'शिक्षण आणि काम';

  @override
  String get cpEducation => 'शिक्षण';

  @override
  String get cpProfession => 'व्यवसाय';

  @override
  String get cpExperience => 'अनुभव (वर्षे)';

  @override
  String get cpRole => 'सध्याची भूमिका';

  @override
  String get cpEmployer => 'नोकरी, व्यवसाय की दोन्ही?';

  @override
  String get cpEmployer_job => 'नोकरी';

  @override
  String get cpEmployer_business => 'व्यवसाय';

  @override
  String get cpEmployer_both => 'दोन्ही';

  @override
  String get cpFamilyBusiness => 'कौटुंबिक व्यवसाय (असल्यास)';

  @override
  String get cpBusinessKind => 'व्यवसायाचा प्रकार';

  @override
  String get cpBusinessRunBy => 'तो कोण चालवतो?';

  @override
  String get cpBusinessWish => 'त्यात तुमची इच्छा';

  @override
  String get cpWish_join => 'सहभागी होणे';

  @override
  String get cpWish_expand => 'विस्तार करणे';

  @override
  String get cpWish_no => 'सहभागी व्हायचे नाही';

  @override
  String get cpResidence => 'निवास';

  @override
  String get cpCountry => 'राहत असलेला देश';

  @override
  String get cpAbroad => 'परदेशात राहणे';

  @override
  String get cpAbroad_living => 'परदेशात राहतो/राहते';

  @override
  String get cpAbroad_planning => 'जाण्याचा विचार आहे';

  @override
  String get cpAbroad_no => 'विचार नाही';

  @override
  String get cpMarital => 'वैवाहिक स्थिती आणि कुटुंब';

  @override
  String get cpMarital_single => 'अविवाहित';

  @override
  String get cpMarital_married => 'विवाहित';

  @override
  String get cpMarital_separated => 'विभक्त';

  @override
  String get cpMarital_widowed => 'विधवा / विधुर';

  @override
  String get cpSpouseProfession => 'जोडीदाराचा व्यवसाय';

  @override
  String get cpChildren => 'अपत्यांची संख्या';

  @override
  String get cpChildYears => 'अपत्यांची जन्मवर्षे (स्वल्पविरामाने वेगळी)';

  @override
  String get cpTrading => 'ट्रेडिंग किंवा गुंतवणुकीचा अनुभव';

  @override
  String get cpTrading_none => 'नाही';

  @override
  String get cpTrading_learning => 'शिकत आहे';

  @override
  String get cpTrading_practising => 'सराव करत आहे';

  @override
  String get cpTrading_active => 'सक्रिय';

  @override
  String get cpTradingYears => 'ट्रेडिंग अनुभव (वर्षे)';

  @override
  String get cpEvents => 'जीवनातील मागील घटना (जास्तीत जास्त ५)';

  @override
  String get cpEventsHelp =>
      'महिना आणि वर्ष द्या; कालगणनेची पद्धत या घटनांवर पडताळली जाते.';

  @override
  String get cpAddEvent => 'घटना जोडा';

  @override
  String get cpBadEvent =>
      'प्रत्येक घटनेचा महिना आणि वर्ष द्या, किंवा ओळ काढून टाका.';

  @override
  String get cpEvent_first_job => 'पहिली नोकरी';

  @override
  String get cpEvent_job_change => 'नोकरी बदल';

  @override
  String get cpEvent_marriage => 'विवाह';

  @override
  String get cpEvent_move_abroad => 'परदेशगमन';

  @override
  String get cpEvent_child_birth => 'अपत्यजन्म';

  @override
  String get cpEvent_business_start => 'व्यवसायाची सुरुवात';

  @override
  String get cpEvent_property => 'मालमत्ता खरेदी';

  @override
  String get cpQuestions => 'महापत्रिकेसाठी तुमचे प्रश्न (जास्तीत जास्त ५)';

  @override
  String get cpCompare => 'दुसऱ्या अहवालाशी तुलना';

  @override
  String get cpCompareHelp =>
      'दुसरीकडे मिळालेली मूल्ये द्या; जुळणी आणि फरकाचे कारण अहवालात दाखवले जाते.';

  @override
  String get cpLagnaSign => 'लग्न राशी';

  @override
  String get cpLagnaDegree => 'लग्न अंश (० ते ३०च्या आत)';

  @override
  String get cpNakshatra => 'चंद्र नक्षत्र';

  @override
  String get cpBalanceLord => 'जन्मवेळची महादशा';

  @override
  String get cpNeedLord => 'शिल्लक दशेसाठी ग्रह निवडा.';

  @override
  String get cpYears => 'वर्षे';

  @override
  String get cpMonths => 'महिने';

  @override
  String get cpDays => 'दिवस';

  @override
  String get creditBuysRealtime =>
      'ही रक्कम फक्त थेट सल्लामसलतीसाठी वापरता येते; अहवाल किंवा सदस्यत्व घेता येत नाही.';

  @override
  String get creditBuysWeb =>
      'ही रक्कम थेट सल्लामसलतीसाठी, आणि अहवालासारख्या डिजिटल गोष्टींसाठी फक्त वेबसाइटवर वापरता येते.';

  @override
  String get creditBuysPlay =>
      'ही रक्कम थेट सल्लामसलतीसाठी, आणि अहवालासारख्या डिजिटल गोष्टींसाठी अँड्रॉइड व वेबसाइटवर वापरता येते; आयफोनवर नाही.';

  @override
  String get sharePdf =>
      'शेअर करण्यासाठी संक्षिप्त प्रत (आरोग्य, विवाह, संतती व तुमचे प्रश्न वगळून)';

  @override
  String get comingLater => 'लवकरच येत आहे';

  @override
  String choosePlanPeriod(String days) {
    return 'निवडा: दर $days दिवसांनी';
  }

  @override
  String renewsAt(String days, String amount) {
    return 'रद्द करेपर्यंत दर $days दिवसांनी $amount आकारून नूतनीकरण होते.';
  }

  @override
  String renewsRegular(String days, String amount) {
    return 'रद्द करेपर्यंत दर $days दिवसांनी नूतनीकरण होते. या योजनेची नेहमीची किंमत $amount आहे.';
  }

  @override
  String get seePlans => 'योजना पाहा';

  @override
  String get seeReports => 'अहवाल पाहा';

  @override
  String get walletUse =>
      'वॉलेटमधील रक्कम चॅट, कॉल आणि व्हिडिओ सल्लामसलतीसाठी वापरली जाते. आणखी कशासाठी वापरता येईल ते पैसे भरण्यापूर्वी किंमत तपशीलात दिसते.';

  @override
  String walletNeeded(String amount) {
    return 'पुढे जाण्यासाठी किमान $amount जमा करा.';
  }

  @override
  String walletAddItem(String amount) {
    return 'वॉलेटमध्ये $amount जमा करा';
  }

  @override
  String get walletHistory => 'वॉलेटचे व्यवहार';

  @override
  String get walletNoHistory => 'वॉलेटमध्ये अजून एकही व्यवहार नाही.';

  @override
  String get txnRecharge => 'रक्कम जमा केली';

  @override
  String get txnSpend => 'खर्च';

  @override
  String get txnHold => 'सल्लामसलतीसाठी राखून ठेवली';

  @override
  String get txnRelease => 'सल्लामसलतीनंतर परत आली';

  @override
  String get txnRefund => 'परतावा';

  @override
  String get txnTakenBack => 'वजा केली';

  @override
  String get txnSentForRefund => 'परताव्यासाठी पाठवली';

  @override
  String get txnAdjustment => 'समायोजन';

  @override
  String get shareInvoice => 'पावती शेअर करा';

  @override
  String get copied => 'कॉपी झाले';

  @override
  String get shareCode => 'कोड शेअर करा';

  @override
  String shareCodeText(String code) {
    return 'माझा रेफरल कोड: $code';
  }

  @override
  String get clearFilters => 'सर्व काढा';

  @override
  String get notOnlineNow => 'सध्या लगेच सल्लामसलतीसाठी उपलब्ध नाहीत.';

  @override
  String walletDeducts(String amount) {
    return 'दर मिनिटाला $amount तुमच्या वॉलेटमधून वजा होतात.';
  }

  @override
  String get topUpContinue => 'रक्कम जमा करून पुढे जा';

  @override
  String get consentNeededHint =>
      'कुंडली शेअर करण्यासाठी वरील संमतीवर खूण करा.';

  @override
  String get findAstrologer => 'ज्योतिषी शोधा';

  @override
  String get viewAstrologer => 'ज्योतिषांची माहिती पाहा';

  @override
  String get noOrders => 'तुम्ही अजून काहीही मागवलेले नाही.';

  @override
  String get goToShop => 'दुकानात जा';

  @override
  String get liveEmpty => 'सध्या कोणतेही थेट सत्र ठरलेले नाही.';

  @override
  String get upd_addKundli => 'कुंडली जोडा';

  @override
  String get upd_noQuestions =>
      'तुमच्या खात्यात सध्या लेखी प्रश्न नाहीत. काही योजनांमध्ये ते मिळतात.';

  @override
  String get matchingAdults =>
      'गुणमिलन आणि विवाहाचा मुहूर्त फक्त १८ वर्षे पूर्ण झालेल्या व्यक्तींसाठी पाहिला जातो. जन्मतारीख तपासा.';

  @override
  String get p17Ai => 'AI';

  @override
  String get p17NotOpen => 'ही सेवा अजून सुरू झालेली नाही.';

  @override
  String get p17None => 'अजून काही नाही.';

  @override
  String get p17Any => 'कोणतेही';

  @override
  String get p17Save => 'जतन करा';

  @override
  String get p17Saved => 'जतन झाले.';

  @override
  String get p17Edit => 'बदल करा';

  @override
  String get p17Back => 'मागच्या पायरीवर जा';

  @override
  String get p17Continue => 'पुढे चला';

  @override
  String get p17SaveContinue => 'जतन करून पुढे चला';

  @override
  String get p17FillRequired => 'कृपया आवश्यक सर्व माहिती भरा.';

  @override
  String get p17BadTime =>
      'वेळ तास:मिनिटे अशी लिहा, आणि सुरुवात शेवटाच्या आधी असावी.';

  @override
  String get p17JoinTitle => 'सेवा भागीदार म्हणून सामील व्हा';

  @override
  String get p17JoinIntro =>
      'तुम्ही ज्योतिषी, पुरोहित किंवा दोन्ही म्हणून सामील होऊ शकता. प्रत्येक पायरी जतन होते, त्यामुळे तुम्ही थांबून नंतर पुढे सुरू करू शकता.';

  @override
  String get p17Role_astrologer => 'ज्योतिषी';

  @override
  String get p17Role_purohit => 'पुरोहित';

  @override
  String get p17Both => 'दोन्ही';

  @override
  String p17Step(String n, String total) {
    return 'पायरी $n / $total';
  }

  @override
  String get p17Step_roles => 'भूमिका';

  @override
  String get p17Step_identity => 'तुमची ओळख';

  @override
  String get p17Step_documents => 'बँक, पॅन आणि करार';

  @override
  String get p17Step_purohit => 'पुरोहित तपशील';

  @override
  String get p17Step_rites => 'विधी आणि दक्षिणा';

  @override
  String get p17Step_references => 'ओळख देणाऱ्या व्यक्ती';

  @override
  String get p17Step_temple => 'मंदिर अधिकारपत्र';

  @override
  String get p17Step_areas => 'सेवा क्षेत्र';

  @override
  String get p17Step_hours => 'उपलब्ध वेळ';

  @override
  String get p17Step_astrologer => 'ज्योतिषी तपशील';

  @override
  String get p17Step_done => 'अर्जाची स्थिती';

  @override
  String get p17DisplayName => 'लोकांना दिसणारे नाव';

  @override
  String get p17Languages => 'तुम्ही कोणत्या भाषांमध्ये सेवा देता?';

  @override
  String get p17Experience => 'अनुभव (वर्षे)';

  @override
  String get p17PhotoLink => 'फोटोचा दुवा (ऐच्छिक, https)';

  @override
  String p17Bio(String lang) {
    return 'तुमच्याबद्दल ($lang)';
  }

  @override
  String get p17PublicListing => 'सार्वजनिक यादीत माझे नाव दाखवा';

  @override
  String get p17PublicListingHelp =>
      'संमती दिल्याशिवाय तुमचे नाव वेबसाइटच्या जिल्हा पानांवर येत नाही.';

  @override
  String get p17ReferredBy => 'कोणाचा संदर्भ कोड (ऐच्छिक)';

  @override
  String p17ReferralCode(String code) {
    return 'तुमचा संदर्भ कोड: $code';
  }

  @override
  String get p17DocumentsHelp =>
      'पैसे देण्यासाठी बँक खाते किंवा UPI आणि पॅन लागते. ही माहिती सुरक्षित ठेवली जाते आणि पुन्हा दाखवली जात नाही.';

  @override
  String get p17AccountName => 'खातेदाराचे नाव';

  @override
  String get p17AccountNumber => 'खाते क्रमांक';

  @override
  String get p17Ifsc => 'IFSC कोड';

  @override
  String get p17Upi => 'UPI आयडी';

  @override
  String get p17Pan => 'पॅन';

  @override
  String get p17BankSaved =>
      'बँक तपशील आधीच जतन आहेत. बदलायचे असल्यासच पुन्हा भरा.';

  @override
  String get p17PanSaved => 'पॅन आधीच जतन आहे.';

  @override
  String get p17AgreementSummary =>
      'करारानुसार: कमिशन आधीच दाखवले जाते, दर प्रकाशित असतात, उपाय विकण्याचा दबाव नसतो, आणि ग्राहकांकडून अ‍ॅपबाहेर पैसे घेतले जात नाहीत.';

  @override
  String get p17Agree => 'मी करार वाचला आहे आणि मला तो मान्य आहे.';

  @override
  String get p17Agreed => 'तुम्ही सध्याचा करार मान्य केला आहे.';

  @override
  String get p17AgreeNeeded => 'पुढे जाण्यासाठी करार मान्य करा.';

  @override
  String p17AgreementVersion(String version) {
    return 'करार आवृत्ती $version मान्य केली आहे.';
  }

  @override
  String get p17Traditions => 'शाखा / संप्रदाय';

  @override
  String get p17Tradition_rigvedi => 'ऋग्वेदी';

  @override
  String get p17Tradition_yajurvedi => 'यजुर्वेदी';

  @override
  String get p17Tradition_samavedi => 'सामवेदी';

  @override
  String get p17Tradition_atharvavedi => 'अथर्ववेदी';

  @override
  String get p17Tradition_other => 'इतर';

  @override
  String get p17BasePlace => 'तुमचे गाव किंवा शहर';

  @override
  String get p17Radius =>
      'घरी येण्याचे कमाल अंतर (किमी; ० म्हणजे घरी येत नाही)';

  @override
  String get p17OnlineSankalp => 'ऑनलाइन संकल्प करतो';

  @override
  String get p17Accepting => 'सध्या नवीन बुकिंग घेतो';

  @override
  String get p17RitesHelp =>
      'तुम्ही करत असलेले विधी निवडा. प्रत्येक विधीची दक्षिणा दिलेल्या मर्यादेत ठेवा.';

  @override
  String get p17ChooseRite => 'किमान एक विधी निवडा.';

  @override
  String p17DakshinaRange(String min, String max) {
    return 'दक्षिणेची मर्यादा: $min ते $max';
  }

  @override
  String get p17Dakshina => 'दक्षिणा (₹)';

  @override
  String get p17Samagri => 'सामग्री';

  @override
  String get p17SamagriIncluded => 'सामग्री दक्षिणेत समाविष्ट';

  @override
  String get p17Travel => 'प्रवास खर्च';

  @override
  String get p17Temple => 'मंदिर';

  @override
  String get p17NoTemple => 'मंदिर नाही';

  @override
  String get p17TempleHelp =>
      'एखादा विधी नाव घेतलेल्या मंदिरात होत असल्यास, विश्वस्तांचे लेखी अधिकारपत्र जोडा. पडताळणी होईपर्यंत मंदिराचे नाव दाखवले जात नाही. तसे नसल्यास पुढे जा.';

  @override
  String get p17TempleName => 'मंदिराचे नाव';

  @override
  String get p17UploadLetter => 'अधिकारपत्र जोडा';

  @override
  String get p17Temple_pending => 'पडताळणी बाकी';

  @override
  String get p17Temple_verified => 'पडताळणी झाली';

  @override
  String get p17Temple_rejected => 'मान्य नाही';

  @override
  String get p17ReferencesHelp =>
      'मंदिर विश्वस्त, गुरू किंवा नियमित यजमान अशा व्यक्ती द्या. आमचे कर्मचारी त्यांना फोन करतील.';

  @override
  String p17Reference(String n) {
    return 'व्यक्ती $n';
  }

  @override
  String get p17ReferenceRelation => 'त्यांचे तुमच्याशी नाते';

  @override
  String get p17Phone => 'फोन क्रमांक';

  @override
  String get p17AreasHelp => 'तुम्ही सेवा देत असलेले जिल्हे किंवा तालुके जोडा.';

  @override
  String get p17AreaSearch => 'गाव किंवा शहर शोधा';

  @override
  String p17AreaChosen(String district, String state) {
    return 'जिल्हा: $district, $state';
  }

  @override
  String get p17Taluka => 'तालुका (ऐच्छिक)';

  @override
  String get p17AddArea => 'क्षेत्र जोडा';

  @override
  String get p17HoursHelp =>
      'प्रत्येक दिवसाची वेळ (भारतीय वेळ) लिहा. रिकामे ठेवलेल्या दिवशी तुम्ही उपलब्ध नसता.';

  @override
  String get p17From => 'पासून';

  @override
  String get p17To => 'पर्यंत';

  @override
  String get p17BlockedDates => 'सुट्टीच्या तारखा';

  @override
  String get p17AddDate => 'तारीख जोडा';

  @override
  String get p17AstrologerHelp =>
      'आधी ज्योतिषी अर्ज, चाचणी आणि दर पूर्ण करा. अर्ज झाल्यावर येथे जतन करा.';

  @override
  String get p17AstrologerApply => 'ज्योतिषी अर्ज उघडा';

  @override
  String get p17IntroOptIn => 'नवीन ग्राहकांना परिचय सत्र द्या';

  @override
  String get p17IntroOptInHelp =>
      'परिचय सत्राची मिनिटे तुम्हाला मानधन देत नाहीत; प्लॅटफॉर्मही काही देत नाही.';

  @override
  String get p17InPersonFee => 'प्रत्यक्ष भेटीचे शुल्क (₹, ऐच्छिक)';

  @override
  String get p17InPersonFeeHelp =>
      'रिकामे ठेवल्यास प्रत्यक्ष भेट दिली जात नाही.';

  @override
  String get p17OfficeAddress => 'भेटीचा पत्ता';

  @override
  String get p17OfficeAddressHelp =>
      'पत्ता बुकिंगचे पैसे भरल्यानंतरच ग्राहकाला दिसतो.';

  @override
  String get p17SaveInPerson => 'भेटीची माहिती जतन करा';

  @override
  String get p17ApplicationSent =>
      'तुमचा अर्ज आमच्याकडे आहे. तपासणी झाल्यावर प्रत्येक भूमिकेची स्थिती येथे बदलेल.';

  @override
  String get p17RoleStatus_applied => 'अर्ज केला आहे';

  @override
  String get p17RoleStatus_test => 'चाचणी बाकी';

  @override
  String get p17RoleStatus_checks => 'तपासणी सुरू';

  @override
  String get p17RoleStatus_interview => 'मुलाखत';

  @override
  String get p17RoleStatus_approved => 'मंजूर';

  @override
  String get p17RoleStatus_rejected => 'मंजूर नाही';

  @override
  String get p17RoleStatus_suspended => 'तात्पुरते थांबवले';

  @override
  String get p17Dashboard => 'भागीदार डॅशबोर्ड';

  @override
  String get p17EditApplication => 'अर्ज आणि तपशील बदला';

  @override
  String get p17CommissionTitle => 'कमिशन';

  @override
  String get p17Commission => 'कमिशन';

  @override
  String get p17Kind_session => 'चॅट / कॉल सत्र';

  @override
  String get p17Kind_appointment => 'अपॉइंटमेंट';

  @override
  String get p17Kind_in_person => 'प्रत्यक्ष भेट';

  @override
  String get p17Kind_rite => 'पूजा आणि विधी';

  @override
  String get p17PujaBookings => 'पूजा आणि भेटींची बुकिंग';

  @override
  String get p17Calendar => 'दिनदर्शिका';

  @override
  String get p17Earnings => 'कमाई आणि पेआउट';

  @override
  String get p17Outstanding => 'देय रक्कम';

  @override
  String get p17Paid => 'दिलेली रक्कम';

  @override
  String get p17Documents => 'कागदपत्रे आणि करार';

  @override
  String get p17Kyc => 'ओळख पडताळणी';

  @override
  String get p17Kyc_none => 'अजून सुरू नाही';

  @override
  String get p17Kyc_pending => 'बाकी';

  @override
  String get p17Kyc_verified => 'पूर्ण';

  @override
  String get p17Nearby => 'तुमच्या परिसरातील ज्योतिषी आणि पुरोहित';

  @override
  String get p17NearbyTab => 'जवळचे';

  @override
  String get p17RoleFilter => 'भूमिका';

  @override
  String get p17Rite => 'विधी';

  @override
  String p17UpTo(String price) {
    return '$price पर्यंत';
  }

  @override
  String get p17Day => 'उपलब्ध वार';

  @override
  String get p17SortDistance => 'अंतर: जवळचे आधी';

  @override
  String get p17ComingSoon =>
      'या परिसरात लवकरच सेवा सुरू होईल. तुम्ही सेवा भागीदार असाल तर सामील व्हा.';

  @override
  String p17Km(String km) {
    return '$km किमी';
  }

  @override
  String p17PriceFrom(String price) {
    return '$price पासून';
  }

  @override
  String get p17Badge_kyc => 'ओळख तपासली';

  @override
  String get p17Badge_references => 'संदर्भ तपासले';

  @override
  String get p17Badge_test => 'चाचणी उत्तीर्ण';

  @override
  String p17IntroOffer(String price, String minutes) {
    return 'परिचय सत्र: $price, $minutes मिनिटांपर्यंत';
  }

  @override
  String p17IntroLeft(String count) {
    return 'तुमची शिल्लक परिचय सत्रे: $count';
  }

  @override
  String get p17StartIntro => 'परिचय सत्र सुरू करा';

  @override
  String p17AtTemple(String name) {
    return 'मंदिर: $name';
  }

  @override
  String get p17Connect => 'संपर्क आणि बुकिंग';

  @override
  String get p17ContactAfterBooking =>
      'फोन आणि पत्ता बुकिंग निश्चित झाल्यावरच, आवश्यक तेवढेच दाखवले जातात.';

  @override
  String p17InPerson(String price) {
    return 'प्रत्यक्ष भेट बुक करा ($price)';
  }

  @override
  String get p17InPersonTitle => 'प्रत्यक्ष भेट';

  @override
  String p17BookRite(String name) {
    return '$name बुक करा';
  }

  @override
  String get p17BookPuja => 'पूजा किंवा विधी बुक करा';

  @override
  String get p17MyBookings => 'माझी बुकिंग';

  @override
  String get p17NoBookings => 'अजून बुकिंग नाही.';

  @override
  String get p17Booking => 'बुकिंग';

  @override
  String get p17FamilyBrings => 'कुटुंबाने आणायची सामग्री';

  @override
  String get p17PurohitBrings => 'पुरोहित आणतील';

  @override
  String get p17Mode_home => 'घरी';

  @override
  String get p17Mode_temple => 'मंदिरात';

  @override
  String get p17Mode_online => 'ऑनलाइन संकल्प';

  @override
  String get p17MuhurtaPlace => 'मुहूर्तासाठी ठिकाण';

  @override
  String get p17SuggestDates => 'शुभ तारखा सुचवा';

  @override
  String get p17ChooseDate => 'तारीख निवडा';

  @override
  String get p17TimeIndia => 'वेळ (भारतीय वेळ)';

  @override
  String get p17Nri => 'मी भारताबाहेरून बुक करत आहे';

  @override
  String get p17PayerZone => 'तुमचा वेळ क्षेत्र';

  @override
  String get p17FindPurohit => 'पुरोहित शोधा';

  @override
  String get p17NoPurohit =>
      'या तारखेला आणि परिसरात जुळणारे पुरोहित नाहीत. दुसरी तारीख पाहा.';

  @override
  String get p17AddressLine => 'पत्ता';

  @override
  String get p17AddressLine2 => 'परिसर (ऐच्छिक)';

  @override
  String get p17City => 'शहर किंवा गाव';

  @override
  String get p17Pincode => 'पिन कोड';

  @override
  String get p17SankalpNames => 'संकल्पासाठी कुटुंबातील नावे';

  @override
  String get p17Gotra => 'गोत्र';

  @override
  String get p17PlatformFee => 'प्लॅटफॉर्म सेवा शुल्क';

  @override
  String get p17FeeTax => 'सेवा शुल्कावरील GST';

  @override
  String get p17ConsultFee => 'सल्ला शुल्क';

  @override
  String get p17AddressAfterPay => 'भेटीचा पत्ता पैसे भरल्यानंतर दिसेल.';

  @override
  String get p17TermsTitle => 'रद्द करणे आणि परतावा';

  @override
  String p17TermsAccept(String hours) {
    return 'पुरोहित $hours तासांत बुकिंग स्वीकारतील; नाहीतर दुसऱ्यांना पाठवली जाईल किंवा पैसे परत मिळतील.';
  }

  @override
  String get p17TermsFreeCancel => 'रद्द केल्यास पूर्ण रक्कम परत मिळते.';

  @override
  String p17TermsCancel(String hours, String percent) {
    return 'विधीच्या $hours तासांपूर्वी रद्द करणे मोफत आहे; त्यानंतर $percent% शुल्क कापले जाते. प्लॅटफॉर्मने रद्द केल्यास तेवढीच रक्कम तो भरतो.';
  }

  @override
  String p17TermsProof(String hours) {
    return 'ऑनलाइन आणि परदेशातील बुकिंगसाठी $hours तासांत फोटो किंवा व्हिडिओ पुरावा दिला जातो.';
  }

  @override
  String get p17TermsRefund =>
      'विधी झाला नाही किंवा पुरावा मिळाला नाही तर पूर्ण परतावा मिळतो.';

  @override
  String get p17Status_awaiting_payment => 'पैसे भरणे बाकी';

  @override
  String get p17Status_offered => 'स्वीकृतीची वाट';

  @override
  String get p17Status_accepted => 'स्वीकारली';

  @override
  String get p17Status_done => 'विधी पूर्ण झाल्याचे कळवले';

  @override
  String get p17Status_completed => 'पूर्ण';

  @override
  String get p17Status_cancelled => 'रद्द';

  @override
  String get p17Status_refunded => 'पैसे परत केले';

  @override
  String get p17Status_disputed => 'तक्रार तपासणीत';

  @override
  String get p17FamilyTime => 'कुटुंबाची वेळ';

  @override
  String get p17PayerTime => 'तुमची वेळ';

  @override
  String get p17When => 'वेळ';

  @override
  String get p17Place => 'ठिकाण';

  @override
  String get p17YourShare => 'तुमचा वाटा';

  @override
  String get p17AcceptBy => 'स्वीकारण्याची अंतिम वेळ';

  @override
  String get p17Contact => 'संपर्क';

  @override
  String get p17Proof => 'पूर्णतेचा पुरावा';

  @override
  String p17ProofDue(String time) {
    return 'पुरावा $time पर्यंत अपलोड करायचा आहे.';
  }

  @override
  String get p17ViewProof => 'पुरावा पाहा';

  @override
  String get p17Video => 'व्हिडिओ अपलोड झाला आहे.';

  @override
  String get p17UploadProof => 'फोटो किंवा व्हिडिओ अपलोड करा';

  @override
  String get p17MarkDone => 'विधी पूर्ण झाला';

  @override
  String get p17ConfirmAsk => 'विधी झाला का?';

  @override
  String get p17ConfirmYes => 'हो, झाला';

  @override
  String get p17ConfirmNo => 'नाही, तक्रार आहे';

  @override
  String get p17CancelBooking => 'बुकिंग रद्द करा';

  @override
  String get p17CancelAsk => 'ही बुकिंग रद्द करायची आहे का?';

  @override
  String p17CancelRefund(String amount) {
    return 'परत मिळणारी रक्कम: $amount.';
  }

  @override
  String get p17Rate => 'रेटिंग द्या';

  @override
  String get p17SendRating => 'रेटिंग पाठवा';

  @override
  String get p17Ancestors => 'पूर्वजांच्या तिथी';

  @override
  String get p17AncestorsHelp =>
      'दिवंगत कुटुंबीयांची माहिती जोडा. श्राद्ध तिथीच्या ७ दिवस आणि १ दिवस आधी आठवण मिळेल.';

  @override
  String get p17AddAncestor => 'पूर्वज जोडा';

  @override
  String get p17RemoveAncestor => 'ही नोंद काढायची का?';

  @override
  String get p17Relation => 'नाते';

  @override
  String get p17ObservingCity => 'कोणत्या शहरात पाळले जाते';

  @override
  String get p17MonthSystem => 'महिना पद्धत';

  @override
  String get p17Amanta => 'अमांत';

  @override
  String get p17Purnimanta => 'पौर्णिमांत';

  @override
  String get p17KnowDeath => 'निधनाची तारीख माहीत आहे';

  @override
  String get p17KnowTithi => 'तिथी माहीत आहे';

  @override
  String get p17KnowNothing => 'तिथी माहीत नाही';

  @override
  String get p17DeathDate => 'निधनाची तारीख';

  @override
  String get p17DeathTime => 'निधनाची वेळ (ऐच्छिक)';

  @override
  String get p17DeathPlace => 'निधनाचे ठिकाण';

  @override
  String get p17PakshaLabel => 'पक्ष';

  @override
  String get p17TithiLabel => 'तिथी';

  @override
  String get p17MonthLabel => 'चांद्र महिना';

  @override
  String get p17Paksha_shukla => 'शुक्ल पक्ष';

  @override
  String get p17Paksha_krishna => 'कृष्ण पक्ष';

  @override
  String get p17Purnima => 'पौर्णिमा';

  @override
  String get p17Amavasya => 'अमावास्या';

  @override
  String get p17Tithi_1 => 'प्रतिपदा';

  @override
  String get p17Tithi_2 => 'द्वितीया';

  @override
  String get p17Tithi_3 => 'तृतीया';

  @override
  String get p17Tithi_4 => 'चतुर्थी';

  @override
  String get p17Tithi_5 => 'पंचमी';

  @override
  String get p17Tithi_6 => 'षष्ठी';

  @override
  String get p17Tithi_7 => 'सप्तमी';

  @override
  String get p17Tithi_8 => 'अष्टमी';

  @override
  String get p17Tithi_9 => 'नवमी';

  @override
  String get p17Tithi_10 => 'दशमी';

  @override
  String get p17Tithi_11 => 'एकादशी';

  @override
  String get p17Tithi_12 => 'द्वादशी';

  @override
  String get p17Tithi_13 => 'त्रयोदशी';

  @override
  String get p17Tithi_14 => 'चतुर्दशी';

  @override
  String get p17LunarMonth_chaitra => 'चैत्र';

  @override
  String get p17LunarMonth_vaishakha => 'वैशाख';

  @override
  String get p17LunarMonth_jyeshtha => 'ज्येष्ठ';

  @override
  String get p17LunarMonth_ashadha => 'आषाढ';

  @override
  String get p17LunarMonth_shravana => 'श्रावण';

  @override
  String get p17LunarMonth_bhadrapada => 'भाद्रपद';

  @override
  String get p17LunarMonth_ashwina => 'आश्विन';

  @override
  String get p17LunarMonth_kartika => 'कार्तिक';

  @override
  String get p17LunarMonth_margashirsha => 'मार्गशीर्ष';

  @override
  String get p17LunarMonth_pausha => 'पौष';

  @override
  String get p17LunarMonth_magha => 'माघ';

  @override
  String get p17LunarMonth_phalguna => 'फाल्गुन';

  @override
  String get p17Remind => 'आठवण पाठवा';

  @override
  String p17Observed(String month, String tithi, String paksha) {
    return 'श्राद्ध तिथी: $month महिना, $tithi, $paksha';
  }

  @override
  String get p17TithiUnknown =>
      'तिथी माहीत नसल्यास सर्वपित्री अमावास्येला श्राद्ध करता येते.';

  @override
  String get p17NextShraddha => 'पुढील श्राद्ध';

  @override
  String get p17PitruPaksha => 'पितृपक्षातील दिवस';

  @override
  String get p17SarvaPitru => 'सर्वपित्री अमावास्या';

  @override
  String p17Candidates(String dates) {
    return 'संभाव्य दिवस: $dates';
  }

  @override
  String get p17BookShraddha => 'श्राद्धासाठी पुरोहित बुक करा';

  @override
  String get p17Board => 'कौटुंबिक पंचांग आणि फलक';

  @override
  String get p17NoMembers =>
      'कौटुंबिक फलकासाठी आधी कुटुंबीयांची प्रोफाइल जोडा.';

  @override
  String get p17ConsentNeeded =>
      'या सदस्याची स्वतःची संमती मिळाल्यावर त्यांची माहिती येथे दिसेल.';

  @override
  String get p17Saturn => 'शनीची स्थिती';

  @override
  String get p17NextChange => 'पुढील बदल';

  @override
  String get p17NextVrat => 'पुढील व्रत';

  @override
  String get p17NextBirthday => 'पुढील तिथी वाढदिवस';

  @override
  String get p17FullReport => 'पूर्ण अहवाल उघडा';

  @override
  String get p17MemberSettings => 'व्रत, सण आणि शहर निवडा';

  @override
  String get p17Vrats => 'व्रते';

  @override
  String get p17ShowTithiBirthday => 'तिथीनुसार वाढदिवस दाखवा';

  @override
  String get p17Names => 'नक्षत्रानुसार बाळाची नावे';

  @override
  String get p17BabyProfile => 'बाळाची प्रोफाइल';

  @override
  String get p17AllNames => 'सर्व नावे';

  @override
  String get p17Boy => 'मुलगा';

  @override
  String get p17Girl => 'मुलगी';

  @override
  String get p17Unisex => 'दोघांसाठी';

  @override
  String get p17Syllable => 'सुरुवातीचे अक्षर';

  @override
  String get p17Syllables => 'परंपरेनुसार अक्षरे';

  @override
  String get p17SearchMeaning => 'नाव किंवा अर्थ शोधा';

  @override
  String p17NakshatraLine(String name, String pada) {
    return 'जन्म नक्षत्र: $name, चरण $pada';
  }

  @override
  String get p17Source => 'स्रोत';

  @override
  String get p17BookNaming => 'बारशासाठी पुरोहित बुक करा';

  @override
  String get p17SaveShortlist => 'निवडलेली नावे जतन करा';

  @override
  String get p17ShareShortlist => 'कुटुंबाशी दुव्याने शेअर करा';

  @override
  String get p17CopyLink => 'दुवा कॉपी करा';

  @override
  String get p17Shared => 'दुव्याने शेअर केलेली';

  @override
  String get p17Held => 'तपासणीसाठी थांबवले आहे';

  @override
  String p17TeleManas(String number) {
    return 'टेलि-मानस $number वर फोन करा';
  }

  @override
  String p17Emergency(String number) {
    return 'आपत्कालीन क्रमांक $number वर फोन करा';
  }

  @override
  String get p17SecondOpinion => 'दुसरे मत';

  @override
  String get p17SecondOpinionHelp =>
      'दुसऱ्या कोणी सांगितलेला दावा लिहा. प्रत्येक घटक तुमच्या कुंडलीत तपासला जाईल.';

  @override
  String get p17Claim => 'काय सांगितले गेले?';

  @override
  String get p17Check => 'कुंडलीत तपासा';

  @override
  String get p17Claim_present => 'कुंडलीत आहे';

  @override
  String get p17Claim_not_present => 'कुंडलीत नाही';

  @override
  String get p17Claim_depends => 'पद्धतीवर अवलंबून';

  @override
  String get p17Claim_not_checked => 'तपासले नाही';

  @override
  String get p17Strength_strong => 'प्रभावी';

  @override
  String get p17Strength_moderate => 'मध्यम';

  @override
  String get p17Strength_weak => 'सौम्य';

  @override
  String p17AskReview(String price) {
    return 'ज्योतिषाकडून तपासणी मागा ($price)';
  }

  @override
  String get p17ReviewAsked => 'तपासणी मागितली आहे.';

  @override
  String get p17ReviewDone => 'ज्योतिषाची तपासणी पूर्ण झाली आहे.';

  @override
  String get p17Diary => 'भविष्यवाणी नोंदवही';

  @override
  String get p17DiaryHelp =>
      'ही नोंदवही फक्त तुमची आहे. भविष्यवाणीचा काळ संपल्यावर काय झाले ते विचारले जाईल.';

  @override
  String get p17AddPrediction => 'भविष्यवाणी नोंदवा';

  @override
  String get p17SourceLabel => 'कोणी सांगितले?';

  @override
  String get p17Source_app => 'हे अ‍ॅप';

  @override
  String get p17Source_other => 'दुसरे ज्योतिषी';

  @override
  String get p17Source_self => 'मी स्वतः';

  @override
  String get p17TopicLabel => 'विषय';

  @override
  String get p17Topic_career => 'नोकरी आणि करिअर';

  @override
  String get p17Topic_business => 'व्यवसाय';

  @override
  String get p17Topic_money => 'पैसा';

  @override
  String get p17Topic_family => 'कुटुंब';

  @override
  String get p17Topic_health_routine => 'आरोग्य दिनक्रम';

  @override
  String get p17Topic_education => 'शिक्षण';

  @override
  String get p17Topic_property => 'मालमत्ता';

  @override
  String get p17Topic_other => 'इतर';

  @override
  String get p17PredictionText => 'काय सांगितले?';

  @override
  String get p17Window => 'कोणत्या काळात घडेल?';

  @override
  String get p17AggregateOptIn =>
      'नाव न जोडता एकत्रित आकडेवारीत ही नोंद वापरू द्या';

  @override
  String get p17AppRecord => 'या अ‍ॅपचे मार्गदर्शन तुमच्यासाठी कसे ठरले';

  @override
  String p17AppRecordLine(String yes, String partly, String no, String open) {
    return 'हो: $yes, अंशतः: $partly, नाही: $no, बाकी: $open';
  }

  @override
  String get p17DidItHappen => 'घडले का?';

  @override
  String get p17Outcome_yes => 'हो';

  @override
  String get p17Outcome_partly => 'अंशतः';

  @override
  String get p17Outcome_no => 'नाही';

  @override
  String p17NoteShraddha(String date) {
    return '$date रोजी श्राद्ध तिथी आहे.';
  }

  @override
  String p17NoteSarvaPitru(String date) {
    return '$date रोजी सर्वपित्री अमावास्या आहे.';
  }

  @override
  String p17NoteFamily(String date) {
    return '$date रोजी कुटुंबातील एक खास दिवस आहे.';
  }

  @override
  String get p17NotePrediction =>
      'एका भविष्यवाणीचा काळ संपला आहे. काय झाले ते नोंदवा.';

  @override
  String get p17SessionCredit => 'व्यक्तीसोबतच्या थेट सत्रांसाठी रक्कम';

  @override
  String get p17SessionCreditHelp =>
      'ही रक्कम फक्त ज्योतिषासोबतच्या थेट चॅट, व्हॉइस किंवा व्हिडिओ सत्रांसाठी वापरता येते; अहवाल, सदस्यता किंवा AI साठी नाही.';

  @override
  String get badContent => 'दिलेली माहिती तपासा.';

  @override
  String get careFirst =>
      'आत्ता याचा ज्योतिषीय तपास आम्ही करत नाही. कृपया विश्वासू व्यक्तीशी बोला किंवा Tele-MANAS 14416 वर फोन करा.';

  @override
  String get consentNeeded => 'या सदस्याची संमती आधी आवश्यक आहे.';

  @override
  String get notAvailable => 'ही सेवा सध्या उपलब्ध नाही.';

  @override
  String get tooMany => 'यापेक्षा अधिक जोडता येणार नाही. आधी एखादी नोंद काढा.';

  @override
  String get endedBy_introEnded => 'परिचय सत्राची वेळ संपल्याने सत्र संपले.';

  @override
  String get p17Counsellor => 'समुपदेशकांशी बोला';

  @override
  String get p17AnswerNote => 'टीप (ऐच्छिक)';

  @override
  String p17Dasha_maha(String planet) {
    return 'महादशा: $planet';
  }

  @override
  String p17Dasha_antar(String planet) {
    return 'अंतर्दशा: $planet';
  }

  @override
  String p17Dasha_pratyantar(String planet) {
    return 'प्रत्यंतर दशा: $planet';
  }

  @override
  String get p17Demand => 'येणारे मुहूर्त दिवस';

  @override
  String p17DemandLine(String count) {
    return 'तुमच्या जिल्ह्यांतील बुकिंग: $count';
  }

  @override
  String get p17SaveVideo => 'व्हिडिओ जतन करा';

  @override
  String p17TermsAcceptAstrologer(String hours) {
    return 'ज्योतिषी $hours तासांत भेट स्वीकारतील; नाहीतर पैसे परत मिळतील.';
  }

  @override
  String get bookingInPerson => 'प्रत्यक्ष भेटीतील सल्ला';

  @override
  String get serviceBooking => 'सेवा बुकिंग';

  @override
  String get sessionCredit => 'ज्योतिषाशी थेट संवादासाठी क्रेडिट';

  @override
  String get partnerNotAvailable =>
      'निवडलेल्या वेळी हे सेवा भागीदार उपलब्ध नाहीत. दुसरी वेळ किंवा दुसरे भागीदार निवडा.';

  @override
  String get modeNotOffered => 'हा विधी निवडलेल्या प्रकारे करता येत नाही.';

  @override
  String get bookingState =>
      'बुकिंगच्या सध्याच्या स्थितीत ही कृती करता येत नाही.';

  @override
  String get proofNeeded => 'विधी झाल्याचा फोटो किंवा व्हिडिओ अजून आलेला नाही.';

  @override
  String get proofBadFile =>
      'ही फाइल घेता येत नाही. JPG, PNG किंवा MP4 फाइल पाठवा.';

  @override
  String get cancelInBookings => 'ही बुकिंग ‘माझ्या बुकिंग’ पानावरून रद्द करा.';

  @override
  String get bookingOpen =>
      'खाते हटवण्यापूर्वी चालू बुकिंग पूर्ण करा किंवा रद्द करा.';

  @override
  String get partnerMoneyOwed =>
      'तुम्हाला देय रक्कम बाकी आहे. ती मिळाल्यानंतर खाते हटवता येईल.';

  @override
  String get introNotOffered => 'हे ज्योतिषी परिचय सत्र देत नाहीत.';

  @override
  String get introUsed => 'तुमचे परिचय सत्र वापरून झाले आहे.';

  @override
  String get notPartner => 'तुमची सेवा भागीदार नोंदणी अजून नाही.';

  @override
  String get astrologerApplicationNeeded => 'आधी ज्योतिषी म्हणून अर्ज भरा.';

  @override
  String get badRite => 'हा विधी सध्या निवडता येत नाही.';

  @override
  String get badTemple =>
      'पडताळणी झालेले अधिकारपत्र असलेले मंदिरच निवडता येते.';

  @override
  String get badArea => 'यादीतील जिल्हा आणि राज्य निवडा.';

  @override
  String get badTradition => 'यादीतील परंपरा निवडा.';

  @override
  String get badReferralCode => 'हा संदर्भ कोड सापडला नाही.';

  @override
  String get tooManyReferences => 'आणखी संदर्भ जोडता येणार नाहीत.';

  @override
  String get officeAddressNeeded =>
      'प्रत्यक्ष भेटीसाठी तुमचा कार्यालयाचा पत्ता लिहा.';

  @override
  String get partnerStatus => 'तुमच्या सेवा भागीदार अर्जाची स्थिती बदलली आहे.';

  @override
  String get web_join => 'सेवा भागीदार व्हा';

  @override
  String get web_joinIntro =>
      'ज्योतिषी, पुरोहित किंवा दोन्ही म्हणून नोंदणी करा. भारतातील कोणत्याही जिल्ह्यातून अर्ज करता येतो; एकच व्यक्ती दोन्ही भूमिका घेऊ शकते.';

  @override
  String get web_joinWho => 'कोण सामील होऊ शकतो';

  @override
  String get web_roleAstrologer => 'ज्योतिषी';

  @override
  String get web_rolePurohit => 'पुरोहित';

  @override
  String get web_joinWhoAstrologer =>
      'कुंडली पाहून मार्गदर्शन करणारे, जे चॅट, कॉल किंवा प्रत्यक्ष भेटीत सल्ला देतात.';

  @override
  String get web_joinWhoPurohit =>
      'घरी, मंदिरात किंवा ऑनलाइन संकल्पाने धार्मिक विधी करणारे.';

  @override
  String get web_joinBenefits => 'तुम्हाला काय मिळेल';

  @override
  String get web_benefitCustomers =>
      'तुमच्या परिसरातील ग्राहक अ‍ॅपमधून तुमच्यापर्यंत येतात.';

  @override
  String get web_benefitPayout => 'कमाई दर आठवड्याला बँक खात्यात दिली जाते.';

  @override
  String get web_benefitFixedRates =>
      'दर आधी प्रसिद्ध केलेले असतात; ते तुम्ही ठरवलेल्या मर्यादेत ठेवता.';

  @override
  String get web_benefitNoPressure =>
      'उपाय, रत्ने किंवा पूजा विकण्याचा कोणताही दबाव नाही.';

  @override
  String get web_joinCommission => 'प्लॅटफॉर्म कमिशन';

  @override
  String get web_commissionSession => 'चॅट आणि कॉल';

  @override
  String get web_commissionAppointment => 'ठरवलेल्या वेळेची भेट';

  @override
  String get web_commissionInPerson => 'प्रत्यक्ष भेट';

  @override
  String get web_commissionRite => 'धार्मिक विधी (दक्षिणेवर)';

  @override
  String get web_joinSteps => 'टप्पे';

  @override
  String get web_stepIdentity =>
      'सर्वांसाठी एकदाच: प्रोफाइल, भाषा, बँक किंवा UPI, PAN आणि करार.';

  @override
  String get web_stepTest => 'तीन कुंडल्यांवर कौशल्य चाचणी.';

  @override
  String get web_stepInterview => 'छोटी मुलाखत, त्यानंतर मंजुरी.';

  @override
  String get web_stepRites =>
      'तुम्ही करता ते विधी, दक्षिणा, परिसर आणि उपलब्ध वेळ भरा.';

  @override
  String get web_stepReferences =>
      'दोन संदर्भ द्या; आमचे कर्मचारी त्यांना फोन करतात.';

  @override
  String get web_joinChecks => 'आम्ही काय तपासतो';

  @override
  String get web_checkKyc => 'ओळख आणि बँक तपशील (KYC).';

  @override
  String get web_checkReferences => 'पुरोहितांचे संदर्भ.';

  @override
  String get web_checkTest => 'ज्योतिषांची कौशल्य चाचणी आणि मुलाखत.';

  @override
  String get web_checkTemple =>
      'मंदिराचे नाव दाखवण्यापूर्वी विश्वस्तांचे लेखी अधिकारपत्र.';

  @override
  String get web_joinAgreement => 'कराराचा सारांश';

  @override
  String get web_joinAgreementText =>
      'सेवा अ‍ॅपमधूनच दिली जाते. ग्राहकाचा फोन क्रमांक आणि पत्ता फक्त बुकिंग निश्चित झाल्यावर आणि गरजेपुरताच मिळतो. भीती दाखवणे, हमी देणे किंवा अ‍ॅपबाहेर पैसे मागणे चालत नाही.';

  @override
  String get web_joinFaq => 'नेहमीचे प्रश्न';

  @override
  String get web_faqBothQ => 'मी ज्योतिषी आणि पुरोहित दोन्ही असू शकतो का?';

  @override
  String get web_faqBothA =>
      'होय. ओळख तपासणी एकदाच होते; प्रत्येक भूमिकेची मंजुरी वेगळी मिळते.';

  @override
  String get web_faqResumeQ => 'अर्ज अर्धवट सोडला तर?';

  @override
  String get web_faqResumeA =>
      'भरलेली माहिती जतन होते; नंतर तिथूनच पुढे सुरू करता येते.';

  @override
  String get web_joinApply =>
      'अर्ज अ‍ॅपमध्ये भरा: मेनूमधील “सेवा भागीदार व्हा” निवडा.';

  @override
  String web_districtAstrologers(String district) {
    return '$district जिल्ह्यातील ज्योतिषी';
  }

  @override
  String web_districtPurohits(String district) {
    return '$district जिल्ह्यातील पुरोहित';
  }

  @override
  String get web_nearby => 'तुमच्या परिसरातील ज्योतिषी आणि पुरोहित';

  @override
  String get web_nearbyIntro =>
      'जिल्हा निवडा. येथे फक्त सार्वजनिक यादीस संमती दिलेले आणि तपासलेले भागीदार दिसतात; त्यांचा फोन क्रमांक किंवा पत्ता दिसत नाही.';

  @override
  String get web_nearbyNone => 'अजून कोणीही नाही.';

  @override
  String get web_comingSoon => 'या जिल्ह्यात ही सेवा लवकरच सुरू होईल.';

  @override
  String get web_badgeKyc => 'ओळख तपासली';

  @override
  String get web_badgeReferences => 'संदर्भ तपासले';

  @override
  String get web_badgeTest => 'चाचणी उत्तीर्ण';

  @override
  String get web_aiLabel => 'AI';

  @override
  String web_dakshinaFrom(String amount) {
    return 'दक्षिणा: ₹$amount';
  }

  @override
  String web_reviewsAvg(String rating, String count) {
    return 'मूल्यांकन: $rating ($count अभिप्राय)';
  }

  @override
  String get p17Month_chaitra => 'चैत्र';

  @override
  String get p17Month_vaishakha => 'वैशाख';

  @override
  String get p17Month_jyeshtha => 'ज्येष्ठ';

  @override
  String get p17Month_ashadha => 'आषाढ';

  @override
  String get p17Month_shravana => 'श्रावण';

  @override
  String get p17Month_bhadrapada => 'भाद्रपद';

  @override
  String get p17Month_ashwina => 'आश्विन';

  @override
  String get p17Month_kartika => 'कार्तिक';

  @override
  String get p17Month_margashirsha => 'मार्गशीर्ष';

  @override
  String get p17Month_pausha => 'पौष';

  @override
  String get p17Month_magha => 'माघ';

  @override
  String get p17Month_phalguna => 'फाल्गुन';

  @override
  String get p17Note_two_days =>
      'ही तिथी दोन दिवसांच्या अपराह्ण काळात येते. जास्त काळ व्यापणारा दिवस निवडला आहे.';

  @override
  String get p17Note_no_day =>
      'ही तिथी कोणत्याही दिवसाच्या ठरलेल्या वेळी येत नाही. दोन्ही संभाव्य दिवस दाखवले आहेत; कुटुंबाच्या परंपरेनुसार निवडा.';

  @override
  String get p17Note_adhik_month =>
      'या वर्षी अधिक महिना आहे. श्राद्ध निज महिन्यात धरले आहे.';

  @override
  String get p17Note_adhik_kept =>
      'या वर्षी अधिक महिना आहे. धर्मसिंधूनुसार हे श्राद्ध अधिक महिन्यातच धरले आहे.';

  @override
  String get p17Note_sarva_pitru_tithi =>
      'पौर्णिमा किंवा चतुर्दशी तिथीचे पितृपक्षातील श्राद्ध सर्वपित्री अमावास्येला धरले आहे. तुमच्या घरची प्रथा वेगळी असल्यास ती पाळा.';

  @override
  String get p17Note_kshaya_month =>
      'या वर्षी क्षय महिना आहे. कृपया तुमच्या पंचांगातूनही दिवस तपासा.';

  @override
  String get p17Note_time_unknown =>
      'निधनाची वेळ दिलेली नाही, म्हणून दुपारच्या वेळची तिथी धरली आहे.';

  @override
  String get p17Saturn_sade_sati => 'साडेसाती';

  @override
  String get p17Saturn_ashtama_shani => 'अष्टम शनी';

  @override
  String p17DashaChange(String planet) {
    return '$planet अंतर्दशा सुरू';
  }

  @override
  String get p17TithiBirthday => 'तिथीनुसार वाढदिवस';

  @override
  String get p17Shraddha_next => 'वार्षिक श्राद्ध';

  @override
  String get p17Shraddha_pitru_paksha => 'पितृपक्षातील श्राद्ध';

  @override
  String get p17Shraddha_sarva_pitru => 'सर्वपित्री अमावास्या';

  @override
  String get p17NamesTimeNeeded => 'नक्षत्र निश्चित करण्यासाठी जन्मवेळ लागेल.';

  @override
  String get p17NamesPadaUnknown =>
      'जन्मवेळ अंदाजे असल्याने या नक्षत्राच्या चारही चरणांची आद्याक्षरे दाखवली आहेत.';

  @override
  String get p17NamesNone =>
      'या आद्याक्षराची नावे यादीत अजून नाहीत. कुटुंबाच्या परंपरेनुसार जवळचे अक्षर घेता येते.';

  @override
  String get p17CareTitle => 'तुम्ही एकटे नाही';

  @override
  String get p17CareText =>
      'तुम्ही सध्या खूप कठीण काळातून जात आहात असे वाटते. तुमच्या विश्वासातल्या व्यक्तीशी आजच बोला. Tele-MANAS 14416 वर मोफत, गोपनीय मदत मिळते. तातडीचा धोका असल्यास 112 वर फोन करा.';

  @override
  String get p17CareAstrologer =>
      'ग्राहक कठीण मनःस्थितीत असू शकतात. शांतपणे आणि काळजीने उत्तर द्या, उपाय विकू नका आणि स्क्रीनवरील मदत कार्ड (14416) पाहायला सांगा.';

  @override
  String get p17SafetyNote =>
      'अ‍ॅपबाहेर कोणालाही पैसे देऊ नका. उपाय विकत घेण्यासाठी दबाव आल्यास तक्रार नोंदवा.';

  @override
  String get p17So_present_mangal =>
      'तुमच्या पत्रिकेत मंगळ दोषाची स्थिती आहे: मंगळ ठरलेल्या स्थानांपैकी एका स्थानी आहे. ही विवाहातील स्वभावाचा समतोल सांभाळण्याची बाब आहे, कोणत्याही घटनेची निश्चिती नाही.';

  @override
  String get p17So_depends_mangal =>
      'मंगळाची स्थिती आहे पण तिचा भंग करणारे योगही आहेत, किंवा जन्मवेळेवर निकाल अवलंबून आहे. म्हणून हे मानण्याच्या पद्धतीवर अवलंबून आहे.';

  @override
  String get p17So_absent_mangal =>
      'तपासलेल्या स्थानांवरून तुमच्या पत्रिकेत मंगळ दोष आढळत नाही.';

  @override
  String get p17So_present_kalsarpa =>
      'सातही ग्रह राहू-केतूच्या एका बाजूला आहेत. कालसर्प ही उत्तरकालीन कल्पना आहे आणि ती कोणत्याही वाईट घटनेची निश्चिती देत नाही.';

  @override
  String get p17So_depends_kalsarpa =>
      'एक-दोन ग्रह बाहेर आहेत किंवा निकाल जन्मवेळेवर अवलंबून आहे. काही पद्धती याला अंशतः कालसर्प म्हणतात, काही मानत नाहीत.';

  @override
  String get p17So_absent_kalsarpa => 'तुमच्या पत्रिकेत कालसर्प योग आढळत नाही.';

  @override
  String p17So_present_saturn(String name, String start, String end) {
    return 'सध्या $name सुरू आहे ($start ते $end). हा संयम आणि नियमित कामाचा काळ मानला जातो; त्यात प्रगतीही होऊ शकते.';
  }

  @override
  String get p17So_depends_saturn =>
      'चंद्र रास जन्मवेळेवर अवलंबून असल्याने हे निश्चित सांगता येत नाही.';

  @override
  String p17So_absent_saturn(String name) {
    return 'सध्या तुमच्यावर $name सुरू नाही.';
  }

  @override
  String p17So_present_yoga(String name) {
    return 'तुमच्या पत्रिकेत $name योग आहे. त्याचे फळ संबंधित ग्रहांच्या बळावर आणि तुमच्या प्रयत्नांवर अवलंबून असते.';
  }

  @override
  String p17So_depends_yoga(String name) {
    return '$name योगाची अट अंशतः पूर्ण होते, तो भंग होतो, किंवा जन्मवेळेवर अवलंबून आहे.';
  }

  @override
  String p17So_absent_yoga(String name) {
    return 'तुमच्या पत्रिकेत $name योग आढळत नाही.';
  }

  @override
  String p17So_present_dasha(String name, String year, String periods) {
    return '$year मध्ये तुमची $name महादशा किंवा अंतर्दशा चालू आहे ($periods). दशा विषय पुढे आणते; निकाल ठरलेला नसतो.';
  }

  @override
  String p17So_absent_dasha(String name, String year) {
    return '$year मध्ये $name महादशा किंवा अंतर्दशा चालू नाही.';
  }

  @override
  String get p17So_depends_dasha =>
      'जन्मवेळ माहीत नसल्याने दशा निश्चित सांगता येत नाही.';

  @override
  String p17So_present_house(String name, String house) {
    return 'लग्नापासून मोजल्यास $name $houseव्या स्थानात आहे.';
  }

  @override
  String p17So_depends_house(String name, String house) {
    return '$name लग्नापासून $houseव्या स्थानात नाही, पण चंद्रापासून किंवा भावचलितात तसे दिसते, किंवा जन्मवेळेवर अवलंबून आहे.';
  }

  @override
  String p17So_absent_house(String name, String house) {
    return '$name $houseव्या स्थानात नाही.';
  }

  @override
  String get p17So_not_checked =>
      'हा भाग आम्ही तपासला नाही: त्यात गणनेने तपासता येईल असा कोणताही घटक ओळखता आला नाही. अंदाज लावलेला नाही.';

  @override
  String get p17So_remedy =>
      'खर्चिक उपाय करणे आवश्यक नाही. प्रत्येक घटकाखाली दिलेल्या मोफत सवयी तुम्ही आधी करून पाहू शकता.';

  @override
  String get p17So_remedy_plain => 'खर्चिक उपाय करणे आवश्यक नाही.';

  @override
  String get p17So_method =>
      'हे तुमच्या पत्रिकेच्या गणनेवर आधारित आहे. पद्धतीनुसार मतभेद असू शकतात, आणि कोणतेही फळ निश्चित नसते.';

  @override
  String get p17So_practice1 =>
      'रोज थोडा वेळ शांत बसून दिवसाचे एक छोटे काम ठरवून पूर्ण करा.';

  @override
  String get p17So_practice2 =>
      'आठवड्यातून एकदा वेळ किंवा श्रम देऊन कोणाला तरी मदत करा.';

  @override
  String get p17Cite_mangal => 'उत्तरकालीन मुहूर्त ग्रंथांची परंपरा';

  @override
  String get p17Cite_kalsarpa =>
      'उत्तरकालीन परंपरा; प्राचीन होरा ग्रंथांत नाही';

  @override
  String get p17Cite_saturn => 'गोचर विचार (फलदीपिका अ. २६)';

  @override
  String get p17Cite_dasha =>
      'बृहत् पाराशर होराशास्त्र, विंशोत्तरी दशा (अ. ४६)';

  @override
  String get p17Cite_house => 'बृहत् पाराशर होराशास्त्र, भावविचार (अ. ७)';

  @override
  String get tabSummary => 'सारांश';

  @override
  String get tabChart => 'कुंडली व ग्रह';

  @override
  String get tabDasha => 'दशा व गोचर';

  @override
  String get tabGuidance => 'मार्गदर्शन';

  @override
  String get cardMore => 'सविस्तर मार्गदर्शन';

  @override
  String get cardLess => 'कमी दाखवा';

  @override
  String get fixHighlighted => 'कृपया खूण केलेली माहिती तपासा.';

  @override
  String get discardTitle => 'बदल सोडून द्यायचे?';

  @override
  String get discardMessage => 'तुम्ही केलेले बदल जतन झालेले नाहीत.';

  @override
  String get discard => 'सोडून द्या';

  @override
  String stepOf(String step, String total) {
    return 'पायरी $step / $total';
  }

  @override
  String stepOptional(String step, String total) {
    return 'पायरी $step / $total · सर्व माहिती ऐच्छिक';
  }

  @override
  String get pickTime => 'वेळ निवडा';

  @override
  String get questionTooShort => 'किमान ३ अक्षरे लिहा.';

  @override
  String get enterName => 'नाव लिहा.';

  @override
  String get incomeErrAmount => '० किंवा त्याहून मोठी रक्कम लिहा.';

  @override
  String get incomeErrReturn => '-१०० ते १०० मधील संख्या लिहा.';

  @override
  String get incomeErrShare => '० ते १०० मधील संख्या लिहा.';

  @override
  String get incomeErrMonths => '१ ते १२० महिने लिहा.';

  @override
  String get incomeErrMonth => 'महिना निवडा.';

  @override
  String get incomeErrEnd => 'सुरुवातीनंतरचा महिना निवडा.';

  @override
  String get progressSafeToLeave =>
      'हे पान बंद केले तरी चालेल. कुंडली “माझ्या कुंडल्या” मध्ये दिसेल.';

  @override
  String get progressSlow => 'नेहमीपेक्षा जास्त वेळ लागत आहे.';

  @override
  String get homeFamily => 'कुटुंब आणि सेवा';

  @override
  String get homeBuy => 'बुकिंग आणि खरेदी';

  @override
  String get menuKundli => 'कुंडली आणि जुळणी';

  @override
  String get menuDays => 'मुहूर्त, सण आणि वास्तू';

  @override
  String get menuFamily => 'कुटुंब';

  @override
  String get menuExperts => 'पूजा आणि तज्ज्ञ';

  @override
  String get menuShop => 'अहवाल, योजना आणि खरेदी';

  @override
  String get menuMine => 'माझे';

  @override
  String get menuAccount => 'खाते';

  @override
  String get menuPreferences => 'पसंती';

  @override
  String get menuPartners => 'ज्योतिषी आणि भागीदारांसाठी';

  @override
  String get menuHelp => 'मदत आणि गोपनीयता';

  @override
  String get uiChooseRite => 'पूजा निवडा';

  @override
  String get uiAddMember => 'कुटुंबातील सदस्य जोडा';

  @override
  String get uiAddProfile => 'प्रोफाइल जोडा';

  @override
  String get uiSearchRites => 'पूजा किंवा विधी शोधा';

  @override
  String get uiNoRites => 'या शोधाशी जुळणारी पूजा किंवा विधी नाही.';

  @override
  String get uiRequired => 'ही माहिती भरा.';

  @override
  String get uiChooseOne => 'एक पर्याय निवडा.';

  @override
  String get uiStepPlace => 'कसे आणि कुठे';

  @override
  String get uiStepWhen => 'दिवस आणि वेळ';

  @override
  String get uiStepDetails => 'तुमची माहिती';

  @override
  String get uiClear => 'पुसा';

  @override
  String uiFiltersActive(String count) {
    return 'गाळणी ($count)';
  }

  @override
  String get uiClearAll => 'सर्व काढा';

  @override
  String get uiShowResults => 'निकाल पाहा';

  @override
  String uiSelected(String count) {
    return 'निवडलेली नावे: $count';
  }

  @override
  String get uiRemoveShortlist => 'ही निवड यादी काढायची का?';

  @override
  String get uiRemovePrediction => 'ही भविष्यवाणी नोंदवहीतून काढायची का?';

  @override
  String get uiEditAncestor => 'पूर्वजाची माहिती बदला';

  @override
  String get uiPickTime => 'वेळ निवडा';

  @override
  String get uiCopyToAll => 'पहिल्या भरलेल्या दिवसाची वेळ सर्व दिवसांना लावा';

  @override
  String get uiNotPartner =>
      'तुम्ही अजून सेवा भागीदार म्हणून सामील झालेले नाही.';

  @override
  String get changePlace => 'ठिकाण बदला';

  @override
  String get nextFestival => 'पुढील सण';

  @override
  String festivalsOfYear(String year) {
    return '$yearचे सण पाहा';
  }

  @override
  String get birthPlaceShort => 'जन्मस्थान';

  @override
  String get chooseAmPm => 'AM की PM ते निवडा.';

  @override
  String get matchFrom => 'तपशील कुठून घ्यायचे';

  @override
  String showAllDays(String count) {
    return 'सर्व $count दिवस दाखवा';
  }

  @override
  String codeSentTo(String who) {
    return '$who वर कोड पाठवला आहे.';
  }

  @override
  String get changeEmail => 'ईमेल बदला';

  @override
  String get changeNumber => 'नंबर बदला';

  @override
  String get resendCode => 'कोड पुन्हा पाठवा';

  @override
  String resendCodeIn(String seconds) {
    return '$seconds सेकंदांनी कोड पुन्हा पाठवता येईल';
  }

  @override
  String get tooShort => 'किमान ३ अक्षरे लिहा.';

  @override
  String get vastuBadYear =>
      'वर्ष १७०० ते २२०० मधील पूर्ण अंक लिहा, किंवा रिकामे ठेवा.';

  @override
  String get vastuBadFloor =>
      'मजला -५ ते १०० मधील पूर्ण अंकात लिहा, किंवा रिकामे ठेवा.';

  @override
  String get vastuMore => 'आणखी पर्याय';

  @override
  String get vastuDrawFirst =>
      'आधी नकाशा काढा. घराची बाह्य रेषा काढल्यावर इथे निरीक्षण दिसेल.';

  @override
  String get vastuGoToPlan => 'नकाशा काढा';

  @override
  String get vastuPropertyGone => 'ही जागा सापडली नाही. ती काढून टाकली असेल.';

  @override
  String get vastuAllProperties => 'सर्व जागा पाहा';

  @override
  String get vastuFindExpert => 'ज्योतिषी शोधा';

  @override
  String get signInAgain =>
      'तुमचे साइन-इन संपले आहे. कृपया पुन्हा साइन इन करा.';
}
