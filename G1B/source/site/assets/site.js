/* Marks the step that is on screen in the strip of eight steps. The page works without this script. */
(function () {
  var links = Array.prototype.slice.call(document.querySelectorAll('.strip ol a'));
  if (!links.length || !('IntersectionObserver' in window)) return;
  var byId = {};
  links.forEach(function (a) { byId[a.getAttribute('href').slice(1)] = a; });
  var visible = {};
  function update() {
    var current = null;
    links.forEach(function (a) {
      var id = a.getAttribute('href').slice(1);
      if (visible[id] && current === null) current = id;
    });
    links.forEach(function (a) {
      if (a.getAttribute('href').slice(1) === current) {
        a.setAttribute('aria-current', 'true');
        if (a.scrollIntoView && window.matchMedia('(max-width: 760px)').matches) {
          a.scrollIntoView({ block: 'nearest', inline: 'center' });
        }
      } else {
        a.removeAttribute('aria-current');
      }
    });
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { visible[e.target.id] = e.isIntersecting; });
    update();
  }, { rootMargin: '-25% 0px -55% 0px' });
  Object.keys(byId).forEach(function (id) {
    var el = document.getElementById(id);
    if (el) io.observe(el);
  });
})();

/* The time stamps under the film jump to that scene. Without this script they scroll to the film. */
(function () {
  var video = document.querySelector('#film video');
  if (!video) return;
  Array.prototype.forEach.call(document.querySelectorAll('#film a[data-t]'), function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      video.currentTime = parseFloat(a.getAttribute('data-t'));
      video.play();
      video.scrollIntoView({ block: 'nearest' });
    });
  });
})();
