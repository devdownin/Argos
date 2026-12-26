// SPDX-License-Identifier: GPL-3.0-or-later
// Loaded in <head> without defer or async: the theme is set before the first paint.
// The choice lives in a cookie because the applications of one host differ by port, and
// localStorage is not shared between ports.
(function () {
  'use strict';
  var CHOICES = ['system', 'light', 'dark'];

  function read() {
    var match = /(?:^|;\s*)argos_theme=([^;]*)/.exec(document.cookie);
    return match && CHOICES.indexOf(match[1]) !== -1 ? match[1] : 'system';
  }

  function apply(choice) {
    document.documentElement.setAttribute('data-theme', choice);
  }

  window.argosTheme = {
    get: read,
    set: function (choice) {
      if (CHOICES.indexOf(choice) === -1) throw new Error('Unknown theme: ' + choice);
      document.cookie = 'argos_theme=' + choice + '; path=/; max-age=31536000; SameSite=Lax';
      apply(choice);
    },
  };

  apply(read());
})();
