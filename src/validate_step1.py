from pathlib import Path
import pandas as pd, numpy as np, json, hashlib
root=Path(__file__).resolve().parents[1]
raw=pd.read_csv(root/'steam_games_2026.csv')
df=pd.read_csv(root/'data/processed/steam_analysis_cohort.csv')
src=pd.read_csv(root/'data/processed/steam_classifier_source.csv')
log=pd.read_csv(root/'outputs/tables/data_cleaning_log.csv')
th=pd.read_csv(root/'outputs/tables/target_thresholds_by_year.csv')
free=pd.read_csv(root/'outputs/tables/free_to_play_audit.csv')
future=pd.read_csv(root/'outputs/tables/future_release_audit.csv')

checks=[]
def ck(name, ok, detail=''):
    checks.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")

ck('raw shape is 1000x12', raw.shape==(1000,12), str(raw.shape))
ck('cohort has 377 rows', len(df)==377, str(len(df)))
ck('cohort has 126 high attention', int(df.HighAttention.sum())==126, str(int(df.HighAttention.sum())))
ck('cohort has 251 lower attention', int((df.HighAttention==0).sum())==251, str(int((df.HighAttention==0).sum())))
ck('HighAttention has no missing values', df.HighAttention.notna().all())
ck('HighAttention values are 0/1', set(df.HighAttention.unique())=={0,1}, str(sorted(df.HighAttention.unique().tolist())))
ck('cohort years are 2024-2026', set(df.Release_Year.unique())=={2024,2025,2026}, str(sorted(df.Release_Year.unique().tolist())))
ck('cohort is paid only', (df.Price_USD>0).all())
ck('cohort has positive review counts', (df.Total_Reviews>0).all())
ck('cohort AppIDs are unique', df.AppID.nunique()==len(df), f"{df.AppID.nunique()} unique")
ck('cohort release dates not after cutoff', pd.to_datetime(df.Release_Date).max()<=pd.Timestamp('2026-03-31'), str(df.Release_Date.max()))
ck('cohort tags complete', df.All_Tags.notna().all(), f"missing={int(df.All_Tags.isna().sum())}")
ck('cleaning ledger five transitions', len(log)==6, str(len(log)))
ck('all cleaning checks pass', (log['check']=='PASS').all())
ck('free audit has 37 records', len(free)==37, str(len(free)))
ck('future audit has 5 records', len(future)==5, str(len(future)))
ck('target table has 3 years', len(th)==3, str(len(th)))
ck('per-year high counts total 126', int(th.HighAttention_n.sum())==126, str(int(th.HighAttention_n.sum())))
ck('per-year lower counts total 251', int(th.LowerAttention_n.sum())==251, str(int(th.LowerAttention_n.sum())))

forced=['AppID','Name','Release_Date','Total_Reviews','Estimated_Owners','Review_Score_Pct','24h_Peak_Players','Steam_Deck_Status','Release_Year','Attention_Threshold_66_7']
ck('classifier source excludes all forced leakage/ID columns', not (set(forced) & set(src.columns)), str(src.columns.tolist()))
ck('classifier source retains target', 'HighAttention' in src.columns)
ck('classifier source has 377 rows', len(src)==377, str(len(src)))
ck('classifier source has no missing tags', src.All_Tags.notna().all(), f"missing={int(src.All_Tags.isna().sum())}")
ck('owner equality holds on cohort', np.all(df.Estimated_Owners.values==30*df.Total_Reviews.values))

# Recompute target independently from the saved threshold column.
recomputed=(df.Total_Reviews>df.Attention_Threshold_66_7).astype(int)
ck('saved HighAttention matches threshold recomputation', recomputed.equals(df.HighAttention))

sha=hashlib.sha256((root/'data/processed/steam_analysis_cohort.csv').read_bytes()).hexdigest()
print('cohort sha256:',sha)
print('overall:', 'ALL CHECKS PASSED' if all(x[1] for x in checks) else 'FAILED')
if not all(x[1] for x in checks):
    raise SystemExit(1)
