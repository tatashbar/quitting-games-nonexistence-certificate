# Programs and saved outputs

Programs for "A Finite Certificate for Exact-Equilibrium Nonexistence in Cyclic Quitting Games".
Every program is run from this folder (`cd code`, then `python3 <name>.py`). The programs that read a file
(`interval_box_vertices.py` with `box_057.json`, `periodic_regret.py` with `boundary_rotation.json`) read it from
the current folder, and `periodic_regret_tests.py --cross-check` imports `periodic_regret.py` from this folder.

No proof in the paper depends on a program. The programs reproduce the finite arithmetic that the paper states.

## Packages

Python 3.11.0. Standard library only; no other package is needed. Python 3.10 or newer is required
(`int.bit_count` is used). All arithmetic is exact rational arithmetic (`fractions.Fraction`); no program uses
floating point for a printed number.

## What is shipped

- `outputs/<name>.txt` holds the printed output of the program of the same name (the output only, without the
  command). `outputs/interval_box_vertices_box_057.txt` is the output of `interval_box_vertices.py box_057.json`.
  All outputs are from runs made on 10 December 2026 with Python 3.11.0.
- `box_057.json` is the balanced box of half-width 57/500 with B = 307/500 and xi = 1/1000 (Corollary 1(b)).
- `boundary_rotation.json` is the boundary game (pair-leader bonus 0) with the period-three rotation in which one
  player at a time quits with probability 1/2 (Remark 1); it is the input of `periodic_regret.py`.
- Run times are wall times of a single run on a desktop computer; they are a guide only.

## Notation in the programs and outputs

The paper's symbols are on the left.

| Paper | Programs and outputs |
|---|---|
| date; quit probability | stage; hazard |
| a_i, b_i, c_i; E | `certificate_instances.py` prints these names; the other programs write A, D for a_i, b_i and "mixed coefficient" for c_i |
| -t_i, the reward of a player when all three quit | T (a negative number) |
| Phi(p) at a vertex | Phi in `certificate_instances.py`; "corner margin" in `interval_box_vertices.py` |
| smallest ratio of Table 3 (full box, pair box) | "conditional total", `full`, `pair` |
| the benchmark; the boundary game | Gamma_{1/4} or "benchmark"; Gamma0 |
| the bonus u_i of the leader of a pair | bonus, eta, theta |
| supports: singleton, pair, full date | bit masks 1, 2, 4; 3, 5, 6; 7 (player j has bit 2^j) |
| (T1), (T2), (T3) and their margins | certainty, growth, sink (or `inactive_sink`) margins |
| kappa of the tournament condition | K |
| eta, the growth rate in the proof of Theorem 2 | `growth_rate` in `tournament_inputs.py`; `hazard_increment` in `tournament_certificate.py` |
| kappa/((n-1)C); eta/(1+eta), not used in the paper | `core_ratio`; `log_clock` in `tournament_certificate.py` |
| value of a player under the profile; input data of a program (the JSON file of a periodic profile in `periodic_regret.py`, the built-in box of Corollary 5 in `tournament_inputs.py`) | honest value; fixture |
| instances: Corollary 1(a), 1(b), 2, 3 | (i) example box, (i) balanced box, (ii), (iii) in `certificate_instances.py` |

## Notes for a reader who reruns

- Every program stops with an error (a failed `assert`, or exit code 1 for `interval_box_vertices.py`) if a
  checked inequality fails or a computed number differs from the value written into the program.
- `periodic_regret_tests.py` needs `--cross-check` to compare the two implementations; with `--selftest` it runs
  its own tests only, and with a file name it evaluates that input by enumeration of first quit dates.
  If Python is started in isolated mode (`python3 -I`), the folder of the program is not on the import path and
  `--cross-check` cannot import `periodic_regret`; start Python normally, or add this folder to the path.
- `tournament_certificate.py` uses the upper end L_+ = L_- + 1 of the interval of L, while `tournament_inputs.py`
  and the paper use L_+ = L_- + 1/5. The upper end of L enters no condition, so the printed margins are the same.
- In `certificate_instances.py` the constants G, sigma, K, P and R are the smallest values over the set (found by
  enumerating corners); B, q, E, z and xi are the values chosen in the paper. The program prints a comparison
  with the values stated in the paper and reports a difference instead of stopping.
- `interval_box_vertices.py` and `example_box_supports.py` evaluate each interval expression at the ends of the
  intervals with closed formulas; `certificate_instances.py` enumerates all corners and uses no closed formula.

## Main theorem and its corollaries (Sections 4 and 5)

| Program | Command | Time | Output | What it computes | Supports |
|---|---|---|---|---|---|
| `certificate_instances.py` | `python3 certificate_instances.py` | 0.4 s | `certificate_instances.txt` | hypotheses (H1) to (H4) of Theorem 1 for the example box, the balanced box, the balls of radius 139/2000 and 9/100 in raw entries, and the boundary game: every condition by enumeration of the corners of the coordinates it involves (raw entries for the balls), the constants B, G, sigma, E, z, K, P, R, the caps x and y, and the polynomial Phi at every vertex of [0,x]^3 and [0,y] x [0,1] x {0}; for the boundary game, which hypothesis fails | Corollaries 1, 2 and 3 with Table 3; Remark 1 |
| `interval_box_vertices.py` | `python3 interval_box_vertices.py` | 0.3 s | `interval_box_vertices.txt` | example box: security level -3/5, caps 3/10 and 3/17, smallest ratios over the 8 and 4 vertices (83/730 and 41/85) with xi = 1/10; also checks that the box with u = 0 is not accepted | Corollary 1(a) |
| `interval_box_vertices.py` | `python3 interval_box_vertices.py box_057.json` | 0.3 s | `interval_box_vertices_box_057.txt` | the same for the balanced box of half-width 57/500 (xi = 1/1000) | Corollary 1(b) |
| `example_box_supports.py` | `python3 example_box_supports.py` | 0.3 s | `example_box_supports.txt` | the steps of the proof of Theorem 1 on the example box: the 19 profiles of one date with a certain quitter are excluded, which supports can follow which (a pair is followed by itself or a full date, a singleton by itself), security level, caps, the bound on the value at a full date by a vertex check, the vertex test for every support; lists the entries of the boundary game that lie outside the box | Theorem 1, Steps 1 and 3 to 7, on the example box |
| `raw_ball_radii.py` | `python3 raw_ball_radii.py` | 0.3 s | `raw_ball_radii.txt` | for radius 139/2000 and 9/100: B, x, y and the smallest ratios over all vertices | Corollaries 2 and 3 |
| `raw_ball_009_corners.py` | `python3 raw_ball_009_corners.py` | 0.3 s | `raw_ball_009_corners.txt` | radius 9/100: enumeration of the 256 corners of one player's eight raw entries (security level 281/450, smallest values of b_i, b_i - a_i and c_i, the margins of the two inequalities of (H3) at each corner), then the vertex test | Corollary 3 |
| `solan_family_stages.py` | `python3 solan_family_stages.py` | 0.5 s | `solan_family_stages.txt` | single dates on Solan's family with the bonuses as parameters: what can follow each pair, the 15 excluded successions, the bound of an active player's value by the largest bonus in the 12 cases (support, active player), a negative value at a full date; the rotation is an exact equilibrium at bonus 0 and fails with gain 1/10 at bonus 1/5 for one player | Corollary 4 (steps of the proof of Theorem 1 on the family); Remark 1 |

## Boundary game and periodic regret (Remark 1 and Section 7)

| Program | Command | Time | Output | What it computes | Supports |
|---|---|---|---|---|---|
| `periodic_regret.py` | `python3 periodic_regret.py boundary_rotation.json` | 0.3 s | `periodic_regret.txt` | exact values, best-response values and regrets of a periodic profile at every starting phase, against all deviations (any first quit date and never quitting); here the rotation of the boundary game in raw payoffs, with regret 0 | Proposition 1; Remark 1 |
| `periodic_regret_tests.py` | `python3 periodic_regret_tests.py --cross-check` | 3 s | `periodic_regret_tests.txt` | a second implementation by enumeration of first quit dates (products of the players' laws, later dates up to three periods compared with the closed form), on 6 named cases and 96 random games with up to 4 players and period up to 4, compared with `periodic_regret.py` | Proposition 1 |
| `rotation_equilibrium.py` | `python3 rotation_equilibrium.py` | 0.2 s | `rotation_equilibrium.txt` | the boundary game from its table of raw rewards; the rotation has raw phase values (1,2,1), (1,1,2), (2,1,1) and no profitable deviation at a single date; under every unilateral deviation the opponents let a period pass without quitting with probability 1/4 | Remark 1 |

## Tournament families (Section 6)

| Program | Command | Time | Output | What it computes | Supports |
|---|---|---|---|---|---|
| `tournament_certificate.py` | `python3 tournament_certificate.py` | 0.2 s | `tournament_certificate.txt` | the three margins and the growth rate on the box of Corollary 5 for n = 3, ..., 9 and the tournament that contains the cycle 0, 1, ..., n-1, 0 and orients every other pair from the smaller to the larger index; a smaller four-player box, and a box at which the growth margin is 0, so that (T2) fails | Corollary 5 |
| `tournament_inputs.py` | `python3 tournament_inputs.py` | 0.3 s | `tournament_inputs.txt` | the same margins from the interval data for n = 3, 4, 8, 50 (77/230, (5n-12)/10, (19/10)(n-2)); rejects an orientation that is not a tournament, and reports the never-quitting equilibrium when no player prefers quitting alone; also reads a JSON input given as argument | Corollary 5 |
| `tournament_constants.py` | `python3 tournament_constants.py` | 0.2 s | `tournament_constants.txt` | the algebra for every n: 1 - chi = 12/23, kappa/[(n-1)C] at least 25/22 (that is, 77n - 231 >= 0), and constants of the growth step | Corollary 5 |
