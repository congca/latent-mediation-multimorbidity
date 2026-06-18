import pandas as pd


PHENOTYPE_COLUMNS = [
    "income",
    "education",
    "smoking",
    "alcohol",
    "mental_health",
    "loneliness",
    "literacy",
    "social"
]


def recode_income(x):

    if pd.isna(x):
        return None

    x = str(x).strip()

    return x


def recode_education(x):

    if pd.isna(x):
        return None

    return str(x).strip()


def build_phenotype_matrix(df):

    out = df.copy()

    if "income" in out.columns:
        out["income"] = (
            out["income"]
            .apply(recode_income)
        )

    if "education" in out.columns:
        out["education"] = (
            out["education"]
            .apply(recode_education)
        )

    keep = [
        c
        for c in PHENOTYPE_COLUMNS
        if c in out.columns
    ]

    return out[keep]


if __name__ == "__main__":

    survey_df = pd.read_parquet(
        "survey_responses.parquet"
    )

    phenotype_matrix = (
        build_phenotype_matrix(
            survey_df
        )
    )

    phenotype_matrix.to_parquet(
        "phenotype_matrix.parquet",
        index=False
    )

    print(
        "Saved phenotype matrix:",
        phenotype_matrix.shape
    )
