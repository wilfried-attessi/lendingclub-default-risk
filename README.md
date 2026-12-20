# Predicting Loan Default Risk – LendingClub (2007–2018)

[Run the exposure example](exposure.py) · [Check the assumptions](test_exposure.py)

**Can the highest event rate and the largest dollar exposure occur in different grades?** Run `python exposure.py` followed by `python -m unittest -v` with Python 3.10+. In this invented example, Grade G has a 50% event rate, yet the larger Grade D segment has the largest exposure above a balance-weighted benchmark. The tests check that the segment differences sum to zero before rounding.

For this illustration, each loan within a segment has the same balance. Estimated exposure equals balance × event rate × assumed loss fraction. The example explains the mechanism. Reproducing the historical estimates below would require the underlying loan-level data and modelling pipeline.

## Original team study

**Where is the money at risk?** Default rates alone point to small, very risky segments. Dollar exposure tells a different story: the biggest losses sit in large, moderately risky segments. This project measures risk in dollars, not only in percentages, and builds a default model evaluated the way a lender would use it.

Team project (4 people). Summary below, with my part described at the end.

## At a glance
| | |
|---|---|
| Data | 2,260,701 raw loans → **1,364,942 resolved loans** after cleaning, + FRED unemployment and Fed funds rate by issue month |
| Default-risk event rate | **21.21%** (289,563 events) |
| Observed LGD-adjusted exposure | **≈ $2.95B** (LGD 65%; $2.27B–$3.63B for LGD 50–80%) |
| Best model | Gradient boosting – **PR-AUC 0.432**, ROC-AUC 0.698, on a chronological test set |

## Data preparation
- Kept only resolved loans (fully paid, charged off, default, late 31–120 days); 893,884 current or unresolved loans excluded.
- Target: `default_status` = 1 for charged off, default or late 31–120 days.
- **Leakage control:** recovery, collection, settlement, hardship, last-payment and outstanding-principal fields removed – they are only known after the loan is granted.
- Features: log income, loan-to-income, DTI / income / FICO bands, and macro context joined by issue month.

## Hypotheses (all significant, p < 0.001 – read with effect sizes)
| Hypothesis | Test | Effect size |
|---|---|---|
| Defaulted borrowers have higher DTI | Welch t-test | Cohen d = 0.27 |
| Defaulted borrowers have lower income | Welch t-test | Cohen d = −0.16 |
| Loan purpose and default are associated | Chi-square | Cramér V = 0.06 |
| Defaulted borrowers have lower FICO | Welch t-test | Cohen d = −0.32 |
| Grade and default are associated | Chi-square | Cramér V = 0.26 |

With 1.36M loans every test is significant, so effect size and dollar exposure decide what matters.

## Rate vs dollars – the key finding
| Dimension | Highest default rate | Largest above-baseline exposure |
|---|---|---|
| Credit grade | Grade G: 51.2% | **Grade D: +$220M**, Grade E: +$205M |
| Loan purpose | Small business: 31.2% | **Debt consolidation: +$91.5M** |
| Debt-to-income | 30+: 30.8% | 20–30: +$122M, 30+: +$117M |
| Income | < $40K: 24.9% | $40–70K: +$51M |

A policy aimed only at grade G or small-business loans would miss most of the money at risk.

## Predictive modelling
Chronological split: train on loans issued 2007-06 to 2016-08, test on 2016-09 to 2018-12 – the way a lender scores future applicants.

| Model | Features | PR-AUC | ROC-AUC | Recall | Precision |
|---|---|---|---|---|---|
| **Gradient boosting** | Full | **0.432** | 0.698 | 0.66 | 0.38 |
| Random forest | Full | 0.425 | 0.693 | 0.64 | 0.38 |
| Gradient boosting | Fundamentals only | 0.425 | 0.689 | 0.61 | 0.39 |
| Logistic regression | Full | 0.421 | 0.692 | 0.61 | 0.39 |
| Dummy baseline | – | 0.262 | 0.500 | 0 | 0 |

- **PR-AUC** is the main metric: the dummy model reaches 74% accuracy while catching no default at all.
- Logistic regression is kept as the interpretable benchmark.
- At a 0.50 threshold the model catches 54,541 defaults but also flags 87,176 good loans, so the threshold has to be chosen on costs, not by default.
- The calibration check shows the raw probabilities are not well calibrated: they need calibration before being used for pricing.

## From prediction to decision
The goal is to maximise expected risk-adjusted profit, not to minimise defaults (rejecting every loan would do that):

```
E[profit_i] = (1 − p_i) · r_i · EAD_i · T_i  −  p_i · LGD_i · EAD_i
approve loan i if E[profit_i] > 0
```

## Limitations
Observational data (associations, not causes) · LGD assumed, not estimated from recoveries · "late 31–120 days" counted as a risk event · probabilities need calibration · fair-lending and regulatory review needed before any real use.

## My contribution
I worked across the project: framing the business question around dollars at risk, the analysis and modelling, and turning the results into the decision framework and recommendations.

## Tools
Python · pandas · scikit-learn · SciPy (statistical tests) · matplotlib · Tableau (extract for dashboards)
