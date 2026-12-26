"""H01: fully synthetic paired treatment-policy x measurement-policy audit.
No clinical inputs; simulated ground truth is only used in named oracle controls.
"""
import os
for key in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[key]="1"
import argparse,csv,json,platform
from pathlib import Path
from itertools import product
import numpy as np
import scipy
from scipy.special import expit
from scipy.optimize import minimize
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score,brier_score_loss,average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

SEEDS=tuple(range(6100,6116))
CONTROLS=("main","zero_treatment_effect","equal_capture")
POLICIES=((0,0),(1,0),(0,1),(1,1))
TARGETS=("capture","recorded_event","latent_event")
FEATURES=("base","values","observations","combined")
METRICS=("auc","ap","brier","mean_calibration_error","calibration_slope")

def generate_base(n,seed):
    """All variables downstream of the landmark use independent common uniforms."""
    rng=np.random.default_rng(seed)
    u=rng.normal(size=n)
    d=rng.binomial(1,.40,size=n)
    x=u+rng.normal(scale=.90,size=n)
    pre_count=rng.poisson(np.exp(.55+.35*u+.25*d))
    seen=pre_count>0
    lab=(.85*u+rng.normal(scale=.80,size=n))
    # absence flagged separately; zero imputation is deterministic and sees no outcomes.
    lab_observed=np.where(seen,lab,0.)
    fbase=np.c_[x,d]
    fobs=np.c_[seen.astype(float),np.log1p(pre_count)]
    features={"base":fbase,"values":np.c_[fbase,lab_observed],
              "observations":np.c_[fbase,fobs],"combined":np.c_[fbase,lab_observed,fobs]}
    return {"u":u,"d":d,"features":features,
            "ua":rng.random(n),"uy":rng.random(n),"ur":rng.random(n)}

def world(base,control,t,m):
    u,d=base["u"],base["d"]
    # Treatment is after index, not a feature. Policy increases propensity to treat.
    pa=expit(-1.0+.8*u+.3*d+1.5*t)
    a=base["ua"]<pa
    effect=0.0 if control=="zero_treatment_effect" else -1.2
    # Simulated true event; no path from measurement policy to treatment or outcome.
    y=base["uy"]<expit(-.9+1.15*u+.35*d+effect*a)
    if control=="equal_capture":
        pr=np.full(len(u),.65)
    else:
        # Capture is post-index and may depend on latent severity, treatment and outcome.
        pr=expit(-1.2+.6*u+1.0*y+.4*a+1.7*m)
    r=base["ur"]<pr
    z=y&r
    assert np.all(z<=y)
    return {"capture":r.astype(int),"recorded_event":z.astype(int),
            "latent_event":y.astype(int),"treatment":a.astype(int)}

def self_test():
    b=generate_base(3000,901)
    for c in CONTROLS:
        w={p:world(b,c,*p) for p in POLICIES}
        for t in (0,1):
            assert np.array_equal(w[t,0]["latent_event"],w[t,1]["latent_event"])
            assert np.array_equal(w[t,0]["treatment"],w[t,1]["treatment"])
        if c=="equal_capture":
            assert all(np.array_equal(w[0,0]["capture"],x["capture"]) for x in w.values())
        if c=="zero_treatment_effect":
            assert all(np.array_equal(w[0,0]["latent_event"],x["latent_event"]) for x in w.values())
        for v in w.values():
            assert np.array_equal(v["recorded_event"],v["latent_event"]&v["capture"])

def fit(base,lab):
    models={}
    for k, f in base["features"].items():
        for target in TARGETS:
            models[k,target]=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=1000))
            models[k,target].fit(f,lab[target])
    return models

def score(y,p):
    p=np.clip(p,1e-6,1-1e-6); logits=np.log(p/(1-p))
    def fun(ab):
        q=ab[0]+ab[1]*logits
        return float(np.mean(np.logaddexp(0,q)-y*q))
    def jac(ab):
        e=expit(ab[0]+ab[1]*logits)-y
        return np.array([np.mean(e),np.mean(e*logits)])
    opt=minimize(fun,[0.,1.],jac=jac,method="BFGS")
    return {"auc":roc_auc_score(y,p),"ap":average_precision_score(y,p),
            "brier":brier_score_loss(y,p),
            "mean_calibration_error":float(np.mean(p)-np.mean(y)),
            "calibration_slope":float(opt.x[1]) if opt.success else np.nan}

def run(seeds,ntrain,ntest):
    rates=[]; metrics=[]
    for control,seed in product(CONTROLS,seeds):
        tr=generate_base(ntrain,seed); te=generate_base(ntest,seed+100000)
        mdl=fit(tr,world(tr,control,0,0))
        # Same baseline data and identical predictions across four paired target worlds.
        preds={(k,t):m.predict_proba(te["features"][k])[:,1] for (k,t),m in mdl.items()}
        worlds={p:world(te,control,*p) for p in POLICIES}
        for t in (0,1):
            assert np.array_equal(worlds[t,0]["latent_event"],worlds[t,1]["latent_event"])
            assert np.array_equal(worlds[t,0]["treatment"],worlds[t,1]["treatment"])
        if control=="zero_treatment_effect":
            assert all(np.array_equal(worlds[0,0]["latent_event"],w["latent_event"]) for w in worlds.values())
        if control=="equal_capture":
            assert all(np.array_equal(worlds[0,0]["capture"],w["capture"]) for w in worlds.values())
        for (t,m),labels in worlds.items():
            row={"control":control,"seed":seed,"treatment_policy":t,"measurement_policy":m,"n":ntest}
            rates.append({**row,**{name:float(labels[name].mean()) for name in (*TARGETS,"treatment")},
                         "missed_event":float(np.mean(labels["latent_event"]-labels["recorded_event"]))})
            for (k,train_target),pred in preds.items():
                eval_targets=(train_target,"latent_event") if train_target=="recorded_event" else (train_target,)
                for target in eval_targets:
                    y=labels[target]
                    assert len(np.unique(y))==2 and len(pred)==ntest
                    metrics.append({**row,"features":k,"trained_label":train_target,"evaluated_label":target,
                       "event_rate":float(y.mean()),"mean_prediction":float(pred.mean()),**score(y,pred)})
    return rates,metrics

def aggregate(rates,metrics):
    seeds=sorted({x["seed"] for x in rates})
    rng=np.random.default_rng(20261226); boot=rng.integers(0,len(seeds),(2000,len(seeds)))
    ridx={(r["control"],r["seed"],r["treatment_policy"],r["measurement_policy"]):r for r in rates}
    midx={(r["control"],r["seed"],r["treatment_policy"],r["measurement_policy"],
           r["features"],r["trained_label"],r["evaluated_label"]):r for r in metrics}
    summaries=[]; incidence=[]; fact=[]
    tasks=[("capture","capture"),("recorded_event","recorded_event"),
           ("recorded_event","latent_event"),("latent_event","latent_event")]
    def contrast(case,label,feat,train,ev,met,val):
        lo,hi=np.quantile(val[boot].mean(axis=1),[.025,.975])
        fact.append({"control":case,"contrast":label,"features":feat,"trained_label":train,
          "evaluated_label":ev,"metric":met,"mean_delta":float(val.mean()),"seed_ci_low":float(lo),
          "seed_ci_high":float(hi),"seeds":len(val)})
    def four(case,ref,feat,train,ev,met):
        f=ref[1,0]-ref[0,0]; g=ref[0,1]-ref[0,0]
        j=ref[1,1]-ref[0,0]
        for name,v in (("treatment_only",f),("measurement_only",g),("both_vs_reference",j),
                       ("interaction",j-f-g)):
            contrast(case,name,feat,train,ev,met,v)
    for case in CONTROLS:
        for t,m in POLICIES:
            rows=[ridx[case,s,t,m] for s in seeds]
            incidence.append({"control":case,"treatment_policy":t,"measurement_policy":m,"seeds":len(seeds),
                **{k+"_mean":float(np.mean([r[k] for r in rows])) for k in
                    (*TARGETS,"treatment","missed_event")}})
            for feat,(train,ev) in product(FEATURES,tasks):
                rows=[midx[case,s,t,m,feat,train,ev] for s in seeds]
                summaries.append({"control":case,"treatment_policy":t,"measurement_policy":m,
                    "features":feat,"trained_label":train,"evaluated_label":ev,"seeds":len(seeds),
                    **{k+"_mean":float(np.nanmean([r[k] for r in rows])) for k in
                     ("event_rate","mean_prediction",*METRICS)}})
        for target in (*TARGETS,"treatment","missed_event"):
            vals={(t,m):np.array([ridx[case,s,t,m][target] for s in seeds]) for t,m in POLICIES}
            four(case,vals,"world_incidence","",target,"rate")
        # Prespecified main combined-features model factorial contrasts for all label mappings.
        for train,ev in tasks:
            for met in ("brier","mean_calibration_error","auc","ap"):
                vals={(t,m):np.array([midx[case,s,t,m,"combined",train,ev][met] for s in seeds])
                      for t,m in POLICIES}
                four(case,vals,"combined",train,ev,met)
    return incidence,summaries,fact

def write_csv(path,rows):
    assert rows
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("--out",type=Path,required=True)
    a.add_argument("--smoke",action="store_true");args=a.parse_args()
    args.out.mkdir(parents=True,exist_ok=False)
    self_test()
    seeds=(6100,) if args.smoke else SEEDS
    nt,ne=(700,600) if args.smoke else (3600,3000)
    with threadpool_limits(limits=1):
        rates,met=run(seeds,nt,ne);inc,summary,fact=aggregate(rates,met)
    assert len(rates)==len(CONTROLS)*len(seeds)*4
    assert len(met)==len(rates)*len(FEATURES)*4
    for n,r in (("world_rates.csv",rates),("seed_metrics.csv",met),("incidence_summary.csv",inc),
                ("metrics_summary.csv",summary),("factorial_contrasts.csv",fact)):
        write_csv(args.out/n,r)
    manifest={"synthetic_only":True,"smoke":args.smoke,"seeds":list(seeds),
        "n_train":nt,"n_test_paired":ne,"controls":CONTROLS,"policies":POLICIES,"features":FEATURES,
        "world_rows":len(rates),"metric_rows":len(met),"contrasts":len(fact),
        "versions":{"python":platform.python_version(),"numpy":np.__version__,
        "scipy":scipy.__version__,"sklearn":sklearn.__version__},
        "tests":"paired identical preindex features across worlds; latent invariance to pure measurement change; zero-effect and equal-capture controls; recorded event subset of latent event"}
    (args.out/"run_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    print(json.dumps(manifest,indent=2))
if __name__=="__main__":
    main()

