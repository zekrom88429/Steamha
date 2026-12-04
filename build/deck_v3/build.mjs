import fs from "node:fs/promises";
import fsSync from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const ROOT="/Users/lindaiyu/Desktop/steam";
const BUILD=path.join(ROOT,"build","deck_v3");
const FINAL=path.join(ROOT,"deliverables_v3","PPT_Final_21_Slides_and_Script.pptx");
const SKILL_DIR="/Users/lindaiyu/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations";
const FONT="Avenir Next";
const W=1280,H=720;
const C={black:"#06111B",navy:"#0C1B2A",navy2:"#14344D",ink:"#152534",paper:"#FFFFFF",soft:"#F5F8FA",pale:"#EDF4FA",blue:"#2A6F97",blue2:"#4F8FB3",orange:"#E67E22",amber:"#F3B56C",green:"#2E7D5B",red:"#B03A2E",gray:"#667789",line:"#D7E1E8",white:"#FFFFFF",paleOrange:"#FFF3E6"};

function txt(slide,text,x,y,w,h,opt={}){
 const s=slide.shapes.add({geometry:"textbox",position:{left:x,top:y,width:w,height:h},fill:"none",line:{style:"solid",fill:"none",width:0}});
 s.text=text;
 s.text.style={typeface:FONT,fontSize:opt.size??"16pt",bold:opt.bold??false,italic:opt.italic??false,color:opt.color??C.ink,align:opt.align??"left",verticalAlignment:opt.valign??"top",...(opt.lineSpacing?{lineSpacing:opt.lineSpacing}:{})};
 return s;
}
function rect(slide,x,y,w,h,fill,radius=14,line=null,lineW=1){return slide.shapes.add({geometry:"roundRect",position:{left:x,top:y,width:w,height:h},fill,line:{style:"solid",fill:line??fill,width:lineW},borderRadius:radius});}
function circle(slide,x,y,d,fill){return slide.shapes.add({geometry:"ellipse",position:{left:x,top:y,width:d,height:d},fill,line:{style:"solid",fill,width:0}});}
function img(slide,file,x,y,w,h,fit="cover",radius=12){const bytes=fsSync.readFileSync(file),ext=path.extname(file).toLowerCase();return slide.images.add({blob:bytes,contentType:ext===".png"?"image/png":"image/jpeg",alt:path.basename(file),fit,position:{left:x,top:y,width:w,height:h},geometry:"roundRect",borderRadius:radius});}
function art(slide,file,x,y,w,h,label=null){img(slide,file,x,y,w,h,"cover",10);if(label){rect(slide,x,y+h-25,w,25,"#0B1825",4);txt(slide,label,x+8,y+h-20,w-16,17,{size:"7.5pt",bold:true,color:C.white});}}
function chip(slide,text,x,y,w,fill=C.pale,color=C.blue,size="10pt"){rect(slide,x,y,w,28,fill,14);txt(slide,text,x+8,y+5,w-16,20,{size,bold:true,color,align:"center"});}
function header(slide,num,section,titleText,sub){
 const isLong=titleText.length>58, isVeryLong=titleText.length>78;
 const ts=isVeryLong?"20.5pt":isLong?"23pt":"28pt";
 const th=isVeryLong?78:isLong?68:52;
 const sy=isVeryLong?118:isLong?111:100;
 txt(slide,`${String(num).padStart(2,"0")}  ·  ${section}`,48,18,800,20,{size:"9pt",bold:true,color:C.orange});
 txt(slide,titleText,48,42,1160,th,{size:ts,bold:true,color:C.white,lineSpacing:1.0});
 txt(slide,sub,50,sy,1130,29,{size:"10.7pt",color:"#B9CAD8",lineSpacing:1.05});
 txt(slide,`${num} / 21`,1182,680,48,18,{size:"8.5pt",color:"#A9C5D8",align:"right"});
 txt(slide,section.toUpperCase(),1000,680,166,18,{size:"8pt",color:"#A9C5D8",align:"right"});
}
function source(slide){txt(slide,"Source: Kaggle Top 1000 Steam Games (March 2026 snapshot).",48,696,900,16,{size:"7.8pt",color:"#A9C5D8"});}
function frame(slide,file,x,y,w,h){rect(slide,x-5,y-5,w+10,h+10,C.white,10,C.line,1);img(slide,file,x,y,w,h,"contain",6);}
function notes(slide,who,secs,body,visual){slide.speakerNotes.text=[`SPEAKER ${who} | TARGET ${secs} SECONDS`,"",body,"",`VISUAL / FOCUS: ${visual}`].join("\n");}
function panelHeading(slide,text,x,y,w,color=C.blue,size="13pt"){txt(slide,text,x,y,w,26,{size,bold:true,color});}

const pres=Presentation.create({slideSize:{width:W,height:H}});
const FIG=path.join(ROOT,"outputs","figures");
const ART=path.join(ROOT,"assets","game_art");
const DEC=path.join(ROOT,"assets","deck");

// 01 cover — white background
{
 const s=pres.slides.add(); s.background.fill=C.black;
 rect(s,0,0,10,H,C.orange,0);
 txt(s,"CDS3004  ·  DATA MINING  ·  GROUP PROJECT",62,54,620,22,{size:"10.5pt",bold:true,color:C.amber});
 txt(s,"What separates high-attention games in Steam's Top 1000?",62,128,650,190,{size:"35pt",bold:true,color:C.white,lineSpacing:1.02});
 txt(s,"A data-mining study of price, tags, and market positioning",64,336,590,48,{size:"17pt",color:"#D8E6F0",lineSpacing:1.1});
 txt(s,"Speaker A: slides 1–11   ·   Speaker B: slides 12–21",64,412,520,24,{size:"11pt",bold:true,color:"#A9C5D8"});
 // key numbers
 const nums=[["1,000","raw games"],["377","paid analysis games"],["126","HighAttention"]];
 nums.forEach(([a,b],i)=>{const xx=64+i*175;txt(s,a,xx,486,150,44,{size:"24pt",bold:true,color:C.orange});txt(s,b,xx,526,150,20,{size:"9pt",color:"#A9C5D8"});});
 // image grid on right
 const imgs=[[path.join(ART,"2358720_capsule.jpg"),690,74,255,146,"Black Myth: Wukong"],[path.join(ART,"1623730_capsule.jpg"),963,74,255,146,"Palworld"],[path.join(ART,"1145350_capsule.jpg"),690,238,255,146,"Hades II"],[path.join(ART,"2198150_capsule.jpg"),963,238,255,146,"Tiny Glade"],[path.join(ART,"1363080_capsule.jpg"),690,402,255,146,"Manor Lords"],[path.join(ART,"2379780_capsule.jpg"),963,402,255,146,"Balatro"]];
 imgs.forEach(([f,x,y,w,h,l])=>art(s,f,x,y,w,h,l));
 txt(s,"Illustrative Steam store capsule art",692,568,520,18,{size:"7.8pt",italic:true,color:"#A9C5D8"});
 txt(s,"Source: Kaggle Top 1000 Steam Games (March 2026 snapshot).",64,686,900,18,{size:"8pt",color:"#A9C5D8"});
 notes(s,"A",15,`Good morning. Our project studies what separates high-attention games inside Steam's Top 1000. The data come from a March 2026 Kaggle snapshot, and our analysis compares price, genre, and tag positioning within that head market.`,`White cover with six illustrative Steam store capsules. `);
}

// 02 contents
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,2,"CONTENTS","What this presentation covers","A single research story: context → data → analysis → cautious decision");
 const tableRows=[
  ["Act","Slides","Purpose"],
  ["I. Context and data","3–10","Introduce Steam, explain the research question, introduce the Kaggle data, audit the sample, define the target, and show the exploratory patterns."],
  ["II. Analysis","11–18","Explain K-Means, Decision Tree and KNN, why the 80/20 split and 5-fold design are needed, compare the results, and present tree and Apriori findings."],
  ["III. Interpretation","19–21","Apply the models to three hypothetical games, consolidate the findings, and state the limitations honestly."]
 ];
 const table=s.tables.add({rows:4,columns:3,left:48,top:162,width:800,height:300,values:tableRows,columnTracks:[{mode:"fr",value:1.15},{mode:"fr",value:.55},{mode:"fr",value:2.6}]});
 table.styleOptions={headerRow:true,bandedRows:true};
 table.getCell(0,0).fill=C.blue;table.getCell(0,1).fill=C.blue;table.getCell(0,2).fill=C.blue;
 for(let c=0;c<3;c++){const cell=table.getCell(0,c);cell.text.style={typeface:FONT,fontSize:"10pt",bold:true,color:C.white};}
 for(let r=1;r<4;r++){
   for(let c=0;c<3;c++){
     const cell=table.getCell(r,c);
     cell.fill="#102A43";
     cell.text.style={typeface:FONT,fontSize:c===2?"9.6pt":"9.6pt",bold:c===0,color:c===0?"#9FC5E8":"#E6EEF5"};
   }
 }
 const steps=[["1","Understand the platform","What Steam is and why attention is visible."],["2","Make the data usable","Audit exclusions, target definition, leakage."],["3","Learn and validate","Clusters, classifiers, rules, errors."],["4","Decide cautiously","Cases, findings, and limits."]];
 steps.forEach(([n,h,b],i)=>{const yy=160+i*88;circle(s,884,yy,34,C.orange);txt(s,n,884,yy+7,34,20,{size:"11pt",bold:true,color:C.white,align:"center"});txt(s,h,930,yy,280,22,{size:"12.3pt",bold:true,color:C.white});txt(s,b,930,yy+27,290,44,{size:"9.2pt",color:"#A9C5D8",lineSpacing:1.1});});
 pageTagPlaceholder();
 function pageTagPlaceholder(){}
 source(s);
 notes(s,"A",20,`Here is the structure. The first act gives context and prepares the data. The second explains what each method does and what it found. The third turns those results into cautious decisions. This structure is deliberate: the audience should understand the question before seeing model metrics.`,`Editable content table on the left; four-step roadmap on the right.`);
}


// 03 What is Steam?
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,3,"STEAM BASICS","Steam is a PC game storefront, library, and community platform","If you do not play on PC, start here: Steam is where players discover, buy, install, play, review, and tag games.");
 // left explanation
 rect(s,48,156,650,206,C.pale,15);
 panelHeading(s,"What the platform does",72,176,300,C.blue,"12pt");
 const flow=[["1","Discover","Browse store pages, prices, genres and tags."],["2","Buy / install","Add a game to a library and download it."],["3","Play","Launch the game through Steam."],["4","React","Leave a review and apply community tags."]];
 flow.forEach(([n,h,b],i)=>{const xx=70+i*154;circle(s,xx,220,30,C.blue);txt(s,n,xx,227,30,18,{size:"10pt",bold:true,color:C.white,align:"center"});txt(s,h,xx-3,258,148,22,{size:"11.3pt",bold:true,color:C.navy});txt(s,b,xx-3,282,145,56,{size:"8.7pt",color:C.ink,lineSpacing:1.08});});
 txt(s,"Key idea: Steam is not a game genre. It is the distribution and discovery layer around PC games.",72,328,600,24,{size:"9.6pt",italic:true,color:C.gray});
 // right: why the signals matter
 rect(s,728,156,504,206,C.navy,15);
 panelHeading(s,"Why this matters for a new game",752,176,380,C.amber,"11pt");
 txt(s,"Before purchase, players see price, genre and tags.",752,214,450,26,{size:"14pt",bold:true,color:C.white});
 txt(s,"After play, review volume and review score become observable outcomes. These are exactly the signals we model.",752,252,440,60,{size:"11.2pt",color:"#DCE9F5",lineSpacing:1.16});
 // game cards
 const cards=[[path.join(ART,"1623730_capsule.jpg"),"Palworld"],[path.join(ART,"2358720_capsule.jpg"),"Black Myth: Wukong"],[path.join(ART,"1363080_capsule.jpg"),"Manor Lords"],[path.join(ART,"2198150_capsule.jpg"),"Tiny Glade"]];
 cards.forEach(([f,l],i)=>art(s,f,48+i*303,398,282,158,l));
 rect(s,48,582,1184,68,C.soft,12);
 txt(s,"Examples on this slide are only illustrative. The analysis uses structured game-level records, not screenshots.",74,602,1130,26,{size:"10.5pt",color:C.gray,align:"center"});
 source(s);
 notes(s,"A",35,`Steam is a PC game storefront and library. Players browse a store page, see price, genre, screenshots and community tags, then buy or install the game, play it, and later leave a review. For our project, the useful point is that positioning is visible before the outcome: price, genre and tags are inputs; reviews are the attention outcome.`,`Four-part platform flow and four illustrative store capsules.`);
}

// 04 Why study attention in Top 1000?
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,4,"WHY THIS QUESTION","Why focus on high attention inside the Top 1000?","A game can be visible and still not attract discussion; attention is a meaningful engagement outcome inside a selected head market.");
 // left explanation
 rect(s,48,158,570,430,C.navy,16);
 panelHeading(s,"The question we can actually answer",74,180,470,C.amber,"11pt");
 txt(s,"Which observable positioning features are more common among games with high review attention?",74,218,500,82,{size:"21pt",bold:true,color:C.white,lineSpacing:1.08});
 txt(s,"Price is a direct choice. Genre and tags shape who discovers the game. Review volume tells us whether players engaged enough to discuss it.",74,326,500,76,{size:"11.5pt",color:"#DCE9F5",lineSpacing:1.18});
 chip(s,"Head-market comparison — not a whole-market success forecast",74,438,470,C.blue,"#FFFFFF","9.8pt");
 // right nested set
 rect(s,650,158,582,260,C.soft,16);
 txt(s,"All Steam releases",682,178,280,24,{size:"11pt",bold:true,color:C.gray});
 rect(s,682,214,500,168,"#E4EBF0",94);
 txt(s,"Top 1000 titles in the snapshot",748,246,360,26,{size:"14pt",bold:true,color:C.gray,align:"center"});
 rect(s,800,282,264,76,C.navy,38);
 txt(s,"our data",826,298,212,26,{size:"17pt",bold:true,color:C.white,align:"center"});
 txt(s,"Not observed: long-tail launches that never reached the Top 1000.",682,402,500,34,{size:"10.2pt",color:C.ink,lineSpacing:1.1});
 // right-bottom implications
 const imps=[["What the head-market view gives us","Comparable games with real visibility and enough reviews."],["What it cannot give us","A market-wide failure group or a probability of becoming a hit."]];
 imps.forEach(([h,b],i)=>{const yy=446+i*74;rect(s,650,yy,582,64,C.white,10,C.line,1);txt(s,h,670,yy+12,250,20,{size:"10.2pt",bold:true,color:i?C.red:C.green});txt(s,b,928,yy+10,280,44,{size:"9.2pt",color:C.ink,lineSpacing:1.08});});
 source(s);
 notes(s,"A",35,`The outcome we study is attention, measured by review volume. This is not the same as quality or sales. Also, every game in the dataset is already in the Top 1000. That is why we compare high- and lower-attention games inside this head market, rather than pretending we can predict all Steam hits.`,`Nested-set diagram: all Steam releases → Top 1000 → our 377-game paid cohort.`);
}

// 05 Data source
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,5,"DATA SOURCE","One Kaggle snapshot: 1,000 games × 12 structured fields","A March 2026 snapshot of Steam's top sellers and most-played titles; public, documented, and traceable.");
 rect(s,48,150,530,430,C.navy,16);
 txt(s,"KAGGLE DATASET",74,174,300,20,{size:"10pt",bold:true,color:C.amber});
 txt(s,"Top 1000 Steam Games",74,210,450,38,{size:"23pt",bold:true,color:C.white});
 txt(s,"(2024–2026) · March 2026 snapshot",74,250,420,24,{size:"11.5pt",color:"#DCE9F5"});
 const metrics=[["1,000","game records"],["12","columns"],["2006–2026","raw release dates"]];
 metrics.forEach(([a,b],i)=>{const xx=74+i*158;txt(s,a,xx,300,150,44,{size:i===2?"17pt":"23pt",bold:true,color:C.amber});txt(s,b,xx,346,150,22,{size:"8.6pt",color:"#DCE9F5"});});
 txt(s,"Every row is one game. Fields include name, release date, primary genre, up to 10 community tags, price, discount, review score, review count, Deck status, owner estimate, and 24h peak.",74,390,460,80,{size:"10.8pt",color:"#E3EEF7",lineSpacing:1.16});
 txt(s,"Waddah Ali · CC BY-NC-SA 4.0",74,530,340,20,{size:"8.8pt",color:"#A9C5D8"});
 const groups=[["POSITIONING FEATURES","price · discount · genre · tags",C.blue],["OUTCOME SIGNAL","total review count",C.orange],["AUDIT FIELDS","review score · peak players · owner estimate · Deck status",C.green]];
 groups.forEach(([h,b,col],i)=>{const yy=154+i*109;rect(s,610,yy,620,93,C.white,12,C.line,1);rect(s,610,yy,8,93,col,4);txt(s,h,636,yy+18,280,22,{size:"9.8pt",bold:true,color:col});txt(s,b,636,yy+45,560,32,{size:"12pt",color:C.ink});});
 const games=[[path.join(ART,"1203620_capsule.jpg"),"Enshrouded"],[path.join(ART,"2185060_capsule.jpg"),"Two Point Museum"],[path.join(ART,"1601580_capsule.jpg"),"Frostpunk 2"],[path.join(ART,"2054970_capsule.jpg"),"Dragon's Dogma 2"]];
 games.forEach(([f,l],i)=>art(s,f,610+i*156,518,140,76,l));
 source(s);
 notes(s,"A",35,`The raw file is a March 2026 Kaggle snapshot with one thousand games and twelve columns. It includes both positioning information and post-release measures. The title says 2024 to 2026, but the raw release dates go back to 2006; we will explain the analysis window later. The owner estimate is derived from review count, which becomes important for leakage.`,`Dataset metadata card and three groups of fields; illustrative game capsules.`);
}

// 06 Research design
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,6,"RESEARCH DESIGN","Three questions, one decision workflow","Each method is included because it answers a different question — not because it is fashionable.");
 rect(s,48,150,1184,72,C.navy,14);
 txt(s,"Main research question",70,168,200,22,{size:"9.8pt",bold:true,color:C.amber});
 txt(s,"Which price, genre, and tag positioning features distinguish high-attention games inside the Top 1000?",286,162,910,48,{size:"16.4pt",bold:true,color:C.white,lineSpacing:1.08});
 const qs=[
  ["1","Structure","What content groups exist?","K-Means groups games by tags and genre, without using the target.",C.blue],
  ["2","Prediction","Can content separate attention?","Decision Tree and KNN test whether observable positioning features distinguish high attention.",C.orange],
  ["3","Co-occurrence","Which tags travel together?","Apriori measures which tags and genre labels appear together.",C.green]
 ];
 qs.forEach(([n,kicker,h,b,col],i)=>{const xx=48+i*397;rect(s,xx,252,368,182,C.soft,14,C.line,1);circle(s,xx+22,274,36,col);txt(s,n,xx+22,282,36,20,{size:"11pt",bold:true,color:C.white,align:"center"});txt(s,kicker,xx+70,272,250,20,{size:"9pt",bold:true,color:col});txt(s,h,xx+70,294,270,48,{size:"14pt",bold:true,color:C.navy,lineSpacing:1.05});txt(s,b,xx+24,348,320,66,{size:"9.8pt",color:C.gray,lineSpacing:1.1});});
 rect(s,48,462,1184,74,C.paleOrange,12);
 txt(s,"Why three views?",72,478,200,22,{size:"10pt",bold:true,color:C.orange});
 txt(s,"A single classifier would only answer prediction. Clustering describes structure, classification tests separation, and Apriori explains tag language. Together they support a better decision.",264,474,930,42,{size:"10.3pt",color:C.ink,lineSpacing:1.14});
 const games=[[path.join(ART,"1623730_capsule.jpg"),"Open world"],[path.join(ART,"2358720_capsule.jpg"),"Action"],[path.join(ART,"1363080_capsule.jpg"),"Simulation"],[path.join(ART,"1145350_capsule.jpg"),"Co-op"],[path.join(ART,"2198150_capsule.jpg"),"Cozy"]];
 games.forEach(([f,l],i)=>art(s,f,48+i*238,560,218,112,l));
 source(s);
 notes(s,"A",35,`Our workflow starts with structure, then prediction, then co-occurrence. K-Means answers what content groups exist. Decision Tree and KNN ask whether those features separate attention levels. Apriori asks which tags commonly travel together. At the end, we use the outputs to screen three new concepts.`,`Method-to-question diagram and illustrative content examples.`);
}

// 07 Cleaning
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,7,"DATA PREPARATION","Cleaning reduces 1,000 records to 377 paid games","Every excluded group has a documented reason; two groups are kept for audit rather than silently dropped.");
 frame(s,path.join(FIG,"fig_step3_01_cleaning_pipeline.png"),36,146,1208,500);
 source(s);
 notes(s,"A",35,`This is the cleaning ledger. We remove two unusable dates, keep only 2024 to 2026 releases, remove five future-dated records, separate free-to-play games, and finally remove twelve paid records with no usable review count. The final paid-game cohort is 377.`,`Cleaning-flow diagram. The two audit cards below the ledger explain the free-to-play and future-date exclusions.`);
}

// 08 Scope and constraints
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,8,"SCOPE AND LIMITS","What this sample can and cannot represent","The data describe a selected head market at one point in time, so the conclusions must stay inside those boundaries.");
 const cards=[["HEAD-MARKET SELECTION","Every game is already in the Top 1000. There is no long-tail failure group, so we cannot estimate market-wide success.",C.blue],["SINGLE SNAPSHOT","Price, discount, review score and review count are observed in March 2026, not necessarily at launch.",C.orange],["PROXY OUTCOMES","Reviews measure attention, not sales or creative quality. The owner estimate is exactly 30 × review count.",C.green]];
 cards.forEach(([h,b,col],i)=>{const xx=48+i*397;rect(s,xx,156,368,176,C.white,14,C.line,1);rect(s,xx,156,8,176,col,4);txt(s,h,xx+26,178,316,24,{size:"10.3pt",bold:true,color:col});txt(s,b,xx+26,214,316,96,{size:"11.8pt",color:C.ink,lineSpacing:1.14});});
 rect(s,48,360,1184,140,C.navy,16);
 panelHeading(s,"Alternative solutions considered",74,382,340,C.amber,"11pt");
 txt(s,"Whole-market hit prediction — rejected because there is no failure group.\nSales regression — rejected because the owner estimate repeats review count.",74,420,530,60,{size:"11.2pt",color:"#DCE9F5",lineSpacing:1.2});
 rect(s,660,390,540,82,"#173F5F",12,"#2A6F97",1);
 txt(s,"Resulting scope",680,404,180,20,{size:"9.8pt",bold:true,color:C.amber});
 txt(s,"Top-1000 comparisons · 2024–2026 releases · paid games only",680,430,500,26,{size:"11pt",bold:true,color:C.white});
 const games=[[path.join(ART,"2358720_capsule.jpg"),"Black Myth"],[path.join(ART,"1623730_capsule.jpg"),"Palworld"],[path.join(ART,"2198150_capsule.jpg"),"Tiny Glade"],[path.join(ART,"1601580_capsule.jpg"),"Frostpunk 2"],[path.join(ART,"2054970_capsule.jpg"),"Dragon's Dogma"]];
 games.forEach(([f,l],i)=>art(s,f,48+i*238,526,218,98,l));
 source(s);
 notes(s,"A",30,`This is the limitation slide, placed after the audience understands the dataset. The sample is already successful, it is one snapshot, and reviews are a proxy. That is why we will not claim that the model predicts a market-wide hit. Our conclusions are about relative positioning inside the Top 1000.`,`Three constraint cards, an alternatives band, and illustrative game capsules.`);
}

// 09 Target and leakage
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,9,"TARGET DEFINITION","High attention is the top third within each release year","Why compare within year, and why outcome fields cannot be used as predictors.");
 frame(s,path.join(FIG,"fig_step3_02_target_thresholds_distributions.png"),36,148,720,500);
 rect(s,780,148,452,194,C.navy,16);
 panelHeading(s,"Plain-language target",806,168,330,C.amber,"10.5pt");
 txt(s,"Top third of paid games\nreleased in the same year",806,206,390,64,{size:"20pt",bold:true,color:C.white,lineSpacing:1.03});
 txt(s,"Why: older games have had more time to collect reviews. Year-by-year comparison prevents that age advantage.",806,282,390,44,{size:"9.8pt",color:"#DCE9F5",lineSpacing:1.08});
 rect(s,780,360,452,288,C.soft,14,C.line,1);
 panelHeading(s,"Never used as predictors — and why",806,378,400,C.red,"12pt");
 const rows=[["Total_Reviews","Defines the label"],["Estimated_Owners","Exactly 30 × reviews"],["Review_Score_Pct","Post-release result"],["24h_Peak_Players","Post-release result"],["Release_Year","Used to define the target"]];
 rows.forEach(([a,b],i)=>{const yy=414+i*34;txt(s,"×",806,yy,18,22,{size:"12pt",bold:true,color:C.red});txt(s,a,832,yy,188,22,{size:"10pt",bold:true,color:C.ink});txt(s,b,1020,yy,190,22,{size:"9pt",color:C.gray});});
 rect(s,780,594,452,54,C.pale,10);
 txt(s,"126 HighAttention  ·  251 LowerAttention  ·  33.4% baseline",800,611,412,22,{size:"9.7pt",bold:true,color:C.blue,align:"center"});
 source(s);
 notes(s,"A",45,`We define high attention as the upper third of games released in the same year. This prevents older games from winning simply because they have had more time to accumulate reviews. The excluded variables are unsafe for a model: two are derived directly from review count, two are post-release outcomes, and release year is already used to construct the target.`,`Target-distribution figure and leakage explanation.`);
}

// 10 EDA
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,10,"EXPLORATORY ANALYSIS","Price and tags show clear snapshot differences","Why these two views matter, and how to read them against the 33.4% overall baseline.");
 frame(s,path.join(FIG,"fig_step3_03_price_and_tag_attention.png"),36,146,1208,438);
 rect(s,48,598,568,58,C.navy,10);
 txt(s,"Why look here?",68,610,180,20,{size:"9.5pt",bold:true,color:C.amber});
 txt(s,"Price is a controllable choice; tags shape discoverability and audience expectations.",240,608,360,32,{size:"9.1pt",color:"#DCE9F5",lineSpacing:1.08});
 rect(s,636,598,608,58,C.soft,10,C.line,1);
 txt(s,"How to read it",656,610,160,20,{size:"9.5pt",bold:true,color:C.blue});
 txt(s,"Above 33.4% means more often high-attention; below means less often. This is association, not causation.",808,608,414,32,{size:"9.1pt",color:C.ink,lineSpacing:1.08});
 source(s);
 notes(s,"A",45,`We inspect price because it is a direct positioning decision, and tags because they shape who discovers a game. The red line is the overall high-attention share, 33.4%. Premium price bands and multiplayer or open-world tags sit above the line. The key word is snapshot: these are observed associations, not proof that changing price or adding a tag causes attention.`,`Price-band and Top-10 tag figure with explanatory strips.`);
}

// 11 K-Means method
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,11,"K-MEANS · METHOD","K-Means groups games by content, not by success","The target is never passed to the algorithm; the output is an exploratory content segmentation.");
 frame(s,path.join(FIG,"fig_step3_04_kmeans_profiles_attention.png"),36,148,820,486);
 rect(s,878,148,354,170,C.navy,15);
 panelHeading(s,"What enters the model",902,168,300,C.amber,"10.5pt");
 txt(s,"Top-10 tag indicators\n+ primary genre",902,204,310,58,{size:"18pt",bold:true,color:C.white,lineSpacing:1.05});
 txt(s,"HighAttention is not an input.",902,276,290,24,{size:"11pt",bold:true,color:"#F6C28B"});
 rect(s,878,336,354,140,C.soft,12,C.line,1);
 panelHeading(s,"How k was chosen",902,354,300,C.blue,"10.5pt");
 txt(s,"Test k=2…6; compare inertia and silhouette. k=4 is selected for interpretability and usable group sizes, not because the score is maximised.",902,386,300,78,{size:"9.5pt",color:C.ink,lineSpacing:1.1});
 rect(s,878,494,354,140,C.paleOrange,12);
 panelHeading(s,"Read cautiously",902,512,300,C.orange,"10.5pt");
 txt(s,"Silhouette ≈ 0.15 and clusters overlap. Call these content personas, not natural market segments.",902,544,300,72,{size:"9.5pt",color:C.ink,lineSpacing:1.1});
 source(s);
 notes(s,"A",45,`K-Means groups games using only content features: the top ten tags and primary genre. The target is not passed in, so the clusters are not engineered to separate attention. We test two to six clusters. Four is chosen because the groups are interpretable and large enough to discuss, not because clustering has one statistically perfect answer.`,`K-Means diagnostics and cluster profiles.`);
}

// 12 K-Means interpretation
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,12,"K-MEANS · INTERPRETATION","The highest-rated persona is not the most-discussed one","Four content groups differ in price, review score and attention. The contrast explains why attention and quality should not be treated as the same outcome.");
 const cards=[
  ["C0","RPG / strategy / builder","99","21.2%","$19.99","88",path.join(ART,"2379780_capsule.jpg"),"Balatro",C.blue],
  ["C1","Multiplayer co-op action","86","52.3%","$24.99","84",path.join(ART,"1623730_capsule.jpg"),"Palworld",C.orange],
  ["C2","Single-player action-adventure","116","37.1%","$24.99","86",path.join(ART,"2358720_capsule.jpg"),"Black Myth: Wukong",C.blue],
  ["C3","Simulation & casual management","76","22.4%","$19.99","83",path.join(ART,"1363080_capsule.jpg"),"Manor Lords",C.green]
 ];
 cards.forEach(([id,name,n,share,price,score,file,label,col],i)=>{
  const xx=48+(i%2)*590, yy=152+Math.floor(i/2)*194;
  rect(s,xx,yy,570,174,C.white,14,C.line,1);
  img(s,file,xx+14,yy+14,150,146,"cover",10);
  circle(s,xx+188,yy+34,42,col);txt(s,id,xx+188,yy+42,42,22,{size:"10.5pt",bold:true,color:C.white,align:"center"});
  txt(s,name,xx+246,yy+18,300,44,{size:"13.2pt",bold:true,color:C.navy,lineSpacing:1.02});
  txt(s,`n=${n}  ·  HighAttention ${share}`,xx+246,yy+66,300,22,{size:"9.4pt",bold:true,color:col});
  txt(s,`Median price ${price}  ·  median score ${score}`,xx+246,yy+94,300,22,{size:"9.2pt",color:C.ink});
  txt(s,label,xx+246,yy+124,300,18,{size:"8pt",italic:true,color:C.gray});
 });
 rect(s,48,548,1184,72,C.navy,12);
 txt(s,"The important contrast",72,562,220,20,{size:"9.5pt",bold:true,color:C.amber});
 txt(s,"C0 has the highest median score (88) but only 21.2% high attention. C1 has a lower score (84) but 52.3% high attention. Quality and attention are distinct.",302,558,900,42,{size:"11.3pt",color:C.white,lineSpacing:1.14});
 source(s);
 notes(s,"A",35,`These four cards summarise the content groups. The important point is not the names; it is the contrast. C0 has the highest median review score, but a low high-attention share. C1 has a lower score but the highest attention share. A highly rated game is not necessarily a highly discussed game. The groups also overlap, so we call them exploratory personas.`,`Four cluster cards with one representative game capsule each; numbers match the cluster profile table.`);
}

// 13 Classification design + 5-fold explanation
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,13,"CLASSIFICATION · DESIGN","Why split and cross-validate before comparing models?","A fair model comparison needs one untouched test set and a stable way to tune within the training data.");
 // 80/20 bar
 panelHeading(s,"Step 1 — create an unseen test set",48,145,420,C.blue,"12pt");
 const bx=48,by=176,bw=760,bh=42;
 rect(s,bx,by,301,42,C.blue,6);
 rect(s,bx+301,by,459,42,C.orange,6);
 txt(s,"Training: 301 games",bx+12,by+11,280,20,{size:"11pt",bold:true,color:C.white});
 txt(s,"Test: 76 games (25 high)",bx+313,by+11,430,20,{size:"11pt",bold:true,color:C.white});
 txt(s,"80%",bx+246,by+11,54,20,{size:"9.5pt",bold:true,color:C.white,align:"right"});
 txt(s,"20%",bx+644,by+11,100,20,{size:"9.5pt",bold:true,color:C.white,align:"right"});
 // 5-fold rows
 panelHeading(s,"Step 2 — 5-fold cross-validation inside the 301 training games",48,244,760,C.orange,"12pt");
 const labels=["Fold 1","Fold 2","Fold 3","Fold 4","Fold 5"];
 labels.forEach((lab,r)=>{
  const yy=278+r*54;
  txt(s,lab,48,yy+12,70,18,{size:"8.8pt",bold:true,color:C.gray});
  for(let c=0;c<5;c++){
   const xx=122+c*128;
   const isVal=c===r;
   rect(s,xx,yy,118,40,isVal?C.orange:C.blue,6);
   txt(s,isVal?"VALIDATE":"TRAIN",xx,yy+11,118,18,{size:"8.2pt",bold:true,color:C.white,align:"center"});
  }
 });
 txt(s,"Repeat five times: each block is validation once. Average validation F1 across the five runs.",122,556,700,24,{size:"9.8pt",bold:true,color:C.ink});
 // right explanation cards
 rect(s,868,145,364,128,C.pale,12);
 panelHeading(s,"Why 80/20?",890,162,300,C.blue,"11pt");
 txt(s,"The final score is measured on games the model never saw during training or tuning.",890,194,320,60,{size:"9.7pt",color:C.ink,lineSpacing:1.12});
 rect(s,868,291,364,145,C.paleOrange,12);
 panelHeading(s,"Why 5-fold?",890,308,300,C.orange,"11pt");
 txt(s,"One split can be lucky. Five folds give a more stable estimate of model quality inside the training set.",890,340,320,76,{size:"9.7pt",color:C.ink,lineSpacing:1.12});
 rect(s,868,454,364,150,C.soft,12,C.line,1);
 panelHeading(s,"Leakage control",890,472,300,C.green,"11pt");
 txt(s,"Imputation and scaling are fitted inside each training fold. The test set is untouched until the final evaluation.",890,504,320,78,{size:"9.7pt",color:C.ink,lineSpacing:1.12});
 rect(s,48,602,1184,54,C.navy,10);
 txt(s,"The reported test metrics use only the final fitted model and the 76-game hold-out set.",72,620,1136,20,{size:"10.3pt",bold:true,color:C.white,align:"center"});
 source(s);
 notes(s,"B",45,`We split the games into 301 for training and 76 for testing. The test set is kept aside, so the final comparison uses unseen cases. Inside the training portion, five-fold cross-validation rotates which block is used for validation. That reduces the chance that one lucky split decides the winner. All preprocessing is fitted inside each training fold.`,`Custom 80/20 and five-fold cross-validation diagram.`);
}

// 14 Classification results
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,14,"CLASSIFICATION · RESULTS","Decision Tree catches more high-attention games","KNN is more accurate overall, but the choice depends on whether the goal is screening or ranking.");
 frame(s,path.join(FIG,"fig_step3_05_model_metrics.png"),36,146,1110,456);
 const pills=[["TREE\nRECALL","64.0",C.blue],["TREE\nF1","55.2",C.blue],["KNN\nAUC","0.792",C.orange]];
 pills.forEach(([h,v,col],i)=>{const yy=162+i*132;rect(s,1160,yy,94,112,C.white,12,C.line,1);txt(s,h,1166,yy+12,82,34,{size:"7.6pt",bold:true,color:col,align:"center"});txt(s,v,1166,yy+53,82,32,{size:"14pt",bold:true,color:C.ink,align:"center"});});
 rect(s,48,618,570,54,C.pale,10);
 txt(s,"Decision Tree: better recall and F1; readable rules.",68,634,530,22,{size:"10.3pt",bold:true,color:C.blue});
 rect(s,638,618,580,54,C.paleOrange,10);
 txt(s,"KNN: higher accuracy and AUC, but misses 15 of 25 high cases.",658,634,540,22,{size:"10.3pt",bold:true,color:C.orange});
 source(s);
 notes(s,"B",40,`The Decision Tree has 65.8% accuracy, 64% recall, and 55.2% F1. KNN has higher accuracy at 72.4% and higher AUC at 0.792, but recall is only 40%, so it misses fifteen of the twenty-five high-attention test cases. The Dummy baseline has 67.1% accuracy but F1 zero, so accuracy alone is misleading.`,`Held-out metric comparison and training-only CV F1.`);
}

// 15 Error analysis
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,15,"CLASSIFICATION · ERRORS","What the mistakes look like","The test set contains 76 games: 25 high-attention and 51 lower-attention. The confusion matrix makes the tradeoff visible.");
 rect(s,48,166,560,404,C.white,14,C.line,1);
 img(s,path.join(DEC,"dt_confusion_compact.png"),112,196,430,330,"contain",10);
 rect(s,642,154,590,236,C.white,14,C.line,1);
 panelHeading(s,"Confusion-matrix reading",670,174,420,C.navy,"12pt");
 const rows=[["","Pred Lower","Pred High"],["Actual Lower","34 TN","17 FP"],["Actual High","9 FN","16 TP"]];
 rows.forEach((row,r)=>{row.forEach((v,c)=>{const xx=670+c*176,yy=210+r*48;txt(s,v,xx,yy,165,24,{size:r===0?"9.2pt":"11.2pt",bold:r===0||c===0,color:r===0?C.gray:(c===1&&r===1?C.blue:C.ink),align:c===0?"left":"center"});});});
 txt(s,"Recall = TP / (TP + FN) = 16 / 25 = 64.0%",670,366,500,24,{size:"10.2pt",bold:true,color:C.blue});
 rect(s,642,414,590,188,C.paleOrange,14);
 panelHeading(s,"What this means for decisions",670,434,450,C.orange,"12pt");
 txt(s,"The tree catches 16 of the 25 high-attention games; its larger error is false positives. For screening, this is often preferable to missing promising concepts. It still cannot be treated as a launch forecast.",670,470,510,104,{size:"10.4pt",color:C.ink,lineSpacing:1.18});
 source(s);
 notes(s,"B",35,`The confusion matrix shows 34 true negatives, 17 false positives, 9 false negatives and 16 true positives. Recall is therefore sixteen out of twenty-five, or 64%. The tree casts a wider net: it finds more high-attention games, but also flags more lower-attention ones. That is a useful tradeoff for concept screening, not a guarantee.`,`Decision Tree test confusion matrix with an explicit arithmetic line for recall.`);
}

// 16 Tree rules
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,16,"DECISION TREE · RULES","The tree becomes three readable screening regions","Training-set rules are descriptive; they are not causal evidence and are evaluated separately on the test set.");
 frame(s,path.join(FIG,"fig_step3_07_simplified_tree_rules.png"),36,150,900,470);
 rect(s,964,152,272,205,C.white,12,C.line,1);
 img(s,path.join(DEC,"dt_confusion_compact.png"),974,162,252,185,"contain",8);
 rect(s,964,376,272,244,C.soft,12,C.line,1);
 panelHeading(s,"How to read the tree",986,394,220,C.navy,"11pt");
 txt(s,"Price is the first split.\nDiscount and Action refine the lower-price branch.\nPercentages are observed training rates.",986,426,228,90,{size:"9.2pt",color:C.ink,lineSpacing:1.14});
 chip(s,"Training n=301",986,540,218,C.pale,C.blue,"9pt");
 chip(s,"Test n=76",986,578,218,C.pale,C.orange,"9pt");
 source(s);
 notes(s,"B",35,`The tree is useful because it reduces to a short list of branches. Price is the first split. Below the cut-off, discount and Action genre create a second high branch. The percentages next to each card are observed high-attention rates in the training regions. The small confusion matrix on the right is from the separate test set, so training rules and test evidence are not mixed.`,`Tree-region figure and compact decision-tree test confusion matrix.`);
}

// 17 Apriori method and rules
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,17,"APRIORI · RULES","Tags co-occur in coherent bundles","Apriori finds items that appear together; it does not prove that one tag causes another or that a bundle causes attention.");
 frame(s,path.join(FIG,"fig_step3_08_apriori_high_lift_rules.png"),36,150,780,456);
 rect(s,846,150,386,116,C.navy,14);
 panelHeading(s,"How to read the metrics",870,166,330,C.amber,"10.5pt");
 txt(s,"Support: how common the bundle is.\nConfidence: how often the right side follows.\nLift: how much more often than chance.",870,198,330,62,{size:"8.9pt",color:"#DCE9F5",lineSpacing:1.13});
 rect(s,846,282,386,164,C.paleOrange,14);
 panelHeading(s,"Example",870,300,330,C.orange,"10.5pt");
 txt(s,"FPS → Shooter",870,334,330,30,{size:"17pt",bold:true,color:C.navy});
 txt(s,"Support 5.3%  ·  confidence 69.0%  ·  lift 8.97",870,372,330,22,{size:"9.3pt",color:C.ink});
 txt(s,"FPS does not cause a game to become a Shooter; the tags describe similar content.",870,404,330,32,{size:"9.1pt",italic:true,color:C.gray});
 rect(s,846,462,386,144,C.soft,12,C.line,1);
 panelHeading(s,"Why this is useful",870,480,330,C.blue,"10.5pt");
 txt(s,"The rules confirm that the tag vocabulary is coherent. They support cluster interpretation and help describe content bundles for new concepts.",870,512,330,76,{size:"9.5pt",color:C.ink,lineSpacing:1.12});
 source(s);
 notes(s,"B",35,`Apriori looks for tags that appear together. Support tells us how common the combination is; confidence tells us how often the right-hand item follows; lift tells us how much more often that happens than chance. Here, FPS and Shooter have a lift of almost nine. That is strong co-occurrence, not causality.`,`Association-rule bar chart and plain-language metric definitions.`);
}

// 18 Apriori sensitivity
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,18,"APRIORI · SENSITIVITY","Changing support changes how many rules survive","A threshold sensitivity check prevents one arbitrary setting from telling the whole story.");
 frame(s,path.join(FIG,"fig_step3_09_apriori_threshold_sensitivity.png"),48,150,770,470);
 rect(s,850,154,382,190,C.navy,15);
 panelHeading(s,"What changes?",875,174,320,C.amber,"10.5pt");
 txt(s,"Higher support means a bundle must appear in more games. Fewer itemsets pass the filter, so fewer rules remain.",875,208,326,74,{size:"11.3pt",color:"#DCE9F5",lineSpacing:1.18});
 const vals=[["0.03","350","103"],["0.05","166","53"],["0.08","70","19"]];
 vals.forEach(([sp,it,r],i)=>{const yy=386+i*56;txt(s,sp,875,yy,65,22,{size:"11pt",bold:true,color:C.blue});txt(s,`${it} itemsets`,950,yy,120,22,{size:"10pt",color:C.ink});txt(s,`${r} rules`,1090,yy,120,22,{size:"10pt",bold:true,color:C.orange});});
 rect(s,850,574,382,56,C.pale,10);
 txt(s,"We use support 0.05 for the representative rule table.",873,591,336,22,{size:"9.0pt",bold:true,color:C.blue,align:"center"});
 source(s);
 notes(s,"B",30,`The sensitivity check shows how the rule count falls as support increases. At support 0.03, 350 frequent itemsets produce 103 rules after filtering. At 0.08, only 70 itemsets and 19 rules remain. We use 0.05 for the representative table because it balances coverage and reliability.`,`Two-panel support-sensitivity chart and threshold table.`);
}

// 19 Cases
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,19,"DECISION SUPPORT","Three hypothetical concepts receive cautious recommendations","Tree score and nearest persona give complementary evidence for what to test next.");
 const cases=[
  ["A","Co-op survival crafting","41.9%","LOWER","Multiplayer co-op · 52.3%","Test the concept",path.join(DEC,"case_a_enshrouded.jpg"),C.orange,"#FFF3E7"],
  ["B","Premium action RPG","83.2%","HIGH","Single-player action · 37.1%","Advance to validation",path.join(DEC,"case_b_wukong.jpg"),C.blue,"#EAF3FB"],
  ["C","Cozy management sim","33.1%","LOWER","Simulation & casual · 22.4%","Reposition and retest",path.join(DEC,"case_c_tiny_glade.jpg"),C.green,"#F3F7F5"]
 ];
 cases.forEach(([id,nm,score,label,cluster,rec,pic,col,bg],i)=>{
  const yy=148+i*142;rect(s,48,yy,760,124,bg,13);img(s,pic,60,yy+12,130,100,"cover",9);circle(s,208,yy+26,32,col);txt(s,id,208,yy+32,32,20,{size:"11pt",bold:true,color:C.white,align:"center"});txt(s,nm,252,yy+18,310,24,{size:"14pt",bold:true,color:C.navy});txt(s,`${score}  ·  ${label}`,252,yy+48,260,22,{size:"10.2pt",bold:true,color:col});txt(s,cluster,252,yy+78,300,20,{size:"9.1pt",color:C.gray});txt(s,rec,590,yy+44,196,22,{size:"10.2pt",bold:true,color:col,align:"right"});
 });
 rect(s,840,150,390,204,C.navy,15);
 panelHeading(s,"How to use the results",864,170,330,C.amber,"10.5pt");
 txt(s,"B is the strongest candidate.\nA is borderline, not rejected.\nC needs a clearer position.",864,204,330,96,{size:"13pt",bold:true,color:C.white,lineSpacing:1.32});
 rect(s,840,372,390,190,C.paleOrange,13);
 panelHeading(s,"Case A mapping limitation",864,390,330,C.orange,"10.5pt");
 txt(s,"Only Multiplayer and Open World enter the Top-10 encoding. Co-op, Survival, Crafting and Base Building are absent, so 41.9% is incomplete evidence.",864,420,336,94,{size:"9.7pt",color:C.ink,lineSpacing:1.14});
 rect(s,840,580,390,42,C.soft,8,C.line,1);
 txt(s,"Screening score ≠ calibrated hit forecast",864,592,342,18,{size:"9.4pt",bold:true,color:C.gray,align:"center"});
 source(s);
 notes(s,"B",60,`Case B is the strongest: 83.2% and a mainstream action-adventure persona, so it moves to validation. Case C is weakest: 33.1% and a low-share simulation persona, so it needs repositioning. Case A is 41.9%, just below the threshold, but its nearest cluster has a 52.3% historical share. Because several key tags are not in the Top-10 encoding, we call it a concept to test, not a failure.`,`Three illustrative game capsules; Case A must be 41.9% (0.419).`);
}

// 20 Findings
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,20,"FINDINGS","Three findings answer the research questions","Each finding is tied to a method and bounded by the sample.","#FFFFFF");
 // override source and header gray through direct text
 txt(s,"Source: Kaggle Top 1000 Steam Games (March 2026 snapshot).",48,696,900,16,{size:"7.8pt",color:"#A9C5D8"});
 const cards=[
  ["RQ1 · EDA","Positioning correlates with attention","Premium price bands and multiplayer/open-world tags over-index against the 33.4% baseline. These are snapshot associations, not causal effects.",path.join(ART,"1623730_capsule.jpg"),"Palworld"],
  ["RQ2 · CLUSTERING","Quality is not attention","C0 has median score 88 but only 21.2% high attention. C1 has median score 84 but 52.3% high attention.",path.join(ART,"2379780_capsule.jpg"),"Balatro"],
  ["RQ3 · MODELS","The best model depends on the decision","Tree: recall 64.0%, F1 55.2%, readable rules. KNN: accuracy 72.4%, AUC 0.792, but recall 40.0%.",path.join(ART,"2358720_capsule.jpg"),"Black Myth"]
 ];
 cards.forEach(([k,h,b,pic,label],i)=>{const xx=48+i*397;rect(s,xx,158,368,390,C.white,15);txt(s,k,xx+24,180,300,20,{size:"8.8pt",bold:true,color:C.orange});txt(s,h,xx+24,214,315,56,{size:"15pt",bold:true,color:C.navy,lineSpacing:1.05});txt(s,b,xx+24,284,315,130,{size:"10.2pt",color:C.ink,lineSpacing:1.2});img(s,pic,xx+24,430,150,90,"cover",9);txt(s,label,xx+188,470,150,18,{size:"8pt",italic:true,color:C.gray});});
 txt(s,"Takeaway: the three methods agree on a useful but limited signal.",48,592,1000,34,{size:"17pt",bold:true,color:C.amber});
 txt(s,"The value is in the disciplined, connected analysis — not in a claim of certainty.",48,632,1100,24,{size:"10.8pt",color:"#DCE9F5"});
 notes(s,"B",35,`Three findings summarise the project. First, price and tags show a real snapshot signal. Second, the highest-rated persona is not the most-discussed persona. Third, model choice is a tradeoff: the tree is more useful for screening and explanation, while KNN is more accurate overall but misses more high-attention cases.`,`Three findings cards with one representative game capsule each.`);
}

// 21 Conclusion
{
 const s=pres.slides.add(); s.background.fill=C.black;
 header(s,21,"CONCLUSION","Use this as a screening lens — not a hit guarantee","The project delivers a bounded, reproducible workflow and a clear set of next actions.");
 rect(s,48,150,710,260,C.navy,16);
 panelHeading(s,"Core conclusion",74,172,300,C.amber,"10.5pt");
 txt(s,"Within the Top-1000 snapshot, price, genre and tags contain useful but limited signal for attention.",74,202,640,104,{size:"20pt",bold:true,color:C.white,lineSpacing:1.05});
 txt(s,"The contribution is the disciplined workflow: clean data, leakage control, three complementary methods, and cautious interpretation.",74,324,620,52,{size:"10.3pt",color:"#DCE9F5",lineSpacing:1.14});
 rect(s,780,150,452,260,C.soft,16,C.line,1);
 panelHeading(s,"What to do next",804,172,380,C.blue,"11pt");
 txt(s,"B: advance to validation.\nA: run a controlled concept test.\nC: reposition and retest.",804,206,380,130,{size:"15pt",bold:true,color:C.ink,lineSpacing:1.4});
 txt(s,"These are screening decisions, not launch forecasts.",804,350,380,26,{size:"9.4pt",color:C.gray});
 const limits=[["HEAD SNAPSHOT","Top-1000 selection bias; do not generalise to all Steam releases."],["PROXY LIMITS","Reviews measure attention, not sales or quality; owners repeat reviews."],["NON-CAUSAL","Clusters and rules describe structure; the tree describes a snapshot."]];
 limits.forEach(([h,b],i)=>{const xx=48+i*397;rect(s,xx,438,368,116,C.white,12,C.line,1);txt(s,h,xx+20,456,328,20,{size:"9.5pt",bold:true,color:C.orange});txt(s,b,xx+20,486,328,50,{size:"9.7pt",color:C.ink,lineSpacing:1.14});});
 txt(s,"Thank you — questions welcome.",48,588,680,40,{size:"24pt",bold:true,color:C.white});
 chip(s,"B: validate  ·  A: test  ·  C: reposition",770,590,462,C.pale,C.blue,"9.8pt");
 source(s);
 notes(s,"B",30,`The conclusion is deliberately modest. This workflow can screen concepts and describe positioning, but it cannot guarantee a hit. Case B should advance to validation, Case A should be tested, and Case C should be repositioned. The evidence is limited by the head-market snapshot, review-based proxies, and non-causal methods. Thank you.`,`Core conclusion, next actions, and three limitations.`);
}

// Export
await fs.mkdir(BUILD,{recursive:true});
await fs.mkdir(path.dirname(FINAL),{recursive:true});
for(let i=0;i<pres.slides.items.length;i++){
 const blob=await pres.export({slide:pres.slides.items[i],format:"png",scale:1});
 await fs.writeFile(path.join(BUILD,`slide-${String(i+1).padStart(2,"0")}.png`),new Uint8Array(await blob.arrayBuffer()));
}
const draft=path.join(BUILD,"PPT_Final_21_Slides_and_Script.draft.pptx");
await (await PresentationFile.exportPptx(pres)).save(draft);
const {finalizePresentation}=await import(pathToFileURL(path.join(SKILL_DIR,"container_tools/artifact_tool_utils.mjs")).href);
const result=await finalizePresentation({
 explicitTotalSlideCount:21,
 workspaceDir:ROOT,
 candidatePath:draft,
 finalPath:FINAL,
 pythonExecutable:"/Users/lindaiyu/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3",
 integrityValidatorPath:path.join(SKILL_DIR,"container_tools/inspect_presentation_package_integrity.py"),
 layoutValidatorPath:path.join(SKILL_DIR,"container_tools/inspect_presentation_layout_geometry.py"),
 layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-bullet-geometry","--validate-heading-fit"],
 requiredNativeTableOwnerSlides:[],
 requiredNativeChartOwnerSlides:[],
 fontPolicy:{basis:"design",families:[FONT]},
 verifyArtifactToolImport:true,
 receiptPath:path.join(BUILD,"validation.json"),
});
console.log(JSON.stringify(result,null,2));
