// The splash of index.html: in the reader's chosen language, and gone with the app's first frame.
(function () {
  var lang = 'mr';
  try {
    // where the app keeps its language (shared_preferences)
    lang = JSON.parse(localStorage.getItem('flutter.lang')) || navigator.language.slice(0, 2);
  } catch (e) {
    // no storage: Marathi, the app's first language
  }
  if (lang === 'en' || lang === 'hi') document.documentElement.lang = lang;
  if (lang === 'en') document.getElementById('splash-name').textContent = 'Kundli';
  window.addEventListener('flutter-first-frame', function () {
    var splash = document.getElementById('splash');
    if (splash) splash.remove();
  });
})();
