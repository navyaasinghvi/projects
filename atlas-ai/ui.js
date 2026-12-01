const h = React.createElement;
function App() {
  const [doc, setDoc] = React.useState('');
  const [question, ask] = React.useState('Which region leads booked revenue, and what does the pilot brief say?');
  const [result, show] = React.useState(null);
  const [status, update] = React.useState('');
  React.useEffect(() => { fetch('/sample').then(r=>r.json()).then(x=>setDoc(x.document)).catch(()=>update('Sample unavailable. Paste your own brief.')); }, []);
  async function run(e) {
    e.preventDefault(); update('Generating report…'); show(null);
    try {
      const r = await fetch('/report',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({document:doc,question})});
      if (!r.ok) throw Error('Report failed. Check your inputs and server settings.');
      show(await r.json()); update('');
    } catch(e) {update(e.message);}
  }
  return h('main',null,h('header',null,h('h1',null,'Atlas AI'),h('p',null,'Research workspace')),
    h('form',{onSubmit:run},h('label',null,'Source document',h('textarea',{required:true,maxLength:50000,value:doc,onChange:e=>setDoc(e.target.value)})),
    h('label',null,'Research question',h('input',{required:true,maxLength:1000,value:question,onChange:e=>ask(e.target.value)})),
    h('button',{disabled:status==='Generating report…'},'Generate report')),
    h('p',{role:'status'},status),result && h('section',null,h('h2',null,'Evidence report'),h('p',null,result.mode+' workflow · Sales by '+result.group),result.findings.map(x=>h('article',{key:x.source},h('strong',null,x.source),h('p',null,x.text))),
    h('button',{onClick:()=>{const link=document.createElement('a');link.href=URL.createObjectURL(new Blob([result.findings.map(x=>'['+x.source+'] '+x.text).join('\n\n')],{type:'text/plain'}));link.download='atlas-report.txt';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000);}},'Download report')));
}
ReactDOM.createRoot(document.getElementById('root')).render(h(App));
