# Episode 02: LLP Lifetimes

### Ex0: Calculate LLP proper decay length from 4-momentum
**Question:** Calculate the LLP proper decay length from the LLP four momentum.
**Code:**
```python
gLLP_decay_vertex = np.sqrt(T['gLLP_decay_vertex_x'].array()**2 + T['gLLP_decay_vertex_y'].array()**2 + T['gLLP_decay_vertex_z'].array()**2)
gLLP_beta = T['gLLP_beta'].array()
gLLP_gamma = 1.0 / np.sqrt(1.0 - gLLP_beta**2)
gLLP_ctau = gLLP_decay_vertex / (gLLP_beta * gLLP_gamma)
```
**Explanation:**
The proper decay length $c\tau$ is the distance the particle travels in its own rest frame before decaying. In the lab frame, the decay length $d$ is dilated by the Lorentz factor $\gamma$ and the velocity $\beta$ ($d = \beta\gamma c\tau$). By calculating $d$ as the distance from the interaction point to the decay vertex and dividing by $\beta\gamma$, we obtain the proper decay length.

### Ex1: Plot and fit proper decay length
**Question:** Plot the LLP proper decay length and perform an exponential fit.
**Code:**
```python
# Inside the loop:
h[k].Fit('expo')
fit = h[k].GetFunction('expo')
fitted_slope = fit.GetParameter(1)
fitted_ctau_mm = -1.0 / fitted_slope * 10.0
print("sample: {}, fitted ctau [mm]: {}".format(k, fitted_ctau_mm))
```
**Explanation:**
LLP decay is a Poisson process, meaning the proper decay lengths follow an exponential distribution $f(x) = a e^{bx}$. The mean of this distribution is $1/|b|$. By fitting the data with an exponential function, we can extract the slope $b$ and thus determine the mean proper decay length $c\tau$. This allows us to verify if the signal samples were generated with the intended lifetimes.

### Ex2: Implement the lifetime reweighting formula
**Question:** Implement the lifetime reweighting formula to avoid generating many signal samples.
**Code:**
```python
def weight_calc(llp_ct, new_ctau, old_ctau):
    denominator = np.exp(-1.0*llp_ct/old_ctau)/old_ctau**2
    numerator = np.exp(-1.0*llp_ct/new_ctau)/new_ctau**2
    weight = numerator / denominator
    return weight
```
**Explanation:**
The probability of two LLPs decaying at times $t_1$ and $t_2$ is $p(t_1, t_2 | \tau) = \frac{1}{\tau^2}\exp(-(t_1+t_2)/\tau)$. To simulate a sample with lifetime $\tau_{new}$ using a sample with $\tau_{old}$, we assign each event a weight $w = p(t_1, t_2 | \tau_{new}) / p(t_1, t_2 | \tau_{old})$. This is an efficient way to explore the parameter space of LLPs without the computational cost of generating new MC samples for every point.

### Ex3: Define the muon system geometric region and calculate acceptance
**Question:** Calculate the probability of LLP decaying in the endcap muon detectors.
**Code:**
```python
# Define region
sel_ms = (np.abs(T['gLLP_eta'].array()) < 4.0) & \
         (np.abs(T['gLLP_decay_vertex_z'].array()) < 106.3) & \
         (np.abs(T['gLLP_decay_vertex_z'].array()) > 58.0) & \
         (np.abs(T['gLLP_decay_vertex_r'].array()) < 75.0)

# Weighting and acceptance
weight = weight_calc(np.sum(gLLP_ctau[k], axis=1), ct/10.0, ct_source/10.0)
```
**Explanation:**
The geometric acceptance is the fraction of LLPs that decay within the physical volume of the muon system. This volume is defined by specific cuts on $\eta, z, \text{ and } r$. For very short lifetimes, the LLPs decay before reaching the muon system. For very long lifetimes, most LLPs pass through the system without decaying. Thus, the acceptance peaks at an intermediate $c\tau$ (around 2m), which is determined by the distance to the detector and the typical LLP boost.
