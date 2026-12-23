# Which country is nearest to the United States, computed without the authors' lines (base R; country names matched by
# the countrycode package, where the authors match them by hand). It follows the description on PDF page 12 of the paper:
# employment shares of the nine broad occupations, internet use, region, log income per head and log population, latest
# year of each, all standardized; Euclidean distance; donors are the 29 countries listed in the authors' script.
# The authors drop one region dummy; the paper does not say so, and each possible drop is tried here.
# Usage: Rscript check_donor.R <Reproducibility_package> <output text file> [R library]
a <- commandArgs(TRUE); if (length(a) > 2) .libPaths(c(a[3], .libPaths()))
other <- file.path(a[1], "Data", "Raw", "Other")
iso <- function(x) countrycode::countrycode(x, "country.name", "iso3c", custom_match = c(Kosovo = "XKX"), warn = FALSE)
s <- as.data.frame(readxl::read_xlsx(file.path(other, "Country_emp_by_occupation_ILO.xlsx"), guess_max = 1e5))
s <- s[!is.na(s$obs_value), ]; s$g <- sub(".*: ([0-9]).*", "\\1", s$classif1.label); s$c <- iso(s$ref_area.label)
W <- tapply(s$obs_value, list(s$c, s$g), sum); W <- W / rowSums(W, na.rm = TRUE)
k <- as.data.frame(readRDS(file.path(other, "WDI_Knn_indicators_2024.rds"))); k <- k[k$iso3c %in% rownames(W), ]; k <- k[order(k$iso3c, k$year), ]
latest <- function(v) { u <- k[!is.na(k[[v]]), ]; u <- u[!duplicated(u$iso3c, fromLast = TRUE), ]; u[[v]][match(rownames(W), u$iso3c)] }
region <- latest("region"); region[rownames(W) == "CZE"] <- "Europe & Central Asia"; region[rownames(W) == "VNM"] <- "East Asia & Pacific"; region[rownames(W) == "SOM"] <- "Sub-Saharan Africa"
X <- cbind(W, net = latest("internet_use"), gdp = log(latest("GDP_pc_PPP")), pop = log(latest("total_pop")))
R <- sapply(sort(unique(na.omit(region))), function(r) as.numeric(region == r))
script <- paste(readLines(file.path(a[1], "Codes", "01_Country_level_GenAI_exposure", "02-knn-closest_match(ILO-exercise).R"), warn = FALSE), collapse = " ")
pool <- sub(".*ava_countries <- c\\(([^)]*)\\).*", "\\1", script); pool <- regmatches(pool, gregexpr("[A-Z]{3}", pool))[[1]]
out <- character()
for (d in c("none", colnames(R))) {
  Z <- cbind(X, R[, colnames(R) != d]); Z <- scale(Z[complete.cases(Z), ]); p <- intersect(pool, rownames(Z))
  dist <- sort(sqrt(colSums((t(Z[p, ]) - Z["USA", ])^2)))
  out <- c(out, sprintf("region left out: %-28s %d countries, %d donors; nearest to the United States: %s", d, nrow(Z), length(p),
                        paste(sprintf("%s %.3f", names(dist)[1:3], dist[1:3]), collapse = ", ")))
}
writeLines(out, a[2]); cat(out, sep = "\n")
