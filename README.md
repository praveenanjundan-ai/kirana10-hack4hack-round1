# Kirana10 – Hack4Hack Analytics Challenge 2026, Round 1

Reproduces the Part A answers from the raw dataset files.

```
pip install pandas numpy
python kirana10_round1.py path/to/Kirana10_Round1_Dataset
```

Cleaning: UTC timestamps converted to IST; exact duplicate rows removed; QA accounts and store S000 removed; Pune stores (P01–P03) recorded money in paise from 15 Sep 2026 IST, divided by 100.

Author: Praveen Nanjundan
