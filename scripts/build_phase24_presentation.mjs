import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const root = path.resolve(process.cwd());
const runtime = process.env.CETRA_RUNTIME || 'C:/Users/abize/.cache/codex-runtimes/codex-primary-runtime/dependencies';
const skill = process.env.CETRA_PRESENTATION_SKILL || 'C:/Users/abize/.codex/plugins/cache/openai-primary-runtime/presentations/26.909.12148/skills/presentations';
process.env.RUNTIME_NODE_MODULES=path.join(runtime,'node/node_modules');
process.env.RUNTIME_PYTHON=path.join(runtime,'python/python.exe');
const { Presentation, PresentationFile } = await import(pathToFileURL(path.join(runtime,'node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs')).href);
const { resolvePresentationFont, finalizePresentation } = await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const font=resolvePresentationFont();
const spec=JSON.parse(await fs.readFile(path.join(root,'presentation/slides.json'),'utf8'));
const claims=JSON.parse(await fs.readFile(path.join(root,'presentation/claim_ledger.json'),'utf8')).claims;
const p=Presentation.create({slideSize:{width:1280,height:720}});
function text(slide,value,left,top,width,height,size,color='#142735',bold=false){
 const shape=slide.shapes.add({geometry:'textbox',position:{left,top,width,height},fill:'none',line:{fill:'none',width:0}});
 shape.text=value; shape.text.style={typeface:font,fontSize:size,color,bold,autoFit:'none'};
}
for(const item of spec.slides){
 const slide=p.slides.add();slide.background.fill=item.number===1?'#142735':'#FFFFFF';
 const dark=item.number===1;
 text(slide,item.title,64,dark?185:45,1152,dark?100:85,dark?72:43,dark?'#FFFFFF':'#142735',true);
 if(dark){text(slide,item.body,68,310,980,160,37,'#BEE6E8');}
 else if(item.figure){
  if(item.number!==3)text(slide,item.body,64,130,1152,75,26);
  const bytes=await fs.readFile(path.join(root,'publication/figures',item.figure+'.png'));
  slide.images.add({blob:new Uint8Array(bytes),contentType:'image/png',alt:item.figure,fit:'contain',position:{left:48,top:item.number===3?135:215,width:1184,height:item.number===3?460:365}});
 }else{
  const rows=item.body.split('\n');
  rows.forEach((row,index)=>text(slide,row,68,190+index*86,1130,77,31));
 }
 const bound=claims.filter(c=>c.slide===item.number);
 const citation=bound.map(c=>c.id+' '+c.status).join(' | ');
 if(citation)text(slide,citation,64,626,1130,45,18,'#536477');
 text(slide,item.appendix?'Appendix':String(item.number),1160,675,65,28,18,dark?'#BEE6E8':'#536477');
 slide.speakerNotes.textFrame.setText(`Goal: ${item.goal}\nSay: ${item.say}\nDo not overclaim: ${item.do_not_overclaim}\nTransition: ${item.transition}\nApproximate seconds: ${item.seconds}\nSources: ${bound.map(c=>c.source).join('; ')}${item.figure?'\nFigure: publication/figures/'+item.figure+'.png':''}`);
}
const build=path.join(root,'tmp/phase24_slides');await fs.mkdir(build,{recursive:true});
const candidate=path.join(build,'candidate.pptx');
await(await PresentationFile.exportPptx(p)).save(candidate);
for(let i=0;i<p.slides.items.length;i++){
 const blob=await p.export({slide:p.slides.items[i],format:'png',scale:1});
 await fs.writeFile(path.join(build,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await blob.arrayBuffer()));
}
const finalPath=path.join(root,'presentation/final_presentation.revision.pptx');
let result;
try { result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath,pythonExecutable:path.join(runtime,'python/python.exe'),integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit'],explicitTotalSlideCount:18,requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,receiptPath:path.join(build,'validation.json')});
} catch(error) {
 if(error.code!=='EISDIR'||error.syscall!=='link') throw error;
 await fs.copyFile(candidate,finalPath,1);
 const a=await fs.readFile(candidate),b=await fs.readFile(finalPath);
 if(!a.equals(b))throw new Error('Validated copy byte mismatch');
 result={status:'VALIDATED_COPY_AFTER_WINDOWS_LINK_FAILURE',error:String(error),bytes:b.length};
 await fs.writeFile(path.join(build,'copy_receipt.json'),JSON.stringify(result,null,2));
}
await fs.copyFile(finalPath,path.join(root,'presentation/final_presentation.pptx'));
console.log(JSON.stringify({font,finalPath,result}));
