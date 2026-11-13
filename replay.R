# Regenerate the supplementary survey dataset of PMC11850859 in base R: set.seed(123), runif(), sample(), rnorm().
#
# The paper does not name its software. This script needs no extra packages and gives the same
# values as replay.py (which rebuilds R's stream in NumPy). Tested with R 4.3.3.
#
# Recipe (the seven correlated variables are drawn like MASS::mvrnorm(n, rep(0, 7), COR), written out
# here so that the sign of each eigenvector can be fixed; see README.md, "Technical notes"):
#   set.seed(123); n <- 1500
#   age <- round(runif(n, 18, 25)); gender, university, major, background, region <- sample(...)
#   x <- 7 correlated standard normals; smuis = 3.8 + 0.5 x1; ... (means and SDs below)
#
# Run:  Rscript replay.R     (exits non-zero if any claimed cell fails to reproduce)

d <- read.csv("PMC11850859-social-media-survey.csv", encoding = "UTF-8", colClasses = "character")
n <- 1500
set.seed(123)
gen <- list()
gen$age        <- 18 + 7 * runif(n)           # printed as round(): runif(n, 18, 25) is 18 + 7 * runif(n)
gen$gender     <- sample(c("Male", "Female"), n, replace = TRUE)
gen$university <- sample(c("Peking", "Tsinghua", "Fudan", "Shanghai Jiao Tong", "Sichuan", "Xi'an Jiaotong",
                           "Wuhan", "Sun Yat-sen"), n, replace = TRUE)
gen$major      <- sample(c("STEM", "Humanities", "Social Sciences", "Vocational"), n, replace = TRUE)
gen$background <- sample(c("Urban", "Rural"), n, replace = TRUE, prob = c(0.6, 0.4))
gen$region     <- sample(c("Eastern", "Central", "Western"), n, replace = TRUE, prob = c(0.5, 0.3, 0.2))

vars <- c("smuis", "dass_depression", "physical_activity", "dass_anxiety", "sleep_quality", "individualism",
          "academic_stress")
mean_ <- c(3.8, 14, 2145, 13, 6.8, 3.9, 2.9)
sd_   <- c(0.5, 3, 400, 3, 1, 0.3, 0.3)
COR <- diag(7)
up <- list(c(1, 2, .3), c(1, 3, -.2), c(1, 4, .3), c(1, 5, .3), c(1, 6, -.2), c(1, 7, .2),
           c(2, 3, -.1), c(2, 4, .7), c(2, 5, -.2), c(2, 6, -.1), c(2, 7, .2),
           c(3, 4, -.2), c(3, 5, -.2), c(3, 6, .1), c(3, 7, -.1),
           c(4, 5, -.3), c(4, 6, -.2), c(4, 7, .3), c(5, 6, .1), c(5, 7, -.2), c(6, 7, -.1))
for (u in up) COR[u[1], u[2]] <- COR[u[2], u[1]] <- u[3]
e <- eigen(COR, symmetric = TRUE)
V <- e$vectors
# eigenvector signs are free (LAPACK): the loading on this variable's row must have this sign
anchor_row  <- c(4, 5, 6, 7, 3, 1, 4)
anchor_sign <- c(-1, 1, -1, -1, -1, 1, -1)
for (k in 1:7) if (sign(V[anchor_row[k], k]) != anchor_sign[k]) V[, k] <- -V[, k]
x <- matrix(rnorm(7 * n), n)                           # column k is the k-th block of 1500 normals
y <- t(V %*% diag(sqrt(e$values), 7) %*% t(x))
for (j in 1:7) gen[[vars[j]]] <- mean_[j] + sd_[j] * y[, j]

integer_cols <- c("age", "dass_depression", "physical_activity", "dass_anxiety", "sleep_quality")
text_cols <- c("gender", "university", "major", "background", "region")
ok <- 0; tot <- 0
for (col in c("age", text_cols, vars)) {
  pub <- d[[col]]
  if (col %in% text_cols) {
    hit <- pub == gen[[col]]
  } else if (col %in% integer_cols) {
    hit <- as.numeric(pub) == round(gen[[col]])
  } else {
    p <- as.numeric(pub)
    unit <- 10^(floor(log10(abs(p))) - 14)             # the 15th significant digit
    hit <- abs(p - gen[[col]]) <= 2 * unit
  }
  cat(sprintf("%-18s %d of %d reproduced\n", col, sum(hit), n))
  ok <- ok + sum(hit); tot <- tot + n
}
cat(sprintf("\n%d of %d claimed cells reproduced in R.\n", ok, tot))
quit(status = if (ok == tot) 0 else 1)
