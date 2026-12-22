const fs=require('node:fs'),os=require('node:os'),path=require('node:path')
const assert=require('node:assert/strict'),sharp=require('sharp')
const {spawnSync}=require('node:child_process')
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'figure forge '))
function run(mode,a,b,ok=true,extra=[]) {
  const r=spawnSync(process.execPath,[path.resolve(__dirname,'../scripts/figure.cjs'),mode,a,b,...extra],{encoding:'utf8'})
  if(ok) {assert.equal(r.status,0,r.stderr);assert.equal(JSON.parse(r.stdout).rgbaEqual,true);return JSON.parse(r.stdout)}
  else assert.equal(r.status,1)
  return null
}
async function test(){
  const paths=['输入.png','输出.png','changed.png'].map(n=>path.join(tmp,n))
  const [a,b,c]=paths
  const raw=Buffer.alloc(64*64*4,123)
  raw[3]=0
  const save=f=>sharp(raw,{raw:{width:64,height:64,channels:4}}).png().toFile(f)
  await save(a)
  run('compress',a,b)
  run('verify',a,b)
  run('compress',a,b,false)
  raw[8]++
  await save(c)
  run('verify',c,b,false)
  run('diagram',a,c+'.png',false)

  // 8-bit greyscale (scientific line art): compress and verify must work
  const gray=path.join(tmp,'gray.png')
  await sharp({create:{width:48,height:48,channels:3,background:{r:190,g:120,b:40}}}).greyscale().toColourspace('b-w').png().toFile(gray)
  run('compress',gray,path.join(tmp,'gray-out.png'))
  run('verify',gray,path.join(tmp,'gray-out.png'))

  // labels: missing glyphs fall back to another face instead of failing
  const layer=require('../scripts/labels.cjs')
  const svg=layer({width:400,height:200,labels:[
    {x:200,y:80,size:26,text:'α → β |×| 10−3',width:340,font:1,color:'#101726'},
    {x:200,y:130,size:24,text:'Select shape',width:340,font:3,color:'#852009'}
  ]},400,200).toString()
  assert.ok(svg.includes('<path')&&!svg.includes('<text'),'labels must be outlined paths')
  assert.throws(()=>layer({width:100,height:100,labels:[{x:50,y:50,size:20,text:'\u{1F600}',width:80}]},100,100),/Unsupported glyph/)

  console.log('PASS: alpha, Unicode paths, overwrite refusal, changed pixel, transparent SR refusal, greyscale, glyph fallback')

  // Optional: real inference on a 16-bit PNG (needs the toolchain and a Vulkan GPU)
  if(process.env.FIGURE_TEST_SR){
    const g16=path.join(tmp,'g16.png')
    await sharp({create:{width:64,height:64,channels:3,background:{r:200,g:120,b:40}}}).toColourspace('rgb16').png().toFile(g16)
    const layout=path.join(tmp,'layout.json')
    fs.writeFileSync(layout,JSON.stringify({width:64,height:64,labels:[{x:32,y:40,size:9,text:'α → β',width:56,font:1,color:'#ffffff'}]}))
    const out=run('diagram',g16,path.join(tmp,'sr.png'),true,[layout])
    assert.equal(out.normalized,true); assert.equal(out.width,256); assert.equal(out.labels,true)
    console.log('PASS: 16-bit input normalised, layout drawn, 4x output')
  }
}
test().finally(()=>fs.rmSync(tmp,{recursive:true,force:true}))
