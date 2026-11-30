# Episode 06: Limits

## Question: Fill in the QCD scale uncertainty
**Answer:**
```python
ggH_qcdScale[key] = [0.067]*4 + [0.046]*4
```
**Explanation:**
The QCD scale uncertainty is given as 6.7% (-) and 4.6% (+). In the datacard format used here, asymmetric uncertainties are represented as a list of 8 numbers: the first four are the downward shifts for bins A, B, C, and D, and the last four are the upward shifts. Thus, we use `[0.067]*4` for downward and `[0.046]*4` for upward.

## Question: Implement unblinding for data
**Answer:**
```python
b = 3.0
c = 121.0
d = 50.0
```
**Explanation:**
Based on the provided example datacard, the observed number of events in the four bins are: A=3, B=3, C=121, D=50. Since `a` was already calculated from the data, we manually fill in the values for bins B, C, and D from the observation.

## Question: Implement signal yield calculations for bin A, B, C, D
**Answer:**
```python
# bin A
cond = np.logical_and(Nhits[k]>=N_RECHIT_CUT, deltaPhi[k]<DPHI_CUT)
signal_rate.append(np.sum(w[cond]))

# bin B
cond = np.logical_and(Nhits[k]>=N_RECHIT_CUT, deltaPhi[k]>=DPHI_CUT)
signal_rate.append(np.sum(w[cond]))

# bin C
cond = np.logical_and(Nhits[k]<N_RECHIT_CUT, deltaPhi[k]<DPHI_CUT)
signal_rate.append(np.sum(w[cond]))

# bin D
cond = np.logical_and(Nhits[k]<N_RECHIT_CUT, deltaPhi[k]>=DPHI_CUT)
signal_rate.append(np.sum(w[cond]))
```
**Explanation:**
The ABCD method divides the data into four bins based on two independent variables: `Nhits` (number of hits) and `deltaPhi` (azimuthal angle difference). 
- Bin A: High Hits, Low DeltaPhi (Signal Region)
- Bin B: High Hits, High DeltaPhi
- Bin C: Low Hits, Low DeltaPhi
- Bin D: Low Hits, High DeltaPhi
We calculate the signal yield for each bin by applying the corresponding boolean masks to the weighted signal events.

## Question: Automate running Combine over datacards
**Answer:**
```python
comb_limit = "combine -M AsymptoticLimits {card_dir}/{card}.txt -n.{card} --setParameters rateParam=1".format(card_dir=card_dir, card=name)
```
**Explanation:**
The `combine` command is used to calculate the limit on the signal strength. We use the `AsymptoticLimits` method. The parameter of interest is `rateParam`, and we set its initial value to 1 to correspond to the signal model used in the datacard.
