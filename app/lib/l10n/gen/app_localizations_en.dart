// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for English (`en`).
class AppLocalizationsEn extends AppLocalizations {
  AppLocalizationsEn([String locale = 'en']) : super(locale);

  @override
  String get appName => 'Kundli';

  @override
  String get promise =>
      'Your kundli, in your language, with clear guidance for action';

  @override
  String get createKundli => 'Create free kundli';

  @override
  String get myKundlis => 'My kundlis';

  @override
  String get home => 'Home';

  @override
  String get panchang => 'Panchang';

  @override
  String get settings => 'Settings';

  @override
  String get language => 'Language';

  @override
  String get todayPanchang => 'Today\'s panchang';

  @override
  String get noKundlis => 'No kundli yet.';

  @override
  String get offline => 'No connection. Please try again.';

  @override
  String get somethingWrong => 'Something did not work. Please try again.';

  @override
  String get retry => 'Try again';

  @override
  String get next => 'Next';

  @override
  String get back => 'Back';

  @override
  String get cancel => 'Cancel';

  @override
  String get open => 'Open';

  @override
  String get remove => 'Remove';

  @override
  String get stepBirth => 'Birth details';

  @override
  String get stepWork => 'Work and daily life';

  @override
  String get stepQuestions => 'Your questions';

  @override
  String get stepGenerate => 'Language and consent';

  @override
  String get fullName => 'Full name';

  @override
  String get gender => 'Gender (optional)';

  @override
  String get male => 'Male';

  @override
  String get female => 'Female';

  @override
  String get preferNot => 'Prefer not to say';

  @override
  String get birthDate => 'Date of birth (day/month/year)';

  @override
  String get birthTime => 'Time of birth (hour:minute)';

  @override
  String get timeAccuracy => 'How accurate is the time?';

  @override
  String get accExact => 'Exact';

  @override
  String get accApprox => 'Approximately (±15 min)';

  @override
  String get accUnknown => 'I don\'t know';

  @override
  String get birthPlace => 'Place of birth (city, town or village)';

  @override
  String get placeHint => 'Type at least two letters';

  @override
  String get placeNotFound => 'Place not found. Try a nearby town.';

  @override
  String get timezone => 'Time zone';

  @override
  String get timeStandardAsk => 'Which time standard was used for this birth?';

  @override
  String get std_ist => 'Indian Standard Time';

  @override
  String get std_war_time => 'War time (+1 hour)';

  @override
  String get std_bombay_time => 'Bombay Time';

  @override
  String get std_calcutta_time => 'Calcutta Time';

  @override
  String get std_madras_time => 'Madras Time';

  @override
  String get std_local_mean_time => 'Local mean time';

  @override
  String get std_civil => 'Time before the clock change';

  @override
  String get std_civil_after_change => 'Time after the clock change';

  @override
  String yourLagna(String sign, String degree) {
    return 'Your lagna is $sign ($degree°)';
  }

  @override
  String get timeUnknownNote =>
      'The birth time is not known. So all houses are counted from the Moon sign, and no lagna, navamsa or dashamsha chart is shown. The nakshatra pada is worked out for 12 noon and is approximate. Dasha needs the birth time, so no current dasha and no dasha dates are given.';

  @override
  String timeUnknownDiffers(String items) {
    return 'On your birth day these change with the hour: $items.';
  }

  @override
  String get strengthNeedsTime =>
      'Shadbala and the strong or to-nurture verdicts of the planets depend on the birth time, so they are not given.';

  @override
  String get lagnaPoint => 'ascendant';

  @override
  String timeApproxDiffers(String items) {
    return 'Your birth time is approximate. 15 minutes earlier or later, these change: $items. Please check the time once.';
  }

  @override
  String get sens_lagna => 'lagna sign';

  @override
  String get sens_d9_lagna => 'navamsa (D9) lagna';

  @override
  String get sens_d10_lagna => 'dashamsha (D10) lagna';

  @override
  String get sens_moon_sign => 'Moon sign';

  @override
  String get sens_nakshatra => 'nakshatra';

  @override
  String get sens_pada => 'nakshatra pada';

  @override
  String get sens_dasha => 'dasha dates';

  @override
  String get checkTime =>
      'Your lagna is close to a sign border. A small time difference changes it. Please check the birth time once.';

  @override
  String get whyWork =>
      'Your kundli shows possibilities; your daily work decides results. This helps us give practical guidance.';

  @override
  String get mainActivity => 'Current main activity';

  @override
  String get job_government => 'Job - government';

  @override
  String get job_private => 'Job - private';

  @override
  String get business => 'Business';

  @override
  String get farming => 'Farming';

  @override
  String get profession => 'Profession (doctor, lawyer, etc.)';

  @override
  String get student => 'Student';

  @override
  String get homemaker => 'Homemaker';

  @override
  String get retired => 'Retired';

  @override
  String get looking => 'Looking for work';

  @override
  String get other => 'Other';

  @override
  String get jobTitle => 'Field or job title (optional)';

  @override
  String hoursPerDay(String n) {
    return 'Working hours per day: $n';
  }

  @override
  String daysPerWeek(String n) {
    return 'Days per week: $n';
  }

  @override
  String workExperience(String n) {
    return 'Years of experience in this work: $n';
  }

  @override
  String get incomeTitle => 'Income planning calculator';

  @override
  String get incomeOwn =>
      'This is arithmetic on your own numbers only; it is not a prediction, and no return is taken from the chart.';

  @override
  String get incomeAdvice =>
      'This is not financial or investment advice; an advisory business needs registration with the regulator.';

  @override
  String get incomeCapital => 'Starting capital';

  @override
  String get incomeReturn => 'Your average monthly return, %';

  @override
  String get incomeReinvest => 'Share of profit reinvested, %';

  @override
  String get incomeTopup => 'Monthly top-up';

  @override
  String get incomeMonths => 'Months';

  @override
  String get incomeSpans => 'A different return for a period (optional)';

  @override
  String get incomeAddSpan => 'Add a period';

  @override
  String get incomeFrom => 'From month';

  @override
  String get incomeTo => 'Up to month';

  @override
  String get incomeCalculate => 'Calculate';

  @override
  String get incomeCheck =>
      'Check the numbers: fill every box with a valid value.';

  @override
  String get incomeMonth => 'Month';

  @override
  String get incomeOpening => 'Opening';

  @override
  String get incomeProfit => 'Profit or loss';

  @override
  String get incomeTaken => 'Taken out';

  @override
  String get incomeClosing => 'Closing';

  @override
  String incomeTotals(String closing, String taken, String added) {
    return 'Left at the end: $closing · taken out: $taken · added: $added';
  }

  @override
  String get responsibilities => 'Main responsibilities (optional)';

  @override
  String get otherActivities => 'Other regular activities';

  @override
  String get side_business => 'Side business';

  @override
  String get study => 'Study / learning';

  @override
  String get social_work => 'Social work';

  @override
  String get sports => 'Sports / fitness';

  @override
  String get arts => 'Arts';

  @override
  String get spiritual => 'Spiritual practice';

  @override
  String get family_care => 'Caring for family';

  @override
  String get goals => 'Current goals';

  @override
  String get goal_career => 'Career growth';

  @override
  String get goal_skill => 'New skill';

  @override
  String get goal_business => 'Business start';

  @override
  String get goal_finance => 'Financial stability';

  @override
  String get goal_education => 'Education';

  @override
  String get goal_fitness => 'Health and fitness';

  @override
  String get goal_family => 'Family harmony';

  @override
  String get goal_peace => 'Inner peace';

  @override
  String get goalsText => 'More about your goals (optional)';

  @override
  String get wakeTime => 'Wake-up time (optional)';

  @override
  String get exercise => 'Exercise / yoga habit';

  @override
  String get meditation => 'Meditation habit';

  @override
  String get habit_none => 'None';

  @override
  String get habit_sometimes => 'Sometimes';

  @override
  String get habit_daily => 'Daily';

  @override
  String get questionsHelp =>
      'Each question gets its own detailed section in your kundli.';

  @override
  String get addQuestion => 'Add a question';

  @override
  String get yourQuestion => 'Your question (up to 300 characters)';

  @override
  String get examples => 'Examples (tap to use)';

  @override
  String get cat_career => 'Career';

  @override
  String get cat_money => 'Money';

  @override
  String get cat_education => 'Education';

  @override
  String get cat_family => 'Family';

  @override
  String get cat_marriage => 'Marriage';

  @override
  String get cat_health_lifestyle => 'Health and lifestyle';

  @override
  String get cat_business => 'Business';

  @override
  String get cat_other => 'Other';

  @override
  String get ex1 => 'What should I do to grow at work?';

  @override
  String get ex2 => 'How can my savings grow?';

  @override
  String get ex3 => 'When is a good time for further study?';

  @override
  String get ex4 => 'How can I keep a happy home?';

  @override
  String get ex5 => 'How should I prepare for marriage?';

  @override
  String get ex6 => 'When should I start a new business?';

  @override
  String get reportLanguage => 'Report language';

  @override
  String get consentAge => 'I am 18 or older.';

  @override
  String get consentStore =>
      'I agree to the privacy notice for storing my details to prepare the kundli.';

  @override
  String get consentImprove =>
      'Use my anonymised data to improve the service (optional).';

  @override
  String get privacyNotice => 'Privacy notice';

  @override
  String get disclaimer =>
      'Guidance for self-reflection and action; not medical, legal or financial advice.';

  @override
  String get generate => 'Generate my kundli';

  @override
  String get required => 'This is required.';

  @override
  String get badDate => 'Enter a real date (day/month/year), not after today.';

  @override
  String get badTime => 'Enter a real time (for example 07:45).';

  @override
  String get needConsent => 'We need your consent to save these details.';

  @override
  String get date_out_of_range =>
      'We can calculate births from 1850 to 2149 only.';

  @override
  String get reportDateRange =>
      'The report date must be after the birth, between 1900 and 2100, and within 120 years of the birth.';

  @override
  String get reportDate => 'Report for which date? (optional)';

  @override
  String get today => 'Today';

  @override
  String get rateLimited => 'Too many attempts. Please try again later.';

  @override
  String get stage1 => 'Calculating positions';

  @override
  String get stage2 => 'Studying strengths';

  @override
  String get stage3 => 'Writing your analysis';

  @override
  String get stage4 => 'Preparing PDF';

  @override
  String eta(String seconds) {
    return 'Estimated time: $seconds seconds';
  }

  @override
  String get analysisSoon => 'Your detailed analysis will be ready shortly.';

  @override
  String get chartSection => 'Charts';

  @override
  String get analysisSection => 'Your analysis';

  @override
  String get downloadPdf => 'Download PDF';

  @override
  String get darkPdf => 'Dark PDF';

  @override
  String get lagnaChart => 'Lagna chart';

  @override
  String get moonChart => 'Moon chart';

  @override
  String get d9Chart => 'Navamsa (D9)';

  @override
  String get d10Chart => 'Dashamsa (D10)';

  @override
  String get northIndian => 'North Indian';

  @override
  String get southIndian => 'South Indian';

  @override
  String get markers => '(R) retrograde, (C) combust, (+) exalted';

  @override
  String get markRetro => 'R';

  @override
  String get markCombust => 'C';

  @override
  String get markExalted => '+';

  @override
  String get planetTable => 'Planet table';

  @override
  String get colPlanet => 'Planet';

  @override
  String get colSign => 'Sign and degree';

  @override
  String get colNakshatra => 'Nakshatra-pada';

  @override
  String get colHouse => 'House';

  @override
  String get colRules => 'Rules';

  @override
  String get colDignity => 'Dignity';

  @override
  String get colStrength => 'Strength';

  @override
  String get strong => 'Strong';

  @override
  String get toNurture => 'To nurture';

  @override
  String get savChart => 'Sarvashtakavarga points';

  @override
  String get total => 'Total';

  @override
  String get legendStrong => '30 or more: strength';

  @override
  String get legendMid => '25 to 29: give attention';

  @override
  String get legendLow => 'Below 25: plan for it';

  @override
  String get shadbalaTitle => 'Shadbala (ratio to required)';

  @override
  String get houseScores => 'House scores';

  @override
  String get points => 'points';

  @override
  String get yogasTitle => 'Yogas present';

  @override
  String get dashaTimeline => 'Dasha timeline, next 10 years';

  @override
  String get pratyantarList => 'Pratyantar periods, next 12 months';

  @override
  String get currentPeriod => 'Current period';

  @override
  String get transitsTitle => 'Planets today and in the coming months';

  @override
  String get fromLagna => 'From lagna';

  @override
  String get fromMoon => 'From Moon';

  @override
  String get colMotion => 'Motion';

  @override
  String get colBindus => 'Bindus';

  @override
  String get colHits => 'Natal points touched';

  @override
  String get focusScores => 'Why these planets matter now';

  @override
  String get score => 'Score';

  @override
  String get focusScoresAstrologer => 'Focus-planet scores (astrologer only)';

  @override
  String get strengthFactorsAstrologer =>
      'Planet strength factors (astrologer view)';

  @override
  String get scoreFrom => 'Made up of';

  @override
  String get score_dasha_mahadasha => 'Mahadasha lord';

  @override
  String get score_dasha_antardasha => 'Antardasha lord';

  @override
  String get score_dasha_pratyantar => 'Pratyantar dasha lord';

  @override
  String get score_dasha_antardasha_coming => 'lord of a coming Antardasha';

  @override
  String get score_natal_hit => 'natal points touched';

  @override
  String get score_double_transit => 'double transit';

  @override
  String get score_bindus_high => 'high bindus';

  @override
  String get score_bindus_low => 'low bindus';

  @override
  String get score_natal_yoga => 'natal yoga';

  @override
  String get score_lagna_lord => 'lagna lord';

  @override
  String get score_slow_planet => 'slow planet';

  @override
  String get hitConjunct => 'joined';

  @override
  String get hitAspect => 'aspect';

  @override
  String get periodContinues => 'continues';

  @override
  String get houseScoreKey =>
      'The /10 is not the bindus alone: it also weighs the house lord\'s dignity, placement, strength and Navamsha, and the planets in or aspecting the house.';

  @override
  String get houseScoreKeyNoTime =>
      'The /10 is not the bindus alone: it also weighs the house lord\'s dignity and placement, and the planets in or aspecting the house.';

  @override
  String get saturnNote_sade_sati =>
      'A Sade Sati phase: a time for patience and planning.';

  @override
  String get saturnNote_ashtama_shani =>
      'An Ashtama Shani phase: a time for preparation and discipline.';

  @override
  String get birthDetails => 'Birth details';

  @override
  String get currentDasha => 'Current dasha';

  @override
  String get generatedOn => 'Report date';

  @override
  String kundliOf(String name) {
    return 'Kundli of $name';
  }

  @override
  String get page => 'Page';

  @override
  String get shortDisclaimer => 'For guidance; not professional advice.';

  @override
  String get premium => 'Premium';

  @override
  String get largerText => 'Larger text';

  @override
  String get theme => 'Theme';

  @override
  String get darkTheme => 'Dark';

  @override
  String get lightTheme => 'Light';

  @override
  String get signIn => 'Sign in with email';

  @override
  String get email => 'Email';

  @override
  String get sendCode => 'Send code';

  @override
  String get code => '6-digit code';

  @override
  String get verify => 'Verify';

  @override
  String get signedIn => 'You are signed in.';

  @override
  String get guestNote =>
      'Guest kundlis are removed from the server after 7 days.';

  @override
  String get deleteData => 'Delete my data';

  @override
  String get deleteConfirm => 'Delete all profiles and reports for good?';

  @override
  String get deleted => 'All your data has been deleted.';

  @override
  String privacyBody(String email) {
    return 'We store your name, birth details, work details, questions and report, only to prepare your kundli and show it again.\n\nIf you use Vastu, the address, the place\'s coordinates, the floor plans and their images are stored too.\n\nBirth details and questions are encrypted. Guest data is deleted after 7 days. Account data stays until you delete it.\n\nWhen the report text is written by an AI service (Anthropic\'s Claude), it receives the calculated data, your gender if given, your work, responsibilities, routine and goals, and the questions you typed. Your name is not sent. Names, birth date, time and place, phone numbers and email addresses in what you typed are removed automatically before sending; this is not perfect, so please do not write them there.\n\nThe privacy centre in Settings deletes everything: a guest\'s data at once, a signed-in account after a waiting period in which you can cancel.\n\nSome records, such as invoices and the money ledger, are kept without your personal details. Backups expire within 14 days.\n\nA kundli file you upload, the signs you enter from it and their explanation are stored encrypted. The file is used only to show and explain it to you (the text of a PDF is read on our server to fill in the birth details form); it is not sent to any outside service. You can delete it at any time from the list on the upload page; deleting your account or erasing your stored data removes it too.\n\nContact: $email';
  }

  @override
  String get dataCredits =>
      'Places: GeoNames (CC BY 4.0). Time-zone boundaries: OpenStreetMap contributors (ODbL). Ephemeris: NASA JPL DE440.';

  @override
  String get tapPlanet => 'Tap a planet to learn about it';

  @override
  String get about_sun => 'The Sun stands for confidence and leadership.';

  @override
  String get about_moon => 'The Moon stands for the mind and feelings.';

  @override
  String get about_mars => 'Mars stands for courage and action.';

  @override
  String get about_mercury => 'Mercury stands for intellect and communication.';

  @override
  String get about_jupiter => 'Jupiter stands for wisdom and growth.';

  @override
  String get about_venus => 'Venus stands for relationships and art.';

  @override
  String get about_saturn => 'Saturn stands for discipline and perseverance.';

  @override
  String get about_rahu => 'Rahu stands for new and unusual paths.';

  @override
  String get about_ketu => 'Ketu stands for reflection and simplicity.';

  @override
  String get badCode => 'The code is wrong or has expired.';

  @override
  String get tooManyQuestions => 'You can ask at most 5 questions.';

  @override
  String get pickDate => 'Pick from calendar';

  @override
  String get day => 'Day';

  @override
  String get month => 'Month';

  @override
  String get year => 'Year';

  @override
  String get hour => 'Hour';

  @override
  String get minute => 'Minute';

  @override
  String get am => 'AM';

  @override
  String get pm => 'PM';

  @override
  String get use24h => '24-hour clock';

  @override
  String get savedPeople => 'Saved people';

  @override
  String get fillFrom => 'Fill from a saved person';

  @override
  String get newForPerson => 'New kundli for this person';

  @override
  String get status_queued => 'Analysis in progress';

  @override
  String get status_delayed => 'Analysis delayed';

  @override
  String get status_ready => 'Ready';

  @override
  String get panchangPlace => 'Panchang place';

  @override
  String get sunrise => 'Sunrise';

  @override
  String get sunset => 'Sunset';

  @override
  String get close => 'Close';

  @override
  String chartDescription(String house, String sign, String planets) {
    return '$house: $sign. Planets: $planets';
  }

  @override
  String get noPlanets => 'none';

  @override
  String get kundliReady => 'Your kundli is ready.';

  @override
  String get openKundli => 'View kundli';

  @override
  String get needLagna => 'Choose the birth place from the list.';

  @override
  String get topic_career => 'Work and career';

  @override
  String get topic_money => 'Money and savings';

  @override
  String get topic_trading => 'Trading and investing';

  @override
  String get topic_education => 'Study and learning';

  @override
  String get topic_marriage => 'Marriage and partnership';

  @override
  String get topic_children => 'Children';

  @override
  String get topic_home => 'Home and property';

  @override
  String get topic_health => 'Health routine';

  @override
  String get topic_travel => 'Travel';

  @override
  String get topic_spiritual => 'Spiritual practice';

  @override
  String get topic_timing => 'Timing';

  @override
  String get chooseTopic => 'What is your question about?';

  @override
  String get featureOff => 'This feature is not available right now.';

  @override
  String get needPermission =>
      'Confirm that you have this person\'s permission to keep their details.';

  @override
  String get badIdToken => 'We could not verify the sign-in. Please try again.';

  @override
  String get recentSignInNeeded => 'For your safety, please sign in once more.';

  @override
  String get identityInUse => 'This is already linked to another account.';

  @override
  String get identityAlreadySet => 'This account already has one linked.';

  @override
  String get signInFirst => 'Please sign in first.';

  @override
  String get forbidden => 'You are not allowed to do this.';

  @override
  String get exportReady => 'The copy of your data is ready.';

  @override
  String deletionScheduled(String date) {
    return 'Your account will be deleted on $date. You can cancel before then.';
  }

  @override
  String get signInTitle => 'Sign in';

  @override
  String get signInWithPhone => 'Sign in with mobile number';

  @override
  String get addPhone => 'Add a mobile number';

  @override
  String get phoneNumber => 'Mobile number with +91';

  @override
  String get badPhone => 'Enter a valid mobile number with the country code.';

  @override
  String get badEmail => 'Enter a valid email address.';

  @override
  String get signOut => 'Sign out';

  @override
  String signedInAs(String who) {
    return 'Signed in as $who.';
  }

  @override
  String get acceptNotice =>
      'I am 18 or older, and I have read and accept the privacy notice.';

  @override
  String get needAccept => 'Tick this box to continue.';

  @override
  String get profiles => 'Profiles';

  @override
  String get profilesHelp => 'Keep birth details of family and friends here.';

  @override
  String get noProfiles => 'No profiles yet.';

  @override
  String get addProfile => 'Add profile';

  @override
  String get editProfile => 'Edit profile';

  @override
  String get save => 'Save';

  @override
  String get saved => 'Saved.';

  @override
  String get relation => 'Relation to you';

  @override
  String get rel_self => 'Myself';

  @override
  String get rel_spouse => 'Spouse';

  @override
  String get rel_child => 'Child';

  @override
  String get rel_parent => 'Parent';

  @override
  String get rel_sibling => 'Brother or sister';

  @override
  String get rel_relative => 'Relative';

  @override
  String get rel_friend => 'Friend';

  @override
  String get rel_other => 'Other';

  @override
  String get permission =>
      'This person has agreed that their details are kept here.';

  @override
  String get dailyHoroscope => 'Daily horoscope for this person';

  @override
  String get horoscopeFor => 'Whose daily horoscope to show me';

  @override
  String get nobody => 'Not chosen';

  @override
  String get history => 'Earlier changes';

  @override
  String get noHistory => 'The birth details have not been changed yet.';

  @override
  String changedOn(String date) {
    return 'Changed on $date';
  }

  @override
  String get deleteProfile => 'Delete profile';

  @override
  String get deleteProfileAsk => 'Delete this profile and its history?';

  @override
  String get consents => 'Consents';

  @override
  String get consentsHelp => 'You can give or withdraw a consent at any time.';

  @override
  String get con_privacy => 'Privacy notice';

  @override
  String get con_privacy_help => 'Your acceptance of how your data is used.';

  @override
  String get con_storage => 'Storing my details';

  @override
  String get con_storage_help =>
      'Keep my details to prepare the kundli and show it again.';

  @override
  String get con_improve => 'Improving the service';

  @override
  String get con_improve_help =>
      'Use my anonymised data to improve the service.';

  @override
  String get con_marketing => 'Offers and news';

  @override
  String get con_marketing_help =>
      'Send me messages about new features and offers.';

  @override
  String get privacyCentre => 'Privacy centre';

  @override
  String get exportData => 'A copy of my data';

  @override
  String get exportHelp => 'Your data and reports in one zip file.';

  @override
  String get exportAsk => 'Request a copy';

  @override
  String get exportPreparing =>
      'The copy is being prepared. Check again in a little while.';

  @override
  String get exportFailed =>
      'The copy could not be made. Please request it again.';

  @override
  String get exportDownload => 'Check and download';

  @override
  String get deleteAccount => 'Delete my account';

  @override
  String get deleteAccountHelp =>
      'Your account and all data are removed for good after a few days\' waiting period. You can cancel during that time.';

  @override
  String get deleteAccountAsk => 'Ask for your account to be deleted?';

  @override
  String get cancelDeletion => 'Cancel deletion';

  @override
  String get deletionCancelled => 'Account deletion cancelled.';

  @override
  String get inbox => 'Inbox';

  @override
  String get emptyInbox => 'No messages yet.';

  @override
  String get loadMore => 'Show more';

  @override
  String get unread => 'Unread';

  @override
  String get otherMessage => 'A notice for you.';

  @override
  String get notificationSettings => 'Notification settings';

  @override
  String get nc_account => 'Account and security (always on)';

  @override
  String get nc_reports => 'Reports';

  @override
  String get nc_horoscope => 'Horoscope';

  @override
  String get nc_alerts => 'Planet alerts';

  @override
  String get nc_consultations => 'Consultations';

  @override
  String get nc_offers => 'Offers';

  @override
  String get quietHours => 'Quiet hours';

  @override
  String get quietHelp => 'No phone notifications during these hours.';

  @override
  String quietFrom(String time) {
    return 'From $time';
  }

  @override
  String quietTo(String time) {
    return 'To $time';
  }

  @override
  String get needBoxes => 'Both required boxes must be ticked.';

  @override
  String get storageAsk =>
      'To show this again, the name and birth details will be kept on our server. Do you agree? You can withdraw this at any time.';

  @override
  String get agree => 'I agree';

  @override
  String get unknownNotice =>
      'The consent notice has changed. Please try again.';

  @override
  String get emailSignInNeeded =>
      'This email already has an account. Please sign in with the emailed code first.';

  @override
  String get storageWithdrawn =>
      'You withdrew consent to store your details. Tap here if you want your saved profiles and kundlis deleted.';

  @override
  String get withdrawStorageAsk =>
      'Nothing new will be saved. Keep the profiles and kundlis already saved, or delete them?';

  @override
  String get keepData => 'Keep them';

  @override
  String get eraseStored => 'Delete saved data';

  @override
  String get eraseStoredAsk =>
      'Delete all saved profiles and kundlis for good?';

  @override
  String get profileNeeded => 'Choose a profile first.';

  @override
  String get dateRange =>
      'This date or range is not supported. Please change it.';

  @override
  String get noSunrise =>
      'The Sun does not rise or set at this place on that day.';

  @override
  String get birthTimeNeeded => 'This needs the birth time.';

  @override
  String get transitAlert => 'A planetary transit change is coming up.';

  @override
  String get linkExpired =>
      'This link no longer works. Please download again from the app.';

  @override
  String get deletePerson => 'Delete person';

  @override
  String get deletePersonAsk =>
      'Delete this saved person and their reports kept on this device?';

  @override
  String get busy => 'The server is busy. Please try again shortly.';

  @override
  String get freeTools => 'More free tools';

  @override
  String get horoscope => 'Horoscope';

  @override
  String get horoscopeOf => 'For';

  @override
  String get periodDay => 'Today';

  @override
  String get periodWeek => 'Week';

  @override
  String get periodMonth => 'Month';

  @override
  String get periodYear => 'Year';

  @override
  String get festivals => 'Festivals';

  @override
  String get matching => 'Matching';

  @override
  String get muhurta => 'Muhurta';

  @override
  String get learn => 'Learn';

  @override
  String get annualChart => 'Annual chart';

  @override
  String get upcoming => 'Upcoming dates';

  @override
  String get dashaExplorer => 'Dasha timeline';

  @override
  String get chartViewer => 'Divisional charts';

  @override
  String get profileTools => 'For this person';

  @override
  String get monthView => 'Month view';

  @override
  String get previous => 'Previous';

  @override
  String get nextOne => 'Next';

  @override
  String get tithi => 'Tithi';

  @override
  String get nakshatra => 'Nakshatra';

  @override
  String get yogaName => 'Yoga';

  @override
  String get karana => 'Karana';

  @override
  String get moonSign => 'Moon sign';

  @override
  String get moonrise => 'Moonrise';

  @override
  String get moonset => 'Moonset';

  @override
  String get dayTimings => 'Times of the day';

  @override
  String get choghadiya => 'Choghadiya';

  @override
  String upto(String time) {
    return 'until $time';
  }

  @override
  String get traditionMr => 'Marathi (Amanta)';

  @override
  String get traditionHi => 'Hindi (Purnimanta)';

  @override
  String get personGroom => 'First person (groom)';

  @override
  String get personBride => 'Second person (bride)';

  @override
  String get useProfile => 'Saved profile';

  @override
  String get typeDetails => 'Enter details';

  @override
  String get checkMatch => 'Check the match';

  @override
  String get matchingNoteHeading => 'Please note';

  @override
  String get matchingStarUncertain =>
      'Without an exact birth time the birth star or Moon sign may differ, so this score is approximate. Check the birth time and match again.';

  @override
  String get savedMatches => 'Saved matchings';

  @override
  String get needBothPeople => 'Complete the details of both people.';

  @override
  String get deleteItemAsk => 'Delete this item?';

  @override
  String get muhKind => 'What for';

  @override
  String get muh_marriage => 'Marriage';

  @override
  String get muh_griha_pravesh => 'Griha pravesh';

  @override
  String get muh_vehicle => 'Buying a vehicle';

  @override
  String get muh_business_start => 'Starting a business';

  @override
  String get muh_naming => 'Naming';

  @override
  String get muh_travel => 'Travel';

  @override
  String get muh_property => 'Buying property';

  @override
  String dateFrom(String date) {
    return 'From $date';
  }

  @override
  String dateTo(String date) {
    return 'To $date';
  }

  @override
  String get forProfiles => 'Check the Moon for (up to 4)';

  @override
  String get findTimes => 'Find times';

  @override
  String get saveSearch => 'Save this search';

  @override
  String get savedSearches => 'Saved searches';

  @override
  String get placeNeeded => 'Choose a place first.';

  @override
  String get dashaVimshottari => 'Vimshottari';

  @override
  String get dashaYogini => 'Yogini';

  @override
  String get dashaChar => 'Char';

  @override
  String get runningNow => 'Running now';

  @override
  String get yogini_mangala => 'Mangala';

  @override
  String get yogini_pingala => 'Pingala';

  @override
  String get yogini_dhanya => 'Dhanya';

  @override
  String get yogini_bhramari => 'Bhramari';

  @override
  String get yogini_bhadrika => 'Bhadrika';

  @override
  String get yogini_ulka => 'Ulka';

  @override
  String get yogini_siddha => 'Siddha';

  @override
  String get yogini_sankata => 'Sankata';

  @override
  String get chalitChart => 'Bhava chalit';

  @override
  String get division => 'Division';

  @override
  String get chalitShifted => 'House differs from the sign chart';

  @override
  String get placeLabel => 'Place (city, taluka or village)';

  @override
  String get ageNeeded => 'Please confirm that you are 18 or older to buy.';

  @override
  String get priceUnavailable => 'This is not on sale right now.';

  @override
  String get paymentsUnavailable =>
      'Payments are not available right now. Please try again later.';

  @override
  String get paymentPathBlocked => 'This cannot be bought on this device.';

  @override
  String get purchaseRefunded =>
      'This purchase could not be completed. Your money will be returned.';

  @override
  String get paymentCancelled => 'The payment was not completed.';

  @override
  String get paymentFailed =>
      'The payment could not be made. Please try again.';

  @override
  String get paymentPending =>
      'The payment is still pending. The purchase appears here once it completes.';

  @override
  String get paymentConfirming =>
      'It appears here once the payment is confirmed.';

  @override
  String get quoteExpired =>
      'The price needs to be checked again. Please try once more.';

  @override
  String get badCoupon => 'This coupon code does not apply.';

  @override
  String get badAmount => 'This amount is not allowed.';

  @override
  String get badSignature => 'The request could not be verified.';

  @override
  String get tryAgain => 'Please try again in a little while.';

  @override
  String get idempotencyKeyNeeded =>
      'The request is incomplete. Please update the app.';

  @override
  String get idempotencyKeyReused =>
      'This request was already sent with different details.';

  @override
  String get purchaseNotVerified => 'The purchase could not be verified.';

  @override
  String get alreadyProcessed => 'This transaction was already recorded.';

  @override
  String get refundTooLarge => 'The refund is more than what can be returned.';

  @override
  String get storeRefundOnly =>
      'This purchase can only be refunded through the app store.';

  @override
  String get refundPending => 'A refund is still being processed.';

  @override
  String get adjustmentTooLarge => 'The amount is over the limit.';

  @override
  String get walletBalanceLow =>
      'There is not enough wallet credit for this purchase.';

  @override
  String get walletBalance =>
      'Use your wallet credit or ask for a refund before deleting the account.';

  @override
  String get activeSubscription => 'You already have a running subscription.';

  @override
  String get planUnavailable => 'This plan is not available right now.';

  @override
  String get cancelInStore => 'Cancel this subscription in the app store.';

  @override
  String get reportNotReady => 'The report is not ready yet.';

  @override
  String get questionNeeded => 'Write at least one question for this report.';

  @override
  String get paymentReceived => 'We have received your payment.';

  @override
  String get refundDone => 'Your refund has been sent.';

  @override
  String get reportReady => 'Your report is ready.';

  @override
  String get walletRecharge => 'Wallet recharge';

  @override
  String get refundTermsDigital =>
      'A full refund is given if the report cannot be prepared.';

  @override
  String get refundTermsSubscription =>
      'You can cancel at any time; it stays on until the end of the paid period.';

  @override
  String get refundTermsWallet => 'Unused credit can be refunded.';

  @override
  String get reportCareer => 'Career report';

  @override
  String get reportCareerAbout =>
      'Detailed guidance on work, money and learning.';

  @override
  String get reportFamily => 'Family report';

  @override
  String get reportFamilyAbout => 'Guidance on family, mind and daily routine.';

  @override
  String get reportYear => 'Year ahead report';

  @override
  String get reportYearAbout =>
      'Current transits and a plan for the next twelve months.';

  @override
  String get reportQuestions => 'Questions report';

  @override
  String get reportQuestionsAbout =>
      'Answers to up to five of your questions from your chart.';

  @override
  String get reportVastu => 'Vastu report';

  @override
  String get planMonthly => 'Monthly plan';

  @override
  String get planYearly => 'Yearly plan';

  @override
  String get reportPending =>
      'A report you paid for is not delivered yet. You can delete the account once it is ready or refunded.';

  @override
  String get reportOrdered =>
      'A report you paid for this property is still being prepared. You can buy another once you have it.';

  @override
  String get notYourself => 'You cannot do this on your own account.';

  @override
  String get refundNotPending => 'This refund is not pending.';

  @override
  String get paidReports => 'Detailed reports';

  @override
  String get myReports => 'My reports';

  @override
  String get orderReport => 'Order this report';

  @override
  String get taxAtCheckout => 'Tax details are shown at the next step';

  @override
  String get chooseProfile => 'Whose report?';

  @override
  String get noProfileForReport =>
      'First save a profile with birth details for the report.';

  @override
  String get questionShort => 'Each question needs at least 3 characters.';

  @override
  String get couponOptional => 'Coupon code (optional)';

  @override
  String get seePrice => 'See the price';

  @override
  String get priceSummary => 'Price details';

  @override
  String get price => 'Price';

  @override
  String get discount => 'Discount';

  @override
  String taxIncluded(String percent) {
    return 'Tax $percent% (included)';
  }

  @override
  String taxAdded(String percent) {
    return 'Tax $percent%';
  }

  @override
  String get refundTerms => 'Refund terms';

  @override
  String get paymentsNotYet =>
      'Payments are not available yet. You have not been charged.';

  @override
  String payAmount(String amount) {
    return 'Pay $amount';
  }

  @override
  String payFromWallet(String balance) {
    return 'Pay from wallet (balance $balance)';
  }

  @override
  String get ageTitle => 'Confirm your age';

  @override
  String get ageAsk => 'You must be 18 or older to buy.';

  @override
  String get ageYes => 'I am 18 or older';

  @override
  String get noReports => 'No reports ordered yet.';

  @override
  String get refresh => 'Refresh';

  @override
  String get orderAwaitingPayment => 'Waiting for payment';

  @override
  String get orderPreparing => 'Being prepared';

  @override
  String get orderReady => 'Ready';

  @override
  String get orderFailed => 'Could not be prepared';

  @override
  String get orderRefunded => 'Refunded';

  @override
  String get wallet => 'Wallet';

  @override
  String get walletBalanceTitle => 'Balance';

  @override
  String get addMoney => 'Add money';

  @override
  String get creditPromo => 'Gift credit';

  @override
  String get creditPlay => 'Added through Google Play';

  @override
  String get creditAdded => 'Added credit';

  @override
  String get invoices => 'Invoices';

  @override
  String get invoice => 'Tax invoice';

  @override
  String get noInvoices => 'No invoices yet.';

  @override
  String get invoiceNumber => 'Invoice number';

  @override
  String get date => 'Date';

  @override
  String get seller => 'Seller';

  @override
  String get buyer => 'Buyer';

  @override
  String get taxableValue => 'Taxable value';

  @override
  String get creditNote => 'Credit note';

  @override
  String get refunded => 'Refunded';

  @override
  String get plans => 'Plans';

  @override
  String everyDays(String days) {
    return 'every $days days';
  }

  @override
  String get choosePlan => 'Choose this plan';

  @override
  String get mySubscription => 'My subscription';

  @override
  String get noSubscription => 'You have no subscription.';

  @override
  String get subActive => 'Active';

  @override
  String get subCancelled => 'Cancelled';

  @override
  String get subEnded => 'Ended';

  @override
  String get subHalted => 'Paused because a payment failed';

  @override
  String renewsOn(String date) {
    return 'Renews on $date';
  }

  @override
  String endsOn(String date) {
    return 'Ends on $date';
  }

  @override
  String get cancelSubscription => 'Cancel subscription';

  @override
  String get cancelSubscriptionAsk =>
      'Renewal will stop. The plan stays on until the end of the paid period.';

  @override
  String get sessionNotRequested => 'This request is no longer open.';

  @override
  String get sessionNotActive => 'The session is not running right now.';

  @override
  String get badMessage => 'That message could not be sent.';

  @override
  String get notAstrologer => 'This is only for astrologers.';

  @override
  String get alreadyApplied => 'You have already applied.';

  @override
  String get badSkill => 'That specialisation name is not valid.';

  @override
  String get contentNotAllowed =>
      'Contact details, guarantees and claims of cure are not allowed here.';

  @override
  String get wrongStatus => 'This cannot be done at the current stage.';

  @override
  String get badTest => 'Please answer for all three charts.';

  @override
  String get agreementNeeded => 'Please read and accept the current agreement.';

  @override
  String get rateOutOfRange => 'The rate must be within the allowed limits.';

  @override
  String get notApproved => 'This needs approval and completed KYC.';

  @override
  String get badSlot => 'A slot must start before it ends.';

  @override
  String get sessionBusy =>
      'You or the astrologer already have a session in progress.';

  @override
  String get astrologerOffline => 'The astrologer is not online right now.';

  @override
  String get deletionCancelledByStaff =>
      'The account deletion that our team started has been cancelled.';

  @override
  String get previewNoticeOutdated =>
      'The consent text has changed. Please update the app.';

  @override
  String get shareConsentNeeded => 'Your consent is needed to share the chart.';

  @override
  String get disputeNotAllowed =>
      'A dispute can no longer be raised for this session.';

  @override
  String get disputeResolved => 'Your dispute has been decided.';

  @override
  String get payoutNotPending => 'This payout can no longer be changed.';

  @override
  String get payoutNotReady => 'The payout needs approval and completed KYC.';

  @override
  String get reviewNotAllowed => 'You can review only after a paid session.';

  @override
  String get alreadyReviewed => 'You have already reviewed this session.';

  @override
  String get alreadyReplied => 'You have already replied.';

  @override
  String get summaryNotAllowed => 'A summary cannot be sent now.';

  @override
  String get approvalIncomplete =>
      'The test, interview and agreement must be complete.';

  @override
  String get badScores => 'Score every criterion within its range.';

  @override
  String get badSetting => 'That setting is not valid.';

  @override
  String get sessionOpen => 'End your session before deleting the account.';

  @override
  String get disputeOpen =>
      'The account can be deleted once the dispute is decided.';

  @override
  String get earningsPending =>
      'The account can be deleted after your earnings are paid.';

  @override
  String get sessionAccepted => 'The astrologer accepted your request.';

  @override
  String get sessionDeclined =>
      'The astrologer cannot take your request right now.';

  @override
  String get sessionExpired =>
      'The request was not answered. Nothing was charged.';

  @override
  String get sessionEnded => 'The session has ended.';

  @override
  String get consultRequest => 'You have a new consultation request.';

  @override
  String get summaryReady => 'The summary of your session is ready.';

  @override
  String get payoutPaid => 'Your payout has been sent.';

  @override
  String get astrologerStatus => 'The status of your application has changed.';

  @override
  String get interviewScheduled => 'Your interview has been scheduled.';

  @override
  String get summaryTemplateGuidance =>
      'Today we looked at these topics. Your next steps: …';

  @override
  String get summaryTemplateFollowUp =>
      'Before we meet again, try this and note what changes: …';

  @override
  String get nothingToSettle => 'There is nothing left to settle.';

  @override
  String get consultTitle => 'Talk to an astrologer';

  @override
  String get consultHistory => 'My consultations';

  @override
  String get forAstrologers => 'Work as an astrologer';

  @override
  String get consultOff => 'Consultations are not open at the moment.';

  @override
  String get filters => 'Filters';

  @override
  String get searchName => 'Search by name';

  @override
  String get anyLanguage => 'Any language';

  @override
  String get anySkill => 'Any subject';

  @override
  String get anyPrice => 'Any rate';

  @override
  String upToRate(String rate) {
    return 'Up to $rate/min';
  }

  @override
  String get anyRating => 'Any rating';

  @override
  String ratingAtLeast(String stars) {
    return '$stars★ and up';
  }

  @override
  String get onlineOnly => 'Online only';

  @override
  String get favouritesOnly => 'Favourites';

  @override
  String get sortBy => 'Sort by';

  @override
  String get sortRating => 'Rating';

  @override
  String get sortPriceLow => 'Lowest rate';

  @override
  String get sortPriceHigh => 'Highest rate';

  @override
  String get sortExperience => 'Experience';

  @override
  String get noAstrologers => 'No astrologer matches these filters.';

  @override
  String get statusOnline => 'Online';

  @override
  String get statusBusy => 'Busy';

  @override
  String get statusOffline => 'Offline';

  @override
  String get verified => 'Verified';

  @override
  String perMinute(String rate) {
    return '$rate per minute';
  }

  @override
  String yearsExperience(String years) {
    return 'Experience: $years years';
  }

  @override
  String get noRating => 'No ratings yet';

  @override
  String get addFavourite => 'Add to favourites';

  @override
  String get removeFavourite => 'Remove from favourites';

  @override
  String get reviews => 'Reviews';

  @override
  String get noReviews => 'No reviews yet.';

  @override
  String get replyFromAstrologer => 'Astrologer\'s reply';

  @override
  String get availability => 'Available hours (IST)';

  @override
  String get day0 => 'Monday';

  @override
  String get day1 => 'Tuesday';

  @override
  String get day2 => 'Wednesday';

  @override
  String get day3 => 'Thursday';

  @override
  String get day4 => 'Friday';

  @override
  String get day5 => 'Saturday';

  @override
  String get day6 => 'Sunday';

  @override
  String get skill_vedic => 'Vedic';

  @override
  String get skill_kp => 'KP';

  @override
  String get skill_jaimini => 'Jaimini';

  @override
  String get skill_lal_kitab => 'Lal Kitab';

  @override
  String get requestChat => 'Request a chat';

  @override
  String minimumNeeded(String minutes, String amount) {
    return 'Starting needs credit for at least $minutes minutes ($amount).';
  }

  @override
  String get shareChart => 'Share a kundli';

  @override
  String get shareNone => 'Do not share';

  @override
  String get shareConsent =>
      'I agree that the astrologer may see these birth details and kundli for this session.';

  @override
  String get stopSharing => 'Stop sharing';

  @override
  String get sharedNow => 'Your kundli is visible to the astrologer.';

  @override
  String get previewConsent =>
      'I agree that, before accepting, the astrologer may see my question and, if I share a kundli, its lagna, rashi, nakshatra and current dasha. Do not write a name, phone number or birth details in the question; we try to hide them, but cannot guarantee it.';

  @override
  String get previewTitle => 'About this request';

  @override
  String get previewNotShared =>
      'The client has not agreed to show anything before you accept.';

  @override
  String get previewSharedNow => 'The astrologer can see your preview.';

  @override
  String get stopPreview => 'Stop showing the preview';

  @override
  String get consultQuestion => 'Your question (optional)';

  @override
  String get waitingForAstrologer => 'Waiting for the astrologer to answer...';

  @override
  String get waitingToStart =>
      'The session starts when both of you are connected.';

  @override
  String get sessionPaused =>
      'The connection dropped. Nothing is charged meanwhile.';

  @override
  String get reconnecting => 'Reconnecting...';

  @override
  String get cancelRequest => 'Cancel request';

  @override
  String get acceptRequest => 'Accept';

  @override
  String get declineRequest => 'Decline';

  @override
  String get endSession => 'End session';

  @override
  String get endSessionAsk => 'End this session now?';

  @override
  String get billedTime => 'Time';

  @override
  String get runningCost => 'Cost';

  @override
  String get balanceLeft => 'Available';

  @override
  String lowBalance(String time) {
    return 'Low balance. About $time left.';
  }

  @override
  String get topUp => 'Top up';

  @override
  String get typingNow => 'Typing...';

  @override
  String get messageHint => 'Write a message';

  @override
  String get sendMessage => 'Send';

  @override
  String get msgSending => 'Sending';

  @override
  String get msgSent => 'Sent';

  @override
  String get msgDelivered => 'Delivered';

  @override
  String get msgRead => 'Read';

  @override
  String get endedBy_userEnded => 'Ended by the user.';

  @override
  String get endedBy_astrologerEnded => 'Ended by the astrologer.';

  @override
  String get endedBy_balanceExhausted => 'Ended because the balance ran out.';

  @override
  String get endedBy_graceExpired =>
      'Ended because the connection did not return.';

  @override
  String get endedBy_slotEnded => 'Ended at the end of the booked time.';

  @override
  String get endedBy_reservedUsed =>
      'Ended because the prepaid amount was used up.';

  @override
  String get endedBy_noAnswer => 'No answer. Nothing was charged.';

  @override
  String get endedBy_cancelled => 'The request was cancelled.';

  @override
  String get endedBy_declined =>
      'The request was declined. Nothing was charged.';

  @override
  String get endedBy_other => 'The session has ended.';

  @override
  String get transcript => 'Transcript';

  @override
  String get noMessages => 'No messages in this session.';

  @override
  String get summaryTitle => 'Astrologer\'s summary';

  @override
  String get noSummary => 'No summary yet.';

  @override
  String get writeSummary => 'Write the summary';

  @override
  String get sendSummary => 'Send summary';

  @override
  String get useTemplate => 'Use a template';

  @override
  String get rateSession => 'Rate this session';

  @override
  String starsN(String stars) {
    return '$stars stars';
  }

  @override
  String get reviewText => 'Review (optional)';

  @override
  String get sendReview => 'Send review';

  @override
  String get reviewSent => 'Your review appears after it is checked.';

  @override
  String get replyToReview => 'Reply to the review';

  @override
  String get reportSession => 'Report';

  @override
  String get disputeSession => 'Dispute the charge';

  @override
  String get reasonLabel => 'Reason (at least 3 characters)';

  @override
  String get reportSent => 'Report received.';

  @override
  String get disputeSent => 'Dispute recorded.';

  @override
  String get disputeStatus_open => 'The dispute is being checked.';

  @override
  String get disputeStatus_rejected =>
      'The dispute was decided. No refund was given.';

  @override
  String disputeStatus_resolved(String amount) {
    return 'Dispute resolved. Refunded: $amount';
  }

  @override
  String get blockPerson => 'Block';

  @override
  String get blockAsk => 'You will not reach each other again. Block?';

  @override
  String get blocked => 'Blocked.';

  @override
  String get chartTab => 'Chart';

  @override
  String get chatTab => 'Chat';

  @override
  String get notesTab => 'Notes';

  @override
  String get notShared => 'No kundli has been shared.';

  @override
  String get questionsAsked => 'Questions asked';

  @override
  String get findings => 'Findings';

  @override
  String get privateNotes => 'Private notes (only you see them)';

  @override
  String get dashboard => 'Astrologer desk';

  @override
  String get applyTitle => 'Astrologer application';

  @override
  String get displayName => 'Display name';

  @override
  String get experienceYears => 'Experience (years)';

  @override
  String get systemsLabel => 'Systems';

  @override
  String get languagesLabel => 'Languages';

  @override
  String get skillsLabel => 'Subjects';

  @override
  String get sampleWork => 'A sample of your work (at least 20 characters)';

  @override
  String get submitApplication => 'Send application';

  @override
  String get checkFields => 'Please complete every field.';

  @override
  String get skillsTest => 'Skills test';

  @override
  String get testHelp =>
      'Write your reading of each chart (at least 20 characters).';

  @override
  String get submitTest => 'Send test';

  @override
  String get agreementTitle => 'Agreement';

  @override
  String get agreementText =>
      'I will follow the platform\'s conduct rules: no asking for contact details, no fear, no guaranteed outcomes. (Template: to be reviewed by a lawyer.)';

  @override
  String get acceptAgreement => 'Accept agreement';

  @override
  String get appStatus_applied =>
      'Application received. Complete the test and agreement.';

  @override
  String get appStatus_test => 'Your test is being reviewed.';

  @override
  String get appStatus_interview => 'An interview is scheduled.';

  @override
  String get appStatus_approved => 'You are an approved astrologer.';

  @override
  String get appStatus_rejected => 'Not accepted. You may apply again.';

  @override
  String get appStatus_suspended => 'Your account is suspended.';

  @override
  String interviewAt(String when) {
    return 'Interview: $when';
  }

  @override
  String get payoutSetup => 'Payout account (KYC)';

  @override
  String get payoutHelp =>
      'Identity and bank details go to the payment gateway, not to us.';

  @override
  String get phoneLabel => 'Phone (10-13 digits)';

  @override
  String get emailAddress => 'Email';

  @override
  String get kyc_none => 'KYC not started';

  @override
  String get kyc_pending => 'KYC pending';

  @override
  String get kyc_verified => 'KYC verified';

  @override
  String get goOnline => 'Available for chats';

  @override
  String get incoming => 'Requests and running sessions';

  @override
  String get noIncoming => 'No requests right now.';

  @override
  String get ratesTitle => 'Your rate';

  @override
  String get rateRupees => 'Chat rate (rupees per minute)';

  @override
  String get profileTitle => 'Public profile';

  @override
  String bioIn(String language) {
    return 'About you ($language)';
  }

  @override
  String get photoLink => 'Photo link, https (optional)';

  @override
  String get addSlot => 'Add hours';

  @override
  String get slotFrom => 'From (HH:MM)';

  @override
  String get slotTo => 'To (HH:MM)';

  @override
  String get earningsTitle => 'Earnings';

  @override
  String get outstanding => 'Outstanding';

  @override
  String get noEarnings => 'No earnings yet.';

  @override
  String get grossAmount => 'Charged';

  @override
  String get commissionAmount => 'Commission';

  @override
  String get netAmount => 'Your share';

  @override
  String get reversedAmount => 'Reversed';

  @override
  String get payoutsTitle => 'Payouts';

  @override
  String get payoutStatus_pending => 'Pending';

  @override
  String get payoutStatus_paid => 'Paid';

  @override
  String get payoutStatus_reversed => 'Reversed';

  @override
  String get chooseMonth => 'Choose a month';

  @override
  String get statementMonth => 'Monthly statement';

  @override
  String tdsTcs(String tds, String tcs) {
    return 'TDS $tds · TCS $tcs';
  }

  @override
  String get noConsults => 'No consultations yet.';

  @override
  String get disputeWindowOpen =>
      'Some sessions can still be disputed. Try again after that period ends.';

  @override
  String get callsUnavailable => 'Calls are not available right now.';

  @override
  String get notACall => 'This session is not a call.';

  @override
  String get recordingConsentNeeded =>
      'Agree to recording before joining the call.';

  @override
  String get slotTaken => 'That time has already been taken.';

  @override
  String get slotNotOffered => 'The astrologer does not offer that time.';

  @override
  String get payModeNotAllowed => 'That way of paying is not offered.';

  @override
  String get appointmentClosed => 'This appointment can no longer be changed.';

  @override
  String get appointmentNotNow =>
      'This is only possible around the appointment time.';

  @override
  String get rescheduleNotAllowed =>
      'This appointment cannot be moved any more.';

  @override
  String get userNotHere => 'The client has not arrived yet.';

  @override
  String get appointmentOpen =>
      'Cancel or finish your appointment before deleting the account.';

  @override
  String get appointmentBooked => 'An appointment has been booked.';

  @override
  String get appointmentReminder => 'Your appointment is coming up.';

  @override
  String get appointmentCancelled => 'An appointment was cancelled.';

  @override
  String get appointmentMoved => 'An appointment was moved to a new time.';

  @override
  String get appointmentNoShow =>
      'A booked appointment did not take place. See the details.';

  @override
  String get typeChat => 'Chat';

  @override
  String get typeVoice => 'Voice call';

  @override
  String get typeVideo => 'Video call';

  @override
  String get requestVoice => 'Ask for a voice call';

  @override
  String get requestVideo => 'Ask for a video call';

  @override
  String get voiceRateRupees => 'Voice call rate (rupees per minute)';

  @override
  String get videoRateRupees => 'Video call rate (rupees per minute)';

  @override
  String get joinCall => 'Join the call';

  @override
  String get leaveCall => 'Leave the call';

  @override
  String get muteMic => 'Mute';

  @override
  String get unmuteMic => 'Unmute';

  @override
  String get cameraOff => 'Camera off';

  @override
  String get cameraOn => 'Camera on';

  @override
  String get callConnecting => 'Connecting the call...';

  @override
  String get callJoined => 'You are on the call.';

  @override
  String get callBillingNote =>
      'You are charged only while both of you are on the call.';

  @override
  String get callFailed =>
      'The call could not connect. Check the microphone and camera permission and your internet.';

  @override
  String get recordingTitle => 'Call recording';

  @override
  String get recordingNotice => 'This call may be recorded. Do you agree?';

  @override
  String get recordingAgree => 'I agree';

  @override
  String get bookAppointment => 'Book an appointment';

  @override
  String get myAppointments => 'My appointments';

  @override
  String get calendarTitle => 'My calendar';

  @override
  String get noAppointments => 'No appointments yet.';

  @override
  String get chooseSlot => 'Choose a time';

  @override
  String get noSlots => 'No free times right now.';

  @override
  String payHold(String amount) {
    return 'Hold $amount now';
  }

  @override
  String payPrepay(String amount) {
    return 'Prepay the whole slot: $amount';
  }

  @override
  String termsCancel(String hours, String percent) {
    return 'Free cancellation until $hours hours before. After that $percent% of the reserved amount is charged.';
  }

  @override
  String termsNoShow(String minutes, String percent) {
    return 'If you do not arrive within $minutes minutes of the time, $percent% of the reserved amount is charged.';
  }

  @override
  String get confirmBooking => 'Confirm booking';

  @override
  String get reschedule => 'Change time';

  @override
  String get cancelAppointment => 'Cancel appointment';

  @override
  String cancelAppointmentAsk(String amount) {
    return 'Cancel this appointment? Charge: $amount';
  }

  @override
  String get iAmHere => 'I am here';

  @override
  String get startSession => 'Start the session';

  @override
  String get openSession => 'Open the session';

  @override
  String reservedAmount(String amount) {
    return 'Reserved: $amount';
  }

  @override
  String chargedFee(String amount) {
    return 'Fee charged: $amount';
  }

  @override
  String get apptStatus_booked => 'Booked';

  @override
  String get apptStatus_started => 'Started';

  @override
  String get apptStatus_completed => 'Completed';

  @override
  String get apptStatus_cancelled => 'Cancelled';

  @override
  String get apptStatus_no_show_user => 'Client did not come';

  @override
  String get apptStatus_no_show_astrologer => 'Astrologer did not come';

  @override
  String get apptStatus_missed => 'Missed';

  @override
  String prepaidEndsAt(String time) {
    return 'This prepaid session ends at $time.';
  }

  @override
  String get extendSession => 'Add 10 minutes';

  @override
  String extendAsk(String amount) {
    return 'Up to $amount will be taken from your wallet for 10 more minutes. Continue?';
  }

  @override
  String get extendNotAllowed => 'This session can no longer be extended.';

  @override
  String extendWaiting(String minutes) {
    return 'Waiting for the astrologer to agree ($minutes minutes).';
  }

  @override
  String extendRequest(String minutes) {
    return 'The client asks for $minutes more minutes.';
  }

  @override
  String get extendClash =>
      'The session cannot be extended: the next appointment is due.';

  @override
  String get toBeFilled => 'to be filled';

  @override
  String get ticketAnswered => 'Your ticket has a reply.';

  @override
  String get helpTitle => 'Help and support';

  @override
  String get faqTitle => 'Frequently asked questions';

  @override
  String get legalTitle => 'Terms and policies';

  @override
  String get legal_terms => 'Terms of use';

  @override
  String get legal_privacy => 'Privacy policy';

  @override
  String get legal_refunds => 'Refunds and cancellation';

  @override
  String get legal_astrologerTerms => 'Astrologer code of conduct';

  @override
  String get legal_disclaimer => 'Disclaimer';

  @override
  String get legal_grievance => 'Grievance Officer';

  @override
  String get legal_contact => 'Contact';

  @override
  String get myTickets => 'My tickets';

  @override
  String get newTicket => 'New ticket';

  @override
  String get noTickets => 'No tickets yet.';

  @override
  String get ticketCategory => 'Type';

  @override
  String get ticketSubject => 'Subject';

  @override
  String get ticketMessage => 'Your message';

  @override
  String get ticketSend => 'Send';

  @override
  String get ticketFromYou => 'You';

  @override
  String get ticketFromUs => 'Support team';

  @override
  String get ticketTooShort =>
      'Write a subject and a message of at least 3 characters.';

  @override
  String get ticketCat_account => 'Account';

  @override
  String get ticketCat_payment => 'Payment';

  @override
  String get ticketCat_consultation => 'Consultation';

  @override
  String get ticketCat_report => 'Report';

  @override
  String get ticketCat_privacy => 'Privacy';

  @override
  String get ticketCat_grievance => 'Grievance';

  @override
  String get ticketCat_other => 'Other';

  @override
  String get ticketStatus_open => 'Open';

  @override
  String get ticketStatus_answered => 'Answered';

  @override
  String get ticketStatus_closed => 'Closed';

  @override
  String get askTitle => 'Ask about my kundli';

  @override
  String get askAutomated =>
      'This is automated guidance, not an astrologer. The answer is built from your chart\'s calculations.';

  @override
  String get askHint => 'Write your question in a sentence or two';

  @override
  String get askSend => 'Get the answer';

  @override
  String askRemaining(String count) {
    return 'Questions left today: $count';
  }

  @override
  String get askLimit =>
      'You have used today\'s questions. Please ask again tomorrow.';

  @override
  String get askChoose => 'Which subject is your question about?';

  @override
  String get askAiConsent => 'Use AI to arrange the answer';

  @override
  String get askAiConsentHelp =>
      'Your chart findings and the words you type may be sent to an AI service (Anthropic). When your words seem to hold birth or contact details they are not sent, but this check is not perfect, so do not put personal details in the question.';

  @override
  String get askByAi => 'Arranged by AI';

  @override
  String get askByRules => 'From the chart rules';

  @override
  String get askAstrologer => 'Talk to an astrologer';

  @override
  String get askClear => 'Clear past questions';

  @override
  String get con_ai_assistant => 'Answers arranged by AI';

  @override
  String get con_ai_assistant_help =>
      'Sending your chart findings and the words you type to an AI service.';

  @override
  String get con_whatsapp => 'Messages on WhatsApp';

  @override
  String get con_whatsapp_help =>
      'Sending notices to your phone number on WhatsApp.';

  @override
  String get shareCard => 'Share as a picture';

  @override
  String get shareChartTitle => 'Birth chart';

  @override
  String get shareWhat => 'What should the picture show?';

  @override
  String get shareName => 'With the name';

  @override
  String get shareBirth => 'With name and birth details';

  @override
  String get referTitle => 'Invite a friend';

  @override
  String get referHelp =>
      'Send this code to a friend. They enter it here within seven days of opening a new account. No reward is given at present.';

  @override
  String referJoined(String count) {
    return 'Joined with your code: $count';
  }

  @override
  String get referEnter => 'A friend\'s code';

  @override
  String get referApply => 'Use the code';

  @override
  String get referDone => 'The code is recorded.';

  @override
  String get codeNotAllowed => 'This code cannot be used on this account.';

  @override
  String get web_home => 'Home';

  @override
  String get web_tagline =>
      'Free kundli and panchang in Marathi, Hindi and English';

  @override
  String get web_kundli => 'Kundli';

  @override
  String get web_kundliIntro =>
      'The ascendant, planet positions, navamsha and dasha periods are calculated from the date, time and place of birth. The text is guidance for reflection and action.';

  @override
  String get web_matching => 'Matching';

  @override
  String get web_matchingIntro =>
      'The Ashtakoota method scores eight factors, Varna, Vashya, Tara, Yoni, Graha Maitri, Gana, Bhakoot and Nadi, out of 36 points, and Mangal dosha is checked too. The score is only one part of a decision.';

  @override
  String get web_panchang => 'Today\'s panchang';

  @override
  String get web_panchangFor =>
      'Panchang for Pune, Indian Standard Time. Use the app for other places.';

  @override
  String get web_horoscope => 'Horoscope';

  @override
  String get web_horoscopeIntro => 'Today\'s horoscope by moon sign';

  @override
  String get web_astrologers => 'Astrologers';

  @override
  String web_years(String count) {
    return 'Experience: $count years';
  }

  @override
  String get web_learn => 'Learn';

  @override
  String get web_openApp => 'Open the app';

  @override
  String get web_noTracking => 'These pages use no tracking and no cookies.';

  @override
  String get badReferral => 'This code is not right.';

  @override
  String get shareChartOnly => 'Chart only';

  @override
  String get signInNeeded => 'Please sign in first.';

  @override
  String get careMessage =>
      'It sounds as if you are going through something very hard. You are not alone. Talking to someone matters more now than a chart. If you are in immediate danger, contact your local emergency services now, or tell someone you trust and stay with them.';

  @override
  String careHelpline(String helpline) {
    return 'Helpline: $helpline';
  }

  @override
  String get helplineNeeded =>
      'Set the helpline number (ASSISTANT_HELPLINE) first.';

  @override
  String get publicListing => 'Show me on the public website';

  @override
  String get publicListingHelp =>
      'Your name, subjects and experience become visible to people who are not signed in.';

  @override
  String get storeTitle => 'Shop';

  @override
  String get pujaTitle => 'Temple pujas';

  @override
  String get liveTitle => 'Live sessions';

  @override
  String get storeOrders => 'My shop and temple puja orders';

  @override
  String get storeEmpty => 'Nothing is available here yet.';

  @override
  String get storeSoldOut => 'Out of stock';

  @override
  String get storeQty => 'Quantity';

  @override
  String get storePlaces => 'Places';

  @override
  String get storeLess => 'Fewer';

  @override
  String get storeMore => 'More';

  @override
  String get storeSlot => 'Choose a time';

  @override
  String get storeNoSlot => 'No time is open right now.';

  @override
  String get storeAddress => 'Delivery address';

  @override
  String get storeDevotee => 'Details for the puja';

  @override
  String get storeName => 'Full name';

  @override
  String get storePhone => 'Mobile number (10 digits)';

  @override
  String get storeLine1 => 'House and street';

  @override
  String get storeLine2 => 'Area (optional)';

  @override
  String get storeCity => 'City or village';

  @override
  String get storeState => 'State';

  @override
  String get storePincode => 'PIN code';

  @override
  String get storeNote => 'Note (optional)';

  @override
  String get storeFill => 'Please fill in the needed details.';

  @override
  String get storeTracking => 'Tracking number';

  @override
  String get storeCancel => 'Cancel order';

  @override
  String get storeCancelAsk => 'Cancel this? Money paid will be returned.';

  @override
  String get storeReturn => 'Return the item';

  @override
  String get storeReturnReason => 'Reason for the return';

  @override
  String get st_awaiting_payment => 'Waiting for payment';

  @override
  String get st_paid => 'Confirmed';

  @override
  String get st_shipped => 'Shipped';

  @override
  String get st_delivered => 'Delivered';

  @override
  String get st_done => 'Completed';

  @override
  String get st_cancelled => 'Cancelled';

  @override
  String get st_return_requested => 'Return requested';

  @override
  String get st_refunded => 'Refunded';

  @override
  String get storeGoods => 'Shop goods';

  @override
  String get pujaBooking => 'Puja booking';

  @override
  String get liveSession => 'Live session';

  @override
  String get refundTermsGoods =>
      'Full refund if cancelled before dispatch; returns are possible within the set period after delivery.';

  @override
  String get refundTermsPuja =>
      'Full refund if cancelled before the set time ahead of the puja.';

  @override
  String get refundTermsLive =>
      'Full refund if you cancel before the session starts, if it is called off, or if it does not start on time.';

  @override
  String get liveFree => 'Free';

  @override
  String get liveRegister => 'Reserve a place';

  @override
  String get liveJoin => 'Join the session';

  @override
  String get liveStart => 'Start the session';

  @override
  String get liveEnd => 'End the session';

  @override
  String get liveHosting => 'Sessions you host';

  @override
  String get liveNoRecording => 'This session is not recorded.';

  @override
  String get liveFull => 'Full';

  @override
  String get liveBooked => 'Your place is reserved. Join from your orders.';

  @override
  String get outOfStock => 'Not enough stock is left.';

  @override
  String get slotFull => 'No places are left at this time.';

  @override
  String get priceChanged => 'The price has changed. Please check it again.';

  @override
  String get badOrder => 'The order is not complete.';

  @override
  String get addressNeeded => 'Fill in the full address.';

  @override
  String get orderState => 'This cannot be done at this stage.';

  @override
  String get cancelTooLate => 'It is too late to cancel.';

  @override
  String get returnTooLate => 'The return period is over.';

  @override
  String get alreadyBooked => 'You already have a place.';

  @override
  String get ticketNeeded => 'Reserve a place for this session first.';

  @override
  String get sessionNotLive => 'The session has not started or is over.';

  @override
  String get orderPending => 'An order is still being fulfilled.';

  @override
  String get claimNotAllowed =>
      'Text may not claim cures, miracles or guarantees, or use fear.';

  @override
  String get badHost => 'Choose an approved astrologer.';

  @override
  String get pastTime => 'Choose a time in the future.';

  @override
  String get cancelOrderInStore => 'Cancel this purchase in the app store.';

  @override
  String get tooManyOrders =>
      'You have too much in unpaid orders. Pay or cancel those first.';

  @override
  String get storeShippingFee => 'Shipping fee';

  @override
  String get couponNotHere =>
      'Payment here goes through the app store, so coupons cannot be used.';

  @override
  String get serverTitle => 'Server address';

  @override
  String get serverHint =>
      'Enter an address starting with https://. Changing it signs you out.';

  @override
  String get serverSave => 'Check and save';

  @override
  String get serverNotSet => 'No server address is set.';

  @override
  String get serverUnreachable =>
      'The server cannot be reached. Check your internet and the address.';

  @override
  String get serverBadAddress => 'This is not an https address.';

  @override
  String get bankTitle => 'Bank account (direct transfer)';

  @override
  String get bankHelp =>
      'Your payouts are sent straight to your bank or UPI. Give an account number with IFSC, or a UPI ID (not both). Write the name in English letters, as your bank has it. Do not give Aadhaar.';

  @override
  String get bankChangeNote =>
      'After a change, new consultations and payouts wait until the details are verified.';

  @override
  String get bankSavedAlready =>
      'Bank details are on record. To change them, fill in everything again.';

  @override
  String get accountHolder => 'Account holder name';

  @override
  String get accountNumber => 'Account number';

  @override
  String get ifscCode => 'IFSC code';

  @override
  String get upiId => 'UPI ID';

  @override
  String get panNumber => 'PAN (optional)';

  @override
  String get panKept => 'A PAN is on record. Leave empty to keep it.';

  @override
  String utrLabel(String utr) {
    return 'UTR: $utr';
  }

  @override
  String get payoutStatus_processing => 'Being sent';

  @override
  String get payoutStatus_failed => 'Failed';

  @override
  String get payoutStatus_held => 'Held';

  @override
  String get bankPayoutsOff => 'Payouts by bank transfer are switched off.';

  @override
  String get bankDetailsSet =>
      'You are paid by bank transfer; a gateway account does not apply.';

  @override
  String get vastuRptTitle => 'Vastu report';

  @override
  String get vastuRptProperty => 'Property details';

  @override
  String get vastuRptName => 'Name';

  @override
  String get vastuRptType => 'Type';

  @override
  String get vastuRptAddress => 'Address';

  @override
  String get vastuRptPlace => 'Town / city';

  @override
  String get vastuRptYear => 'Year built or planned';

  @override
  String get vastuRptFloor => 'Floor';

  @override
  String get vastuRptFacing => 'Main entrance faces';

  @override
  String get vastuRptSummary => 'Summary';

  @override
  String get vastuRptStrengths => 'Strengths';

  @override
  String get vastuRptLookAt => 'Things to look at';

  @override
  String get vastuRptPlan => 'Plan with the Vastu Purusha Mandala';

  @override
  String get vastuRptNoPlan =>
      'No plan is drawn yet. Add the plan and its north to see this part.';

  @override
  String get vastuRptCompass => 'Compass reading';

  @override
  String get vastuRptMagnetic => 'Magnetic heading';

  @override
  String get vastuRptDeclination => 'Magnetic declination';

  @override
  String get vastuRptTrue => 'True heading';

  @override
  String get vastuRptNoCompass => 'No compass reading is recorded.';

  @override
  String get vastuRptChecks => 'Checks by category';

  @override
  String vastuRptNotChecked(String count) {
    return 'Rules not checked for missing information: $count.';
  }

  @override
  String get vastuRptAyadi => 'Ayadi calculation';

  @override
  String vastuRptAyadiNote(String length, String breadth) {
    return 'From the outer rectangle of the plan: length $length, breadth $breadth.';
  }

  @override
  String get vastuRptNoStar =>
      'Link the owner’s kundli to compare with the birth star.';

  @override
  String get vastuRptMuhurta => 'Muhurta';

  @override
  String get vastuRptNoMuhurta =>
      'No muhurta is listed here. Choose dates in the Muhurta part of the app.';

  @override
  String get vastuRptLadder => 'Order of suggestions';

  @override
  String get vastuRptLadder1 =>
      'First, changes that cost nothing: what each room is used for, where furniture stands, keeping a space clean and open.';

  @override
  String get vastuRptLadder2 =>
      'Then low-cost changes that leave the structure as it is.';

  @override
  String get vastuRptLadder3 =>
      'For any structural change, consult a qualified architect or engineer and follow local building rules.';

  @override
  String get vastuRptAppendix => 'Source citations';

  @override
  String get vastuRptChapter => 'chapter';

  @override
  String get vastuRptVerse => 'verse';

  @override
  String get vastuRptVerified => 'checked in the source';

  @override
  String get vastuRptTraditional => 'traditional guideline';

  @override
  String get vastuRptUnit_ft => 'ft';

  @override
  String get vastuRptUnit_m => 'm';

  @override
  String vastuRptAyadiHasta(String length, String breadth, String cm) {
    return 'Counted in whole hasta: $length × $breadth hasta (1 hasta = $cm cm).';
  }

  @override
  String vastuRptAyaMore(String aya, String vyaya) {
    return 'Aya ($aya) is more than vyaya ($vyaya).';
  }

  @override
  String vastuRptAyaNotMore(String aya, String vyaya) {
    return 'Aya ($aya) is not more than vyaya ($vyaya).';
  }

  @override
  String get vastuRptAyaVyaya => 'Aya and vyaya';

  @override
  String vastuRptBirthStar(String birth, String house) {
    return 'Birth star: $birth; star of the house: $house.';
  }

  @override
  String get vastuRptBirthRelation => 'Relation to the birth star';

  @override
  String get vastuRptFormulaNote =>
      'These formulas are a traditional guideline; they have not been checked in the source text.';

  @override
  String vastuRptAyadiCounts(
    String favourable,
    String neutral,
    String attention,
  ) {
    return 'The counts above include the Ayadi checks: favourable $favourable, neutral $neutral, needs attention $attention.';
  }

  @override
  String vastuRptAyadiLook(String what) {
    return 'To look at in the Ayadi calculation: $what.';
  }

  @override
  String vastuRptCornerCut(String corner) {
    return '$corner corner cut';
  }

  @override
  String vastuRptCornerExtended(String corner) {
    return '$corner corner extended';
  }

  @override
  String get vastuRptCentre => 'Centre of the mandala';

  @override
  String get vastuRptMarma => 'Marma points';

  @override
  String get vastuRptCategory => 'Category';

  @override
  String vastuRptPage(String page) {
    return 'p. $page';
  }

  @override
  String get vastuRptMiddle => 'Centre';

  @override
  String vastuRptNoRuleRooms(String what) {
    return 'This app has no rule from the texts about these rooms: $what.';
  }

  @override
  String vastuRptSilentRooms(String what) {
    return 'No rule speaks about these rooms where they are now: $what.';
  }

  @override
  String vastuRptSilentTrees(String what) {
    return 'No rule speaks about these trees where they stand: $what.';
  }

  @override
  String get vastuRptSubject => 'Subject';

  @override
  String get vastuRptClosing =>
      'Your own care and effort matter most in keeping a home clean, open and happy.';

  @override
  String get vastuRptText_brihat_samhita => 'Brihat Samhita';

  @override
  String get vastuRptText_mayamata => 'Mayamata';

  @override
  String get vastuRptText_manasara => 'Manasara';

  @override
  String get vastuRptText_samarangana_sutradhara => 'Samarangana Sutradhara';

  @override
  String get vastuRptText_muhurta_tradition => 'Muhurta tradition';

  @override
  String get vastuRptText_modern_convention => 'Modern convention';

  @override
  String get vastuRptBand_favourable => 'Favourable';

  @override
  String get vastuRptBand_neutral => 'Neutral';

  @override
  String get vastuRptBand_needs_attention => 'Needs attention';

  @override
  String get vastuRptBand_not_checked => 'Not checked';

  @override
  String get vastuRptType_house => 'House';

  @override
  String get vastuRptType_flat => 'Flat';

  @override
  String get vastuRptType_plot => 'Plot';

  @override
  String get vastuRptType_shop => 'Shop';

  @override
  String get vastuRptType_office => 'Office';

  @override
  String get vastuRptType_factory => 'Factory / godown';

  @override
  String get vastuRptDir_N => 'North';

  @override
  String get vastuRptDir_NE => 'North-east';

  @override
  String get vastuRptDir_E => 'East';

  @override
  String get vastuRptDir_SE => 'South-east';

  @override
  String get vastuRptDir_S => 'South';

  @override
  String get vastuRptDir_SW => 'South-west';

  @override
  String get vastuRptDir_W => 'West';

  @override
  String get vastuRptDir_NW => 'North-west';

  @override
  String get vastuRptCat_site => 'Site';

  @override
  String get vastuRptCat_slope => 'Slope';

  @override
  String get vastuRptCat_soil_test => 'Soil test (traditional)';

  @override
  String get vastuRptCat_shape => 'Shape';

  @override
  String get vastuRptCat_mandala => 'Mandala';

  @override
  String get vastuRptCat_entrance => 'Entrance';

  @override
  String get vastuRptCat_room_placement => 'Room placement';

  @override
  String get vastuRptCat_water => 'Water';

  @override
  String get vastuRptCat_trees => 'Trees';

  @override
  String get vastuRptCat_ayadi => 'Ayadi';

  @override
  String get vastuRptCat_muhurta => 'Muhurta';

  @override
  String get vastuRptCat_construction_order => 'Order of building';

  @override
  String get vastuPlanNeeded =>
      'First add the outline of the plan and its north.';

  @override
  String get vastuOrderWaiting =>
      'Waiting for the payment to be confirmed. If you did not pay, you can buy again in a little while.';

  @override
  String get vastuVersionConflict =>
      'This plan was changed elsewhere. Open it again and make your change.';

  @override
  String get vastuPlaceNeeded => 'First choose the place of this property.';

  @override
  String get vastuLimit =>
      'The largest number of properties is saved. Remove one to add another.';

  @override
  String get vastuImageLimit =>
      'The limit of saved plan files is reached. Remove one to add another.';

  @override
  String get vastuReadings =>
      'The readings do not agree. Please measure again.';

  @override
  String get vastuDimensions =>
      'These measurements cannot be used. Please change them.';

  @override
  String get vastuSessionClosed =>
      'A property can be shown only in an open consultation.';

  @override
  String get vastuExpertNeeded => 'Choose a Vastu expert.';

  @override
  String get vastuAlreadyShared =>
      'Another property is already shared in this consultation.';

  @override
  String get vastu => 'Vastu';

  @override
  String get vastuIntro =>
      'Draw the plan of your home, flat or shop and see what matches the tradition.';

  @override
  String get vastuDisclaimer =>
      'Traditional guidance; not engineering, medical, legal or financial advice, and no promise of any result.';

  @override
  String get vastuAddProperty => 'Add a property';

  @override
  String get vastuEditProperty => 'Edit property';

  @override
  String get vastuDeleteProperty => 'Delete this property';

  @override
  String get vastuNoProperties =>
      'No property yet. Add your first one to begin.';

  @override
  String get vastuSiteGuide => 'Choosing a site and soil tests';

  @override
  String get vastuType => 'Type';

  @override
  String get vastuType_house => 'House';

  @override
  String get vastuType_flat => 'Flat';

  @override
  String get vastuType_plot => 'Plot';

  @override
  String get vastuType_shop => 'Shop';

  @override
  String get vastuType_office => 'Office';

  @override
  String get vastuType_factory => 'Factory or godown';

  @override
  String get vastuName => 'Name (for example, Our home)';

  @override
  String get vastuPlace => 'City or place';

  @override
  String get vastuOwner => 'Owner\'s profile';

  @override
  String get vastuSpouse => 'Spouse\'s profile (optional)';

  @override
  String get vastuNobody => 'None chosen';

  @override
  String get vastuYear => 'Year built or planned';

  @override
  String get vastuFloorOfHome => 'Floor number (optional)';

  @override
  String get vastuFacing => 'Main door faces';

  @override
  String get vastuNotKnown => 'Not known';

  @override
  String get vastuHistory => 'Change history';

  @override
  String get vastuField_type => 'Type';

  @override
  String get vastuField_name => 'Name';

  @override
  String get vastuField_place => 'Place';

  @override
  String get vastuField_lat => 'Latitude';

  @override
  String get vastuField_lon => 'Longitude';

  @override
  String get vastuField_owner_profile_id => 'Owner\'s profile';

  @override
  String get vastuField_spouse_profile_id => 'Spouse\'s profile';

  @override
  String get vastuField_year => 'Year';

  @override
  String get vastuField_floor => 'Floor';

  @override
  String get vastuField_facing => 'Door direction';

  @override
  String get vastuZone_N => 'North';

  @override
  String get vastuZone_NE => 'North-east';

  @override
  String get vastuZone_E => 'East';

  @override
  String get vastuZone_SE => 'South-east';

  @override
  String get vastuZone_S => 'South';

  @override
  String get vastuZone_SW => 'South-west';

  @override
  String get vastuZone_W => 'West';

  @override
  String get vastuZone_NW => 'North-west';

  @override
  String get vastuZone_center => 'Centre';

  @override
  String get vastuFloor => 'Choose floor';

  @override
  String get vastuGroundFloor => 'Ground floor';

  @override
  String vastuFloorN(String n) {
    return 'Floor $n';
  }

  @override
  String get vastuTabPlan => 'Plan';

  @override
  String get vastuTabCompass => 'Compass';

  @override
  String get vastuTabMandala => 'Mandala';

  @override
  String get vastuTabChecks => 'Checks';

  @override
  String get vastuTabAyadi => 'Ayadi';

  @override
  String get vastuToolSelect => 'Select / move';

  @override
  String get vastuToolOutline => 'Outline';

  @override
  String get vastuToolRoom => 'Room';

  @override
  String get vastuDoor => 'Main door';

  @override
  String get vastuToolWater => 'Water';

  @override
  String get vastuToolTree => 'Tree';

  @override
  String get vastuToolNorth => 'North arrow';

  @override
  String get vastuNorthShort => 'N';

  @override
  String get vastuRectangle => 'Rectangle outline';

  @override
  String get vastuFinishOutline => 'Finish outline';

  @override
  String get vastuWidth => 'Width (across)';

  @override
  String get vastuDepth => 'Depth (top to bottom)';

  @override
  String get vastuUndo => 'Undo';

  @override
  String get vastuRedo => 'Redo';

  @override
  String get vastuZoomIn => 'Zoom in';

  @override
  String get vastuZoomOut => 'Zoom out';

  @override
  String get vastuFit => 'Show whole plan';

  @override
  String get vastuSnap => 'Snap to grid';

  @override
  String get vastuDetails => 'Site details';

  @override
  String get vastuRoomList => 'Room list';

  @override
  String get vastuUpload => 'Add plan image';

  @override
  String get vastuRemoveImage => 'Remove image';

  @override
  String get vastuImageSmaller => 'Smaller image';

  @override
  String get vastuImageLarger => 'Larger image';

  @override
  String get vastuPdfStored => 'PDF saved; add a PNG or JPG to trace over it.';

  @override
  String get vastuBadFile => 'Choose a PNG, JPG or PDF file up to 5 MB.';

  @override
  String get vastuSaving => 'Saving';

  @override
  String get vastuUnsaved => 'Not saved yet';

  @override
  String get vastuSaveFailed => 'Not saved';

  @override
  String get vastuConflict => 'Plan changed elsewhere';

  @override
  String get vastuReload => 'Load latest';

  @override
  String get vastuHintSelect => 'Tap a room; drag to move. Pinch to zoom.';

  @override
  String get vastuHintOutline =>
      'Tap the corners in order (at least 3), or use a rectangle.';

  @override
  String get vastuHintRoom => 'Drag to draw a room, or tap.';

  @override
  String get vastuHintPoint => 'Tap the place on the plan.';

  @override
  String vastuHintNorth(String deg) {
    return 'Drag towards north ($deg°).';
  }

  @override
  String get vastuNoRooms => 'No rooms drawn yet.';

  @override
  String vastuPlanSummary(String corners, String rooms, String north) {
    return 'Plan: $corners corners; rooms: $rooms; north $north°';
  }

  @override
  String get vastuRoom_entrance => 'Entrance';

  @override
  String get vastuRoom_kitchen => 'Kitchen';

  @override
  String get vastuRoom_puja => 'Puja room';

  @override
  String get vastuRoom_master_bedroom => 'Master bedroom';

  @override
  String get vastuRoom_bedroom => 'Bedroom';

  @override
  String get vastuRoom_toilet => 'Toilet';

  @override
  String get vastuRoom_bathroom => 'Bathroom';

  @override
  String get vastuRoom_living => 'Living room';

  @override
  String get vastuRoom_dining => 'Dining';

  @override
  String get vastuRoom_store => 'Grain store';

  @override
  String get vastuRoom_staircase => 'Staircase';

  @override
  String get vastuRoom_overhead_tank => 'Overhead tank';

  @override
  String get vastuRoom_underground_tank => 'Underground tank or borewell';

  @override
  String get vastuRoom_septic_tank => 'Septic tank';

  @override
  String get vastuRoom_balcony => 'Balcony';

  @override
  String get vastuRoom_open_space => 'Open space';

  @override
  String get vastuRoom_parking => 'Parking';

  @override
  String get vastuRoom_study => 'Study or office';

  @override
  String get vastuRoom_guest_room => 'Guest room';

  @override
  String get vastuRoom_utensil_store => 'Utensil store';

  @override
  String get vastuRoom_treasury => 'Treasury';

  @override
  String get vastuTree_peepal => 'Peepal';

  @override
  String get vastuTree_banyan => 'Banyan';

  @override
  String get vastuTree_udumbara => 'Udumbara (cluster fig)';

  @override
  String get vastuTree_plaksha => 'Plaksha';

  @override
  String get vastuTree_thorny => 'Thorny tree';

  @override
  String get vastuTree_milky => 'Milky tree';

  @override
  String get vastuTree_fruit => 'Fruit tree';

  @override
  String get vastuUnits => 'Unit';

  @override
  String get vastuUnit_ft => 'Feet';

  @override
  String get vastuUnit_m => 'Metres';

  @override
  String get vastuUnit_hasta => 'Hasta';

  @override
  String get vastuNorthDegrees =>
      'North, clockwise from the plan\'s top (degrees)';

  @override
  String get vastuSlope => 'Ground falls towards';

  @override
  String get vastuLevel => 'Level';

  @override
  String get vastuSiteTests => 'Site tests';

  @override
  String get vastuTest_pit_refill => 'Pit refill test';

  @override
  String get vastuTest_pit_water => 'Water test';

  @override
  String get vastuTest_flower => 'Flower test';

  @override
  String get vastuTest_soil_colour => 'Soil colour';

  @override
  String get vastuTest_soil_smell => 'Soil smell';

  @override
  String get vastuResult_surplus => 'Earth left over';

  @override
  String get vastuResult_equal => 'Just fills the pit';

  @override
  String get vastuResult_deficit => 'Earth falls short';

  @override
  String get vastuResult_full => 'Level hardly falls';

  @override
  String get vastuResult_partial => 'Falls a little';

  @override
  String get vastuResult_dry => 'Pit is dry';

  @override
  String get vastuResult_fresh => 'Flowers stay fresh';

  @override
  String get vastuResult_faded => 'Flowers fade';

  @override
  String get vastuResult_white => 'White';

  @override
  String get vastuResult_red => 'Red';

  @override
  String get vastuResult_yellow => 'Yellow';

  @override
  String get vastuResult_black => 'Black';

  @override
  String get vastuResult_mixed => 'Mixed';

  @override
  String get vastuResult_pleasant => 'Pleasant';

  @override
  String get vastuResult_unpleasant => 'Unpleasant';

  @override
  String get vastuObstructions => 'Opposite the main door';

  @override
  String get vastuObstruction_tree => 'Tree';

  @override
  String get vastuObstruction_road => 'Road';

  @override
  String get vastuObstruction_corner => 'Building corner';

  @override
  String get vastuObstruction_well => 'Well';

  @override
  String get vastuObstruction_pillar => 'Pillar';

  @override
  String get vastuObstruction_temple => 'Temple';

  @override
  String get vastuObstruction_water_drain => 'Water drain';

  @override
  String get vastuObstruction_mud => 'Mud';

  @override
  String get vastuObstruction_crossroad => 'Crossroad';

  @override
  String get vastuDoorFaults => 'About the door';

  @override
  String get vastuDoorFault_self_opening => 'Opens by itself';

  @override
  String get vastuDoorFault_self_closing => 'Closes by itself';

  @override
  String get vastuDoorFault_too_large => 'Too large';

  @override
  String get vastuDoorFault_too_low => 'Too low';

  @override
  String get vastuDoorFault_door_over_door => 'A door above a door';

  @override
  String get vastuDoorFault_narrow => 'Narrow';

  @override
  String get vastuDoorFault_not_closing => 'Does not close';

  @override
  String get vastuDoorFault_crooked => 'Crooked';

  @override
  String get vastuDoorFault_bent_in => 'Bent inwards';

  @override
  String get vastuDoorFault_bent_out => 'Bent outwards';

  @override
  String get vastuDoorFault_centre => 'Exactly at the centre of the wall';

  @override
  String get vastuObstructionDistance => 'Distance to the thing opposite';

  @override
  String get vastuBuildingHeight => 'Height of the building';

  @override
  String get vastuCompassHow =>
      'Hold the phone flat, its top pointing the way the top of your plan points. Read at two or three places.';

  @override
  String get vastuFigure8 =>
      'For accuracy, move the phone in a figure of 8 a few times.';

  @override
  String get vastuWaiting => 'Starting the compass';

  @override
  String vastuAccuracy(String deg) {
    return 'Estimated accuracy: ±$deg°';
  }

  @override
  String get vastuMetalWarning =>
      'Metal or an appliance seems close; move a little away.';

  @override
  String get vastuMetalHint =>
      'Stand away from iron, the fridge, motors and magnets.';

  @override
  String get vastuDegrees => 'Compass degrees (0 to 360)';

  @override
  String get vastuDegreesHelp =>
      'Read the direction of the plan\'s top on a compass. Or turn the north arrow in the Plan tab.';

  @override
  String get vastuBadDegrees => 'Enter degrees from 0 to 360.';

  @override
  String get vastuTakeReading => 'Take a reading';

  @override
  String vastuReadingN(String n, String deg) {
    return 'Reading $n: $deg';
  }

  @override
  String get vastuMoreReadings => 'One more place makes it more reliable.';

  @override
  String get vastuCalculate => 'Calculate';

  @override
  String get vastuDirection => 'Direction';

  @override
  String vastuMagnetic(String deg) {
    return 'Magnetic: $deg';
  }

  @override
  String vastuDeclination(String deg) {
    return 'Declination: $deg';
  }

  @override
  String vastuTrue(String deg) {
    return 'True direction: $deg';
  }

  @override
  String vastuSpread(String deg) {
    return 'Spread of readings: $deg';
  }

  @override
  String vastuZone8(String zone) {
    return 'Of 8 directions: $zone';
  }

  @override
  String vastuZone16(String zone) {
    return 'Of 16 directions: $zone';
  }

  @override
  String get vastuUseNorthHelp =>
      'If you pointed the way the plan\'s top points, use this on the plan.';

  @override
  String get vastuUseNorth => 'Use on the plan';

  @override
  String get vastuNorthSet => 'North is set on the plan.';

  @override
  String vastuGrid(String n) {
    return '$n squares';
  }

  @override
  String get vastuLayer_grid => 'Grid';

  @override
  String get vastuLayer_deities => 'Deities';

  @override
  String get vastuLayer_brahma => 'Brahmasthana';

  @override
  String get vastuLayer_marmas => 'Marma points';

  @override
  String get vastuLayer_diagonals => 'Diagonals';

  @override
  String get vastuLayer_rooms => 'Rooms';

  @override
  String get vastuNeedOutline => 'Draw the outline in the Plan tab first.';

  @override
  String vastuSquare(String row, String col) {
    return 'Row $row, column $col';
  }

  @override
  String get vastuTapSquare =>
      'Tap a square to see its details; pinch to zoom.';

  @override
  String get vastuInSquares => 'What falls where';

  @override
  String vastuEntrancePada(String pada) {
    return 'Main door square: $pada';
  }

  @override
  String vastuRoomSquares(String room, String count) {
    return '$room: $count squares';
  }

  @override
  String get vastuBand_favourable => 'Favourable';

  @override
  String get vastuBand_needs_attention => 'Needs attention';

  @override
  String get vastuBand_neutral => 'Neutral';

  @override
  String get vastuBand_not_checked => 'Not checked';

  @override
  String get vastuStrengths => 'Strengths of your place';

  @override
  String get vastuLookAt => 'Things to look at';

  @override
  String get vastuSteps => 'Order of steps';

  @override
  String get vastuStep_no_cost => 'No cost';

  @override
  String get vastuStep_low_cost => 'Low cost';

  @override
  String get vastuStep_professional => 'Consult an architect or engineer';

  @override
  String get vastuCategory_site => 'Site';

  @override
  String get vastuCategory_slope => 'Slope';

  @override
  String get vastuCategory_soil_test => 'Soil test';

  @override
  String get vastuCategory_shape => 'Shape';

  @override
  String get vastuCategory_mandala => 'Mandala';

  @override
  String get vastuCategory_entrance => 'Entrance';

  @override
  String get vastuCategory_room_placement => 'Room placement';

  @override
  String get vastuCategory_water => 'Water';

  @override
  String get vastuCategory_trees => 'Trees';

  @override
  String get vastuCategory_ayadi => 'Ayadi';

  @override
  String get vastuCategory_muhurta => 'Muhurta';

  @override
  String get vastuCategory_construction_order => 'Order of building';

  @override
  String get vastuFact_north => 'north';

  @override
  String get vastuFact_outline => 'outline';

  @override
  String get vastuFact_rooms => 'rooms';

  @override
  String get vastuFact_entrance => 'main door';

  @override
  String get vastuFact_obstructions => 'things opposite the door';

  @override
  String get vastuFact_door_faults => 'notes on the door';

  @override
  String get vastuFact_water => 'water place';

  @override
  String get vastuFact_trees => 'trees';

  @override
  String get vastuFact_slope_down => 'slope of the ground';

  @override
  String get vastuFact_site_tests => 'site tests';

  @override
  String vastuMissing(String facts) {
    return 'To check this, add: $facts';
  }

  @override
  String get vastuSource => 'Source';

  @override
  String get vastuTraditional => 'Traditional guideline';

  @override
  String get vastuText_brihat_samhita => 'Brihat Samhita';

  @override
  String get vastuText_mayamata => 'Mayamata';

  @override
  String get vastuText_samarangana_sutradhara => 'Samarangana Sutradhara';

  @override
  String get vastuText_manasara => 'Manasara';

  @override
  String get vastuText_muhurta_tradition => 'Muhurta tradition';

  @override
  String get vastuText_open_point => 'Open point';

  @override
  String vastuChapter(String n) {
    return 'chapter $n';
  }

  @override
  String vastuVerse(String n) {
    return 'verse $n';
  }

  @override
  String vastuPageNo(String n) {
    return 'page $n';
  }

  @override
  String vastuVariant(String text) {
    return 'Another reading: $text';
  }

  @override
  String get vastuAyadiIntro =>
      'See the seven traditional Ayadi values for a length and breadth.';

  @override
  String get vastuLength => 'Length (longer side)';

  @override
  String get vastuBreadth => 'Breadth';

  @override
  String get vastuStar => 'Owner\'s birth star';

  @override
  String get vastuStarFromKundli => 'From the kundli';

  @override
  String get vastuFindSizes => 'Find dimensions';

  @override
  String get vastuNoSizes =>
      'No nearby size meets every condition; try a slightly different one.';

  @override
  String vastuSize(String length, String breadth) {
    return '$length × $breadth';
  }

  @override
  String get vastuSizeNeeded => 'Enter the length and breadth.';

  @override
  String get vastuResult => 'Result';

  @override
  String get vastuNoVerdict => 'No verdict in the texts';

  @override
  String get vastuAyaMore => 'Aya is more than vyaya';

  @override
  String get vastuAyaNotMore => 'Aya is not more than vyaya; try another size';

  @override
  String vastuStarRelation(String value) {
    return 'Star relation: $value';
  }

  @override
  String get vastuAllFavourable => 'All conditions are favourable';

  @override
  String get vastuAyadi_aya => 'Aya';

  @override
  String get vastuAyadi_vyaya => 'Vyaya';

  @override
  String get vastuAyadi_riksha => 'House star';

  @override
  String get vastuAyadi_yoni => 'Yoni';

  @override
  String get vastuAyadi_vara => 'Weekday';

  @override
  String get vastuAyadi_tithi => 'Tithi';

  @override
  String get vastuAyadi_amsha => 'Amsha';

  @override
  String get vastuMuhurtaIntro =>
      'Find a time for the auspicious steps of building.';

  @override
  String get vastuMuhurta_bhoomi_puja => 'Bhoomi puja';

  @override
  String get vastuMuhurta_door_fixing => 'Door fixing';

  @override
  String get vastuMuhurta_griha_pravesh => 'Griha pravesh';

  @override
  String get vastuMuhurta_griha_pravesh_renovation =>
      'Griha pravesh after renovation';

  @override
  String get vastuReport => 'Report';

  @override
  String get vastuReportHelp =>
      'A PDF report with the plan, direction, checks and steps.';

  @override
  String get vastuDownloadReport => 'Get the PDF report';

  @override
  String get vastuShareExpert => 'Share with a Vastu expert';

  @override
  String get vastuShareHelp =>
      'You can show the plan and results for one consultation.';

  @override
  String get vastuNoSession => 'Start a consultation with an expert first.';

  @override
  String get vastuSession => 'Consultation';

  @override
  String get vastuShareConsent =>
      'I agree to show my plan and results to the expert of this consultation.';

  @override
  String get vastuShared => 'Shared with the expert.';

  @override
  String get vastuSharedTitle => 'Shared property';

  @override
  String get vastuNothingShared =>
      'No property has been shared for this consultation.';

  @override
  String get vastuChooseSession => 'Choose a consultation';

  @override
  String get vastuExpertNotes => 'Expert\'s notes';

  @override
  String get vastuOutlineSaved => 'The outline was closed and kept.';

  @override
  String get vastuLeaveTitle => 'Leave without saving?';

  @override
  String get vastuLeaveAsk =>
      'Your latest changes are not saved yet. They are lost if you leave.';

  @override
  String get vastuLeaveYes => 'Leave';

  @override
  String get vastuReloadAsk =>
      'The changes on this screen that are not saved will be lost.';

  @override
  String get vastuConflictHelp =>
      'This plan was changed elsewhere. Your changes here are not saved.';

  @override
  String get vastuShowsSaved =>
      'Not all changes are saved. This shows the saved plan.';

  @override
  String get vastuAyadiNote =>
      'These formulas are traditional beliefs; they have not been checked in the original text.';

  @override
  String vastuPadaName(String side, String n) {
    return '$side side, number $n';
  }

  @override
  String get vastuZone_NNE => 'North-north-east';

  @override
  String get vastuZone_ENE => 'East-north-east';

  @override
  String get vastuZone_ESE => 'East-south-east';

  @override
  String get vastuZone_SSE => 'South-south-east';

  @override
  String get vastuZone_SSW => 'South-south-west';

  @override
  String get vastuZone_WSW => 'West-south-west';

  @override
  String get vastuZone_WNW => 'West-north-west';

  @override
  String get vastuZone_NNW => 'North-north-west';

  @override
  String vastuShortPage(String n) {
    return 'p. $n';
  }

  @override
  String get vastuNoRuleTitle => 'Where nothing is said';

  @override
  String vastuNoRuleRooms(String rooms) {
    return 'No rule is about these rooms: $rooms';
  }

  @override
  String vastuSilentHere(String name) {
    return '$name: nothing is said about this place.';
  }

  @override
  String get vastuLengthShorter =>
      'Length means the longer side. Here the length is smaller than the breadth; please check that the two are not swapped.';

  @override
  String get vastuEntranceUnclear =>
      'No place can be given for the door yet: its wall faces almost exactly between two directions, or the door is marked on a corner. Please check the door point and the direction again.';

  @override
  String get vastuHeightRange =>
      'The height must be more than 0 and at most 10000.';

  @override
  String get vastuDistanceRange =>
      'The distance must be 0 or more and at most 100000.';

  @override
  String get vastuMaxRooms =>
      'A floor can hold at most 40 rooms. Remove one to add another.';

  @override
  String get vastuMaxWater =>
      'A floor can hold at most 10 water points. Remove one to add another.';

  @override
  String get vastuMaxTrees =>
      'A floor can hold at most 40 trees. Remove one to add another.';

  @override
  String get vastuMaxCorners =>
      'An outline can have at most 60 corners. Finish the outline now.';

  @override
  String get vastuOutlineCrosses =>
      'The sides of the outline cross each other. Draw it again without crossing lines.';

  @override
  String vastuNotAccepted(String part) {
    return 'The server did not accept this part: $part. Change it and the plan will be saved again.';
  }

  @override
  String get vastuPartOther => 'something in the plan';

  @override
  String vastuFloorNotSaved(String floor, String reason) {
    return '$floor: changes are not saved. $reason';
  }

  @override
  String get vastuFact_entrance_unclear => 'unclear door direction';

  @override
  String get myAccount => 'My account';

  @override
  String get book_bphs => 'BPHS';

  @override
  String get book_saravali => 'Saravali';

  @override
  String get book_phaladeepika => 'Phaladeepika';

  @override
  String get book_brihat_jataka => 'Brihat Jataka';

  @override
  String get book_chapter => 'ch.';

  @override
  String get book_verse => 'v.';

  @override
  String get book_and => 'and';

  @override
  String get loading => 'Loading';

  @override
  String get web_notFound => 'This page was not found.';

  @override
  String get uploadTitle => 'Explain my kundli';

  @override
  String get uploadIntro =>
      'If you already have a kundli, add its photo or PDF and get it explained in plain words. The file is kept encrypted on our server, is not sent anywhere else, and you can delete it at any time.';

  @override
  String get uploadChoose => 'Choose a photo or PDF (up to 5 MB)';

  @override
  String get uploadWithoutFile => 'Enter the signs without a file';

  @override
  String get uploadYourFile => 'Your file';

  @override
  String get uploadPage => 'Page';

  @override
  String get uploadKnowBirth => 'I know the birth details';

  @override
  String get uploadOnlyChart => 'I only have the chart';

  @override
  String get uploadBirthIntro =>
      'With the birth date, time and place we calculate the chart ourselves and give the full explanation.';

  @override
  String get uploadPrefilled =>
      'Some details were filled in from the text of your PDF. Please check and confirm each one.';

  @override
  String get uploadNoPrefill =>
      'Read the details from your file and enter them below.';

  @override
  String get uploadHour24 => 'Hour (0-23)';

  @override
  String get uploadAlsoSigns =>
      'Also enter the signs from my chart (to see any difference)';

  @override
  String get uploadSignsIntro =>
      'Looking at your chart, choose the lagna sign and the sign of each planet. No degrees are needed.';

  @override
  String get uploadSignsOnlyNote =>
      'Signs alone cannot tell timing, dasha or transits; they can tell nature, houses and yogas.';

  @override
  String get uploadAllSigns =>
      'Choose a sign for the lagna and all nine planets.';

  @override
  String get uploadExplain => 'Explain';

  @override
  String get uploadMake => 'Make my kundli';

  @override
  String get uploadDiffTitle => 'Where your chart and our calculation differ';

  @override
  String get uploadDiffNone => 'The signs you entered match our calculation.';

  @override
  String uploadDiffRow(String point, String yours, String ours) {
    return '$point: $yours in your chart, $ours in our calculation.';
  }

  @override
  String get uploadDiffWhy =>
      'A difference like this can come from the following; it does not mean either chart is wrong:';

  @override
  String get uploadWhyTime => 'a small difference in the birth time';

  @override
  String get uploadWhyPlace => 'a different birth place';

  @override
  String get uploadWhyDate =>
      'a different date (for example a birth near midnight)';

  @override
  String get uploadWhyAyanamsa => 'a different ayanamsa (we use Lahiri)';

  @override
  String get uploadContinue => 'Make the kundli with our calculation';

  @override
  String get uploadSaved => 'Added kundlis';

  @override
  String get uploadFileOnly => 'File only';

  @override
  String get uploadReadingTitle => 'Your kundli explained';

  @override
  String get uploadBadFile =>
      'Choose a PDF (up to 10 pages, no password), JPG, PNG or WebP file up to 5 MB.';

  @override
  String get uploadLimit => 'You have reached the limit. Delete an older one.';

  @override
  String get uploadNodes =>
      'Rahu and Ketu are always in opposite signs. Please look at your chart again.';

  @override
  String get uploadMercury =>
      'Mercury is never more than one sign from the Sun. Please look at your chart again.';

  @override
  String get uploadVenus =>
      'Venus is never more than two signs from the Sun. Please look at your chart again.';

  @override
  String get pastHouse1 => 'your health or sense of self';

  @override
  String get pastHouse4 => 'home, property, a vehicle or your mother';

  @override
  String get pastHouse5 => 'children, learning or creative work';

  @override
  String get pastHouse5Child => 'studies or creative talents';

  @override
  String get pastHouse7 => 'marriage or a partnership';

  @override
  String get pastHouse7Child => 'friendships or companions';

  @override
  String get pastHouse9 =>
      'fortune, your father, higher study or a long journey';

  @override
  String get pastHouse10 => 'work, career or standing';

  @override
  String get pastHouse10Child => 'school results or recognition';

  @override
  String get pastYogakaraka => 'an opportunity to move ahead';

  @override
  String get pastAtmakaraka => 'an experience that shaped your direction';

  @override
  String pastQuestion(String topics) {
    return 'The chart points to something notable in this period in one of these: $topics. Did anything like that happen?';
  }

  @override
  String get pastTitle => 'Check past periods';

  @override
  String get pastIntro =>
      'Say yes or no for each period. Skip what you do not remember. Tap an answer again to remove it.';

  @override
  String get pastYes => 'Yes';

  @override
  String get pastNo => 'No';

  @override
  String pastPeriodSpan(String start, String end, String age) {
    return '$start to $end · age $age';
  }

  @override
  String get pastNone => 'There is no past period to check yet.';

  @override
  String get pastNotFlagged =>
      'Your birth time is not marked as sensitive. Your answers are saved.';

  @override
  String get pastRankTitle => 'Possible birth times that fit your answers';

  @override
  String get pastRankNote =>
      'This is only an indication. Your birth time is never changed automatically. To be sure, check the birth record or ask an astrologer.';

  @override
  String pastNeedMore(String count) {
    return 'Answer at least $count periods for a firmer result.';
  }

  @override
  String pastCandidate(String time, String match) {
    return 'Time $time · match $match%';
  }

  @override
  String pastLagnas(String d1, String d9, String d10) {
    return 'Lagna $d1 · Navamsha $d9 · Dashamsha $d10';
  }

  @override
  String pastAvailable(String charts) {
    return 'Divisional charts the best-fitting times agree on, so they can be read: $charts';
  }

  @override
  String get pastAvailableNone =>
      'The best-fitting times do not yet agree on any divisional chart.';

  @override
  String get reportDetailed => 'Detailed Birth Chart Report';

  @override
  String get reportDetailedAbout =>
      'The full chart: all divisional charts, strengths, dashas, Jaimini and house-by-house reading, with sources.';

  @override
  String get reportComplete => 'Complete Birth Chart Report';

  @override
  String get reportCompleteAbout =>
      'The detailed chart with career, income, marriage, wealth, your questions and a fifteen year timeline; about a hundred pages.';

  @override
  String get dpContents => 'Contents';

  @override
  String get dpWhatTells => 'What this page tells you';

  @override
  String get dpSeparateSystem =>
      'This is a separate system; read it apart from the Parashari analysis.';

  @override
  String get dpSupports => 'Supports';

  @override
  String get dpWeakens => 'Weakens';

  @override
  String get dpNet => 'Net';

  @override
  String get dpMet => 'Supportive';

  @override
  String get dpPartly => 'Both sides';

  @override
  String get dpNotMet => 'Needs care';

  @override
  String get dpGood => 'Favourable';

  @override
  String get dpMixed => 'Mixed';

  @override
  String get dpCare => 'Take care';

  @override
  String get dpToneGood => 'Strong';

  @override
  String get dpToneMid => 'Medium';

  @override
  String get dpToneLow => 'Weak';

  @override
  String get dpRefMark => 'Required minimum';

  @override
  String get dpSource => 'Source';

  @override
  String get dpRetro => 'Retrograde';

  @override
  String get dpCombust => 'Combust';

  @override
  String get dpExalted => 'Exalted';

  @override
  String get dpDebilitated => 'Debilitated';

  @override
  String get dpLagnaShort => 'Asc';

  @override
  String get dpChartStyle => 'Chart style';

  @override
  String get dpNorth => 'North Indian';

  @override
  String get dpSouth => 'South Indian';

  @override
  String get dpEast => 'East Indian';

  @override
  String get dpIncludeKp => 'Include the KP section';

  @override
  String get dpIncludeLalKitab => 'Include the Lal Kitab section';

  @override
  String get dpOpenReport => 'Read the report';

  @override
  String get dpMore => 'More detail';

  @override
  String get karmaNatureTitle => 'Your nature, strengths and capacity';

  @override
  String get karmaCardWhat => 'What is weak';

  @override
  String get karmaCardWatch => 'What to watch';

  @override
  String get karmaCardWhy => 'Why the chart says so';

  @override
  String get karmaCardDaily => 'In daily life';

  @override
  String get karmaCardReduces => 'What it can reduce or delay';

  @override
  String get karmaCardActions => 'What you can do';

  @override
  String get karmaCardPractice => 'Supporting traditional practice (optional)';

  @override
  String get karmaCardImproves => 'What improves it over time';

  @override
  String get karmaCardPointer =>
      'The full guidance for this point appears earlier in this report.';

  @override
  String get karmaWhyComputed =>
      'This point comes from the calculation of the planetary positions in your chart.';

  @override
  String karmaWeakPlanet(String planet) {
    return '$planet is weak, which means its results come reduced, late or after more effort; they are not denied.';
  }

  @override
  String get karmaConsolidate =>
      'Challenging: a period to consolidate and grow slowly';

  @override
  String get karmaCondCurrentLevel =>
      'This holds if you keep to your current level and do not expand in a hurry.';

  @override
  String get karmaCondOwnRules =>
      'This holds if you keep following your own rules and written records.';

  @override
  String get karmaCondRest =>
      'This holds if you look after your sleep, food and rest.';

  @override
  String get karmaOffsetNote =>
      'Your resilience and experience can offset much of this caution, though the caution still applies.';

  @override
  String get karmaOffsetResilience =>
      'Your resilience can offset much of this caution, though the caution still applies.';

  @override
  String get karmaOffsetTrack =>
      'Your experience and track record can offset much of this caution, though the caution still applies.';

  @override
  String get karmaResilienceTitle => 'Resilience';

  @override
  String get karmaResilienceHigh => 'High';

  @override
  String get karmaResilienceMedium => 'Medium';

  @override
  String get karmaResilienceLow => 'To be built up with care';

  @override
  String get karmaTrackTitle => 'Your track record';

  @override
  String get karmaTrackNotGiven =>
      'You have not given your track record, so nothing has been assumed about it.';

  @override
  String karmaExperienceNote(String years) {
    return 'By the start of this period you will have about $years years of practice.';
  }

  @override
  String get karmaNaisargikaTitle => 'Current natural (naisargika) phase';

  @override
  String get karmaMaturityTitle => 'Planet maturity ages';

  @override
  String get karmaMaturityNote => 'Traditional practice — no BPHS verse.';

  @override
  String get karmaTrackYears => 'Years in this field (optional)';

  @override
  String get karmaTrackResults => 'Past results (optional)';

  @override
  String get karmaTrackGood => 'Good';

  @override
  String get karmaTrackMixed => 'Mixed';

  @override
  String get karmaTrackPoor => 'Poor';

  @override
  String get karmaTrackSystems => 'Systems you already have (optional)';

  @override
  String get karmaTrackSavings => 'Savings';

  @override
  String get karmaTrackRecords => 'Written records';

  @override
  String get karmaTrackRoutine => 'Fixed routine';

  @override
  String get karmaTrackRiskLimit => 'Risk limit';

  @override
  String get karmaTrackMentor => 'Mentor';

  @override
  String get karmaTrackHardTimes => 'How did past hard times go? (optional)';

  @override
  String get karmaTrackStronger => 'Recovered and grew stronger';

  @override
  String get karmaTrackRecovered => 'Recovered';

  @override
  String get karmaTrackRecovering => 'Still recovering';

  @override
  String get karmaTrackNoneYet => 'Not faced one yet';

  @override
  String get karmaTrackNote => 'Tell us briefly (optional)';

  @override
  String get planSeva => 'Seva';

  @override
  String get planSevaPlus => 'Seva Plus';

  @override
  String get planFamily => 'Family';

  @override
  String get updateMessage => 'New guidance for your chart is ready.';

  @override
  String get preDebitNotice =>
      'The next payment of your plan will be taken soon.';

  @override
  String get renewalReminder => 'Your yearly plan ends soon.';

  @override
  String get paymentReceipt => 'The receipt for your payment is ready.';

  @override
  String get renewalSkipped => 'The next renewal will be skipped.';

  @override
  String get sampleEnding =>
      'Your free month ends soon. Choose a plan if you want to continue.';

  @override
  String get sampleEnded =>
      'Your free month has ended. Choose a plan if you want to continue.';

  @override
  String get questionAnswered => 'The answer to your question is ready.';

  @override
  String get memberInvite => 'You are invited to join a family plan.';

  @override
  String get dataDeletionNotice => 'Your data will be deleted after 48 hours.';

  @override
  String upd_in_preDebit(String amount, String plan, String date) {
    return '$amount will be taken for the $plan plan on $date.';
  }

  @override
  String upd_in_renewal(String plan, String date) {
    return 'The yearly $plan plan ends on $date.';
  }

  @override
  String upd_in_receipt(String amount, String number) {
    return 'The receipt for $amount is ready (invoice $number).';
  }

  @override
  String get upd_inviteWithdraw => 'Withdraw my consent';

  @override
  String get upd_inviteWithdrawn =>
      'Your consent is withdrawn. No more messages will be made for this chart.';

  @override
  String get upd_inviteKeep =>
      'To withdraw your consent at any time, open this same link again.';

  @override
  String get whatsappQualityLow =>
      'WhatsApp quality is low; marketing messages are paused.';

  @override
  String get sampleUsed => 'This account has already used its free month.';

  @override
  String get skipInStore =>
      'This plan was bought in the Play Store or App Store; change it there.';

  @override
  String get nothingToSkip => 'There is no coming renewal to skip.';

  @override
  String get skipRefused =>
      'The payment service did not accept the skip. You can cancel the plan instead.';

  @override
  String get noPlan => 'A running plan is needed for this.';

  @override
  String get questionQuota =>
      'The written questions of this plan year are used up.';

  @override
  String get noFamilyPlan => 'The family plan is needed for this.';

  @override
  String get ownProfile => 'This is your own chart.';

  @override
  String get ageMismatch =>
      'The age choice does not match the birth date of the chart.';

  @override
  String get parentNeeded =>
      'For a member under 18, give the parent\'s name and relation.';

  @override
  String get familyFull => 'The family plan covers at most 4 people.';

  @override
  String get inviteExpired =>
      'This invitation link has expired. Ask for a new one.';

  @override
  String get con_email_updates => 'Guidance by email';

  @override
  String get con_email_updates_help =>
      'Email me about the dasha and transit changes in my chart.';

  @override
  String get con_whatsapp_updates => 'Guidance on WhatsApp';

  @override
  String get con_whatsapp_updates_help =>
      'Send WhatsApp messages about dasha and transit changes to my number. Reply STOP to end them at any time.';

  @override
  String get upd_title => 'My updates';

  @override
  String get upd_plan => 'My plan';

  @override
  String get upd_noPlan => 'No plan is running.';

  @override
  String upd_sampleRunning(String date) {
    return 'Your free month runs until $date. Nothing is charged by itself.';
  }

  @override
  String get upd_sampleStart => 'Try one month free';

  @override
  String get upd_sampleNote =>
      'No payment method is needed. At the end we ask; nothing converts by itself.';

  @override
  String upd_nextDebit(String amount, String date) {
    return 'Next payment $amount on $date, GST included.';
  }

  @override
  String get upd_skip => 'Skip the next renewal';

  @override
  String get upd_skipAsk => 'The next payment will not be taken.';

  @override
  String get upd_skipDone => 'The next renewal will be skipped.';

  @override
  String upd_questionsLeft(String used, String quota) {
    return 'Written questions: $used of $quota used.';
  }

  @override
  String get upd_settings => 'Update settings';

  @override
  String get upd_family => 'Family members';

  @override
  String get upd_questions => 'Written questions';

  @override
  String get upd_notice => 'Notice about your data';

  @override
  String get upd_messages => 'Messages';

  @override
  String get upd_noMessages => 'No messages yet.';

  @override
  String upd_source(String source) {
    return 'Source: $source';
  }

  @override
  String get upd_topics => 'Topics';

  @override
  String get upd_channels => 'Where to send';

  @override
  String get upd_ch_app => 'App';

  @override
  String get upd_ch_email => 'Email';

  @override
  String get upd_ch_whatsapp => 'WhatsApp';

  @override
  String get upd_t_career => 'Career and job';

  @override
  String get upd_t_business => 'Trade and business';

  @override
  String get upd_t_money => 'Money';

  @override
  String get upd_t_family => 'Family';

  @override
  String get upd_t_health_routine => 'Health routine';

  @override
  String get upd_t_education => 'Education';

  @override
  String get upd_t_property => 'Property';

  @override
  String get upd_maxPerMonth => 'Most messages in a month';

  @override
  String get upd_mercury => 'Mercury retrograde notices';

  @override
  String get upd_pause => 'Pause for 30 days';

  @override
  String upd_pausedUntil(String date) {
    return 'Messages are paused until $date.';
  }

  @override
  String get upd_resume => 'Resume';

  @override
  String get upd_deleteData => 'Delete my data after my plan ends';

  @override
  String get upd_deleteAsk =>
      'Your data will be deleted after a 48-hour notice.';

  @override
  String upd_deleteOn(String date) {
    return 'Your data will be deleted on $date.';
  }

  @override
  String get upd_keepMine => 'Cancel the deletion';

  @override
  String get upd_memberAdd => 'Start updates for this member';

  @override
  String get upd_memberPermission =>
      'I have this person\'s permission to use their details.';

  @override
  String get upd_memberMinor => 'The member is under 18';

  @override
  String get upd_memberContact => 'Member\'s email or phone';

  @override
  String get upd_parentName => 'Parent\'s name';

  @override
  String get upd_parentRelation => 'Relation to the member';

  @override
  String get upd_parentNote => 'As the parent, I consent for this child.';

  @override
  String get upd_memberInvited => 'Invited; waiting for the member\'s consent.';

  @override
  String get upd_memberActive => 'Updates are on.';

  @override
  String get upd_memberDeclined => 'The member declined.';

  @override
  String get upd_memberWithdrawn => 'Consent was withdrawn.';

  @override
  String get upd_noMembers => 'Save a family member\'s kundli first.';

  @override
  String get upd_inviteSent =>
      'The invitation was sent to the member\'s email or phone.';

  @override
  String upd_inviteBy(String inviter, String about) {
    return '$inviter invited you, for the chart of $about.';
  }

  @override
  String get upd_sendCode => 'Send me a code';

  @override
  String get upd_codeSent => 'The code was sent.';

  @override
  String get upd_inviteCode => '6-digit code';

  @override
  String get upd_inviteTitle => 'Family invitation';

  @override
  String upd_inviteAgree(String inviter) {
    return 'I consent to messages based on my chart being prepared and sent to $inviter.';
  }

  @override
  String get upd_inviteDone => 'Thank you. Your consent is recorded.';

  @override
  String get upd_ask => 'Ask';

  @override
  String get upd_askHint => 'Your question';

  @override
  String get upd_answerEngine => 'Written by the system';

  @override
  String get upd_answerAstrologer => 'Reviewed by an astrologer';

  @override
  String get upd_answerWaiting => 'The answer is being reviewed.';

  @override
  String get upd_answerFailed => 'It could not be answered.';

  @override
  String get upd_gst => 'Prices shown include GST.';

  @override
  String get upd_planSeva_about =>
      'Updates in the app and by email, and a monthly digest.';

  @override
  String get upd_planSevaPlus_about =>
      'Seva plus WhatsApp, birthday varshaphal, 6 written questions a year and muhurta.';

  @override
  String get upd_planFamily_about =>
      'Seva Plus for up to 4 people in one account.';

  @override
  String get contactNeeded =>
      'Enter the member\'s email address or phone number.';

  @override
  String get ownContact =>
      'That is your own email or phone; enter the member\'s own.';

  @override
  String get contactUnreachable =>
      'We could not send a message to that address now.';

  @override
  String get codeNeeded => 'Enter the code that was sent to you.';

  @override
  String get cpTitle => 'More about you (optional)';

  @override
  String get cpHelp =>
      'What you give is saved in the profile, and the complete report is written for your situation.';

  @override
  String get cpBadValue => 'Check this value';

  @override
  String get cpNotGiven => 'Not given';

  @override
  String get cpFix => 'Correct the marked entries under More about you.';

  @override
  String get cpWork => 'Education and work';

  @override
  String get cpEducation => 'Education';

  @override
  String get cpProfession => 'Profession';

  @override
  String get cpExperience => 'Experience (years)';

  @override
  String get cpRole => 'Current role';

  @override
  String get cpEmployer => 'Job, business or both?';

  @override
  String get cpEmployer_job => 'Job';

  @override
  String get cpEmployer_business => 'Business';

  @override
  String get cpEmployer_both => 'Both';

  @override
  String get cpFamilyBusiness => 'Family business (if any)';

  @override
  String get cpBusinessKind => 'Type of business';

  @override
  String get cpBusinessRunBy => 'Who runs it?';

  @override
  String get cpBusinessWish => 'Your wish for it';

  @override
  String get cpWish_join => 'Join it';

  @override
  String get cpWish_expand => 'Expand it';

  @override
  String get cpWish_no => 'Not to join';

  @override
  String get cpResidence => 'Residence';

  @override
  String get cpCountry => 'Country of residence';

  @override
  String get cpAbroad => 'Living abroad';

  @override
  String get cpAbroad_living => 'Living abroad now';

  @override
  String get cpAbroad_planning => 'Planning to';

  @override
  String get cpAbroad_no => 'No plan';

  @override
  String get cpMarital => 'Marital status and family';

  @override
  String get cpMarital_single => 'Single';

  @override
  String get cpMarital_married => 'Married';

  @override
  String get cpMarital_separated => 'Separated';

  @override
  String get cpMarital_widowed => 'Widowed';

  @override
  String get cpSpouseProfession => 'Spouse\'s profession';

  @override
  String get cpChildren => 'Number of children';

  @override
  String get cpChildYears => 'Children\'s birth years (separated by commas)';

  @override
  String get cpTrading => 'Trading or investing experience';

  @override
  String get cpTrading_none => 'None';

  @override
  String get cpTrading_learning => 'Learning';

  @override
  String get cpTrading_practising => 'Practising';

  @override
  String get cpTrading_active => 'Active';

  @override
  String get cpTradingYears => 'Trading experience (years)';

  @override
  String get cpEvents => 'Past life events (up to 5)';

  @override
  String get cpEventsHelp =>
      'Give the month and year; the timing method is checked against these events.';

  @override
  String get cpAddEvent => 'Add an event';

  @override
  String get cpBadEvent =>
      'Give the month and year of each event, or remove the row.';

  @override
  String get cpEvent_first_job => 'First job';

  @override
  String get cpEvent_job_change => 'Job change';

  @override
  String get cpEvent_marriage => 'Marriage';

  @override
  String get cpEvent_move_abroad => 'Move abroad';

  @override
  String get cpEvent_child_birth => 'Birth of a child';

  @override
  String get cpEvent_business_start => 'Business start';

  @override
  String get cpEvent_property => 'Property purchase';

  @override
  String get cpQuestions => 'Your questions for the report (up to 5)';

  @override
  String get cpCompare => 'Compare with another report';

  @override
  String get cpCompareHelp =>
      'Give the values you got elsewhere; the report shows what matches and why anything differs.';

  @override
  String get cpLagnaSign => 'Lagna sign';

  @override
  String get cpLagnaDegree => 'Lagna degree (0 to under 30)';

  @override
  String get cpNakshatra => 'Moon nakshatra';

  @override
  String get cpBalanceLord => 'Mahadasha at birth';

  @override
  String get cpNeedLord => 'Choose the planet of the dasha balance.';

  @override
  String get cpYears => 'Years';

  @override
  String get cpMonths => 'Months';

  @override
  String get cpDays => 'Days';

  @override
  String get creditBuysRealtime =>
      'This credit pays for live consultations only; it cannot buy reports or subscriptions.';

  @override
  String get creditBuysWeb =>
      'This credit pays for live consultations, and for reports and other digital items on the website only.';

  @override
  String get creditBuysPlay =>
      'This credit pays for live consultations, and for reports and other digital items on Android and the website, not on iPhone.';

  @override
  String get sharePdf =>
      'Short copy to share (without health, marriage, children and your questions)';

  @override
  String get comingLater => 'Coming later';

  @override
  String choosePlanPeriod(String days) {
    return 'Choose: every $days days';
  }

  @override
  String renewsAt(String days, String amount) {
    return 'Renews every $days days at $amount until you cancel.';
  }

  @override
  String renewsRegular(String days, String amount) {
    return 'Renews every $days days until you cancel. The regular price of this plan is $amount.';
  }

  @override
  String get seePlans => 'See plans';

  @override
  String get seeReports => 'See reports';

  @override
  String get walletUse =>
      'Wallet credit is used for chat, call and video consultations. Before you pay, the price details say what else it can buy.';

  @override
  String walletNeeded(String amount) {
    return 'To continue, add at least $amount.';
  }

  @override
  String walletAddItem(String amount) {
    return 'Add $amount to wallet';
  }

  @override
  String get walletHistory => 'Wallet history';

  @override
  String get walletNoHistory => 'No wallet transactions yet.';

  @override
  String get txnRecharge => 'Money added';

  @override
  String get txnSpend => 'Spent';

  @override
  String get txnHold => 'Set aside for a consultation';

  @override
  String get txnRelease => 'Returned after a consultation';

  @override
  String get txnRefund => 'Refund';

  @override
  String get txnTakenBack => 'Taken back';

  @override
  String get txnSentForRefund => 'Sent for refund';

  @override
  String get txnAdjustment => 'Adjustment';

  @override
  String get shareInvoice => 'Share invoice';

  @override
  String get copied => 'Copied';

  @override
  String get shareCode => 'Share code';

  @override
  String shareCodeText(String code) {
    return 'My referral code: $code';
  }

  @override
  String get clearFilters => 'Clear all';

  @override
  String get notOnlineNow =>
      'Not available for an instant consultation right now.';

  @override
  String walletDeducts(String amount) {
    return '$amount per minute is taken from your wallet.';
  }

  @override
  String get topUpContinue => 'Add money and continue';

  @override
  String get consentNeededHint => 'Tick the consent above to share the kundli.';

  @override
  String get findAstrologer => 'Find an astrologer';

  @override
  String get viewAstrologer => 'See the astrologer\'s profile';

  @override
  String get noOrders => 'You have no orders yet.';

  @override
  String get goToShop => 'Go to the shop';

  @override
  String get liveEmpty => 'No live sessions are scheduled right now.';

  @override
  String get upd_addKundli => 'Add a kundli';

  @override
  String get upd_noQuestions =>
      'Your account has no written questions now. Some plans include them.';

  @override
  String get matchingAdults =>
      'Matching and a marriage muhurta are read only for people who have completed 18 years. Please check the birth date.';

  @override
  String get p17Ai => 'AI';

  @override
  String get p17NotOpen => 'This service is not open yet.';

  @override
  String get p17None => 'Nothing here yet.';

  @override
  String get p17Any => 'Any';

  @override
  String get p17Save => 'Save';

  @override
  String get p17Saved => 'Saved.';

  @override
  String get p17Edit => 'Edit';

  @override
  String get p17Back => 'Previous step';

  @override
  String get p17Continue => 'Continue';

  @override
  String get p17SaveContinue => 'Save and continue';

  @override
  String get p17FillRequired => 'Please fill in all the required details.';

  @override
  String get p17BadTime =>
      'Write times as hour:minute, with the start before the end.';

  @override
  String get p17JoinTitle => 'Join as a service partner';

  @override
  String get p17JoinIntro =>
      'You can join as an astrologer, a purohit or both. Every step is saved, so you can stop and resume later.';

  @override
  String get p17Role_astrologer => 'Astrologer';

  @override
  String get p17Role_purohit => 'Purohit';

  @override
  String get p17Both => 'Both';

  @override
  String p17Step(String n, String total) {
    return 'Step $n of $total';
  }

  @override
  String get p17Step_roles => 'Roles';

  @override
  String get p17Step_identity => 'About you';

  @override
  String get p17Step_documents => 'Bank, PAN and agreement';

  @override
  String get p17Step_purohit => 'Purohit details';

  @override
  String get p17Step_rites => 'Rites and dakshina';

  @override
  String get p17Step_references => 'References';

  @override
  String get p17Step_temple => 'Temple authorisation';

  @override
  String get p17Step_areas => 'Service area';

  @override
  String get p17Step_hours => 'Availability';

  @override
  String get p17Step_astrologer => 'Astrologer details';

  @override
  String get p17Step_done => 'Your application';

  @override
  String get p17DisplayName => 'Name shown to people';

  @override
  String get p17Languages => 'Which languages do you serve in?';

  @override
  String get p17Experience => 'Experience (years)';

  @override
  String get p17PhotoLink => 'Photo link (optional, https)';

  @override
  String p17Bio(String lang) {
    return 'About you ($lang)';
  }

  @override
  String get p17PublicListing => 'Show me in the public listing';

  @override
  String get p17PublicListingHelp =>
      'Without your consent your name does not appear on the district pages of the website.';

  @override
  String get p17ReferredBy => 'Referral code from someone (optional)';

  @override
  String p17ReferralCode(String code) {
    return 'Your referral code: $code';
  }

  @override
  String get p17DocumentsHelp =>
      'A bank account or UPI and a PAN are needed to pay you. They are stored securely and are not shown again.';

  @override
  String get p17AccountName => 'Account holder\'s name';

  @override
  String get p17AccountNumber => 'Account number';

  @override
  String get p17Ifsc => 'IFSC code';

  @override
  String get p17Upi => 'UPI ID';

  @override
  String get p17Pan => 'PAN';

  @override
  String get p17BankSaved =>
      'Bank details are already saved. Fill them in again only to change them.';

  @override
  String get p17PanSaved => 'The PAN is already saved.';

  @override
  String get p17AgreementSummary =>
      'Under the agreement the commission is shown beforehand, rates are published, there is no pressure to sell remedies, and no money is taken from customers outside the app.';

  @override
  String get p17Agree => 'I have read the agreement and I accept it.';

  @override
  String get p17Agreed => 'You have accepted the current agreement.';

  @override
  String get p17AgreeNeeded => 'Accept the agreement to continue.';

  @override
  String p17AgreementVersion(String version) {
    return 'Agreement version $version accepted.';
  }

  @override
  String get p17Traditions => 'Shakha / tradition';

  @override
  String get p17Tradition_rigvedi => 'Rigvedi';

  @override
  String get p17Tradition_yajurvedi => 'Yajurvedi';

  @override
  String get p17Tradition_samavedi => 'Samavedi';

  @override
  String get p17Tradition_atharvavedi => 'Atharvavedi';

  @override
  String get p17Tradition_other => 'Other';

  @override
  String get p17BasePlace => 'Your town or city';

  @override
  String get p17Radius => 'Home-visit radius (km; 0 means no home visits)';

  @override
  String get p17OnlineSankalp => 'I offer online sankalp';

  @override
  String get p17Accepting => 'I am taking new bookings';

  @override
  String get p17RitesHelp =>
      'Choose the rites you perform. Keep each dakshina within the range shown.';

  @override
  String get p17ChooseRite => 'Choose at least one rite.';

  @override
  String p17DakshinaRange(String min, String max) {
    return 'Dakshina range: $min to $max';
  }

  @override
  String get p17Dakshina => 'Dakshina (₹)';

  @override
  String get p17Samagri => 'Samagri';

  @override
  String get p17SamagriIncluded => 'Samagri included in the dakshina';

  @override
  String get p17Travel => 'Travel';

  @override
  String get p17Temple => 'Temple';

  @override
  String get p17NoTemple => 'No temple';

  @override
  String get p17TempleHelp =>
      'If a rite is performed at a named temple, add the trust\'s written authorisation. The temple\'s name is not shown until it is checked. Otherwise, continue.';

  @override
  String get p17TempleName => 'Temple name';

  @override
  String get p17UploadLetter => 'Upload the authorisation';

  @override
  String get p17Temple_pending => 'Being checked';

  @override
  String get p17Temple_verified => 'Verified';

  @override
  String get p17Temple_rejected => 'Not accepted';

  @override
  String get p17ReferencesHelp =>
      'Name people such as a temple trustee, a guru or a regular client. Our staff will phone them.';

  @override
  String p17Reference(String n) {
    return 'Reference $n';
  }

  @override
  String get p17ReferenceRelation => 'How they know you';

  @override
  String get p17Phone => 'Phone number';

  @override
  String get p17AreasHelp => 'Add the districts or talukas you serve.';

  @override
  String get p17AreaSearch => 'Search for a town or city';

  @override
  String p17AreaChosen(String district, String state) {
    return 'District: $district, $state';
  }

  @override
  String get p17Taluka => 'Taluka (optional)';

  @override
  String get p17AddArea => 'Add area';

  @override
  String get p17HoursHelp =>
      'Give the hours of each day (India time). A day left empty counts as not available.';

  @override
  String get p17From => 'From';

  @override
  String get p17To => 'To';

  @override
  String get p17BlockedDates => 'Dates you are away';

  @override
  String get p17AddDate => 'Add date';

  @override
  String get p17AstrologerHelp =>
      'First complete the astrologer application, test and rates. Save here once you have applied.';

  @override
  String get p17AstrologerApply => 'Open the astrologer application';

  @override
  String get p17IntroOptIn => 'Offer intro sessions to new customers';

  @override
  String get p17IntroOptInHelp =>
      'You earn nothing for intro minutes, and the platform pays nothing for them.';

  @override
  String get p17InPersonFee => 'Fee for a visit at your place (₹, optional)';

  @override
  String get p17InPersonFeeHelp => 'Leave empty to offer no visits.';

  @override
  String get p17OfficeAddress => 'Address for visits';

  @override
  String get p17OfficeAddressHelp =>
      'Customers see the address only after they have paid for the booking.';

  @override
  String get p17SaveInPerson => 'Save visit details';

  @override
  String get p17ApplicationSent =>
      'We have your application. The status of each role changes here as it is checked.';

  @override
  String get p17RoleStatus_applied => 'Applied';

  @override
  String get p17RoleStatus_test => 'Test to be taken';

  @override
  String get p17RoleStatus_checks => 'Being checked';

  @override
  String get p17RoleStatus_interview => 'Interview';

  @override
  String get p17RoleStatus_approved => 'Approved';

  @override
  String get p17RoleStatus_rejected => 'Not approved';

  @override
  String get p17RoleStatus_suspended => 'Suspended';

  @override
  String get p17Dashboard => 'Partner dashboard';

  @override
  String get p17EditApplication => 'Edit application and details';

  @override
  String get p17CommissionTitle => 'Commission';

  @override
  String get p17Commission => 'Commission';

  @override
  String get p17Kind_session => 'Chat and call sessions';

  @override
  String get p17Kind_appointment => 'Appointments';

  @override
  String get p17Kind_in_person => 'Visits in person';

  @override
  String get p17Kind_rite => 'Pujas and rites';

  @override
  String get p17PujaBookings => 'Puja and visit bookings';

  @override
  String get p17Calendar => 'Calendar';

  @override
  String get p17Earnings => 'Earnings and payouts';

  @override
  String get p17Outstanding => 'To be paid';

  @override
  String get p17Paid => 'Paid out';

  @override
  String get p17Documents => 'Documents and agreement';

  @override
  String get p17Kyc => 'Identity check';

  @override
  String get p17Kyc_none => 'Not started';

  @override
  String get p17Kyc_pending => 'Pending';

  @override
  String get p17Kyc_verified => 'Verified';

  @override
  String get p17Nearby => 'Astrologers and purohits in your area';

  @override
  String get p17NearbyTab => 'Nearby';

  @override
  String get p17RoleFilter => 'Role';

  @override
  String get p17Rite => 'Rite';

  @override
  String p17UpTo(String price) {
    return 'Up to $price';
  }

  @override
  String get p17Day => 'Available on';

  @override
  String get p17SortDistance => 'Distance: nearest first';

  @override
  String get p17ComingSoon =>
      'Coming soon in this area. If you are a service partner, please join.';

  @override
  String p17Km(String km) {
    return '$km km';
  }

  @override
  String p17PriceFrom(String price) {
    return 'From $price';
  }

  @override
  String get p17Badge_kyc => 'Identity checked';

  @override
  String get p17Badge_references => 'References checked';

  @override
  String get p17Badge_test => 'Test passed';

  @override
  String p17IntroOffer(String price, String minutes) {
    return 'Intro session: $price, up to $minutes minutes';
  }

  @override
  String p17IntroLeft(String count) {
    return 'Intro sessions you have left: $count';
  }

  @override
  String get p17StartIntro => 'Start an intro session';

  @override
  String p17AtTemple(String name) {
    return 'Temple: $name';
  }

  @override
  String get p17Connect => 'Connect and book';

  @override
  String get p17ContactAfterBooking =>
      'Phone numbers and addresses are shown only after a confirmed booking, and only what it needs.';

  @override
  String p17InPerson(String price) {
    return 'Book a visit in person ($price)';
  }

  @override
  String get p17InPersonTitle => 'Visit in person';

  @override
  String p17BookRite(String name) {
    return 'Book $name';
  }

  @override
  String get p17BookPuja => 'Book a puja or rite';

  @override
  String get p17MyBookings => 'My bookings';

  @override
  String get p17NoBookings => 'No bookings yet.';

  @override
  String get p17Booking => 'Booking';

  @override
  String get p17FamilyBrings => 'The family provides';

  @override
  String get p17PurohitBrings => 'The purohit brings';

  @override
  String get p17Mode_home => 'At home';

  @override
  String get p17Mode_temple => 'At a temple';

  @override
  String get p17Mode_online => 'Online sankalp';

  @override
  String get p17MuhurtaPlace => 'Place for the muhurta';

  @override
  String get p17SuggestDates => 'Suggest muhurta dates';

  @override
  String get p17ChooseDate => 'Choose a date';

  @override
  String get p17TimeIndia => 'Time (India time)';

  @override
  String get p17Nri => 'I am booking from outside India';

  @override
  String get p17PayerZone => 'Your time zone';

  @override
  String get p17FindPurohit => 'Find a purohit';

  @override
  String get p17NoPurohit =>
      'No purohit matches this date and area. Please try another date.';

  @override
  String get p17AddressLine => 'Address';

  @override
  String get p17AddressLine2 => 'Locality (optional)';

  @override
  String get p17City => 'Town or city';

  @override
  String get p17Pincode => 'PIN code';

  @override
  String get p17SankalpNames => 'Family names for the sankalp';

  @override
  String get p17Gotra => 'Gotra';

  @override
  String get p17PlatformFee => 'Platform service fee';

  @override
  String get p17FeeTax => 'GST on the service fee';

  @override
  String get p17ConsultFee => 'Consultation fee';

  @override
  String get p17AddressAfterPay => 'The address is shown after payment.';

  @override
  String get p17TermsTitle => 'Cancellation and refunds';

  @override
  String p17TermsAccept(String hours) {
    return 'The purohit accepts within $hours hours; otherwise the booking is offered to another or refunded.';
  }

  @override
  String get p17TermsFreeCancel => 'A cancellation is refunded in full.';

  @override
  String p17TermsCancel(String hours, String percent) {
    return 'Cancelling is free until $hours hours before the rite; after that $percent% is kept. If the platform cancels, it pays the same charge.';
  }

  @override
  String p17TermsProof(String hours) {
    return 'For online and overseas bookings a photo or video is provided within $hours hours.';
  }

  @override
  String get p17TermsRefund =>
      'If the rite is not performed or the proof is missing, you are refunded in full.';

  @override
  String get p17Status_awaiting_payment => 'Waiting for payment';

  @override
  String get p17Status_offered => 'Waiting to be accepted';

  @override
  String get p17Status_accepted => 'Accepted';

  @override
  String get p17Status_done => 'Marked as done';

  @override
  String get p17Status_completed => 'Completed';

  @override
  String get p17Status_cancelled => 'Cancelled';

  @override
  String get p17Status_refunded => 'Refunded';

  @override
  String get p17Status_disputed => 'Under review';

  @override
  String get p17FamilyTime => 'Family\'s time';

  @override
  String get p17PayerTime => 'Your time';

  @override
  String get p17When => 'When';

  @override
  String get p17Place => 'Place';

  @override
  String get p17YourShare => 'Your share';

  @override
  String get p17AcceptBy => 'Accept by';

  @override
  String get p17Contact => 'Contact';

  @override
  String get p17Proof => 'Proof of completion';

  @override
  String p17ProofDue(String time) {
    return 'The proof is due by $time.';
  }

  @override
  String get p17ViewProof => 'View proof';

  @override
  String get p17Video => 'A video has been uploaded.';

  @override
  String get p17UploadProof => 'Upload a photo or video';

  @override
  String get p17MarkDone => 'Mark as done';

  @override
  String get p17ConfirmAsk => 'Was the rite performed?';

  @override
  String get p17ConfirmYes => 'Yes, it was';

  @override
  String get p17ConfirmNo => 'No, there is a problem';

  @override
  String get p17CancelBooking => 'Cancel booking';

  @override
  String get p17CancelAsk => 'Cancel this booking?';

  @override
  String p17CancelRefund(String amount) {
    return 'You would get back $amount.';
  }

  @override
  String get p17Rate => 'Rate the booking';

  @override
  String get p17SendRating => 'Send rating';

  @override
  String get p17Ancestors => 'Ancestors\' tithi';

  @override
  String get p17AncestorsHelp =>
      'Add family members who have passed away. You are reminded 7 days and 1 day before the shraddha tithi.';

  @override
  String get p17AddAncestor => 'Add an ancestor';

  @override
  String get p17RemoveAncestor => 'Remove this entry?';

  @override
  String get p17Relation => 'Relation';

  @override
  String get p17ObservingCity => 'City where it is observed';

  @override
  String get p17MonthSystem => 'Month system';

  @override
  String get p17Amanta => 'Amanta';

  @override
  String get p17Purnimanta => 'Purnimanta';

  @override
  String get p17KnowDeath => 'I know the date of death';

  @override
  String get p17KnowTithi => 'I know the tithi';

  @override
  String get p17KnowNothing => 'I do not know the tithi';

  @override
  String get p17DeathDate => 'Date of death';

  @override
  String get p17DeathTime => 'Time of death (optional)';

  @override
  String get p17DeathPlace => 'Place of death';

  @override
  String get p17PakshaLabel => 'Paksha';

  @override
  String get p17TithiLabel => 'Tithi';

  @override
  String get p17MonthLabel => 'Lunar month';

  @override
  String get p17Paksha_shukla => 'Shukla paksha';

  @override
  String get p17Paksha_krishna => 'Krishna paksha';

  @override
  String get p17Purnima => 'Purnima';

  @override
  String get p17Amavasya => 'Amavasya';

  @override
  String get p17Tithi_1 => 'Pratipada';

  @override
  String get p17Tithi_2 => 'Dwitiya';

  @override
  String get p17Tithi_3 => 'Tritiya';

  @override
  String get p17Tithi_4 => 'Chaturthi';

  @override
  String get p17Tithi_5 => 'Panchami';

  @override
  String get p17Tithi_6 => 'Shashthi';

  @override
  String get p17Tithi_7 => 'Saptami';

  @override
  String get p17Tithi_8 => 'Ashtami';

  @override
  String get p17Tithi_9 => 'Navami';

  @override
  String get p17Tithi_10 => 'Dashami';

  @override
  String get p17Tithi_11 => 'Ekadashi';

  @override
  String get p17Tithi_12 => 'Dwadashi';

  @override
  String get p17Tithi_13 => 'Trayodashi';

  @override
  String get p17Tithi_14 => 'Chaturdashi';

  @override
  String get p17LunarMonth_chaitra => 'Chaitra';

  @override
  String get p17LunarMonth_vaishakha => 'Vaishakha';

  @override
  String get p17LunarMonth_jyeshtha => 'Jyeshtha';

  @override
  String get p17LunarMonth_ashadha => 'Ashadha';

  @override
  String get p17LunarMonth_shravana => 'Shravana';

  @override
  String get p17LunarMonth_bhadrapada => 'Bhadrapada';

  @override
  String get p17LunarMonth_ashwina => 'Ashwin';

  @override
  String get p17LunarMonth_kartika => 'Kartika';

  @override
  String get p17LunarMonth_margashirsha => 'Margashirsha';

  @override
  String get p17LunarMonth_pausha => 'Pausha';

  @override
  String get p17LunarMonth_magha => 'Magha';

  @override
  String get p17LunarMonth_phalguna => 'Phalguna';

  @override
  String get p17Remind => 'Send reminders';

  @override
  String p17Observed(String month, String tithi, String paksha) {
    return 'Shraddha tithi: $month month, $tithi, $paksha';
  }

  @override
  String get p17TithiUnknown =>
      'When the tithi is not known, shraddha can be done on Sarva Pitru Amavasya.';

  @override
  String get p17NextShraddha => 'Next shraddha';

  @override
  String get p17PitruPaksha => 'Pitru Paksha day';

  @override
  String get p17SarvaPitru => 'Sarva Pitru Amavasya';

  @override
  String p17Candidates(String dates) {
    return 'Possible days: $dates';
  }

  @override
  String get p17BookShraddha => 'Book a purohit for shraddha';

  @override
  String get p17Board => 'Family board';

  @override
  String get p17NoMembers =>
      'Add your family members\' profiles to see the board.';

  @override
  String get p17ConsentNeeded =>
      'Details appear here once this member has given their own consent.';

  @override
  String get p17Saturn => 'Saturn';

  @override
  String get p17NextChange => 'Next change';

  @override
  String get p17NextVrat => 'Next vrat';

  @override
  String get p17NextBirthday => 'Next tithi birthday';

  @override
  String get p17FullReport => 'Open the full report';

  @override
  String get p17MemberSettings => 'Choose vrats, festivals and city';

  @override
  String get p17Vrats => 'Vrats';

  @override
  String get p17ShowTithiBirthday => 'Show the tithi birthday';

  @override
  String get p17Names => 'Baby names by nakshatra';

  @override
  String get p17BabyProfile => 'Baby\'s profile';

  @override
  String get p17AllNames => 'All names';

  @override
  String get p17Boy => 'Boy';

  @override
  String get p17Girl => 'Girl';

  @override
  String get p17Unisex => 'Either';

  @override
  String get p17Syllable => 'Starting syllable';

  @override
  String get p17Syllables => 'Traditional syllables';

  @override
  String get p17SearchMeaning => 'Search name or meaning';

  @override
  String p17NakshatraLine(String name, String pada) {
    return 'Birth nakshatra: $name, pada $pada';
  }

  @override
  String get p17Source => 'Source';

  @override
  String get p17BookNaming => 'Book a purohit for the naming ceremony';

  @override
  String get p17SaveShortlist => 'Save shortlist';

  @override
  String get p17ShareShortlist => 'Share with family by link';

  @override
  String get p17CopyLink => 'Copy link';

  @override
  String get p17Shared => 'Shared by link';

  @override
  String get p17Held => 'Held for review';

  @override
  String p17TeleManas(String number) {
    return 'Call Tele-MANAS $number';
  }

  @override
  String p17Emergency(String number) {
    return 'Call emergency $number';
  }

  @override
  String get p17SecondOpinion => 'Second opinion';

  @override
  String get p17SecondOpinionHelp =>
      'Write a claim someone else made. Each factor is checked against your chart.';

  @override
  String get p17Claim => 'What were you told?';

  @override
  String get p17Check => 'Check against the chart';

  @override
  String get p17Claim_present => 'Present';

  @override
  String get p17Claim_not_present => 'Not present';

  @override
  String get p17Claim_depends => 'Depends on the method';

  @override
  String get p17Claim_not_checked => 'Not checked';

  @override
  String get p17Strength_strong => 'Strong';

  @override
  String get p17Strength_moderate => 'Moderate';

  @override
  String get p17Strength_weak => 'Weak';

  @override
  String p17AskReview(String price) {
    return 'Ask an astrologer to review ($price)';
  }

  @override
  String get p17ReviewAsked => 'A review has been asked for.';

  @override
  String get p17ReviewDone => 'The astrologer\'s review is done.';

  @override
  String get p17Diary => 'Prediction diary';

  @override
  String get p17DiaryHelp =>
      'This diary is private. When a prediction\'s window ends you are asked what happened.';

  @override
  String get p17AddPrediction => 'Add a prediction';

  @override
  String get p17SourceLabel => 'Who said it?';

  @override
  String get p17Source_app => 'This app';

  @override
  String get p17Source_other => 'Another astrologer';

  @override
  String get p17Source_self => 'Myself';

  @override
  String get p17TopicLabel => 'Topic';

  @override
  String get p17Topic_career => 'Career';

  @override
  String get p17Topic_business => 'Business';

  @override
  String get p17Topic_money => 'Money';

  @override
  String get p17Topic_family => 'Family';

  @override
  String get p17Topic_health_routine => 'Health routine';

  @override
  String get p17Topic_education => 'Education';

  @override
  String get p17Topic_property => 'Property';

  @override
  String get p17Topic_other => 'Other';

  @override
  String get p17PredictionText => 'What was said?';

  @override
  String get p17Window => 'When should it happen?';

  @override
  String get p17AggregateOptIn =>
      'Let this entry count, without my name, in overall figures';

  @override
  String get p17AppRecord => 'How this app\'s guidance worked for you';

  @override
  String p17AppRecordLine(String yes, String partly, String no, String open) {
    return 'Yes: $yes, partly: $partly, no: $no, open: $open';
  }

  @override
  String get p17DidItHappen => 'Did it happen?';

  @override
  String get p17Outcome_yes => 'Yes';

  @override
  String get p17Outcome_partly => 'Partly';

  @override
  String get p17Outcome_no => 'No';

  @override
  String p17NoteShraddha(String date) {
    return 'The shraddha tithi is on $date.';
  }

  @override
  String p17NoteSarvaPitru(String date) {
    return 'Sarva Pitru Amavasya is on $date.';
  }

  @override
  String p17NoteFamily(String date) {
    return 'A family date falls on $date.';
  }

  @override
  String get p17NotePrediction =>
      'A prediction\'s window has ended. Record what happened.';

  @override
  String get p17SessionCredit => 'Money for live sessions with a person';

  @override
  String get p17SessionCreditHelp =>
      'This money can only pay for live chat, voice or video with an astrologer, never for reports, subscriptions or AI.';

  @override
  String get badContent => 'Please check what you entered.';

  @override
  String get careFirst =>
      'We will not check this astrologically just now. Please talk to someone you trust, or call Tele-MANAS on 14416.';

  @override
  String get consentNeeded => 'This member\'s consent is needed first.';

  @override
  String get notAvailable => 'This is not available just now.';

  @override
  String get tooMany => 'No more can be added. Please remove one first.';

  @override
  String get endedBy_introEnded =>
      'Ended because the intro session time was over.';

  @override
  String get p17Counsellor => 'Talk to a counsellor';

  @override
  String get p17AnswerNote => 'Note (optional)';

  @override
  String p17Dasha_maha(String planet) {
    return 'Mahadasha: $planet';
  }

  @override
  String p17Dasha_antar(String planet) {
    return 'Antardasha: $planet';
  }

  @override
  String p17Dasha_pratyantar(String planet) {
    return 'Pratyantar dasha: $planet';
  }

  @override
  String get p17Demand => 'Coming muhurta days';

  @override
  String p17DemandLine(String count) {
    return 'Bookings in your districts: $count';
  }

  @override
  String get p17SaveVideo => 'Save the video';

  @override
  String p17TermsAcceptAstrologer(String hours) {
    return 'The astrologer accepts within $hours hours; otherwise you are refunded.';
  }

  @override
  String get bookingInPerson => 'In-person consultation';

  @override
  String get serviceBooking => 'Service booking';

  @override
  String get sessionCredit =>
      'Credit for one-to-one sessions with an astrologer';

  @override
  String get partnerNotAvailable =>
      'This service partner is not available at that time. Choose another time or another partner.';

  @override
  String get modeNotOffered => 'This rite is not offered in that way.';

  @override
  String get bookingState =>
      'This cannot be done in the booking\'s present state.';

  @override
  String get proofNeeded =>
      'The photo or video of the rite has not arrived yet.';

  @override
  String get proofBadFile =>
      'This file cannot be accepted. Send a JPG, PNG or MP4 file.';

  @override
  String get cancelInBookings => 'Cancel this from your bookings page.';

  @override
  String get bookingOpen =>
      'Complete or cancel your open bookings before deleting the account.';

  @override
  String get partnerMoneyOwed =>
      'There is money still owed to you. The account can be deleted after it is paid.';

  @override
  String get introNotOffered =>
      'This astrologer does not offer an introductory session.';

  @override
  String get introUsed => 'You have already used your introductory session.';

  @override
  String get notPartner => 'You have not registered as a service partner yet.';

  @override
  String get astrologerApplicationNeeded =>
      'Please fill in the astrologer application first.';

  @override
  String get badRite => 'This rite cannot be chosen at present.';

  @override
  String get badTemple =>
      'Only a temple whose authorisation has been verified can be chosen.';

  @override
  String get badArea => 'Please choose a district and state from the list.';

  @override
  String get badTradition => 'Please choose a tradition from the list.';

  @override
  String get badReferralCode => 'This referral code was not found.';

  @override
  String get tooManyReferences => 'No more references can be added.';

  @override
  String get officeAddressNeeded =>
      'Please enter your office address for in-person consultations.';

  @override
  String get partnerStatus =>
      'The status of your service partner application has changed.';

  @override
  String get web_join => 'Join as a service partner';

  @override
  String get web_joinIntro =>
      'Register as an astrologer, a purohit or both. You can apply from any district in India, and one person can take both roles.';

  @override
  String get web_joinWho => 'Who can join';

  @override
  String get web_roleAstrologer => 'Astrologer';

  @override
  String get web_rolePurohit => 'Purohit';

  @override
  String get web_joinWhoAstrologer =>
      'People who read a kundli and give guidance by chat, call or in person.';

  @override
  String get web_joinWhoPurohit =>
      'People who perform religious rites at homes, at temples or through an online sankalp.';

  @override
  String get web_joinBenefits => 'What you get';

  @override
  String get web_benefitCustomers =>
      'Customers in your area reach you through the app.';

  @override
  String get web_benefitPayout =>
      'Your earnings are paid to your bank account every week.';

  @override
  String get web_benefitFixedRates =>
      'Rates are published in advance, and you set yours within the stated limits.';

  @override
  String get web_benefitNoPressure =>
      'There is no pressure to sell remedies, gems or pujas.';

  @override
  String get web_joinCommission => 'Platform commission';

  @override
  String get web_commissionSession => 'Chat and calls';

  @override
  String get web_commissionAppointment => 'Appointments';

  @override
  String get web_commissionInPerson => 'In-person consultation';

  @override
  String get web_commissionRite => 'Rites (on the dakshina)';

  @override
  String get web_joinSteps => 'Steps';

  @override
  String get web_stepIdentity =>
      'Once for every role: profile, languages, bank or UPI, PAN and the agreement.';

  @override
  String get web_stepTest => 'A skills test on three charts.';

  @override
  String get web_stepInterview => 'A short interview, then approval.';

  @override
  String get web_stepRites =>
      'Enter the rites you perform, your dakshina, your area and your hours.';

  @override
  String get web_stepReferences =>
      'Give two references; our staff telephone them.';

  @override
  String get web_joinChecks => 'What we check';

  @override
  String get web_checkKyc => 'Identity and bank details (KYC).';

  @override
  String get web_checkReferences => 'References of purohits.';

  @override
  String get web_checkTest => 'The skills test and interview of astrologers.';

  @override
  String get web_checkTemple =>
      'The trust\'s written authorisation before a temple\'s name is shown.';

  @override
  String get web_joinAgreement => 'Agreement in brief';

  @override
  String get web_joinAgreementText =>
      'Service is given through the app. A customer\'s phone number and address are shared only after a booking is confirmed, and only what the visit needs. Frightening customers, promising results or asking for money outside the app is not allowed.';

  @override
  String get web_joinFaq => 'Questions often asked';

  @override
  String get web_faqBothQ => 'Can I be both an astrologer and a purohit?';

  @override
  String get web_faqBothA =>
      'Yes. The identity check is done once, and each role is approved separately.';

  @override
  String get web_faqResumeQ => 'What if I stop halfway?';

  @override
  String get web_faqResumeA =>
      'What you have filled in is saved, and you can continue from there later.';

  @override
  String get web_joinApply =>
      'Apply in the app: choose “Join as a service partner” in the menu.';

  @override
  String web_districtAstrologers(String district) {
    return 'Astrologers in $district district';
  }

  @override
  String web_districtPurohits(String district) {
    return 'Purohits in $district district';
  }

  @override
  String get web_nearby => 'Astrologers and purohits in your area';

  @override
  String get web_nearbyIntro =>
      'Choose a district. Only checked partners who agreed to a public listing appear here; no phone number or address is shown.';

  @override
  String get web_nearbyNone => 'Nobody yet.';

  @override
  String get web_comingSoon => 'This service is coming soon to this district.';

  @override
  String get web_badgeKyc => 'Identity checked';

  @override
  String get web_badgeReferences => 'References checked';

  @override
  String get web_badgeTest => 'Test passed';

  @override
  String get web_aiLabel => 'AI';

  @override
  String web_dakshinaFrom(String amount) {
    return 'Dakshina: ₹$amount';
  }

  @override
  String web_reviewsAvg(String rating, String count) {
    return 'Rating: $rating ($count reviews)';
  }

  @override
  String get p17Month_chaitra => 'Chaitra';

  @override
  String get p17Month_vaishakha => 'Vaishakha';

  @override
  String get p17Month_jyeshtha => 'Jyeshtha';

  @override
  String get p17Month_ashadha => 'Ashadha';

  @override
  String get p17Month_shravana => 'Shravana';

  @override
  String get p17Month_bhadrapada => 'Bhadrapada';

  @override
  String get p17Month_ashwina => 'Ashwina';

  @override
  String get p17Month_kartika => 'Kartika';

  @override
  String get p17Month_margashirsha => 'Margashirsha';

  @override
  String get p17Month_pausha => 'Pausha';

  @override
  String get p17Month_magha => 'Magha';

  @override
  String get p17Month_phalguna => 'Phalguna';

  @override
  String get p17Note_two_days =>
      'This tithi falls in the afternoon (Aparahna) of two days. The day it covers longer is chosen.';

  @override
  String get p17Note_no_day =>
      'This tithi does not reach the set time of day on either day. Both possible days are shown; please follow your family\'s custom.';

  @override
  String get p17Note_adhik_month =>
      'This year has an extra (Adhika) month. The day is kept in the regular (Nija) month.';

  @override
  String get p17Note_adhik_kept =>
      'This year has an extra (Adhika) month. By the Dharmasindhu this day is kept in the extra month itself.';

  @override
  String get p17Note_sarva_pitru_tithi =>
      'For a Purnima or Chaturdashi tithi the Pitru Paksha day is kept on Sarva Pitru Amavasya. If your family\'s custom differs, please follow it.';

  @override
  String get p17Note_kshaya_month =>
      'This year has a lost (Kshaya) month. Please check the day with your own almanac as well.';

  @override
  String get p17Note_time_unknown =>
      'The time of death was not given, so the tithi at midday is used.';

  @override
  String get p17Saturn_sade_sati => 'Sade Sati';

  @override
  String get p17Saturn_ashtama_shani => 'Ashtama Shani';

  @override
  String p17DashaChange(String planet) {
    return '$planet antardasha begins';
  }

  @override
  String get p17TithiBirthday => 'Tithi birthday';

  @override
  String get p17Shraddha_next => 'Annual shraddha';

  @override
  String get p17Shraddha_pitru_paksha => 'Pitru Paksha shraddha';

  @override
  String get p17Shraddha_sarva_pitru => 'Sarva Pitru Amavasya';

  @override
  String get p17NamesTimeNeeded =>
      'The birth time is needed to fix the nakshatra.';

  @override
  String get p17NamesPadaUnknown =>
      'The birth time is not certain, so the syllables of all four quarters of this nakshatra are shown.';

  @override
  String get p17NamesNone =>
      'The list has no name with this syllable yet. Families often choose a nearby sound by their custom.';

  @override
  String get p17CareTitle => 'You are not alone';

  @override
  String get p17CareText =>
      'It sounds as if you are going through a very hard time. Please talk today to someone you trust. Tele-MANAS on 14416 gives free, confidential support. If you are in immediate danger, call 112.';

  @override
  String get p17CareAstrologer =>
      'The customer may be in distress. Reply calmly and with care, offer nothing for sale, and point them to the help card (14416) on their screen.';

  @override
  String get p17SafetyNote =>
      'Never pay anyone outside the app; report any pressure to buy remedies.';

  @override
  String get p17So_present_mangal =>
      'Your chart has the Mangal placement: Mars stands in one of the listed houses. It speaks of balancing temperament in marriage and does not make any event certain.';

  @override
  String get p17So_depends_mangal =>
      'The placement is there, but conditions that cancel it are also present, or the result turns on the birth time. So it depends on the method used.';

  @override
  String get p17So_absent_mangal =>
      'By the houses checked, your chart does not show Mangal dosha.';

  @override
  String get p17So_present_kalsarpa =>
      'All seven planets lie on one side of Rahu and Ketu. Kalsarpa is a later idea and does not make any bad event certain.';

  @override
  String get p17So_depends_kalsarpa =>
      'One or two planets are outside, or the result turns on the birth time. Some methods call this partial Kalsarpa and others do not.';

  @override
  String get p17So_absent_kalsarpa => 'Your chart does not show Kalsarpa yoga.';

  @override
  String p17So_present_saturn(String name, String start, String end) {
    return '$name is running now ($start to $end). It is read as a time for patience and steady work, and progress is possible within it.';
  }

  @override
  String get p17So_depends_saturn =>
      'The Moon sign depends on the birth time, so this cannot be stated firmly.';

  @override
  String p17So_absent_saturn(String name) {
    return '$name is not running for you at present.';
  }

  @override
  String p17So_present_yoga(String name) {
    return 'Your chart has $name yoga. What it gives depends on the strength of its planets and on your own effort.';
  }

  @override
  String p17So_depends_yoga(String name) {
    return 'The conditions of $name yoga are cancelled in part, or the result turns on the birth time.';
  }

  @override
  String p17So_absent_yoga(String name) {
    return 'Your chart does not show $name yoga.';
  }

  @override
  String p17So_present_dasha(String name, String year, String periods) {
    return 'Your $name mahadasha or antardasha runs in $year ($periods). A period brings its subjects forward; the outcome is not fixed.';
  }

  @override
  String p17So_absent_dasha(String name, String year) {
    return '$name mahadasha or antardasha does not run in $year.';
  }

  @override
  String get p17So_depends_dasha =>
      'Without the birth time the periods cannot be stated firmly.';

  @override
  String p17So_present_house(String name, String house) {
    return 'Counted from the ascendant, $name is in house $house.';
  }

  @override
  String p17So_depends_house(String name, String house) {
    return '$name is not in house $house from the ascendant, but it is so from the Moon or in the Bhava Chalit, or it turns on the birth time.';
  }

  @override
  String p17So_absent_house(String name, String house) {
    return '$name is not in house $house.';
  }

  @override
  String get p17So_not_checked =>
      'This part was not checked: it names nothing the calculation can test. We have not guessed.';

  @override
  String get p17So_remedy =>
      'A costly remedy is not necessary. You can first try the free practices given under each factor.';

  @override
  String get p17So_remedy_plain => 'A costly remedy is not necessary.';

  @override
  String get p17So_method =>
      'This rests on the calculation of your chart. Methods can differ, and no result is certain.';

  @override
  String get p17So_practice1 =>
      'Each day, sit quietly for a while, then choose one small task and finish it.';

  @override
  String get p17So_practice2 =>
      'Once a week, help someone with your time or effort.';

  @override
  String get p17Cite_mangal => 'Tradition of the later muhurta texts';

  @override
  String get p17Cite_kalsarpa =>
      'Later tradition; not found in the early hora texts';

  @override
  String get p17Cite_saturn => 'Transit rules (Phaladeepika ch. 26)';

  @override
  String get p17Cite_dasha =>
      'Brihat Parashara Hora Shastra, Vimshottari dasha (ch. 46)';

  @override
  String get p17Cite_house =>
      'Brihat Parashara Hora Shastra, the houses (ch. 7)';

  @override
  String get tabSummary => 'Summary';

  @override
  String get tabChart => 'Chart and planets';

  @override
  String get tabDasha => 'Dasha and transits';

  @override
  String get tabGuidance => 'Guidance';

  @override
  String get cardMore => 'Full guidance';

  @override
  String get cardLess => 'Show less';

  @override
  String get fixHighlighted => 'Please check the highlighted details.';

  @override
  String get discardTitle => 'Discard changes?';

  @override
  String get discardMessage => 'Your changes have not been saved.';

  @override
  String get discard => 'Discard';

  @override
  String stepOf(String step, String total) {
    return 'Step $step of $total';
  }

  @override
  String stepOptional(String step, String total) {
    return 'Step $step of $total · everything here is optional';
  }

  @override
  String get pickTime => 'Pick a time';

  @override
  String get questionTooShort => 'Write at least 3 letters.';

  @override
  String get enterName => 'Enter the name.';

  @override
  String get incomeErrAmount => 'Enter an amount of 0 or more.';

  @override
  String get incomeErrReturn => 'Enter a number from -100 to 100.';

  @override
  String get incomeErrShare => 'Enter a number from 0 to 100.';

  @override
  String get incomeErrMonths => 'Enter 1 to 120 months.';

  @override
  String get incomeErrMonth => 'Choose a month.';

  @override
  String get incomeErrEnd => 'Choose a month after the start.';

  @override
  String get progressSafeToLeave =>
      'You can leave this page. The kundli will be in My kundlis.';

  @override
  String get progressSlow => 'This is taking longer than usual.';

  @override
  String get homeFamily => 'Family and services';

  @override
  String get homeBuy => 'Booking and buying';

  @override
  String get menuKundli => 'Kundli and matching';

  @override
  String get menuDays => 'Muhurta, festivals and home';

  @override
  String get menuFamily => 'Family';

  @override
  String get menuExperts => 'Puja and experts';

  @override
  String get menuShop => 'Reports, plans and shop';

  @override
  String get menuMine => 'Mine';

  @override
  String get menuAccount => 'Account';

  @override
  String get menuPreferences => 'Preferences';

  @override
  String get menuPartners => 'For astrologers and partners';

  @override
  String get menuHelp => 'Help and privacy';

  @override
  String get uiChooseRite => 'Choose a puja';

  @override
  String get uiAddMember => 'Add a family member';

  @override
  String get uiAddProfile => 'Add a profile';

  @override
  String get uiSearchRites => 'Search pujas and rites';

  @override
  String get uiNoRites => 'No puja or rite matches this search.';

  @override
  String get uiRequired => 'Fill this in.';

  @override
  String get uiChooseOne => 'Choose one.';

  @override
  String get uiStepPlace => 'How and where';

  @override
  String get uiStepWhen => 'Day and time';

  @override
  String get uiStepDetails => 'Your details';

  @override
  String get uiClear => 'Clear';

  @override
  String uiFiltersActive(String count) {
    return 'Filters ($count)';
  }

  @override
  String get uiClearAll => 'Clear all';

  @override
  String get uiShowResults => 'Show results';

  @override
  String uiSelected(String count) {
    return 'Selected: $count';
  }

  @override
  String get uiRemoveShortlist => 'Remove this shortlist?';

  @override
  String get uiRemovePrediction => 'Remove this prediction from the diary?';

  @override
  String get uiEditAncestor => 'Edit ancestor\'s details';

  @override
  String get uiPickTime => 'Choose a time';

  @override
  String get uiCopyToAll => 'Copy the first filled day to all days';

  @override
  String get uiNotPartner => 'You have not joined as a service partner yet.';

  @override
  String get changePlace => 'Change place';

  @override
  String get nextFestival => 'Next festival';

  @override
  String festivalsOfYear(String year) {
    return 'See the festivals of $year';
  }

  @override
  String get birthPlaceShort => 'Place of birth';

  @override
  String get chooseAmPm => 'Choose AM or PM.';

  @override
  String get matchFrom => 'Where to take the details from';

  @override
  String showAllDays(String count) {
    return 'Show all $count days';
  }

  @override
  String codeSentTo(String who) {
    return 'A code was sent to $who.';
  }

  @override
  String get changeEmail => 'Change email';

  @override
  String get changeNumber => 'Change number';

  @override
  String get resendCode => 'Send the code again';

  @override
  String resendCodeIn(String seconds) {
    return 'You can send the code again in $seconds s';
  }

  @override
  String get tooShort => 'Write at least 3 characters.';

  @override
  String get vastuBadYear =>
      'Enter a year from 1700 to 2200, or leave it empty.';

  @override
  String get vastuBadFloor =>
      'Enter a floor from -5 to 100, or leave it empty.';

  @override
  String get vastuMore => 'More';

  @override
  String get vastuDrawFirst =>
      'Draw the plan first. What we see appears here once the outline is drawn.';

  @override
  String get vastuGoToPlan => 'Draw the plan';

  @override
  String get vastuPropertyGone =>
      'This property was not found. It may have been deleted.';

  @override
  String get vastuAllProperties => 'See all properties';

  @override
  String get vastuFindExpert => 'Find an astrologer';

  @override
  String get signInAgain => 'You have been signed out. Please sign in again.';
}
