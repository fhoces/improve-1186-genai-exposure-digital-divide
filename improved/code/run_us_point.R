# Computes the public part of Figure 1 with the authors' own lines.
# The four scripts of folder 01_Country_level_GenAI_exposure are read from the authors' package and evaluated without
# a change, except that the lines that read private survey files are left out:
#   01-estimating_ISCO_averages.R: only lines 1-28 (exposure index) and 270-385 (PIAAC). Out: GLD, LABLAC, WAEMU.
#   03-graphs.R: lines 1-76 and 129-247. Out: 77-128 (3-digit step, which needs GLD and WAEMU weights), 248 on.
# Added here: the paths, the .rds copies of the PIAAC csv files (the authors shipped neither the copies nor a script
# that makes them), an empty national_3d_avg in place of lines 77-128, and the export of the table behind the figure.
# Usage: Rscript run_us_point.R <authors' Reproducibility_package> <PIAAC csv folder> <run folder> <output folder> [R library]
a <- commandArgs(TRUE); pkg <- a[1]; piaac <- a[2]; run <- a[3]; out <- a[4]
if (length(a) > 4) .libPaths(c(a[5], .libPaths()))
suppressWarnings(suppressPackageStartupMessages(for (p in c("dplyr","tidyr","readxl","haven","stringr","fastDummies",
  "FNN","purrr","ggplot2","ggthemes","ggrepel","scales","countrycode","openxlsx")) library(p, character.only = TRUE)))
options(readr.show_progress = FALSE, dplyr.summarise.inform = FALSE)
unlink(run, recursive = TRUE)
data_dir <- file.path(run, "Data", "Raw"); cleaned_data_dir <- file.path(run, "Data", "Cleaned"); graphs_dir <- file.path(run, "Outputs")
for (d in c(file.path(data_dir, "PIAAC"), file.path(cleaned_data_dir, "mean_exposure_isco_all"), file.path(cleaned_data_dir, "knn_algorithm"),
            file.path(graphs_dir, "Main", "Figures", "avg_country_exposure"), out)) dir.create(d, recursive = TRUE, showWarnings = FALSE)
invisible(file.copy(file.path(pkg, "Data", "Raw", "Other"), data_dir, recursive = TRUE))

for (f in list.files(piaac, "^prg...p2\\.csv$")) {
  h <- gsub('"', "", strsplit(readLines(file.path(piaac, f), 1, warn = FALSE), ";")[[1]])
  x <- read.csv(file.path(piaac, f), sep = ";", fileEncoding = "latin1",
                colClasses = ifelse(tolower(h) %in% c("isco08_c", "spfwt0"), "character", "NULL"))
  x$SPFWT0 <- as.numeric(x$SPFWT0); stopifnot(nrow(x) > 1000, !anyNA(x$SPFWT0))
  saveRDS(x, file.path(data_dir, "PIAAC", sub("csv$", "rds", f)))
}

src <- file.path(pkg, "Codes", "01_Country_level_GenAI_exposure")
expected <- c("00-preparing-GenAI-exposure.R" = "b642d1f4f2ff98840816d2fb7fc6d02d6f1c16822930cfa24a36b814e8c328f9",
              "01-estimating_ISCO_averages.R" = "6b2d2b40b1e7fe40cbe0cc24d45cfa397c1c2e073d2cdeef42d45b3cd668a64a",
              "02-knn-closest_match(ILO-exercise).R" = "85d5534621c52bc3101d39d81009f9ffcc4a3bc3fa1a68a3751a45710e7c7cef",
              "03-graphs.R" = "43c9849e55ff6caf2a593f2ed3dd97f8c79cc6edcc05dfcfb49cf78c650d9cc2")
run_lines <- function(f, keep = NULL) {
  p <- file.path(src, f); L <- readLines(p, warn = FALSE)
  h <- substr(system2("shasum", c("-a", "256", shQuote(p)), stdout = TRUE), 1, 64)
  if (h != expected[[f]]) stop(f, ": not the version used here (sha256 ", h, ")")
  if (!is.null(keep)) L <- L[keep]
  source(textConnection(L), local = globalenv(), echo = FALSE)
  cat(f, ":", length(L), "lines of the authors evaluated\n")
}
run_lines("00-preparing-GenAI-exposure.R")
run_lines("01-estimating_ISCO_averages.R", c(1:28, 270:385))
cat("countries with 4-digit means from public files:", sub("_national.*", "", list.files(file.path(cleaned_data_dir, "mean_exposure_isco_all"), "national")), "\n")
run_lines("02-knn-closest_match(ILO-exercise).R")
run_lines("03-graphs.R", 1:76)
national_3d_avg <- tibble()
run_lines("03-graphs.R", 129:247)
res <- Country_exposure_db %>% left_join(Knn_match, by = "countrycode")
write.csv(res, file.path(out, "country_exposure.csv"), row.names = FALSE)
invisible(file.copy(file.path(graphs_dir, "Main", "Figures", "avg_country_exposure", "fig1_exposed_vs_GDP.jpg"), file.path(out, "fig1_public_part.jpg"), overwrite = TRUE))
u <- res[res$countrycode == "USA", ]
cat(sprintf("United States: donor %s, exposed %.4f percent of employment\n", u$closest_match, u$Exposed))
