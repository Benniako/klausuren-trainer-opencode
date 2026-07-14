const fs=require('fs');
const html=fs.readFileSync('klausuren-trainer.html','utf8');
const re = /<script>([\s\S]*?)<\/script>/g;
let m, idx=0;
while((m=re.exec(html))!==null){
  idx++;
  const content = m[1].trim();
  if(content.length < 1000) continue;
  const lines = content.split('\n');
  // Binary search for the error line
  let lo=0, hi=lines.length;
  while(lo<hi){
    const mid=Math.floor((lo+hi)/2);
    try{new Function(lines.slice(0,mid+1).join('\n')+'\n;void 0');lo=mid+1;}
    catch(e){if(e.message==='1'){lo=mid+1;}else{hi=mid;}}
  }
  console.log('First error at line '+(lo+1)+': '+lines[lo].substring(0,300));
  console.log('Next line: '+((lines[lo+1]||'').substring(0,300)));
  console.log('Prev line: '+((lines[lo-1]||'').substring(0,300)));
  break;
}
