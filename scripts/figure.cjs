const fs=require('node:fs')
const path=require('node:path')
const os=require('node:os')
const {execFileSync}=require('node:child_process')
const sharp=require('sharp')
const layer=require('./labels.cjs')
const tools=path.resolve(__dirname,'../.tools')
const bin=name=>path.join(tools,name+(process.platform==='win32'?'.exe':''))
const bytes=file=>fs.statSync(file).size
const json=file=>JSON.parse(fs.readFileSync(file,'utf8'))
const usage='node scripts/figure.cjs <scene|diagram|compress|verify> INPUT.png OUTPUT.png [layout.json]'

// sr=false: compress / verify stay strict (8-bit sRGB or greyscale, no ICC, no rotation).
// sr=true: scene / diagram only need a static PNG; anything else (16-bit, greyscale,
//          ICC-tagged, rotated) is normalised to an 8-bit sRGB copy before inference.
async function inspect(file,sr) {
  const m=await sharp(file).metadata()
  if(m.format!=='png'||(m.pages||1)>1) throw Error('Use a static PNG (single frame, no animation)')
  const rotated=!!(m.orientation&&m.orientation!==1)
  if(sr) return {m,normalize:m.depth!=='uchar'||m.space!=='srgb'||!!m.hasProfile||rotated}
  if(m.depth!=='uchar'||!['srgb','b-w'].includes(m.space)||m.hasProfile||rotated)
    throw Error('Use a static 8-bit sRGB or greyscale PNG without embedded ICC or rotation')
  return {m,normalize:false}
}
async function verify(a,b) {
  const [{m},{m:n}]=await Promise.all([inspect(a,false),inspect(b,false)])
  if(m.width!==n.width||m.height!==n.height) throw Error('Size mismatch')
  const decode=file=>sharp(file).ensureAlpha().raw().toBuffer()
  if(!(await decode(a)).equals(await decode(b))) throw Error('RGBA mismatch')
  return {width:m.width,height:m.height,rgbaEqual:true}
}
function tileSize() {
  const t=Number(process.env.FIGURE_TILE||256)
  if(!Number.isInteger(t)||t<32||t>2048) throw Error('FIGURE_TILE must be an integer between 32 and 2048')
  return t
}
async function main([mode,input,output,layout,...extra]) {
  if(mode==='--help') return {usage}
  const model={scene:'realesrgan-x4plus',diagram:'realesrgan-x4plus-anime'}[mode]
  if(!['scene','diagram','compress','verify'].includes(mode)||!input||!output||
    extra.length||(!model&&layout)||!output.toLowerCase().endsWith('.png')) throw Error(usage)
  if(mode==='verify') return verify(input,output)
  if(fs.existsSync(output)) throw Error('Output exists: '+output)
  const {m,normalize}=await inspect(input,!!model)
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'figure-forge-'))
  try {
    let source=input, normalized=false, tile=null
    if(model){
      let srInput=input
      if(normalize){
        srInput=path.join(dir,'input.png')
        await sharp(input).rotate().toColourspace('srgb').png({compressionLevel:3}).toFile(srInput)
        normalized=true
      }
      const probe=await sharp(srInput).metadata()
      if(probe.hasAlpha && !(await sharp(srInput).stats()).isOpaque)
        throw Error('Transparent artwork: use compress or separate the alpha layer first')
      const overlay=layout && layer(json(layout),m.width,m.height)
      tile=tileSize()
      const sr=path.join(dir,'sr.png')
      const exe=process.env.REALESRGAN_BIN||bin('realesrgan-ncnn-vulkan')
      const models=process.env.REALESRGAN_MODELS||path.join(path.dirname(exe),'models')
      execFileSync(exe,['-m',models,'-n',model,'-s','4','-t',String(tile),'-i',path.resolve(srInput),'-o',sr],{stdio:['ignore','inherit','inherit']})
      const {m:n}=await inspect(sr,false)
      if(n.width!==4*m.width||n.height!==4*m.height) throw Error('Unexpected SR resolution')
      source=sr
      if(overlay){
        source=path.join(dir,'composite.png')
        await sharp(sr).composite([{input:overlay}]).png().toFile(source)
      }
    }
    const file=path.join(dir,'packed.png')
    const img=sharp(source)
    if((await img.stats()).isOpaque) img.removeAlpha()
    if(m.density) img.withDensity(m.density)
    await img.png({compressionLevel:9,adaptiveFiltering:true}).toFile(file)
    execFileSync(process.env.OXIPNG_BIN||bin('oxipng'),['-o','4',file],{stdio:['ignore','ignore','inherit']})
    const checked=await verify(source,file)
    const chosen=bytes(file)<bytes(source)?file:source
    fs.copyFileSync(chosen,output,fs.constants.COPYFILE_EXCL)
    return {mode,model,labels:!!layout,output,normalized,tile,beforeCompression:bytes(source),afterCompression:bytes(output),...checked}
  } finally { fs.rmSync(dir,{recursive:true,force:true}) }
}
main(process.argv.slice(2)).then(x=>console.log(JSON.stringify(x))).catch(e=>{
  console.error(e.message)
  process.exitCode=1
})
