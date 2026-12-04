import fs from "node:fs/promises";
import fsSync from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const ROOT = "/Users/lindaiyu/Desktop/steam";
const BUILD = path.join(ROOT, "build", "deck_final16");
const FINAL = path.join(ROOT, "deliverables_final16", "PPT_16_Slides_Final.pptx");
const SKILL_DIR = "/Users/lindaiyu/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations";
const FONT = "Avenir Next";
const W = 1280, H = 720;
const C = {
  navy:"#0C1B2A", navy2:"#12324A", ink:"#142231", paper:"#F7FAFC", white:"#FFFFFF",
  blue:"#2A6F97", lightBlue:"#DCE9F5", pale:"#EDF4FA", orange:"#E67E22",
  amber:"#F6C28B", green:"#2E7D5B", red:"#B03A2E", gray:"#667789",
  line:"#D5E0E8", soft:"#F1F5F8", paleOrange:"#FEF3E7"
};

function txt(slide,text,x,y,w,h,opts={}) {
  const s=slide.shapes.add({geometry:"textbox",position:{left:x,top:y,width:w,height:h},fill:"none",line:{style:"solid",fill:"none",width:0}});
  s.text=text;
  s.text.style={typeface:FONT,fontSize:opts.size??"18pt",bold:opts.bold??false,italic:opts.italic??false,color:opts.color??C.ink,align:opts.align??"left",verticalAlignment:opts.valign??"top",...(opts.lineSpacing?{lineSpacing:opts.lineSpacing}:{})};
  return s;
}
function rect(slide,x,y,w,h,fill,radius=14,line=null,lineW=1) {
  return slide.shapes.add({geometry:"roundRect",position:{left:x,top:y,width:w,height:h},fill,line:{style:"solid",fill:line??fill,width:lineW},borderRadius:radius});
}
function circle(slide,x,y,d,fill){return slide.shapes.add({geometry:"ellipse",position:{left:x,top:y,width:d,height:d},fill,line:{style:"solid",fill,width:0}})}
function img(slide,file,x,y,w,h,fit="cover",radius=14){
  const bytes=fsSync.readFileSync(file), ext=path.extname(file).toLowerCase();
  return slide.images.add({blob:bytes,contentType:ext===".png"?"image/png":"image/jpeg",alt:path.basename(file),fit,position:{left:x,top:y,width:w,height:h},geometry:"roundRect",borderRadius:radius});
}
function chip(slide,text,x,y,w,fill=C.pale,color=C.blue,size="10.5pt") {rect(slide,x,y,w,30,fill,15);txt(slide,text,x+8,y+5,w-16,22,{size,bold:true,color,align:"center"});}
function pageTag(slide,num,section,light=false){
 txt(slide,`${String(num).padStart(2,"0")}  ·  ${section.toUpperCase()}`,46,7,760,16,{size:"7.5pt",bold:true,color:light?"#A9C5D8":C.orange});
 txt(slide,String(num).padStart(2,"0"),1184,674,42,24,{size:"11pt",bold:true,color:C.orange,align:"right"});
 txt(slide,section,1008,674,168,24,{size:"9pt",color:light?"#A9C5D8":C.gray,align:"right"});
}
function source(slide,text){txt(slide,"Source: Kaggle Top 1000 Steam Games (March 2026 snapshot).",46,686,1080,18,{size:"8pt",color:C.gray});}
function title(slide,text,sub=null,color=C.navy){
  const long=text.length>58;
  txt(slide,text,46,28,1138,long?94:70,{size:long?"26pt":"29pt",bold:true,color,lineSpacing:1.02});
  if(sub)txt(slide,sub,48,long?120:98,1090,38,{size:"12pt",color:C.gray});
}
function notes(slide,speaker,seconds,script,visual){slide.speakerNotes.text=[`SPEAKER ${speaker} | TARGET ${seconds} SECONDS`,"",script,"",`VISUAL / SOURCE: ${visual}`].join("\n");}
function frame(slide,file,x,y,w,h){rect(slide,x-6,y-6,w+12,h+12,C.white,12,C.line,1);img(slide,file,x,y,w,h,"contain",8);}
function artCard(slide,file,x,y,w,h,label=null){img(slide,file,x,y,w,h,"cover",12);if(label){rect(slide,x,y+h-28,w,28,"#0B1825",4);txt(slide,label,x+8,y+h-23,w-16,18,{size:"8pt",bold:true,color:C.white});}}

const pres=Presentation.create({slideSize:{width:W,height:H}});
const FIG=path.join(ROOT,"outputs","figures");
const ART=path.join(ROOT,"assets","game_art");
const DEC=path.join(ROOT,"assets","deck");

// 1 Cover
{
 const s=pres.slides.add(); s.background.fill=C.white;
 rect(s,0,0,10,H,C.orange,0);
 txt(s,"CDS3004  ·  DATA MINING  ·  GROUP PROJECT",62,52,620,22,{size:"10.5pt",bold:true,color:C.orange});
 txt(s,"What separates high-attention games in Steam's Top 1000?",62,126,650,190,{size:"35pt",bold:true,color:C.navy,lineSpacing:1.02});
 txt(s,"Steam storefront · Kaggle Top-1000 snapshot · price, tags and attention",64,334,650,48,{size:"16.5pt",color:C.gray,lineSpacing:1.1});
 txt(s,"Speaker A: slides 1–10   ·   Speaker B: slides 11–16",64,410,560,24,{size:"11pt",bold:true,color:C.blue});
 const nums=[["1,000","raw games"],["377","paid analysis games"],["126","HighAttention"]];
 nums.forEach(([a,b],i)=>{const xx=64+i*175;txt(s,a,xx,486,150,44,{size:"24pt",bold:true,color:C.orange});txt(s,b,xx,526,150,20,{size:"9pt",color:C.gray});});
 const imgs=[[path.join(ART,"2358720_capsule.jpg"),690,74,255,146,"Black Myth: Wukong"],[path.join(ART,"1623730_capsule.jpg"),963,74,255,146,"Palworld"],[path.join(ART,"1145350_capsule.jpg"),690,238,255,146,"Hades II"],[path.join(ART,"2198150_capsule.jpg"),963,238,255,146,"Tiny Glade"],[path.join(ART,"1363080_capsule.jpg"),690,402,255,146,"Manor Lords"],[path.join(ART,"2379780_capsule.jpg"),963,402,255,146,"Balatro"]];
 imgs.forEach(([f,x,y,w,h,l])=>artCard(s,f,x,y,w,h,l));
 txt(s,"Illustrative Steam store capsule art",692,568,520,18,{size:"7.8pt",italic:true,color:C.gray});
 source(s,"");
 pageTag(s,1,"Title",true);
 notes(s,"A",15,`Good morning. Our project asks what separates high-attention games inside Steam's Top 1000. We use a March 2026 Kaggle snapshot and compare price, genre and tag positioning within that head market.`,`White cover with six illustrative Steam store capsules.`);
}

// 2 Contents
{
 const s=pres.slides.add(); s.background.fill=C.soft;
 pageTag(s,2,"Contents");
 title(s,"What this presentation covers","Context first, then methods and evidence, then a cautious decision");
 const rows=[
  ["I","Context and data","3–8","Steam basics · research question · Kaggle source · scope · target"],
  ["II","Analysis","9–14","EDA · K-Means · classification design · results · full tree · Apriori"],
  ["III","Interpretation","15–16","Three new concepts · findings · conclusion and limitations"]
 ];
 rows.forEach(([n,h,sl,body],i)=>{const yy=154+i*114;rect(s,46,yy,700,92,C.white,12,C.line,1);circle(s,70,yy+28,36,C.blue);txt(s,n,70,yy+37,36,20,{size:"12pt",bold:true,color:C.white,align:"center"});txt(s,h,124,yy+16,280,24,{size:"14pt",bold:true,color:C.navy});txt(s,sl,404,yy+16,100,22,{size:"10pt",bold:true,color:C.orange});txt(s,body,124,yy+48,590,30,{size:"10pt",color:C.gray});});
 rect(s,786,154,448,334,C.navy,16);
 txt(s,"How to listen",812,176,300,24,{size:"11pt",bold:true,color:C.amber});
 txt(s,`1  What Steam is and why attention matters
2  How the data were made usable
3  What each method does and found
4  What a team should test next`,812,214,392,240,{size:"13pt",color:C.white,lineSpacing:1.35});
 source(s,"");
 notes(s,"A",20,`Here is the route through the presentation. The first part introduces Steam and prepares the data. The second explains each method and its evidence. The final part turns the results into cautious recommendations.`,`Contents table and four-step listening guide.`);
}

// 3 Steam background and motivation
{
 const s=pres.slides.add();s.background.fill=C.paper;
 title(s,"Steam is a storefront, library, and community platform","If you do not play on PC, start here: Steam is where players discover, buy, install, play, review, and tag games.");
 // Platform flow
 txt(s,"WHAT STEAM DOES",52,154,300,20,{size:"10pt",bold:true,color:C.blue});
 const flow=[["1","Discover","Browse store pages, prices, genres and tags."],["2","Buy / install","Add a game to the Steam library and download it."],["3","Play","Launch the game through Steam."],["4","React","Leave a review and apply community tags."]];
 flow.forEach(([n,h,b],i)=>{const xx=52+i*170;circle(s,xx,190,34,C.blue);txt(s,n,xx,198,34,18,{size:"10pt",bold:true,color:C.white,align:"center"});txt(s,h,xx-2,234,152,24,{size:"11.5pt",bold:true,color:C.navy});txt(s,b,xx-2,263,154,58,{size:"8.6pt",color:C.gray,lineSpacing:1.08});});
 rect(s,52,330,670,48,C.pale,10);txt(s,"Key point: Steam is not a genre. It is the distribution and discovery layer around PC games.",70,344,634,22,{size:"9.8pt",italic:true,color:C.ink});
 // Why attention in Top 1000
 txt(s,"WHY STUDY ATTENTION IN THE TOP 1000?",748,154,460,20,{size:"10pt",bold:true,color:C.orange});
 const why=[["Visible before reviews","Players see price, genre and tags before they purchase."],["Selected head market","All 1,000 games are already successful; there is no long-tail failure group."],["Measurable outcome","Review volume shows whether players engaged enough to discuss the game."]];
 why.forEach(([h,b],i)=>{const yy=182+i*68;rect(s,748,yy,476,56,C.white,9,C.line,1);txt(s,h,766,yy+10,220,20,{size:"10.2pt",bold:true,color:C.navy});txt(s,b,966,yy+9,240,38,{size:"8.6pt",color:C.gray,lineSpacing:1.06});});
 // illustration strip
 txt(s,"Examples of games represented in this market",52,398,420,20,{size:"9pt",italic:true,color:C.gray});
 const cards=[[path.join(ART,"1623730_capsule.jpg"),"Palworld"],[path.join(ART,"2358720_capsule.jpg"),"Black Myth: Wukong"],[path.join(ART,"1363080_capsule.jpg"),"Manor Lords"],[path.join(ART,"2198150_capsule.jpg"),"Tiny Glade"]];
 cards.forEach(([f,l],i)=>artCard(s,f,52+i*298,428,274,156,l));
 rect(s,52,608,1172,46,C.navy,10);txt(s,"Research question: within the Top 1000, which price, genre and tag positions are associated with high attention?",74,621,1128,22,{size:"10.6pt",bold:true,color:C.white,align:"center"});
 pageTag(s,3,"Steam basics & motivation");
 source(s,"");
 notes(s,"A",35,`Steam is a PC game storefront and library. Players browse a store page, see price, genre and tags, buy or install a game, play it, and later leave a review. We focus on the Top 1000 because these games are visible enough to compare, but remember that every game in the data is already a selected success.`,`Four-step platform flow, three reasons for the research question, and four illustrative store capsules.`);
}

// 3 Data source
{
 const s=pres.slides.add();s.background.fill=C.paper;
 title(s,"Data source: a March-2026 Kaggle snapshot of Steam's Top 1000","One structured table with pricing, genres, tags, and review signals");
 // big dataset card
 rect(s,46,152,520,432,C.navy,18);
 txt(s,"KAGGLE DATASET",76,180,300,24,{size:"11pt",bold:true,color:C.amber});
 txt(s,"Top 1000 Steam Games",76,220,450,40,{size:"25pt",bold:true,color:C.white});
 txt(s,"(2024–2026)",76,262,400,28,{size:"16pt",color:"#D8E6F0"});
 const stats=[["1,000","raw games"],["12","columns"],["Mar 2026","snapshot"]];
 stats.forEach(([a,b],i)=>{
   const xx=76+i*145;
   txt(s,a,xx,320,132,38,{size:i===2?"20pt":"22pt",bold:true,color:"#F6AD55"});
   txt(s,b,xx,360,132,24,{size:"8.5pt",color:"#C8D6E2"});
 });
 txt(s,"Fields include: AppID, name, release date, primary genre, up to 10 community tags, price, discount, review score, review count, Deck status, owner estimate, and 24h peak.",76,420,450,88,{size:"12pt",color:"#E3EEF7",lineSpacing:1.18});
 txt(s,"Licence: CC BY-NC-SA 4.0",76,548,300,20,{size:"9.5pt",color:"#A9C5D8"});
 // right: column role cards
 const roles=[
  ["CORE FEATURES","Price, discount, genre, tags",C.blue],
  ["TARGET SIGNAL","Total reviews",C.orange],
  ["AUDIT / EXCLUSIONS","Owner estimate = 30 × reviews; Deck status is constant",C.green],
  ["RELEASE WINDOW","Dates span 2006–2026; analysis uses 2024–2026",C.gray]
 ];
 roles.forEach(([h,b,col],i)=>{
   const yy=154+i*108;
   rect(s,594,yy,620,92,C.white,13,C.line,1);
   rect(s,594,yy,8,92,col,4);
   txt(s,h,620,yy+18,250,22,{size:"10.5pt",bold:true,color:col});
   txt(s,b,620,yy+44,565,36,{size:"12.3pt",color:C.ink});
 });
 // illustrative tile strip
 const artY=596;
 artCard(s,path.join(ART,"1203620_capsule.jpg"),594,artY,120,70,"Enshrouded");
 artCard(s,path.join(ART,"2185060_capsule.jpg"),724,artY,120,70,"Two Point");
 artCard(s,path.join(ART,"1601580_capsule.jpg"),854,artY,120,70,"Frostpunk 2");
 artCard(s,path.join(ART,"2054970_capsule.jpg"),984,artY,120,70,"Dragon's Dogma");
 pageTag(s,4,"Data source");
 source(s,"Source: Waddah Ali, Top 1000 Steam Games (2024–2026), Kaggle, March 2026 snapshot, CC BY-NC-SA 4.0. Images are illustrative store capsules.");
 notes(s,"A",40,`This is the data source. It is one clean table from Kaggle, scraped in March 2026. It has one thousand games and twelve fields. The title says 2024 to 2026, but the raw file contains release dates from 2006 to 2026; we will define the recent analysis window later. The owner estimate is not independent sales data, and Deck status is constant in this snapshot.`,`Illustrative game tiles. Main data table is described in the navy card.`);
}

// 4 Research design
{
 const s=pres.slides.add();s.background.fill=C.paper;
 title(s,"Three questions, one decision workflow","From content structure to prediction to tag combinations");
 rect(s,46,148,1160,80,C.navy,14);
 txt(s,"Main question",74,165,200,24,{size:"11pt",bold:true,color:C.amber});
 txt(s,"Within Steam's Top 1000, which price, genre, and tag features distinguish high-attention games?",286,160,880,50,{size:"18pt",bold:true,color:C.white,lineSpacing:1.1});
 const qs=[
  ["1","What content groups exist?","K-Means groups games by tags and genre only.",C.blue],
  ["2","Can content separate attention?","Decision Tree and KNN compare readable rules with neighbour voting.",C.orange],
  ["3","What tags travel together?","Apriori measures co-occurrence and support sensitivity.",C.green]
 ];
 qs.forEach(([n,h,b,col],i)=>{
   const xx=46+i*395;
   rect(s,xx,260,370,176,C.white,15,C.line,1);
   circle(s,xx+24,284,42,col);
   txt(s,n,xx+24,294,42,24,{size:"14pt",bold:true,color:C.white,align:"center"});
   txt(s,h,xx+80,286,260,34,{size:"15.5pt",bold:true,color:C.ink});
   txt(s,b,xx+80,328,260,84,{size:"11.8pt",color:C.gray,lineSpacing:1.12});
 });
 chip(s,"Rejected: whole-market hit prediction",46,482,340,C.pale,C.blue,"10.5pt");
 chip(s,"Rejected: sales regression from review-based owners",408,482,445,C.pale,C.blue,"10.5pt");
 chip(s,"Accepted: three complementary views + one decision layer",875,482,331,C.amber,"#7C4519","10.5pt");
 // bottom art strip
 const strip=[[1203620,"Co-op"],[1623730,"Open world"],[2198150,"Cozy"],[1363080,"Simulation"],[1145350,"Action"]];
 strip.forEach(([app,label],i)=>artCard(s,path.join(ART,`${app}_capsule.jpg`),46+i*238,552,218,112,label));
 pageTag(s,5,"Research design");
 source(s,"Research design follows the simplified course project: K-Means, Decision Tree, KNN, Apriori, and three hypothetical concepts.");
 notes(s,"A",35,`We turn the broad market question into three smaller questions. First, what content groups exist? Second, can content separate attention levels? Third, which tags commonly travel together? At the end we use the results to screen three hypothetical game concepts.`,`Custom research-design diagram plus illustrative game capsules.`);
}

// 5 Cleaning ledger
{
 const s=pres.slides.add();s.background.fill=C.paper;
 title(s,"From 1,000 raw records to 377 paid games","Every exclusion is documented; free-to-play and future-date records are audited separately");
 frame(s,path.join(FIG,"fig_step3_01_cleaning_pipeline.png"),36,144,1208,500);
 pageTag(s,6,"Data preparation");
 source(s,"fig_step3_01_cleaning_pipeline.png; data_cleaning_log.csv; free_to_play_audit_summary.csv; future_release_audit.csv");
 notes(s,"A",40,`The cleaning is a ledger, not a single deletion. We remove two unusable dates, keep 2024 to 2026, remove five future-dated records, separate free-to-play games, and remove twelve paid games with no usable review count. The final sample is 377.`,`fig_step3_01_cleaning_pipeline.png. Key numbers: 1,000 → 998 → 431 → 426 → 389 → 377.`);
}

// 6 Scope & constraints
{
 const s=pres.slides.add();s.background.fill=C.paper;
 title(s,"What this sample can and cannot represent","The data describe a selected head market observed at one point in time");
 const cards=[
  ["HEAD-MARKET SELECTION","All games are already Top-1000 titles. There are no long-tail failures, so we cannot estimate a market-wide success rate.",C.blue],
  ["SINGLE SNAPSHOT","Price, discount, and reviews are observed in March 2026, not necessarily at launch.",C.orange],
  ["PROXY OUTCOMES","Review count measures attention, not sales, retention, or creative quality. The owner estimate is exactly 30 times reviews.",C.green]
 ];
 cards.forEach(([h,b,col],i)=>{
   const xx=46+i*395;
   rect(s,xx,154,370,190,C.white,16,C.line,1);
   rect(s,xx,154,8,190,col,4);
   txt(s,h,xx+26,178,315,26,{size:"11pt",bold:true,color:col});
   txt(s,b,xx+26,216,315,106,{size:"13pt",color:C.ink,lineSpacing:1.15});
 });
 rect(s,46,382,1160,116,C.navy,16);
 txt(s,"Alternative designs considered",72,402,300,25,{size:"12pt",bold:true,color:C.amber});
 txt(s,"Whole-market hit prediction — rejected: no failure group.\nSales regression — rejected: the owner proxy repeats review count.",74,436,530,58,{size:"12pt",color:"#DCE9F5",lineSpacing:1.2});
 txt(s,"Resulting scope:",660,432,220,22,{size:"11pt",bold:true,color:C.amber});
 txt(s,"comparisons inside the Top 1000, 2024–2026 releases, paid games only.",820,428,350,48,{size:"11.5pt",bold:true,color:C.white,lineSpacing:1.16});
 // illustration strip
 artCard(s,path.join(ART,"2358720_capsule.jpg"),46,536,220,110,"Black Myth");
 artCard(s,path.join(ART,"1623730_capsule.jpg"),282,536,220,110,"Palworld");
 artCard(s,path.join(ART,"2198150_capsule.jpg"),518,536,220,110,"Tiny Glade");
 artCard(s,path.join(ART,"1601580_capsule.jpg"),754,536,220,110,"Frostpunk 2");
 artCard(s,path.join(ART,"2054970_capsule.jpg"),990,536,216,110,"Dragon's Dogma");
 pageTag(s,7,"Scope & constraints");
 source(s,"Illustrative store capsules; these games are not the only examples used in the analysis.");
 notes(s,"A",40,`This is the limitation slide, placed after the audience understands the data. The sample is already successful, it is one snapshot, and reviews are a proxy. That is why the conclusion will be about positioning within the Top 1000, not a claim about all Steam launches.`,`Illustrative Steam capsules; no analysis figure on this slide.`);
}

// 7 Target & leakage
{
 const s=pres.slides.add();s.background.fill=C.paper;
 title(s,"High attention is defined fairly within each release year","Why the target is top-third within a year, and why outcome fields cannot be predictors");
 frame(s,path.join(FIG,"fig_step3_02_target_thresholds_distributions.png"),30,150,720,492);
 // right definition
 rect(s,780,150,452,214,C.navy,16);
 txt(s,"TARGET DEFINITION",806,172,240,22,{size:"10.5pt",bold:true,color:C.amber});
 txt(s,"HighAttention\n= top third",806,202,386,66,{size:"20pt",bold:true,color:C.white,lineSpacing:1.0});
 txt(s,"of paid games released in the same year",806,272,380,28,{size:"11.5pt",color:"#D8E6F0"});
 txt(s,"Why: older games have more time to accumulate reviews. Year-by-year comparison prevents that age advantage.",806,308,380,48,{size:"9.8pt",color:"#D8E6F0",lineSpacing:1.08});
 // leakage panel
 rect(s,780,384,452,258,C.white,15,C.line,1);
 txt(s,"Never used as predictors — and why",806,404,400,26,{size:"13pt",bold:true,color:C.red});
 const rows=[
  ["Total_Reviews","Used to define the label"],
  ["Estimated_Owners","Exactly 30 × review count"],
  ["Review_Score_Pct","Measured after release"],
  ["24h_Peak_Players","Measured after release"],
  ["Release_Year","Already used to define the target"]
 ];
 rows.forEach(([a,b],i)=>{
   const yy=444+i*34;
   txt(s,"×",806,yy,18,22,{size:"12pt",bold:true,color:C.red});
   txt(s,a,832,yy,185,22,{size:"10.5pt",bold:true,color:C.ink});
   txt(s,b,1018,yy,195,22,{size:"9.4pt",color:C.gray});
 });
 txt(s,"126 high  ·  251 lower  ·  33.4% baseline",806,610,380,22,{size:"10.5pt",bold:true,color:C.blue});
 pageTag(s,8,"Target & leakage");
 source(s,"fig_step3_02_target_thresholds_distributions.png; target_thresholds_by_year.csv. Top third = the upper third of each release-year cohort.");
 notes(s,"A",50,`We define high attention as the top third of games released in the same year. This is fairer than one global cut because older games have had more time to collect reviews. The right side explains why each excluded column is unsafe: two are derived from reviews, and the others are post-release results or already used to define the target.`,`fig_step3_02_target_thresholds_distributions.png. Say “top third within each release year”; keep the exact percentile detail in the report only.`);
}

// 8 EDA
{
 const s=pres.slides.add();s.background.fill=C.paper;
 title(s,"Price and tags show clear snapshot differences","Why we look at both, and why the 33.4% line matters");
 // art strip top right
 artCard(s,path.join(ART,"1203620_capsule.jpg"),780,84,110,50,"Enshrouded");
 artCard(s,path.join(ART,"1623730_capsule.jpg"),900,84,110,50,"Palworld");
 artCard(s,path.join(ART,"2198150_capsule.jpg"),1020,84,110,50,"Tiny Glade");
 frame(s,path.join(FIG,"fig_step3_03_price_and_tag_attention.png"),32,154,1216,424);
 // bottom overlay cards
 rect(s,46,590,560,58,C.navy,12);
 txt(s,"Why these two views?",62,600,220,20,{size:"9.4pt",bold:true,color:C.amber});
 txt(s,"Price is controllable; tags describe discoverability and audience.",62,622,750,20,{size:"8.8pt",color:"#DCE9F5"});
 rect(s,624,590,596,58,C.white,12,C.line,1);
 txt(s,"How to read the baseline",640,600,220,20,{size:"9.4pt",bold:true,color:C.blue});
 txt(s,"Above 33.4% = more often high-attention; below = less often. Snapshot association, not causation.",638,622,720,20,{size:"8.6pt",color:C.ink});
 pageTag(s,9,"EDA");
 source(s,"fig_step3_03_price_and_tag_attention.png | n=377 paid games | price-band n=64/113/88/39/73 | tags are multi-label");
 notes(s,"A",45,`We look at price because it is a direct positioning decision, and at tags because they shape who discovers the game. The red line is the overall high-attention share, 33.4%. Premium prices and multiplayer or open-world tags sit above it in this snapshot. This is association, not proof that changing price or adding a tag causes attention.`,`fig_step3_03_price_and_tag_attention.png plus illustrative game capsules.`);
}

// 9 K-Means
{
 const s=pres.slides.add();s.background.fill=C.paper;
 title(s,"K-Means groups games by content, not by success","The target is never passed to the clustering algorithm");
 frame(s,path.join(FIG,"fig_step3_04_kmeans_profiles_attention.png"),30,144,835,520);
 // right cards
 rect(s,888,148,338,188,C.navy,16);
 txt(s,"How the clustering works",910,168,290,22,{size:"10.5pt",bold:true,color:C.amber});
 txt(s,"Only Top-10 tags + primary genre enter.",910,198,300,48,{size:"12.5pt",bold:true,color:C.white,lineSpacing:1.05});
 txt(s,"HighAttention is not an input. The four personas are exploratory, not natural market segments.",910,254,286,66,{size:"10.0pt",color:"#DCE9F5",lineSpacing:1.12});
 rect(s,888,352,338,150,C.paleOrange,14);
 txt(s,"Quality ≠ attention",910,370,280,26,{size:"17pt",bold:true,color:C.orange});
 txt(s,"C0: score 88, attention 21.2%",910,408,286,24,{size:"11.8pt",bold:true,color:C.ink});
 txt(s,"C1: score 84, attention 52.3%",910,438,286,24,{size:"11.8pt",bold:true,color:C.ink});
 rect(s,888,518,338,108,C.white,12,C.line,1);
 txt(s,"C0 has the higher-rated games. C1 has the more-discussed games. A high review score is not the same as high attention.",910,532,294,78,{size:"9.8pt",color:C.gray,lineSpacing:1.12});
 pageTag(s,10,"K-Means");
 source(s,"fig_step3_04_kmeans_profiles_attention.png | k=4 chosen for interpretability | n=377 | silhouette ≈ 0.15");
 notes(s,"A",50,`K-Means does not look at the label. It groups games only by content: the top ten tags and primary genre. The four groups are easy to name. The contrast on the right matters: the group with the highest median score is not the group with the highest attention. That is why we treat these as exploratory personas, not natural segments.`,`fig_step3_04_kmeans_profiles_attention.png. C0 n=99, C1 n=86, C2 n=116, C3 n=76.`);
}

// 11 Classification design
{
 const s=pres.slides.add();s.background.fill=C.paper;
 pageTag(s,11,"Classification design");
 title(s,"Why split and cross-validate before comparing models?","Start with an untouched test set, then average five validation folds inside the training set.");
 // 80/20 bar
 txt(s,"STEP 1 — HOLD OUT AN UNSEEN TEST SET",48,142,470,20,{size:"9.5pt",bold:true,color:C.blue});
 rect(s,48,174,300,40,C.blue,6);rect(s,348,174,450,40,C.orange,6);
 txt(s,"Training: 301 games",62,184,260,20,{size:"10.4pt",bold:true,color:C.white});
 txt(s,"Test: 76 games (25 high)",362,184,300,20,{size:"10.4pt",bold:true,color:C.white});
 txt(s,"80%",250,184,76,20,{size:"9pt",bold:true,color:C.white,align:"right"});
 txt(s,"20%",680,184,100,20,{size:"9pt",bold:true,color:C.white,align:"right"});
 // 5-fold rows
 txt(s,"STEP 2 — 5-FOLD CROSS-VALIDATION INSIDE THE 301 TRAINING GAMES",48,244,720,20,{size:"9.5pt",bold:true,color:C.orange});
 const labels=["Fold 1","Fold 2","Fold 3","Fold 4","Fold 5"];
 labels.forEach((lab,r)=>{const yy=278+r*54;txt(s,lab,48,yy+12,70,18,{size:"8.6pt",bold:true,color:C.gray});for(let c=0;c<5;c++){const xx=122+c*126,isVal=c===r;rect(s,xx,yy,116,40,isVal?C.orange:C.blue,6);txt(s,isVal?"VALIDATE":"TRAIN",xx,yy+11,116,18,{size:"8.1pt",bold:true,color:C.white,align:"center"});}});
 txt(s,"Repeat five times: each block is validation once. Average validation F1 over the five runs.",122,554,700,22,{size:"9.6pt",bold:true,color:C.ink});
 // right explanation
 rect(s,856,142,376,122,C.pale,12);
 txt(s,"Why 80 / 20?",880,160,320,22,{size:"10.5pt",bold:true,color:C.blue});
 txt(s,"The final test score uses games the model never saw during training or tuning.",880,190,326,54,{size:"9.5pt",color:C.ink,lineSpacing:1.1});
 rect(s,856,282,376,142,C.paleOrange,12);
 txt(s,"Why 5-fold?",880,300,320,22,{size:"10.5pt",bold:true,color:C.orange});
 txt(s,"One split can be lucky. Five folds give a stable estimate and use every training game for validation once.",880,330,326,78,{size:"9.6pt",color:C.ink,lineSpacing:1.12});
 rect(s,856,442,376,132,C.soft,12,C.line,1);
 txt(s,"Leakage control",880,460,320,22,{size:"10.5pt",bold:true,color:C.green});
 txt(s,"Imputation and scaling are fitted inside each training fold. The test set stays untouched until the final evaluation.",880,490,326,70,{size:"9.5pt",color:C.ink,lineSpacing:1.12});
 rect(s,48,602,1184,48,C.navy,9);
 txt(s,"Final reported metrics come from one fitted model and the separate 76-game hold-out set.",72,616,1136,20,{size:"9.8pt",bold:true,color:C.white,align:"center"});
 source(s,"");
 notes(s,"B",45,`We split the games into 301 for training and 76 for testing. The test set is kept aside, so the final comparison uses unseen cases. Inside the training portion, five-fold cross-validation rotates which block is used for validation. That reduces the chance that one lucky split decides the winner. All preprocessing is fitted inside each training fold.`,`Editable 80/20 and five-fold cross-validation diagram, plus leakage explanation.`);
}

// 11 Classification results
{
 const s=pres.slides.add();s.background.fill=C.paper;
 title(s,"Tree catches more high-attention games","KNN is more accurate overall, but misses more high-attention cases");
 frame(s,path.join(FIG,"fig_step3_05_model_metrics.png"),30,140,1112,426);
 // right callout columns
 rect(s,1150,160,86,112,C.white,12,C.line,1);
 txt(s,"TREE\nRecall",1158,172,70,34,{size:"8.3pt",bold:true,color:C.blue,align:"center"});
 txt(s,"64.0",1160,210,66,34,{size:"15pt",bold:true,color:C.ink,align:"center"});
 rect(s,1150,284,86,112,C.white,12,C.line,1);
 txt(s,"TREE\nF1",1158,296,70,34,{size:"8.3pt",bold:true,color:C.blue,align:"center"});
 txt(s,"55.2",1160,334,66,34,{size:"15pt",bold:true,color:C.ink,align:"center"});
 rect(s,1150,408,86,112,C.paleOrange,12,C.line,1);
 txt(s,"KNN\nAUC",1158,420,70,34,{size:"8.3pt",bold:true,color:C.orange,align:"center"});
 txt(s,"0.792",1154,458,78,34,{size:"13pt",bold:true,color:C.ink,align:"center"});
 // bottom takeaways
 rect(s,46,578,548,56,C.white,10,C.line,1);
 txt(s,"Decision Tree: better recall and F1 — catches more high-attention games.",62,591,516,28,{size:"9.8pt",bold:true,color:C.blue});
 rect(s,610,578,560,56,C.white,10,C.line,1);
 txt(s,"KNN: higher accuracy and AUC — but misses 15 of 25 high-attention test cases.",626,591,528,28,{size:"9.8pt",bold:true,color:C.orange});
 pageTag(s,12,"Classification results");
 source(s,"fig_step3_05_model_metrics.png | test n=76 (25 high) | Dummy accuracy 67.1%, F1=0 | fixed threshold 0.50");
 notes(s,"B",50,`The tree is the easier model to explain, and it catches more high-attention games: recall 64% and F1 55.2%. KNN has higher accuracy, 72.4%, and higher AUC, 0.792, but its recall is only 40%, so it misses fifteen of the twenty-five high-attention test cases. The Dummy baseline scores 67.1% accuracy with F1 zero, which shows why accuracy alone is not enough.`,`fig_step3_05_model_metrics.png.`);
}

// 12 Full Decision Tree
{
 const s=pres.slides.add();s.background.fill=C.paper;
 title(s,"Actual tuned Decision Tree: depth 4, 19 nodes, 10 leaves","Every split, sample count, High/Lower count and leaf prediction is shown for the training set (n=301).");
 img(s,path.join(DEC,"full_decision_tree_color_trim.png"),92,137,1096,551,"contain",4);
 pageTag(s,13,"Full Decision Tree");
 source(s,"Model-generated Decision Tree, depth 4, min_samples_leaf=20 | training n=301 | blue leaves predict HighAttention, orange leaves predict LowerAttention");
 notes(s,"B",45,`This is the actual tuned Decision Tree, not a simplified three-region diagram. It has nineteen nodes and ten leaves. The root split is price at 30 dollars 74. Below that, discount rate and Action genre create the next splits. Each node reports its training sample count, the number of HighAttention and LowerAttention cases, and its predicted class. Blue leaves predict HighAttention and orange leaves predict LowerAttention. The tree is descriptive, not causal.`,`Full model-generated Decision Tree: depth 4, 19 nodes, 10 leaves, training n=301.`);
}

// 13 Apriori
{
 const s=pres.slides.add();s.background.fill=C.paper;
 title(s,"Apriori shows coherent tag bundles, not causal recipes","Co-occurrence helps us understand content structure and tag language");
 frame(s,path.join(FIG,"fig_step3_08_apriori_high_lift_rules.png"),30,142,760,390);
 // right summary
 rect(s,812,148,428,174,C.navy,16);
 txt(s,"What the rules mean",838,168,350,24,{size:"10.5pt",bold:true,color:C.amber});
 txt(s,"FPS ↔ Shooter  ·  lift 8.97",838,202,350,26,{size:"14pt",bold:true,color:C.white});
 txt(s,"JRPG → RPG  ·  lift 4.46",838,238,350,26,{size:"14pt",bold:true,color:C.white});
 txt(s,"City Builder → Strategy  ·  lift 4.45",838,274,350,26,{size:"13pt",bold:true,color:C.white});
 // sensitivity box
 rect(s,812,344,428,188,C.white,14,C.line,1);
 txt(s,"Threshold sensitivity",838,364,350,24,{size:"13pt",bold:true,color:C.blue});
 txt(s,"support 0.03 → 0.05 → 0.08",838,402,350,24,{size:"12pt",bold:true,color:C.ink});
 txt(s,"rules after lift filter",838,434,350,20,{size:"9.5pt",color:C.gray});
 txt(s,"103  →  53  →  19",838,462,350,38,{size:"24pt",bold:true,color:C.orange});
 txt(s,"Higher support = fewer, stronger rules",838,504,350,20,{size:"9.4pt",color:C.gray});
 // bottom explanation
 rect(s,46,558,1194,92,C.pale,14);
 txt(s,"Read this as content grammar: similar tags appear together. It does not mean a tag causes another tag, or that a bundle causes attention.",72,578,1140,48,{size:"11.5pt",color:C.ink,lineSpacing:1.14});
 pageTag(s,14,"Apriori");
 source(s,"fig_step3_08_apriori_high_lift_rules.png; apriori_threshold_sensitivity.csv | confidence ≥ 0.50, lift > 1.2, max_len=2");
 notes(s,"B",40,`Apriori shows that the tag vocabulary is coherent. FPS goes with Shooter, JRPG goes with RPG, and City Builder goes with Strategy. The support sensitivity is also important: as we demand more support, the number of rules drops from over a hundred to nineteen. These are co-occurrence patterns, not causal recipes.`,`fig_step3_08_apriori_high_lift_rules.png + threshold-sensitivity numbers from fig_step3_09.`);
}

// 14 Cases
{
 const s=pres.slides.add();s.background.fill=C.paper;
 title(s,"Three hypothetical concepts, three cautious decisions","Tree score and nearest persona give complementary evidence");
 const cases=[
  ["A","Co-op survival crafting","41.9%","LOWER","Multiplayer co-op · 52.3%","#FFF3E7",C.orange,path.join(DEC,"case_a_enshrouded.jpg"),"Test the concept"],
  ["B","Premium action RPG","83.2%","HIGH","Single-player action · 37.1%","#EAF3FB",C.blue,path.join(DEC,"case_b_wukong.jpg"),"Advance to validation"],
  ["C","Cozy management sim","33.1%","LOWER","Simulation & casual · 22.4%","#F5F7F8",C.gray,path.join(DEC,"case_c_tiny_glade.jpg"),"Reposition and retest"]
 ];
 cases.forEach(([id,nm,score,label,cluster,bg,col,pic,rec],i)=>{
  const yy=148+i*154;
  rect(s,46,yy,760,136,bg,14);
  img(s,pic,60,yy+12,150,112,"cover",10);
  circle(s,232,yy+30,36,col);
  txt(s,id,232,yy+36,36,24,{size:"13pt",bold:true,color:C.white,align:"center"});
  txt(s,nm,282,yy+22,330,26,{size:"16pt",bold:true,color:C.ink});
  txt(s,`${score}  ·  ${label}`,282,yy+56,280,24,{size:"12pt",bold:true,color:col});
  txt(s,cluster,282,yy+88,330,22,{size:"10pt",color:C.gray});
  txt(s,rec,600,yy+47,190,24,{size:"12pt",bold:true,color:col,align:"right"});
 });
 rect(s,834,152,400,214,C.navy,16);
 txt(s,"How to use these cases",858,172,340,24,{size:"10.5pt",bold:true,color:C.amber});
 txt(s,"Case B is the strongest candidate.",858,206,340,26,{size:"14pt",bold:true,color:C.white});
 txt(s,"Case C needs a clearer position.",858,242,340,26,{size:"14pt",bold:true,color:C.white});
 txt(s,"Case A is borderline, not rejected.",858,278,340,26,{size:"14pt",bold:true,color:C.white});
 rect(s,834,388,400,174,C.paleOrange,14);
 txt(s,"Important mapping limit",858,406,340,24,{size:"12pt",bold:true,color:C.orange});
 txt(s,"The model uses Top-10 tags only. Case A's Co-op, Survival, Crafting and Base Building are not encoded, so its 41.9% score is incomplete evidence.",858,438,344,96,{size:"10.2pt",color:C.ink,lineSpacing:1.15});
 rect(s,834,578,400,56,C.white,12,C.line,1);
 txt(s,"Screening scores, not calibrated hit forecasts.",854,594,360,24,{size:"11pt",bold:true,color:C.gray,align:"center"});
 pageTag(s,15,"New-game decisions");
 source(s,"Tree probabilities from new_game_case_predictions.csv | Case A 0.419 = 41.9% | illustrative game capsules");
 notes(s,"B",60,`Case B is the most favourable: 83.2% and a mainstream action-adventure persona. Case C is the weakest: 33.1% and a low-share simulation persona. Case A is the interesting one: the tree says 41.9%, but the nearest cluster has a 52.3% historical share. It should be a test concept, not a rejection. The main reason is mapping: only two of Case A's key tags enter the Top-10 model.`,`Illustrative game capsules. Case A must be 41.9% (0.419), no other value.`);
}

// 16 Findings and conclusion
{
 const s=pres.slides.add();s.background.fill=C.paper;
 pageTag(s,16,"Findings & conclusion");
 title(s,"Three findings, one cautious conclusion","What survives the limitations — and what a team should do next");
 const findings=[
  ["01","Positioning carries signal","Premium bands 53.8% / 52.1% and First-Person 49.3% exceed the 33.4% baseline. These are snapshot associations, not causal effects.",C.blue],
  ["02","Quality is not attention","C0 has median score 88 but 21.2% high attention. C1 has score 84 but 52.3% high attention.",C.orange],
  ["03","Model choice is a tradeoff","Tree: recall 64.0%, F1 55.2%, readable rules. KNN: accuracy 72.4%, AUC 0.792, but recall 40.0%.",C.green]
 ];
 findings.forEach(([n,h,b,col],i)=>{const xx=46+i*395;rect(s,xx,148,370,178,C.white,13,C.line,1);txt(s,n,xx+22,166,60,32,{size:"20pt",bold:true,color:col});txt(s,h,xx+22,208,320,34,{size:"14pt",bold:true,color:C.navy});txt(s,b,xx+22,252,320,62,{size:"9.7pt",color:C.ink,lineSpacing:1.12});});
 rect(s,46,352,706,202,C.navy,15);
 txt(s,"CORE CONCLUSION",72,370,260,20,{size:"9.8pt",bold:true,color:C.amber});
 txt(s,"Within the Top-1000 snapshot, price, genre and tags contain useful but limited signal for attention.",72,396,640,100,{size:"18pt",bold:true,color:C.white,lineSpacing:1.04});
 txt(s,"The contribution is the disciplined workflow: clean data, leakage control, three complementary methods and cautious interpretation.",72,506,640,36,{size:"9.2pt",color:"#DCE9F5",lineSpacing:1.08});
 rect(s,778,352,454,202,C.pale,14);
 txt(s,"What to do next",802,370,380,22,{size:"10.5pt",bold:true,color:C.blue});
 txt(s,`B: advance to validation.
A: run a controlled concept test.
C: reposition and retest.`,802,402,394,96,{size:"12.2pt",bold:true,color:C.ink,lineSpacing:1.3});
 txt(s,"Screening decisions, not launch forecasts.",802,510,380,20,{size:"8.8pt",color:C.gray});
 const lim=[["HEAD SNAPSHOT","Top-1000 bias; do not generalise to all Steam releases."],["PROXY LIMITS","Reviews measure attention, not sales or quality; owners repeat reviews."],["NON-CAUSAL","Clusters and rules describe structure; the tree describes a snapshot."]];
 lim.forEach(([h,b],i)=>{const xx=46+i*397;rect(s,xx,574,368,62,C.soft,9,C.line,1);txt(s,h,xx+16,584,336,18,{size:"8.6pt",bold:true,color:C.orange});txt(s,b,xx+16,604,336,28,{size:"8.4pt",color:C.ink,lineSpacing:1.06});});
 txt(s,"Thank you — questions welcome.",46,650,700,30,{size:"18pt",bold:true,color:C.navy});
 source(s,"");
 notes(s,"B",45,`Three findings summarise the project. First, price and tags show a real snapshot signal. Second, the highest-rated persona is not the most-discussed one. Third, the tree and KNN trade off differently: the tree has better recall and F1 and clearer rules, while KNN has higher accuracy and AUC but lower recall. The conclusion is deliberately cautious: this is a screening workflow, not a hit guarantee. Case B should move to validation, Case A should be tested, and Case C should be repositioned.`,`Findings plus conclusion and limitations. Numbers match the frozen Step 1–3 outputs.`);
}

// Export
await fs.mkdir(BUILD,{recursive:true});
await fs.mkdir(path.dirname(FINAL),{recursive:true});
for(let i=0;i<pres.slides.items.length;i++){
 const blob=await pres.export({slide:pres.slides.items[i],format:"png",scale:1});
 await fs.writeFile(path.join(BUILD,`slide-${String(i+1).padStart(2,"0")}.png`),new Uint8Array(await blob.arrayBuffer()));
}
const draft=path.join(BUILD,"PPT_Revised_Slides_and_Script.draft.pptx");
await (await PresentationFile.exportPptx(pres)).save(draft);
const {finalizePresentation}=await import(pathToFileURL(path.join(SKILL_DIR,"container_tools/artifact_tool_utils.mjs")).href);
const result=await finalizePresentation({
 explicitTotalSlideCount:16,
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
