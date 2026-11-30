# Episode 03: MDS Reconstruction

### Exercise: compute cluster properties
**Question:** Complete the functions `computeCluster`, `computeStationProp` and `computeME11_12`.
**Code:**
```python
def computeCluster(rechits):
    cls = {}
    cls["Nhit"] = len(rechits)
    cls["Eta"] = np.mean(rechits.Eta)
    cls["Phi"] = np.mean(rechits.Phi)
    cls["X"] = np.mean(rechits.X)
    cls["Y"] = np.mean(rechits.Y)
    cls["Z"] = np.mean(rechits.Z)
    cls["Time"] = np.mean((rechits.Tpeak + rechits.Twire) / 2.0)
    avgStation10, nStation10 = computeStationProp(rechits)
    nME11_12 = computeME11_12(rechits)
    cls["nStation10"] = nStation10
    cls['avgStation10'] = avgStation10
    cls["nME11_12"] = nME11_12
    return cls

def computeStationProp(rechits):
    uniqueStations = np.array([-4,-3,-2,-1,1,2,3,4])
    nStation10 = 0
    avgStation10 = 0
    TotHitsStation10 = 0
    for i_station in uniqueStations:
        nRechit_in_i_station = sum(rechits.Station==i_station)
        if nRechit_in_i_station >=10:
            nStation10 += 1
            avgStation10 += i_station * nRechit_in_i_station
            TotHitsStation10 += nRechit_in_i_station
    avgStation10 = avgStation10/TotHitsStation10 if TotHitsStation10 > 0 else 0
    return avgStation10, nStation10

def computeME11_12(rechits):
    return sum((np.abs(rechits.Station) == 1) | (np.abs(rechits.Station) == 2))
```
**Explanation:**
MDS clusters are reconstructed from rechits. We compute the average position and time of all rechits in a cluster to represent the cluster's centroid. To distinguish signal from background, we count the number of stations with at least 10 hits (`nStation10`) and the weighted average station (`avgStation10`). Signal showers tend to span multiple stations and have higher hit multiplicities.

### Exercise: plot cluster properties
**Question:** Plot the cluster properties of background and signal clusters.
**Code:**
```python
s_cls = DBScan(s_rechits, 50, 0.2)
samples = [
    {"cls": cls, "label": "data"},
    {"cls": s_cls, "label": "signal"},
]
```
**Explanation:**
By comparing the distributions of `Nhit`, `Time`, and `nME11_12` for signal and data, we can find optimal cuts to reject background. Signal clusters typically have higher hit multiplicities and specific timing characteristics compared to random background rechits.

### MDS reconstruction efficiency
**Question:** Calculate the MDS reconstruction efficiency vs LLP decay position.
**Code:**
```python
# Denominator: 1 LLP in CSC
denom_sel = (nLLPinCSC == 1)

# Numerator: 1 matched cluster and in denominator
numer_sel = (nClsInCSC == 1) & (nLLPinCSC == 1)

# Efficiency
efficiency = ak.sum(numer_sel) / ak.sum(denom_sel)

# 2D Histogram filling
z_llp = ak.sum(abs(signal.gLLP_decay_vertex_z[denom_sel]), axis=1)
cls_z = ak.sum(abs(signal.cscRechitCluster_match_gLLP_decay_z[numer_sel]), axis=1)
hz.fill(z_llp=z_llp, z_cls=cls_z)
```
**Explanation:**
The reconstruction efficiency is the probability that a decay in the CSC results in a reconstructed MDS cluster. Efficiency varies with the decay position $z$ because the shower development depends on the amount of steel the particles pass through. Decays that occur too early or too late in the muon system are less likely to be reconstructed as a cluster of at least 50 hits.
