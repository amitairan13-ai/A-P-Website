/* Runs before the page shows, so the right street appears first time. Day is 6 am to 6 pm on the visitor's own clock. */
(function () {
  var chosen = null, root = document.documentElement;
  window.streetIsDay = function () { var h = new Date().getHours(); return h >= 6 && h < 18; };
  try { chosen = sessionStorage.getItem('street'); } catch (e) { chosen = null; }
  root.classList.add('js', chosen === 'day' || chosen === 'night' ? chosen : window.streetIsDay() ? 'day' : 'night');
})();
