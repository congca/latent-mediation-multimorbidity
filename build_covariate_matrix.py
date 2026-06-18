import pandas as pd

VARIABLE_MAP = {
    "income": "income",
    "education": "education",
    "smoking": "smoking",
    "alcohol": "alcohol",
    "mental_health": "mental_health",
    "loneliness": "loneliness",
    "literacy": "literacy",
    "social": "social",
}


def recode_income(x):
    if pd.isna(x):
        return None

    x = str(x).lower()

    if "less" in x or "10" in x:
        return "Low"

    if "25" in x or "50" in x:
        return "Middle"

    return "High"


def recode_smoking(row):

    smoking_freq = str(
        row.get("smoking_freq", "")
    ).lower()

    smoking_100 = str(
        row.get("smoking_100", "")
    ).lower()

    if (
        "every" in smoking_freq
        or "some" in smoking_freq
        or smoking_100 == "yes"
    ):
        return 1

    return 0


def build_covariates(df):

    out = df.copy()

    if "income" in out.columns:
        out["income_cat"] = (
            out["income"]
            .apply(recode_income)
        )

    if (
        "smoking_freq" in out.columns
        and "smoking_100" in out.columns
    ):
        out["smoking"] = (
            out.apply(
                recode_smoking,
                axis=1
            )
        )

    if (
        "alcohol_freq" in out.columns
        and "alcohol" not in out.columns
    ):
        out["alcohol"] = out["alcohol_freq"]

    keep = [
        "income",
        "income_cat",
        "education",
        "smoking",
        "alcohol",
        "mental_health",
        "loneliness",
        "literacy",
        "social",
        "gender",
        "race",
        "bmi",
        "sbp",
        "dbp",
        "glucose",
        "hba1c",
        "cholesterol",
        "triglycerides",
    ]

    keep = [c for c in keep if c in out.columns]

    return out[keep]


if __name__ == "__main__":

    survey_df = pd.read_parquet(
        "survey_features.parquet"
    )

    covariates = build_covariates(
        survey_df
    )

    covariates.to_parquet(
        "covariate_matrix.parquet",
        index=False
    )

    print("Saved:", covariates.shape)
