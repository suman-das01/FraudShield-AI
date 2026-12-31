# Explain FraudShield-AI

## Walkthrough

1. Start with the question “Which payments deserve a second look?”
2. Open example.json. Explain which data the user supplies.
3. Trace the request from app.py into engine.py. Each payment needs amount and usual spend in rupees, attempts in the last hour, new_device (0 or 1) and hour (0–23). The model learns from 4,500 simulated payments and scores another 1,500. The score is the fitted positive-class probability on synthetic data. The reason shows the largest positive standardized feature contribution in log odds.
4. Demonstrate one change. Set the threshold to 0.35. The demo flags 3 of 5 payments. Raise it to 0.90 and inspect the holdout recall.
5. Run python -m unittest -v and explain one boundary case from test_app.py.

## Design trade-off

Why does recall fall? A stricter cutoff excludes lower-scored positives as well as false alarms. The sample generator uses the same relationships as the model. Real performance is unknown.

## Next experiment

Replace the generator with consented, time-stamped records. Split by time, check calibration, then evaluate review costs at several thresholds.

## Practice in Bengali

প্রথমে নিজের ভাষায় সমস্যাটা বলো। তারপর একটি input বদলে output কীভাবে বদলাবে অনুমান করো। ফলাফল দেখে ব্যাখ্যা করো। কোন অংশ নিজে যাচাই করেছ আর কোন অংশে AI-এর সাহায্য নিয়েছ সেটাও বলো।
