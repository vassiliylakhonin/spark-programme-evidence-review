import fs from 'node:fs/promises';import path from 'node:path';import { SparkACEHarness } from './harness/packages/core/src/index.js';
const root=path.dirname(new URL(import.meta.url).pathname);const dataDir=path.join(root,'harness-data');const workspace=path.join(root,'work');const model='spark-x2.6-1.7b';const weights=path.join(root,'models','Spark-X2.6-1.7B-Q4_K_M.gguf');
const store=path.join(dataDir,'local-model','models');await fs.mkdir(path.join(store,model),{recursive:true});await fs.writeFile(path.join(dataDir,'local-model','model-directory.json'),JSON.stringify(store));const target=path.join(store,model,path.basename(weights));try{await fs.link(weights,target)}catch(e){if(e.code!=='EEXIST')throw e}
const e=await SparkACEHarness.open({dataDir,resourcesDir:path.join(root,'harness','resources')});
try{
 await e.updateSettings({workspace,toolMode:'confirm',disabledSkills:(await e.skills()).filter(x=>x.source==='builtin').map(x=>x.id),model:{source:'local',id:model},language:'en'});
 const skillId='evidence-review';if(!(await e.skills()).some(s=>s.id===skillId))await e.installSkill(path.join(root,'skill',skillId));
 const devices=await e.models.devices();console.log('DEVICES',JSON.stringify(devices));const dev=devices.find(d=>/^MTL/.test(d.id));await e.models.configure(model,{contextWindow:16384,outputTokenLimit:2048,device:dev?.id??'none',gpuLayers:dev?'auto':0,threads:'auto',idleSeconds:60,generationAcceleration:false});
 await e.python.prepare({onProgress:msg=>console.log('PYTHON',msg)});
 const c=await e.createConversation({workspace});console.log('CONVERSATION',c.id);const source=await fs.readFile(path.join(workspace,'claims.csv'),'utf8');const prompt='/skill:evidence-review\nClassify the four rows from this actual synthetic CSV. Use exactly the tool documented in the skill to save evidence-review.xlsx. MATCH equals sole source; MISMATCH differs from sole source; MISSING means both sources absent; CONFLICT means two different source values. Every case needs a human.\n'+source;
 const t=Date.now();const events=[];let finished;
 for await(const ev of e.send({conversationId:c.id,text:prompt})){
   events.push(ev);if(!ev.type.endsWith('delta'))console.log('EVENT',JSON.stringify(ev).slice(0,1800));
   if(ev.type==='interaction.requested'){
     let detail={};try{detail=JSON.parse(ev.interaction.details)}catch{};
     const targets=detail.targets||[];const own=targets.length>0&&targets.every(v=>[path.join(workspace,'claims.csv'),path.join(workspace,'evidence-review.xlsx')].includes(path.resolve(v)));
     const allow=ev.interaction.kind==='permission'&&detail.skill==='evidence-review'&&detail.operation==='build'&&own;
     console.log('PERMISSION',allow? 'allow reviewed skill exact files only':'deny');e.respond(ev.interaction.id,ev.interaction.kind==='permission'?(allow?'allow':'deny'):null);
   }
   if(ev.type==='run.finished')finished=ev;
   if(Date.now()-t>240000){e.stop(c.id);}
 }
 await fs.writeFile(path.join(root,'receipts','events.json'),JSON.stringify(events,null,2));await fs.writeFile(path.join(root,'receipts','snapshot.json'),JSON.stringify(await e.snapshot(c.id),null,2));console.log('FINISHED',JSON.stringify(finished),'elapsed_ms',Date.now()-t);if(finished?.error)process.exitCode=1;
}finally{await e.close()}
