// Replay saved standalone JS experiments in a local checkout. Node >=22 recommended.
import {spawnSync} from 'node:child_process';
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {join,dirname} from 'node:path';
const root=dirname(fileURLToPath(import.meta.url));
const cases=[["falsification","falsification_v25"],["symmetry_audit","symmetry_audit_v28"],["metric_inversion","metric_inversion_v34"],["sampling_adequacy","sampling_adequacy_v35"],["mask_family_audit","mask_family_v36"],["nonlinear_mask_fis","nonlinear_mask_fis_v39"],["frozen_output_adapter","frozen_output_adapter_v40"],["completeness_oracle_audit","completeness_oracle_v41"],["direction_selection","direction_selection_v46"],["unknown_design_detection","unknown_design_detection_v47"],["summary_identification","summary_identification_v48"],["joint_summary_identification","joint_summary_identification_v49"]];
function compare(a,b,path,ignoreTiming){
 if(ignoreTiming && path.endsWith('.meanEvaluationMs'))return;
 if(typeof a==='number' && typeof b==='number'){
  const equal=Number.isInteger(a)&&Number.isInteger(b)?a===b:Math.abs(a-b)<=1e-10*Math.max(1,Math.abs(a),Math.abs(b));
  if(!equal)throw Error(path+': '+a+' != '+b);
  return;
 }
 if(a===b)return;
 if(a===null||b===null||typeof a!=='object'||typeof b!=='object'||Array.isArray(a)!==Array.isArray(b))throw Error(path+': value/type mismatch');
 const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
 if(JSON.stringify(ak)!==JSON.stringify(bk))throw Error(path+': keys mismatch');
 for(const k of ak)compare(a[k],b[k],path+'.'+k,ignoreTiming);
}
let failed=0;
for(const [script,result] of cases){
 try{
  const p=spawnSync(process.execPath,[join(root,script+'.mjs')],{encoding:'utf8',timeout:180000,maxBuffer:16*1024*1024});
  if(p.error||p.status!==0)throw Error(String(p.error||p.stderr||p.status));
  compare(JSON.parse(p.stdout),JSON.parse(readFileSync(join(root,'results',result+'.json'),'utf8')),script,script==='falsification');
  console.log('PASS '+script);
 }catch(e){failed++;console.error('FAIL '+script+': '+e.message);}
}
console.log((cases.length-failed)+'/'+cases.length+' matched');
if(failed)process.exitCode=1;
