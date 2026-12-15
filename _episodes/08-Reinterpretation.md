---
title: "Reinterpretation: heavy neutral leptons"
teaching: 15
exercises: 150
questions:
- "Can the MDS search, designed for H → SS, say anything about a different long-lived particle?"
- "What did CMS publish to make this possible, and what do we have to add ourselves?"
- "Would a search with a different trigger do better?"
objectives:
- "Use the HEPData efficiency maps and cut-based ID of the MDS search on a new model"
- "Compute the probability that a long-lived particle decays in a detector region, for any lifetime, from one simulated sample"
- "Turn a signal yield into an excluded region in the (mass, coupling) plane"
- "Judge the limitations of a recast and see where a dedicated search would pay off"
keypoints:
- "Reinterpretation (recasting) reuses a published search for a new model, using public efficiency maps instead of the full CMS simulation"
- "The maps cover the cluster reconstruction and ID; the rest of the selection (MET, jet veto, timing, Δφ) must be applied to the new model at generator level"
- "Integrating the decay probability over the detector regions lets one sample per mass cover every lifetime and coupling"
- "The excluded region is a tongue: too small a coupling gives too few, too long-lived particles; too large a coupling makes them decay before the muon system"
- "For HNLs from W decays the MET trigger, not the detector, limits the sensitivity: a search triggered on the prompt electron could do better"
---

So far we have used the MDS search for one model, $h \to SS$ with $S \to b\bar b$. A search costs years of work, and its result
should be useful for other models too. Re-using a published search for a new model is called **reinterpretation**, or
**recasting**. It is usually done by people outside the collaboration, with no access to the CMS simulation or data. For this, CMS
published on [HEPData](https://www.hepdata.net/record/ins1883075):
* **cluster efficiency maps**: the probability to reconstruct a cluster that passes the selection, as a function of the hadronic and
  electromagnetic energy of the LLP decay products, for two decay regions of the endcap muon system;
* a parametrized **cut-based cluster ID**;
* instructions on which parts of the selection are *not* included in the maps.

In this episode we repeat part of a real recast, [arXiv:2210.17446](https://arxiv.org/abs/2210.17446), where theorists used these
maps to constrain **heavy neutral leptons** (HNLs).

## The model: heavy neutral leptons

An HNL $N$ is a neutral fermion that mixes with the Standard Model neutrinos with a strength $\vert V_{\ell N}\vert^2$ (we take electron
mixing only, $\vert V_{eN}\vert^2$). It is produced in W decays, $pp \to W \to eN$, and decays through an off-shell W or Z to
$e\,q\bar q'$, $\nu\,q\bar q$, $\nu\,\ell\ell$ or $\nu\nu\nu$.

<img src="{{ page.root }}/fig/hnl_feynman.svg" alt="Feynman diagram: pp to W to e N, with a displaced N decay through an off-shell W" style="width: 700px;"/>

Both the production and the decay go through the mixing:
* the cross section is proportional to $\vert V_{eN}\vert^2$;
* the width is too, so the proper decay length $c\tau = \hbar c/\Gamma$ is proportional to $1/\vert V_{eN}\vert^2$ (roughly $c\tau \propto 1/(\vert V_{eN}\vert^2 m_N^5)$).

For masses of a few GeV and small mixings, HNLs from W decays are very boosted ($\beta\gamma \sim 100$) and can fly several metres
before decaying, into the muon system. Their decay products are invisible to the calorimeters, so the event has large MET, just like
our $h \to SS$ signal.

> ## Pre-generated samples
>
> We provide one Delphes sample per HNL mass, $m_N$ = 1-4 GeV, made with MadGraph 5, Pythia 8 and Delphes using the CMS card that
> contains the MDS maps. The kinematics do not depend on the mixing, so one sample per mass is enough: we rescale the cross section and
> $c\tau$ for any $\vert V_{eN}\vert^2$. No CMS full simulation is used, as in a real recast.
>
> How the samples were made is shown at the end of the notebook (`scripts/reinterpretation/gen_hnl_delphes.sh`), but you do not
> need to run it.
{: .callout}

> ## Open a notebook
>
> Open the notebook `reinterpretation.ipynb`. Every step ends with a number you can compare with the reference yields in
> `data/reinterpretation/reference/` (one cutflow and one table of signal yield vs $\vert V_{eN}\vert^2$ per mass).
{: .checklist}

## Part 1: lifetime and cross section

The notebook starts with the cross section and width of each sample. You compute $c\tau$ and rescale both quantities to another
mixing.

> ## Question 8.1
>
> The endcap muon system is 4-11 m from the interaction point. For each HNL mass, which mixings give a mean lab-frame decay length
> $\beta\gamma c\tau$ between 1 and 10 m? How does this range move with the mass?
{: .challenge}

> ## Solution 8.1
>
> With $\beta\gamma = p/m_N$ and $c\tau \propto 1/(\vert V\vert^2 m_N^5)$, the lab decay length scales as $1/(\vert V\vert^2 m_N^6)$. Doubling the
> mass moves the band down by a factor of about 64. Light HNLs reach the muon system even for tiny mixings because they are so boosted.
{: .solution}

## Part 2: what CMS made public

The maps are given in two decay regions:
* region A: $391 < r < 695.5$ cm, $400 < \vert z\vert < 671$ cm, between the calorimeters and the first muon station;
* region B: $671 < \vert z\vert < 1100$ cm, $r < 695.5$ cm, $\vert\eta\vert < 2$, inside the endcap muon stations.

The notebook reads the HEPData tables and plots them, and walks you through the cut-based ID: the cluster $\vert\eta\vert$ cut depends on the
average station of the hits and on whether the hits are in more than one station.

> ## Discussion 8.1
>
> What do we need to know about each HNL to use these maps? Which parts of the analysis selection are *not* in the maps?
{: .discussion}

## Part 3: what the model gives

The Delphes card stores the generator-level HNL (`llp` branch) with its direction, velocity $\beta$, and the hadronic and EM energy of
its decay products, defined as in the maps: $\pi^0$, $e$, $\gamma$ count as EM; everything else except neutrinos and muons is
hadronic.

> ## Several copies per event
>
> Pythia keeps a copy of the HNL at each step of the event history, and Delphes stores all of them. Only the last copy has the final
> momentum. Picking the right copy is part of the exercise.
{: .callout}

> ## Question 8.2
>
> About a third of the HNLs have no hadronic energy at all. Which decays are these? Can they make a cluster?
{: .challenge}

## Part 4: event selection

The maps start from events that passed the rest of the analysis selection, which we apply to the Delphes events ourselves:
MET ≥ 200 GeV, the HNL within $\vert\Delta\phi\vert < 0.75$ of the MET, and no jet within $\Delta R < 0.4$ of the HNL.
You will make a cutflow in expected events for 137 fb$^{-1}$ and compare it with the reference.

## Part 5: where the HNL decays

Instead of using the decay position of each simulated HNL, we compute the **probability** that it decays in region A or B. An HNL with
mean lab decay length $\lambda = \beta\gamma c\tau$ decays between path lengths $L_1$ and $L_2$ along its flight direction with
probability

$$P = e^{-L_1/\lambda} - e^{-L_2/\lambda}.$$

You will compute $L_1$ and $L_2$ for region B from the region boundaries and the HNL direction, including the cluster time window
(a slow particle arrives late). Then each piece of decay path is weighted by the map efficiency and the cut-based ID.

> ## Discussion 8.2
>
> In the $h \to SS$ episodes we changed the lifetime by reweighting events. Here we integrate the decay probability instead.
> Why does this let one sample cover every lifetime? Would it still work if the MET depended on where the HNL decays?
{: .discussion}

## Part 6: from yield to limit

Changing the mixing changes both the cross section ($\propto \vert V_{eN}\vert^2$) and the decay length ($\propto 1/\vert V_{eN}\vert^2$). You compute the
expected signal yield $N_{sig}$ as a function of $\vert V_{eN}\vert^2$ and compare it with the 95% CL upper limit on the signal in the signal
region, $s_{95} = 6.89$ events (3 events observed, $2 \pm 1$ expected background; the same counting CL$_s$ as in the Limits episode).

> ## Question 8.3
>
> Why does $N_{sig}$ fall at both small and large mixing?
{: .challenge}

> ## Solution 8.3
>
> At small mixing the HNL is rarely produced and almost always decays far beyond the detector, so $N_{sig} \propto \vert V\vert^4$. At large mixing
> it decays before it reaches the muon system and the decay probability falls exponentially. The yield peaks where $\beta\gamma c\tau$ is a
> few metres.
{: .solution}

Repeating this for every mass gives the excluded region in the $(m_N, \vert V_{eN}\vert^2)$ plane. Between the simulated masses the notebook
interpolates at a fixed lab decay length, where the yield changes smoothly with the mass.

> ## Discussion 8.3
>
> Where does the excluded region end in mass, and why? Compare with Fig. 2 (right) of arXiv:2210.17446. The paper multiplies the
> leading-order yield by 2.6 (NNLO cross section and W $p_T$ spectrum): how much does this factor matter?
{: .discussion}

## Part 7: could we do better?

The MDS search triggers on MET, but $W \to eN$ always has a prompt electron.

> ## Discussion 8.4
>
> Compare the number of signal events with a single electron of $p_T > 30$ GeV with the number passing MET ≥ 200 GeV.
> What would a dedicated search, triggered on the electron and looking for a cluster in the muon system, gain? Which new backgrounds
> would it face, and what would it need that the published maps do not provide?
{: .discussion}

## Part 8: limitations

> ## Discussion 8.5
>
> A recast is an approximation. Rank these by how much they could change the result:
> * the maps were made and validated with $h \to SS$ (LLP masses 7-55 GeV), while HNL decays give fewer, softer particles;
> * cuts outside the maps are applied with Delphes objects (Delphes jets start at 20 GeV, the analysis vetoes jets above 10 GeV);
> * the normalization: leading order times 2.6;
> * Majorana HNL with one mixing at a time, and no HNLs from $B$ and $D$ meson decays;
> * the MET trigger efficiency taken as a step at 200 GeV.
{: .discussion}

{% include links.md %}
