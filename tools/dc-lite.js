/* FutureRealm page runtime: keeps the menu, forms and pop-ups working. */
(function () {
  'use strict';
  var HOLE = /\{\{\s*([\w.$]+)\s*\}\}/g;

  function look(vals, path) {
    var parts = path.split('.'), v = vals;
    for (var i = 0; i < parts.length; i++) { if (v == null) return ''; v = v[parts[i]]; }
    return v;
  }
  function fill(tpl, vals) {
    return tpl.replace(HOLE, function (_, p) { var v = look(vals, p); return v == null || typeof v === 'function' ? '' : String(v); });
  }

  function DCLogic(props) { this.props = props || {}; this.state = {}; }
  DCLogic.prototype.setState = function (patch) {
    var s = typeof patch === 'function' ? patch(this.state) : patch;
    for (var k in s) this.state[k] = s[k];
    if (this.__render) this.__render();
  };
  window.DCLogic = DCLogic;

  /* Turn the design's template markup into plain markup with bindings. */
  function compile(node, vals) {
    var kids = Array.prototype.slice.call(node.childNodes);
    for (var i = 0; i < kids.length; i++) {
      var n = kids[i];
      if (n.nodeType === 3) {
        if (HOLE.test(n.nodeValue)) { HOLE.lastIndex = 0; splitText(n); }
        HOLE.lastIndex = 0;
        continue;
      }
      if (n.nodeType !== 1) continue;
      var tag = n.tagName.toLowerCase();
      if (tag === 'sc-if') {
        var key = (n.getAttribute('value') || '').replace(/[{}\s]/g, '');
        var w = document.createElement('dc-if');
        w.setAttribute('data-key', key);
        var t = document.createElement('template');
        while (n.firstChild) t.content.appendChild(n.firstChild);
        compile(t.content, vals);
        w.appendChild(t);
        n.parentNode.replaceChild(w, n);
        continue;
      }
      if (tag === 'sc-for') {
        var listKey = (n.getAttribute('list') || '').replace(/[{}\s]/g, '');
        var as = n.getAttribute('as') || 'item';
        var list = look(vals, listKey) || [];
        var frag = document.createDocumentFragment();
        list.forEach(function (item) {
          var c = document.createElement('div');
          for (var j = 0; j < n.childNodes.length; j++) c.appendChild(n.childNodes[j].cloneNode(true));
          var scope = {}; scope[as] = item;
          resolveItem(c, as, scope);
          while (c.firstChild) frag.appendChild(c.firstChild);
        });
        var holder = document.createElement('div');
        holder.appendChild(frag);
        compile(holder, vals);
        while (holder.firstChild) n.parentNode.insertBefore(holder.firstChild, n);
        n.parentNode.removeChild(n);
        continue;
      }
      compileAttrs(n);
      if (tag !== 'template') compile(n, vals);
    }
  }
  function resolveItem(root, as, scope) {
    var re = new RegExp('\\{\\{\\s*(' + as + '(?:\\.[\\w$]+)*)\\s*\\}\\}', 'g');
    var walk = document.createTreeWalker(root, 5);
    var n;
    while ((n = walk.nextNode())) {
      if (n.nodeType === 3) n.nodeValue = n.nodeValue.replace(re, function (_, p) { return String(look(scope, p) == null ? '' : look(scope, p)); });
      else for (var i = 0; i < n.attributes.length; i++) {
        var a = n.attributes[i];
        if (re.test(a.value)) { re.lastIndex = 0; n.setAttribute(a.name, a.value.replace(re, function (_, p) { return String(look(scope, p)); })); }
        re.lastIndex = 0;
      }
    }
  }
  function splitText(n) {
    var s = n.nodeValue, frag = document.createDocumentFragment(), last = 0, m;
    HOLE.lastIndex = 0;
    while ((m = HOLE.exec(s))) {
      if (m.index > last) frag.appendChild(document.createTextNode(s.slice(last, m.index)));
      var t = document.createElement('dc-t');
      t.setAttribute('data-tpl', m[0]);
      frag.appendChild(t);
      last = m.index + m[0].length;
    }
    if (last < s.length) frag.appendChild(document.createTextNode(s.slice(last)));
    n.parentNode.replaceChild(frag, n);
  }
  function compileAttrs(el) {
    var tpls = {}, ons = [], has = false, drop = [];
    for (var i = 0; i < el.attributes.length; i++) {
      var a = el.attributes[i];
      if (a.name.indexOf('hint-') === 0) { drop.push(a.name); continue; }
      if (a.value.indexOf('{{') < 0) continue;
      if (/^on[a-z]+$/.test(a.name)) { ons.push(a.name.slice(2) + ':' + a.value.replace(/[{}\s]/g, '')); drop.push(a.name); }
      else { tpls[a.name] = a.value; has = true; }
    }
    drop.forEach(function (d) { el.removeAttribute(d); });
    if (has) el.setAttribute('data-dc-tpl', JSON.stringify(tpls));
    if (ons.length) el.setAttribute('data-dc-on', ons.join(';'));
  }

  /* Collect bindings in a subtree. */
  function bind(root, list, app) {
    var stack = [root];
    while (stack.length) {
      var el = stack.pop();
      var kids = el.children || [];
      for (var i = kids.length - 1; i >= 0; i--) {
        var k = kids[i], tag = k.tagName.toLowerCase();
        if (tag === 'template') continue;
        if (tag === 'dc-if') { list.push(makeIf(k, app)); continue; }
        if (tag === 'dc-t') list.push({ t: 'text', el: k, tpl: k.getAttribute('data-tpl') });
        if (k.hasAttribute('data-dc-tpl')) list.push({ t: 'attr', el: k, tpls: JSON.parse(k.getAttribute('data-dc-tpl')) });
        if (k.hasAttribute('data-dc-on')) wire(k, app);
        stack.push(k);
      }
    }
  }
  function makeIf(w, app) {
    var b = { t: 'if', el: w, key: w.getAttribute('data-key'), on: false, inner: [] };
    var shown = Array.prototype.some.call(w.childNodes, function (c) { return c.nodeName !== 'TEMPLATE'; });
    if (shown) { b.on = true; bind(w, b.inner, app); }
    return b;
  }
  /* Send a form, and only say thanks once Netlify has accepted it. If it fails, keep the answers and say so. */
  function sendForm(el, done) {
    if (el.__dcSending) return;
    el.__dcSending = true;
    var name = el.querySelector('input[name="form-name"]').value;
    var btn = el.querySelector('button[type="submit"]');
    var note = el.querySelector('[data-send-error]');
    if (note) note.parentNode.removeChild(note);
    if (btn) { btn.style.opacity = '.6'; btn.setAttribute('aria-busy', 'true'); }
    var stop = window.AbortController ? new AbortController() : null;
    var timer = setTimeout(function () { if (stop) stop.abort(); }, 20000);
    function finish() {
      clearTimeout(timer);
      el.__dcSending = false;
      if (btn) { btn.style.opacity = ''; btn.removeAttribute('aria-busy'); }
    }
    fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams(new FormData(el)).toString(), signal: stop ? stop.signal : undefined })
      .then(function (r) {
        if (!r.ok) throw new Error('Form not accepted: ' + r.status);
        finish();
        done();
        location.assign('/thank-you?form=' + encodeURIComponent(name));
      })
      .catch(function () {
        finish();
        var n = document.createElement('div');
        n.setAttribute('data-send-error', '');
        n.setAttribute('role', 'alert');
        n.style.cssText = 'background:#FFF4E5;color:#5A2A00;border:1px solid #E8A95B;border-radius:14px;padding:14px 16px;font-size:16px;line-height:1.45';
        n.appendChild(document.createTextNode("That didn't go through. Your answers are still here, so please try again, or "));
        var t = document.createElement('a');
        t.href = 'sms:+14173223743?&body=Hi%20FutureRealm%2C%20I%27m%20interested%20in%20a%20website.';
        t.style.cssText = 'color:inherit;font-weight:700';
        t.textContent = 'text us at (417) 322-3743';
        n.appendChild(t);
        n.appendChild(document.createTextNode('.'));
        var row = btn ? btn.parentNode : null;
        if (row && row !== el) row.parentNode.insertBefore(n, row); else el.insertBefore(n, btn);
        if (n.scrollIntoView) n.scrollIntoView({ block: 'center' });
      });
  }
  function wire(el, app) {
    if (el.__dcWired) return; el.__dcWired = true;
    el.getAttribute('data-dc-on').split(';').forEach(function (pair) {
      var ev = pair.split(':')[0], key = pair.split(':')[1];
      el.addEventListener(ev, function (e) {
        if (ev === 'submit' && el.querySelector('input[name="form-name"]')) {
          e.preventDefault();
          sendForm(el, function () { var ok = app.vals[key]; if (typeof ok === 'function') ok(e); });
          return;
        }
        var fn = app.vals[key];
        if (typeof fn === 'function') fn(e);
      });
    });
  }
  function apply(list, app) {
    var vals = app.vals;
    for (var i = 0; i < list.length; i++) {
      var b = list[i];
      if (b.t === 'text') { var v = fill(b.tpl, vals); if (b.el.textContent !== v) b.el.textContent = v; }
      else if (b.t === 'attr') {
        for (var name in b.tpls) {
          var val = fill(b.tpls[name], vals);
          if (b.el.getAttribute(name) !== val) b.el.setAttribute(name, val);
          if (name === 'value' && 'value' in b.el && b.el.value !== val) b.el.value = val;
        }
      } else if (b.t === 'if') {
        var want = !!look(vals, b.key);
        if (want && !b.on) {
          b.el.appendChild(b.el.querySelector('template').content.cloneNode(true));
          b.inner = []; bind(b.el, b.inner, app); b.on = true;
        } else if (!want && b.on) {
          Array.prototype.slice.call(b.el.childNodes).forEach(function (c) { if (c.nodeName !== 'TEMPLATE') b.el.removeChild(c); });
          b.inner = []; b.on = false;
        }
        if (b.on) apply(b.inner, app);
      }
    }
  }

  window.DCLite = {
    mount: function (Component, props, root) {
      var comp = new Component(props);
      var app = { vals: comp.renderVals() };
      if (!root.hasAttribute('data-dc-ready')) { compile(root, app.vals); root.setAttribute('data-dc-ready', ''); }
      var list = [];
      bind(root, list, app);
      comp.__render = function () { app.vals = comp.renderVals(); apply(list, app); };
      apply(list, app);
      return comp;
    }
  };
})();
