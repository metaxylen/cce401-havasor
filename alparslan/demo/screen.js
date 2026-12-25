/* Draws the screen. Streamlit calls this again with new data; the map's shapes stay, so colours change in place. */
export default function ({ data: D, parentElement, setTriggerValue }) {
const root = parentElement.querySelector('#root');
const $ = id => root.querySelector('#' + id);
const SVG = ['svg','path','rect','line','text','g'];
const el = (tag, attrs = {}, text) => {
  const node = SVG.includes(tag) ? document.createElementNS('http://www.w3.org/2000/svg', tag) : document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
};
const MONTHS = ['Oca','Şub','Mar','Nis','May','Haz','Tem','Ağu','Eyl','Eki','Kas','Ara'];
const LONG = ['Ocak','Şubat','Mart','Nisan','Mayıs','Haziran','Temmuz','Ağustos','Eylül','Ekim','Kasım','Aralık'];
const monthShort = p => MONTHS[+p.slice(5,7)-1];
const monthLong = p => LONG[+p.slice(5,7)-1] + ' ' + p.slice(0,4);
const fmt = v => v.toFixed(1).replace('.', ',');
const state = root.havasor ||= { shapes: {} };
clearInterval(state.timer); state.timer = null;

/* One scale for the whole screen: pale sky (clean) to smog brown and plum (dirty). */
const STOPS = [[0,'#e6f5f9'],[5,'#bfe6e1'],[8,'#cbe0a6'],[11,'#f0d772'],[15,'#eca84c'],[20,'#cb663a'],[28,'#94303e'],[45,'#431437']];
const rgb = h => [1,3,5].map(i => parseInt(h.slice(i,i+2),16));
function colour(v) {
  if (v >= STOPS.at(-1)[0]) return STOPS.at(-1)[1];
  const i = Math.max(1, STOPS.findIndex(s => s[0] >= v));
  const [a,ca] = STOPS[i-1], [b,cb] = STOPS[i], t = (v-a)/(b-a);
  return 'rgb(' + rgb(ca).map((c,k) => Math.round(c + (rgb(cb)[k]-c)*t)).join(',') + ')';
}
const tip = $('tip');
function hover(node, lines) {
  node.onpointermove = e => {
    tip.replaceChildren(...lines().map((line, i) => el(i ? 'div' : 'b', {}, line)));
    tip.style.display = 'block';
    tip.style.left = Math.min(e.clientX+12, innerWidth-tip.offsetWidth-4)+'px';
    tip.style.top = Math.max(4, e.clientY-tip.offsetHeight-10)+'px';
  };
  node.onpointerleave = () => tip.style.display = 'none';
}
tip.style.display = 'none';

const calls = D.mcp.calls, maps = calls.filter(c => c.name === 'air_map').map(c => c.result);
const asked = maps[0], year = maps.at(-1);          // the asked part of the year, and the whole year
const rows = asked.rows, byName = Object.fromEntries(rows.map(r => [r.city, r]));
const yearByName = Object.fromEntries(year.rows.map(r => [r.city, r]));
const reply = D.reply, wholeYear = D.period === D.year, wide = () => root.clientWidth > 820;

/* ---- answer ---- */
{
  const box = $('answer'), v = reply.value;
  const dark = v !== null && v >= 18;
  box.style.background = v === null ? '#e4eaee'
    : `linear-gradient(105deg, ${colour(dark ? v+6 : v*0.45)} 0%, ${colour(v)} 100%)`;
  box.style.color = dark ? '#fff' : '#14222e';
  const words = el('div');
  words.append(el('h1', {}, reply.headline), el('p', {}, reply.detail));
  reply.notes.forEach(n => words.append(el('p', {class:'small'}, n)));
  if (D.refused) {
    const picks = el('div', {class:'picks'});
    D.examples.forEach(q => { const b = el('button', {type:'button'}, q); b.onclick = () => setTriggerValue('pick', q); picks.append(b); });
    words.append(picks);
  }
  box.replaceChildren(words);
  if (reply.big) {
    const big = el('div', {class:'big'});
    big.append(el('b', {}, reply.big), el('span', {}, `µg/m³ ${reply.pollutant} · ${reply.label}`));
    box.append(big);
  }
}

/* ---- the path of the answer, in plain words ---- */
{
  const first = calls[0], res = first.result;
  let tool = first.name, did, got;
  if (D.refused) did = 'soru anlaşılmadı, yalnız harita istendi';
  if (first.name === 'air_summary') {
    const two = calls.filter(c => c.name === 'air_summary').length > 1;
    const unit = res.rows[0].period.length === 10 ? 'gün' : 'ay';
    did = two ? 'iki mevsimi ayrı ayrı sordu' : `${res.city} için ${unit} ${unit} değerleri istedi`;
    if (two) { tool += ' × 2'; got = calls.slice(0,2).map(c => `${c.result.start.slice(5,7) === '12' ? 'Kış' : {'03':'İlkbahar','06':'Yaz','09':'Sonbahar'}[c.result.start.slice(5,7)]} ${fmt(c.result.pm2_5_mean)}`).join(' · '); }
    else got = `${res.city}: ${res.rows.length} ${unit}, ortalaması ${fmt(res.pm2_5_mean)}` +
      (D.intent === 'month' ? `; ${reply.label}: ${reply.big}` : ` (${res.hours} saatlik veri)`);
  } else if (first.name === 'compare_cities') {
    did = `${res.rows.length} ili karşılaştırdı`;
    got = res.rows.map(r => `${r.city} ${fmt(r.pm2_5_mean)}`).join(' · ');
  } else {
    did ||= '81 ilin ortalamasını sordu';
    got = `81 il: en yüksek ${res.rows[0].city} ${fmt(res.rows[0].pm2_5_mean)}, en düşük ${res.rows.at(-1).city} ${fmt(res.rows.at(-1).pm2_5_mean)}`;
  }
  const cell = (label, ...content) => { const d = el('div'), s = el('span'); s.append(...content); d.append(el('small', {}, label), s); d.title = s.textContent; return d; };
  $('strip').replaceChildren(
    cell('1 · Soru', D.asked ? `“${D.asked}”` : 'Açılış: harita istendi'),
    cell('2 · MCP ile çağrılan araç', el('code', {}, tool), ' ' + did),
    cell('3 · Araçtan dönen veri', got));
}

/* ---- map ---- */
const map = $('map'), geo = D.geo;
if (!state.labels) {
  map.setAttribute('viewBox', `-4 -6 ${geo.width+8} ${geo.height+12}`);
  for (const [name, p] of Object.entries(geo.provinces)) {
    state.shapes[name] = el('path', {d:p.path, fill:'#e4eaee'});
    map.append(state.shapes[name]);
  }
  state.labels = el('g'); map.append(state.labels);
}
const shapes = state.shapes, labels = state.labels;
for (const [name, path] of Object.entries(shapes)) {
  path.classList.toggle('on', D.cities.includes(name));
  if (D.cities.includes(name)) map.insertBefore(path, labels);
}
const home = () => {
  if (reply.month) {
    const months = reply.months || year.months, source = D.intent === 'country' && !wholeYear ? byName : yearByName;
    const i = months.indexOf(reply.month);
    return { value: n => source[n].monthly_pm2_5[i], title: monthLong(reply.month) + ' ortalaması', sub: 'PM2.5, 81 il merkezi', who: false };
  }
  return { value: n => byName[n].pm2_5_mean, title: '81 il merkezinde PM2.5', sub: D.period, who: wholeYear };
};
let view = home();
function paint(next) {
  view = next;
  for (const [name, path] of Object.entries(shapes)) {
    path.style.fill = colour(view.value(name));
    hover(path, () => [name, `PM2.5  ${fmt(view.value(name))} µg/m³`, view.title]);
  }
  $('mapTitle').textContent = view.title;
  $('mapSub').textContent = view.sub;
  const ticks = [[5, view.who && wide() ? '5: DSÖ yıllık' : '5', view.who ? 'who' : ''], [15,'15'], [28,'28'], [45,'45+']];
  $('ticks').replaceChildren(...ticks.map(([v,t,c]) => {
    const s = el('span', {class:c||''}, t); s.style.left = v*100/45+'%';
    if (v === 45) s.style.transform = 'translateX(-100%)';
    return s;
  }));
  labelMap();
}
function sizeMap() {
  const aspect = (geo.height+12) / (geo.width+8), width = map.clientWidth || 800;
  let height = width * aspect;
  if (wide()) {  // as large as the window allows, without pushing the map's lower edge off a laptop screen
    const scroller = document.querySelector('[data-testid="stMain"]');
    const top = map.getBoundingClientRect().top + (scroller ? scroller.scrollTop : 0);
    height = Math.min(height, Math.max(300, innerHeight - top - 14));
  }
  map.style.height = height + 'px';
}
function labelMap() {
  labels.replaceChildren();
  const scale = Math.min((map.clientWidth || 800) / (geo.width+8), (map.clientHeight || 340) / (geo.height+12));
  const size = Math.min(34, (wide() ? 14.5 : 11.5) / scale);
  const order = Object.keys(shapes).sort((a,b) => view.value(b) - view.value(a));
  const wanted = ['city','month','seasons','compare'].includes(D.intent) ? D.cities : [order[0], order.at(-1), 'İstanbul', 'Ankara', 'İzmir'];
  const placed = [];
  for (const name of new Set(wanted)) {
    const p = geo.provinces[name], text = `${name} ${fmt(view.value(name))}`, half = text.length*size*0.27;
    const x = Math.max(half, Math.min(geo.width-half, p.x));
    let y = p.y;
    while (placed.some(q => Math.abs(q.x-x) < q.half+half && Math.abs(q.y-y) < size*1.1)) y += size*1.15;
    placed.push({x, y, half});
    const t = el('text', {x, y, 'text-anchor':'middle', 'font-size':size}, text);
    t.style.strokeWidth = size*0.28 + 'px';
    labels.append(t);
  }
}
sizeMap();
requestAnimationFrame(() => { sizeMap(); paint(view); drawChart(); });
$('ramp').style.background = 'linear-gradient(90deg,' + STOPS.map(s => `${s[1]} ${s[0]*100/45}%`).join(',') + ')';

const button = $('play');
const label = playing => { button.classList.toggle('on', playing); button.querySelector('span').textContent = playing ? 'Durdur' : 'Yılı oynat'; };
label(false);
button.onclick = () => {
  const stop = () => { clearInterval(state.timer); state.timer = null; label(false); paint(home()); };
  if (state.timer) return stop();
  let i = 0;
  const frame = () => paint({ value: n => yearByName[n].monthly_pm2_5[i], title: monthLong(year.months[i]) + ' ortalaması',
                              sub: `Yıl oynatılıyor: ${i+1}. ay / ${year.months.length}`, who: false });
  label(true); frame();
  state.timer = setInterval(() => ++i < year.months.length ? frame() : stop(), 900);
};

/* ---- chart ---- */
function drawChart() {
  const host = $('chart'); host.replaceChildren();
  const CITY_INK = ['#2a5cab','#d0542c','#1a8f75','#8a4fb5'];
  const room = () => wide() ? Math.max(170, $('mapCard').offsetHeight - $('chartSub').offsetTop - $('chartSub').offsetHeight - 40) : 190;
  const title = (t, s) => { $('chartTitle').textContent = t; $('chartSub').textContent = s; };
  const width = () => Math.max(250, host.clientWidth || 340);
  function frame(max, height) {
    const W = width(), svg = el('svg', {viewBox:`0 0 ${W} ${height}`});
    const bottom = height-20, left = 26, y = v => bottom - v/max*(bottom-16);
    const step = max > 60 ? 20 : max > 24 ? 10 : 5;
    for (let v = 0; v <= max; v += step)
      svg.append(el('line', {x1:left, x2:W, y1:y(v), y2:y(v), stroke:'#e3ebef'}),
                 el('text', {x:left-5, y:y(v)+3.5, 'text-anchor':'end', 'font-size':10.5, fill:'#4d6272'}, v));
    return {svg, W, y, left, bottom};
  }
  const tick = (f, x, text) => f.svg.append(el('text', {x, y:f.bottom+14, 'text-anchor':'middle', 'font-size':10.5, fill:'#4d6272'}, text));
  function columns(points, marked, tickOf) {
    const f = frame(Math.max(10, ...points.map(p => p.v))*1.08, room());
    const slot = (f.W-f.left)/points.length, gap = points.length > 14 ? 1.5 : 4;
    points.forEach((p,i) => {
      const x = f.left + i*slot + gap/2, w = slot-gap;
      const bar = el('rect', {x, y:f.y(p.v), width:w, height:f.bottom-f.y(p.v), rx:Math.min(4, w/2), fill:colour(p.v)});
      if (p.label === marked) { bar.setAttribute('stroke', '#14222e'); bar.setAttribute('stroke-width', 2); }
      hover(bar, () => [p.title, `PM2.5  ${fmt(p.v)} µg/m³`]);
      f.svg.append(bar);
      const t = tickOf(p, i);
      if (t) tick(f, x+w/2, t);
      if (p.label === marked) f.svg.append(el('text', {x:Math.min(f.W-14, x+w/2), y:f.y(p.v)-5, 'text-anchor':'middle', 'font-size':11.5, 'font-weight':700, fill:'#14222e'}, fmt(p.v)));
    });
    host.append(f.svg);
  }
  const monthly = r => ({v:r.pm2_5_mean, label:r.period, title:monthLong(r.period)});

  if (D.intent === 'city' || D.intent === 'month') {
    const data = calls[0].result, daily = data.rows[0].period.length === 10;
    title(`${data.city}: ${daily ? 'gün gün' : 'ay ay'} PM2.5`, 'µg/m³');
    const points = data.rows.map(r => daily ? {v:r.pm2_5_mean, label:r.period, title:+r.period.slice(8) + ' ' + monthLong(r.period)} : monthly(r));
    const top = points.reduce((a,b) => b.v > a.v ? b : a).label;
    columns(points, reply.month || top, (p,i) => daily ? (i%5 === 0 ? +p.label.slice(8) : '') : monthShort(p.label));
  } else if (D.intent === 'seasons') {
    const two = calls.filter(c => c.name === 'air_summary').map(c => c.result);
    title(`${two[0].city}: iki mevsim, ay ay`, `PM2.5, µg/m³ · solda üç ay ortalaması ${fmt(two[0].pm2_5_mean)}, sağda ${fmt(two[1].pm2_5_mean)}`);
    columns(two.flatMap(c => c.rows.map(monthly)), null, p => monthShort(p.label));
  } else if (D.intent === 'country') {
    title('Türkiye geneli, ay ay PM2.5', '81 il merkezinin ortalaması, µg/m³');
    columns(reply.series.map((v,i) => ({v, label:reply.months[i], title:monthLong(reply.months[i])})), reply.month, p => monthShort(p.label));
  } else if (D.intent === 'compare') {
    const cmp = calls[0].result.rows, months = cmp[0].months.map(m => m.period);
    title('Karşılaştırma', 'PM2.5, µg/m³');
    const legend = el('div'); legend.style.cssText = 'display:flex;flex-wrap:wrap;gap:4px 14px;margin:6px 0 2px;font-size:12.5px';
    cmp.forEach((c,i) => {
      const item = el('span'), key = el('i');
      key.style.cssText = `display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:5px;background:${CITY_INK[i]}`;
      item.append(key, `${c.city} ${fmt(c.pm2_5_mean)}`); legend.append(item);
    });
    host.append(legend);
    const f = frame(Math.max(10, ...cmp.flatMap(c => c.months.map(m => m.pm2_5_mean)))*1.08, room() - legend.offsetHeight - 8);
    const slot = (f.W-f.left)/months.length;
    months.forEach((m,j) => {
      const group = Math.min(slot*0.8, months.length === 1 ? 180 : 999), w = group/cmp.length, start = f.left + j*slot + (slot-group)/2;
      cmp.forEach((c,i) => {
        const v = c.months[j].pm2_5_mean;
        const bar = el('rect', {x:start+i*w+0.75, y:f.y(v), width:Math.max(1,w-1.5), height:f.bottom-f.y(v), rx:2, fill:CITY_INK[i]});
        hover(bar, () => [monthLong(m), ...cmp.map(k => `${k.city}  ${fmt(k.months[j].pm2_5_mean)} µg/m³`)]);
        f.svg.append(bar);
      });
      tick(f, f.left+j*slot+slot/2, monthShort(m));
    });
    host.append(f.svg);
  } else {
    const best = D.intent === 'ranking' && reply.value === rows.at(-1).pm2_5_mean;
    title(best ? 'En temiz ve en kirli 5' : 'En kirli ve en temiz 5',
          `PM2.5, µg/m³` + (wholeYear ? ' · kesik çizgi: DSÖ yıllık kılavuz değeri (5)' : ` · ${D.period}`));
    let picked = [...rows.slice(0,5), null, ...rows.slice(-5)];
    if (best) picked = [...rows.slice(-5).reverse(), null, ...rows.slice(0,5).reverse()];
    const max = rows[0].pm2_5_mean, W = width(), line = Math.max(19, Math.min(30, (room()-8)/picked.length));
    const svg = el('svg', {viewBox:`0 0 ${W} ${picked.length*line+6}`});
    svg.style.marginTop = '6px';
    const x = v => 100 + v/max*(W-136);
    picked.forEach((r,i) => {
      const y = i*line+4, mid = y + line/2 + 1;
      if (!r) return svg.append(el('text', {x:80, y:mid, 'font-size':12, fill:'#4d6272'}, '…'));
      const bar = el('rect', {x:100, y:y+2, width:x(r.pm2_5_mean)-100, height:line-6, rx:4, fill:colour(r.pm2_5_mean), stroke:'#14222e', 'stroke-opacity':.18});
      hover(bar, () => [r.city, `PM2.5  ${fmt(r.pm2_5_mean)} µg/m³`, `${rows.indexOf(r)+1}. sırada`]);
      svg.append(el('text', {x:94, y:mid+3, 'text-anchor':'end', 'font-size':12, fill:'#14222e'}, r.city), bar,
                 el('text', {x:x(r.pm2_5_mean)+6, y:mid+3, 'font-size':12, fill:'#14222e'}, fmt(r.pm2_5_mean)));
    });
    if (wholeYear) svg.append(el('line', {x1:x(5), x2:x(5), y1:2, y2:picked.length*line+2, stroke:'#14222e', 'stroke-dasharray':'3 3'}));
    host.append(svg);
  }
}

/* ---- details for whoever opens them ---- */
$('mcpIntro').textContent = `Model Context Protocol (${D.mcp.protocol}): program veriye yalnız adı ve girdileri belli “araçlarla” ulaşır. ` +
  `Sunucuda ${D.mcp.tools.length} araç var: ${D.mcp.tools.join(', ')}. Cevap, harita ve grafik yalnız aşağıdaki çağrılardan dönen sayılardan çizildi.`;
$('calls').replaceChildren(...calls.map(c => {
  const li = el('li'), code = el('code');
  code.append(el('b', {}, c.name), `(${Object.entries(c.args).map(([k,v]) => `${k}=${JSON.stringify(v)}`).join(', ')})`);
  const res = c.result, more = el('details');
  const short = {...res, rows: res.rows.slice(0,2).map(r => r.months ? {...r, months:r.months.slice(0,2)} : r)};
  more.append(el('summary', {}, `Dönen: ${res.rows.length} satır · ${c.ms} ms`),
              el('pre', {}, JSON.stringify(short, null, 1) + (res.rows.length > 2 ? `\n… ${res.rows.length-2} satır daha` : '')));
  li.append(code, more);
  return li;
}));

/* Redraw when the window changes. */
state.redraw = () => { sizeMap(); paint(view); drawChart(); };
if (!state.observer) {
  let seen = root.clientWidth;
  state.observer = new ResizeObserver(() => { if (root.clientWidth !== seen) { seen = root.clientWidth; state.redraw(); } });
  state.observer.observe(root);
}
return () => clearInterval(state.timer);
}
