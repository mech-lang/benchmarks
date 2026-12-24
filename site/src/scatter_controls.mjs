// Viewports are expressed in axis coordinates (log₂ ratios or percentiles).
// The host owns the data and selection. Gestures only change the visible range.
export function scatterCoordinates(domain, {left, top, w, h}) {
  return {
    x: value => left + (value - domain.xMin) / (domain.xMax - domain.xMin) * w,
    y: value => top + (domain.yMax - value) / (domain.yMax - domain.yMin) * h
  };
}

export function encodeViewport(domain) {
  if (!domain) return '';
  return [domain.xMin, domain.xMax, domain.yMin, domain.yMax]
    .map(value => Number(value.toPrecision(12))).join(',');
}

export function decodeViewport(value) {
  if (!value) return null;
  const fields = value.split(',');
  if (fields.length !== 4 || fields.some(field => !field.trim())) return null;
  const [xMin, xMax, yMin, yMax] = fields.map(Number);
  if (![xMin, xMax, yMin, yMax].every(Number.isFinite) || xMin >= xMax || yMin >= yMax) return null;
  return {xMin, xMax, yMin, yMax};
}

export function clampScatterDomain(domain, limits, fitted = limits) {
  if (!domain) return null;
  function range(min, max, lower, upper, base) {
    const size = Math.min(upper - lower, Math.max(base / 64, max - min));
    const start = Math.max(lower, Math.min(upper - size, min));
    return [start, Math.min(upper, start + size)];
  }
  const [xMin, xMax] = range(domain.xMin, domain.xMax, limits.xMin, limits.xMax, fitted.xMax - fitted.xMin);
  const [yMin, yMax] = range(domain.yMin, domain.yMax, limits.yMin, limits.yMax, fitted.yMax - fitted.yMin);
  return {xMin, xMax, yMin, yMax};
}

export function cameraDomain(domain, fitted, limits, bounds, from, to, factor = 1) {
  const {left, top, w, h} = bounds;
  const dx = domain.xMax - domain.xMin, dy = domain.yMax - domain.yMin;
  const width = Math.min(limits.xMax - limits.xMin, Math.max((fitted.xMax - fitted.xMin) / 64, dx / factor));
  const height = Math.min(limits.yMax - limits.yMin, Math.max((fitted.yMax - fitted.yMin) / 64, dy / factor));
  const xMin = domain.xMin + (from.x - left) * dx / w - (to.x - left) * width / w;
  const yMax = domain.yMax - (from.y - top) * dy / h + (to.y - top) * height / h;
  return clampScatterDomain({xMin, xMax: xMin + width, yMin: yMax - height, yMax}, limits, fitted);
}

export function tickStep(span, pixels, spacing, zoomed) {
  const step = span * spacing / pixels;
  return zoomed ? 2 ** Math.ceil(Math.log2(step)) : Math.max(1, Math.ceil(step));
}

export function bindZoomButtons(getController, root = document) {
  root.querySelector('#zoom-in').onclick = () => getController()?.zoom(1.5);
  root.querySelector('#zoom-out').onclick = () => getController()?.zoom(1 / 1.5);
  root.querySelector('#zoom-reset').onclick = () => getController()?.reset();
}

function gesture(pointers) {
  const [a, b] = pointers.values();
  if (!b) return {center: a, distance: 1};
  return {
    center: {x: (a.x + b.x) / 2, y: (a.y + b.y) / 2},
    distance: Math.max(1, Math.hypot(a.x - b.x, a.y - b.y))
  };
}

// A render owns one controller. During a gesture only the layer transforms
// and ticks change. On release the host lays out constant-size marks and labels.
export function attachScatterControls({svg, domain, fitted, limits, bounds, plotContent, heat, updateTicks, onStart, onCommit}) {
  const {left, top, w, h} = bounds;
  const pointers = new Map();
  const listeners = new AbortController();
  const listen = (type, handler, options) => svg.addEventListener(type, handler, {...options, signal: listeners.signal});
  let current = domain, start, frame = null, timer = null, active = false;

  function local(event) {
    const rect = svg.getBoundingClientRect();
    return {x: (event.clientX - rect.left) * bounds.width / rect.width,
      y: (event.clientY - rect.top) * bounds.height / rect.height};
  }
  const inside = p => p.x >= left && p.x <= left + w && p.y >= top && p.y <= top + h;
  function paint() {
    frame = null;
    const c = scatterCoordinates(current, bounds);
    const sx = (domain.xMax - domain.xMin) / (current.xMax - current.xMin);
    const sy = (domain.yMax - domain.yMin) / (current.yMax - current.yMin);
    const matrix = `matrix(${sx} 0 0 ${sy} ${c.x(domain.xMin) - sx * left} ${c.y(domain.yMax) - sy * top})`;
    plotContent.setAttribute('transform', matrix);
    heat?.setAttribute('transform', matrix);
    updateTicks(current, true);
  }
  function move(from, to, factor) {
    const next = cameraDomain(current, fitted, limits, bounds, from, to, factor);
    if (Object.keys(next).every(key => Math.abs(next[key] - current[key]) < 1e-10)) return false;
    if (!active) {
      active = true;
      svg.setAttribute('data-gesturing', '');
      onStart?.();
    }
    current = next;
    if (frame === null) frame = requestAnimationFrame(paint);
    return true;
  }
  function stop() {
    clearTimeout(timer);
    if (frame !== null) cancelAnimationFrame(frame);
    frame = timer = null;
    svg.removeAttribute('data-gesturing');
    active = false;
  }
  function finish() {
    if (!active) return;
    stop();
    onCommit(current);
  }
  function zoom(factor) {
    const center = {x: left + w / 2, y: top + h / 2};
    if (move(center, center, factor)) finish();
  }
  function reset() {
    onCommit(null);
  }
  listen('wheel', event => {
    const p = local(event);
    if (!inside(p) || pointers.size) return;
    const unit = event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? h : 1;
    const pinch = event.ctrlKey || event.metaKey;
    const moved = pinch ? move(p, p, Math.exp(-event.deltaY * unit * .008))
      : move(p, {x: p.x - event.deltaX * unit, y: p.y - event.deltaY * unit}, 1);
    // At the edge let ordinary scrolling continue down the page.
    if (pinch || moved) event.preventDefault();
    if (moved) {
      clearTimeout(timer);
      timer = setTimeout(finish, 100);
    }
  }, {passive: false});
  listen('pointerdown', event => {
    const p = local(event);
    if (event.button !== 0 || !inside(p) || pointers.size >= 2) return;
    clearTimeout(timer);
    pointers.set(event.pointerId, p);
    start = gesture(pointers).center;
  });
  listen('pointermove', event => {
    if (!pointers.has(event.pointerId)) return;
    const before = gesture(pointers);
    pointers.set(event.pointerId, local(event));
    const after = gesture(pointers);
    if (!active && pointers.size === 1 && Math.hypot(after.center.x - start.x, after.center.y - start.y) < 4) return;
    if (!active) for (const id of pointers.keys()) {
      if (!svg.hasPointerCapture(id)) svg.setPointerCapture(id);
    }
    move(active ? before.center : start, after.center, after.distance / before.distance);
    event.preventDefault();
  });
  function release(event) {
    if (event.type === 'lostpointercapture' && event.target !== svg) return;
    if (!pointers.delete(event.pointerId)) return;
    if (pointers.size) start = gesture(pointers).center;
    else finish();
  }
  listen('pointerup', release);
  listen('pointercancel', release);
  listen('lostpointercapture', release);
  listen('keydown', event => {
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    const offset = {ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1]}[event.key];
    if (offset) {
      const origin = {x: left, y: top};
      move(origin, {x: left - offset[0] * w / 8, y: top - offset[1] * h / 8}, 1);
      finish();
    } else if (event.key === '+' || event.key === '=') zoom(1.5);
    else if (event.key === '-') zoom(1 / 1.5);
    else if (event.key === '0') reset();
    else return;
    event.preventDefault();
  });
  return {zoom, reset, destroy() {
    listeners.abort();
    stop();
    for (const id of pointers.keys()) if (svg.hasPointerCapture(id)) svg.releasePointerCapture(id);
    pointers.clear();
  }};
}
