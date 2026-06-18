import pandas as pd
import numpy as np
import torch
from sklearn.preprocessing import StandardScaler
from train_gene_vae import VAE

X = pd.read_parquet("X_gene_burden.parquet")

sample_index = X.index

X_log = np.log1p(X)
X_scaled = StandardScaler().fit_transform(X_log)

device = "cuda" if torch.cuda.is_available() else "cpu"

X_tensor = torch.tensor(
    X_scaled,
    dtype=torch.float32
).to(device)

model = VAE(
    input_dim=X.shape[1]
).to(device)

model.load_state_dict(
    torch.load(
        "gene_vae.pt",
        map_location=device
    )
)

model.eval()

with torch.no_grad():
    mu, _ = model.encode(X_tensor)

Z = mu.cpu().numpy()

embedding = pd.DataFrame(
    Z,
    columns=[
        f"Z_G{i}"
        for i in range(1, Z.shape[1] + 1)
    ],
    index=sample_index
)

embedding.to_parquet(
    "Z_G_embedding.parquet",
    index=False
)
