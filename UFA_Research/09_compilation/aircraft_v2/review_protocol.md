# Independent review instructions

Give a reviewer only this file and blank_review.csv. Ask them to avoid the paper, repository and first coding until they have locked their responses. Record any earlier exposure. The sheet is free of first-rater answers. A published repository cannot guarantee blinding.

Read the linked event report including captions. Ignore embedded videos, related links and information from other accounts. Code 1 only where the text establishes the criterion, 0 otherwise, and NA for an inaccessible source. Record the paragraph locator and explanation, including ambiguity. Do not infer a fact from aircraft reputation. Enter one row per supplied ID.

- U. The focal platform is explicitly described as uncrewed, unmanned, a UAV/UAS or a drone, or the flight is explicitly unoccupied. Exclude prospective descriptions of a different vehicle.
- F. Software or an automated system actually executed an identified flight action. Software installed, design intent and testing objectives alone are insufficient.
- A. AI or machine learning is expressly identified as exercising flight control in the demonstration. Automated control, vision and mentions of AI in background alone are insufficient.
- H. Event-specific pilot, operator or monitoring role. Include monitoring stations expressly described as monitoring, exclude generic station hardware and mere transmission of control.
- T. Numerical whole-flight or single-test elapsed duration. Exclude campaign totals, segments, additional endurance, vague durations and software-only time.
- E. Numerical duration attributed to a specified function exercising authority on an individual flight, with no explicit approximation or inequality. Include a derivable start/end pair. Exclude campaign figures, approximate descriptions and inferred continuity between phases. Exact here refers to reported precision only.

Keep the original file, dated review, reviewer role and consent separately. Compare before discussion, then document adjudication separately without altering either original. Do not publish names or messages without permission. From the study directory run python agreement.py completed.csv and save output separately. NA is excluded per field. Kappa is undefined if expected agreement equals one. No completed review exists in this release.
