---
title: Tools
---

## Bioinformatics

Computational Cancers Genomics

![](../../assets/media/2020-03-slide12.png)

Our approach consists in using **state of the art computational methods** to analyse omics data. We are very committed to open science and therefore implement, document, and release as ***open-source*** projects to the community everything we produce. Our tools rely on the most recent informatics technologies ([GitHub](https://github.com), ([Bio](https://bioconda.github.io))[conda](https://conda.io/en/latest/index.html), [Docker](http://docker.com), [Singularity](https://www.sylabs.io), [circleCI](http://circleci.com), [Nextflow](http://nextflow.io)) to ensure a perfect reproducibility of results, scalability–from individual computers to large high-performance computing facilities–, and portability to suit a maximal range of platforms (Di Tommaso *et al. Nature Biotechnol*ogy 2017). All our pipelines are available at <https://github.com/IARCbioinfo>.

When we design bioinformatics pipelines we adhere to the [KISS](https://en.wikipedia.org/wiki/KISS_principle) principle (« keep it simple, stupid »): most systems work best if they are kept simple. For this reason we try to have pipelines that do only one task (e.g. DNA sequencing alignment) but do it well rather than having a single « genomics pipeline » that would do everything automatically but that would be hard to read, to maintain, and not modular.

We have set up **best-practices pipelines** to pre-process **WGS, RNA-seq, and methylation array data**. These pipelines include pre-processing steps for each data type (e.g., sequence alignment and base quality score recalibration, array signal normalization) and rigorous quality control at each step (e.g., sequence quality, GC content, duplication, array control probes).

![](../../assets/media/2019-08-fig1-1.png)

Multi-omic data pre-processing workflow. Bold, steps; gray, software; blue, public repository of each sub-workflow

Furthermore, we have set up the analysis pipelines to call single nucleotide variants and indels, copy number variants, genomic rearrangements, gene fusions, and to perform gene and transcript-level expression quantification and methylation quantification.

![](../../assets/media/2019-08-fig2-1.png)

Multi-omic alteration calling workflow

Finally, we have also developed the supervised and unsupervised methods to perform integration of multi-omic datasets (also available at <https://github.com/IARCbioinfo>).

### BIOINFORMATICS PIPELINES

### WGS

- [alignment-nf](https://github.com/IARCbioinfo/alignment-nf)
- [fastqc-nf](https://github.com/IARCbioinfo/fastqc-nf)
- [bam2cram-nf](https://github.com/IARCbioinfo/bam2cram-nf)
- [NGSCheckMate-nf](https://github.com/IARCbioinfo/NGSCheckMate-nf)
- [mutect-nf](https://github.com/IARCbioinfo/mutect-nf)
- [strelka2-nf](https://github.com/IARCbioinfo/strelka2-nf)
- [vcf_normalization-nf](https://github.com/IARCbioinfo/vcf_normalization-nf)
- [table_annovar-nf](https://github.com/IARCbioinfo/table_annovar-nf)
- [purple-nf](https://github.com/IARCbioinfo/purple-nf)
- [facets-nf](https://github.com/IARCbioinfo/facets-nf)
- [sv_somatic_cns-nf](https://github.com/IARCbioinfo/sv_somatic_cns-nf)
- [ampliconarchitect-nf](https://github.com/IARCbioinfo/ampliconarchitect-nf)

### RNAseq

- [RNAseq-nf](https://github.com/IARCbioinfo/RNAseq-nf)
- [abra-nf](https://github.com/IARCbioinfo/abra-nf)
- [BQSR-nf](https://github.com/IARCbioinfo/BQSR-nf)
- [RNAseq-transcript-nf](https://github.com/IARCbioinfo/RNAseq-transcript-nf)
- [RNAseq-fusion-nf](https://github.com/IARCbioinfo/RNAseq-fusion-nf)
- [strelka2-nf](https://github.com/IARCbioinfo/strelka2-nf)
- [quantiseq-nf](https://github.com/IARCbioinfo/quantiseq-nf)

### Methylation

- [Methylation_analysis_scripts](https://github.com/IARCbioinfo/Methylation_analysis_scripts)

### Data integration

- [Integration_analysis_scripts](https://github.com/IARCbioinfo/integration_analysis_scripts)
