// The wall's card for a dashboard, in Chromance's own style ("Neon wire"). Add it as:
//   type: custom:chromance-card
const BASE = new URL('.', import.meta.url).href

// [name, the colours it shows of itself]
const AMBIENT = [
  ['Warm white', ['#ffc98a', '#ffdcae']], ['Solid', ['#8b3dff', '#8b3dff']], ['Breathe', ['#2a0b55', '#c026d3', '#2a0b55']],
  ['Drift', ['#22d3ee', '#a855f7', '#fb7185', '#f59e0b']], ['Sparkle', ['#171430', '#ffffff', '#171430', '#8fd8ff', '#171430']],
  ['Aurora', ['#04261b', '#22ff88', '#22d3ee', '#1d3fd6']], ['Embers', ['#2a0500', '#ff5a00', '#ffb000']],
  ['Fireworks', ['#12031f', '#fde047', '#fb7185', '#22d3ee']], ['Plasma', ['#1d4ed8', '#a855f7', '#e11d48']],
  ['Ripples', ['#0c0b12', '#22d3ee', '#0c0b12', '#f97316', '#0c0b12']], ['Bar flow', ['#ef4444', '#eab308', '#22c55e', '#3b82f6', '#a855f7']],
]
const MUSIC = ['Bloom', 'Sound pulse', 'Sound spectrum', 'Zones']
const PALETTES = [["Sunset",[[0,120,0,0],[22,179,22,0],[51,255,104,0],[85,167,22,18],[135,100,0,103],[198,16,0,130],[255,0,0,160]]],["Splash",[[0,126,11,255],[127,197,1,22],[175,210,157,172],[221,157,3,112],[255,157,3,112]]],["Breeze",[[0,1,6,7],[89,1,99,111],[153,144,209,255],[255,0,73,82]]],["Departure",[[0,8,3,0],[42,23,7,0],[63,75,38,6],[84,169,99,38],[106,213,169,119],[116,255,255,255],[138,135,255,138],[148,22,255,24],[170,0,255,0],[191,0,136,0],[212,0,55,0],[255,0,55,0]]],["Fire",[[0,0,0,0],[46,18,0,0],[96,113,0,0],[108,142,3,1],[119,175,17,1],[146,213,44,2],[174,255,82,4],[188,255,115,4],[202,255,156,4],[218,255,203,4],[234,255,255,4],[244,255,255,71],[255,255,255,255]]],["Icefire",[[0,0,0,0],[59,0,9,45],[119,0,38,255],[149,3,100,255],[180,23,199,255],[217,100,235,255],[255,255,255,255]]],["Light Pink",[[0,19,2,39],[25,26,4,45],[51,33,6,52],[76,68,62,125],[102,118,187,240],[109,163,215,247],[114,217,244,255],[122,159,149,221],[149,113,78,188],[183,128,57,155],[255,146,40,123]]],["Autumn",[[0,26,1,1],[51,67,4,1],[84,118,14,1],[104,137,152,52],[112,113,65,1],[122,133,149,59],[124,137,152,52],[135,113,65,1],[142,139,154,46],[163,113,13,1],[204,55,3,1],[249,17,1,1],[255,17,1,1]]],["Magred",[[0,0,0,0],[63,42,0,45],[127,255,0,255],[191,255,0,45],[255,255,0,0]]],["Yelmag",[[0,0,0,0],[42,42,0,0],[84,255,0,0],[127,255,0,45],[170,255,0,255],[212,255,55,45],[255,255,255,0]]],["Orange & Teal",[[0,0,150,92],[55,0,150,92],[200,255,72,0],[255,255,72,0]]],["Tiamat",[[0,1,2,14],[33,2,5,35],[100,13,135,92],[120,43,255,193],[140,247,7,249],[160,193,17,208],[180,39,255,154],[200,4,213,236],[220,39,252,135],[240,193,213,253],[255,255,249,255]]],["April Night",[[0,1,5,45],[10,1,5,45],[25,5,169,175],[40,1,5,45],[61,1,5,45],[76,45,175,31],[91,1,5,45],[112,1,5,45],[127,249,150,5],[143,1,5,45],[162,1,5,45],[178,255,92,0],[193,1,5,45],[214,1,5,45],[229,223,45,72],[244,1,5,45],[255,1,5,45]]],["Sakura",[[0,196,19,10],[65,255,69,45],[130,223,45,72],[195,255,82,103],[255,223,13,17]]],["Aurora",[[0,1,5,45],[64,0,200,23],[128,0,255,0],[170,0,243,45],[200,0,135,7],[255,1,5,45]]],["Atlantica",[[0,0,28,112],[50,32,96,255],[100,0,243,45],[150,12,95,82],[200,25,190,95],[255,40,170,80]]],["Candy2",[[0,39,33,34],[25,4,6,15],[48,49,29,22],[73,224,173,1],[89,177,35,5],[130,4,6,15],[163,255,114,6],[186,224,173,1],[211,39,33,34],[255,1,1,1]]],["Toxy Reaf",[[0,1,221,53],[255,73,3,178]]]]

const gradient = (colours) => `linear-gradient(90deg, ${colours.join(', ')})`
const paletteColours = (stops) => stops.map(([at, r, g, b]) => `rgb(${r},${g},${b}) ${(at / 2.55).toFixed(0)}%`)
const hex = (rgb) => (rgb ? '#' + rgb.map((v) => v.toString(16).padStart(2, '0')).join('') : '#a855f7')
const esc = (text) => String(text).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])

const DEFAULTS = {
  wall: 'light.chromance_wall', follow: 'switch.chromance_follow_the_music', ambient: 'select.chromance_ambient_effect',
  ambient_colours: 'select.chromance_ambient_colours', music: 'select.chromance_music_effect',
  music_colours: 'select.chromance_music_colours', music_colour: 'light.chromance_music_colour',
  detection: 'switch.chromance_music_detection', kick: 'switch.chromance_kick_mode',
  sensitivity: 'number.chromance_microphone_sensitivity', showing: 'sensor.chromance_showing', tempo: 'sensor.chromance_tempo',
  buffer: 'sensor.chromance_buffer',
}

// what the sound held back is for, in the order of the bar
const USES = [['ahead', 'Looking ahead at the music'], ['sync', 'Lights waiting for each other'], ['early', 'Tapping and fine-tuning'], ['spare', 'Spare']]
const long = (ms) => (ms < 1000 ? `${ms} ms` : `${(ms / 1000).toFixed(2)} s`)

const STYLE = `
:host { display: block; }
ha-card, .card { display: flex; flex-direction: column; gap: 16px; padding: 18px; background: #1b1a26; color: #f4f3fa;
  border: 1px solid #34324a; border-radius: 16px; box-shadow: 0 0 32px #a855f714; font: 15px/1.4 "Space Grotesk Chromance", "Segoe UI", system-ui, sans-serif; }
button, select, input { font: inherit; color: inherit; }
button, select { cursor: pointer; background: #222131; border: 1px solid #34324a; border-radius: 12px; }
button:hover, select:hover { border-color: #a855f7; }
:focus-visible { outline: 2px solid #a855f7; outline-offset: 2px; }
header { display: flex; align-items: center; gap: 12px; }
header svg { flex: none; filter: drop-shadow(0 0 6px #a855f766); }
header .what { flex: 1; min-width: 0; }
h2 { margin: 0; font-size: 18px; font-weight: 700; }
.what p { margin: 0; color: #aaa7c0; font-size: 13px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.switch { appearance: none; flex: none; position: relative; width: 46px; height: 26px; margin: 0; border-radius: 99px; background: #34324a; cursor: pointer; }
.switch::after { content: ''; position: absolute; top: 3px; left: 3px; width: 20px; height: 20px; border-radius: 50%; background: #aaa7c0; transition: transform .15s; }
.switch:checked { background: #a855f7; box-shadow: 0 0 14px #a855f788; }
.switch:checked::after { transform: translateX(20px); background: #fff; }
.modes { display: grid; grid-template-columns: repeat(3, 1fr); }
.modes button { border-radius: 0; margin-left: -1px; padding: 10px 4px; }
.modes button:first-child { border-radius: 12px 0 0 12px; margin: 0; }
.modes button:last-child { border-radius: 0 12px 12px 0; }
.on-choice { background: #a855f7 !important; border-color: #a855f7 !important; color: #12031f; font-weight: 700; position: relative; }
.line { display: flex; align-items: center; gap: 12px; }
.line .name { flex: 1; min-width: 0; }
.name small { display: block; color: #aaa7c0; font-size: 12px; }
output { padding: 1px 10px; border: 1px solid #34324a; border-radius: 99px; background: #222131; font-size: 13px; font-variant-numeric: tabular-nums; }
input[type=range] { appearance: none; width: 100%; height: 26px; margin: 4px 0 0; background: none; cursor: pointer; }
input[type=range]::-webkit-slider-runnable-track { height: 6px; border-radius: 99px; background: linear-gradient(90deg, transparent var(--fill), #34324a var(--fill)), linear-gradient(90deg, #22d3ee, #a855f7, #fb7185); }
input[type=range]::-moz-range-track { height: 6px; border-radius: 99px; background: linear-gradient(90deg, transparent var(--fill), #34324a var(--fill)), linear-gradient(90deg, #22d3ee, #a855f7, #fb7185); }
input[type=range]::-webkit-slider-thumb { appearance: none; width: 20px; height: 20px; margin-top: -7px; border-radius: 50%; background: #fff; border: 5px solid #a855f7; box-shadow: 0 0 12px #a855f788; }
input[type=range]::-moz-range-thumb { width: 10px; height: 10px; border-radius: 50%; background: #fff; border: 5px solid #a855f7; }
section { display: flex; flex-direction: column; gap: 10px; }
h3 { margin: 0; display: flex; align-items: baseline; gap: 8px; font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: #aaa7c0; }
h3::before { content: ''; align-self: center; width: 9px; height: 10px; background: linear-gradient(90deg, #22d3ee, #a855f7, #fb7185); clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%); }
h3 small { text-transform: none; letter-spacing: 0; font-size: 12px; font-weight: 400; }
.tiles { display: grid; grid-template-columns: repeat(auto-fill, minmax(92px, 1fr)); gap: 8px; }
.tiles button { display: flex; flex-direction: column; gap: 7px; padding: 8px 8px 7px; font-size: 13px; text-align: left; }
.tiles i { height: 16px; border-radius: 6px; }
.tiles button.picked { border-color: #a855f7; background: #272538; font-weight: 700; box-shadow: 0 0 14px #a855f755; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; }
.chips button { padding: 6px 13px; border-radius: 99px; font-size: 14px; }
.colours { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
.colours > button { padding: 5px 12px; border-radius: 99px; font-size: 13px; }
.colours select { flex: 1; min-width: 120px; padding: 6px 10px; font-size: 13px; }
.colours input[type=color] { width: 42px; height: 32px; padding: 3px; border: 1px solid #34324a; border-radius: 10px; background: #222131; cursor: pointer; }
.strip { height: 6px; border-radius: 99px; }
details summary { cursor: pointer; color: #aaa7c0; font-size: 13px; }
details[open] summary { margin-bottom: 10px; }
details .line { margin-top: 10px; }
.track { position: relative; height: 8px; border-radius: 99px; overflow: hidden; background: linear-gradient(90deg, #22d3ee, #a855f7, #fb7185); }
.track i { position: absolute; top: 0; bottom: 0; width: 2px; background: #1b1a26; }
h3 output { margin-left: auto; text-transform: none; letter-spacing: 0; color: #f4f3fa; }
.uses { display: flex; flex-direction: column; gap: 2px; margin: 0; padding: 0; list-style: none; font-size: 13px; }
.uses li { display: flex; justify-content: space-between; gap: 8px; color: #aaa7c0; }
.uses li span:last-child { color: #f4f3fa; font-variant-numeric: tabular-nums; }
.away { color: #aaa7c0; }
.dim { opacity: .5; }
`

const LOGO = `<svg width="34" height="34" viewBox="0 0 256 256" aria-hidden="true"><defs><linearGradient id="w" x1="40" y1="40" x2="216" y2="216" gradientUnits="userSpaceOnUse"><stop stop-color="#22d3ee"/><stop offset=".5" stop-color="#a855f7"/><stop offset="1" stop-color="#fb7185"/></linearGradient></defs><path d="M197 88 128 48 59 88V168L128 208 197 168" fill="none" stroke="url(#w)" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/>${[[197, 88], [128, 48], [59, 88], [59, 168], [128, 208], [197, 168]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="11" fill="#fff"/>`).join('')}</svg>`

class ChromanceCard extends HTMLElement {
  static getStubConfig() { return {} }
  getCardSize() { return 9 }
  getGridOptions() { return { columns: 12, min_columns: 6 } }

  setConfig(config) {
    this._ids = { ...DEFAULTS, ...config }
    this._seen = null
    this._open = false
    if (!this.shadowRoot) {
      this.attachShadow({ mode: 'open' })
      this.shadowRoot.addEventListener('click', (e) => this._click(e))
      this.shadowRoot.addEventListener('change', (e) => this._change(e))
      this.shadowRoot.addEventListener('input', (e) => this._input(e))
      // not rebuilt while a slider is held or a list is open
      this.shadowRoot.addEventListener('pointerdown', (e) => { if (e.target.matches('input[type=range]')) this._held = true })
      this.shadowRoot.addEventListener('focusin', (e) => { if (e.target.matches('select')) this._held = true })
      const release = () => { if (this._held) { this._held = false; setTimeout(() => this._render(), 400) } }
      this.shadowRoot.addEventListener('focusout', release)
      this.shadowRoot.addEventListener('pointerup', (e) => { if (e.target.matches('input[type=range]')) release() })
      this.shadowRoot.addEventListener('pointercancel', release)
      this.shadowRoot.addEventListener('toggle', (e) => { this._open = e.target.open }, true)
    }
  }

  set hass(hass) {
    this._hass = hass
    const seen = Object.keys(DEFAULTS).map((key) => hass.states[this._ids[key]])
    if (this._seen && seen.every((s, i) => s === this._seen[i])) return
    this._seen = seen
    if (!this._held) this._render()
  }

  _state(key) {
    const s = this._hass.states[this._ids[key]]
    return s && s.state !== 'unavailable' ? s : null
  }
  _call(domain, service, key, data = {}) {
    this._hass.callService(domain, service, { entity_id: this._ids[key], ...data })
  }

  _click(e) {
    const button = e.target.closest('button')
    if (!button) return
    const { mode, ambient, music, look, which } = button.dataset
    if (mode === 'off') this._call('light', 'turn_off', 'wall')
    else if (mode) {
      this._call('switch', mode === 'follow' ? 'turn_on' : 'turn_off', 'follow')
      this._call('light', 'turn_on', 'wall')
    }
    if (ambient) this._call('select', 'select_option', 'ambient', { option: ambient })
    if (music) this._call('select', 'select_option', 'music', { option: music })
    if (look) this._call('select', 'select_option', which, { option: look })
  }

  _change(e) {
    const { target } = e
    const { act, which } = target.dataset
    if (act === 'power') this._call('light', target.checked ? 'turn_on' : 'turn_off', 'wall')
    if (act === 'bright') this._call('light', 'turn_on', 'wall', { brightness_pct: Number(target.value) })
    if (act === 'palette' && target.value) this._call('select', 'select_option', which, { option: target.value })
    if (act === 'colour') {
      const rgb_color = [1, 3, 5].map((at) => parseInt(target.value.slice(at, at + 2), 16))
      this._call('light', 'turn_on', which === 'ambient_colours' ? 'wall' : 'music_colour', { rgb_color })
    }
    if (act === 'detection' || act === 'kick') this._call('switch', target.checked ? 'turn_on' : 'turn_off', act)
    if (act === 'sensitivity') this._call('number', 'set_value', 'sensitivity', { value: Number(target.value) })
    if (target.matches('select')) target.blur()
  }

  _input(e) {
    const { target } = e
    if (target.type !== 'range') return
    const span = target.max - target.min
    target.style.setProperty('--fill', `${((target.value - target.min) / span) * 100}%`)
    const out = target.parentElement.querySelector('output')
    if (out) out.textContent = target.dataset.act === 'bright' ? `${target.value}%` : target.value
  }

  _slider(label, hint, act, min, max, step, value, shown) {
    const fill = ((value - min) / (max - min)) * 100
    return `<div><div class="line"><span class="name">${label}${hint ? `<small>${hint}</small>` : ''}</span><output>${shown}</output></div>
      <input type="range" data-act="${act}" aria-label="${label}" min="${min}" max="${max}" step="${step}" value="${value}" style="--fill:${fill}%"></div>`
  }

  _colours(which, colourKey) {
    const select = this._state(which)
    if (!select) return ''
    const now = select.state
    const colour = hex(colourKey === 'wall' ? this._state('wall')?.attributes.rgb_color : this._hass.states[this._ids.music_colour]?.attributes.rgb_color)
    const palette = PALETTES.find(([name]) => name === now)
    const choice = (name, text) => `<button data-which="${which}" data-look="${name}" class="${now === name ? 'on-choice' : ''}" aria-pressed="${now === name}">${text}</button>`
    return `<div class="colours">${choice('Its own', 'Its own')}${choice('One colour', 'One colour')}
      <input type="color" data-act="colour" data-which="${which}" value="${colour}" aria-label="Pick a colour" title="Pick a colour">
      <select data-act="palette" data-which="${which}" class="${palette ? 'on-choice' : ''}" aria-label="Palette">
        <option value="">Palette…</option>${PALETTES.map(([name]) => `<option${name === now ? ' selected' : ''}>${esc(name)}</option>`).join('')}
      </select></div>
      ${palette ? `<div class="strip" style="background:${gradient(paletteColours(palette[1]))}"></div>` : ''}`
  }

  // Pulsewire's buffer, whole: every part relative to the others. Each light's wait is under More
  _buffer() {
    const sensor = this._state('buffer')
    const held = Number(sensor?.state)
    if (!(held > 0)) return ''
    const uses = USES.map(([key, name]) => [name, Number(sensor.attributes[key]) || 0]).filter(([, ms]) => ms > 0)
    let before = 0
    const lines = uses.slice(0, -1).map(([, ms]) => `<i style="left:${((before += ms) / held) * 100}%"></i>`).join('')
    return `<section><h3>Buffer <output>${long(held)}</output></h3>
      <div class="track" role="img" aria-label="Sound held back ${long(held)}">${lines}</div>
      <ul class="uses">${uses.map(([name, ms]) => `<li><span>${name}</span><span>${long(ms)}</span></li>`).join('')}</ul></section>`
  }

  _waits() {
    const lights = this._state('buffer')?.attributes.lights
    if (!lights?.length) return ''
    return `<div class="line"><span class="name">Each light waits<small>So all show at the same moment</small></span></div>
      <ul class="uses">${lights.map((l) => `<li><span>${esc(l.name)}</span><span>${long(Number(l.ms) || 0)}</span></li>`).join('')}</ul>`
  }

  _render() {
    if (!this._hass) return
    const wall = this._state('wall')
    if (!wall) {
      this.shadowRoot.innerHTML = `<style>${STYLE}</style><ha-card><header>${LOGO}<div class="what"><h2>Chromance</h2><p class="away">The sculpture does not answer</p></div></header></ha-card>`
      return
    }
    const on = wall.state === 'on'
    const follow = this._state('follow')?.state === 'on'
    const mode = !on ? 'off' : follow ? 'follow' : 'ambient'
    const ambient = this._state('ambient')?.state
    const music = this._state('music')?.state
    const showing = this._state('showing')?.state
    const bpm = Number(this._state('tempo')?.state)
    const about = !on ? 'Off' : follow && showing === 'music' ? `${music} to the music${bpm > 0 ? `, ${Math.round(bpm)} BPM` : ''}` : `${ambient ?? 'Ambient'}${follow ? ', waiting for music' : ''}`
    const percent = on ? Math.round(((wall.attributes.brightness ?? 0) / 255) * 100) : 0
    const modeButton = (name, text) => `<button data-mode="${name}" class="${mode === name ? 'on-choice' : ''}" aria-pressed="${mode === name}">${text}</button>`
    const toggle = (key, label, hint) => this._state(key) ? `<label class="line"><span class="name">${label}<small>${hint}</small></span><input type="checkbox" class="switch" data-act="${key}"${this._state(key).state === 'on' ? ' checked' : ''}></label>` : ''
    const sensitivity = this._state('sensitivity')
    this.shadowRoot.innerHTML = `<style>${STYLE}</style><ha-card>
      <header>${LOGO}<div class="what"><h2>Chromance</h2><p>${esc(about)}</p></div>
        <input type="checkbox" class="switch" data-act="power" aria-label="The wall on or off"${on ? ' checked' : ''}></header>
      <div class="modes" role="group" aria-label="What the wall does">${modeButton('follow', 'Follow music')}${modeButton('ambient', 'Ambient')}${modeButton('off', 'Off')}</div>
      ${this._slider('Brightness', '', 'bright', 1, 100, 1, percent || 1, `${percent}%`)}
      <section class="${mode === 'off' ? 'dim' : ''}">
        <h3>Ambient <small>without music</small></h3>
        <div class="tiles">${AMBIENT.map(([name, colours]) => `<button data-ambient="${name}" class="${ambient === name ? 'picked' : ''}" aria-pressed="${ambient === name}"><i style="background:${gradient(colours)}"></i>${name}</button>`).join('')}</div>
        ${ambient === 'Warm white' ? '' : this._colours('ambient_colours', 'wall')}
      </section>
      <section class="${mode === 'follow' ? '' : 'dim'}">
        <h3>Music <small>${follow ? 'while music plays' : 'used with Follow music'}</small></h3>
        <div class="chips">${MUSIC.map((name) => `<button data-music="${name}" class="${music === name ? 'on-choice' : ''}" aria-pressed="${music === name}">${name}</button>`).join('')}</div>
        ${this._colours('music_colours', 'music_colour')}
      </section>
      ${this._buffer()}
      <details${this._open ? ' open' : ''}><summary>More</summary>
        ${toggle('detection', 'Music detection', 'Without the PC, listen with the microphone')}
        ${toggle('kick', 'Kick mode', 'The beat drives the music effects')}
        ${sensitivity ? this._slider('Microphone sensitivity', '', 'sensitivity', 0.5, 3, 0.1, Number(sensitivity.state), Number(sensitivity.state)) : ''}
        ${this._waits()}
      </details>
    </ha-card>`
  }
}

// a font cannot be declared inside a card, only on the page
const face = document.createElement('style')
face.textContent = `@font-face { font-family: "Space Grotesk Chromance"; font-weight: 300 700; font-display: swap; src: url("${BASE}space-grotesk.woff2") format("woff2"); }`
document.head.append(face)

if (!customElements.get('chromance-card')) {
  customElements.define('chromance-card', ChromanceCard)
  window.customCards = window.customCards || []
  window.customCards.push({ type: 'chromance-card', name: 'Chromance', description: 'The LED wall: mode, brightness, effects and colours' })
}
