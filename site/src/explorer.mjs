// Navigation and chart actions for the Mech benchmark explorers.
export function mountHeader() {
  const header = document.querySelector('body > header');
  const brand = header.querySelector('.mech-sign, .mech-wordmark');
  const controls = header.querySelector('nav');
  header.classList.add('site-header');
  header.innerHTML = `
    <div class="header-inner">
      <a class="brand" href="https://mech-lang.org/" aria-label="Mech home"></a>
      <nav class="top-nav" aria-label="Primary navigation">
        <a href="https://about.mech-lang.org">About</a>
        <a href="https://mech-lang.org/blog/">Blog</a>
        <a href="https://mech-lang.org/community/">Community</a>
        <a href="https://docs.mech-lang.org">Docs</a>
        <a href="https://mech-lang.org/explore/">Explore</a>
      </nav>
    </div>`;
  header.querySelector('.brand').append(brand);
  controls.className = 'mech-tools';
  controls.setAttribute('aria-label','Display and repository');
  controls.insertAdjacentHTML('beforeend',`
    <span class="mech-stars">
      <a href="https://github.com/mech-lang/mech" target="_blank" rel="noopener" aria-label="Star mech-lang/mech on GitHub">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 .7a11.5 11.5 0 0 0-3.64 22.4c.58.1.79-.25.79-.56v-2.23c-3.22.7-3.9-1.37-3.9-1.37-.53-1.34-1.29-1.7-1.29-1.7-1.05-.72.08-.71.08-.71 1.16.08 1.78 1.2 1.78 1.2 1.04 1.77 2.72 1.26 3.38.96.1-.75.4-1.26.74-1.55-2.57-.3-5.27-1.29-5.27-5.69 0-1.26.45-2.28 1.19-3.09-.12-.29-.52-1.47.11-3.05 0 0 .97-.31 3.16 1.18a10.9 10.9 0 0 1 5.76 0c2.2-1.49 3.16-1.18 3.16-1.18.63 1.58.23 2.76.11 3.05.74.81 1.19 1.83 1.19 3.09 0 4.42-2.71 5.39-5.29 5.68.42.36.79 1.06.79 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 12 .7Z"/></svg>
      Star</a>
      <a href="https://github.com/mech-lang/mech/stargazers" target="_blank" rel="noopener" data-repository-stars></a>
    </span>`);
  header.querySelector('.header-inner').append(controls);

  // Keep both navigation rows reachable while the chart and sidebar scroll.
  const measure = () => document.documentElement.style.setProperty('--mech-head-height', header.offsetHeight + 'px');
  measure();
  new ResizeObserver(measure).observe(header);

  const repo = header.querySelector('[data-repository-stars]');
  function setStars(n, suffix = '') {
    const count = n.toLocaleString('en-US');
    repo.textContent = count;
    repo.title = 'mech-lang/mech on GitHub · ' + count + ' stars' + suffix;
    repo.setAttribute('aria-label', repo.title);
  }
  setStars(318, ' on December 22, 2026');
  if (!document.body.classList.contains('chart-only')) {
    fetch('https://api.github.com/repos/mech-lang/mech', {
      credentials: 'omit', referrerPolicy: 'no-referrer', redirect: 'error'
    }).then(r => r.ok ? r.json() : null).then(data => {
      const stars = data?.stargazers_count;
      if (Number.isSafeInteger(stars) && stars >= 0) setStars(stars);
    }).catch(() => {}); // Retain the dated count if offline or rate limited.
  }
}

export const tabIcon=path=>`<svg viewBox="0 0 20 20" aria-hidden="true"><path d="${path}"/></svg>`;
const paths = {
  scatter:'M3 2v15h15M7 13h.01m4-6h.01m4 3h.01m2-6h.01M6 8h.01M12 14h.01',
  rankings:'M2 10h16M5 7v6m5-8v10m5-8v6M3 5h.01m4 7h.01m8-7h.01',
  benchmark:'M6 2h8M10 2v3M15 6l2-2M10 8v4l3 1M17 11.5a7 7 0 1 1-14 0 7 7 0 1 1 14 0Z',
  mech:'M7 5l-5 5 5 5m6-10 5 5-5 5M11 3 9 17',
  data:'M2 3h16v14H2zM2 7h16M2 12h16M8 7v10M13 7v10',
  language:'M10 18a8 8 0 1 0 0-16 8 8 0 0 0 0 16M2 10h16M10 2c-5 4-5 12 0 16 5-4 5-12 0-16',
  play:'M5 3v14l11-7z',
  pause:'M6 4v12M14 4v12',
  swap:'M2 6h16l-4-4M18 14H2l4 4',
  filters:'M3 5h14M3 10h14M3 15h14',
  search:'M14 8.5a5.5 5.5 0 1 1-11 0 5.5 5.5 0 1 1 11 0M13 13l5 5'
};
const actionIcons = {
  'settings-toggle': '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M2 6h3m4 0h9M2 14h9m4 0h3"/><circle cx="7" cy="6" r="2"/><circle cx="13" cy="14" r="2"/></svg>',
  'help': '<svg aria-hidden="true" viewBox="0 0 20 20"><circle cx="10" cy="10" r="8"/><path d="M9 9h1v5m-1 0h2M10 6v.3"/></svg>',
  'export': '<svg viewBox="0 0 20 20"><path d="M10 2v11m-5-5 5 5 5-5M3 13v4h14v-4"/></svg>',
  'share-chart': '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M8 12l4-4m-6 5-2 2a3 3 0 0 1-4-4l4-4a3 3 0 0 1 4 0m6-1 2-2a3 3 0 0 1 4 4l-4 4a3 3 0 0 1-4 0" transform="translate(1 1) scale(.9)"/></svg>',
  'enlarge': '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M2 8V2h6m4 0h6v6m0 4v6h-6m-4 0H2v-6"/></svg>',
};

export function explorerIcon(name) {
  return actionIcons[name] ?? tabIcon(paths[name]);
}

export function mountTabs(strip) {
  function reveal() {
    const active = strip.querySelector('[aria-pressed=true]');
    if (!active || strip.clientWidth === 0 || strip.scrollWidth <= strip.clientWidth) return;
    const bounds = strip.getBoundingClientRect(), item = active.getBoundingClientRect();
    if (item.left < bounds.left || item.right > bounds.right)
      strip.scrollLeft += item.left - bounds.left + (item.width - bounds.width) / 2;
  }
  new ResizeObserver(() => {
    document.documentElement.style.setProperty('--tabs-height', strip.offsetHeight + 'px');
    reveal();
  }).observe(strip);
  strip.addEventListener('click', reveal);
  new MutationObserver(reveal).observe(strip, {subtree:true, attributes:true, attributeFilter:['aria-pressed','hidden']});
}

// A host supplies the measurement-specific actions and layout. The controls,
// fullscreen state, keyboard shortcuts and share panel are common.
export function bindChartActions({onMethod, onExport, onShare, onExpand, onLayout, onClear, onEscape}) {
  const byId = id => document.getElementById(id);
  const settings = byId('settings-toggle'), fullscreen = byId('fullscreen-controls');
  const expand = byId('enlarge'), narrow = matchMedia('(max-width: 900px)');
  const chart = document.body;
  for (const [id, text] of [['settings-toggle','Controls'], ['help','Method'], ['export','Export CSV'],
      ['share-chart','Share'], ['enlarge','']]) {
    byId(id).innerHTML = explorerIcon(id) + '<span>' + text + '</span>';
  }
  function showSettings(show) {
    const expanded = chart.classList.contains('expanded');
    const button = expanded ? fullscreen : settings;
    button.setAttribute('aria-expanded', String(show));
    chart.classList.toggle(expanded ? 'expanded-controls' : 'settings-collapsed', expanded ? show : !show);
    fullscreen.textContent = expanded && show ? 'Hide controls' : 'Controls';
    onClear();
    onLayout?.();
  }
  function setExpanded(on) {
    chart.classList.toggle('expanded', on);
    chart.classList.remove('expanded-controls');
    fullscreen.hidden = !on;
    fullscreen.setAttribute('aria-expanded', 'false');
    fullscreen.textContent = 'Controls';
    expand.setAttribute('aria-pressed', String(on));
    expand.title = on ? 'Exit fullscreen' : 'Fullscreen chart';
    expand.setAttribute('aria-label', expand.title);
    expand.lastElementChild.textContent = on ? 'Exit fullscreen' : '';
    onClear();
    onExpand(on);
  }
  const toggle = event => showSettings(event.currentTarget.getAttribute('aria-expanded') !== 'true');
  settings.onclick = fullscreen.onclick = toggle;
  expand.onclick = () => setExpanded(!chart.classList.contains('expanded'));
  byId('help').onclick = onMethod;
  byId('export').onclick = onExport;
  byId('share-chart').onclick = onShare;
  const defaultSettings = () => {
    if (!chart.classList.contains('expanded')) showSettings(!narrow.matches && !chart.classList.contains('winter'));
  };
  narrow.addEventListener('change', defaultSettings);
  window.addEventListener('theme-changed', defaultSettings);
  defaultSettings();
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !event.defaultPrevented && chart.classList.contains('expanded') && onEscape?.()) {
      event.preventDefault();
      setExpanded(false);
    }
  });
  return {setExpanded, showSettings};
}

export async function copyField(field, status, message = 'Copied') {
  try {
    await navigator.clipboard.writeText(field.value);
    status.textContent = message;
  } catch {
    field.focus();
    field.select();
    status.textContent = 'Selected. Use your copy shortcut.';
  }
}

export function shareChart({url, title, openDialog}) {
  const chart = new URL(url);
  chart.searchParams.set('embed', '1');
  const panel = openDialog('Share chart', `
    <label class="share-label" for="chart-link">Chart link</label>
    <div class="share-field"><input id="chart-link" type="url" readonly><button class="bordered" id="copy-chart-link">Copy</button></div>
    <a id="open-shared-chart" target="_blank" rel="noopener noreferrer">Open chart ↗</a>
    <label class="share-label" for="chart-iframe">HTML embed</label>
    <div class="share-field"><textarea id="chart-iframe" rows="4" readonly></textarea><button class="bordered" id="copy-chart-iframe">Copy</button></div>
    <p id="chart-copy-status" role="status" class="quiet"></p>`);
  const link = panel.querySelector('#chart-link'), embed = panel.querySelector('#chart-iframe');
  link.value = panel.querySelector('#open-shared-chart').href = chart.href;
  const frame = document.createElement('iframe');
  frame.src = chart.href;
  frame.title = title;
  frame.width = '100%';
  frame.height = '640';
  frame.loading = 'lazy';
  frame.style.border = '0';
  embed.value = frame.outerHTML;
  const status = panel.querySelector('#chart-copy-status');
  panel.querySelector('#copy-chart-link').onclick = () => copyField(link, status);
  panel.querySelector('#copy-chart-iframe').onclick = () => copyField(embed, status);
}
