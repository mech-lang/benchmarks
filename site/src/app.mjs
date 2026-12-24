// GitLab Pages can serve older HTML with a newer script at the same path.
// Check the page before importing any modules that bind controls at load time.
const url = new URL(location.href);
const retry = new URL(url);
retry.searchParams.set('reload', Date.now());

function showError(error) {
  console.error(error);
  const summary = document.getElementById('selection-summary');
  const alert = document.getElementById('load-error');
  summary.textContent = 'Results unavailable';
  alert.hidden = false;
  alert.textContent = 'Could not load measured results. ';
  const link = document.createElement('a');
  link.href = retry.href;
  link.textContent = 'Retry';
  alert.append(link);
}

async function loadGame() {
  if (!document.getElementById('tabs') || !document.getElementById('settings-toggle')) {
    if (url.searchParams.has('reload')) throw new Error('Outdated benchmark page');
    location.replace(retry.href);
    return;
  }
  if (url.searchParams.has('reload')) {
    url.searchParams.delete('reload');
    history.replaceState(history.state, '', url);
  }
  const {start} = await import('./game.mjs');
  await start();
}

loadGame().catch(showError);
