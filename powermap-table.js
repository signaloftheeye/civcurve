(()=>{const E=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));const $=id=>document.getElementById(id);
const host=u=>{try{return new URL(u).hostname.replace(/^www\./,'')}catch(e){return 'source'}};const safe=u=>/^https?:\/\//.test(u||'');
const link=u=>safe(u)?`<a href="${E(u)}" target="_blank" rel="noopener">${E(host(u))}</a>`:'';
let D,tab='ties',view=[],shown=100,sortKey,sortDir=1,C={};
const SORTS={ties:[['date_sort','Date'],['n','Tie number'],['a','Person A'],['b','Person B'],['grade','Grade'],['tie','Kind of tie'],['category','Category']],
 people:[['sourced_ties','Ties'],['name','Name'],['office','Office / role'],['cluster','Cluster'],['hops_to_trump','Hops to Trump']]};
const DEF={ties:['date_sort',-1],people:['sourced_ties',-1]};
const idx=cols=>Object.fromEntries(cols.map((c,i)=>[c,i]));
fetch('data/powermap-table.json?t='+Date.now(),{cache:'no-store'}).then(r=>r.json()).then(d=>{D=d;C.ties=idx(d.ties.cols);C.people=idx(d.people.cols);
$('ver').textContent=String(d.version).replace(/^v?/,'v')+' · as of '+d.as_of;
const uniq=(rows,i)=>[...new Set(rows.map(r=>r[i]).filter(Boolean))].sort();
const T=d.ties.rows,ci=C.ties;
$('fc').innerHTML+=uniq(T,ci.category).map(x=>`<option>${E(x)}</option>`).join('');$('fs').innerHTML+=uniq(T,ci.status).map(x=>`<option>${E(x)}</option>`).join('');
$('fk').innerHTML+=[...new Set(T.flatMap(r=>[r[ci.cluster_a],r[ci.cluster_b]]).filter(Boolean))].sort().map(x=>`<option>${E(x)}</option>`).join('');
$('foot').textContent=`${T.length} ties and ${d.people.rows.length} people, offices and firms. Generated from the open register by the nightly power-map build (${d.generated}). Tie grades: V = verified against a primary or reputable source, I = partly supported; SAID = a statement was made, DONE = the act is on record.`;
const p=new URLSearchParams(location.search);setTab(p.get('tab')=='people'?'people':'ties');if(p.get('q')){$('q').value=p.get('q');apply()}
}).catch(e=>{$('foot').textContent='Table data failed to load: '+e});
function setTab(t){tab=t;shown=100;$('tt').classList.toggle('on',t=='ties');$('tp').classList.toggle('on',t=='people');
 for(const id of['fg','fd','fc','fs','fk'])$(id).style.display=t=='ties'?'':'none';
 $('so').innerHTML=SORTS[t].map(([k,l])=>`<option value="${k}">Sort: ${l}</option>`).join('');sortKey=DEF[t][0];sortDir=DEF[t][1];$('so').value=sortKey;
 $('th').innerHTML=t=='ties'?'<tr><th class="s" data-k="n">#</th><th class="s" data-k="a">Person / office</th><th class="s" data-k="tie">Tie</th><th class="s" data-k="b">Person / office</th><th class="s" data-k="grade">Grade</th><th class="s" data-k="date_sort">Date</th><th>Source</th></tr>'
 :'<tr><th class="s" data-k="name">Name</th><th class="s" data-k="office">Office / role</th><th class="s" data-k="cluster">Cluster</th><th class="s" data-k="kind">Kind</th><th class="s" data-k="sourced_ties">Ties</th><th class="s" data-k="hops_to_trump">Hops to Trump</th></tr>';
 apply()}
function match(r,t){const c=C[t],q=$('q').value.trim().toLowerCase();
 if(q&&!r.some(x=>String(x).toLowerCase().includes(q)))return false;
 if(t=='ties'){const g=$('fg').value,sd=$('fd').value,cat=$('fc').value,st=$('fs').value,k=$('fk').value;
  if(g&&r[c.grade]!=g)return false;if(sd&&r[c.said_done]!=sd)return false;if(cat&&r[c.category]!=cat)return false;if(st&&r[c.status]!=st)return false;
  if(k&&r[c.cluster_a]!=k&&r[c.cluster_b]!=k)return false}
 return true}
function apply(){if(!D)return;const t=tab,rows=D[t].rows,c=C[t];view=rows.filter(r=>match(r,t));const k=c[sortKey];
 view.sort((a,b)=>{let x=a[k],y=b[k];const nx=typeof x=='number',ny=typeof y=='number';if(nx&&ny)return(x-y)*sortDir;if(x===''||x==null)return 1;if(y===''||y==null)return-1;return String(x).localeCompare(String(y),undefined,{numeric:true})*sortDir});
 shown=Math.min(Math.max(shown,100),Math.max(view.length,100));render()}
function render(){const t=tab,c=C[t],rows=view.slice(0,shown);
 document.querySelectorAll('#th th.s').forEach(th=>{th.classList.remove('asc','desc');if(th.dataset.k==sortKey)th.classList.add(sortDir>0?'asc':'desc')});
 $('cnt').textContent=`${view.length} of ${D[t].rows.length} rows`;
 $('tb').innerHTML=rows.map(r=>t=='ties'?tieRow(r,c):peopleRow(r,c)).join('')||'<tr><td colspan="7" class="mut">No rows match.</td></tr>';
 $('more').style.display=view.length>shown?'':'none';$('more').textContent=`Show 100 more (${view.length-shown} left)`}
const shortDate=x=>{x=String(x||'');const m=x.split(/\s+\(|\s*;\s*/)[0].trim();return m||'—'};
const who=(n,o)=>`<b>${E(n)}</b>${o?`<span class="office">${E(o)}</span>`:''}`;
function tieRow(r,c){const g=r[c.grade],sd=r[c.said_done];const more=(r[c.more_sources]||'').split(' ; ').filter(Boolean);
 return `<tr class="row"><td class="dcol">${r[c.n]}</td><td>${who(r[c.a],r[c.a_office])}</td><td class="th" style="white-space:normal">${E(r[c.tie])}${r[c.sequence_only]?'<div class="mut small">sequence, no cause claimed</div>':''}${r[c.status]&&r[c.status]!='active'?`<div class="mut small">status: ${E(r[c.status])}</div>`:''}
 <div class="det"><div>${E(r[c.claim])}</div><div class="mut">Date as filed: ${E(r[c.date]||'—')}</div><div class="mut">${E(r[c.cluster_a])}${r[c.cluster_b]&&r[c.cluster_b]!=r[c.cluster_a]?' · '+E(r[c.cluster_b]):''} · ${E(r[c.category])} · register row <span class="mono">${E(r[c.register_row])}</span></div>${more.map(link).join(' · ')}</div></td>
 <td>${who(r[c.b],r[c.b_office])}</td><td>${g=='context'?'<span class="mut small">context</span>':`<span class="g g${E(g)}">${E(g)}</span>`}${sd?`<span class="g g${E(sd)}">${E(sd)}</span>`:''}</td><td class="dcol" title="${E(r[c.date])}">${E(shortDate(r[c.date]))}</td><td class="small">${link(r[c.source])||'<span class="mut">—</span>'}</td></tr>`}
function peopleRow(r,c){return `<tr class="row"><td><b>${E(r[c.name])}</b><div class="det"><div>${E(r[c.full_role_and_latest_notes])}</div></div></td><td>${E(r[c.office])}</td><td class="th" style="white-space:normal">${E(r[c.cluster])}</td><td class="th">${E(r[c.kind])}</td><td class="dcol">${r[c.sourced_ties]}</td><td class="dcol">${r[c.hops_to_trump]===''?'—':r[c.hops_to_trump]}</td></tr>`}
$('tt').onclick=()=>setTab('ties');$('tp').onclick=()=>setTab('people');
for(const id of['q','fg','fd','fc','fs','fk'])$(id).addEventListener(id=='q'?'input':'change',()=>{shown=100;apply()});
$('so').onchange=e=>{sortKey=e.target.value;sortDir=(sortKey=='date_sort'||sortKey=='sourced_ties')?-1:1;apply()};$('dir').onclick=()=>{sortDir=-sortDir;apply()};
$('more').onclick=()=>{shown+=100;render()};
document.addEventListener('click',e=>{const th=e.target.closest('th.s');if(th){const k=th.dataset.k;if(k==sortKey)sortDir=-sortDir;else{sortKey=k;sortDir=1}$('so').value=sortKey;apply();return}
 if(e.target.closest('a'))return;const tr=e.target.closest('tr.row');if(tr)tr.classList.toggle('open')});
$('csv').onclick=()=>{const t=tab,cols=D[t].cols,q=s=>'"'+String(s??'').replace(/"/g,'""')+'"';const out=[cols.map(q).join(',')].concat(view.map(r=>r.map(q).join(',')));
 const b=new Blob(['\ufeff'+out.join('\n')],{type:'text/csv'}),a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='powermap-'+t+'-view.csv';a.click()};
})();
