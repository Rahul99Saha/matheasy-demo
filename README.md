# MathEasy: diagnose before you hint (hosted demo)

A maths tutor for ages 11 to 14 that works out *why* a student's answer is wrong before it gives a hint.

Type a question and your working, one step per line. MathEasy:

- checks every step exactly (SymPy);
- finds the first wrong step;
- names the misconception, using executable rules and probe questions, with an LLM only where code can't decide;
- tells a slip from a habit;
- gives one hint that cites a textbook passage and has passed a critic, so it never gives the answer away.

This repository is **generated**. Don't edit it here. It is assembled from the project's `deploy/` folder by `deploy/build_space.sh`, and it deploys to Render with `render.yaml`. The project's source code is at https://github.com/Zenith053/MathEasy.

## Credits

- **Textbook passages:** OpenStax, *Prealgebra 2e* and *Elementary Algebra 2e*, licensed under CC BY 4.0 (openstax.org).
- **Misconception rules:** they re-implement ideas from MalruleLib.
- **Language model:** Gemini (`gemini-3.1-flash-lite`), through Google's API.
- **Eedi shortlister:** the fine-tuned model is not part of this demo.
