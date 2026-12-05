#!/usr/bin/env Rscript
# Differential expression for TCGA-LUAD with DESeq2.
#
# Usage:
#   Rscript R/deseq2.R <counts.tsv.gz> <samples.csv> <output_dir>

suppressPackageStartupMessages({
  library(DESeq2)
  library(jsonlite)
})

args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 3) {
  stop("Usage: Rscript R/deseq2.R <counts.tsv.gz> <samples.csv> <output_dir>")
}

counts_path <- args[[1]]
samples_path <- args[[2]]
output_dir <- args[[3]]
dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)

counts_raw <- read.delim(gzfile(counts_path), check.names = FALSE)
gene_info <- counts_raw[, c("gene_id", "gene_name")]
count_matrix <- as.matrix(counts_raw[, -(1:3)])
rownames(count_matrix) <- counts_raw$gene_id
storage.mode(count_matrix) <- "integer"

samples <- read.csv(samples_path, check.names = FALSE)
rownames(samples) <- samples$sample
common <- intersect(colnames(count_matrix), rownames(samples))
count_matrix <- count_matrix[, common, drop = FALSE]
samples <- samples[common, , drop = FALSE]

samples <- samples[!is.na(samples$sex) & !is.na(samples$age), , drop = FALSE]
samples$condition <- factor(samples$condition, levels = c("normal", "tumor"))
samples$sex <- factor(samples$sex)
samples$age <- as.numeric(scale(samples$age))

if (nlevels(samples$condition) != 2) {
  stop("Both tumour and normal samples are required")
}

dds <- DESeqDataSetFromMatrix(
  countData = count_matrix[, rownames(samples), drop = FALSE],
  colData = samples,
  design = ~ condition + sex + age
)

keep <- rowSums(counts(dds) >= 10) >= 0.2 * ncol(dds)
dds <- dds[keep, ]
dds <- DESeq(dds, quiet = TRUE)

res <- results(dds, contrast = c("condition", "tumor", "normal"), alpha = 0.05)
coef_name <- resultsNames(dds)[grep("condition_tumor_vs_normal", resultsNames(dds))]
if (length(coef_name) == 1) {
  res <- lfcShrink(dds, coef = coef_name, type = "apeglm", useReplaced = TRUE, quiet = TRUE)
}

result_table <- data.frame(
  gene_id = rownames(res),
  gene_name = gene_info$gene_name[match(rownames(res), gene_info$gene_id)],
  as.data.frame(res),
  check.names = FALSE
)
write.table(
  result_table,
  gzfile(file.path(output_dir, "deseq2_results.tsv.gz")),
  sep = "\t", quote = FALSE, row.names = FALSE
)

vsd <- vst(dds, blind = FALSE)
vst_matrix <- assay(vsd)
gene_variance <- apply(vst_matrix, 1, var)
top_n <- min(2000, length(gene_variance))
top_genes <- order(gene_variance, decreasing = TRUE)[seq_len(top_n)]
vst_export <- data.frame(
  gene_id = rownames(vst_matrix)[top_genes],
  vst_matrix[top_genes, , drop = FALSE],
  check.names = FALSE
)
write.table(
  vst_export,
  gzfile(file.path(output_dir, "vst_top2000.tsv.gz")),
  sep = "\t", quote = FALSE, row.names = FALSE
)

size_factors <- data.frame(
  sample = names(sizeFactors(dds)),
  size_factor = as.numeric(sizeFactors(dds))
)
write.csv(size_factors, file.path(output_dir, "size_factors.csv"), row.names = FALSE)

significant <- !is.na(result_table$padj) & result_table$padj < 0.05
summary <- list(
  n_samples = ncol(dds),
  n_tumour = sum(samples$condition == "tumor"),
  n_normal = sum(samples$condition == "normal"),
  n_genes_input = nrow(count_matrix),
  n_genes_tested = nrow(dds),
  n_significant_fdr_0_05 = sum(significant),
  n_up_fdr_0_05_abs_lfc_1 = sum(significant & result_table$log2FoldChange >= 1, na.rm = TRUE),
  n_down_fdr_0_05_abs_lfc_1 = sum(significant & result_table$log2FoldChange <= -1, na.rm = TRUE),
  design = "~ condition + sex + age",
  contrast = "tumor vs normal",
  shrinkage = "apeglm",
  r_version = R.version.string,
  deseq2_version = as.character(packageVersion("DESeq2")),
  apeglm_version = as.character(packageVersion("apeglm")),
  generated_at = format(Sys.time(), "%Y-%m-%dT%H:%M:%SZ", tz = "UTC")
)
write_json(summary, file.path(output_dir, "deseq2_summary.json"), pretty = TRUE, auto_unbox = TRUE)
writeLines(capture.output(sessionInfo()), file.path(output_dir, "session_info.txt"))
