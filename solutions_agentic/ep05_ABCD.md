# Episode 05: Background Estimation Solutions

## OOT Control Region Selection
**Question:** Define the OOT control region.
**Code:**
```python
# OOT selection
sel_rechitcluster = np.logical_and(sel_rechitcluster, T['cscRechitClusterTime'].array() < -5)
```
**Explanation:** The Out-of-Time (OOT) region is defined as the region where signal is not expected. Based on the signal time distribution, clusters with $t < -5$ ns (or $t > 12.5$ ns) are used to create a control region for background validation.

## ABCD Validation
**Question:** Perform the validation test by scanning thresholds and calculate the predicted background in bin A.
**Code:**
```python
for N_RECHIT_CUT in nhits_scan:
    for DPHI_CUT in dphi_scan:
        a = np.sum(np.logical_and(Nhits>=N_RECHIT_CUT, np.abs(deltaPhi)<DPHI_CUT))
        b = np.sum(np.logical_and(Nhits<N_RECHIT_CUT, np.abs(deltaPhi)<DPHI_CUT))
        c = np.sum(np.logical_and(Nhits>=N_RECHIT_CUT, np.abs(deltaPhi)>=DPHI_CUT))
        d = np.sum(np.logical_and(Nhits<N_RECHIT_CUT, np.abs(deltaPhi)>=DPHI_CUT))

        pred = (b * c) / d
        unc_pred = pred * np.sqrt(1/b + 1/c + 1/d)
```
**Explanation:** The ABCD method assumes that the two discriminating variables ($N_{hits}$ and $\Delta\phi$) are uncorrelated for the background. In this case, the number of events in region A is predicted as $A_{pred} = B \times C / D$. Scanning the cuts and checking if $A_{obs} \approx A_{pred}$ validates the independence of the variables and the reliability of the background estimate.
