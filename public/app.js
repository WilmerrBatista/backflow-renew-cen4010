'use strict';
const $ = (s, root=document) => root.querySelector(s);
const main = $('#main');
const dialog = $('#action-dialog');
const statuses = ['Reviewed','Scheduled','Ready','Needs retest','Tested','Submitted','Accepted','Closed'];
const fields = {property_name:'Property name',address:'Service address',utility:'Utility',assembly_id:'Assembly ID',due_date:'Renewal due date'};
let jobs = [], drafts = [], activeDraft = null, activeJob = null, health = null, busy = false;
let toastTimer;
const escapeHTML = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const e = escapeHTML;
const badge = s => `<span class="badge ${e(s.toLowerCase().replaceAll(' ','-'))}">${e(s)}</span>`;
const today = () => { const d=new Date(); return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`; };
const dateLabel = value => {if(!value) return 'Not recorded'; const d = new Date(value+'T12:00:00'); return Number.isNaN(d.valueOf()) ? value : d.toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'});};
const daysUntil = date => Math.round((new Date(date+'T12:00:00') - new Date(today()+'T12:00:00')) / 86400000);
const sample = `SYNTHETIC RENEWAL NOTICE — DEMONSTRATION ONLY\nSeabrook Utility District\n\nProperty name: Cypress Grove Plaza\nService address: 1840 Cypress Grove Lane, Seabrook, FL 33401\nAssembly ID: SYN-CG-204\nAnnual test due date: 2026-12-18\n\nArrange the annual backflow assembly test and retain the report.\nThis is fictional coursework data. No real customer is represented.`;
async function api(path, body) {
  const response = await fetch(path, body === undefined ? {} : {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const data = await response.json();
  if(!response.ok) { const error = new Error(data.error || 'The request could not be completed.'); error.code=data.code; error.status=response.status; throw error; }
  return data;
}
function toast(message){$('#toast').textContent=message;$('#toast').style.display='block';clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('#toast').style.display='none',6000);}
function errorBox(message){return `<div class="notice error" role="alert">${e(message)}</div>`;}
function setNav(name){document.querySelectorAll('[data-nav]').forEach(a=>a.classList.toggle('active',a.dataset.nav===name));$('#breadcrumb').textContent='Workspace / '+({queue:'Renewals',intake:'Notice intake',checklists:'Office checklists',guide:'Demo guide'}[name]||'Renewal detail');}
async function refresh(){const [a,b]=await Promise.all([api('/api/jobs'),api('/api/notices')]);jobs=a.jobs;drafts=b.drafts;}
async function route(){
  const hash=location.hash.slice(1)||'queue';
  if(busy){if(hash!=='intake')location.hash='intake';return;}
  try{
    if(hash.startsWith('job/')){setNav('queue');await renderJob(hash.split('/')[1]);}
    else if(hash==='intake'){setNav('intake');await refresh();renderIntake();}
    else if(hash==='checklists'){setNav('checklists');await renderChecklists();}
    else if(hash==='guide'){setNav('guide');renderGuide();}
    else{setNav('queue');await refresh();renderQueue();}
  }catch(err){main.innerHTML=errorBox(err.message)+`<button class="button secondary" id="retry">Try again</button>`;$('#retry').onclick=route;}
}
function renderQueue(){
  const open=jobs.filter(j=>j.status!=='Closed'), due=open.filter(j=>daysUntil(j.due_date)<=30), retests=open.filter(j=>j.status==='Needs retest'), pending=drafts.filter(d=>d.status==='pending');
  main.innerHTML=`<div class="page-heading"><div><div class="eyebrow">RENEWAL OPERATIONS</div><h1>Renewal queue</h1><p class="subtext">Every renewal, with its next step and supporting evidence.</p></div><a href="#intake" class="button"><span aria-hidden="true">＋</span> Import notice</a></div>
  <div class="stats"><div class="stat"><span class="stat-label">Open renewals</span><strong>${open.length.toString().padStart(2,'0')}</strong><p>Across all active stages</p></div><div class="stat attention"><span class="stat-label">Due within 30 days</span><strong>${due.length.toString().padStart(2,'0')}</strong><p>Includes overdue renewals</p></div><div class="stat"><span class="stat-label">Awaiting review</span><strong>${pending.length.toString().padStart(2,'0')}</strong><p>Notice fields need approval</p></div><div class="stat"><span class="stat-label">Retests needed</span><strong>${retests.length.toString().padStart(2,'0')}</strong><p>Failed attempts stay on record</p></div></div>
  <section class="section" aria-labelledby="queue-title"><div class="section-head"><div><h2 id="queue-title">All renewals</h2><p>Review the source, advance the work, retain the outcome.</p></div><span class="environment">SYNTHETIC RECORDS</span></div><div class="toolbar"><label class="sr-only" for="search">Search renewals</label><input id="search" type="search" placeholder="Search property, assembly or utility…"><label class="sr-only" for="status-filter">Filter by status</label><select id="status-filter"><option value="">All statuses</option>${statuses.map(s=>`<option>${e(s)}</option>`).join('')}</select><span class="result-count" id="count"></span></div><div class="table-wrap"><table><thead><tr><th scope="col">PROPERTY / ASSEMBLY</th><th scope="col">UTILITY</th><th scope="col">DUE DATE</th><th scope="col">STATUS</th><th scope="col"><span class="sr-only">Open renewal</span></th></tr></thead><tbody id="queue-body"></tbody></table></div><div class="table-foot"><span>Records persist in the local SQLite database</span><span>Human approval required at every stage</span></div></section>`;
  $('#search').addEventListener('input',updateQueue);$('#status-filter').addEventListener('change',updateQueue);updateQueue();
}
function updateQueue(){
  const q=$('#search').value.trim().toLowerCase(),state=$('#status-filter').value;
  const shown=jobs.filter(j=>(!state||j.status===state)&&[j.property_name,j.address,j.utility,j.assembly_id].join(' ').toLowerCase().includes(q));
  $('#count').textContent=`${shown.length} ${shown.length===1?'renewal':'renewals'}`;
  $('#queue-body').innerHTML=shown.length?shown.map(j=>{const d=daysUntil(j.due_date),late=d<0&&j.status!=='Closed';return `<tr><td><span class="property">${e(j.property_name)}</span><span class="address">${e(j.assembly_id)} · ${e(j.address)}</span></td><td>${e(j.utility)}</td><td class="due ${late?'overdue':''}">${e(dateLabel(j.due_date))}${late?`<span class="date-note">${-d} days overdue</span>`:''}</td><td>${badge(j.status)}</td><td><a class="text-button" href="#job/${encodeURIComponent(j.id)}" aria-label="Open ${e(j.property_name)}">Open renewal</a></td></tr>`;}).join(''):`<tr><td colspan="5"><div class="empty">${jobs.length?'No renewals match these filters.':'No renewals yet. Import a notice to start.'}</div></td></tr>`;
}
function renderIntake(){
  const pending=drafts.filter(d=>d.status==='pending');
  main.innerHTML=`<div class="page-heading"><div><div class="eyebrow">DOCUMENT INTELLIGENCE</div><h1>Notice intake</h1><p class="subtext">Keep the source beside the suggested fields. You decide what becomes a job.</p></div><a href="#queue" class="button secondary">View queue</a></div><div id="intake-alert"></div><div class="intake-grid"><section class="section"><div class="panel-head"><h2>Renewal notice</h2><p>Paste plain text or import a UTF-8 .txt file. Scanned PDFs need transcription.</p></div><div class="panel-body"><div class="form-group"><label for="notice-file">Import text file</label><input id="notice-file" type="file" accept=".txt,text/plain"><small>Use synthetic or authorized sample data, up to 20,000 characters.</small></div><div class="form-group"><label for="source-text">Source text</label><textarea id="source-text" class="source-text" maxlength="20000" placeholder="Paste the renewal notice here…">${e(activeDraft?.source_text||'')}</textarea></div><div class="ai-state"><span class="local-dot"></span>${health?.ai?.available?'Local AI available':'Local AI not connected'} · ${e(health?.ai?.model||'Ollama')}</div><div class="actions"><button class="button" id="extract">Suggest fields with AI</button><button class="button secondary" id="manual">Enter fields manually</button><button class="text-button" id="sample">Load sample notice</button></div><p class="subtext small-note">AI suggestions remain unapproved. A model call may take several minutes on a CPU.</p>${pending.length?`<div class="form-group top-space"><label for="resume-draft">Resume a saved draft</label><select id="resume-draft"><option value="">Choose a pending notice</option>${pending.map(d=>`<option value="${e(d.id)}" ${d.id===activeDraft?.id?'selected':''}>${e(d.filename)} · ${e(d.provider)}</option>`).join('')}</select></div>`:''}</div></section><section class="section" id="review-panel"></section></div>`;
  const invalidateReview=()=>{activeDraft=null;if($('#resume-draft'))$('#resume-draft').value='';renderReview();};
  $('#source-text').oninput=()=>{invalidateReview();$('#notice-file').value='';};
  $('#sample').onclick=()=>{invalidateReview();$('#notice-file').value='';$('#source-text').value=sample;};
  $('#notice-file').onchange=async event=>{const file=event.target.files[0];if(!file)return;if(file.size>80000){toast('Choose a text file smaller than 80 KB.');event.target.value='';return;}if(!/\.txt$/i.test(file.name)){toast('Use a UTF-8 .txt file.');event.target.value='';return;}const text=await file.text();if(text.length>20000){toast('This notice exceeds 20,000 characters. No text was imported.');event.target.value='';return;}invalidateReview();$('#source-text').value=text;};
  $('#extract').onclick=()=>createDraft('extract');$('#manual').onclick=()=>createDraft('manual');
  if($('#resume-draft'))$('#resume-draft').onchange=event=>{activeDraft=drafts.find(d=>d.id===event.target.value)||null;renderIntake();};
  renderReview();
}
async function createDraft(mode){
  const text=$('#source-text').value.trim();if(!text){$('#intake-alert').innerHTML=errorBox('Add notice text before continuing.');return;}
  const filename=$('#notice-file').files[0]?.name||'pasted-notice.txt';
  busy=true;$('#extract').disabled=true;$('#manual').disabled=true;$('#sample').disabled=true;$('#notice-file').disabled=true;$('#source-text').readOnly=true;if($('#resume-draft'))$('#resume-draft').disabled=true;
  $('#intake-alert').innerHTML=`<div class="notice" role="status"><span class="busy"></span> ${mode==='extract'?'The local model is reading the notice. This page will show its suggestions when it finishes.':'Saving a manual review draft…'}</div>`;
  try{const data=await api('/api/notices/'+mode,{text,filename});activeDraft=data.draft;await refresh();busy=false;renderIntake();toast(mode==='extract'?'Suggestions ready for your review.':'Manual draft ready. Enter the fields from the source.');}
  catch(err){busy=false;$('#intake-alert').innerHTML=errorBox(err.message+' You can use “Enter fields manually” to continue.');$('#extract').disabled=false;$('#manual').disabled=false;$('#sample').disabled=false;$('#notice-file').disabled=false;$('#source-text').readOnly=false;if($('#resume-draft'))$('#resume-draft').disabled=false;}
}
function renderReview(){
  const panel=$('#review-panel');
  if(!activeDraft){panel.innerHTML=`<div class="panel-head"><h2>Review suggested fields</h2><p>Approval creates a renewal in the queue.</p></div><div class="placeholder"><div class="placeholder-icon" aria-hidden="true">▧</div><h3>Your review starts here</h3><p>Add a notice and request suggestions,<br>or enter the fields manually.</p></div>`;return;}
  const d=activeDraft;
  panel.innerHTML=`<div class="panel-head"><h2>${d.provider==='manual'?'Review notice fields':'Review AI suggestions'}</h2><p>${e(d.provider)}${d.model?' · '+e(d.model):''} · Draft ${e(String(d.id).slice(0,8))}</p></div><div class="panel-body">${d.warnings?.length?`<div class="notice warning">${d.warnings.map(e).join('<br>')}</div>`:''}<form id="approve-form">${Object.entries(fields).map(([key,label])=>`<div class="form-group"><label for="field-${key}">${label}</label><input id="field-${key}" name="${key}" value="${e(d.candidates?.[key]||'')}" type="${key==='due_date'?'date':'text'}" ${key==='due_date'?'':'maxlength="200"'} required>${d.field_evidence?.[key]?`<small class="source-evidence">Source: “${e(d.field_evidence[key])}”</small>`:`<small class="source-evidence">Check this field against the notice.</small>`}</div>`).join('')}<div class="form-group"><label for="reviewer">Reviewer name</label><input id="reviewer" name="reviewer" placeholder="Enter your name" maxlength="100" required></div><label class="checkline"><input type="checkbox" name="reviewed" required><span>I compared every field with the source and corrected any errors.</span></label><div id="review-error"></div><div class="actions"><button class="button" type="submit">Approve and create renewal</button><button class="button secondary" type="button" id="reject">Reject notice</button></div></form><details class="top-space"><summary class="subtext">Saved source for this draft</summary><pre class="source-block">${e(d.source_text)}</pre></details></div>`;
  $('#approve-form').onsubmit=async event=>{event.preventDefault();const body=Object.fromEntries(new FormData(event.target));body.reviewed=true;const submit=$('button[type=submit]',event.target);submit.disabled=true;try{const data=await api(`/api/notices/${encodeURIComponent(d.id)}/approve`,body);activeDraft=null;toast('Notice approved. Renewal created.');location.hash='job/'+encodeURIComponent(data.job.id);}catch(err){$('#review-error').innerHTML=errorBox(err.message);submit.disabled=false;}};
  $('#reject').onclick=()=>openReject(d);
}
function openReject(d){
  dialog.innerHTML=`<h2 id="dialog-title">Reject notice</h2><p class="subtext">The source and rejection reason remain in the database.</p><form id="reject-form"><div class="form-group"><label for="reject-name">Reviewer name</label><input id="reject-name" name="reviewer" required maxlength="100"></div><div class="form-group"><label for="reject-reason">Reason</label><textarea id="reject-reason" name="reason" required maxlength="1000"></textarea></div><div id="dialog-error"></div><div class="actions"><button class="button secondary" type="button" id="cancel-dialog">Cancel</button><button class="button danger" type="submit">Reject notice</button></div></form>`;
  $('#cancel-dialog').onclick=()=>dialog.close();$('#reject-form').onsubmit=async event=>{event.preventDefault();const button=$('button[type=submit]',event.target);button.disabled=true;try{await api(`/api/notices/${encodeURIComponent(d.id)}/reject`,Object.fromEntries(new FormData(event.target)));dialog.close();activeDraft=null;await refresh();renderIntake();toast('Notice rejected.');}catch(err){$('#dialog-error').innerHTML=errorBox(err.message);button.disabled=false;}};dialog.showModal();
}
const transitions={
  Reviewed:{action:'schedule',title:'Schedule test',description:'Record the appointment, tester and gauge. Readiness must pass before a test result can be recorded.',fields:[['scheduled_date','Appointment date','date'],['technician','Technician name','text'],['gauge_id','Gauge identifier (optional until readiness)','text']]},
  'Needs retest':{action:'schedule',title:'Schedule retest',description:'The failed attempt stays in the history. A new passing test is required before submission.',fields:[['scheduled_date','Retest appointment date','date'],['technician','Technician name','text'],['gauge_id','Gauge identifier (optional until readiness)','text']]},
  Scheduled:{action:'check_readiness',title:'Check readiness',description:'Compare tester credentials, gauge calibration and the current office checklist with the appointment.',fields:[]},
  Ready:{action:'record_test',title:'Record test result',description:'Keep each attempt and its report reference. This records evidence rather than certifying a real test.',fields:[['tested_date','Test date','date'],['result','Result','select'],['report_reference','Test report reference','text']]},
  Tested:{action:'submit',title:'Record utility submission',description:'Submission creates a receipt record. Utility acceptance is a separate step.',fields:[['utility_receipt','Utility submission receipt','text']]},
  Submitted:{action:'accept',title:'Record utility acceptance',description:'Enter the utility acceptance reference before closeout can proceed.',fields:[['acceptance_reference','Utility acceptance reference','text']]},
  Accepted:{action:'close',title:'Close renewal',description:'Close only after billing evidence and the next renewal date are recorded. No payment is processed.',fields:[['invoice_reference','Invoice reference','text'],['next_due_date','Next renewal due date','date'],['paid','Payment recorded','checkbox']]}
};
async function renderJob(id){
  const [data,notices]=await Promise.all([api('/api/jobs/'+encodeURIComponent(id)),api('/api/notices')]);activeJob=data.job;const j=activeJob,source=notices.drafts.find(d=>d.id===j.draft_id);
  const order=['Reviewed','Scheduled','Ready','Tested','Submitted','Accepted','Closed'], idx=order.indexOf(j.status==='Needs retest'?'Scheduled':j.status), next=transitions[j.status];
  main.innerHTML=`<a href="#queue" class="back-link">Back to renewal queue</a><div class="detail-heading"><div><div class="eyebrow">RENEWAL ${e(String(j.id).slice(0,8).toUpperCase())}</div><h1>${e(j.property_name)}</h1><p class="subtext">${e(j.address)}</p></div>${badge(j.status)}</div><div class="detail-grid"><div><section class="section detail-section"><h2>Renewal progress</h2><ol class="stepper">${order.map((s,i)=>`<li class="${i<idx?'done':i===idx?'current':''}" ${i===idx?'aria-current="step"':''}>${e(s)}</li>`).join('')}</ol><dl class="data-grid">${[['Assembly ID',j.assembly_id],['Utility',j.utility],['Current due date',dateLabel(j.due_date)],['Notice reviewed by',j.reviewer],['Scheduled date',dateLabel(j.scheduled_date)],['Technician',j.technician||'Unassigned']].map(([k,v])=>`<div class="data-item"><dt>${e(k)}</dt><dd>${e(v)}</dd></div>`).join('')}</dl>${j.status==='Needs retest'?'<div class="notice warning">The last test failed. Schedule and record a passing retest before submitting.</div>':''}${next?`<div class="notice">Next step: <strong>${e(next.title.toLowerCase())}</strong>. ${e(next.description)}</div><button class="button" id="advance">${e(next.title)}</button>`:'<div class="notice">Renewal closed. The outcome and its supporting history are retained.</div>'}</section><section class="section detail-section"><h2>Evidence and outcome</h2><ul class="evidence-list">${[['Submission receipt',j.utility_receipt],['Utility acceptance',j.acceptance_reference],['Invoice reference',j.invoice_reference],['Payment recorded',j.paid?'Yes':null],['Next renewal due',j.next_due_date?dateLabel(j.next_due_date):null]].map(([k,v])=>`<li><span>${e(k)}</span><strong>${e(v||'Not recorded')}</strong></li>`).join('')}</ul><div class="actions"><button class="button secondary" id="download-summary">Download closeout summary</button></div><p class="subtext summary-note">The summary is assembled from recorded evidence. Open work remains visible.</p></section><section class="section detail-section"><h2>Test attempts</h2>${j.test_attempts?.length?`<div class="table-wrap"><table><thead><tr><th>Date</th><th>Result</th><th>Report reference</th><th>Recorded by</th><th>Gauge / checklist</th></tr></thead><tbody>${j.test_attempts.map(t=>`<tr><td>${e(dateLabel(t.tested_date))}</td><td>${badge(t.result==='pass'?'Tested':'Needs retest')}</td><td>${e(t.report_reference)}</td><td>${e(t.actor)}</td><td>${e(t.gauge_id||'Not recorded')}<br>Checklist ${e(t.readiness?.checklist_version??'not recorded')}</td></tr>`).join('')}</tbody></table></div>`:'<p class="subtext">No test attempts recorded.</p>'}</section></div><aside><section class="section detail-section"><h2>Activity history</h2><p class="subtext tiny">Version ${e(j.version)} · Actions append to the audit trail.</p><ol class="audit">${(j.audit||[]).slice().reverse().map(a=>`<li><strong>${e(String(a.action).replaceAll('_',' '))}</strong><span class="audit-meta">${e(a.actor)}</span><time datetime="${e(a.created_at)}">${e(new Date(a.created_at).toLocaleString())}</time></li>`).join('')}</ol></section><section class="section detail-section"><h3>Prototype boundaries</h3><p class="subtext small">Named actors support the demonstration. This local prototype does not authenticate users or validate professional credentials.</p></section></aside></div>`;
  if(source){const section=document.createElement('section');section.className='section detail-section';section.innerHTML=`<h2>Approved notice source</h2><p class="subtext small">${e(source.filename)} · ${e(source.provider)}${source.model?' · '+e(source.model):''}</p><details class="top-space"><summary class="subtext">View retained source and original candidates</summary><pre class="source-block">${e(source.source_text)}</pre><dl class="data-grid">${Object.entries(fields).map(([key,label])=>`<div class="data-item"><dt>${e(label)} candidate</dt><dd>${e(source.candidates?.[key]||'No suggestion')}</dd></div>`).join('')}</dl></details>`;$('.detail-grid > div').append(section);}
  insertReadinessPanel(j,data.checklist);
  if(next)$('#advance').onclick=()=>openTransition(j,next);
  if(['Scheduled','Ready'].includes(j.status)){const button=document.createElement('button');button.className='button secondary appointment-edit';button.textContent='Change appointment or gauge';button.onclick=()=>openTransition(j,{...transitions.Reviewed,title:'Change appointment or gauge',description:'Changing the appointment, tester or gauge clears readiness until reviewed again.'});$('#advance').after(button);}
  $('#download-summary').onclick=async()=>{try{const data=await api(`/api/jobs/${encodeURIComponent(j.id)}/summary`);const blob=new Blob([data.summary_text],{type:'text/plain;charset=utf-8'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=`renewal-${j.assembly_id.replace(/[^a-z0-9-]/gi,'_')}-summary.txt`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);toast('Closeout summary downloaded.');}catch(err){toast(err.message);}};
}
function openTransition(j,t){
  if(t.action==='check_readiness'){openReadiness(j,activeChecklist);return;}
  dialog.innerHTML=`<h2 id="dialog-title">${e(t.title)}</h2><p class="subtext">${e(t.description)}</p><form id="transition-form">${t.fields.map(([key,label,type])=>type==='checkbox'?`<label class="checkline"><input name="${key}" type="checkbox" required><span>${e(label)} in the external billing record</span></label>`:`<div class="form-group"><label for="transition-${key}">${e(label)}</label>${type==='select'?`<select id="transition-${key}" name="${key}" required><option value="">Choose result</option><option value="pass">Pass</option><option value="fail">Fail</option></select>`:`<input id="transition-${key}" name="${key}" type="${type}" ${key==='gauge_id'?'':'required'} ${type==='text'?'maxlength="200"':''} ${t.action==='schedule'?`value="${e(j[key]||'')}"`:''} ${key==='next_due_date'?`min="${e(j.due_date)}"`:''}>`}</div>`).join('')}<div class="form-group"><label for="actor">Recorded by</label><input id="actor" name="actor" maxlength="100" placeholder="Enter your name" required></div><div id="dialog-error"></div><div class="actions"><button type="button" class="button secondary" id="cancel-dialog">Cancel</button><button type="submit" class="button">Save ${t.action==='close'?'closeout':'evidence'}</button></div></form>`;
  $('#cancel-dialog').onclick=()=>dialog.close();$('#transition-form').onsubmit=async event=>{event.preventDefault();const body=Object.fromEntries(new FormData(event.target));body.action=t.action;body.version=j.version;if(t.action==='close')body.paid=true;const button=$('button[type=submit]',event.target);button.disabled=true;try{await api(`/api/jobs/${encodeURIComponent(j.id)}/transition`,body);dialog.close();await renderJob(j.id);toast('Evidence saved. Renewal updated.');}catch(err){$('#dialog-error').innerHTML=errorBox(err.message+(err.status===409?' Close this dialog and reload the page to review the latest record.':''));button.disabled=false;}};dialog.showModal();
}
function renderGuide(){
  main.innerHTML=`<div class="page-heading"><div><div class="eyebrow">CEN4010 FINAL PROJECT</div><h1>Demo guide</h1><p class="subtext">One renewal, from a notice to an auditable closeout.</p></div></div><article class="section panel-body guide"><h2>What this prototype demonstrates</h2><p>Backflow Renew helps an office operator keep a renewal notice, test attempts, utility acceptance and billing evidence together. All sample names, addresses and references are fictional.</p><h2>Walkthrough</h2><ol><li>Open <a href="#intake">Notice intake</a> and choose <strong>Load sample notice</strong>. Request suggestions with the local AI model, or choose manual entry.</li><li>Compare the suggestions and source quotes with the notice. Enter a reviewer name, correct the fields and approve them. The queue now contains a <strong>Reviewed</strong> renewal.</li><li>Schedule a date, tester and gauge. Check readiness using recorded credential/calibration references, validity dates and every item in the current office checklist. A missing or expired item blocks Ready. Record a failure, reschedule, recheck readiness and record a passing retest. Both attempts remain visible.</li><li>Record a utility submission receipt. The renewal stays <strong>Submitted</strong> until you record separate acceptance evidence.</li><li>Record utility acceptance, invoice reference, payment evidence and a later next due date. Close the renewal and download its summary.</li></ol><h2>Review points</h2><p>The model only proposes notice fields. The server validates the shape and source evidence. You approve the record. Fixed application rules control later transitions and reject missing evidence, duplicate renewals and stale record versions.</p><h2>Local operation</h2><p>Run <code>python server.py --seed</code> from the repository, then open <code>http://127.0.0.1:8765</code>. Python 3.11 or later is required. AI extraction also needs Ollama and the configured model. Start with synthetic data and use manual entry if the model is unavailable.</p><h2>Known limits</h2><p>This is a single-operator local prototype. It accepts plain text, retains references rather than report files, and records actions without sending them to a utility or payment system. It has recorded credential/calibration and office-checklist checks, but no production authentication, external qualification verification, automated reminders, or utility integration. The next due date needs human verification.</p><h2>Course architecture</h2><p>The system adapts the Case and Workflow Intelligence architecture for its queue, guarded transitions and audit record. Its intake uses part of Document Intelligence: registered source text, source-linked AI candidates and a human review workbench. It does not implement autonomous next-step planning or a GenAI report generator.</p></article>`;
}
window.addEventListener('hashchange',route);
async function init(){try{health=await api('/api/health');}catch{}await route();}init();


let activeChecklist = null;

function insertReadinessPanel(job, checklist) {
  activeChecklist = checklist;
  const snapshot = job.readiness;
  const evidence = snapshot?.evidence || {};
  const panel = document.createElement('section');
  panel.className = 'section detail-section';
  panel.innerHTML = `<h2>Readiness evidence</h2>
    <p class="subtext">Checks use the source references and dates entered by the operator. They do not verify documents with an issuer.</p>
    <dl class="data-grid top-space">
      <div class="data-item"><dt>Selected gauge</dt><dd>${e(job.gauge_id || 'Not selected')}</dd></div>
      <div class="data-item"><dt>Current office checklist</dt><dd>${checklist ? 'Version '+e(checklist.version) : 'Not configured'}</dd></div>
      <div class="data-item"><dt>Credential reference</dt><dd>${e(evidence.credential?.reference || 'Not recorded')}</dd></div>
      <div class="data-item"><dt>Calibration reference</dt><dd>${e(evidence.calibration?.reference || 'Not recorded')}</dd></div>
    </dl>
    ${snapshot ? `<div class="notice ${snapshot.ready ? '' : 'warning'}"><strong>${snapshot.ready ? 'Recorded readiness criteria met' : 'Readiness blocked'}</strong>${snapshot.reasons.length ? `<ul>${snapshot.reasons.map(reason=>`<li>${e(reason)}</li>`).join('')}</ul>` : ''}</div>` : '<p class="subtext">Schedule an appointment before checking readiness.</p>'}
    ${job.status === 'Ready' ? '<button class="button secondary" id="update-readiness">Review readiness again</button>' : ''}
    <p class="subtext top-space"><a href="#checklists">View or version office checklists</a></p>
    ${job.readiness_checks?.length ? `<details class="top-space"><summary>Readiness history (${job.readiness_checks.length})</summary><ul>${job.readiness_checks.map(check=>`<li>${e(new Date(check.evaluated_at).toLocaleString())} - ${check.ready ? 'criteria met' : 'blocked'} - checklist ${e(check.checklist_version ?? 'missing')} - ${e(check.actor)}</li>`).join('')}</ul></details>` : ''}`;
  const column = $('.detail-grid > div');
  column.insertBefore(panel, column.children[1]);
  if ($('#update-readiness')) $('#update-readiness').onclick = () => openReadiness(job, checklist);
}

function openReadiness(job, checklist) {
  const previous = job.readiness?.evidence || {};
  const input = (name, label, value, type='text') => `<div class="form-group"><label for="ready-${name}">${e(label)}</label><input id="ready-${name}" name="${name}" type="${type}" value="${e(value || '')}" ${type==='text' ? 'maxlength="200"' : ''}></div>`;
  dialog.classList.add('wide-dialog');
  dialog.innerHTML = `<h2 id="dialog-title">Check readiness</h2>
    <p class="subtext">Appointment: ${e(dateLabel(job.scheduled_date))}. Compare the selected tester and gauge with their source documents. Missing or expired evidence produces named blockers.</p>
    <form id="readiness-form"><fieldset><legend>Tester credential</legend>
      ${input('credential_technician','Tester named on credential',previous.credential?.technician || job.technician)}
      ${input('credential_reference','Credential document/reference',previous.credential?.reference)}
      <div class="form-row">${input('credential_from','Valid from',previous.credential?.valid_from,'date')}${input('credential_to','Valid through',previous.credential?.valid_to,'date')}</div>
    </fieldset><fieldset><legend>Gauge calibration</legend>
      ${input('calibration_gauge','Gauge identifier on calibration',previous.calibration?.gauge_id || job.gauge_id)}
      ${input('calibration_reference','Calibration document/reference',previous.calibration?.reference)}
      <div class="form-row">${input('calibration_from','Valid from',previous.calibration?.valid_from,'date')}${input('calibration_to','Valid through',previous.calibration?.valid_to,'date')}</div>
    </fieldset><fieldset><legend>Office checklist ${checklist ? 'version '+e(checklist.version) : 'not configured'}</legend>
      ${checklist ? `<p class="subtext">Source: ${e(checklist.reference)}</p>${checklist.items.map(item=>`<label class="checkline"><input type="checkbox" data-checklist-item value="${e(item.id)}"><span>${e(item.label)}</span></label>`).join('')}` : '<p class="notice warning">An office checklist is required. <a href="#checklists" id="create-required-checklist">Create one for this utility</a>.</p>'}
    </fieldset><label class="checkline"><input type="checkbox" name="reviewed"><span>I compared the evidence and checklist with the current appointment.</span></label>
    <div class="form-group"><label for="readiness-actor">Recorded by</label><input id="readiness-actor" name="actor" maxlength="80" required></div>
    <div id="dialog-error"></div><div class="actions"><button class="button secondary" type="button" id="cancel-dialog">Cancel</button><button class="button" type="submit">Evaluate readiness</button></div></form>`;
  $('#cancel-dialog').onclick = () => dialog.close();
  if ($('#create-required-checklist')) $('#create-required-checklist').onclick = () => dialog.close();
  $('#readiness-form').onsubmit = async event => {
    event.preventDefault();
    const form = event.target, values = Object.fromEntries(new FormData(form));
    const body = {action:'check_readiness', version:job.version, actor:values.actor,
      credential:{technician:values.credential_technician,reference:values.credential_reference,valid_from:values.credential_from,valid_to:values.credential_to},
      calibration:{gauge_id:values.calibration_gauge,reference:values.calibration_reference,valid_from:values.calibration_from,valid_to:values.calibration_to},
      checklist_version:checklist?.version || 0,
      checked_items:Array.from(form.querySelectorAll('[data-checklist-item]:checked'), node=>node.value),
      reviewed:values.reviewed === 'on'};
    const button = $('button[type=submit]', form);
    button.disabled = true;
    try {
      const result = await api(`/api/jobs/${encodeURIComponent(job.id)}/transition`, body);
      dialog.close();
      await renderJob(job.id);
      toast(result.job.readiness.ready ? 'Recorded readiness criteria met.' : 'Readiness blocked. Review the reasons on this job.');
    } catch (err) {
      $('#dialog-error').innerHTML = errorBox(err.message + (err.status===409 ? ' Close this dialog and reload the job before trying again.' : ''));
      button.disabled = false;
    }
  };
  dialog.showModal();
}

async function renderChecklists() {
  const data = await api('/api/checklists');
  const latest = new Map();
  for (const item of data.checklists) if (!latest.has(item.utility_key)) latest.set(item.utility_key, item);
  main.innerHTML = `<div class="page-heading"><div><div class="eyebrow">OFFICE RULES</div><h1>Office checklists</h1><p class="subtext">Keep each published version and its source. A new version rechecks scheduled work.</p></div></div>
    <div class="intake-grid"><section class="section panel-body"><h2>Publish a checklist version</h2>
    <p class="subtext">These are operator-defined office checks, not a regulatory checklist supplied by the app. Publishing a new version removes Ready from affected scheduled jobs until the current version is reviewed.</p>
    <form id="checklist-form" class="top-space">
      <div class="form-group"><label for="checklist-select">Existing utility or new checklist</label><select id="checklist-select"><option value="">New utility checklist</option>${Array.from(latest,([key,item])=>`<option value="${e(key)}">${e(item.utility)} - version ${e(item.version)}</option>`).join('')}</select></div>
      <div class="form-group"><label for="checklist-utility">Utility name</label><input id="checklist-utility" name="utility" maxlength="200" required></div>
      <div class="form-group"><label for="checklist-items">Required checks, one per line</label><textarea id="checklist-items" name="items" maxlength="4000" required></textarea><small>Up to 20 items, each at most 200 characters.</small></div>
      <div class="form-group"><label for="checklist-reference">Office checklist source/reference</label><input id="checklist-reference" name="reference" maxlength="200" required></div>
      <div class="form-group"><label for="checklist-reason">Reason for this version</label><textarea id="checklist-reason" name="reason" maxlength="500" required></textarea></div>
      <div class="form-group"><label for="checklist-actor">Recorded by</label><input id="checklist-actor" name="actor" maxlength="80" required></div>
      <div id="checklist-error"></div><button class="button" type="submit">Publish version</button>
    </form></section><section class="section panel-body"><h2>Published checklists</h2>
      ${latest.size ? Array.from(latest.values(), item=>`<article class="checklist-version"><h3>${e(item.utility)} - version ${e(item.version)}</h3><p class="subtext">${e(item.reference)}</p><ul>${item.items.map(check=>`<li>${e(check.label)}</li>`).join('')}</ul><p class="subtext">${e(item.reason)}</p><details><summary>Version history</summary>${data.checklists.filter(old=>old.utility_key===item.utility_key).map(old=>`<div class="top-space"><strong>Version ${e(old.version)}</strong><p class="subtext">${e(old.reference)} - ${e(old.actor)} - ${e(new Date(old.created_at).toLocaleString())}</p><ul>${old.items.map(check=>`<li>${e(check.label)}</li>`).join('')}</ul></div>`).join('')}</details></article>`).join('') : '<p class="subtext">No office checklists have been recorded.</p>'}
    </section></div>`;
  $('#checklist-select').onchange = event => {
    const item = latest.get(event.target.value);
    $('#checklist-utility').value = item?.utility || '';
    $('#checklist-utility').readOnly = Boolean(item);
    $('#checklist-items').value = item?.items.map(check=>check.label).join('\n') || '';
    $('#checklist-reference').value = '';
    $('#checklist-reason').value = '';
  };
  $('#checklist-form').onsubmit = async event => {
    event.preventDefault();
    const button = $('button[type=submit]', event.target);
    const values = Object.fromEntries(new FormData(event.target));
    const previous = latest.get($('#checklist-select').value);
    const items = values.items.split(/\r?\n/).map(label=>label.trim()).filter(Boolean).map((label,index)=>({id:'item_'+(index+1), label}));
    button.disabled = true;
    try {
      const result = await api('/api/checklists', {...values, items, expected_version:previous?.version || 0});
      await renderChecklists();
      toast(`Version ${result.checklist.version} saved. ${result.rechecked_jobs.length} scheduled job(s) rechecked.`);
    } catch (err) {
      $('#checklist-error').innerHTML = errorBox(err.message);
      button.disabled = false;
    }
  };
}
dialog.addEventListener('close',()=>dialog.classList.remove('wide-dialog'));
