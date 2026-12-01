---
title: "coffea and arrays"
teaching: 15
exercises: 45
questions:
- "How are the events loaded with coffea?"
- "How do we select clusters and events without looping over them?"
objectives:
- "Open an ntuple with coffea and tell event-level from cluster-level (jagged) arrays"
- "Build cluster and event selections with masks, and keep them aligned"
- "Go from a selection to one number per event (the leading cluster) and to numpy"
- "Be able to read the selection code in lib/analysis.py"
keypoints:
- "coffea loads a flat ntuple as an array of events; a branch is an event-level (flat) or object-level (jagged) array"
- "A selection is a mask: a comparison gives True/False with the same shape as the array, and array[mask] keeps the True entries"
- "ak.sum(mask, axis=1) turns a cluster mask into a count per event, and so into an event mask"
- "After an event selection, the cluster mask must be event-masked too, so that both have the same events"
---
## Why arrays?

An analysis is a chain of selections: keep the clusters that look like a shower, then keep the events that have such a cluster.
Instead of looping over events and clusters in Python, which is slow, we do every selection on whole arrays at once with **masks**:
arrays of True/False that say which entries to keep.

All the notebooks of this exercise use the same few techniques.
In this episode we learn them on a toy sample with small numbers, so that you can follow every step by hand.
They are then all you need to read the selection code in `lib/analysis.py`, which is used from the ABCD episode on.

> ## After following the instructions in the setup:
>
> Start a grid proxy in the EAF terminal (`voms-proxy-init --valid 192:00 -voms cms`, see [step 3 of the setup]({{ page.root }}{% link setup.md %}#grid-proxy-for-eos-access-eaf-terminal)).
> In JupyterLab, browse to `uscmswork/cmsdas/CMSSW_14_1_0_pre4/src/MDS_CMSDAS/scripts/` and open `coffea_arrays.ipynb` with the default Python 3 kernel.
{: .callout}

## Events with coffea

The ntuples are flat ROOT trees (`MuonSystem`). coffea's **NanoEvents** factory reads them as an array with one entry per event:

~~~
events = NanoEventsFactory.from_root(
    {config.DATA_FILE: "MuonSystem"},   # {file: tree}
    schemaclass=BaseSchema,             # flat ntuple: one field per branch
    entry_stop=5,                       # only the first 5 events
).events()
~~~
{: .language-python}

The reading is *lazy*: a branch is only read from the file the first time you use it.
That is why printing `events` shows `??` instead of numbers: nothing has been read yet. Use a branch (`events.met`), or
`ak.materialize(events[["runNum", "met"]])` for a few branches, to see the values.
In the other notebooks, `load_events(file)` from `lib/analysis.py` does exactly this call.

There are two kinds of branches:

| Branch | Example | Shape | Example values |
|---|---|---|---|
| event-level | `events.met` | one number per event | `[250, 180, 320]` |
| cluster-level | `events.cscRechitClusterSize` | a list per event, of variable length (`var`) | `[[160, 80], [], [90, 200, 60]]` |

Arrays like the second one are called *jagged*. The [awkward](https://awkward-array.org) library is made for them.
`ak.num(array)` gives the length of each list, here the number of clusters per event: `[2, 0, 3]`.

> ## Open a notebook
>
> Open `coffea_arrays.ipynb` and run Part 1 to look at the first 5 events of the data ntuple.
{: .checklist}

## Masking techniques

Part 2 of the notebook uses a toy sample of 3 events. Each event has a MET, a few clusters ($N_\text{hits}$, $\eta$, time, $\Delta\phi$ to the MET,
hits in ME1/1 and ME1/2) and a few jets ($p_T$). Below, each technique shows how the arrays change.

### 1. A comparison makes a mask

The mask has the same shape as the array: one True/False per event, or one per cluster.

~~~
met                       [250, 180, 320]
met > 200                 [True, False, True]

clusterNhits              [[160, 80], [], [90, 200, 60]]
clusterNhits > 100        [[True, False], [], [False, True, False]]
~~~
{: .output}

### 2. `abs()` on jagged arrays

The endcaps are on both sides of CMS: cuts on $\eta$ and $\Delta\phi$ use the absolute value. A signed cut lets $\eta = -2.3$ through.

~~~
clusterEta                [[1.2, -2.3], [], [0.9, -1.5, 1.8]]
clusterEta < 2      ✗     [[True, True], [], [True, True, True]]
abs(clusterEta) < 2 ✓     [[True, False], [], [True, True, True]]
~~~
{: .output}

### 3. Combining masks

`&` (and), `|` (or) and `~` (not) work element by element.
Put parentheses around each comparison: `&` is evaluated before `<`.
A long selection is built up step by step with `sel = sel & (...)`.

~~~
clusterTime               [[3.0, -20.0], [], [1.0, 8.0, -15.0]]
-5 < clusterTime < 12.5   [[True, False], [], [True, True, False]]
|eta| < 2 & in time       [[True, False], [], [True, True, False]]
clusterNME11 == 0         [[True, True], [], [True, True, False]]
clusterNME12 == 0         [[True, False], [], [True, True, True]]
cluster selection         [[True, False], [], [True, True, False]]
~~~
{: .output}

### 4. Applying a mask

`array[mask]` keeps the True entries.
An **event** mask removes events (3 → 2 events).
A **cluster** mask keeps all 3 events but removes clusters inside them.

~~~
met[met > 200]                     [250, 320]
clusterNhits[cluster selection]    [[160], [], [90, 200]]
~~~
{: .output}

### 5. Counting per event

`ak.sum(mask, axis=1)` counts the True entries inside each event. Comparing the count with a number gives an **event** mask.

~~~
cluster selection                  [[True, False], [], [True, True, False]]
ak.sum(..., axis=1)                [1, 0, 2]
ak.sum(..., axis=1) >= 1           [True, False, True]
~~~
{: .output}

> ## Exercise: event selection
>
> Compute the number of selected clusters and the number of jets with $p_T > 30$ GeV in each event.
> Then select the events with MET > 200 GeV, at least one jet and at least one selected cluster. Check your answer by hand.
>
> > ## Solution:
> > `n_cls = [1, 0, 2]`, `n_jet = [2, 1, 1]`, `sel_ev = [True, False, True]`
> {: .solution}
{: .challenge}

### 6. Keeping masks aligned

After the event selection there are 2 events, but the cluster mask still has 3.
Apply the same event mask to the cluster mask before using it:

~~~
sel_cls[sel_ev]                            [[True, False], [True, True, False]]
clusterNhits[sel_ev]                       [[160, 80], [90, 200, 60]]
clusterNhits[sel_ev][sel_cls[sel_ev]]      [[160], [90, 200]]
clusterNhits[sel_ev][sel_cls]              error: 2 events vs 3 events
~~~
{: .output}

> ## Discussion 2.1: why does the cluster mask need the event mask?
>
> In `lib/analysis.py` you will find `cls = ev[sel_ev]` followed by `sel_cls = sel_cls[sel_ev]`. What would go wrong without the second line?
>
> > ## Solution:
> > The cluster mask would still have one entry per *original* event. awkward refuses to apply it because the lengths differ (2 vs 3).
> > If the lengths happened to match, the clusters of one event would be selected with the mask of another event, silently giving wrong results.
> {: .solution}
{: .discussion}

### 7. The leading object

`ak.firsts` takes the first entry of each event, in the order the clusters are stored. Events without an entry get `None`.
The first cluster is not always the largest: `ak.argmax(..., keepdims=True)` gives the position of the largest.

~~~
selected clusterNhits      [[160], [], [90, 200]]
ak.firsts                  [160, None, 90]
largest                    [160, None, 200]
~~~
{: .output}

> ## Exercise: leading selected cluster
>
> For the selected events, compute $N_\text{hits}$ and $|\Delta\phi|$ of the first selected cluster. The answer has one entry per selected event and no `None`.
>
> > ## Solution:
> > `Nhits = [160, 90]`, `|dPhi| = [0.3, 1.5]`
> {: .solution}
{: .challenge}

### 8. From awkward to numpy

Histograms, fits and the ABCD counts use flat numpy arrays.
`ak.to_numpy` converts an array with one number per entry; remove the `None`s first (`ak.drop_none`, or the event selection).
`ak.flatten` puts all clusters of all events in one list.

~~~
ak.drop_none([160, None, 90])          [160, 90]
ak.flatten([[160], [], [90, 200]])     [160, 90, 200]
~~~
{: .output}

### 9. Masks on numpy arrays

The ABCD method splits the events with a cut on $N_\text{hits}$ and a cut on $|\Delta\phi|$.
In simulation every event has a weight, and the yield in a bin is the sum of the weights.

| | $\vert\Delta\phi\vert < 0.75$ | $\vert\Delta\phi\vert \geq 0.75$ |
|---|---|---|
| $N_\text{hits} \geq 130$ | A | B |
| $N_\text{hits} < 130$ | D | C |

~~~
nhits         [160, 90, 140, 60, 200]
dphi          [0.3, 0.2, 1.5, 2.0, 0.5]
hi = nhits >= 130          [True, False, True, False, True]
close = dphi < 0.75        [True, True, False, False, True]
A: hi & close              [True, False, False, False, True]
~~~
{: .output}

> ## Exercise: ABCD counts
>
> Count the events in A, B, C and D, and the sum of the weights `w = [0.5, 1.0, 2.0, 1.0, 0.5]` in each bin.
>
> > ## Solution:
> > A: 2 events (weight 1.0), B: 1 (2.0), C: 1 (1.0), D: 1 (1.0)
> {: .solution}
{: .challenge}

## Reading `lib/analysis.py`

At the end of the notebook, the techniques are put together in a small `toy_leading_cluster` function,
and the source of `lib/analysis.py` is printed next to it. The real selection is written the same way:

| Code in `lib/analysis.py` | Technique |
|---|---|
| `abs(ev.cscRechitClusterEta) < 2.0`, `ev.cscRechitClusterJetVetoPt < 10` | 1, 2 |
| `sel = sel & (...)`, the loop over `f"cscRechitClusterNRechitChamber{station}"` | 3 |
| `ak.sum(sel_cluster, axis=1) >= 1` | 5 |
| `cls = ev[sel_ev]`, `sel_cls = sel_cls[sel_ev]` | 4, 6 |
| `ak.firsts(cls[branch][sel_cls])` | 7 |
| `ak.to_numpy(...)`, `[passid]` | 8, 9 |
| `abcd_counts`: `w[hi & ~close].sum()` | 9 |

You will meet each of these cuts, and why they are there, in the analysis strategy episode.
The ABCD notebook prints this code again, with a walk-through of each cut.

> ## Exercise: back to the data
>
> Go back to the exercise at the end of Part 1: count the clusters with more than 100 rechits in each of the 5 data events.
{: .challenge}

{% include links.md %}
