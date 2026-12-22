const ot = require('opentype.js')
const fs = require('node:fs')
const path = require('node:path')

const families = ['Times New Roman', 'Times New Roman Bold', 'Times New Roman Bold Italic', 'Georgia Bold']
const color = /^#[a-f0-9]{6}$/i

// File-name aliases per family: macOS ships the long names, Windows the 8.3 ones.
const aliases = {
  'Times New Roman': ['Times New Roman.ttf', 'times.ttf'],
  'Times New Roman Bold': ['Times New Roman Bold.ttf', 'timesbd.ttf'],
  'Times New Roman Bold Italic': ['Times New Roman Bold Italic.ttf', 'timesbi.ttf'],
  'Georgia Bold': ['Georgia Bold.ttf', 'georgiab.ttf'],
  // metric-compatible substitutes for machines without the Microsoft core fonts
  'Liberation Serif': ['LiberationSerif-Regular.ttf'],
  'Liberation Serif Bold': ['LiberationSerif-Bold.ttf'],
  'Liberation Serif Bold Italic': ['LiberationSerif-BoldItalic.ttf'],
  'DejaVu Serif': ['DejaVuSerif.ttf'],
  'DejaVu Serif Bold': ['DejaVuSerif-Bold.ttf'],
}
const substitutes = {
  'Times New Roman': ['Liberation Serif', 'DejaVu Serif'],
  'Times New Roman Bold': ['Liberation Serif Bold', 'DejaVu Serif Bold'],
  'Times New Roman Bold Italic': ['Liberation Serif Bold Italic'],
  'Georgia Bold': ['DejaVu Serif Bold', 'Liberation Serif Bold'],
}

function fontDirs() {
  const dirs = []
  if (process.env.FIGURE_FONT_DIR) dirs.push(process.env.FIGURE_FONT_DIR)
  if (process.platform === 'win32') {
    dirs.push(path.join(process.env.WINDIR || 'C:\\Windows', 'Fonts'))
    if (process.env.LOCALAPPDATA) dirs.push(path.join(process.env.LOCALAPPDATA, 'Microsoft', 'Windows', 'Fonts'))
  } else if (process.platform === 'darwin') {
    dirs.push('/System/Library/Fonts/Supplemental', '/Library/Fonts', '/System/Library/Fonts',
      path.join(process.env.HOME || '', 'Library/Fonts'))
  } else {
    dirs.push('/usr/share/fonts', '/usr/local/share/fonts',
      path.join(process.env.HOME || '', '.fonts'), path.join(process.env.HOME || '', '.local/share/fonts'))
  }
  return dirs.filter(Boolean)
}

function walk(dir, depth, out) {
  let entries
  try { entries = fs.readdirSync(dir, { withFileTypes: true }) } catch { return }
  for (const e of entries) {
    const full = path.join(dir, e.name)
    if (e.isDirectory() && depth > 0) walk(full, depth - 1, out)
    else if (e.isFile() && /\.(ttf|otf)$/i.test(e.name)) out.set(e.name.toLowerCase(), full)
  }
}

function fontIndex() {
  const out = new Map()
  for (const dir of fontDirs()) walk(dir, 3, out)
  return out
}

function resolveFont(name, index) {
  if (/[\\/]/.test(name) || /\.(ttf|otf)$/i.test(name)) {
    if (fs.existsSync(name)) return name
    throw Error('Font file not found: ' + name)
  }
  const chain = [name, ...(substitutes[name] || [])]
  for (const fam of chain) {
    for (const file of aliases[fam] || [fam + '.ttf']) {
      const hit = index.get(file.toLowerCase())
      if (hit) return hit
    }
  }
  const looked = fontDirs()
  throw Error('Font not found: ' + name + '. Looked in: ' + (looked.join(', ') || '(no font directory)') +
    '. Set FIGURE_FONT_DIR to a folder that contains ' + name + '.ttf')
}

module.exports = function layer(layout, w, h) {
  if (layout.width !== w || layout.height !== h || !layout.labels?.length)
    throw Error('Layout must match original dimensions and contain labels')
  const names = layout.fonts || families
  const index = fontIndex()
  const loaded = new Map()
  function load(id) {
    if (!loaded.has(id)) {
      const name = names[id]
      if (!name) throw Error('Unknown font index ' + id)
      loaded.set(id, ot.loadSync(resolveFont(name, index)))
    }
    return loaded.get(id)
  }
  // First font that actually has the glyph: the requested face, then the other
  // default faces, then any extra font listed in the layout.
  function pick(id, ch) {
    const first = load(id)
    if (first.charToGlyphIndex(ch)) return first
    for (const i of [1, 2, 3, 0, ...names.keys()]) {
      if (i === id) continue
      try {
        const f = load(i)
        if (f.charToGlyphIndex(ch)) return f
      } catch { /* optional fallback face may be missing */ }
    }
    throw Error('Unsupported glyph: ' + ch)
  }
  let svg = '<svg xmlns="http://www.w3.org/2000/svg" width="' + w * 4 + '" height="' + h * 4 + '" viewBox="0 0 ' + w + ' ' + h + '">'
  const footer = layout.whiteFooter
  if (Number.isFinite(footer) && footer > 0 && footer < h)
    svg += '<rect x="0" y="' + footer + '" width="' + w + '" height="' + (h - footer) + '" fill="white"/>'
  for (const { x, y, size, text, width, font: id = 1, color: fill = '#101726', left = false } of layout.labels) {
    if (![x, y, size, width].every(Number.isFinite) || size <= 0 || width <= 0 ||
        !color.test(fill) || !text.trim()) throw Error('Invalid label: ' + text)
    const runs = text.split('|').map((s, i) => {
      const want = i % 2 ? 2 : id
      let advance = 0
      const chars = []
      for (const ch of s) {
        const f = pick(want, ch)
        chars.push({ f, ch, at: advance })
        advance += f.getAdvanceWidth(ch, size)
      }
      return { chars, advance }
    })
    const len = runs.reduce((n, r) => n + r.advance, 0)
    const k = Math.min(1, width / len)
    const origin = left ? x : x - len * k / 2
    let dx = 0
    svg += '<g fill="' + fill + '" transform="translate(' + origin + ' ' + y + ') scale(' + k + ' 1)">'
    for (const { chars, advance } of runs) {
      for (const { f, ch, at } of chars) {
        if (ch === ' ') continue
        const glyphs = f.getPath(ch, dx + at, 0, size)
        if (!glyphs.commands.length) continue
        const b = glyphs.getBoundingBox()
        if (origin + k * b.x1 < 0 || origin + k * b.x2 > w || y + b.y1 < 0 || y + b.y2 > h)
          throw Error('Label outside canvas: ' + text)
        svg += glyphs.toSVG(3)
      }
      dx += advance
    }
    svg += '</g>'
  }
  return Buffer.from(svg + '</svg>')
}
