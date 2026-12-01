---
title: "coffea and arrays"
teaching: 15
exercises: 45
questions:
- "How are the events loaded with coffea?"
- "How do we select clusters and events without looping over them?"
objectives:
- "Open an ntuple with coffea and tell event-level from cluster-level (jagged) arrays"
- "Read an awkward array as a tree: event, object (and pair)"
- "Build cluster and event selections with masks, and keep them aligned"
- "Go from a selection to one number per event (the leading cluster) and to numpy"
- "Run the same selection on a signal sample and plot a weighted histogram with hist and mplhep"
keypoints:
- "coffea loads a flat ntuple as an array of events; a branch is an event-level (flat) or object-level (jagged) array"
- "A selection is a mask: a comparison gives True/False with the same shape as the array, and array[mask] keeps the True entries"
- "ak.sum(mask, axis=1) turns a cluster mask into a count per event, and so into an event mask"
- "After an event selection, the cluster mask must be event-masked too, so that both have the same events"
- "An event weight is a cross-section weight (constant for a sample) times corrections (different for each event); a yield is a sum of weights"
---
## The goal: one histogram

**The goal of this episode is one histogram:** the number of hits of the leading cluster in signal events,
for events with MET > 200 GeV and a cluster with more than 70 hits.

The details of this selection, and the tools to write it, are explored step by step below:

| Part of the notebook | Concept | Used for |
|---|---|---|
| 1 | loading events with coffea; event-level and cluster-level (jagged) arrays | reading the signal file |
| 2 | awkward arrays as a tree; masks, techniques 1-7 | the cluster and event selection, the leading cluster |
| 2 | techniques 8 (preparing to fill a histogram) and 9 (event weights) | filling the histogram |
| 3 | the same selection on the signal sample; `hist` and `mplhep` | the histogram |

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
weight         [1000, 1000, 1000]                   # event-level, see technique 9
clusterNhits   [[160, 80], [], [90, 200, 60]]       # cluster-level
clusterEta     [[1.2, -2.3], [], [0.9, -1.5, 1.8]]  # cluster-level
~~~
{: .output}

### What is an awkward array?

An awkward array is a tree. The **first index is the event**, the **second index is the object** in that event (here a cluster):

~~~
toy.clusterNhits                        index                     value
│
├── event 0                             toy.clusterNhits[0]       [160, 80]
│   ├── cluster 0 : 160                 toy.clusterNhits[0][0]    160
│   └── cluster 1 :  80                 toy.clusterNhits[0][1]    80
├── event 1 : no clusters               toy.clusterNhits[1]       []
└── event 2                             toy.clusterNhits[2]       [90, 200, 60]
    ├── cluster 0 :  90                 toy.clusterNhits[2][0]    90
    ├── cluster 1 : 200                 toy.clusterNhits[2][1]    200
    └── cluster 2 :  60                 toy.clusterNhits[2][2]    60
~~~
{: .output}

An event-level array (`met`, `weight`) has only the first index.
A **third index** appears for **pairs of objects**; it is shown [at the end of the episode](#one-more-index-pairs-of-objects).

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

The **cluster selection** used from here on, in plain English: *keep the clusters with $|\eta| < 2$ and more than 70 rechits.*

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
> The event selection, in plain English: *keep the events with MET > 200 GeV and at least one selected cluster* (a cluster with $|\eta| < 2$ and more than 70 rechits).
> Compute the number of selected clusters in each event (`n_cls`), and the event mask (`sel_ev`).
>
> > ## Solution:
> > `n_cls = [1, 0, 2]`, `sel_ev = [True, False, True]`
> {: .solution}
{: .challenge}

### 6. Keeping masks aligned

We now have two masks, in plain English:
- `sel_cls` (cluster mask): *this cluster has $|\eta| < 2$ and more than 70 rechits*, for all 3 events;
- `sel_ev` (event mask): *this event has MET > 200 GeV and at least one such cluster*.

After the event selection there are 2 events, but the cluster mask still has 3.
Apply the same event mask to the cluster mask before using it.
> ## ⚠️ Important: why `sel_ev` needs `n_cls >= 1`
>
> **The cluster mask removes clusters, not events** (technique 4).
> Without `n_cls >= 1`, an event with MET > 200 GeV but no selected cluster would be kept, with an empty list of clusters,
> and its leading cluster would be `None`. The event selection must say explicitly "at least one selected cluster".
{: .callout}

`clusterNhits[sel_ev][sel_cls[sel_ev]]` reads: *in the selected events, the $N_\text{hits}$ of the selected clusters.*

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
> In plain English: *for each selected event, the $N_\text{hits}$ and $|\eta|$ of the first selected cluster.*
> For the selected events, compute $N_\text{hits}$ and $|\eta|$ of the first selected cluster. The answer has one entry per selected event and no `None`.
>
> > ## Solution:
> > `Nhits = [160, 90]`, `|eta| = [1.2, 0.9]`
> {: .solution}
{: .challenge}

### 8. Preparing to fill a histogram

Histograms (and fits, and event counts) are filled from flat numpy arrays: one number per entry.
`ak.to_numpy` converts an array with one number per entry; remove the `None`s first (`ak.drop_none`, or the event selection).
`ak.flatten` puts all clusters of all events in one list (to histogram every cluster, not only the leading one).

~~~
ak.drop_none([160, None, 90])          [160, 90]
ak.flatten([[160], [], [90, 200]])     [160, 90, 200]
~~~
{: .output}

### 9. Event weights

A simulated sample does not have the same number of events as the data. Each simulated event gets a **weight**: the number of real events it stands for.
- **Cross section** (constant for a sample): with cross section $\sigma$, integrated luminosity $L$ and $N_\text{gen}$ generated events,
  every event has the weight $w = \sigma L / N_\text{gen}$, so that the sum of the weights is the expected number of events, $\sigma L$.
- **Corrections** (different for each event): the simulation does not describe the data perfectly, e.g. the number of pileup collisions
  or the MET trigger efficiency. Each correction is a factor that depends on the event and multiplies the weight
  (in the real ntuples, e.g. `pileupWeight` and `metSF`; the full analysis uses them in later episodes).

The toy uses the cross-section weight only: $\sigma = 20$ fb, $L = 150$ fb$^{-1}$ and $N_\text{gen} = 3$, so $w = 1000$ for every event.
The number of events passing a cut is the **sum of the weights**, `w[mask].sum()`, and a histogram is filled with `weight=w`.
The weights are event-level, so they get the same event selection as the clusters. Numpy masks work like the awkward ones.

~~~
leading Nhits      [160, 90]
weight[sel_ev]     [1000, 1000]
Nhits >= 130       [True, False]
~~~
{: .output}

> ## Exercise: weighted counts
>
> Compute the weighted number of selected events, and the weighted number of selected events with a leading cluster with $N_\text{hits} \geq 130$.
>
> > ## Solution:
> > 2000 events selected, 1000 of them with $N_\text{hits} \geq 130$
> {: .solution}
{: .challenge}

## From a selection to a histogram

In Part 3 of the notebook, **the selection you built on the toy** runs on the full signal simulation sample ($H \to SS$, $m_S = 40$ GeV, $c\tau = 1$ m).
The code is the same line by line; only the branch names change:

| toy | ntuple |
|---|---|
| `met` | `met` |
| `clusterNhits` | `cscRechitClusterSize` |
| `clusterEta` | `cscRechitClusterEta` |
| `weight` | `weight` |

> ## ⚠️ Remember: the cluster mask removes clusters, not events
>
> The event selection needs `n_cls >= 1`. In the signal sample many events have MET > 200 GeV but no selected cluster;
> the notebook counts them. Without `n_cls >= 1` they would be kept, with a `None` leading cluster.
{: .callout}

As in the toy, only the cross-section weight is used: `weight` is normalized to 137 fb$^{-1}$ with BR($H \to SS$) = 1.
The result, the end product of the episode, is a weighted histogram of the leading-cluster $N_\text{hits}$, made with [hist](https://hist.readthedocs.io)
and plotted with [mplhep](https://mplhep.readthedocs.io):

~~~
h = hist.Hist(
    hist.axis.Regular(50, 0, 1000, name="nhits", label=r"Leading cluster $N_\text{hits}$"),
    storage=hist.storage.Weight(),
)
h.fill(nhits=nhits, weight=w)
hep.histplot(h, ax=ax, yerr=True, histtype="step")
~~~
{: .language-python}

The real analysis has more cuts on the clusters and on the events (you will see why in the analysis strategy episode),
but every one of them is written with the techniques 1-9. From the ABCD episode on, the full selection lives in `lib/analysis.py`,
and the ABCD notebook shows its code with a table of which technique each line uses.

## One more index: pairs of objects

Some quantities belong to two objects, e.g. the distance in $\eta$ between two clusters, or between a cluster and a jet.
`ak.combinations(array, 2)` builds all pairs of objects in each event; the position inside the pair is a third index:

~~~
pairs = ak.combinations(toy.clusterEta, 2)
│
├── event 0                       pairs[0]          one pair
│   └── pair 0 : (1.2, -2.3)      pairs[0][0]
│       ├── [0] :  1.2            eta1              ← third index
│       └── [1] : -2.3            eta2              |eta1 - eta2| = 3.5
├── event 1 : no pairs            pairs[1]          []
└── event 2                       pairs[2]          three pairs
    ├── pair 0 : (0.9, -1.5)                        |eta1 - eta2| = 2.4
    ├── pair 1 : (0.9,  1.8)                        |eta1 - eta2| = 0.9
    └── pair 2 : (-1.5, 1.8)                        |eta1 - eta2| = 3.3
~~~
{: .output}

`eta1, eta2 = ak.unzip(pairs)` splits the pairs into their first and second members:

~~~
eta1      [[1.2], [], [0.9, 0.9, -1.5]]
eta2      [[-2.3], [], [-1.5, 1.8, 1.8]]
|eta1 - eta2|   [[3.5], [], [2.4, 0.9, 3.3]]
~~~
{: .output}

A pair quantity is then computed from them like any other array, e.g. the $\eta$ distance between the two clusters, `abs(eta1 - eta2)`.
You rarely build pairs by hand: there are helper functions for object pairs, `ak.combinations` (inside one collection) and
`ak.cartesian` (across two collections, e.g. cluster–jet) in awkward, and `a.delta_r(b)` and `a.nearest(b)` in coffea for objects with four-vectors.
In this exercise the ntuples already contain the pair quantities we need (e.g. `cscRechitClusterJetVetoPt`, from cluster–jet pairs),
so there is no exercise on pairs.

{% include links.md %}
