#!/usr/bin/env node
/**
 * Cross-platform setup for figure-forge-sr (macOS, Windows, Linux).
 *
 *   node scripts/setup.cjs
 *
 * Steps: check Node, `npm ci`, then fetch and SHA-256-verify the platform build of
 * Real-ESRGAN (ncnn Vulkan) and OxiPNG 10.2.1 into .tools/.
 * A file with the same asset name in archive/runtime/ is used instead of downloading.
 * Nothing here is needed when REALESRGAN_BIN, REALESRGAN_MODELS and OXIPNG_BIN are set.
 */
const fs = require('node:fs')
const os = require('node:os')
const path = require('node:path')
const crypto = require('node:crypto')
const { spawnSync } = require('node:child_process')

const root = path.resolve(__dirname, '..')
const tools = path.join(root, '.tools')
const cache = path.join(root, 'archive', 'runtime')

const MAC_RESRGAN = { repo: 'xinntao/Real-ESRGAN', id: 63494474, name: 'realesrgan-ncnn-vulkan-20220424-macos.zip', sha: 'e0ad05580abfeb25f8d8fb55aaf7bedf552c375b5b4d9bd3c8d59764d2cc333a' }
const TARGETS = {
  'darwin-arm64': {
    resrgan: MAC_RESRGAN,
    oxipng: { repo: 'oxipng/oxipng', id: 541682884, name: 'oxipng-10.2.1-aarch64-apple-darwin.tar.gz', sha: '7039fcfc78e8aa1ed2b57d848057a0296f082e92b3e1807ac65402d10d926764' },
  },
  'darwin-x64': {
    resrgan: MAC_RESRGAN,
    oxipng: { repo: 'oxipng/oxipng', id: 541682093, name: 'oxipng-10.2.1-x86_64-apple-darwin.tar.gz', sha: '111883bbe42b25e01cb1ca41f39f8094e4830b173f0e42be342ecc4ca48f3131' },
  },
  'win32-x64': {
    resrgan: { repo: 'xinntao/Real-ESRGAN', id: 63494469, name: 'realesrgan-ncnn-vulkan-20220424-windows.zip', sha: 'abc02804e17982a3be33675e4d471e91ea374e65b70167abc09e31acb412802d' },
    oxipng: { repo: 'oxipng/oxipng', id: 541679560, name: 'oxipng-10.2.1-x86_64-pc-windows-msvc.zip', sha: '7e940f83ee46874b73f53031f96a15834cb70b220af27391fb06fe7b4dd798e1' },
  },
  'linux-x64': {
    resrgan: { repo: 'xinntao/Real-ESRGAN', id: 63494485, name: 'realesrgan-ncnn-vulkan-20220424-ubuntu.zip', sha: 'e5aa6eb131234b87c0c51f82b89390f5e3e642b7b70f2b9bbe95b6a285a40c96' },
    oxipng: { repo: 'oxipng/oxipng', id: 541676949, name: 'oxipng-10.2.1-x86_64-unknown-linux-musl.tar.gz', sha: '1813750ef592c5350ca79c88f98b2c0876d05c826dc7156245256d4255c1ad17' },
  },
  'linux-arm64': {
    resrgan: null,
    oxipng: { repo: 'oxipng/oxipng', id: 541678486, name: 'oxipng-10.2.1-aarch64-unknown-linux-musl.tar.gz', sha: 'ff21aa2a005b324c8dfbdf13cd2f469fb6728b27dacded82635824ecd12e3b35' },
  },
}

const exe = name => name + (process.platform === 'win32' ? '.exe' : '')
const sha256 = file => crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')

function find(dir, names) {
  let entries
  try { entries = fs.readdirSync(dir, { withFileTypes: true }) } catch { return null }
  for (const e of entries) {
    const full = path.join(dir, e.name)
    if (e.isDirectory()) {
      const hit = find(full, names)
      if (hit) return hit
    } else if (names.includes(e.name.toLowerCase())) return full
  }
  return null
}

function extract(archive, dest) {
  fs.mkdirSync(dest, { recursive: true })
  const tries = /\.zip$/i.test(archive)
    ? [['tar', ['-xf', archive, '-C', dest]], ['unzip', ['-oq', archive, '-d', dest]]]
    : [['tar', ['-xzf', archive, '-C', dest]]]
  for (const [cmd, args] of tries) {
    if (spawnSync(cmd, args, { stdio: 'ignore' }).status === 0) return
  }
  throw new Error('Could not extract ' + path.basename(archive) + ' (need tar or unzip on PATH)')
}

async function fetchAsset(spec, dest) {
  const url = 'https://api.github.com/repos/' + spec.repo + '/releases/assets/' + spec.id
  const res = await fetch(url, {
    redirect: 'follow',
    headers: { Accept: 'application/octet-stream', 'User-Agent': 'figure-forge-sr-setup' },
  })
  if (!res.ok) throw new Error('Download failed: HTTP ' + res.status + ' for ' + spec.name)
  const buf = Buffer.from(await res.arrayBuffer())
  fs.writeFileSync(dest, buf)
}

async function install(kind, spec, tmp) {
  if (!spec) {
    console.log(kind + ': no bundled build for ' + process.platform + '-' + process.arch + ', set the matching *_BIN environment variable')
    return false
  }
  const binary = kind === 'resrgan' ? exe('realesrgan-ncnn-vulkan') : exe('oxipng')
  if (fs.existsSync(path.join(tools, binary))) {
    console.log(kind + ': already installed (.tools/' + binary + ')')
    return true
  }
  const archive = path.join(tmp, spec.name)
  const cached = path.join(cache, spec.name)
  if (fs.existsSync(cached)) {
    fs.copyFileSync(cached, archive)
    console.log(kind + ': using local archive ' + path.relative(root, cached))
  } else {
    console.log(kind + ': downloading ' + spec.name + ' ...')
    await fetchAsset(spec, archive)
  }
  const got = sha256(archive)
  if (got !== spec.sha) throw new Error(kind + ': SHA-256 mismatch for ' + spec.name + '\n  expected ' + spec.sha + '\n  got      ' + got)
  console.log(kind + ': sha256 ok')

  const dest = path.join(tmp, 'x-' + kind)
  extract(archive, dest)
  const found = find(dest, [binary.toLowerCase()])
  if (!found) throw new Error(kind + ': ' + binary + ' not found inside ' + spec.name)
  fs.mkdirSync(tools, { recursive: true })
  fs.copyFileSync(found, path.join(tools, binary))
  if (process.platform !== 'win32') fs.chmodSync(path.join(tools, binary), 0o755)
  if (kind === 'resrgan') {
    const models = path.join(path.dirname(found), 'models')
    if (!fs.existsSync(models)) throw new Error('resrgan: models/ not found next to ' + binary)
    fs.rmSync(path.join(tools, 'models'), { recursive: true, force: true })
    fs.cpSync(models, path.join(tools, 'models'), { recursive: true })
  }
  return true
}

async function main() {
  const major = Number(process.versions.node.split('.')[0])
  if (major < 22) throw new Error('Use Node.js 22.12+ or 24 LTS')

  const npm = process.platform === 'win32' ? 'npm.cmd' : 'npm'
  const r = spawnSync(npm, ['ci', '--no-audit', '--no-fund'], { cwd: root, stdio: 'inherit', shell: process.platform === 'win32' })
  if (r.status !== 0) throw new Error('npm ci failed')

  const key = process.platform + '-' + process.arch
  const target = TARGETS[key]
  if (!target) {
    console.log('No bundled toolchain for ' + key + '. Set REALESRGAN_BIN, REALESRGAN_MODELS and OXIPNG_BIN to your own builds.')
    return
  }
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'figure-forge-setup-'))
  try {
    const a = await install('resrgan', target.resrgan, tmp)
    const b = await install('oxipng', target.oxipng, tmp)
    console.log('tools ready: ' + [a && 'realesrgan-ncnn-vulkan', b && 'oxipng'].filter(Boolean).join(', '))
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true })
  }
}

main().catch(e => { console.error(e.message); process.exitCode = 1 })
