# Gene burden construction from All of Us WGS data

Scripts used to build gene-level carrier matrices from All of Us whole-genome sequencing data.

The workflow starts from the All of Us VDS, applies standard variant filtering, joins external annotations, and collapses variant-level information into gene-level carrier indicators. The resulting matrices were used as genomic features in downstream analyses.

This repository does not contain participant-level data.

## Files

build_gene_carrier_matrix.py

Main analysis script.

Expected local inputs:

omim_genes.csv
gene_annotation.csv

Additional annotation resources are loaded from the All of Us workspace.

## Notes

The code was developed in the All of Us Researcher Workbench and assumes access to Hail and All of Us genomic resources.

Workspace paths are defined through environment variables and may need to be adapted for other environments.

## Output

gene_carriers.mt
sample_plp_counts.tsv.bgz
plp_variants.tsv.bgz

## Data access

The underlying genomic data are available only to approved researchers through the All of Us Research Program.
