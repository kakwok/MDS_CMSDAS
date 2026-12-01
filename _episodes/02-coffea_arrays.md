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
- "ak.sum(mask, axis=1) turns a cluster mask into a count per event, and so into an event mask: the cluster mask removes clusters, not events"
- "After an event selection, the cluster mask must be event-masked too, so that both have the same events"
- "An event weight is a cross-section weight (constant for a sample) times corrections (different for each event); a yield is a sum of weights"
---
## The goal: one histogram

**The goal of this episode is one histogram:** the number of hits of the leading cluster in signal events,
for events with MET > 200 GeV and a cluster with more than 70 hits.

## Why arrays?

An analysis is a chain of selections: keep the clusters that look like a shower, then keep the events that have such a cluster.
Instead of looping over events and clusters in Python, which is slow, we do every selection on whole arrays at once with **masks**:
arrays of True/False that say which entries to keep.

All the notebooks of this exercise use the same few techniques.
In this episode we learn them on a toy sample with small numbers, so that you can follow every step by hand.
They are then all you need to read the selection code in `lib/analysis.py`, which is used from the ABCD episode on.

> ## Open the notebook
>
> Start a grid proxy in the EAF terminal (`voms-proxy-init --valid 192:00 -voms cms`, see [step 3 of the setup]({{ page.root }}{% link setup.md %}#grid-proxy-for-eos-access-eaf-terminal)).
> In JupyterLab, browse to `uscmswork/cmsdas/CMSSW_14_1_0_pre4/src/MDS_CMSDAS/scripts/` and open `coffea_arrays.ipynb` with the default Python 3 kernel.
> The whole episode is in the notebook: read it top to bottom and do the exercises as you meet them.
{: .checklist}

## What is in the notebook

| Part | Concept | Used for |
|---|---|---|
| 1 | loading events with coffea; event-level and cluster-level (jagged) arrays | reading the signal file |
| 2 | awkward arrays as a tree; masking techniques 1-7 | the cluster and event selection, the leading cluster |
| 2 | techniques 8 (preparing to fill a histogram) and 9 (event weights) | filling the histogram |
| 3 | the same selection on the signal sample; `hist` and `mplhep` | the histogram |
| end | pairs of objects (a third index) | later analyses |

The nine masking techniques of Part 2 are referred to by number in the later episodes:
1. a comparison makes a mask; 2. `abs()` on jagged arrays; 3. combining masks; 4. applying a mask; 5. counting per event;
6. keeping masks aligned; 7. the leading object; 8. preparing to fill a histogram; 9. event weights.

{% include links.md %}
