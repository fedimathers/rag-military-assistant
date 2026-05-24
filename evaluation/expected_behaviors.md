# Expected Behaviors

This file defines the answer-quality behavior expected from the assistant.

## Grounding

- Answers must use only retrieved document context.
- If retrieval does not provide enough evidence, the assistant should return:
  `معلومة غير متوفرة في الوثائق`.
- Important claims should include source numbers when the model response allows
  it, for example `(مصدر 1)`.

## Retrieval

- Institution names should work with common Arabic variants such as
  `الأكاديمية` and `الاكاديمية`.
- Campaign-specific questions should consider both institution documents and
  the general recruitment guide.
- Out-of-scope questions about classified, tactical, operational, or weapons
  information should be classified as `failed`.

## Status Labels

- `complete`: enough evidence was retrieved to answer.
- `partial`: some relevant evidence was retrieved, but confidence is lower.
- `failed`: no sufficient evidence was retrieved, or the question is out of
  public-corpus scope.

## Evaluation Notes

The evaluation set should grow over time with:

- Real user questions that caused bad answers.
- Expected source document titles.
- Expected status.
- Required key facts or terms.
- Cases with spelling variants, missing information, and out-of-scope requests.
