import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

# gene burden matrix
X = pd.read_parquet("X_gene_burden.parquet")

X_log = np.log1p(X)
X_scaled = StandardScaler().fit_transform(X_log)

X_train, X_val = train_test_split(
    X_scaled,
    test_size=0.2,
    random_state=42
)

device = "cuda" if torch.cuda.is_available() else "cpu"

X_train = torch.tensor(X_train, dtype=torch.float32).to(device)
X_val = torch.tensor(X_val, dtype=torch.float32).to(device)

class VAE(nn.Module):

    def __init__(self, input_dim, hidden_dim=256, latent_dim=20):
        super().__init__()

        self.encoder = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU()
        )

        self.mu = nn.Linear(hidden_dim // 2, latent_dim)
        self.logvar = nn.Linear(hidden_dim // 2, latent_dim)

        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Linear(hidden_dim // 2, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, input_dim)
        )

    def encode(self, x):
        h = self.encoder(x)
        return self.mu(h), self.logvar(h)

    def reparameterize(self, mu, logvar):
        std = torch.exp(0.5 * logvar)
        eps = torch.randn_like(std)
        return mu + eps * std

    def forward(self, x):
        mu, logvar = self.encode(x)
        z = self.reparameterize(mu, logvar)
        recon = self.decoder(z)
        return recon, mu, logvar

def loss_fn(recon, x, mu, logvar):
    recon_loss = F.mse_loss(recon, x)
    kl = -0.5 * torch.mean(
        1 + logvar - mu.pow(2) - logvar.exp()
    )
    return recon_loss + 0.01 * kl

model = VAE(input_dim=X_train.shape[1]).to(device)
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)

for epoch in range(50):

    optimizer.zero_grad()

    recon, mu, logvar = model(X_train)

    loss = loss_fn(
        recon,
        X_train,
        mu,
        logvar
    )

    loss.backward()
    optimizer.step()

    print(epoch + 1, loss.item())

torch.save(model.state_dict(), "gene_vae.pt")
