# Testing retrocausal signalling claims: post-selected closed timelike curves, crosstalk-aware no-signalling tests, and a pre-registered commit–reveal protocol

**Andrey Sapunov**

*Preprint, version 0.5. Simulation study with one exploratory hardware run and reanalyses of public Planck, NIST Bell-test and quantum-switch data.*

## Abstract

Could a receiver record a bit that predicts a bit drawn later, in its own timelike future, by a quantum random number generator? Established physics says no. We ask what would have to fail for the answer to be yes, and build tools to test such claims. We survey three routes (a breakdown of no-signalling within quantum theory, closed timelike curves, and indefinite causal order) and, for the first, collect the experimental bounds on nonlinear evolution, third-order interference, quantum non-equilibrium and finite-speed influences: nothing has been detected, and the remaining gaps are open only to dedicated precision experiments. We then provide simulation and analysis tools. A grandfather-paradox family of circuits, known from earlier work, separates the post-selected (P-CTC) and Deutsch (D-CTC) models for the control qubit, and we simulate it with and without noise. A no-signalling test on a Bell pair includes an explicit model of setting-dependent crosstalk and a distance control. A commit–trigger–reveal protocol with a pre-registered one-sided Fisher exact test is validated against null data, a forward leak through the trigger, matched source biases, selectively invalidated attempts and malformed records, and we quantify the false-positive inflation caused by optional stopping. A first, pre-registered run on a 156-qubit IBM Heron processor reproduces the P-CTC curve ($P(1) = 0.019$ at full paradox strength, against 0) and finds no setting-dependent shift of Bob's marginal on adjacent or distant qubit pairs ($|z| \le 1.1$). On public data from the NIST 2015 loophole-free Bell test, a pre-registered test finds no association between a detector click and the quantum random setting drawn 10 µs later. An on-chip test cannot probe communication with the past, and simulating a post-selected loop sends nothing backwards. We report no retrocausal effect.

## 1. Introduction

The claim that information can be received from the future recurs in physics and outside it. Inside physics it appears as a respectable question about closed timelike curves, nonlinear extensions of quantum mechanics and indefinite causal structure. Outside physics it appears as reports of anomalous anticipation, of which the best known recent example is Bem's series of experiments [28]; three attempts to replicate one of its paradigms failed [29]. The two literatures rarely meet.

This paper is an attempt to write that statement down and to prepare the tools to test it. The operational question is narrow. A receiver records a bit $g$. Later, at an event in the receiver's timelike future, a sender draws a bit $b$ from a quantum random number generator (QRNG). Can $g$ be correlated with $b$? A correlation alone would not settle the matter, because the later bit could depend on the earlier guess through ordinary forward influence or a common cause. An experiment has to exclude both before a correlation means anything.

Known physics says no. The no-signalling theorem [1] shows that no local operation on one part of an entangled system changes the statistics of another part, so entanglement cannot carry the message. Relativistic causality excludes the other obvious channel: a superluminal signal runs backwards in coordinate time in some inertial frame, and if such signals could be sent in every frame, two of them could be combined into a message to the sender's own past. The thermodynamic arrow is not a separate prohibition, but it explains why records exist of the past and not of the future: a record is a low-entropy correlation with an earlier state, and its formation relies on the same boundary condition that gives the second law its direction. A retrocausal signal would have to get around the first two and run against the third.

We do not argue that these pillars are likely to fall. We ask where a failure could come from, and what experiment could tell a real failure from an instrumental or statistical artefact. A positive result would far more probably be a mistake than a discovery, so most of the effort belongs in the controls.

The paper has two parts. Section 3 surveys the routes by which retrocausal signalling could arise and names the principal obstacle on each. Sections 4 and 5 describe three tools and their validation: a family of circuits on which the two standard quantum models of a closed timelike curve disagree; a no-signalling test with an explicit crosstalk model; and a commit, trigger and reveal protocol with a pre-registered association test that scores every scheduled attempt and refuses data that do not match the schedule. A Monte Carlo estimate of the false-positive inflation caused by optional stopping motivates the fixed-$N$ design.

Almost everything here is simulation. The exception is one small exploratory run of the P-CTC and no-signalling circuits on IBM hardware (Section 5.5), whose interpretation was fixed in advance. No anomalous effect is reported.

### Related work

Each of the three tools has a close precedent. Rybotycki, Białecki, Batle and Bednorz [37] tested no-signalling on IBM Quantum devices with very large samples and reported statistically significant violations, which they argue cannot be explained by simple ZZ crosstalk; what produces them remains under discussion. Their result is the strongest reason to treat crosstalk as the central systematic of any on-chip no-signalling test, and it motivates the layout control of Section 4.2. Post-selected CTC protocols have been run on cloud superconducting and trapped-ion hardware by Huang and co-workers [38], who use them to decode scrambled quantum information rather than to compare CTC models. The grandfather family of Section 4.1 goes back to Lloyd and co-workers [23], who tuned a rotation on the loop qubit continuously, measured the post-selection success probability photonically as a function of the angle, and contrasted the Deutsch and post-selected models at the full flip. Devin [41] added a control qubit and derived the projected control state, from which the closed forms of Section 4.1 follow. Our use of the family is narrower: a side-by-side comparison of the P-CTC and D-CTC predictions for the control qubit over the whole sweep, and a simulation of the three-qubit circuit that can serve as a reproducible benchmark. On the methodological side, the Transparent Psi Project [39] ran a multi-laboratory, fully pre-registered replication of one of Bem's experiments, designed jointly by proponents and sceptics, and found a hit rate of 49.89% against a chance level of 50%. A follow-up with the same procedures [40] found an exploratory deviation in the opposite direction, confirmed it once ($p = 0.013$, $N = 127{,}000$) and failed to reproduce it in a third, larger study ($N = 217{,}800$); its authors judged a statistical or methodological artefact more plausible than an anomalous effect. That sequence is a concrete argument for the 5σ threshold used here. The protocol of Section 4.3 differs from these designs in two respects: the causal order of guess and draw is fixed by a physical trigger rather than by timestamps, and the test is for association between guess and bit rather than for a hit rate above one half. Its commit and reveal steps are the standard commitment primitive of Blum's coin flipping by telephone [42] and are not a contribution of this paper.

## 2. Background

### 2.1 No-signalling and what it assumes

Let Alice and Bob share a state $\rho_{AB}$. If Alice applies any quantum channel with Kraus operators $\{K_i\}$ to her subsystem, Bob's reduced state is

$$\rho_B' = \mathrm{Tr}_A\Big[\sum_i (K_i \otimes I)\,\rho_{AB}\,(K_i^\dagger \otimes I)\Big] = \mathrm{Tr}_A[\rho_{AB}] = \rho_B ,$$

because $\sum_i K_i^\dagger K_i = I$ and the partial trace is cyclic on $A$. Bob's statistics therefore carry no information about Alice's choice. This is the argument of Ghirardi, Rimini and Weber [1]. It establishes that a remote marginal is invariant under local operations. It says nothing about correlations produced by a common cause or by ordinary influence along timelike paths, which an experiment must exclude separately.

The derivation uses three ingredients: linear evolution of the density operator, the Born rule for outcome probabilities, and a tensor-product structure in which Alice's operations act trivially on Bob. Each has been examined as a possible point of failure. Weinberg's nonlinear generalisation of quantum mechanics [2] was shown by Gisin [3] and Polchinski [4] to permit superluminal communication, and precision spectroscopy bounds nonlinear terms of this type tightly [5]. A departure from the Born rule would generically appear as higher-order interference, measured by the Sorkin parameter [6], which a three-slit experiment bounded at about $10^{-2}$ of the two-path interference terms [7]. Turning a Born-rule violation into a signalling channel would further require a model of how the violation extends to composite systems. Valentini showed that in pilot-wave theory an ensemble out of quantum equilibrium could be used to signal [8]. We return to these in Section 3.

### 2.2 Closed timelike curves in general relativity

General relativity admits solutions with closed timelike curves (CTCs). The case most often discussed is the traversable-wormhole time machine of Morris, Thorne and Yurtsever [9], in which a relative time shift between the two mouths of a wormhole turns it into a path to the past. In that construction, holding the wormhole open requires matter that violates the averaged null energy condition; the requirements of other constructions differ. Quantum fields can violate pointwise energy conditions, but quantum inequalities restrict the magnitude and duration of the violation and place strong constraints on macroscopic traversable geometries [10].

Kim and Thorne [11] found that the renormalised stress-energy of a quantum field diverges as a chronology horizon forms, but argued that quantum-gravity effects might cut the divergence off before it destroys the wormhole. Hawking [12] drew the opposite conclusion and proposed that the laws of physics prevent CTCs from appearing. Kay, Radzikowski and Wald [34] later showed that the two-point function of a quantum field cannot be well behaved (Hadamard) at certain points of a compactly generated Cauchy horizon, which sharpens the problem but leaves the semiclassical back-reaction unresolved. Chronology protection is a conjecture. It has not been proved, and its status depends on a theory of quantum gravity that does not yet exist.

Traversable wormholes have since been constructed in controlled settings [13, 14]. In the construction of [13] the wormhole connects two asymptotically anti-de Sitter boundaries that have no exterior connection at all; in the four-dimensional construction of [14] the passage through the wormhole takes longer than the path outside. Neither yields a time machine. In 2022 an experiment described as traversable wormhole dynamics on a quantum processor was reported [26]; it was a simulation of a holographic model, and its interpretation drew a critique [27]. It is not evidence about spacetime wormholes.

Two further points matter for the operational question. A wormhole time machine cannot deliver a message to a time before the machine was built, because the CTCs exist only to the future of the chronology horizon. And for the classical systems that have been studied in wormhole spacetimes, such as billiard balls, self-consistent evolutions were found for all the initial data examined [15], an observation usually generalised as the Novikov self-consistency principle. Consistency removes paradoxes; it does not remove the signalling.

### 2.3 Quantum models of closed timelike curves

Two quantum models of a CTC are in common use. Both describe a chronology-respecting (CR) system that interacts through a unitary $U$ with a system that traverses the curve.

In Deutsch's model (D-CTC) [22], the CTC system is assigned a state $\tau$ that must be a fixed point of the loop,

$$\tau = \mathrm{Tr}_{\mathrm{CR}}\big[U(\rho \otimes \tau)U^\dagger\big],$$

and the CR output is $\mathrm{Tr}_{\mathrm{CTC}}[U(\rho\otimes\tau)U^\dagger]$. A fixed point always exists. It need not be unique, and Deutsch proposed taking the one of maximum entropy.

In the post-selected model (P-CTC) of Lloyd and co-workers [23], the CTC is represented by teleportation through a maximally entangled pair, with the final Bell measurement post-selected on the outcome that needs no correction. The CR system then evolves under the operator

$$C = \frac{1}{d}\,\mathrm{Tr}_{\mathrm{CTC}}[U],$$

followed by renormalisation, where $d$ is the dimension of the CTC system. Histories for which $C|\psi\rangle = 0$ are forbidden, and the normalised output $C\rho C^\dagger/\mathrm{Tr}(C\rho C^\dagger)$ is defined only when the success probability is positive. The same paper reports a photonic test of the model's consistency condition.

Both models are nonlinear in the input state, which is why neither is ruled out by the argument of Section 2.1 and why both have unusual computational power: computation with D-CTCs is equivalent to PSPACE [24]. D-CTCs have been simulated photonically [25], and P-CTC protocols have been run on cloud quantum processors [38]. A simulation of either model in the laboratory reproduces the model's input-output statistics with resources that respect ordinary causality. In the P-CTC case the resource is post-selection, and this point is central to what follows.

### 2.4 Indefinite causal order

Quantum theory allows the order of two operations to be controlled by a quantum system. In the quantum switch [16], a control qubit in superposition determines whether $A$ acts before $B$ or $B$ before $A$; a photonic implementation was reported by Procopio and co-workers [17]. The process-matrix framework of Oreshkov, Costa and Brukner [18] generalises this. It assumes that quantum mechanics holds locally in each laboratory and makes no assumption about a global causal order. It admits correlations that are incompatible with any definite order, yet by construction no party can signal to its own past. The quantum switch itself is causally non-separable but cannot violate causal inequalities [35]. With a further party who shares entanglement with the control and is causally separated from the others, its correlations can violate a Bell-like causal inequality [68], and a photonic experiment has reported such a violation [69]; Section 5.7 checks the public data of that experiment. The repository includes a small numerical model of the switch (`src/retrosignal/switch.py`): with one use of each of two operations it decides with certainty whether they commute or anticommute, which no fixed order of single uses achieves [66], while a gate-model simulation of it needs each operation twice. Indefinite causal order is therefore not, as far as is known, a retrocausal channel. It is relevant because a quantum theory of gravity may be expected to make causal structure dynamical. Proposals to detect gravity-mediated entanglement [19, 20] probe whether gravity can mediate entanglement, which is a different and weaker property.

## 3. Where a loophole could live

For the receiver's bit to predict the sender's later bit, at least one of the assumptions in Section 2 has to fail. We group the possibilities into three routes and one excluded case. Diagram 1 summarises them.

```mermaid
flowchart TD
    Q["Can a recorded bit predict a later QRNG bit?"]
    A["Route A: no-signalling breakdown"]
    B["Route B: CTC in general relativity"]
    C["Route C: indefinite causal order"]
    X["Cauchy horizon of a rotating black hole (excluded)"]
    Q -->|"needs nonlinearity, Born-rule violation or quantum non-equilibrium; bounded by experiment; gives faster-than-light, not past-directed, signals if a preferred frame exists"| A
    Q -->|"needs averaged-null-energy violation; chronology protection conjectured; no access to times before construction"| B
    Q -->|"known processes do not signal to one's own past; regime experimentally inaccessible"| C
    Q -->|"nothing returns; horizon unstable to mass inflation"| X
```

**Diagram 1.** Routes by which the standard negative answer could fail, with the principal obstacle on each edge.

**Route A: breakdown of no-signalling inside quantum theory.** Nonlinear evolution [2–4], a violation of the Born rule [6] or quantum non-equilibrium [8] would each make the nonlocality of entangled states usable for signalling. The first two are bounded by experiment [5, 7] and no non-equilibrium ensemble has been observed. There is a caveat even if one of them failed. Theories of this kind typically come with a preferred foliation of spacetime, in which case the signalling is faster than light with respect to the preferred frame and does not run into the past. Turning it into a message to one's own past requires the further assumption that no such foliation exists.

**Route B: closed timelike curves in general relativity.** This is the only route on which known theory contains past-directed causal curves at all. The obstacles are those of Section 2.2: sustained violation of the averaged null energy condition [9, 10], the behaviour of quantum fields at the chronology horizon [11] and the conjecture built on it [12]. A machine of this kind cannot reach times before it was switched on, so it has no bearing on any experiment that can be run today.

**Route C: quantum gravity and indefinite causal order.** If causal structure is itself quantum, the notion of "later" in our operational question may lose its meaning in some regime. The frameworks that exist [16, 18] do not provide signalling to one's own past, and the regime is far from experimental reach; the nearest proposals [19, 20] test whether gravity can entangle, which is a much weaker statement.

**Excluded: the inner horizon of a rotating black hole.** In the idealised extended Kerr geometry an observer can reach an event whose causal past contains an entire exterior worldline of infinite proper duration [36]. The result assumes an ideal inner horizon, which is expected to be unstable to mass inflation [21], and it supplies no return channel to the exterior. It is not a channel to anyone's past.

None of the routes is closed by a theorem that covers all conceivable physics. All are constrained, and Route B is the only one that offers past-directed signalling without additional assumptions.

### 3.1 How wide the gap on Route A is

Route A is the only one on which present-day experiments bite, so we collected its bounds (Figure 1; the tables, with the provenance of every number, are in `docs/bounds.md`). Nonlinearity of Weinberg's type was bounded around 1990 at $2\times10^{-27}$ to $1.6\times10^{-26}$ of the binding energy per nucleon [5, 45–47]. A more recent framework built from retarded expectation values [48], whose causality has been both questioned and defended [62, 63], has been bounded by field-readout, trapped-ion and radio-frequency-circuit experiments; the tightest bound on its electromagnetic coefficient is $|\varepsilon| \lesssim 1.2\times10^{-12}$ [49–51]. The two families measure different quantities and cannot be put on one scale. Third-order interference tests departures from the Born rule that would produce a nonzero three-path term. The most precise result is $\kappa_3 = (0.0 \pm 3.1)\times10^{-5}$ with classical light [52]; with single photons it is $\kappa = (3.96 \pm 5.23)\times10^{-4}$ [53]. Standard quantum mechanics itself predicts a contribution of order $10^{-6}$ from non-classical paths in a slit geometry, normalised to the central intensity [54]. For quantum non-equilibrium there is one illustrative cosmological bound and one statistically inconclusive hint, and no claimed detection [55, 56]. We re-examined that hint on Planck 2018 data (`docs/phase3.md`). With temperature alone, a jump deficit of the form used in [56] improves $\chi^2$ by $\Gamma = 5.7$ at $1/k_c \approx 310$ Mpc (against 6.8 on Planck 2015 [56]) and the one-parameter quantum-relaxation form by $\Gamma = 4.1$. With low-$\ell$ and high-$\ell$ polarisation added, $\Gamma$ falls to 3.3 and 1.1, together with the fitted $\tau$; the significance of these values has not been calibrated, and the fits fix the background cosmology. A simplified forecast on mock data indicates that Planck's low-$\ell$ EE can barely distinguish such a deficit from a shift in $\tau$ (a quadratic distance of at most 0.3 for our fiducial cases), whereas a cosmic-variance-limited measurement such as LiteBIRD would reach about 5 for the jump form; we record that forecast in the repository. For preferred frames moving at about $10^{-3}c$ relative to Earth, experiments report lower bounds above $10^4c$ on the speed of an influence that would produce Bell correlations [57, 58, 64]; with open loopholes, [59] obtains about $5\times10^6c$ when the frame velocity makes an angle of 18° to 162° with Earth's rotation axis. Finite-speed models that reproduce the quantum predictions for measurements connected by the influence permit superluminal signalling in a four-party configuration [60].

![Bounds on Route A](../figures/fig7_bounds.png)

**Figure 1.** Experimental bounds on Route A, on separate axes because the quantities differ. (a) Weinberg-type nonlinearity, as a fraction of the binding energy per nucleon. (b) Causal nonlinearity in the Kaplan–Rajendran framework. (c) Sorkin parameter shown as $|\kappa| + 2\sigma$ from the published estimates, a rough 95% upper limit for comparison; normalisations and uncertainty conventions differ between papers. (d) Lower bounds on the speed of a preferred-frame influence.

No component of Route A is excluded, and none has been detected. The remaining gaps are measurable, by dedicated precision experiments. We have no demonstrated cloud-processor protocol with the sensitivity and control of systematic errors needed to improve on the optical measurements: the only superconducting-qubit test we found states no numerical bound [65], and in NMR, gate errors near $10^{-3}$ were estimated to contribute $\kappa \sim 10^{-4}$ [61]. Even a positive result would not by itself be a message from the future: the tested nonlinear framework is argued to be causal, and if every leg of a relay respects one preferred time ordering, as for instantaneous pilot-wave influences along a leaf of the foliation, no relay reaches the sender's timelike past. Under the stop rule we set ourselves, Route A is therefore closed for this project and left to those experiments.

## 4. Methods

### 4.1 P-CTC and D-CTC on a grandfather family

The construction of this section is not new. Lloyd and co-workers [23] applied a continuously tunable rotation to the loop qubit alone, measured the post-selection success probability as its angle ran from 0 to $\pi$, and contrasted the Deutsch and post-selected models at the full flip. Devin [41] added a control qubit that conditions the rotation in the post-selected construction and derived the projected control state. What we add is the comparison of the two models for the control qubit over the whole sweep, and a simulation of the circuit with and without device noise. We use a two-qubit interaction with one free parameter. The CR qubit is a quantum coin prepared as $R_y(\theta)|0\rangle$; $\theta = \pi/2$ gives a fair coin. The coin controls a rotation $R_x(\varphi)$ on the CTC qubit:

$$U(\varphi) = |0\rangle\langle 0| \otimes I + |1\rangle\langle 1| \otimes R_x(\varphi).$$

At $\varphi = \pi$ the rotation is a bit flip up to a phase, and the circuit is the grandfather paradox: when the coin reads 1, the bit sent back negates itself. Intermediate $\varphi$ interpolates between no paradox and the full one, and we refer to $\varphi$ as the paradox strength.

Since $\mathrm{Tr}[R_x(\varphi)] = 2\cos(\varphi/2)$, the P-CTC operator of Section 2.3 is

$$C = |0\rangle\langle 0| + \cos(\varphi/2)\,|1\rangle\langle 1| .$$

Applied to the coin state this gives the post-selection success probability and the conditional coin statistics in closed form, as in Devin [41] (his Eqs. 201–205, with rotation angle $\zeta = \varphi/2$ and control amplitudes $\alpha = \cos(\theta/2)$, $\beta = \sin(\theta/2)$):

$$p_{\mathrm{succ}} = \cos^2(\theta/2) + \cos^2(\varphi/2)\,\sin^2(\theta/2),$$

$$P(\mathrm{coin}=1 \mid \mathrm{success}) = \frac{\cos^2(\varphi/2)\,\sin^2(\theta/2)}{p_{\mathrm{succ}}} .$$

At $\theta = \pi/2$ and $\varphi = \pi$ these give $P(1) = 0$ and $p_{\mathrm{succ}} = 1/2$. The nominally fair coin always reads 0 in the runs that are kept, and half the runs are discarded.

For the D-CTC model we compute the fixed point numerically as the Cesàro average of the iterated loop map started from the maximally mixed state. In general this does not select the maximum-entropy fixed point, but the loop channel of this family is unital, so $I/2$ is an exact fixed point of maximum entropy and the iteration returns it. Because the coin acts only as a control, its $Z$ populations are moreover conserved for every fixed point. The D-CTC model therefore leaves the coin at $P(1) = \sin^2(\theta/2)$, that is $1/2$ for the fair coin, for every $\varphi$. The two models therefore make different predictions for the same circuit. For the fair coin the difference grows with $\varphi$ and is largest at $\varphi = \pi$.

The P-CTC is implemented as a three-qubit circuit (Figure 3): a Bell pair is prepared on the CTC qubit and an ancilla, the controlled rotation acts from the coin onto the CTC qubit, and a Bell measurement on the CTC qubit and ancilla closes the loop. Runs are kept when the Bell measurement returns 00. We run the circuit with Qiskit Aer [33] in two configurations: noiseless, and with the calibrated noise model of a 127-qubit IBM Eagle processor snapshot (`FakeSherbrooke`, distributed with `qiskit-ibm-runtime`). Each of nine values of $\varphi$ between 0 and $\pi$ is run with 20,000 shots at $\theta = \pi/2$.

### 4.2 No-signalling test with a crosstalk model

Alice and Bob share $|\Phi^+\rangle = (|00\rangle + |11\rangle)/\sqrt{2}$. Alice measures in the $Z$ basis (setting $a=0$) or the $X$ basis (setting $a=1$). Bob always measures $Z$. Quantum mechanics predicts $P(b=1\mid a) = 1/2$ for both settings. We check the underlying statement, that Bob's reduced state is $I/2$ for any operation by Alice, numerically for 50 Haar-random unitaries on Alice's qubit.

On hardware the two qubits share a chip, control lines and a readout chain, and the pulse that implements Alice's basis change can disturb Bob's qubit. A setting-dependent disturbance of this kind produces a setting-dependent marginal, which is precisely the signature of signalling. On a chip that signature cannot be read as anything more exotic. Alice's and Bob's qubits are millimetres apart and are measured within microseconds of each other, while light crosses that distance in picoseconds, so the two measurements are timelike-separated and an ordinary physical influence between them is always available. The test therefore checks whether the device behaves as the model of isolated qubits predicts; it says nothing about nonlocal, let alone retrocausal, signalling. Excluding ordinary influence would require spacelike-separated measurements, as in loophole-free Bell tests. We model two mechanisms of such influence.

The first is amplitude damping of strength $\gamma$ on Bob's qubit, applied only when $a = 1$. It moves Bob's marginal from $1/2$ to $(1-\gamma)/2$, a shift of $\Delta = \gamma/2$.

The second is a symmetric readout flip on Bob with a probability that depends on Alice's setting. This one is invisible as long as Bob's true marginal is exactly $1/2$, because a symmetric flip maps a uniform distribution to itself. It shows up only in combination with something that first moves the marginal. A null result in this test therefore does not certify the readout chain.

The test statistic is the two-proportion $z$ for $P(b=1\mid a=1) - P(b=1\mid a=0)$ with pooled variance. For a marginal shift $\Delta$ around $p$, the number of runs per setting at which the expected $z$ reaches a value $z_0$ is

$$n = 2p(1-p)\,(z_0/\Delta)^2 .$$

The Bell-pair circuit is run on both simulator configurations with 100,000 shots per setting. Separately, the crosstalk model is sampled directly: for each value of $\gamma$ and each sample size we draw 400 simulated experiments and record the median $|z|$.

That crosstalk on these devices depends on distance is established. Murali and co-workers [44] characterised it on IBM processors with simultaneous randomized benchmarking [43] and found it significant mainly between gates one coupling apart. We use that result as a diagnostic for the no-signalling test. For hardware runs, `scripts/run_ibm.py` compares an adjacent qubit pair with a pair five couplings apart that is joined by an explicit chain of SWAP gates. Both settings of a pair share one layout, shot blocks of all four circuits are submitted in random order, the setting-by-layout interaction is reported with its uncertainty, and the measured physical qubits are checked after transpilation. The check is necessary: in a dry run without it, routing had moved the measurements of a nominally distant pair onto neighbouring qubits.

### 4.3 The retro-signal protocol

The protocol has six steps (Diagram 2). Steps 1 and 5, a hash commitment followed by its opening, are the commit-and-reveal primitive introduced by Blum [42]. The parts specific to this protocol are the physical trigger that fixes the causal order, the association test, and the rule for invalid attempts.

1. The receiver records a guess $g \in \{0,1\}$ and publishes the commitment $h = \text{SHA-256}(\text{salt}\,\Vert\,g)$ with a fresh random salt.
2. At a pre-scheduled time the receiver emits a content-free trigger, travelling at or below the speed of light. Neither its content nor its timing may depend on the guess.
3. The sender draws the QRNG bit $b$ only after the trigger has arrived.
4. The sender publishes $b$.
5. The receiver reveals $(\mathrm{salt}, g)$, and anyone can check it against $h$.
6. Guess and bit are tested for positive association with a one-sided Fisher exact test on the $2\times2$ table of $(g, b)$.

```mermaid
sequenceDiagram
    participant R as Receiver
    participant T as Trigger line
    participant S as Sender / QRNG
    participant L as Public ledger
    R->>L: commit hash SHA-256(salt ‖ guess)
    R->>T: emit content-free trigger at scheduled time
    T->>S: trigger arrives (at or below c)
    S->>S: draw QRNG bit
    S->>L: publish bit
    R->>L: reveal salt and guess
    L->>L: verify commitment and event order, score hit or miss
```

**Diagram 2.** One trial of the protocol. The sender's draw is causally downstream of the trigger, and the trigger is downstream of the commitment.

The trigger is what fixes the causal order. The draw is in the causal future of the trigger's arrival, which is in the causal future of its emission, which follows the commitment on the receiver's worldline. The draw therefore lies in the timelike future of the commitment in every inertial frame, and this holds without any appeal to synchronised clocks. Designs that rely on timestamps to establish that one event preceded another inherit every error in the timing chain. This one does not.

The trigger is, however, also a channel from the receiver to the sender. If its content or timing depended on the guess, or if the sender's apparatus could otherwise sense the receiver's state, the QRNG output could depend on the guess by ordinary forward influence, and guess and bit would be correlated with nothing travelling to the past. The same holds for any common cause. The trigger must therefore be content-free and pre-scheduled, and the two stations isolated from each other apart from it. The leak injected in our validation is modelled as exactly this forward influence.

The protocol is agnostic about how the receiver arrives at the guess. Whatever device or procedure is claimed to have access to the future bit takes the receiver's place; the commitment prevents the guess from being altered afterwards, and the trigger prevents the bit from existing beforehand.

Everything that affects the analysis is fixed in a pre-registration record whose hash is published before data are taken: the number $N$ of scheduled attempts, the threshold (5σ, one-sided), the test, and the stopping rule, which is fixed $N$ with no interim looks. Every scheduled attempt is scored. Attempts with a commitment that fails verification, events in the wrong order or a failed QRNG health check are counted as invalid and imputed as misses, split between the two kinds of miss in whichever way maximises the p-value. A fixed imputation rule is not safe: with independent data and exactly half hits, an analyst who invalidates only one kind of miss can shift the margins so that an even split of the imputed misses yields a one-sided Fisher p-value of about $10^{-11}$. Taking the worst case over all completions removes that degree of freedom. If the set of attempt indices differs from the schedule, the analysis raises an error and returns no result. Dropping invalid attempts instead would let an analyst discard misses.

The test is for association rather than for a hit rate above 1/2. If the QRNG and the receiver's guesses were both biased toward the same value, the hit rate would exceed 1/2 with guess and bit independent. The Fisher test conditions on the margins and is immune to this. For fair margins the two formulations coincide, and we use the hit-rate form for design calculations: for a hit rate of $1/2 + \varepsilon$ the expected $z$ after $N$ trials is $2\varepsilon\sqrt{N}$, so $(5/2\varepsilon)^2$ trials give about 50% power at the 5σ threshold and $((5 + 0.84)/2\varepsilon)^2$ give 80%. Power is computed in the normal approximation; a final design should use the exact critical count.

The pipeline is validated in simulation by five checks. Campaigns generated under the null are not significant. A forward leak through the trigger (QRNG output replaced by the guess often enough to give a hit rate of $1/2 + 0.05$, $N = 5000$, expected $z \approx 7$) is detected. Matched biases of $0.1$ in both the guesses and the QRNG ($N = 40{,}000$) push a naive hit-rate test beyond 5σ while the association test stays non-significant. Marking every miss of a null campaign invalid, or only the misses of one kind, does not produce a significant result, and the worst-case imputation agrees with a brute-force search over all completions. Altered reveals, out-of-order events and attempt sets that differ from the schedule are rejected.

These checks exercise the scoring on synthetic event lists. They do not test a physical campaign, which also needs an authenticated, timestamped log of every scheduled attempt, including QRNG health flags and the publication of each bit before the corresponding reveal.

### 4.4 Software and reproducibility

The exact models are written in Python with NumPy and SciPy. The circuits use Qiskit 2.x and Qiskit Aer [33]. All random seeds are fixed, including the simulator and transpiler seeds. Running `python scripts/make_figures.py` regenerates every figure and every number in `results/results.json`; the values quoted in Sections 5.1 to 5.4 are taken from that file, and those of Section 5.5 from the saved hardware run in `results/hardware/`. The package has 86 unit tests, which cover the closed forms of Section 4.1 against the numerical models, the no-signalling property, the crosstalk model, the SWAP-chain circuit, the quantum switch, the protocol checks listed above, and the analyses of Sections 5.6 and 5.7 on synthetic data. `scripts/run_ibm.py --fake` runs the hardware job locally on the same noise model through Qiskit Runtime's sampler interface.

## 5. Results

### 5.1 P-CTC and D-CTC predictions

![P-CTC and D-CTC predictions for the grandfather family](../figures/fig1_pctc_vs_dctc.png)

**Figure 2.** (a) Probability that the fair coin reads 1, conditioned on a consistent loop, as a function of paradox strength $\varphi$: exact P-CTC and D-CTC predictions, and the P-CTC circuit on the noiseless simulator and under the IBM noise model. (b) Post-selection success probability for the same runs.

![Circuit for the post-selected CTC](../figures/fig2_pctc_circuit.png)

**Figure 3.** The three-qubit P-CTC circuit at $\theta = \pi/2$, $\varphi = \pi$. The qubit `cr` is the chronology-respecting coin, `ctc` is the qubit sent around the loop and `anc` is its Bell partner. Runs are kept when both `bell` bits read 0.

The noiseless circuit follows the closed form at every $\varphi$ (Figure 2). At $\varphi = \pi$ it gives $P(1) = 0.000$ with $p_{\mathrm{succ}} = 0.500$. Under the noise model the same point gives $P(1) = 0.048$ and $p_{\mathrm{succ}} = 0.476$. This is also where the noisy $P(1)$ departs most from theory; the largest absolute deviation over the nine values of $\varphi$ is 0.048. The direction is as expected: when the ideal conditional probability is zero, any gate or readout error that lets a wrong run through the post-selection can only raise it. The success probability under noise lies below the ideal curve at small $\varphi$, where the ideal value is 1 and errors in the Bell measurement can only remove runs.

The D-CTC prediction is $P(1) = 0.5$ for all $\varphi$. For the fair coin the gap between the two predictions reaches its maximum over this sweep at $\varphi = \pi$, where P-CTC gives 0 and D-CTC gives $1/2$. An experiment that realised a physical CTC with this interaction could distinguish the models there. No such experiment is available. What the circuit realises is the P-CTC statistics by post-selection.

Before post-selection the coin's marginal is $1/2$ for every $\varphi$, as no-signalling requires. The correlation appears only in the subset of runs selected by an outcome obtained after the interaction. Nothing recorded before the Bell measurement carries information about later choices, and the half of the data discarded at $\varphi = \pi$ is the price of the appearance that it does.

### 5.2 No-signalling and crosstalk

![No-signalling test with injected crosstalk](../figures/fig3_nosignal_crosstalk.png)

**Figure 4.** (a) Median $|z|$ over 400 simulated experiments as a function of runs per setting, for no crosstalk and for amplitude-damping crosstalk of strength $\gamma = 10^{-3}$ and $10^{-2}$. Dashed lines show the expected scaling; the horizontal line marks 5σ. (b) Bob's marginal $P(b=1)$ with ±1 standard error for both of Alice's settings, on the noiseless simulator and under the IBM noise model, with 100,000 shots per setting.

On the noiseless simulator Bob's marginal is 0.4985 when Alice measures $Z$ and 0.4988 when she measures $X$, giving $z = 0.12$. Under the IBM noise model the values are 0.4994 and 0.4971, giving $z = -1.02$. Neither is significant, and both are consistent with no dependence on Alice's setting.

The noise-model result needs a qualification. The vendor noise model contains no correlated crosstalk between Alice's control pulse and Bob's qubit, so it cannot produce the artefact this test is designed to catch. Real hardware can: significant violations of no-signalling have been reported on IBM devices [37]. The comparison of an adjacent pair with a distant one applies the known distance dependence of crosstalk [43, 44] as a diagnostic, with the setting-by-layout interaction as the test statistic. A genuine failure of no-signalling has no reason to depend on where the two qubits sit on the chip, so a nonzero interaction indicates that an apparent violation depends on the device. It does not by itself isolate the cause: the distant layout adds a chain of SWAP gates, so the two layouts differ in circuit depth and accumulated gate error as well as in distance.

The injected-crosstalk simulation shows how the artefact would look (Figure 4a). With $\Delta = \gamma/2$ and $p = 1/2$, the runs per setting for an expected $z$ of 5 are $5\times10^{5}$ for $\gamma = 10^{-2}$, $5\times10^{7}$ for $\gamma = 10^{-3}$ and $5\times10^{9}$ for $\gamma = 10^{-4}$. Below these sample sizes the crosstalk is hidden in shot noise and the test passes. Above them a perfectly ordinary instrumental effect crosses a discovery threshold. A no-signalling test on a single chip is therefore only as good as its independent characterisation of crosstalk, and a small experiment that finds no violation has not shown that a large one would not.

### 5.3 Protocol validation and design numbers

![Power and trials per bit for the protocol](../figures/fig4_protocol_power.png)

**Figure 5.** (a) Probability that a pre-registered one-sided 5σ test is passed, as a function of the true hit-rate excess $\varepsilon$, for $N = 10^4$, $10^6$ and $10^8$ trials. (b) Trials needed for 50% power (expected $z$ of 5) and for 80% power as a function of $\varepsilon$, with the number of trials collected in one second and in one year at 1 GHz.

The five validation checks of Section 4.3 pass. In the matched-bias campaign the naive hit-rate test exceeds 5σ (hit rate 0.52) while the Fisher test is not significant, which is the reason the protocol tests association.

The one-sided 5σ threshold corresponds to $p = 2.87\times10^{-7}$. At $\varepsilon = 10^{-3}$, $6.25\times10^{6}$ trials give 50% power and $8.53\times10^{6}$ give 80%. At $\varepsilon = 10^{-6}$ and $10^{-9}$ the 50% figures are $6.25\times10^{12}$ and $6.25\times10^{18}$; the last is about 200 years of continuous operation at 1 GHz. At $N = 10^{6}$ the power is 0.0013 for $\varepsilon = 10^{-3}$, 0.50 for $\varepsilon = 2.5\times10^{-3}$ and effectively 1 for $\varepsilon = 5\times10^{-3}$ (Figure 5a). The transition from undetectable to certain occupies about a factor of five in $\varepsilon$, so a campaign of given size probes a sharply defined effect size and little below it.

### 5.4 Optional stopping

![False-positive inflation from optional stopping](../figures/fig5_optional_stopping.png)

**Figure 6.** Ratio of the realised false-positive rate to the nominal rate when null data are inspected at $k$ equally spaced interim looks and the experiment stops at the first crossing, for nominal thresholds of $p = 0.05$ and $p = 1.35\times10^{-3}$.

We simulated 40,000 campaigns of 2,000 fair coin flips each, with no effect of any kind. An analyst inspects the running $z$ at $k$ equally spaced points and stops the first time it exceeds the threshold. Table 1 gives the fraction of campaigns that are declared significant.

**Table 1.** False-positive rate under optional stopping on null data.

| Looks $k$ | 1 | 2 | 5 | 10 | 20 | 50 | 100 |
|---|---|---|---|---|---|---|---|
| Nominal $p = 0.05$ (1.645σ) | 0.050 | 0.078 | 0.133 | 0.169 | 0.214 | 0.261 | 0.311 |
| Nominal $p = 1.35\times10^{-3}$ (3σ) | 0.0012 | 0.0026 | 0.0051 | 0.0067 | 0.0102 | 0.0130 | 0.0184 |

The statistic is the normal score $z = (\text{hits} - n/2)/(\sqrt{n}/2)$, and the last look is the final analysis. With a single look the simulated rates agree with the nominal ones. With 100 looks, a nominal 5% test rejects the null in 31% of campaigns and a nominal 3σ test does so at about 13.6 times its stated rate; the Monte Carlo standard errors at 100 looks are 0.0023 and 0.0007. Repeated exact binomial tests would need their own calibration because of discreteness, which matters most at the earliest looks. The inflation is relatively worse at the stricter threshold. The effect has been understood since at least Armitage, McPherson and Rowe [31], and Simmons, Nelson and Simonsohn [30] showed how it combines with other undisclosed analytic choices to make almost any result obtainable. It is one plausible contributor to reports of anomalous anticipation that later fail to replicate [28, 29]. This is the reason the protocol fixes $N$ in advance and refuses to score a campaign of any other length.

### 5.5 First hardware run

Before any job was submitted, the decision plan for reading a hardware result (`docs/hardware.md`, §6: thresholds, the table of outcomes and the follow-up checks) and the run parameters (20,000 shots per circuit, ten interleaved blocks for the no-signalling circuits) were committed to the public repository (commit `5719eb2`; SHA-256 of the plan file `89a79f85…a5e1`). The run used `ibm_marrakesh`, a 156-qubit IBM Heron processor, on 30 November 2026. Exactly two jobs were submitted, one for the P-CTC sweep and one for the no-signalling circuits, and both completed; together they used 74 s of processor time. The raw counts, measured physical qubits, block order and a calibration snapshot for the qubits involved are stored in `results/hardware/`, and Figure 7 is produced from them by `scripts/plot_hardware.py`.

![Hardware run](../figures/fig6_hardware.png)

**Figure 7.** Hardware run on `ibm_marrakesh`. (a) Probability that the fair coin reads 1 in the runs kept by post-selection, for the nine values of $\varphi$, with binomial standard errors, against the exact P-CTC and D-CTC predictions. (b) Difference in Bob's marginal between Alice's two settings, with 95% intervals, for an adjacent pair and for a pair five couplings apart; the labels give the physical qubits actually measured.

**P-CTC sweep.** The circuit ran on physical qubits 0, 1 and 2. The conditional coin statistics follow the P-CTC curve over the whole sweep (Figure 7a). At $\varphi = \pi$ the coin reads 1 in 1.9% of the kept runs, against 0 in theory and 4.8% under the noise model of Section 5.1; the largest absolute deviation from theory over the sweep is 0.019. The post-selection success probability lies 1 to 5 percentage points below the ideal values, for example 0.964 instead of 1 at $\varphi = 0$ and 0.487 instead of 0.5 at $\varphi = \pi$, as expected from errors in the Bell measurement. As in simulation, the hardware reproduces the model by discarding runs, and the coin's marginal before post-selection carries no information about the loop.

**No-signalling test.** The adjacent pair was measured on qubits 27 and 28; the distant pair on qubits 85 and 102, at the two ends of a five-coupling path, as the post-transpilation check confirmed. With 20,000 shots per setting, the difference $P(b{=}1\mid X) - P(b{=}1\mid Z)$ is $+0.0020 \pm 0.0050$ for the adjacent pair ($z = +0.41$; 95% interval $[-0.008, +0.012]$) and $+0.0055 \pm 0.0050$ for the distant pair ($z = +1.10$; $[-0.004, +0.015]$). The setting-by-layout interaction is $z = -0.49$. No statistic approaches the pre-registered threshold of $|z| = 5$, which is the first row of the decision plan: the device is consistent with a pair of isolated qubits at this sample size, and a setting-dependent shift larger than about 1.2 to 1.5 percentage points is excluded at 95%. Bob's marginal on the distant pair is about 0.48 for both settings rather than 0.50, consistent with relaxation along the SWAP chain; it does not depend on Alice's setting and so does not enter the test.

This sensitivity is modest. The violations reported in [37] were resolved with samples several orders of magnitude larger, so the present run neither confirms nor contradicts them. Its value is that the full chain, from pre-registered plan to verified physical layout to published raw data, now works on real hardware.

### 5.6 A future-bit test on the NIST loophole-free Bell data

The protocol of Section 4.3 needs a receiver's record and a later quantum random bit. Public data that contain both exist: the NIST 2015 loophole-free Bell test [67] records, for every trial at 100 kHz, each station's quantum-random setting and its detector clicks. We reproduced the published outcome table of that experiment exactly from the processed data (all 16 cells of the five-pulse table of [67]) and then pre-registered and ran a test of whether a click at trial $n$ is associated with the setting drawn at trial $n+1$, 10 µs later, at the same station or at the other one 185 m away (`docs/nist.md`). The test is a Cochran–Mantel–Haenszel test stratified by the current settings and by 10-s time blocks, so that the outcome's dependence on its own setting and slow drifts cannot produce a spurious association.

Over $1.03\times10^9$ trials in six runs no association appears: the four pooled statistics have $|z| \le 1.1$, and for each station pair the 95% interval for the pooled adjusted click-probability difference lies within $\pm4\times10^{-6}$. At the observed click rates of about $4.4\times10^{-4}$ per trial this is about 1% in relative terms, equivalent under balanced settings to roughly 0.2 percentage points in the next-setting probability among trials with a click. Across 308 five-pulse per-run statistics (other lags and runs) the largest $|z|$ is 3.2, and across 16 pooled checks with other windows or with flagged syncs excluded it is 1.4. A naive hit-rate test on the same data "predicts" Alice's next setting in every run, by up to $z = 167$ in a run with a known generator bias, which is the failure mode the association test was designed to avoid. Conditioning on current settings and 10-s blocks adjusts for between-block drift, and because the later setting is in the timelike future of the click, the intervals constrain the net lag-one association including any net forward influence; they are bounds for this apparatus, not a statement about retrocausality in general.

### 5.7 No-signalling in published quantum-switch data

The Bell-like causal inequality of van der Lugt, Barrett and Chiribella (VBC) [68] involves Alice 1 and Alice 2, who act inside a quantum switch, Charlie, who is in the causal future of both, and Bob, who measures a system entangled with the control and is spacelike-separated from the other three. With settings $x_1, x_2, y, z$ and outcomes $a_1, a_2, b, c$, a sum of three probabilities is at most 7/4 under definite causal order, relativistic causality and free choice of settings. Qu and co-workers report 1.809 in a photonic switch [69] and published the conditional probabilities for all 16 settings [70]. The separation implies two families of constraints that the published tables can be checked against: Bob's distribution $P(b \mid y)$ must not depend on $(x_1, x_2, z)$ (two tests, one per $y$), and the joint distribution of $(a_1, a_2, c)$ at fixed $(x_1, x_2, z)$ must not depend on $y$ (eight tests). We pre-registered Pearson $\chi^2$ homogeneity tests with a Bonferroni threshold of $p < 0.005$ (`docs/qu_switch.md`). Raw counts are not public; we inferred about 6,400 events per setting from the photon-counting standard deviations, which match the binomial form to 0.2%.

Bob's statistics pass ($p = 0.51$ and $0.19$). Three of the eight tests in the other direction are flagged ($p \approx 10^{-5}$, none at 5σ), and the family as a whole is in excess (total $\chi^2 = 178$ for 56 degrees of freedom). Halving the inferred counts removes every individual flag, but the combined discrepancy persists ($\chi^2 = 88.5$ for 56 degrees of freedom, $p = 0.0037$), so the tables recorded at Bob's two settings differ by more than the published uncertainties allow. In a post-hoc analysis, standardised differences are more dispersed in the rare outcomes that the ideal switch suppresses (2.0 against 1.2 for the main outcomes), and no single party's marginal follows Bob's setting (largest $|z| = 2.6$ among 24 comparisons). Using the largest total-variation distance over the 16 settings, the nearest tables that satisfy both families of constraints are at 0.0127, comparable to the median of 0.0115 for 50 tables resampled from one such nearest table, and every table at that distance has a VBC value of at least 1.784, above 7/4. The aggregate tables do not identify the cause of the discrepancy, and this calculation does not constrain larger setting-dependent biases; but the reported violation survives every minimum-distance correction that enforces no-signalling between Bob and the other parties.

## 6. Discussion

The analysis and the simulations show three things. On a simple circuit family the P-CTC and D-CTC models assign different statistics to the control qubit. This is an analytic comparison that rests on known results [23, 41], and the simulation does not test it, since no simulation here realises a D-CTC. What the simulation shows is that a three-qubit post-selected circuit reproduces the P-CTC statistics, with a largest deviation in $P(1)$ of 0.048 under the noise model. The same circuit on a real processor follows the P-CTC curve to within 0.019. A no-signalling test passes on both simulators and on a first hardware run at the one-percent level, and it would be failed by an instrumental effect of plausible size at sample sizes that are easily reached. An analysis pipeline for a trigger-ordered prediction experiment behaves correctly on null data, on data with a known forward leak, on independent but biased sources, on selectively invalidated attempts and on malformed data.

They do not show anything about retrocausality. A simulator obeys the theory it is built from, and that theory is no-signalling. The P-CTC circuit is ordinary quantum mechanics with a conditional discard; that its conditional statistics match those the model assigns to a real closed timelike curve is a statement about the model.

The most direct objection to this work is the one we would raise ourselves: why should a measurement on an IBM chip say anything about communication with the past? It should not, and we do not claim that it does. Because the two measurements on a chip are timelike-separated, a positive result there, including the violations reported in [37], is evidence about the device and not about causal structure. Its role in this work is to show how a false alarm arises and how to diagnose it. The possibility of predicting a future bit is examined only through the commit–trigger–reveal protocol of Section 4.3. That protocol has its own limit, which a referee would rightly press: it supplies no candidate mechanism for the receiver. It is a validated procedure against which any such claim can be tested, not an experiment with a hypothesis of its own.

It is worth being explicit about what a positive result from the protocol would have to survive. It would need the trigger-ordered design, so that the claim does not rest on clock synchronisation, together with evidence that the trigger carried no information about the guess and that the stations shared no other path or common cause. It would need a full accounting of attempts, including every campaign that was started and abandoned, since unreported campaigns are optional stopping at one remove. It would need an audit of timing and leakage paths between sender and receiver, of the QRNG and of the commitment procedure. And it would need replication by an independent group with independent hardware.

Even then a single crossing would not be decisive. A tail probability is not a posterior probability: $p \approx 2.9\times10^{-7}$ says how surprising the data would be if nothing were there, not how likely it is that something is. For an effect that would overturn principles tested as extensively as these, a crossing of the pre-registered threshold would warrant an investigation of the apparatus and independent replication, not a claim. Experience suggests that unrecognised artefacts are the likelier explanation. In 2011 the OPERA collaboration reported neutrinos arriving earlier than light would [32]; the anomaly was traced to a faulty optical fibre connection in the timing chain. Statistical significance measures the size of an effect relative to noise. It says nothing about the cause.

For this reason we regard the controls as the main output of the work.

## 7. Limitations

Hardware data come from a single run on one backend with 20,000 shots per circuit. The hardware no-signalling result bounds a setting-dependent shift only at the level of about one percentage point, far above the sensitivity of [37], and the distance-independent checks of the decision plan were not needed and not run. All other circuit results come from simulators, one noiseless and one with a vendor noise model.

The noise model has no correlated crosstalk. As discussed in Section 5.2, it cannot reveal the artefact that the no-signalling test targets, and the crosstalk model we add is a two-parameter caricature of mechanisms that on real devices are frequency-, layout- and time-dependent.

The D-CTC fixed point is not unique in general, and the maximum-entropy choice is a prescription. In this family the coin populations do not depend on the choice (Section 4.1), but its coherences do, and other circuit families would require committing to a prescription.

The QRNG in the protocol simulation is a pseudorandom generator. This is adequate for validating the analysis and irrelevant to the physics, but it means the simulation does not exercise any failure mode of a real QRNG, such as bias, memory or detector-dependent timing.

The power calculations use the normal approximation, fair margins and independent trials.

## 8. Conclusion

We asked what would have to be true for a recorded bit to predict a later quantum random bit. It would take new physics on at least one of the routes of Section 3, and none has been observed. We built and validated in simulation, and in part on a real processor, the pieces that a test would need: a circuit family that separates the two standard CTC models, a no-signalling test that accounts for crosstalk, and a protocol whose causal order is enforced by a content-free trigger and whose association test is fixed in advance. We report no retrocausal effect.

The next steps are experimental and modest. They are to extend the hardware run of Section 5.5 to much larger samples, to a second backend and to randomised qubit assignment; to characterise crosstalk explicitly and compare it with the model; to measure the Sorkin parameter for multi-path interference on qutrits; to add a quantum-switch simulation; and to carry out a real two-laboratory, trigger-ordered run of the protocol. We expect null results from all of them, and the tools are intended to make those null results informative.

## Data and code availability

The code, the simulation results, the raw data and calibration snapshot of the hardware run, and the scripts that regenerate every figure and number in this paper are available at <https://github.com/asaptf/retrosignal> and archived on Zenodo, [doi:10.5281/zenodo.24715796](https://doi.org/10.5281/zenodo.24715796) (version 0.4.0; all versions: [doi:10.5281/zenodo.24687085](https://doi.org/10.5281/zenodo.24687085)). Section 5.7 was added after that release. A copy of the quantum-switch tables of [70], released under CC0, is included in `data/qu_switch/`.

## Acknowledgements

Code, figures and text were prepared with the assistance of AI tools; the author takes responsibility for the content.

## References

1. G. C. Ghirardi, A. Rimini and T. Weber, "A general argument against superluminal transmission through the quantum mechanical measurement process," *Lett. Nuovo Cimento* **27**, 293 (1980).
2. S. Weinberg, "Testing quantum mechanics," *Ann. Phys.* **194**, 336 (1989).
3. N. Gisin, "Weinberg's non-linear quantum mechanics and supraluminal communications," *Phys. Lett. A* **143**, 1 (1990).
4. J. Polchinski, "Weinberg's nonlinear quantum mechanics and the Einstein-Podolsky-Rosen paradox," *Phys. Rev. Lett.* **66**, 397 (1991).
5. J. J. Bollinger, D. J. Heinzen, W. M. Itano, S. L. Gilbert and D. J. Wineland, "Test of the linearity of quantum mechanics by rf spectroscopy of the $^9$Be$^+$ ground state," *Phys. Rev. Lett.* **63**, 1031 (1989).
6. R. D. Sorkin, "Quantum mechanics as quantum measure theory," *Mod. Phys. Lett. A* **9**, 3119 (1994).
7. U. Sinha, C. Couteau, T. Jennewein, R. Laflamme and G. Weihs, "Ruling out multi-order interference in quantum mechanics," *Science* **329**, 418 (2010).
8. A. Valentini, "Signal-locality, uncertainty, and the subquantum H-theorem. II," *Phys. Lett. A* **158**, 1 (1991).
9. M. S. Morris, K. S. Thorne and U. Yurtsever, "Wormholes, time machines, and the weak energy condition," *Phys. Rev. Lett.* **61**, 1446 (1988).
10. L. H. Ford and T. A. Roman, "Quantum field theory constrains traversable wormhole geometries," *Phys. Rev. D* **53**, 5496 (1996).
11. S.-W. Kim and K. S. Thorne, "Do vacuum fluctuations prevent the creation of closed timelike curves?" *Phys. Rev. D* **43**, 3929 (1991).
12. S. W. Hawking, "Chronology protection conjecture," *Phys. Rev. D* **46**, 603 (1992).
13. P. Gao, D. L. Jafferis and A. C. Wall, "Traversable wormholes via a double trace deformation," *J. High Energy Phys.* **12** (2017) 151.
14. J. Maldacena, A. Milekhin and F. Popov, "Traversable wormholes in four dimensions," *Class. Quantum Grav.* **40**, 155016 (2023); arXiv:1807.04726.
15. J. Friedman, M. S. Morris, I. D. Novikov, F. Echeverria, G. Klinkhammer, K. S. Thorne and U. Yurtsever, "Cauchy problem in spacetimes with closed timelike curves," *Phys. Rev. D* **42**, 1915 (1990).
16. G. Chiribella, G. M. D'Ariano, P. Perinotti and B. Valiron, "Quantum computations without definite causal structure," *Phys. Rev. A* **88**, 022318 (2013).
17. L. M. Procopio *et al.*, "Experimental superposition of orders of quantum gates," *Nat. Commun.* **6**, 7913 (2015).
18. O. Oreshkov, F. Costa and Č. Brukner, "Quantum correlations with no causal order," *Nat. Commun.* **3**, 1092 (2012).
19. S. Bose *et al.*, "Spin entanglement witness for quantum gravity," *Phys. Rev. Lett.* **119**, 240401 (2017).
20. C. Marletto and V. Vedral, "Gravitationally induced entanglement between two massive particles is sufficient evidence of quantum effects in gravity," *Phys. Rev. Lett.* **119**, 240402 (2017).
21. E. Poisson and W. Israel, "Internal structure of black holes," *Phys. Rev. D* **41**, 1796 (1990).
22. D. Deutsch, "Quantum mechanics near closed timelike lines," *Phys. Rev. D* **44**, 3197 (1991).
23. S. Lloyd *et al.*, "Closed timelike curves via postselection: theory and experimental test of consistency," *Phys. Rev. Lett.* **106**, 040403 (2011).
24. S. Aaronson and J. Watrous, "Closed timelike curves make quantum and classical computing equivalent," *Proc. R. Soc. A* **465**, 631 (2009).
25. M. Ringbauer, M. A. Broome, C. R. Myers, A. G. White and T. C. Ralph, "Experimental simulation of closed timelike curves," *Nat. Commun.* **5**, 4145 (2014).
26. D. Jafferis *et al.*, "Traversable wormhole dynamics on a quantum processor," *Nature* **612**, 51 (2022).
27. B. Kobrin, T. Schuster and N. Y. Yao, "Comment on 'Traversable wormhole dynamics on a quantum processor'," arXiv:2302.07897 (2023).
28. D. J. Bem, "Feeling the future: experimental evidence for anomalous retroactive influences on cognition and affect," *J. Pers. Soc. Psychol.* **100**, 407 (2011).
29. S. J. Ritchie, R. Wiseman and C. C. French, "Failing the future: three unsuccessful attempts to replicate Bem's 'retroactive facilitation of recall' effect," *PLoS ONE* **7**, e33423 (2012).
30. J. P. Simmons, L. D. Nelson and U. Simonsohn, "False-positive psychology: undisclosed flexibility in data collection and analysis allows presenting anything as significant," *Psychol. Sci.* **22**, 1359 (2011).
31. P. Armitage, C. K. McPherson and B. C. Rowe, "Repeated significance tests on accumulating data," *J. R. Stat. Soc. A* **132**, 235 (1969).
32. OPERA Collaboration (T. Adam *et al.*), "Measurement of the neutrino velocity with the OPERA detector in the CNGS beam," arXiv:1109.4897 (2011); revised version *J. High Energy Phys.* **10** (2012) 093.
33. A. Javadi-Abhari *et al.*, "Quantum computing with Qiskit," arXiv:2405.08810 (2024).
34. B. S. Kay, M. J. Radzikowski and R. M. Wald, "Quantum field theory on spacetimes with a compactly generated Cauchy horizon," *Commun. Math. Phys.* **183**, 533 (1997).
35. M. Araújo, C. Branciard, F. Costa, A. Feix, C. Giarmatzi and Č. Brukner, "Witnessing causal nonseparability," *New J. Phys.* **17**, 102001 (2015).
36. G. Etesi and I. Németi, "Non-Turing computations via Malament–Hogarth space-times," *Int. J. Theor. Phys.* **41**, 341 (2002).
37. T. Rybotycki, T. Białecki, J. Batle and A. Bednorz, "Violation of no-signaling on a public quantum computer," *Adv. Quantum Technol.* 2400661 (2025); arXiv:2409.11348.
38. Y.-T. Huang *et al.*, "Experimental simulation of postselected closed timelike curves for decoding scrambled quantum information," *Phys. Rev. Research* **8**, 023084 (2026); arXiv:2501.16335.
39. Z. Kekecs *et al.*, "Raising the value of research studies in psychological science by increasing the credibility of research reports: the transparent Psi project," *R. Soc. Open Sci.* **10**, 191375 (2023).
40. J. Walleczek *et al.*, "Metascientific replication project with the advanced meta-experimental protocol of the transparent psi project procedures for testing the precognitive effect claimed by Bem," *PLOS ONE* **20**, e0335330 (2025).
41. M. Devin, "Post-selected quantum circuits," arXiv:1405.6632 (2014).
42. M. Blum, "Coin flipping by telephone: a protocol for solving impossible problems," *SIGACT News* **15**(1), 23 (1983).
43. J. M. Gambetta *et al.*, "Characterization of addressability by simultaneous randomized benchmarking," *Phys. Rev. Lett.* **109**, 240504 (2012).
44. P. Murali, D. C. McKay, M. Martonosi and A. Javadi-Abhari, "Software mitigation of crosstalk on noisy intermediate-scale quantum computers," in *Proc. 25th Int. Conf. on Architectural Support for Programming Languages and Operating Systems (ASPLOS '20)* (2020); arXiv:2001.02826.
45. T. E. Chupp and R. J. Hoare, "Coherence in freely precessing ²¹Ne and a test of linearity of quantum mechanics," *Phys. Rev. Lett.* **64**, 2261 (1990).
46. R. L. Walsworth, I. F. Silvera, E. M. Mattison and R. F. C. Vessot, "Test of the linearity of quantum mechanics in an atomic system with a hydrogen maser," *Phys. Rev. Lett.* **64**, 2599 (1990).
47. P. K. Majumder, B. J. Venema, S. K. Lamoreaux, B. R. Heckel and E. N. Fortson, "Test of the linearity of quantum mechanics in optically pumped ²⁰¹Hg," *Phys. Rev. Lett.* **65**, 2931 (1990).
48. D. E. Kaplan and S. Rajendran, "Causal framework for nonlinear quantum mechanics," *Phys. Rev. D* **105**, 055002 (2022).
49. M. Polkovnikov, A. V. Gramolin, D. E. Kaplan, S. Rajendran and A. O. Sushkov, "Experimental limit on nonlinear state-dependent terms in quantum theory," *Phys. Rev. Lett.* **130**, 040202 (2023).
50. J. Broz, B. You, S. Khan, H. Häffner, D. E. Kaplan and S. Rajendran, "Test of causal nonlinear quantum mechanics by Ramsey interferometry with a trapped ion," *Phys. Rev. Lett.* **130**, 200201 (2023).
51. O. Melnychuk *et al.*, "Improved bound on nonlinear quantum mechanics using a cryogenic radio frequency experiment," *Phys. Rev. D* **112**, 012020 (2025); arXiv:2411.09611.
52. T. Kauten, R. Keil, T. Kaufmann, B. Pressl, Č. Brukner and G. Weihs, "Obtaining tight bounds on higher-order interferences with a 5-path interferometer," *New J. Phys.* **19**, 033017 (2017).
53. T. Vogl, H. Knopf, M. Weissflog, P. K. Lam and F. Eilenberger, "Sensitive single-photon test of extended quantum theory with two-dimensional hexagonal boron nitride," *Phys. Rev. Research* **3**, 013296 (2021).
54. R. Sawant, J. Samuel, A. Sinha, S. Sinha and U. Sinha, "Nonclassical paths in quantum interference experiments," *Phys. Rev. Lett.* **113**, 120406 (2014).
55. A. Valentini, "Inflationary cosmology as a probe of primordial quantum mechanics," *Phys. Rev. D* **82**, 063513 (2010).
56. S. D. P. Vitenti, P. Peter and A. Valentini, "Modeling the large-scale power deficit with smooth and discontinuous primordial spectra," *Phys. Rev. D* **100**, 043506 (2019).
57. D. Salart, A. Baas, C. Branciard, N. Gisin and H. Zbinden, "Testing the speed of 'spooky action at a distance'," *Nature* **454**, 861 (2008).
58. J. Yin *et al.*, "Lower bound on the speed of nonlocal correlations without locality and measurement choice loopholes," *Phys. Rev. Lett.* **110**, 260407 (2013).
59. B. Cocciaro, S. Faetti and L. Fronzoni, "Improved lower bound on superluminal quantum communication," *Phys. Rev. A* **97**, 052124 (2018).
60. J.-D. Bancal, S. Pironio, A. Acín, Y.-C. Liang, V. Scarani and N. Gisin, "Quantum non-locality based on finite-speed causal influences leads to superluminal signalling," *Nature Phys.* **8**, 867 (2012).
61. D. K. Park, O. Moussa and R. Laflamme, "Three path interference using nuclear magnetic resonance: a test of the consistency of Born's rule," *New J. Phys.* **14**, 113025 (2012).
62. S. D. H. Hsu, "Relativistic covariance and nonlinear quantum mechanics: Tomonaga–Schwinger analysis," arXiv:2511.15935 (2025).
63. L. Diósi, "Comment on 'Relativistic covariance and nonlinear quantum mechanics: Tomonaga–Schwinger analysis'," arXiv:2602.06845 (2026).
64. L. Santamaria Amato *et al.*, "Testing the speed of 'spooky action at a distance' in a tabletop experiment," *Sci. Rep.* **13**, 8201 (2023).
65. S. Sadana, L. Maccone and U. Sinha, "Quantum computers to test fundamental physics or viceversa," arXiv:2111.02136 (2021).
66. G. Chiribella, "Perfect discrimination of no-signalling channels via quantum superposition of causal structures," *Phys. Rev. A* **86**, 040301(R) (2012).
67. L. K. Shalm *et al.*, "Strong loophole-free test of local realism," *Phys. Rev. Lett.* **115**, 250402 (2015).
68. T. van der Lugt, J. Barrett and G. Chiribella, "Device-independent certification of indefinite causal order in the quantum switch," *Nature Commun.* **14**, 5811 (2023); arXiv:2208.00719.
69. D. Qu, Q. Lin, L. Xiao, X. Zhan and P. Xue, "Experimental device-independent certification of indefinite causal order," arXiv:2508.04643 (2025); published as "Experimental violation of a Bell-like causal inequality in a photonic quantum switch," *Sci. Adv.* **12**(32) (2026).
70. D. Qu *et al.*, data for [69], Dryad, doi:10.5061/dryad.8kprr4z24 (2026), CC0.

## Appendix A. Pre-registration template

A template for the pre-registration record, with the fields used by the analysis code (number of trials, threshold, test, stopping rule and free-text notes) and the procedure for publishing its hash before data collection, is given in [`docs/protocol.md`](../docs/protocol.md).
