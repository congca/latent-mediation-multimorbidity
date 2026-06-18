import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.preprocessing import StandardScaler
from torch.utils.data import DataLoader, TensorDataset


LATENT_DIM = 10
BATCH_SIZE = 2048
N_EPOCHS = 50
LEARNING_RATE = 1e-3
BETA = 1e-3


class GeneVAE(nn.Module):

    def __init__(self, input_dim, latent_dim=10):
        super().__init__()

        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 256),
            nn.ReLU(),
            nn.Linear(256, 128),
            nn.ReLU()
        )

        self.fc_mu = nn.Linear(
            128,
            latent_dim
        )

        self.fc_logvar = nn.Linear(
            128,
            latent_dim
        )

        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, 128),
            nn.ReLU(),
            nn.Linear(128, 256),
            nn.ReLU(),
            nn.Linear(256, input_dim)
        )

    def encode(self, x):

        h = self.encoder(x)

        return (
            self.fc_mu(h),
            self.fc_logvar(h)
        )

    def reparameterize(
        self,
        mu,
        logvar
    ):

        std = torch.exp(
            0.5 * logvar
        )

        eps = torch.randn_like(std)

        return mu + eps * std

    def forward(self, x):

        mu, logvar = self.encode(x)

        z = self.reparameterize(
            mu,
            logvar
        )

        recon = self.decoder(z)

        return recon, mu, logvar


def loss_fn(
    recon,
    x,
    mu,
    logvar
):

    recon_loss = F.mse_loss(
        recon,
        x
    )

    kl = -0.5 * torch.mean(
        1
        + logvar
        - mu.pow(2)
        - logvar.exp()
    )

    return recon_loss + BETA * kl


def prepare_matrix(df):

    sample_ids = df.iloc[:, 0].astype(str)

    X = df.iloc[:, 1:].copy()

    X = np.log1p(X)

    scaler = StandardScaler()

    X_scaled = scaler.fit_transform(X)

    return (
        X_scaled.astype(np.float32),
        sample_ids
    )


def train_vae(X_scaled):

    device = (
        "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )

    dataset = TensorDataset(
        torch.tensor(
            X_scaled,
            dtype=torch.float32
        )
    )

    loader = DataLoader(
        dataset,
        batch_size=BATCH_SIZE,
        shuffle=True
    )

    model = GeneVAE(
        input_dim=X_scaled.shape[1],
        latent_dim=LATENT_DIM
    ).to(device)

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=LEARNING_RATE
    )

    for epoch in range(N_EPOCHS):

        model.train()

        running_loss = 0

        for (batch,) in loader:

            batch = batch.to(device)

            optimizer.zero_grad()

            recon, mu, logvar = model(
                batch
            )

            loss = loss_fn(
                recon,
                batch,
                mu,
                logvar
            )

            loss.backward()

            optimizer.step()

            running_loss += loss.item()

        print(
            f"Epoch {epoch + 1} "
            f"Loss={running_loss / len(loader):.5f}"
        )

    return model


def export_embeddings(
    model,
    X_scaled,
    sample_ids
):

    device = next(
        model.parameters()
    ).device

    X_tensor = torch.tensor(
        X_scaled,
        dtype=torch.float32
    ).to(device)

    model.eval()

    with torch.no_grad():

        mu, _ = model.encode(
            X_tensor
        )

    Z = mu.cpu().numpy()

    Z_df = pd.DataFrame(
        Z,
        columns=[
            f"Z_G{i}"
            for i in range(
                1,
                LATENT_DIM + 1
            )
        ]
    )

    Z_df.insert(
        0,
        "sample_id",
        sample_ids.values
    )

    return Z_df


if __name__ == "__main__":

    gene_matrix = pd.read_parquet(
        "gene_training_matrix.parquet"
    )

    X_scaled, sample_ids = (
        prepare_matrix(
            gene_matrix
        )
    )

    model = train_vae(
        X_scaled
    )

    embeddings = export_embeddings(
        model,
        X_scaled,
        sample_ids
    )

    embeddings.to_parquet(
        "gene_embeddings.parquet",
        index=False
    )

    torch.save(
        model.state_dict(),
        "gene_vae.pt"
    )

    print(
        "Saved gene embeddings."
    )
