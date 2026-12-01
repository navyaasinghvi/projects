const h = React.createElement;
function App(){
  const [items,show]=React.useState([]), [q,set]=React.useState('sage green shopping bag'), [status,update]=React.useState('');
  const ticket=React.useRef(0);
  async function load(path,options){
    const id=++ticket.current; update('Loading products…');
    try{const r=await fetch(path,options);if(!r.ok)throw Error('Search failed. Check the input and server model availability.');const data=await r.json();if(id===ticket.current){show(data);update('');}}
    catch(e){if(id===ticket.current)update(e.message);}
  }
  React.useEffect(()=>{load('/items');},[]);
  return h('main',null,h('header',null,h('h1',null,'VisionAI'),h('p',null,'Visual product discovery')),
    h('form',{onSubmit:e=>{e.preventDefault();load('/search?q='+encodeURIComponent(q));}},h('label',null,'Describe a product',h('input',{value:q,required:true,maxLength:300,onChange:e=>set(e.target.value)})),h('button',null,'Search catalog')),
    h('label',null,'Search by image',h('input',{type:'file',accept:'image/*',onChange:e=>{if(!e.target.files.length)return;const b=new FormData();b.append('file',e.target.files[0]);load('/image',{method:'POST',body:b});}})),
    h('p',{role:'status'},status),h('section',{className:'grid'},items.map(p=>h('article',{key:p.id},h('img',{src:p.image,alt:p.name}),h('h2',null,p.name),p.score!=null&&h('p',null,'Cosine similarity '+p.score.toFixed(3)),h('button',{onClick:()=>load('/related/'+p.id)},'Find similar')))));
}
ReactDOM.createRoot(document.getElementById('root')).render(h(App));
