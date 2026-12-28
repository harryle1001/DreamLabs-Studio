#!/usr/bin/env node
/* Đóng gói Rubik World 3D WEB thành trang tĩnh trong dreamgames/rubikworld/ (dreamlabs.vn/dreamgames).
   node tools/dreamgames-3d.js [thư_mục_repo_game] [nhánh]   mặc định ../Rubik-World, origin/main
   Lấy thẳng từ git, gộp + nén js bằng esbuild, chơi một mình (không máy chủ). Không sửa tay thư mục rubikworld/. */
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process'),esbuild=require('esbuild');
const R=path.join(__dirname,'..'),SRC=path.resolve(process.argv[2]||path.join(R,'../Rubik-World')),REF=process.argv[3]||'origin/main';
const BASE='/dreamgames/rubikworld/',OUT=path.join(R,'dreamgames/rubikworld'),TMP=path.join(R,'dreamgames/.moi3d'),NM=path.join(SRC,'node_modules');
const git=(...a)=>execFileSync('git',['-C',SRC,...a],{maxBuffer:1<<30});
const walk=d=>fs.readdirSync(d,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(path.join(d,e.name)):[path.join(d,e.name)]);
(async()=>{
if(REF.startsWith('origin/'))git('fetch','-q','origin',REF.slice(7));
const sha=git('rev-parse','--short',REF).toString().trim();
fs.rmSync(TMP,{recursive:true,force:true});fs.mkdirSync(path.join(TMP,'src'),{recursive:true});
git('-c','core.autocrlf=false','archive','--format=tar','-o',path.join(TMP,'g.tar'),REF+':rubik-world-3d/client','ocean.html','js/ocean.js','js/ui-icons.js','js/island','js/vendor','assets','icons');
execFileSync('tar',['-xf','../g.tar'],{cwd:path.join(TMP,'src')});
const S=path.join(TMP,'src'),W=path.join(TMP,'web');fs.mkdirSync(W);
/* vá nguồn: mỗi chỗ phải khớp, không khớp thì dừng (game đã đổi, cần xem lại) */
const patch=(f,...rs)=>{const p=path.join(S,f);let t=fs.readFileSync(p,'utf8');for(const [a,b] of rs){if(!t.includes(a))throw Error('không khớp chỗ vá trong '+f+': '+a);t=t.split(a).join(b)}fs.writeFileSync(p,t)};
patch('js/island/net.js',["document.head.appendChild(s)","0"]);                                       /* không có máy chủ: không nạp socket.io */
patch('js/island/data/account.js',["async function call(path, body, method) {","async function call(path, body, method) { return { status: 0, error: 'Bản Open Beta lưu tiến độ trên máy này.' };"]);
patch('js/island/optional-assets.js',["'/api/optional-assets'",`'${BASE}optional-assets.json'`]);
patch('js/ocean.js',["navigator.serviceWorker.register('/sw.js')","Promise.reject()"]);
const js=walk(path.join(S,'js')).filter(f=>f.endsWith('.js'));let n=0;
for(const f of js){const t=fs.readFileSync(f,'utf8');
  const u=t.replace(/new URL\('[^']*\/quiz-bank\.json', import\.meta\.url\)/g,`'${BASE}quiz-bank.json'`).replace(/(['"`])\/(assets|icons|lib)\//g,(_,q,d)=>(n++,q+BASE+d+'/'));
  if(u!==t)fs.writeFileSync(f,u)}
/* gộp js: three lấy từ node_modules của game */
const three=path.join(NM,'three');
const out=await esbuild.build({entryPoints:[path.join(S,'js/ocean.js')],bundle:true,splitting:true,format:'esm',minify:true,target:'es2021',charset:'utf8',legalComments:'none',outdir:path.join(W,'js'),entryNames:'game-[hash]',chunkNames:'c-[hash]',metafile:true,logLevel:'error',
  plugins:[{name:'three',setup(b){b.onResolve({filter:/^three(\/addons\/.*)?$/},a=>({path:a.path==='three'?path.join(three,'build/three.module.js'):path.join(three,'examples/jsm',a.path.slice(13))}))}}]});
const entry=Object.keys(out.metafile.outputs).map(f=>f.split(/[\\/]/).pop()).find(f=>f.startsWith('game-'));
/* tài nguyên */
fs.renameSync(path.join(S,'assets'),path.join(W,'assets'));fs.renameSync(path.join(S,'icons'),path.join(W,'icons'));
fs.copyFileSync(path.join(S,'js/island/data/quiz-bank.json'),path.join(W,'quiz-bank.json'));
const cp=(a,b)=>fs.cpSync(a,path.join(W,'lib',b),{recursive:true});
cp(path.join(three,'examples/jsm/libs/draco/gltf'),'three/examples/jsm/libs/draco/gltf');cp(path.join(NM,'chess.js/chess.js'),'chess.js');
const opt={};for(const d of ['bikes','shops']){const p=path.join(W,'assets/models',d);opt[d]=fs.existsSync(p)?fs.readdirSync(p).filter(f=>/\.(glb|json)$/i.test(f)):[]}
fs.writeFileSync(path.join(W,'optional-assets.json'),JSON.stringify(opt));
/* nhân vật: chỉ giữ mẫu game dùng (cùng danh sách với scripts/build-artifact.sh của game) */
const KEEP=/^(victoria|vivi|shino|hair-m|fumiriya|shibu|dshibu|vita)\.vrm$/;
for(const f of walk(path.join(W,'assets/vrm')))if(!KEEP.test(path.basename(f)))fs.unlinkSync(f);
/* trang */
let h=fs.readFileSync(path.join(S,'ocean.html'),'utf8');
const rep=(a,b)=>{const k=h.replace(a,b);if(k===h)throw Error('không khớp trong ocean.html: '+a);h=k};
const URL_='https://dreamlabs.vn'+BASE,D='Rubik World 3D WEB: thế giới mở 3D chơi ngay trên trình duyệt, có trường học, biển, lâu đài phép thuật và mini game học tập. Bản Open Beta.';
rep(/<title>[^<]*<\/title>/,`<title>Rubik World 3D WEB | Open Beta</title>\n<meta name="description" content="${D}">\n<link rel="canonical" href="${URL_}">\n<meta property="og:title" content="Rubik World 3D WEB | Open Beta">\n<meta property="og:description" content="${D}">\n<meta property="og:url" content="${URL_}">\n<meta property="og:image" content="https://dreamlabs.vn/dreamgames/img/rubikworld.webp">`);
rep(/<script type="importmap">[\s\S]*?<\/script>\n?/,'');rep('src="/js/ocean.js"',`src="${BASE}js/${entry}"`);
h=h.replace(/(href|src)="\/(icons|assets|manifest)/g,`$1="${BASE}$2`).replace(/\/\*[\s\S]*?\*\//g,'').replace(/<!--[\s\S]*?-->/g,'');
fs.writeFileSync(path.join(W,'index.html'),h);
fs.writeFileSync(path.join(W,'manifest.webmanifest'),JSON.stringify({name:'Rubik World 3D WEB',short_name:'Rubik World 3D',start_url:BASE,scope:BASE,display:'fullscreen',background_color:'#0a0f22',theme_color:'#0a0f22',icons:[192,512].map(s=>({src:`${BASE}icons/icon-${s}.png`,sizes:`${s}x${s}`,type:'image/png'}))}));
/* GitHub Pages bỏ qua tệp bắt đầu bằng _ : không được có tệp nào game cần mà tên như vậy */
for(const f of walk(W))if(/^[_.#]/.test(path.basename(f)))fs.unlinkSync(f);
for(const p of [...h.matchAll(/(?:href|src)="(\/dreamgames\/rubikworld\/[^"]+)"/g)].map(m=>m[1]))if(!fs.existsSync(path.join(W,p.slice(BASE.length))))throw Error('thiếu '+p);
const left=walk(path.join(W,'js')).flatMap(f=>fs.readFileSync(f,'utf8').match(/["'`]\/(assets|icons|lib|js|socket\.io)\/[^"'`]*/g)||[]);
fs.rmSync(OUT,{recursive:true,force:true});fs.renameSync(W,OUT);fs.rmSync(TMP,{recursive:true,force:true});
const all=walk(OUT),mb=l=>(l.reduce((a,f)=>a+fs.statSync(f).size,0)/1048576).toFixed(1);
console.log(`xong: ${sha} → dreamgames/rubikworld, ${all.length} tệp ${mb(all)} MB, js ${mb(all.filter(f=>f.startsWith(path.join(OUT,'js'))))} MB, đổi ${n} đường dẫn, còn sót: ${left.join(' ')||'không'}`);
})().catch(e=>{console.error('LỖI:',e.message);process.exit(1)});
