#!/usr/bin/env node
/* Chép bản chạy của game vào dreamgames/rubikschool/ (dreamlabs.vn/dreamgames).
   node tools/dreamgames.js [thư_mục_repo_game] [nhánh]   mặc định ../rubikschool2d, origin/main
   Lấy thẳng từ git (không đụng nhánh đang mở của repo game). Không sửa tay thư mục rubikschool/. */
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const R=path.join(__dirname,'..'),SRC=path.resolve(process.argv[2]||path.join(R,'../rubikschool2d')),REF=process.argv[3]||'origin/main';
const OUT=path.join(R,'dreamgames/rubikschool'),TMP=path.join(R,'dreamgames/.moi');
const OLD='https://harryle1001.github.io/rubik/',NEW='https://dreamlabs.vn/dreamgames/rubikschool/';
const git=(...a)=>execFileSync('git',['-C',SRC,...a],{maxBuffer:1<<30});
if(REF.startsWith('origin/'))git('fetch','-q','origin',REF.slice(7));
const sha=git('rev-parse','--short',REF).toString().trim();
const want=['index.html','sw.js','css','dist','assets','js/vendor','js/fb-bridge.js','js/fb-rtdb-room.js'];
fs.rmSync(TMP,{recursive:true,force:true});fs.mkdirSync(TMP,{recursive:true});
const tar=path.join(TMP,'g.tar');
git('-c','core.autocrlf=false','archive','--format=tar','-o',tar,REF,...want);
execFileSync('tar',['-xf','g.tar'],{cwd:TMP});fs.unlinkSync(tar);
const f=path.join(TMP,'index.html');let h=fs.readFileSync(f,'utf8');
const n=h.split(OLD).length-1;if(!n)throw Error('không thấy link cũ trong index.html, kiểm lại trước khi đăng');
h=h.split(OLD).join(NEW);fs.writeFileSync(f,h);
const css=path.join(TMP,'css/style.css');fs.writeFileSync(css,fs.readFileSync(css,'utf8').replace(/\/\*[\s\S]*?\*\//g,''));
const need=[...h.match(/window\.V61L_BUILD=(\{.*?\});?<\/script>/)[1].matchAll(/dist\/[\w.-]+/g)].map(m=>m[0]);
for(const p of need)if(!fs.existsSync(path.join(TMP,p)))throw Error('thiếu '+p);
fs.rmSync(OUT,{recursive:true,force:true});fs.renameSync(TMP,OUT);
console.log(`xong: ${sha} → dreamgames/rubikschool, đổi ${n} link, ${need.length} tệp gói đủ`);
