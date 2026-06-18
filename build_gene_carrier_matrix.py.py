#!/usr/bin/env python
# coding: utf-8

import os
import time
import pandas as pd
import hail as hl

# INIT

try:
    hl.stop()
except:
    pass

bucket = os.getenv("WORKSPACE_BUCKET")
wgs_vds_path = os.getenv("WGS_VDS_PATH")

OUT_DIR = f"{bucket}/results/omim_plp"
TMP_DIR = f"{bucket}/tmp"

hl.init(
    tmp_dir=TMP_DIR,
    default_reference="GRCh38"
)

fs = hl.current_backend().fs()

# HELPERS

def clean_path(path):

    try:

        if fs.exists(path):

            try:
                fs.rmtree(path)

            except:
                fs.remove(path)

    except:
        pass

# LOAD OMIM GENE LIST

print("\nLoading OMIM genes...")

gene_df = pd.read_csv(
    "omim_genes(2).csv"
)

# expected:
# gene_symbol

gene_set = set(
    gene_df.iloc[:,0]
    .astype(str)
    .tolist()
)

print(
    "Total OMIM genes:",
    len(gene_set)
)

# LOAD GENE ANNOTATION

print("\nLoading gene annotation...")

ann_gene_df = pd.read_csv(
    "gene_annotation(4).csv"
)

# expected:
# gene chr start end

ann_gene_df = ann_gene_df[
    ann_gene_df["gene"].isin(gene_set)
]

print(
    "Genes with intervals:",
    ann_gene_df.shape[0]
)

# FIX CONTIGS

ann_gene_df["chr"] = (
    ann_gene_df["chr"]
    .astype(str)
)

ann_gene_df.loc[
    ~ann_gene_df["chr"].str.startswith("chr"),
    "chr"
] = (
    "chr" +
    ann_gene_df.loc[
        ~ann_gene_df["chr"].str.startswith("chr"),
        "chr"
    ]
)

# BUILD INTERVALS

ann_gene_df["interval"] = (

    ann_gene_df["chr"] + ":" +

    ann_gene_df["start"].astype(str) +

    "-" +

    ann_gene_df["end"].astype(str)
)

intervals = [

    hl.parse_locus_interval(
        x,
        reference_genome="GRCh38"
    )

    for x in ann_gene_df["interval"]
]

print(
    "Total intervals:",
    len(intervals)
)

# LOAD VDS

print("\nLoading AoU WGS VDS...")

vds = hl.vds.read_vds(
    wgs_vds_path
)

mt = vds.variant_data

# BASIC QC ONLY

print("\nApplying PASS filter...")

if "filters" in list(mt.row):

    mt = mt.filter_rows(
        hl.len(mt.filters) == 0
    )

# SPLIT MULTIALLELICS

print("\nSplitting multiallelics...")

mt = hl.split_multi_hts(mt)

# FILTER INTERVALS

print("\nFiltering OMIM intervals...")

mt = hl.filter_intervals(
    mt,
    intervals
)

# CHECKPOINT IMMEDIATELY

checkpoint_mt = (
    f"{OUT_DIR}/tmp_region.mt"
)

clean_path(checkpoint_mt)

print("\nCheckpointing region MT...")

mt = mt.checkpoint(
    checkpoint_mt,
    overwrite=True
)

# COUNT

print("\nCounting dimensions...")

print(
    "Samples:",
    mt.count_cols()
)

print(
    "Variants:",
    mt.count_rows()
)

# SAVE REGION MT

region_mt = (
    f"{OUT_DIR}/omim_region.mt"
)

clean_path(region_mt)

mt.write(
    region_mt,
    overwrite=True
)

print("\nSaved region MT")

# LOAD AOU ANNOTATION TABLE

print("\nLoading annotation table...")

ann_ht = hl.read_table(
    annotation_ht_path
)

# IMPORTANT:
# inspect schema first
#
# ann_ht.describe()

# KEY ANNOTATION TABLE

ann_ht = ann_ht.key_by(
    "locus",
    "alleles"
)

# ANNOTATE VARIANTS

print("\nAnnotating variants...")

mt = mt.annotate_rows(
    ann = ann_ht[mt.row_key]
)

# REMOVE MISSING

mt = mt.filter_rows(
    hl.is_defined(mt.ann)
)

# KEEP MANE TRANSCRIPTS

print("\nFiltering MANE transcripts...")

mt = mt.filter_rows(

    (mt.ann.mane_status == "MANE Select") |

    (mt.ann.mane_status == "MANE Plus Clinical")
)

# REMOVE UPSTREAM/DOWNSTREAM

bad_consequences = hl.set([

    "upstream_gene_variant",

    "downstream_gene_variant"
])

mt = mt.filter_rows(

    ~bad_consequences.contains(
        mt.ann.consequence
    )
)

# CLINVAR P/LP

valid_clinvar = hl.set([

    "Pathogenic",

    "Likely_pathogenic",

    "Pathogenic/Likely_pathogenic"
])

mt = mt.filter_rows(

    valid_clinvar.contains(
        mt.ann.clinvar_sig
    )
)

# REMOVE AMBIGUOUS LABELS

bad_terms = hl.set([

    "risk_factor",

    "uncertain_significance",

    "likely_allele",

    "association",

    "protective",

    "drug_response",

    "conflicting"
])

# IMPORTANT:
# adjust field name based on schema

mt = mt.filter_rows(

    ~hl.any(

        lambda x:
            bad_terms.contains(x),

        mt.ann.clinvar_conflicts
    )
)

# OPTIONAL:
# REMOVE MC1R

mt = mt.filter_rows(
    mt.ann.gene_symbol != "MC1R"
)

# OPTIONAL:
# EPCAM deletion only

mt = mt.filter_rows(

    (mt.ann.gene_symbol != "EPCAM") |

    (
        mt.ann.svtype == "DEL"
    )
)

# CHECKPOINT AGAIN

checkpoint_plp = (
    f"{OUT_DIR}/tmp_plp.mt"
)

clean_path(checkpoint_plp)

mt = mt.checkpoint(
    checkpoint_plp,
    overwrite=True
)

# FINAL COUNTS

print("\nFinal dimensions:")

print(
    "P/LP variants:",
    mt.count_rows()
)

print(
    "Samples:",
    mt.count_cols()
)

# CARRIER STATUS

print("\nCreating carrier matrix...")

mt = mt.annotate_entries(

    carrier = hl.or_else(

        mt.LGT.n_alt_alleles() > 0,

        False
    )
)

# KEEP ONLY CARRIERS

mt = mt.filter_entries(
    mt.carrier
)

# GENE-LEVEL COLLAPSE

print("\nCollapsing to gene-level...")

mt_gene = mt.group_rows_by(

    gene = mt.ann.gene_symbol

).aggregate(

    carrier = hl.int(

        hl.agg.any(
            mt.carrier
        )
    )
)

# SAVE GENE MATRIX

gene_mt = (
    f"{OUT_DIR}/gene_carriers.mt"
)

clean_path(gene_mt)

mt_gene.write(
    gene_mt,
    overwrite=True
)

# SAMPLE COUNTS

print("\nGenerating sample burden counts...")

sample_ht = mt_gene.annotate_cols(

    n_plp_genes = hl.agg.sum(
        mt_gene.carrier
    )

).cols()

sample_out = (
    f"{OUT_DIR}/sample_plp_counts.tsv.bgz"
)

sample_ht.export(sample_out)

# EXPORT VARIANT TABLE

variant_ht = mt.rows()

variant_ht = variant_ht.select(

    gene = variant_ht.ann.gene_symbol,

    transcript = variant_ht.ann.transcript,

    consequence = variant_ht.ann.consequence,

    clinvar = variant_ht.ann.clinvar_sig
)

variant_out = (
    f"{OUT_DIR}/plp_variants.tsv.bgz"
)

variant_ht.export(
    variant_out
)

print("\nDONE")