# Thesis Timeline

Last updated: 2026-11-05

## Current status

| Area | Status |
|---|---|
| Encryption cipher | Working, with 100% round trips in the latest metrics and 67 tests passing |
| Hat tessellator | Integrated as the cipher's default, and validated |
| Interactive app | `encryption/app/hat_cipher_app.html`, works offline and matches Python in tests |
| Results | Regenerated and reproducible |
| Thesis text | Needs review against the new results |
| Machine learning application | Idea stage, no code yet |
| GitHub | Local work is on the `improvements` branch and has not been pushed |

## Completed work

### Phase 1: Tile foundations (Sep-Oct 2024, `Thesis`)

| Date | Milestone |
|---|---|
| 2024-09-14 | Project started |
| 2024-10-05 | Coordinate system updated |
| 2024-10-13 to 10-15 | Hat sorting built, first by x and y, then by x, y and z |
| 2024-10-18 | First encryption and decryption, not yet fully accurate, plus the manual hat generator |
| Up to Dec 2024 | Further uncommitted work, including metatile experiments and `data.py` |

### Phase 2: Working cipher (Dec 2024-May 2025, `Thesis_clean`)

| Date | Milestone |
|---|---|
| 2024-12-05 | New project started for the cipher |
| 2024-12-06 | Phase 2 testing created |
| 2024-12-07 | Switched to a different dataset |
| 2024-12-09 | Testing and analysis |
| 2024-12-10 | Desktop app improved for demonstration |
| 2025-05-27 | Phase 1 batch metrics and README added |

### Phase 3: Rebuild and tessellator (2026-11-05, `Thesis_with_Claude`)

| Step | Outcome |
|---|---|
| Reviewed both projects | Found bugs, unreliable metrics, and tests aimed at the older cipher |
| Created this working copy | Original folders left unchanged |
| Fixed the cipher | Dropped translations applied, input validated, lost bits now raise an error |
| Rebuilt metrics and tests | Corrected avalanche and chi-square, reproducible with a seed |
| Built the animation | `encryption/animation/how_it_works.html`, using real cipher values |
| Organized the project | All encryption work moved into `encryption/` |
| Updated libraries | All tests pass on current versions |
| Researched tiling methods | Chose H, T, P, F metatile substitution after a plain search stalled |
| Built the tessellator | Generates hat tilings in the project's coordinates |
| Rewrote data structures | About 4 times faster, with identical ciphertext in the regression test |
| Regenerated results | Summary in `encryption/results/SUMMARY.md` |
| Built the tessellator animation | `encryption/animation/how_tessellator_works.html` |
| Built the interactive app | Encrypts and decrypts typed messages and shows each step |
| Integrated the tessellator | Generated tilings became the default, with stored tilings kept as an option |

## Key results so far

- **Tilings:** about 6,200 available to the default cipher, compared with 5 stored tilings.
- **Speed:** one encrypt plus decrypt dropped from 37 ms to about 8-9 ms.
- **Safe message size:** 143 bytes guaranteed on stored tilings. Generated tilings had a lowest capacity of 209 bytes in a sample.
- **Avalanche:** about 30%, below the ideal 50%.
- **Uniformity:** all ciphers fail the corrected chi-square test.

## Next steps

No dates are set yet. Target dates can be added once the thesis deadline is known.

| Order | Task | Status |
|---|---|---|
| 1 | Review thesis text against `results/SUMMARY.md` | To do |
| 2 | Describe the integrated tessellator in the thesis | To do |
| 3 | Push the `improvements` branch to GitHub | Needs approval |
| 4 | Test the desktop app and tile generator by hand | To do |
| 5 | Decide the known cipher weaknesses to fix or report | Needs decision |
| 6 | Choose the machine learning topic and check existing research | In discussion |
| 7 | Create the new application folder and move the tessellator to a shared location | Waiting on step 6 |
| 8 | Add hat cluster labels to the tessellator output, if the recommended topic is chosen | Waiting on step 6 |

## Open questions

- What is the thesis deadline?
- Is the machine learning work a thesis requirement or your own exploration?
- Is a GPU available?
