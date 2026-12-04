import { PresentationFile } from '@oai/artifact-tool';
const p=await PresentationFile.importPptx('/Users/lindaiyu/Desktop/steam/build/deck/PPT_11_Slides_and_Script.draft.pptx');
const r=await p.inspect({kind:'image',maxChars:20000});
console.log(r.ndjson);
