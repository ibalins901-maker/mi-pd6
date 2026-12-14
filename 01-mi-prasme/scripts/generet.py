"""Palaiž tukšā mapē ar Python 3.10+. Esošus failus nepārraksta."""
import csv, random
from pathlib import Path

def generate(folder):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    rng = random.Random(20261214)
    fraud = set(rng.sample(range(10000), 100))
    with (folder/'darijumi.csv').open('x', newline='', encoding='utf8') as f:
        out = csv.writer(f)
        out.writerow(['transaction_id','amount','risk_score','is_fraud'])
        for i in range(10000):
            y = int(i in fraud)
            amount = rng.lognormvariate(5.5 + 1.35*y, .95)
            score = round(rng.gauss(33 + 35*y, 19))
            out.writerow([f'T{i:05}', f'{amount:.2f}', min(100,max(0,score)), y])
    with (folder/'noteikumi.csv').open('x', newline='', encoding='utf8') as f:
        out = csv.writer(f)
        out.writerow(['rule_id','amount_threshold','risk_score_threshold'])
        out.writerows([['R001',500,60],['R002',1000,45],['R003',300,80]])

if __name__ == '__main__':
    generate('testa-dati')
