import pandas as pd, numpy as np
np.random.seed(42)
n=5000
montant=np.random.exponential(800, n)
anciennete=np.random.randint(0, 60, n)
freq_24h=np.random.poisson(2, n)
nuit=np.random.randint(0, 2, n)
p=1/(1+np.exp(-(-3+0.0004*montant-0.05*anciennete+0.6*freq_24h+1.2*nuit)))
fraude=(np.random.rand(n)<p).astype(int)
pd.DataFrame({'montant':montant,'anciennete':anciennete,'freq_24h':freq_24h,'nuit':nuit,'fraude':fraude}).to_csv('data/transactions.csv', index=False)
print('ok')
