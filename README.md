# Pulse Interval Lab

Can a rounded reading tell us whether a model neuron fired? Try two pulse pairs that both read 14 ms and get opposite outcomes.

Open index.html in a current browser. Keep model.js and ui.js beside it. No install, connection, account or patient data required. In the first 20 seconds, alternate A and B. Then select C and D. They automatically switch to 0.1 ms reporting. Both display 13.9 ms. Use the arrow keys on the slider to move by 0.01 ms.

## The missing decimal

A student reading a rounded simulation result may treat it as exact. A 13.6 ms delay leaves enough of the first pulse for the second to cross the threshold. At 14.4 ms the first pulse has decayed further. A 1 ms display hides this distinction. The lab shows the entire compatible interval and asks if every possible gap yields the same answer.

The idealized cell starts at rest. Both pulses add 4 mV. Between pulses the voltage above rest decays exponentially with a 20 ms time constant. The second pulse reaches a 6 mV threshold when the delay is at most 20 ln(2) ms. This is a threshold event, with no spike shape, reset or subsequent activity simulated. Times are restricted to [0,40] ms. Only the elapsed interval is rounded, with ties rounded up.

## What we checked

The point baseline evaluates the rounded delay as exact. The interval method sees the same report and resolution, then checks whether the compatible continuous interval crosses the cutoff. Both use the same equation and fixed parameters.

| Report resolution | Input step | Tested gaps | Point errors | Undecided | Wrong definite calls |
|---|---|---:|---:|---:|---:|
| 1 ms | 0.1 ms | 401 | 4 | 10 | 0 of 391 |
| 0.1 ms | 0.1 ms | 401 | 0 | 1 | 0 of 400 |
| 1 ms | 0.01 ms | 4,001 | 37 | 100 | 0 of 3,901 |
| 0.1 ms | 0.01 ms | 4,001 | 2 | 10 | 0 of 3,991 |

The first two rows are a subset of the finer input grid. On the coarse grid, a 0.1 ms report always equals its input. That explains the zero point errors. At 0.01 ms steps, both 13.85 and 13.86 ms fire but round to 13.9 ms, where a literal reading predicts no spike. The interval method gives up a definite answer for all ten grid points reporting 13.9 ms. It cannot recover the hidden value. These are synthetic grid counts. They do not estimate real-world error rates or learning gains.

Run `python3 -B verify.py` from this folder with Node.js, Python 3, Playwright for Python and Chrome. Allow about 5–15 seconds. It checks both grids against a decimal exponential and backward Euler integration at 0.001 ms, then tests offline interaction at 320, 390 and 1280 pixels. Only the browser is needed for the lab itself.

Model reference: Gerstner, Kistler, Naud & Paninski, [Neuronal Dynamics §1.3](https://neuronaldynamics.epfl.ch/online/Ch1.S3.html), especially Eq. 1.6 and pulse inputs. The timing exercise and parameter choices are synthetic. Related interactive tool: [Scientropic neuron simulator](https://scientropic.com/humans-and-ai/lab/neuron-simulator/). No code or media imported. OpenAI Codex produced the implementation, written material, examples and tests. No experimental subjects or clinical use.


## Test the boundary yourself

Select C. In the 13.9 ms bin the slider admits ten settings from 13.85 through 13.94. Two fire and eight do not. Click Last firing gap, then First non-firing gap. The input moves from 13.86 to 13.87 ms. The rounded reading stays at 13.9 ms while the model outcome changes. With the same input, switch to 1 ms. Now 37 of the 100 compatible settings fire. The continuous interval drives the verdict. Counting equally spaced slider positions says nothing about which delays occur in nature.

The one-step inset magnifies only the two adjacent slider settings around the cutoff. The dashed line marks the computed cutoff. A filled dot and underlined label identify a selected endpoint. The main plot still shows the full rounding interval.

The boundary controls disappear if all compatible slider positions agree. A and B retain the chosen display resolution. C and D set it to 0.1 ms. Return to 1 ms manually to repeat the opening comparison.

Run python3 -B test_bins.py to compare all 442 rounded bins with independent decimal calculations.

## Predict before revealing

Choose Predict from the readout. Use the displayed precision and cutoff to decide what is certain. The first two reports have the same numerical value with different precision. The last two test whether a finer display is always sufficient. Inspect in lab opens the center of the selected bin as an example. The exact gap is unknown from the readout alone. The four fixed questions do not collect responses or measure learning. Run python3 -B predict_test.py with Playwright and Chrome for the offline interactions.

## When ten out of ten is inconclusive

Open **Between ticks** below the lab. The main experiment keeps its 20 ms time constant. This separate check compares 20.12 and 20.13 ms. In both cases all ten slider settings that display 13.9 ms fire. At 20.12 ms, the gap 13.949 ms falls between ticks and fails to fire. At 20.13 ms every compatible gap fires. A student can see exactly why counting slider positions cannot prove a continuous claim.

Run python3 -B tail_test.py for an independent decimal check and offline browser replay.
