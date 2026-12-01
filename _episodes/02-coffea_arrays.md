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
- "Apply a selection to data and plot the result with hist and mplhep"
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

Part 2 of the notebook uses a toy sample of 3 events with only two cluster variables:

~~~
met            [250, 180, 320]                      # event-level, GeV
weight         [0.5, 1.0, 2.0]                      # event-level
clusterNhits   [[160, 80], [], [90, 200, 60]]       # cluster-level
clusterEta     [[1.2, -2.3], [], [0.9, -1.5, 1.8]]  # cluster-level
~~~
{: .output}

Below, each technique shows how the arrays change.

### 1. A comparison makes a mask

The mask has the same shape as the array: one True/False per event, or one per cluster.

~~~
met > 200                 [True, False, True]
clusterNhits > 100        [[True, False], [], [False, True, False]]
~~~
{: .output}

### 2. `abs()` on jagged arrays

The endcaps are on both sides of CMS: cuts on $\eta$ use the absolute value. A signed cut lets $\eta = -2.3$ through.

~~~
clusterEta < 2      ✗     [[True, True], [], [True, True, True]]
abs(clusterEta) < 2 ✓     [[True, False], [], [True, True, True]]
~~~
{: .output}

### 3. Combining masks

`&` (and), `|` (or) and `~` (not) work element by element.
Put parentheses around each comparison: `&` is evaluated before `<`.
A long selection is built up step by step with `sel = sel & (...)`, and a branch can be picked by name, `toy["clusterNhits"]`.

~~~
|eta| < 2                 [[True, False], [], [True, True, True]]
clusterNhits > 70         [[True, True], [], [True, True, False]]
cluster selection (&)     [[True, False], [], [True, True, False]]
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

> ## Exercise: event selection
>
> Compute the number of selected clusters in each event, and select the events with MET > 200 GeV and at least one selected cluster.
>
> > ## Solution:
> > `n_cls = [1, 0, 2]`, `sel_ev = [True, False, True]`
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
> What would go wrong if we used `sel_cls` directly on the selected events?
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
> For the selected events, compute $N_\text{hits}$ and $|\eta|$ of the first selected cluster. The answer has one entry per selected event and no `None`.
>
> > ## Solution:
> > `Nhits = [160, 90]`, `|eta| = [1.2, 0.9]`
> {: .solution}
{: .challenge}

### 8. From awkward to numpy

Histograms, fits and event counts use flat numpy arrays.
`ak.to_numpy` converts an array with one number per entry; remove the `None`s first (`ak.drop_none`, or the event selection).
`ak.flatten` puts all clusters of all events in one list.

~~~
ak.drop_none([160, None, 90])          [160, 90]
ak.flatten([[160], [], [90, 200]])     [160, 90, 200]
~~~
{: .output}

### 9. Masks on numpy arrays

Numpy masks work the same way on flat arrays.
In simulation every event has a weight, and the number of events passing a cut is the sum of the weights, `w[mask].sum()`.
The weights are event-level, so they get the same event selection as the clusters.

~~~
leading Nhits      [160, 90]
weight[sel_ev]     [0.5, 2.0]
Nhits >= 130       [True, False]
~~~
{: .output}

> ## Exercise: weighted counts
>
> Compute the weighted number of selected events, the weighted number with a leading cluster with $N_\text{hits} \geq 130$, and the fraction.
>
> > ## Solution:
> > 2.5 events, 0.5 events with $N_\text{hits} \geq 130$, a fraction of 0.2
> {: .solution}
{: .challenge}

## From toy to data: a histogram

In Part 3 of the notebook, the same selection is applied to 200,000 data events: clusters with $|\eta| < 2$ and $N_\text{hits} > 70$,
in events with MET > 200 GeV. The result is a histogram of the leading-cluster $N_\text{hits}$, made with
[hist](https://hist.readthedocs.io) and plotted with [mplhep](https://mplhep.readthedocs.io):

~~~
h = hist.Hist(hist.axis.Regular(50, 0, 1000, name="nhits", label=r"Leading cluster $N_\text{hits}$"))
h.fill(nhits=nhits)
hep.histplot(h, ax=ax, yerr=True, histtype="errorbar")
~~~
{: .language-python}

> ## Exercise: select the data
>
> Write the cluster mask, the event mask and the numpy array `nhits` of the leading selected cluster, using the branches
> `cscRechitClusterSize`, `cscRechitClusterEta` and `met`. Then look at the histogram: how steeply does the background fall with $N_\text{hits}$?
{: .challenge}

The real analysis has more cuts on the clusters and on the events (you will see why in the analysis strategy episode),
but every one of them is written with the techniques 1-9. From the ABCD episode on, the full selection lives in `lib/analysis.py`,
and the ABCD notebook shows its code with a table of which technique each line uses.

{% include links.md %}
