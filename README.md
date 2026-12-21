# A Finite Certificate for Exact-Equilibrium Nonexistence in Cyclic Quitting Games

Tohid Atashbar. Version v1.3, 14 December 2026. Not yet peer reviewed.

Series. This paper is Part 1 of a series on undiscounted quitting games. Part 2:
[Logarithmic-Period Approximation in Tournament Quitting Games](https://github.com/tatashbar/tournament-quitting-games-logarithmic-period),
doi:10.5281/zenodo.25039623. Part 3:
[Game 201/2: Exact Nonexistence and the Unattained Zero-Regret Infimum](https://github.com/tatashbar/quitting-game-201-2-exact-nonexistence),
doi:10.5281/zenodo.25059070. Part 4:
[Robust Nonattainment of Nash Equilibrium in a Four-Player Quitting Game](https://github.com/tatashbar/quitting-game-robust-nonattainment),
doi:10.5281/zenodo.25067942. Part 5:
[Exact Nonexistence and Logarithmic Periods in Forked Quitting Games](https://github.com/tatashbar/quitting-games-forked-nonexistence),
doi:10.5281/zenodo.25072200. Part 6:
[Public-State Complexity of Targeted Equilibria in Quitting Games](https://github.com/tatashbar/quitting-games-public-state-complexity),
doi:10.5281/zenodo.25077892. Part 7:
[Private Memory Tradeoffs in Quitting Games](https://github.com/tatashbar/quitting-games-private-memory),
doi:10.5281/zenodo.25078036. Part 8:
[The Rank Boundary for Periodic Equilibrium in Quitting Games](https://github.com/tatashbar/quitting-games-rank-boundary),
doi:10.5281/zenodo.25080276. Part 9:
[Joint Quitting in Approximate Equilibria of Quitting Games](https://github.com/tatashbar/quitting-games-joint-quitting),
doi:10.5281/zenodo.25080673. Part 10:
[Exact Equilibrium and Infinite Clocks in Three-Player Quitting Games](https://github.com/tatashbar/quitting-games-infinite-clocks),
doi:10.5281/zenodo.25102385. Part 11:
[The Cost of Restricting Who Can Quit Together](https://github.com/tatashbar/quitting-games-restricted-supports),
doi:10.5281/zenodo.25181579. Further parts are in preparation. Each part can be read on its own. The current list of
parts, with a link to the repository of each (paper, programs and saved outputs), is at
https://github.com/tatashbar/tatashbar/blob/main/REPOSITORIES.md (section Quitting games).

Archived on Zenodo: https://doi.org/10.5281/zenodo.25037246 (all versions). Version 1.3: https://doi.org/10.5281/zenodo.25204696 . Version 1.2: https://doi.org/10.5281/zenodo.25068349 . Version 1.1: https://doi.org/10.5281/zenodo.25059771 . Version 1.0: https://doi.org/10.5281/zenodo.25037247 .

Changes from version 1.0. Version 1.1 adds the credit to the earlier notes named in the summary below: in
Section 2 of the paper, in the sentence that follows the proof of Corollary 5, and in the reference list. No
statement, proof, number or program was changed.

Changes from version 1.1. A footnote on the title names the series of which this paper is a part and the other
parts. No statement, proof, number or program was changed.

Changes from version 1.2. The passages on the existence of approximate equilibria with four or more players,
in Sections 2 and 8 of the paper, now mention a theorem of Schiffner (2026), which gives approximate equilibria
in every quitting game. The reference list has three new entries. No theorem, proof, number or program was changed.

## What this is

A paper (`paper/quitting_certificate.pdf`, with its LaTeX source) and the programs that reproduce the exact
arithmetic stated in it, with their saved outputs (`code/` and `code/outputs/`).

## Summary

In an undiscounted quitting game each player chooses at every date whether to continue or to quit, and the game
ends as soon as somebody quits. Solan (2001) showed that a three-player quitting game with a cyclic payoff
structure can have no exact Nash equilibrium, for a one-parameter family of games and a sufficiently small
parameter. The paper gives a test that can be run on a payoff table or on a set of tables: finitely many
inequalities (signs, a security level, caps on the odds of quitting, and a cubic polynomial at twelve points)
under which a three-player game has an exact Nash equilibrium in independent strategies if and only if no player
prefers quitting alone to perpetual continuation. When some player does, there is no equilibrium; when none
does, never quitting is an equilibrium. The proof covers arbitrary strategies, with no restriction to
stationary or periodic play. The inequalities are verified in exact rational arithmetic on the closed balls of
radius 1/40, 57/1000, 139/2000 and 9/100, in the supremum norm on all 24 payoff entries, centred at the member
1/4 of Solan's family, and on every member of that family with parameter in (0,1). A second test, built on a
tournament among the players in which every player is beaten by somebody, gives for every number n >= 3 of
players a set of tables without exact equilibrium, including a ball of radius 1/50 in all n 2^n payoff
entries. Earlier notes in the public repository elazarg/UniformEquilibrium (folder math/exports, 17 and 18
November 2026) state the absence of exact equilibrium for four-player tables and for open sets of such tables;
those tables are outside the classes of this paper, and the proofs of the notes were not verified here.
Separately, the paper proves a recursion, linear in the period, for the exact regret of a given
periodic profile against arbitrary unilateral deviations.

Limits. The conditions are sufficient only: a table that fails them is not classified. The results concern
exact equilibria in independent strategies, without correlation and without public signals. The radii are not
sharp. Nothing is claimed about a positive lower bound on regret: the three-player benchmark has approximate
equilibria of every precision (Solan 1999, 2001), and for the classes with four or more players the paper proves
nothing about approximate equilibria; their existence follows from a later theorem of Schiffner (2026). The tournament test needs that every player is beaten by somebody,
and for three players it does not cover the benchmark. The regret recursion evaluates a profile that is given;
it does not search for one. All statements are proved in the text; the finite arithmetic inside the corollaries
is exact and can be checked by hand; its results are stated in the paper and all vertex values are in the saved
outputs.

## How to run

Python 3.10 or newer; the standard library is enough (exact rational arithmetic with `fractions`), and SymPy is
not needed. Each program is run from `code/`, for example `python3 certificate_instances.py`;
`interval_box_vertices.py` is run once without arguments and once with `box_057.json`. `code/README.md` gives
the command of each program and the statement of the paper that it supports. The saved outputs are in
`code/outputs/`, one file `<program>.txt` per program. To rebuild the paper: `pdflatex quitting_certificate.tex`,
three times, in `paper/`; the reference list is written out in the source, so no bibliography program is needed.

## How this work was carried out

The modeling work in this paper was carried out by the author with the use of two AI systems, Claude Fable 5.2
(Anthropic) and Astra 6.2 (OpenAI), inside his own AI modeling tool, Economic Modeling Studio ("The Studio"),
https://github.com/tatashbar/Economic-Modeling-Studio, under the author's direction and step-by-step guidance;
see the section of that name in the paper. The author has read the statements of the results and followed the overall structure of the proofs, but has not checked every argument line by line. The line-by-line verification was delegated to separate AI-assisted checks of the arguments, with corrections where needed. The author is responsible for the content and for any errors.

The views expressed are those of the author and do not necessarily represent the views of the IMF, its Executive
Board, or IMF management.

## Licence

Paper, saved outputs and text: CC BY 4.0. Programs: MIT License. See `LICENSE`.

## How to cite

Atashbar, T. (2026). *A Finite Certificate for Exact-Equilibrium Nonexistence in Cyclic Quitting Games.* Version 1.3, 14 December 2026. https://doi.org/10.5281/zenodo.25037246 (all versions); https://github.com/tatashbar/quitting-games-nonexistence-certificate.

> This repository is part of the **experiments** I run in [my AI Studio](https://github.com/tatashbar/Economic-Modeling-Studio) using different AI models. I choose each problem, propose an approach, and guide the work step by step. I follow the main reasoning and decide whether to accept it, reject it, or suggest an alternative. I generally review the text and code at a high level, looking more closely when needed. So if you ask me about a specific detail later, I'll probably need to revisit it to refresh my memory. Any errors are mine. The results have not yet been peer reviewed.
