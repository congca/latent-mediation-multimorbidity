import hail as hl

OUT_DIR = "results"

mt = hl.read_matrix_table(
    f"{OUT_DIR}/07_qc_mt.mt"
)

gene_burden_mt = mt.group_rows_by(
    mt.gene
).aggregate(

    burden_count=hl.agg.sum(
        hl.int(
            mt.GT.n_alt_alleles() > 0
        )
    ),

    carrier=hl.agg.any(
        mt.GT.n_alt_alleles() > 0
    )
)

gene_burden_mt.write(
    f"{OUT_DIR}/09_gene_burden.mt",
    overwrite=True
)

print(
    gene_burden_mt.count_rows(),
    gene_burden_mt.count_cols()
)
