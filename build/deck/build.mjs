import fs from "node:fs/promises";
import fsSync from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const ROOT = "/Users/lindaiyu/Desktop/steam";
const BUILD = path.join(ROOT, "build", "deck");
const FINAL = path.join(ROOT, "deliverables", "PPT_11_Slides_and_Script.pptx");
const SKILL_DIR = "/Users/lindaiyu/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations";
const FONT = "Avenir Next";
const W = 1280, H = 720;

const C = {
  navy: "#0C1B2A", navy2: "#102A43", ink: "#142231", paper: "#F7FAFC",
  white: "#FFFFFF", blue: "#2A6F97", lightBlue: "#DCE9F5", pale: "#EDF4FA",
  orange: "#E67E22", amber: "#F6C28B", green: "#2E7D5B", red: "#B03A2E",
  gray: "#667789", line: "#D5E0E8", soft: "#F1F5F8",
};

function txt(slide, text, x, y, w, h, opts={}) {
  const s = slide.shapes.add({
    geometry: "textbox",
    position: { left:x, top:y, width:w, height:h },
    fill: "none", line: { style:"solid", fill:"none", width:0 },
  });
  s.text = text;
  s.text.style = {
    typeface: FONT,
    fontSize: opts.size ?? "18pt",
    bold: opts.bold ?? false,
    italic: opts.italic ?? false,
    color: opts.color ?? C.ink,
    align: opts.align ?? "left",
    verticalAlign: opts.valign ?? "top",
    ...(opts.lineSpacing ? { lineSpacing: opts.lineSpacing } : {}),
  };
  return s;
}

function circle(slide, x,y,d,fill, line=null) {
  return slide.shapes.add({ geometry:"ellipse", position:{left:x,top:y,width:d,height:d}, fill, line:{style:"solid",fill:line??fill,width:1} });
}
function rect(slide,x,y,w,h,fill,radius=14,line=null,lineW=1) {
  return slide.shapes.add({ geometry:"roundRect", position:{left:x,top:y,width:w,height:h}, fill, line:{style:"solid",fill:line??fill,width:lineW}, borderRadius: radius });
}
function img(slide, file, x,y,w,h, fit="cover", radius=16) {
  const bytes = fsSync.readFileSync(file);
  const ext = path.extname(file).toLowerCase();
  const contentType = ext === ".png" ? "image/png" : "image/jpeg";
  return slide.images.add({ blob:bytes, contentType, alt:path.basename(file), fit, position:{left:x,top:y,width:w,height:h}, geometry:"roundRect", borderRadius:radius });
}
function chip(slide,text,x,y,w,fill=C.pale,color=C.blue,size="11pt") {
  rect(slide,x,y,w,30,fill,15);
  txt(slide,text,x+10,y+5,w-20,22,{size,bold:true,color,align:"center"});
}
function pageTag(slide,num,section) {
  txt(slide,String(num).padStart(2,"0"),1184,674,42,24,{size:"11pt",bold:true,color:C.orange,align:"right"});
  txt(slide,section,1040,674,136,24,{size:"9pt",color:C.gray,align:"right"});
}
function source(slide,text) {
  txt(slide,text,46,684,1040,20,{size:"8.5pt",color:C.gray});
}
function title(slide,text,sub=null,color=C.navy) {
  const long = text.length > 58;
  txt(slide,text,46,28,1130,long?104:76,{size:long?"26pt":"29pt",bold:true,color,lineSpacing:1.02});
  if (sub) txt(slide,sub,48,long?136:108,1100,38,{size:"12pt",color:C.gray});
}
function bullet(slide, lines, x,y,w, gap=48, color=C.ink, size="16pt") {
  lines.forEach((line,i)=>{
    circle(slide,x,y+i*gap+9,7, C.orange);
    txt(slide,line,x+20,y+i*gap,w-20,38,{size,color});
  });
}
function notes(slide, speaker, seconds, script, extras="") {
  slide.speakerNotes.text = [
    `SPEAKER ${speaker} | TARGET ${seconds} SECONDS`,
    "",
    script,
    "",
    extras,
  ].filter(Boolean).join("\n");
}
function frameImage(slide, file, x,y,w,h, caption=null) {
  rect(slide,x-6,y-6,w+12,h+12,"#FFFFFF",12,C.line,1);
  img(slide,file,x,y,w,h,"contain",8);
  if (caption) txt(slide,caption,x,y+h+10,w,20,{size:"9pt",color:C.gray,align:"center"});
}

const pres = Presentation.create({ slideSize:{width:W,height:H} });
const FIG = path.join(ROOT,"outputs","figures");
const ART = path.join(ROOT,"assets","game_art");

// ---------------------------------------------------------------- Slide 1
{
  const s = pres.slides.add();
  s.background.fill = C.navy;
  img(s,path.join(ROOT,"assets/deck/cover_background.jpg"),0,0,W,H,"cover",0);
  txt(s,"CDS3004  ·  DATA MINING  ·  GROUP PROJECT",62,66,650,26,{size:"11pt",bold:true,color:"#F6AD55"});
  txt(s,"What separates high-attention games in Steam's Top 1000?",62,150,650,188,{size:"39pt",bold:true,color:C.white,lineSpacing:1.05});
  txt(s,"A data-mining study of price, tags, and positioning",64,360,560,46,{size:"19pt",color:"#D8E6F0"});
  txt(s,"Speaker A  ·  Speaker B",64,446,420,26,{size:"12pt",bold:true,color:"#A9C5D8"});
  txt(s,"377 paid games   |   126 HighAttention   |   4,000+ launches reduced to a verified cohort",64,500,650,26,{size:"11.5pt",color:"#C8D6E2"});
  txt(s,"Game artwork: Steam store capsules, used only as illustrative examples.",64,650,700,20,{size:"8pt",color:"#8FA5B8"});
  pageTag(s,1,"Title");
  notes(s,"A",20,
`Good morning. Our project asks a narrow question: among games that are already in Steam's Top 1000, what separates those with high attention from the rest? We study price, genre and community tags. The sample is 377 paid games, with 126 labelled high-attention.`,
`VISUAL: cover collage of Steam store capsules; no analysis figure on this slide. Images are illustrative examples, not evidence claims.`);
}

// ---------------------------------------------------------------- Slide 2
{
  const s = pres.slides.add(); s.background.fill=C.paper;
  title(s,"Inside the Top 1000, not the whole Steam market","Scope, constraints, and why a single hit-prediction model was rejected");
  // three constraint cards
  const cards=[
    ["HEAD-MARKET ONLY","All 1,000 games are already top titles. There is no long-tail failure group.",C.blue],
    ["SNAPSHOT, NOT HISTORY","Price and discount are observed at one March-2026 snapshot, not launch values.",C.orange],
    ["REVIEWS ARE A PROXY","Review count measures attention, not sales or creative quality.",C.green],
  ];
  cards.forEach(([h,b,col],i)=>{
    const x=48+i*395;
    rect(s,x,172,370,144,"#FFFFFF",14,C.line,1);
    rect(s,x,172,8,144,col,4);
    txt(s,h,x+26,190,320,24,{size:"11pt",bold:true,color:col});
    txt(s,b,x+26,224,316,76,{size:"13.5pt",color:C.ink,lineSpacing:1.08});
  });
  txt(s,"Chosen design",48,354,260,28,{size:"12pt",bold:true,color:C.gray});
  // decision flow
  const flow=[["Cluster","What market personas exist?"],["Classify","Can content distinguish attention?"],["Apriori","Which tags travel together?"],["Decide","What does this imply for new concepts?"]];
  flow.forEach(([h,b],i)=>{
    const x=48+i*300;
    rect(s,x,398,266,110,i===3?C.navy2:"#FFFFFF",12,i===3?C.navy2:C.line,1);
    txt(s,h,x+20,416,220,26,{size:"16pt",bold:true,color:i===3?C.white:C.blue});
    txt(s,b,x+20,450,224,46,{size:"11.5pt",color:i===3?"#DCE9F5":C.gray});
    if(i<3) txt(s,"→",x+272,430,24,30,{size:"20pt",bold:true,color:C.orange});
  });
  chip(s,"Rejected: whole-market hit prediction",48,552,360,C.pale,C.blue,"10.5pt");
  chip(s,"Rejected: sales regression (owners = 30 × reviews)",420,552,420,C.pale,C.blue,"10.5pt");
  chip(s,"Accepted: three complementary views + decision layer",852,552,360,C.amber,"#8A4B12","10.5pt");
  pageTag(s,2,"Problem & scope");
  source(s,"Course brief: problem definition, constraints and alternatives | n = 377 paid games");
  notes(s,"A",60,
`A common mistake is to call this a hit predictor. It cannot be, because every game is already a top-1000 title. We therefore compare high- and lower-attention games inside the head market. We also reject a sales regression because the owner estimate equals thirty times reviews. Our design uses three simple methods, each answering a different question.`,
`VISUAL: custom scope-and-design diagram; no fig_step3 image on this slide. Rubric link: problem definition, constraints and alternative solutions.`);
}

// ---------------------------------------------------------------- Slide 3
{
  const s = pres.slides.add(); s.background.fill=C.paper;
  title(s,"From 1,000 raw records to 377 paid games","Every exclusion has an audit trail — and two groups are retained outside the model");
  frameImage(s,path.join(FIG,"fig_step3_01_cleaning_pipeline.png"),36,144,1208,498);
  pageTag(s,3,"Data preparation");
  notes(s,"A",60,
`We do not simply delete rows. Each step has a reason. We remove two unusable dates, keep only 2024 to 2026 releases, remove five future-dated records, remove free-to-play games, and finally remove twelve paid records with no usable review count. Free games and future records are audited separately, not silently discarded.`,
`VISUAL: fig_step3_01_cleaning_pipeline.png. Key numbers: 1,000 → 998 → 431 → 426 → 389 → 377; free-to-play n=37; future records n=5.`);
}

// ---------------------------------------------------------------- Slide 4
{
  const s = pres.slides.add(); s.background.fill=C.paper;
  title(s,"High attention is defined within release year","This prevents older games from winning simply because they had more time to accumulate reviews");
  frameImage(s,path.join(FIG,"fig_step3_02_target_thresholds_distributions.png"),30,148,760,492);
  // right-side definition card
  rect(s,812,150,414,226,C.navy,16);
  txt(s,"TARGET RULE",838,172,250,22,{size:"11pt",bold:true,color:C.amber});
  txt(s,"HighAttention = 1",838,208,340,42,{size:"24pt",bold:true,color:C.white});
  txt(s,"if Total Reviews >",838,254,340,28,{size:"14pt",color:"#D8E6F0"});
  txt(s,"the year's 66.7th percentile",838,284,340,32,{size:"15pt",bold:true,color:"#D8E6F0"});
  txt(s,"126 high  /  251 lower  /  33.4% baseline",838,330,340,24,{size:"11.5pt",color:"#A9C5D8"});
  // leakage panel
  rect(s,812,398,414,218,"#FFFFFF",14,C.line,1);
  txt(s,"Never used as predictors",838,418,340,24,{size:"13pt",bold:true,color:C.red});
  const exclusions=["Total_Reviews","Estimated_Owners","Review_Score_Pct","24h_Peak_Players","Release_Year"];
  exclusions.forEach((t,i)=>{
    txt(s,"×",838,454+i*28,18,22,{size:"13pt",bold:true,color:C.red});
    txt(s,t,860,454+i*28,300,22,{size:"11.8pt",color:C.ink});
  });
  pageTag(s,4,"Target & leakage");
  source(s,"HighAttention uses a strict > yearly 66.7th-percentile rule | n = 377 | 126 high, 251 lower");
  notes(s,"A",60,
`Review counts grow with time, so a global cut-off would mostly reward older games. We therefore define high attention inside each release year. The result is balanced: 126 high-attention games and 251 lower-attention games. We also remove every post-release outcome and the review-count-derived owner estimate from the predictors.`,
`VISUAL: fig_step3_02_target_thresholds_distributions.png. Thresholds: 2024 = 26,503.67; 2025 = 15,399; 2026 = 2,741.67.`);
}

// ---------------------------------------------------------------- Slide 5
{
  const s = pres.slides.add(); s.background.fill=C.paper;
  title(s,"Premium prices and multiplayer tags lead");
  frameImage(s,path.join(FIG,"fig_step3_03_price_and_tag_attention.png"),32,170,1216,480);
  // small photo strip
  img(s,path.join(ART,"1203620_capsule.jpg"),756,92,110,42,"cover",8);
  img(s,path.join(ART,"1623730_capsule.jpg"),184,115,120,56,"cover",9);
  img(s,path.join(ART,"2198150_capsule.jpg"),312,115,120,56,"cover",9);
  txt(s,"Illustrative game art",1096,104,120,20,{size:"8.2pt",italic:true,color:C.gray,align:"right"});
  pageTag(s,5,"EDA");
  source(s,"Price bands: n=64/113/88/39/73 | tags are multi-label and non-exclusive | baseline 33.4%");
  notes(s,"A",75,
`Two descriptive signals stand out. Premium games are more often in the high-attention group: 53.8% for 30 to 39.99 dollars and 52.1% above 40 dollars. The weakest band is 10 to 19.99 dollars, not the cheapest band. For tags, First-Person, Open World and Multiplayer sit above the baseline, while Simulation sits below. This is association only, not a causal price recommendation.`,
`VISUAL: fig_step3_03_price_and_tag_attention.png, plus three illustrative Steam game capsules. The game images are not observations used in the calculation.`);
}

// ---------------------------------------------------------------- Slide 6
{
  const s = pres.slides.add(); s.background.fill=C.paper;
  title(s,"Four content personas — with overlap","Clusters use only Top-10 tags and genre; HighAttention is never an input");
  frameImage(s,path.join(FIG,"fig_step3_04_kmeans_profiles_attention.png"),30,146,816,516);
  // right callout panel
  rect(s,866,144,366,184,C.navy,16);
  txt(s,"Most important contrast",886,162,300,22,{size:"10.5pt",bold:true,color:C.amber});
  txt(s,"C0: highest score,\nlow attention",886,190,312,54,{size:"15pt",bold:true,color:C.white,lineSpacing:1.0});
  txt(s,"88 median score  ·  21.2% HighAttention",886,266,310,34,{size:"10.2pt",color:"#D8E6F0"});
  rect(s,866,344,366,184,C.orange,16);
  txt(s,"C1: lower score,\nhighest attention",886,362,312,54,{size:"15pt",bold:true,color:C.white,lineSpacing:1.0});
  txt(s,"84 median score  ·  52.3% HighAttention",886,438,310,34,{size:"10.2pt",color:"#FFF3E8"});
  rect(s,866,544,366,76,"#FFFFFF",12,C.line,1);
  txt(s,"Interpretation: attention ≠ quality.",886,556,320,22,{size:"11.5pt",bold:true,color:C.ink});
  txt(s,"Silhouette ≈ 0.15; exploratory personas, not natural segments.",886,580,320,26,{size:"9.2pt",color:C.gray});
  pageTag(s,6,"K-Means");
  source(s,"k=2..6 tested; k=4 chosen for interpretability | silhouette k=4 = 0.151 | n = 377");
  notes(s,"A",75,
`K-Means groups games by content only, never by the label. We tested two to six clusters and chose four because all four groups are interpretable and large enough to discuss. The most interesting result is the contrast on the right: the group with the highest review score is not the group with the highest attention. The silhouette is modest, so we present these as exploratory personas rather than natural market segments.`,
`VISUAL: fig_step3_04_kmeans_profiles_attention.png. Group sizes: C0 n=99; C1 n=86; C2 n=116; C3 n=76.`);
}

// ---------------------------------------------------------------- Slide 7
{
  const s = pres.slides.add(); s.background.fill=C.paper;
  title(s,"Decision Tree vs KNN: a simple, fair comparison","Train/test protocol and model settings — all preprocessing stays inside each Pipeline");
  // left protocol
  rect(s,46,146,570,464,"#FFFFFF",16,C.line,1);
  txt(s,"Evaluation protocol",72,170,320,30,{size:"17pt",bold:true,color:C.navy});
  const prot=[
    ["80 / 20","stratified split, random_state = 42"],
    ["301 / 76","training games / untouched test games"],
    ["5-fold","stratified CV inside the training set only"],
    ["F1","model-selection metric for the positive class"],
    ["0.50","fixed classification threshold"],
  ];
  prot.forEach(([a,b],i)=>{
    const y=220+i*72;
    txt(s,a,72,y,120,28,{size:"15pt",bold:true,color:C.orange});
    txt(s,b,196,y,390,44,{size:"12.5pt",color:C.ink});
  });
  // right model cards
  const cards=[
    ["DECISION TREE","Tune max_depth and min_samples_leaf","No scaling — trees are scale-invariant",C.blue],
    ["KNN","Tune k = 3, 5, 7, 9","Median imputation + standardisation in Pipeline",C.orange],
  ];
  cards.forEach(([h,a,b,col],i)=>{
    const y=146+i*242;
    rect(s,648,y,586,216,"#FFFFFF",16,C.line,1);
    rect(s,648,y,10,216,col,5);
    txt(s,h,682,y+28,380,30,{size:"16pt",bold:true,color:col});
    txt(s,a,682,y+76,500,34,{size:"13.5pt",color:C.ink});
    txt(s,b,682,y+122,500,50,{size:"11.5pt",color:C.gray});
  });
  chip(s,"Dummy majority-class baseline included",648,590,330,C.pale,C.blue,"10pt");
  chip(s,"Test set never used for tuning",992,590,242,C.pale,C.blue,"10pt");
  pageTag(s,7,"Classification design");
  source(s,"Decision Tree and KNN only | imputation and scaling fitted inside the model pipeline");
  notes(s,"B",60,
`We compare two models taught in the course. The Decision Tree gives readable rules. KNN is a simple distance-based benchmark. We use an 80-20 stratified split, tune only on the training set with five-fold cross-validation, and keep the threshold fixed at 0.50. KNN alone receives scaling, and all preprocessing is fitted inside its pipeline.`,
`VISUAL: custom model-design cards; no fig_step3 image on this slide. Training n=301; test n=76 with 25 high-attention cases.`);
}

// ---------------------------------------------------------------- Slide 8
{
  const s = pres.slides.add(); s.background.fill=C.paper;
  title(s,"Tree catches more high-attention games; KNN ranks better","Training-only cross-validation is shown separately from the untouched test results");
  frameImage(s,path.join(FIG,"fig_step3_05_model_metrics.png"),30,150,1116,460);
  // side metric pills
  const pills=[
    ["DT recall","64.0",C.blue],
    ["DT F1","55.2",C.blue],
    ["KNN AUC","0.792",C.orange],
  ];
  pills.forEach(([h,v,col],i)=>{
    const y=158+i*112;
    rect(s,1160,y,100,96,"#FFFFFF",12,C.line,1);
    txt(s,h,1166,y+10,88,20,{size:"8.0pt",bold:true,color:col,align:"center"});
    txt(s,v,1166,y+34,88,40,{size:"13.5pt",bold:true,color:C.ink,align:"center"});
  });
  pageTag(s,8,"Held-out evaluation");
  source(s,"Test n=76 (25 high) | threshold 0.50 | AUC is unitless and reported separately | CV n=301");
  notes(s,"B",75,
`Accuracy alone is misleading because the majority baseline is already 67%. KNN has higher accuracy and the best AUC, but its recall is only 40%, so it misses many high-attention games. The Decision Tree has better recall and F1, and it gives rules we can explain. That is why we use the tree for the new-concept decisions, while reporting KNN as a ranking benchmark.`,
`VISUAL: fig_step3_05_model_metrics.png. Exact test values: DT Acc 65.8%, Prec 48.5%, Rec 64.0%, F1 55.2%, AUC 0.700. KNN Acc 72.4%, Prec 62.5%, Rec 40.0%, F1 48.8%, AUC 0.792.`);
}

// ---------------------------------------------------------------- Slide 9
{
  const s = pres.slides.add(); s.background.fill=C.paper;
  title(s,"Simple tree rules separate training regions","Rules are shown on training data (n=301); performance is evaluated separately on test data (n=76)");
  frameImage(s,path.join(FIG,"fig_step3_07_simplified_tree_rules.png"),32,146,900,470);
  rect(s,954,164,286,226,"#FFFFFF",14,C.line,1);
  txt(s,"How to read this",978,184,240,24,{size:"13pt",bold:true,color:C.navy});
  txt(s,"• Price is the first split.\n• Discount and Action refine the lower-price branch.\n• Percentages are actual observed rates inside each training region.",978,218,236,152,{size:"10.8pt",color:C.ink});
  img(s,path.join(ROOT,"assets/deck/dt_confusion_compact.png"),954,392,286,215,"contain",10);
  txt(s,"Test n=76, separate from training rules",966,611,262,18,{size:"8.4pt",italic:true,color:C.gray,align:"center"});
  pageTag(s,9,"Tree interpretation");
  source(s,"Root price cut-off $30.74; discount cut-off 5%; training-region counts: 97 / 44 / 160");
  notes(s,"B",60,
`This is the simplified reading of the tree on the training data. Price is the first split at about 30 dollars 74. Below that, no discount and an Action genre strengthen the high-attention branch. The percentages here are observed training-region rates, not test accuracy. The test metrics are the separate evaluation shown on the previous slide.`,
`VISUAL: fig_step3_07_simplified_tree_rules.png plus fig_step3_06_decision_tree_confusion_matrix.png inset. Do not say the tree proves price causes attention. It describes the training snapshot.`);
}

// ---------------------------------------------------------------- Slide 10
{
  const s = pres.slides.add(); s.background.fill=C.paper;
  title(s,"Coherent tag bundles, directional concept screen","Apriori describes co-occurrence; the three cases combine tree score and nearest persona");
  // left rules image
  frameImage(s,path.join(FIG,"fig_step3_08_apriori_high_lift_rules.png"),30,136,690,378);
  // right case cards
  rect(s,30,526,690,70,"#FFFFFF",12,C.line,1);
  txt(s,"Apriori sensitivity (fig 3.9)",52,536,646,20,{size:"9.2pt",bold:true,color:C.blue,align:"center"});
  txt(s,"support 0.03 → 0.05 → 0.08   |   rules 103 → 53 → 19",52,558,646,26,{size:"10.2pt",bold:true,color:C.ink,align:"center"});
  rect(s,744,136,492,84,C.navy,14);
  txt(s,"New-concept decision table",766,150,360,26,{size:"15pt",bold:true,color:C.white});
  txt(s,"Case A uses 41.9% (0.419) tree score",766,184,360,20,{size:"9.5pt",color:"#A9C5D8"});
  const cases=[
    ["A","Co-op survival crafting","41.9%","LOWER","Multiplayer co-op · 52.3%","#FEF3E7",C.orange,path.join(ROOT,"assets/deck/case_a_enshrouded.jpg")],
    ["B","Premium action RPG","83.2%","HIGH","Single-player action · 37.1%","#EAF3FB",C.blue,path.join(ROOT,"assets/deck/case_b_wukong.jpg")],
    ["C","Cozy management sim","33.1%","LOWER","Simulation & casual · 22.4%","#F5F7F8",C.gray,path.join(ROOT,"assets/deck/case_c_tiny_glade.jpg")],
  ];
  cases.forEach(([id,nm,score,label,cluster,bg,col,pic],i)=>{
    const y=238+i*90;
    rect(s,744,y,492,76,bg,12);
    img(s,pic,754,y+9,74,58,"cover",8);
    txt(s,nm,840,y+10,190,22,{size:"11.4pt",bold:true,color:C.ink});
    txt(s,`${score}  ·  ${label}`,840,y+39,180,20,{size:"9.6pt",color:col,bold:true});
    txt(s,cluster,1020,y+18,200,38,{size:"9.0pt",color:C.gray});
  });
  rect(s,744,510,492,64,"#FFFFFF",10,C.line,1);
  txt(s,"Case A caveat: only Multiplayer and Open World enter its Top-10 encoding; Co-op, Survival and Crafting are not encoded inputs.",760,520,460,44,{size:"8.8pt",color:C.gray});
  pageTag(s,10,"Apriori & decisions");
  source(s,"Rules at support 0.05, confidence ≥ 0.50, lift > 1.2, max_len=2 | tree scores are screening scores, not calibrated forecasts");
  notes(s,"B",90,
`Apriori confirms that tags form coherent bundles: FPS goes with Shooter, Roguelite with Roguelike, City Builder with Strategy. We then screen three hypothetical games. Case B is strongest at 83.2%. Case C is weakest at 33.1%. Case A is the interesting one: the tree gives 41.9%, just below the threshold, but the nearest cluster has a 52.3% historical share. One reason is a mapping limitation: only Multiplayer and Open World from Case A's key tags are inside the Top-10 encoded inputs. We therefore treat A as a concept to test, not a definite failure.`,
`VISUAL: fig_step3_08_apriori_high_lift_rules.png, fig_step3_09 sensitivity numbers, and three illustrative Steam capsules. Case A must be stated as 41.9% or 0.419. Concepts are hypothetical.`);
}

// ---------------------------------------------------------------- Slide 11
{
  const s = pres.slides.add(); s.background.fill=C.navy;
  title(s,"The model is a screening tool, not a hit predictor","","#FFFFFF");
  // left can/cannot
  rect(s,46,176,570,350,"#FFFFFF",16);
  txt(s,"WHAT THIS WORKFLOW CAN DO",72,198,480,24,{size:"11pt",bold:true,color:C.green});
  txt(s,"• Describe head-market personas\n• Compare simple classifiers fairly\n• Turn rules into concept screens",72,240,500,150,{size:"15pt",color:C.ink,lineSpacing:1.25});
  rect(s,650,176,570,350,"#FFFFFF",16);
  txt(s,"WHAT IT CANNOT DO",676,198,480,24,{size:"11pt",bold:true,color:C.red});
  txt(s,"• Predict a market-wide hit\n• Prove price or tag causality\n• Replace launch and marketing evidence",676,240,500,150,{size:"15pt",color:C.ink,lineSpacing:1.25});
  // three limitations
  const lim=["Top-1000 selection bias","One March-2026 snapshot","Exploratory clusters and rules"];
  lim.forEach((t,i)=>{
    rect(s,46+i*402,562,370,58,"#173F5F",10,"#2A6F97",1);
    txt(s,t,64+i*402,579,334,24,{size:"11.5pt",color:"#DCE9F5",align:"center"});
  });
  txt(s,"Takeaway: careful data handling + three simple methods already support a defensible positioning decision.",46,646,1080,26,{size:"11.5pt",bold:true,color:"#F6AD55"});
  pageTag(s,11,"Limitations & conclusion");
  notes(s,"B",45,
`The data cannot predict a market-wide hit. But within this head market, our workflow turns three simple techniques into a practical screening process. The value is in the data discipline and the decision logic, not in using the most complex model. Thank you. We are happy to take questions.`,
`VISUAL: custom can/cannot summary; no fig_step3 image on this slide. Close on the takeaway line, then pause. Do not add new claims.`);
}

// Export
await fs.mkdir(BUILD,{recursive:true});
await fs.mkdir(path.dirname(FINAL),{recursive:true});
for (let i=0;i<pres.slides.items.length;i++) {
  const blob = await pres.export({slide:pres.slides.items[i],format:"png",scale:1});
  await fs.writeFile(path.join(BUILD,`slide-${String(i+1).padStart(2,"0")}.png`), new Uint8Array(await blob.arrayBuffer()));
}
const draft = path.join(BUILD,"PPT_11_Slides_and_Script.draft.pptx");
await (await PresentationFile.exportPptx(pres)).save(draft);

const { finalizePresentation } = await import(pathToFileURL(path.join(SKILL_DIR,"container_tools/artifact_tool_utils.mjs")).href);
const result = await finalizePresentation({
  explicitTotalSlideCount: 11,
  workspaceDir: ROOT,
  candidatePath: draft,
  finalPath: FINAL,
  pythonExecutable: "/Users/lindaiyu/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3",
  integrityValidatorPath: path.join(SKILL_DIR,"container_tools/inspect_presentation_package_integrity.py"),
  layoutValidatorPath: path.join(SKILL_DIR,"container_tools/inspect_presentation_layout_geometry.py"),
  layoutArgs: ["--expected-slide-size-emu","12192000,6858000","--validate-bullet-geometry","--validate-heading-fit"],
  requiredNativeTableOwnerSlides: [],
  requiredNativeChartOwnerSlides: [],
  fontPolicy: {basis:"design",families:[FONT]},
  verifyArtifactToolImport: true,
  receiptPath: path.join(BUILD,"validation_final4.json"),
});
console.log(JSON.stringify(result,null,2));
