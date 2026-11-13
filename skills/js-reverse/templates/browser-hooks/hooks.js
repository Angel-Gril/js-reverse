// Observation hooks. Remove after use.
(function () {
  'use strict';
  var TARGET = '';
  function hit(url) { return !TARGET || String(url).indexOf(TARGET) !== -1; }
  function log(kind, data) { try { console.log('[js-rev]', kind, data); } catch (e) {} }

  var XO = XMLHttpRequest.prototype.open;
  var XS = XMLHttpRequest.prototype.send;
  var XH = XMLHttpRequest.prototype.setRequestHeader;
  XMLHttpRequest.prototype.open = function (m, u) {
    this.__jsrev = { method: m, url: u, headers: {} };
    return XO.apply(this, arguments);
  };
  XMLHttpRequest.prototype.setRequestHeader = function (k, v) {
    if (this.__jsrev) this.__jsrev.headers[k] = v;
    return XH.apply(this, arguments);
  };
  XMLHttpRequest.prototype.send = function (body) {
    var m = this.__jsrev || {};
    if (hit(m.url)) log('xhr', { method: m.method, url: m.url, headers: m.headers, body: body });
    return XS.apply(this, arguments);
  };

  var desc = Object.getOwnPropertyDescriptor(Document.prototype, 'cookie');
  if (desc && desc.set) {
    Object.defineProperty(Document.prototype, 'cookie', {
      configurable: true,
      get: function () { return desc.get.call(this); },
      set: function (v) { log('cookie-set', v); try { console.trace('cookie'); } catch (e) {} return desc.set.call(this, v); }
    });
  }
})();
