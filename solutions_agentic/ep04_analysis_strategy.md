# Episode 04: Analysis Strategy Solutions

## Trigger Selection
**Question:** Plot the MET and Higgs pT for signals beyond 200 GeV. What do you observe?
**Code:**
```python
h= hist.Hist("Events",
              hist.Cat("var","Variable"), 
              hist.Bin("pT", "MET/Higgs pT[GeV]", 50, 200, 1200)
             )
sample = "MC_40_1000"
h.fill(var = "MET", pT = tree[sample].met)
h.fill(var = "Higgs pT", pT = tree[sample].gHiggsPt )
```
**Explanation:** In the signal samples, the MET distribution closely follows the generated Higgs pT distribution for MET > 200 GeV. This is because when the LLP decays beyond the calorimeters, the energy of the LLP system is lost, and the MET is primarily determined by the recoil of the Higgs against the ISR jet.

## Trigger Efficiency
**Question:** What is the signal efficiency for MET > 200 GeV?
**Code:**
```python
for m in mass:
    for ct in OLD_CTAU:
        sample = 'MC_'+str(m)+'_'+str(ct) 
        eff = integral(h_MET, sample, 200)
        print("sample = %s, eff(MET>200) = %.5f "%(sample, eff))
```
**Explanation:** The trigger efficiency is the fraction of signal events that have MET > 200 GeV. This efficiency depends on the signal model (mass and lifetime) because it affects how often the Higgs is produced with enough recoil pT.

## Jet Veto
**Question:** What are the efficiencies for Jet veto pT < 10 GeV?
**Code:**
```python
# In select_events loop:
VetoPt = VetoPt[sel_clusters]
# Efficiency:
for i, sample in enumerate(tree.keys()):
    eff = integral_low(h, sample, 10)
    print("sample = %s, eff(VetoPT<10) = %.5f "%(sample, eff))
```
**Explanation:** The jet veto is used to remove punch-through jets. By requiring the pT of the matched jet to be small (< 10 GeV), we remove clusters that are likely to be jet fragments.

## Muon Veto
**Question:** What are the efficiencies for Muon veto pT < 20 GeV?
**Code:**
```python
# In select_events loop:
VetoPt = VetoPt[sel_clusters]
# Efficiency:
for i, sample in enumerate(tree.keys()):
    eff = integral_low(h, sample, 20)
    print("sample = %s, eff(Muon VetoPT < 20) = %.5f "%(sample, eff))
```
**Explanation:** The muon veto removes high pT muons that can create bremsstrahlung showers. Requiring the matched muon pT to be small (< 20 GeV) helps eliminate this background.

## ME11/ME12 Hits
**Question:** What are the efficiencies for nME11_12 == 0?
**Code:**
```python
# Calculation:
nME11_12 = tree[sample].cscRechitClusterNRechitChamberPlus11 + tree[sample].cscRechitClusterNRechitChamberMinus11 + tree[sample].cscRechitClusterNRechitChamberPlus12 + tree[sample].cscRechitClusterNRechitChamberMinus12
nME11_12 = nME11_12[sel_clusters]
# Efficiency:
for i, sample in enumerate(tree.keys()):
    eff = integral_low(h, sample, 1)
    print("sample = %s, eff(nME11_12 ==0) = %.5f "%(sample, eff))
```
**Explanation:** Clusters from punch-through jets or muons often leave hits in the outermost stations (ME11/ME12). Requiring zero hits in these stations effectively removes these backgrounds.

## Cluster Eta
**Question:** What are the efficiencies for abs(eta) < 2?
**Code:**
```python
# Calculation:
clsEta = tree[sample].cscRechitClusterEta
clsEta = clsEta[sel_clusters]
# Efficiency:
for i, sample in enumerate(tree.keys()):
    eff = h.integrate("sample", sample).integrate("eta", slice(-2, 2)).values()[()] / h.integrate("sample", sample).sum("eta", overflow="over").values()[()]
    print(r'sample = %s, eff(abs($\eta$)<2) = %.5f '%(sample, eff))
```
**Explanation:** Background clusters (e.g., from pileup) are more prevalent at high eta. Restricting the analysis to abs(eta) < 2 improves the signal-to-background ratio.

## Cluster Time
**Question:** What are the efficiencies for -5 < t < 12.5 ns?
**Code:**
```python
# Application of vetoes:
mask = sel_clusters & (jetVeto < 10) & (muonVeto < 20) & (abs(clsEta) < 2)
clsTime = clsTime[mask]
# Efficiency:
for i, sample in enumerate(tree.keys()):
    eff = integral_range(h, sample, -5, 12.5)
    print(r'sample = %s, eff( -5 < t < 12.5 ns) = %.5f '%(sample, eff))
```
**Explanation:** Signal LLPs typically produce "in-time" clusters (around 0 ns). Out-of-time clusters are mostly from non-collision backgrounds or pileup. The range [-5, 12.5] ns is chosen to capture most signal while rejecting OOT background.

## Out-of-Time Validation Region
**Question:** Can you suggest an out-of-time validation region?
**Answer:** A good OOT validation region is the range outside the signal window, for example, $t < -5$ ns or $t > 12.5$ ns.
**Explanation:** This region is signal-depleted but contains similar background components, making it ideal for validating the background estimation method (like the ABCD method).

## Final Discriminating Variables
**Question:** What are the efficiencies for $N_{hits} > 130$ and $abs(\Delta\phi(cls, MET) < 0.75)$?
**Code:**
```python
# Nhits efficiency:
for i, sample in enumerate(tree.keys()):
    eff = integral(h, sample, 130)
    print(r'sample = %s, eff($N_{hits}>130$) = %.5f '%(sample, eff))

# DeltaPhi efficiency:
for i, sample in enumerate(tree.keys()):
    eff = integral_low(h, sample, 0.75)
    print(r'sample = %s, eff($abs(\Delta\phi(cls,MET)<0.75)$) = %.5f '%(sample, eff))
```
**Explanation:** $N_{hits}$ and $\Delta\phi$ are used as final discriminating variables. High $N_{hits}$ are more characteristic of signal showers, and signal clusters are expected to be back-to-back with the MET (small $\Delta\phi$).
