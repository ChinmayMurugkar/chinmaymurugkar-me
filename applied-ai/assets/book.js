// Static Load Bearing-style books: behaviour for the static pages. Mirrors the Load Bearing React shell.
// Storage is a per-reader convenience only (theme, open chapters, progress); every read and write is guarded.
(function () {
  'use strict'
  var $ = function (s, r) { return (r || document).querySelector(s) }
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)) }
  function read(k, f) { try { var v = localStorage.getItem(k); return v === null ? f : JSON.parse(v) } catch (e) { return f } }
  function write(k, v) { try { localStorage.setItem(k, JSON.stringify(v)) } catch (e) { /* storage unavailable */ } }
  var BOOK = window.HP_BOOK || { written: [], lessons: [] }
  var root = document.documentElement
  var P = (BOOK.prefix || 'hp') + '.'

  // ---------- Theme (shares the Load Bearing key) ----------
  var themeBtn = $('[data-theme-toggle]')
  function currentTheme() { return root.dataset.theme === 'dark' ? 'dark' : 'light' }
  function paintTheme() { if (themeBtn) themeBtn.setAttribute('aria-label', currentTheme() === 'dark' ? 'Use light theme' : 'Use dark theme') }
  if (themeBtn) themeBtn.addEventListener('click', function () { var t = currentTheme() === 'dark' ? 'light' : 'dark'; root.dataset.theme = t; write('lb.theme', t); paintTheme() })
  paintTheme()

  // ---------- Sidebar, menu and reading mode ----------
  var app = $('.app'), sidebar = $('.sidebar')
  var scrim = document.createElement('div'); scrim.className = 'side-scrim'
  function closeMenu() { sidebar.classList.remove('is-open'); scrim.remove() }
  var menu = $('[data-menu]')
  if (menu) menu.addEventListener('click', function () { sidebar.classList.add('is-open'); app.appendChild(scrim) })
  scrim.addEventListener('click', closeMenu)
  var focusBtn = $('[data-focus]')
  function setFocus(on) { app.classList.toggle('is-focus', on); if (focusBtn) { focusBtn.classList.toggle('is-on', on); focusBtn.setAttribute('aria-pressed', on) } write(P + 'focus', on) }
  if (focusBtn) focusBtn.addEventListener('click', function () { setFocus(!app.classList.contains('is-focus')) })
  if (read(P + 'focus', false) && $('.reading')) setFocus(true)

  var opened = read(P + 'open', [])
  $$('.side-section').forEach(function (sec) {
    var id = sec.dataset.chapter, head = $('.side-section__head', sec)
    if (opened.indexOf(id) >= 0) { sec.classList.add('is-open'); head.setAttribute('aria-expanded', 'true') }
    head.addEventListener('click', function () {
      var open = !sec.classList.contains('is-open')
      sec.classList.toggle('is-open', open); head.setAttribute('aria-expanded', open)
      opened = opened.filter(function (x) { return x !== id }); if (open) opened.push(id); write(P + 'open', opened)
    })
  })
  var active = $('.side-lesson.is-active'); if (active) active.scrollIntoView({ block: 'nearest' })

  // ---------- Progress ----------
  var done = read(P + 'done', []).filter(function (s) { return BOOK.written.indexOf(s) >= 0 })
  function isDone(s) { return done.indexOf(s) >= 0 }
  function setDone(s, v) { done = done.filter(function (x) { return x !== s }); if (v) done.push(s); write(P + 'done', done); paintProgress() }
  var check = '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" /></svg>'
  function paintProgress() {
    var n = done.length, total = BOOK.written.length
    $$('[data-progress-text]').forEach(function (e) { e.textContent = n + ' of ' + total })
    $$('[data-progress-bar]').forEach(function (e) { e.style.width = (total ? (n / total) * 100 : 0) + '%' })
    $$('[data-understood-count]').forEach(function (e) { e.textContent = n })
    $$('[data-mark]').forEach(function (e) { var d = isDone(e.dataset.mark); e.classList.toggle('is-done', d); e.innerHTML = d ? check : '' })
    $$('[data-count]').forEach(function (e) {
      var ids = e.dataset.count ? e.dataset.count.split(' ') : [], c = ids.filter(isDone).length
      e.textContent = (c ? c + '/' : '') + e.textContent.replace(/^\d+\//, '')
    })
    $$('[data-done-btn]').forEach(function (b) { var d = isDone(b.dataset.doneToggle); b.className = d ? 'btn btn--done' : 'btn btn--primary'; b.lastElementChild.textContent = d ? 'Understood' : 'Mark understood'; b.setAttribute('aria-pressed', d) })
    $$('[data-finish]').forEach(function (f) {
      var s = f.dataset.finish, d = isDone(s)
      f.classList.toggle('is-done', d)
      $('[data-finish-title]', f).textContent = d ? 'You’ve understood this lesson' : 'Done with this lesson?'
      $('[data-finish-sub]', f).textContent = d ? n + ' of ' + total + ' written lessons understood so far.' : 'Mark it understood to track your progress. You’re at ' + n + ' of ' + total + '.'
      $('[data-finish-go]', f).hidden = d; $('.finish__undo', f).hidden = !d
    })
  }
  document.addEventListener('click', function (e) {
    var t = e.target.closest('[data-done-toggle]'); if (t) { setDone(t.dataset.doneToggle, !isDone(t.dataset.doneToggle)); return }
    var s = e.target.closest('[data-done-set]'); if (s) setDone(s.dataset.doneSet, true)
  })
  paintProgress()

  // ---------- Copy link ----------
  var copy = $('[data-copy]')
  if (copy) copy.addEventListener('click', function () {
    if (!navigator.clipboard) return
    navigator.clipboard.writeText(location.href.split('#')[0]).then(function () { copy.title = 'Copied'; setTimeout(function () { copy.title = 'Copy link' }, 1500) }, function () {})
  })

  // ---------- Search ----------
  var prefix = location.pathname.match(/\/\d\d\/[^/]+\.html$/) ? '../' : ''
  function openSearch() {
    var wrap = document.createElement('div'); wrap.className = 'search-scrim'
    wrap.innerHTML = '<div class="search" role="dialog" aria-modal="true" aria-label="Search lessons"><div class="search__input"><svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5" /><path d="M16 16l4.5 4.5" /></svg><input placeholder="Search lessons and chapters" /><kbd>esc</kbd></div><ul class="search__results"></ul></div>'
    document.body.appendChild(wrap)
    var input = $('input', wrap), list = $('ul', wrap), cursor = 0, results = []
    function render() {
      var q = input.value.trim().toLowerCase()
      results = BOOK.lessons.filter(function (l) { return !q || l.title.toLowerCase().indexOf(q) >= 0 || l.chapter.toLowerCase().indexOf(q) >= 0 }).slice(0, 12)
      list.innerHTML = results.length ? results.map(function (l, i) { return '<li><button class="' + (i === cursor ? 'is-cursor' : '') + '" data-i="' + i + '"><span>' + l.number + ' ' + l.title + '</span><small>' + l.chapter + '</small></button></li>' }).join('') : '<li class="search__empty">No lessons match.</li>'
    }
    function go(i) { if (results[i]) location.href = prefix + results[i].path }
    function close() { wrap.remove() }
    input.addEventListener('input', function () { cursor = 0; render() })
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') close()
      if (e.key === 'ArrowDown') { e.preventDefault(); cursor = Math.min(cursor + 1, results.length - 1); render() }
      if (e.key === 'ArrowUp') { e.preventDefault(); cursor = Math.max(cursor - 1, 0); render() }
      if (e.key === 'Enter') go(cursor)
    })
    list.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) go(+b.dataset.i) })
    wrap.addEventListener('mousedown', function (e) { if (e.target === wrap) close() })
    render(); input.focus()
  }
  var sb = $('[data-search]'); if (sb) sb.addEventListener('click', openSearch)
  document.addEventListener('keydown', function (e) {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); if (!$('.search-scrim')) openSearch() }
    if (e.key === '\\' && !/input|textarea/i.test(document.activeElement.tagName) && focusBtn) setFocus(!app.classList.contains('is-focus'))
  })

  // ---------- On this page ----------
  var main = $('[data-main]'), railLinks = $$('[data-rail]')
  if (main && railLinks.length) {
    var heads = railLinks.map(function (a) { return document.getElementById(a.dataset.rail) }).filter(Boolean)
    var spy = function () {
      var line = main.getBoundingClientRect().top + 120, cur = heads[0].id
      heads.forEach(function (h) { if (h.getBoundingClientRect().top <= line) cur = h.id })
      if (main.scrollTop + main.clientHeight >= main.scrollHeight - 4) cur = heads[heads.length - 1].id
      railLinks.forEach(function (a) { a.classList.toggle('is-active', a.dataset.rail === cur) })
    }
    main.addEventListener('scroll', spy, { passive: true }); spy()
    railLinks.forEach(function (a) { a.addEventListener('click', function (e) { e.preventDefault(); var h = document.getElementById(a.dataset.rail); if (h) h.scrollIntoView({ behavior: 'smooth', block: 'start' }) }) })
  }

  // ---------- Figure expand ----------
  $$('[data-expand]').forEach(function (b) {
    var fig = b.closest('.fig'), sc = null
    function set(open) {
      fig.classList.toggle('fig--expanded', open)
      b.setAttribute('aria-label', open ? 'Close expanded diagram' : 'Expand diagram')
      if (open) { sc = document.createElement('div'); sc.className = 'fig-scrim'; sc.onclick = function () { set(false) }; fig.parentNode.insertBefore(sc, fig) } else if (sc) { sc.remove(); sc = null }
    }
    b.addEventListener('click', function () { set(!fig.classList.contains('fig--expanded')) })
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && fig.classList.contains('fig--expanded')) set(false) })
  })

  // ---------- Steppers ----------
  function stepper(el, onChange) {
    var steps = JSON.parse($('[data-steps]', el).textContent), index = -1, timer = null
    var text = $('.stepper__text', el), play = $('[data-play]', el)
    function paint() {
      $$('[data-dot]', el).forEach(function (d, i) { d.className = 'stepper__dot' + (i === index ? ' is-active' : i < index ? ' is-past' : '') })
      $('[data-all]', el).classList.toggle('is-active', index < 0)
      $('[data-prev]', el).disabled = index < 0; $('[data-next]', el).disabled = index >= steps.length - 1
      text.innerHTML = index < 0 ? '<span class="stepper__hint">Press play or choose a step to walk through this diagram.</span>' : '<strong>' + steps[index].title + '</strong>' + (steps[index].body ? '<div class="stepper__body">' + steps[index].body + '</div>' : '')
      play.classList.toggle('is-playing', !!timer)
      onChange(index)
    }
    function go(i) { index = i; paint() }
    function stop() { clearTimeout(timer); timer = null; paint() }
    function tick() { if (index >= steps.length - 1) return stop(); timer = setTimeout(function () { index++; paint(); tick() }, index < 0 ? 300 : 3800); play.classList.add('is-playing') }
    play.addEventListener('click', function () { if (timer) return stop(); if (index >= steps.length - 1) go(-1); tick() })
    $('[data-all]', el).addEventListener('click', function () { stop(); go(-1) })
    $('[data-prev]', el).addEventListener('click', function () { stop(); go(index - 1) })
    $('[data-next]', el).addEventListener('click', function () { stop(); go(index + 1) })
    $$('[data-dot]', el).forEach(function (d, i) { d.addEventListener('click', function () { stop(); go(i) }) })
  }

  $$('[data-diagram="system"]').forEach(function (fig) {
    var st = $('[data-stepper]', fig); if (!st) return
    var data = JSON.parse($('[data-sd-steps]', fig).textContent)
    var edges = $$('.sd-edge', fig), nodes = $$('.sd-node', fig), labels = $$('.sd-label', fig)
    stepper(st, function (i) {
      var s = i >= 0 ? data[i] : null
      $$('.sd-edge__flow', fig).forEach(function (f) { f.remove() })
      var lit = {}
      if (s) { s.nodes.concat(s.failed).forEach(function (n) { lit[n] = 1 }) }
      edges.forEach(function (g) {
        var k = g.dataset.key, act = s && s.edges.indexOf(k) >= 0, fail = s && s.failed.indexOf(k) >= 0
        if (act || fail) { lit[g.dataset.from] = 1; lit[g.dataset.to] = 1 }
        g.setAttribute('class', 'sd-edge sd-edge--' + (fail ? 'fail' : g.dataset.style) + (act ? ' is-active' : '') + (s && !act && !fail ? ' is-dim' : ''))
        if (act) { var f = $('.sd-edge__line', g).cloneNode(); f.setAttribute('class', 'sd-edge__flow'); g.insertBefore(f, g.children[1]) }
      })
      nodes.forEach(function (g) {
        var id = g.dataset.id, failed = s && s.failed.indexOf(id) >= 0
        g.setAttribute('class', 'sd-node' + (failed ? ' is-failed' : s && lit[id] ? ' is-active' : '') + (s && !lit[id] ? ' is-dim' : ''))
        $('.sd-node__x', g).style.display = failed ? '' : 'none'
      })
      labels.forEach(function (g) { var k = g.dataset.key, on = s && (s.edges.indexOf(k) >= 0 || s.failed.indexOf(k) >= 0); g.setAttribute('class', s && !on ? 'sd-label is-dim' : 'sd-label') })
    })
  })

  $$('[data-diagram="sequence"]').forEach(function (fig) {
    var st = $('[data-stepper]', fig); if (!st) return
    var rows = $$('[data-row]', fig)
    stepper(st, function (i) {
      var cur = i >= 0 ? +$('[data-msg="' + i + '"]', fig).dataset.row : -1
      rows.forEach(function (g) {
        var r = +g.dataset.row, base = g.getAttribute('class').replace(/ is-(active|faint)/g, '')
        g.setAttribute('class', base + (r === cur ? ' is-active' : '') + (cur >= 0 && r > cur ? ' is-faint' : ''))
      })
    })
  })

  // ---------- Line chart hover ----------
  var NS = 'http://www.w3.org/2000/svg'
  $$('[data-diagram="line"]').forEach(function (fig) {
    var d = JSON.parse($('[data-chart]', fig).textContent), hit = $('[data-hover]', fig), cross = $('[data-cross]', fig), readout = $('.chart__readout', fig)
    var sx = function (x) { return d.M.l + ((x - d.xMin) / (d.xMax - d.xMin)) * d.iw }
    var sy = function (y) { return d.M.t + d.ih - (y / d.yTop) * d.ih }
    hit.addEventListener('mousemove', function (e) {
      var box = hit.getBoundingClientRect(), x = d.xMin + ((e.clientX - box.left) / box.width) * (d.xMax - d.xMin), best = 0
      d.xs.forEach(function (v, i) { if (Math.abs(v - x) < Math.abs(d.xs[best] - x)) best = i })
      var X = sx(d.xs[best]), html = '<line class="chart__cross" x1="' + X + '" x2="' + X + '" y1="' + d.M.t + '" y2="' + (d.M.t + d.ih) + '" />'
      d.series.forEach(function (s) { if (s.ys[best] <= d.yTop) html += '<circle class="chart__dot" data-slot="' + s.slot + '" cx="' + X + '" cy="' + sy(s.ys[best]) + '" r="4" />' })
      cross.innerHTML = html
      readout.innerHTML = '<b>' + d.xFmt[best] + '</b>' + d.series.map(function (s) { return '<span><i data-slot="' + s.slot + '"></i>' + (d.series.length > 1 ? s.name + ': ' : '') + s.yFmt[best] + '</span>' }).join('')
    })
    hit.addEventListener('mouseleave', function () { cross.innerHTML = ''; readout.innerHTML = '<span class="chart__hint">Hover over the chart for exact values.</span>' })
    void NS
  })

  // ---------- Playgrounds ----------
  $$('[data-playground]').forEach(function (el) {
    if (!el.classList.contains('play')) return
    var def = (window.HP_PLAY || {})[el.dataset.playground]; if (!def) return
    var inputs = $$('input', el)
    function run() {
      var v = {}
      inputs.forEach(function (i) { v[i.dataset.id] = +i.value; var f = def.formats[i.dataset.id]; $('[data-out="' + i.dataset.id + '"]', el).textContent = f ? f(+i.value) : i.value })
      var r = def.compute(v)
      $('.play__outputs', el).innerHTML = r.outputs.map(function (o) { return '<div class="play__output"><b>' + o.value + '</b><span>' + o.label + '</span>' + (o.note ? '<small>' + o.note + '</small>' : '') + '</div>' }).join('')
      $('.play__verdict', el).innerHTML = r.verdict || ''
    }
    inputs.forEach(function (i) { i.addEventListener('input', run) }); run()
  })
})()
