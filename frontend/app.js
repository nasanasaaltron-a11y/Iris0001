'use strict';

const $ = id => document.getElementById(id);
const paths = {
  folder: 'M3 6a2 2 0 0 1 2-2h5l2 3h7a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z',
  down: 'm6 9 6 6 6-6', code: 'm7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16',
  spark:'M10 3Q10 12 2 13Q10 14 10 22Q11 14 19 13Q11 12 10 3ZM19 2v6M16 5h6',
  check:'M20 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h10M8 11l4 4 10-11',
  history:'M3 11a9 9 0 1 1 2 7M3 5v6h6m3-4v6l3 2',
  settings:'M4 7h6m4 0h6M4 17h9m4 0h3M10 4h4v6h-4ZM13 14h4v6h-4Z',
  grid:'M3 3h7v7H3ZM14 3h7v7h-7ZM3 14h7v7H3ZM14 14h7v7h-7Z',
  lock:'M5 10h14v11H5ZM8 10V7a4 4 0 0 1 8 0v3M12 14v3',
  plus:'M12 5v14M5 12h14', file:'M5 3h9l5 5v13H5ZM14 3v6h5M8 13h7m-7 4h5',
  upload:'M12 16V3m-5 5 5-5 5 5M4 15v5h16v-5', play:'M6 4l13 8-13 8Z',
  scan:'M8 3H3v5M16 3h5v5M3 16v5h5M21 16v5h-5M8 12l3 3 5-6',
  message:'M4 4h16v13H9l-5 4ZM8 9h8m-8 4h5',
  send:'M4 12h16M13 5l7 7-7 7',close:'M6 6l12 12M6 18 18 6'
};
function icon(name) {
  const el = document.createElementNS('http://www.w3.org/2000/svg','svg');
  for (const [k,v] of Object.entries({viewBox:'0 0 24 24',fill:'none',stroke:'currentColor',
    'stroke-width':'1.75','stroke-linecap':'round','stroke-linejoin':'round','aria-hidden':'true'})) el.setAttribute(k,v);
  const path = document.createElementNS(el.namespaceURI,'path');
  path.setAttribute('d',paths[name]);
  el.append(path);
  return el;
}
document.querySelectorAll('[data-icon]').forEach(el=>el.append(icon(el.dataset.icon)));
document.querySelectorAll('dialog .x').forEach(el=>el.onclick=()=>el.closest('dialog').close());

function tag(type, text='', css='') {
  const n = document.createElement(type);
  n.className=css;
  n.textContent=text;
  return n;
}
function button(label,action,css='') {
  const b=tag('button',label,css);
  b.type='button';
  b.onclick=action;
  return b;
}
function blank(id,symbol,title,text) {
  const box=tag('div','','empty'), holder=tag('span');
  holder.append(icon(symbol));
  box.append(holder,tag('h2',title),tag('p',text));
  $(id).replaceChildren(box);
}
let toastTimer;
function notify(text) {
  clearTimeout(toastTimer);
  const toast=$('toast');
  (document.querySelector('dialog[open]') || document.body).append(toast);
  toast.textContent=text;
  toast.hidden=false;
  toastTimer=setTimeout(()=>toast.hidden=true,4200);
}
window.addEventListener('unhandledrejection',event=>{
  notify(event.reason.message || 'Could not finish the action.');
  event.preventDefault();
});
function preference(key) {
  try {return localStorage.getItem('iris.'+key);}
  catch {return null;}
}
function remember(key,value) {
  try {localStorage.setItem('iris.'+key,String(value));}
  catch {notify('Browser storage unavailable. Selection will last until reload.');}
}
let project=Number(preference('project'));
if(!Number.isSafeInteger(project) || project<1) project=1;
let state, active=null, dirty=false, requestVersion=0, editorVersion=0, requesting=false;
let switchVersion=0, openVersion=0, projectVersion=0;

async function api(action,fields={}) {
  const r=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json','X-IRIS':'local'},
    body:JSON.stringify({project,action,...fields})});
  const result=await r.json();
  if (!r.ok) throw new Error(result.error || 'Request failed.');
  return result;
}
const dateOf=row=>new Date(row.created.replace(' ','T')+'Z').toLocaleString(undefined,{dateStyle:'medium',timeStyle:'short'});

function navigate(page) {
  for (const nav of document.querySelectorAll('[data-page]')) {
    const selected=nav.dataset.page===page;
    nav.classList.toggle('active',selected);
    if (selected) {
      $('crumb').textContent=nav.firstChild.nextSibling.textContent.trim();
      nav.setAttribute('aria-current','page');
    } else nav.removeAttribute('aria-current');
    $(nav.dataset.page).hidden=!selected;
  }
  if(page==='assistant') $('chat').scrollTop=$('chat').scrollHeight;
  window.scrollTo(0,0);
}
document.querySelectorAll('[data-page]').forEach(nav=>nav.onclick=()=>navigate(nav.dataset.page));

async function refresh() {
  const version=++requestVersion;
  const data=await api('state');
  if (version!==requestVersion) return;
  renderState(data);
}
function renderState(data) {
  state=data;
  $('projectName').textContent=state.projects.find(p=>p.id===project).name;
  $('projectList').replaceChildren(...state.projects.map(p=>button(p.name,()=>switchTo(p.id),p.id===project?'selected':'')));
  $('recent').replaceChildren();
  if (!state.reviews.length) $('recent').append(tag('p','No saved reviews yet.','hint'));
  state.reviews.slice(0,5).forEach(r=>{
    const b=button('',()=>openReview(r.id));
    b.append(icon('file'),tag('span',r.name));
    $('recent').append(b);
  });
  renderTasks();
  renderHistory();
  renderChat();
}
function canReplace() {
  return !dirty || window.confirm('Replace the unsaved code in the editor?');
}
window.addEventListener('beforeunload',e=>{
  if(dirty||$('question').value.trim()) {
    e.preventDefault();
    e.returnValue=true;
  }
});
$('switch').onclick=()=>{
  $('switchStatus').textContent='';
  $('projects').showModal();
};
$('projects').onclose=()=>{switchVersion++;};
async function switchTo(id) {
  const choice=++switchVersion;
  if (id===project) return $('projects').close();
  if (requesting) return notify('Wait for the current reply before switching projects.');
  if (!canReplace() || (['question','taskName'].some(k=>$(k).value.trim()) &&
      !confirm('Discard unsaved question or task drafts when the new project opens?'))) {
    $('switchStatus').textContent='';
    return;
  }
  // The modal keeps the old workspace intact and inert until the target is ready.
  $('switchStatus').textContent='Opening project…';
  let next;
  try {
    next=await api('state',{project:id});
    if(!next.projects.some(p=>p.id===id) || ![next.tasks,next.chat,next.reviews].every(Array.isArray)) {
      throw new Error('Incomplete project data.');
    }
  } catch(err) {
    if(choice===switchVersion) $('switchStatus').textContent=err.message+' Select the project to retry.';
    return;
  }
  if(choice!==switchVersion || !$('projects').open)return;
  requestVersion++;
  projectVersion++;
  project=id;
  remember('project',id);
  ['question','taskName','note'].forEach(key=>$(key).value='');
  resetEditor();
  renderState(next);
  navigate('review');
  $('projects').close();
}
$('createProject').onsubmit=async e=>{
  e.preventDefault();
  const choice=++switchVersion, form=e.currentTarget, name=$('projectInput').value;
  const submit=form.querySelector('button');
  submit.disabled=true;
  try {
    const {id}=await api('newProject',{name});
    if($('projectInput').value===name) $('projectInput').value='';
    if(!state.projects.some(p=>p.id===id)) {
      state.projects.push({id,name:name.trim()});
      $('projectList').append(button(name.trim(),()=>switchTo(id)));
    }
    if(choice===switchVersion && $('projects').open) await switchTo(id);
    else await refresh();
  } finally {submit.disabled=false;}
};

const sample=[
  'def available_spaces(total, occupied, history=[]):',
  '    """Return free spaces for a parking area."""',
  '    history.append(occupied)',
  '',
  '    try:',
  '        free = total - occupied',
  '        return free or None',
  '    except:',
  '        return None',
  '',
  '',
  '# A full parking area should return 0',
  'spaces = available_spaces(40, 40)'
].join('\n');
const editor=$('source');
function scrollEditor(){
  $('numbers').scrollTop=editor.scrollTop;
  $('colors').scrollTop=editor.scrollTop;
  $('colors').scrollLeft=editor.scrollLeft;
}
editor.onscroll=scrollEditor;
function highlight(){
  const src=editor.value;
  const count=src.split('\n').length;
  $('lines').textContent=count+(count===1?' line':' lines');
  $('numbers').textContent=Array.from({length:count},(_,i)=>i+1).join('\n');
  const pattern=/(#[^\n]*)|("[^"\n]*"|'[^'\n]*')|\b(def|return|None|or|and|True|False|if|else|elif|except|from|raise|try|finally|not|in|for|while|pass|as|is|class|import|with|assert|async|await|lambda|yield)\b|\b(\d+)\b|(\b\w+)(?=\()/g;
  const buf=document.createDocumentFragment();
  let pos=0;
  if (src.length<16000) {
    for (const m of src.matchAll(pattern)) {
      buf.append(src.slice(pos,m.index),tag('span',m[0],['comment','str','kw','num','fn'][m.slice(1).findIndex(Boolean)]));
      pos=m.index+m[0].length;
    }
  }
  buf.append(src.slice(pos)+'\n');
  $('colors').replaceChildren(buf);
  scrollEditor();
}
function showLine(line) {
  const lines=editor.value.split('\n');
  const start=lines.slice(0,line-1).reduce((n,s)=>n+s.length+1,0);
  editor.focus();
  editor.setSelectionRange(start,start+(lines[line-1]||'').length);
  editor.scrollTop=Math.max(0,(line-4)*parseInt(getComputedStyle(editor).lineHeight,10));
  editor.scrollLeft=0;
  scrollEditor();
}
function resetEditor(name='untitled.py',code='',example=false) {
  editorVersion++;
  active=null;
  dirty=Boolean(code)&&!example;
  $('filename').value=name;
  editor.value=code;
  editor.scrollTop=0;
  editor.scrollLeft=0;
  $('previewTag').hidden=!example;
  highlight();
  renderResults();
}
function changed(){
  editorVersion++;
  dirty=true;
  active=null;
  $('previewTag').hidden=true;
  renderResults();
}
editor.oninput=()=>{highlight();changed();};
$('filename').oninput=changed;
$('new').onclick=()=>{if(canReplace()){resetEditor();editor.focus();}};
$('import').onclick=()=>$('file').click();
$('file').onchange=async()=>{
  const file=$('file').files[0];
  $('file').value='';
  if(!file || !canReplace())return;
  if(!file.name.toLowerCase().endsWith('.py')||file.size>200000) return notify('Choose a Python file up to 50,000 characters.');
  const version=editorVersion;
  const contents=await file.text();
  if(contents.length>50000)return notify('Choose a smaller file or paste one function.');
  if(version===editorVersion)resetEditor(file.name,contents);
};
async function loadSample() {
  if(!canReplace())return;
  resetEditor('parking.py',sample,true);
  await analyze(false);
}
$('example').onclick=loadSample;
async function analyze(save) {
  const version=editorVersion, scope=projectVersion;
  $('run').disabled=true;
  try{
    const result=await api(save?'review':'preview',{source:editor.value,name:$('filename').value});
    if(version===editorVersion){
      active=result;
      dirty=false;
      $('previewTag').hidden=save;
      renderResults();
    }
    if(save && scope===projectVersion){
      await refresh();
      if(scope===projectVersion)notify('Review saved to history.');
    }
  }finally{$('run').disabled=false;}
}
$('run').onclick=()=>analyze(true);
async function openReview(id){
  if(!canReplace())return;
  const version=editorVersion, choice=++openVersion;
  const row=await api('open',{id});
  if(version!==editorVersion || choice!==openVersion)return;
  resetEditor(row.name,row.source);
  active=row;
  dirty=false;
  renderResults();
  navigate('review');
}

function renderResults() {
  $('resultActions').hidden=!active?.id;
  $('count').textContent=active?active.total:'–';
  $('reviewHint').textContent=active?.id?'Saved on this device  ·  '+dateOf(active):
    'Review & save stores this code on your device. Leave out passwords, keys and private data.';
  if(!active)return blank('findings','scan','Ready to review','Paste a Python snippet and select Review & save, or try the example.');
  $('feedback').lastChild.textContent=active.feedback?'Edit feedback':'Feedback';
  if(!active.total)return blank('findings','check','No findings in these checks','Static checks cover a few common Python problems. Run your tests before release.');
  $('findings').replaceChildren();
  if(active.total>active.findings.length)$('findings').append(tag('p','Showing the first '+active.findings.length+' results.','hint'));
  const saved=active.id;
  active.findings.forEach(f=>{
    const item=tag('div','','finding'), meta=tag('div','','meta');
    meta.append(tag('span',{warning:'Warning',error:'Error',note:'Check'}[f.level],'level '+f.level),
      tag('span',f.rule),button('Line '+f.line,()=>showLine(f.line),'line'));
    item.append(meta,tag('h3',f.title),tag('p',f.detail));
    if(saved) {
      const title=active.name+' · L'+f.line+' · '+f.title;
      const made=state.tasks.some(t=>t.review===saved&&t.title===title);
      const task=button(made?'View task':'+ Add task',async()=>{
        if(made)return navigate('tasks');
        const scope=projectVersion;
        await api('task',{review:saved,title});
        if(scope!==projectVersion)return;
        await refresh();
        if(scope!==projectVersion)return;
        renderResults();
        notify('Task added.');
      },'flat make');
      item.append(task);
    }
    $('findings').append(item);
  });
}
$('feedback').onclick=()=>{
  $('note').value=active.feedback;
  $('notes').showModal();
};
$('saveFeedback').onsubmit=async e=>{
  e.preventDefault();
  const row=active, scope=projectVersion;
  const saved=await api('feedback',{id:row.id,note:$('note').value});
  if(scope!==projectVersion)return;
  row.feedback=saved.feedback;
  if(active===row) $('notes').close();
  await refresh();
  if(scope!==projectVersion)return;
  renderResults();
  notify('Feedback saved on this device.');
};
function renderHistory() {
  $('archive').replaceChildren();
  if(!state.reviews.length)return blank('archive','history','No saved reviews','Run your first review to keep a local record.');
  state.reviews.forEach(r=>{
    const row=tag('div','','row'),text=tag('div','','details');
    text.append(tag('h3',r.name),tag('span',dateOf(r)+'  ·  '+r.total+' findings','date'));
    if(r.feedback)text.append(tag('p',r.feedback));
    row.append(icon('file'),text,button('Open',()=>openReview(r.id)));
    $('archive').append(row);
  });
}
function renderTasks() {
  const open=state.tasks.filter(t=>!t.done).length;
  $('todoCount').textContent=open;
  $('todoCount').hidden=!open;
  $('taskSummary').textContent=open+' open  ·  '+(state.tasks.length-open)+' completed';
  $('taskList').replaceChildren();
  if(!state.tasks.length)return blank('taskList','check','Your list is clear','Add a task here or from a saved finding.');
  state.tasks.forEach(t=>{
    const row=tag('div','','row'), box=tag('input');
    box.type='checkbox';
    box.checked=!!t.done;
    box.setAttribute('aria-label',t.title);
    box.onchange=async()=>{
      box.disabled=true;
      try{await api('status',{id:t.id,done:box.checked});}
      finally{await refresh();}
    };
    row.append(box,tag('div',t.title,'details'+(t.done?' done':'')));
    if(t.review)row.append(button('Review',()=>openReview(t.review),'flat'));
    $('taskList').append(row);
  });
}
$('addTask').onsubmit=async e=>{
  e.preventDefault();
  const title=$('taskName').value, scope=projectVersion, submit=e.currentTarget.querySelector('button');
  submit.disabled=true;
  try {
    await api('task',{title});
    if(scope!==projectVersion)return;
    if($('taskName').value===title)$('taskName').value='';
    await refresh();
  } finally {submit.disabled=false;}
};

let selectedModel='';
let specialists=[];
async function loadSpecialists(){
  const result=await api('specialists');
  specialists=result.specialists;
  $('specialist').replaceChildren(new Option('Use chat mode',''),
    ...specialists.map(p=>new Option(p.name,p.id)));
}
$('specialist').onchange=()=>{
  const profile=specialists.find(p=>p.id===$('specialist').value);
  if(profile && Array.from($('mode').options).some(option=>option.value===profile.mode))
    $('mode').value=profile.mode;
  $('mode').disabled=!!profile || requesting;
  $('specialistInfo').textContent=profile?profile.description+' '+profile.limitations:
    'Specialists provide advice. Select one to see its limits.';
};
$('suggestSpecialist').onclick=async()=>{
  const message=$('question').value;
  if(!message.trim())return notify('Enter a question first.');
  const scope=projectVersion;
  const result=await api('suggestSpecialist',{message});
  if(scope!==projectVersion || message!==$('question').value)return;
  const profile=specialists.find(p=>p.id===result.keywords.agent);
  const trained=result.trained.category || 'uncertain';
  $('specialistInfo').textContent='Local trained category: '+trained+
    '. Keyword suggestion: '+(profile?.name || 'no match')+
    '. Suggestions can be wrong. Choose a specialist yourself.';
};
function setModel(){
  selectedModel=$('model').value;
  remember('model',selectedModel);
  $('modelLabel').textContent=selectedModel||'Set up local AI';
  $('modelButton').classList.toggle('ready',!!selectedModel);
  $('chatHint').textContent=selectedModel?
    'Uses '+selectedModel+' and the last two exchanges in this project and mode. Responses are saved locally.':
    'No local model selected. Open Model settings to connect Ollama.';
  $('ask').disabled=!selectedModel||requesting;
}
$('model').onchange=setModel;
async function models(){
  $('modelInfo').textContent='Checking local models…';
  const data=await api('models');
  const mode=$('mode').value, model=preference('model');
  $('mode').replaceChildren(...data.modes.map(v=>new Option(v,v)));
  if(data.modes.includes(mode))$('mode').value=mode;
  if($('specialist').value)$('specialist').onchange();
  $('model').replaceChildren(...data.models.map(v=>new Option(v,v)));
  if(data.models.includes(model))$('model').value=model;
  $('model').disabled=!data.models.length;
  $('modelInfo').textContent=data.error||(data.models.length?'Available from Ollama on this device.':'No local models found.');
  setModel();
}
for(const id of ['configure','settings','modelButton'])$(id).onclick=()=>$('models').showModal();
$('refresh').onclick=models;
$('discuss').onclick=()=>{
  const q='Review this Python snippet from '+active.name+'. Explain risks and suggest tests.\n\n'+active.source;
  if(q.length>5000)return notify('Select a smaller function and paste it in Assistant.');
  if($('question').value.trim()&&!confirm('Replace the current draft question?'))return;
  $('question').value=q;
  $('specialist').value='';
  $('specialist').onchange();
  $('mode').value='Review';
  navigate('assistant');
  $('question').focus();
};
function renderChat(){
  $('chat').replaceChildren();
  if(!state.chat.length)return blank('chat','spark','What are you working on?',
    'Choose a mode to compare options, review code or draft a reply. Only the text you submit goes to the local model.');
  for(const exchange of state.chat){
    for(const [speaker,text] of [['You',exchange.question],['IRIS',exchange.answer]]){
      const row=tag('div','','row'), details=tag('div','','details'), title=tag('div','','msgTitle');
      title.append(tag('strong',speaker),tag('span',speaker==='You'?exchange.mode:exchange.model,'date'));
      title.append(button('Copy',async()=>{await navigator.clipboard.writeText(text);notify('Copied.');},'flat'));
      details.append(title,tag('p',text));
      row.append(details);
      $('chat').append(row);
    }
  }
  $('chat').scrollTop=$('chat').scrollHeight;
}
$('compose').onsubmit=async e=>{
  e.preventDefault();
  if(!selectedModel||requesting)return;
  requesting=true;
  $('question').readOnly=true;
  $('ask').disabled=true;
  $('mode').disabled=true;
  $('specialist').disabled=true;
  $('suggestSpecialist').disabled=true;
  $('ask').textContent='Working…';
  try{
    const fields={message:$('question').value,mode:$('mode').value,model:selectedModel};
    if($('specialist').value)fields.specialist=$('specialist').value;
    await api('ask',fields);
    $('question').value='';
    await refresh();
  }finally{
    requesting=false;
    $('ask').disabled=!selectedModel;
    $('specialist').disabled=false;
    $('suggestSpecialist').disabled=false;
    $('mode').disabled=!!$('specialist').value;
    $('ask').replaceChildren('Ask IRIS',icon('send'));
    $('question').readOnly=false;
  }
};
async function init(){
  $('ask').disabled=true;
  try {await refresh();}
  catch (err) {
    if(project===1||err.message!=='Project not found.')throw err;
    project=1;
    remember('project',1);
    await refresh();
  }
  await Promise.all([loadSample(),models(),loadSpecialists()]);
}
init();
