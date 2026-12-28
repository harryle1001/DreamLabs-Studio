/* Trang chọn game: dreamlabs.vn/dreamgames/ (build.js tự gọi). Thêm game: thêm một mục vào GAMES + ảnh chụp thật dreamgames/img/<slug>.webp */
const fs=require('fs'),path=require('path'),{R,SITE,esc,ld,page,ICON}=require('./site.js');
const GAMES=[
 {slug:'rubikschool',ten:'Rubik School 2D',kieu:'Game pixel 2D',w:890,h:550,alt:'Đảo trường Rubik nhìn từ trên cao trong Rubik School 2D',
  mo:'Ngôi trường trên đảo với sân bóng, khu vui chơi và những khối Rubik. Theo cốt truyện hoặc khám phá tự do.',ghi:'Chơi trên điện thoại và máy tính'},
 {slug:'rubikworld',ten:'Rubik World 3D WEB',kieu:'Thế giới mở 3D',w:1110,h:686,alt:'Nhân vật đứng trước cổng trường trong Rubik World 3D WEB',
  mo:'Đi bộ, đạp xe, cưỡi chổi bay quanh đảo Rubik. Có trường học, biển, lâu đài phép thuật và mini game học tập.',ghi:'Đang ở chế độ chơi một mình, tiến độ lưu trên máy của bạn. Nên dùng Wi-Fi cho lần tải đầu.'},
];
const URL_=SITE+'dreamgames/',title='Dream Games: chọn game để chơi | Dream Labs',desc='Chơi game của Dream Labs ngay trên trình duyệt: Rubik School 2D và Rubik World 3D WEB. Cả hai đang Open Beta, không cần cài đặt.';
const css=`<style>
.dg{padding-block:var(--s6) var(--s7)}
.dg-eb{margin:0 0 var(--s2);color:var(--accent);font-size:var(--t0h);font-weight:600}
.dg h1{margin:0 0 var(--s3);font-family:var(--f-display);font-size:clamp(var(--t3),6vw,var(--t4));line-height:var(--lh-tight);text-wrap:balance}
.dg-lead{margin:0 0 var(--s5);max-width:var(--measure);color:var(--muted);line-height:var(--lh)}
.dg-list{display:grid;gap:var(--s4);grid-template-columns:1fr;margin:0;padding:0;list-style:none}
.dg-card{position:relative;display:flex;flex-direction:column;height:100%;box-sizing:border-box;overflow:hidden;border:1px solid var(--line);border-radius:var(--r3);background:var(--paper);transition:border-color var(--d2) var(--ease)}
.dg-card:hover,.dg-card:focus-within{border-color:var(--accent)}
.dg-card img{display:block;width:100%;height:auto;aspect-ratio:var(--ar-k);object-fit:cover}
.dg-b{display:flex;flex-direction:column;flex:1;align-items:flex-start;padding:var(--s4)}
.dg-m{display:flex;flex-wrap:wrap;gap:var(--s2);align-items:center;margin:0 0 var(--s2);color:var(--muted);font-size:var(--t0h)}
.dg-m b{padding:var(--s0) var(--s2);border-radius:var(--r2);background:var(--accent);color:var(--on-accent);font-weight:600}
.dg h2{margin:0 0 var(--s2);font-family:var(--f-display);font-size:var(--t2);line-height:1.27}
.dg-b p{margin:0 0 var(--s3);line-height:var(--lh)}
.dg-b .dg-n{color:var(--muted);font-size:var(--t0h)}
.dg-b .btn{margin-top:auto}
.dg-b .btn::after{content:"";position:absolute;inset:0}
.dg-note{margin:var(--s5) 0 0;max-width:var(--measure);color:var(--muted);line-height:var(--lh)}
@media(min-width:768px){.dg-list{grid-template-columns:1fr 1fr}}
@media(prefers-reduced-motion:reduce){.dg-card{transition:none}}
</style>
`;
const main=`<div class="bl-wrap dg">
<p class="dg-eb">Dream Games</p>
<h1>Chọn game để chơi</h1>
<p class="dg-lead">Mở là chơi ngay trên trình duyệt, không cần cài đặt. Cả hai game đang ở giai đoạn Open Beta.</p>
<ul class="dg-list">
${GAMES.map(g=>`<li><article class="dg-card"><img src="img/${g.slug}.webp" width="${g.w}" height="${g.h}" alt="${esc(g.alt)}" decoding="async">
<div class="dg-b"><p class="dg-m"><b>Open Beta</b><span>${esc(g.kieu)}</span></p><h2>${esc(g.ten)}</h2><p>${esc(g.mo)}</p><p class="dg-n">${esc(g.ghi)}</p><a class="btn primary" href="${g.slug}/" aria-label="Chơi ${esc(g.ten)}">Chơi ngay ${ICON.arrow}</a></div></article></li>`).join('\n')}
</ul>
<p class="dg-note">Open Beta nghĩa là game chơi được nhưng vẫn đang hoàn thiện, bạn có thể gặp lỗi. Thấy lỗi, hãy nhắn cho Dream Labs qua Zalo ở góc màn hình.</p>
</div>`;
fs.writeFileSync(path.join(R,'dreamgames/index.html'),page({up:'../',cur:'dreamgames',title,desc,canonical:URL_,image:'dreamgames/img/rubikworld.webp',imageAlt:GAMES[1].alt,extraHead:css,main,
 jsonld:ld({'@context':'https://schema.org','@type':'ItemList',name:'Dream Games',itemListElement:GAMES.map((g,i)=>({'@type':'ListItem',position:i+1,item:{'@type':'VideoGame',name:g.ten,url:URL_+g.slug+'/',image:URL_+'img/'+g.slug+'.webp',gamePlatform:'Web browser',inLanguage:'vi',description:g.mo}}))})}));
