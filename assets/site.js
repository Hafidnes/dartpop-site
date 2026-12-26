'use strict';
const $ = selector => document.querySelector(selector);
const theme = $('#theme');
function setTheme(dark) {
  document.documentElement.dataset.dark = dark;
  theme.setAttribute('aria-pressed', dark);
  theme.hidden = false;
}
setTheme(matchMedia('(prefers-color-scheme: dark)').matches);
theme.onclick = () => setTheme(document.documentElement.dataset.dark !== 'true');
const languages = $('.lang');
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && languages.open) {
    languages.open = false;
    languages.querySelector('summary').focus();
  }
});
document.addEventListener('click', e => {
  if (!languages.contains(e.target)) languages.open = false;
});

function choose(group, chosen) {
  for (const button of group.children) button.setAttribute('aria-pressed',button === chosen);
}
function gallery() {
  const devices = $('#devices');
  devices.hidden = false;
  $('#iPad').hidden = true;
  devices.onclick = e => {
    if (e.target.tagName !== 'BUTTON') return;
    choose(devices,e.target);
    for (const grid of document.querySelectorAll('.gallery')) {
      grid.hidden = grid.id !== e.target.getAttribute('aria-controls');
    }
  };
  const dialog = $('dialog');
  if (!dialog.showModal) return;
  for (const link of document.querySelectorAll('.gallery a')) {
    link.onclick = e => {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      $('dialog img').alt = link.firstElementChild.alt;
      $('dialog img').src = link.href;
      dialog.showModal();
    };
  }
  dialog.onclick = () => dialog.close();
}

function demo() {
  const values = [20,1,18,4,13,6,10,15,2,17,3,19,7,16,8,11,14,9,12,5];
  const board = $('#board');
  const ok = $('#ok'), undo = $('#undo'), modes = $('#modes-demo');
  function point(angle,r) {
    const t = angle*Math.PI/180;
    return [r*Math.sin(t),-r*Math.cos(t)];
  }
  function sector(a, r, R) {
    return 'M'+point(a-9,r)+' L'+point(a-9,R)+' A'+R+' '+R+' 0 0 1 '+point(a+9,R)
      +' L'+point(a+9,r)+' A'+r+' '+r+' 0 0 0 '+point(a-9,r)+' Z';
  }
  let svg = '<svg viewBox="-206 -206 412 412" xmlns="http://www.w3.org/2000/svg"><circle r="204" fill="#08101e" stroke="#688298" stroke-width="2"/>';
  values.forEach((v,i) => {
    const a = i*18, single = i%2 ? '#f4e7c9':'#192536', ring = i%2 ? '#00ad82':'#fa465b';
    for (const [r,R,c] of [[16,98,single],[98,108,ring],[108,160,single],[160,170,ring]]) {
      svg += '<path fill="'+c+'" stroke="#b1b8ae" stroke-width=".8" d="'+sector(a,r,R)+'"/>';
    }
    const [x,y] = point(a,186);
    svg += '<text x="'+x+'" y="'+(y+7)+'" text-anchor="middle" fill="#fff" font-size="21" font-weight="700">'+v+'</text>';
  });
  board.innerHTML = svg+'<circle r="16" fill="#00ad82"/><circle r="7" fill="#ff425b"/></svg>';

  // The keyboard picker exposes all the same beds, including zero.
  const picker = document.createElement('select');
  picker.setAttribute('aria-label',$('#game strong').textContent);
  picker.add(new Option('S / D / T',''));
  for (const n of [0,25,50]) picker.add(new Option(String(n),String(n)));
  for (const prefix of ['S','D','T']) {
    for (let n=1;n<=20;n++) picker.add(new Option(prefix+n,prefix+n));
  }
  $('.quick').after(picker);
  picker.onchange = () => { if (picker.value) hit(picker.value); picker.selectedIndex = 0; };

  let remaining = 501, darts = [];
  function left() {
    return remaining - darts.reduce((sum,d) => sum + d.points,0);
  }
  function render() {
    const result = left();
    $('#total').textContent = result < 0 ? remaining : result;
    $('#throws').textContent = result < 0 ? ok.dataset.bust : result === 0 ? ok.dataset.win :
      [0,1,2].map(i => darts[i]?.label ?? '–').join(' · ');
    ok.textContent = result === 0 ? ok.dataset.again : ok.dataset.confirm;
    undo.disabled = ok.disabled = !darts.length;
    picker.disabled = result <= 0 || darts.length === 3;
    for (const b of document.querySelectorAll('.quick button')) b.disabled = picker.disabled;
    $('#marker')?.remove();
    const d = darts[darts.length-1];
    if (d) $('#board svg').insertAdjacentHTML('beforeend','<circle id="marker" r="6" stroke="#091224" stroke-width="2" fill="#ffdc54" cx="'+d.x+'" cy="'+d.y+'"/>');
  }
  function hit(label,x,y) {
    if (left() <= 0 || darts.length >= 3) return;
    const mult = {S:1,D:2,T:3}[label[0]];
    const n = Number(mult ? label.slice(1) : label);
    if (x === undefined) [x,y] = mult ? point(values.indexOf(n)*18,[0,133,165,103][mult]) : [0,n===50?0:n===25?12:177];
    darts.push({label,points:n*(mult || 1),x,y});
    render();
  }
  $('#board svg').onclick = e => {
    const {x,y} = new DOMPoint(e.clientX,e.clientY).matrixTransform(e.currentTarget.getScreenCTM().inverse());
    const r = Math.hypot(x,y);
    const bed = Math.floor((Math.atan2(x,-y)*180/Math.PI+369)%360/18);
    const prefix = r>=160 ? 'D' : r>=98 && r<=108 ? 'T':'S';
    if (r<=204) hit(r>170?'0':r<=7?'50':r<=16?'25':prefix+values[bed],x,y);
  };
  for (const b of document.querySelectorAll('.quick button')) b.onclick = () => hit(b.textContent);
  undo.onclick = () => { darts.pop(); render(); };
  ok.onclick = () => {
    const next = left();
    if (next === 0) remaining = Number($('#modes-demo [aria-pressed=true]').textContent);
    if (next > 0) remaining = next;
    darts = [];
    render();
  };
  modes.onclick = e => {
    if (e.target.tagName !== 'BUTTON') return;
    choose(modes,e.target);
    remaining = Number(e.target.textContent);
    darts = [];
    render();
  };
  render();
  $('#game').hidden = false;
}
if ($('#game')) { gallery(); demo(); }
