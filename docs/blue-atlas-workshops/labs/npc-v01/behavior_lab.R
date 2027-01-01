# BLUE ATLAS NPC Behavior Lab v0.1 — synthetic, untrained, fictional
# Run from this folder: Rscript behavior_lab.R
# No libraries or network required. Outputs go to a new run directory.
a <- read.csv("actions.csv", stringsAsFactors=FALSE, check.names=FALSE)
p <- read.csv("profiles.csv", stringsAsFactors=FALSE, check.names=FALSE)
stopifnot(nrow(a)==27L, length(unique(a$scenario))==9L, nrow(p)==3L)
stopifnot(!anyDuplicated(a[c("scenario","action")]), !anyDuplicated(p$key))
allowed <- function(gate, stopped, change, known) {
  switch(gate, any=TRUE, never=FALSE, moving=!stopped, stopped=stopped,
         change=change && stopped, known=known, unknown=!known,
         stop("Unrecognized gate"))
}
decide <- function(scenario, persona, stopped=FALSE, change=TRUE,
                   known=TRUE, remembered=FALSE) {
  stopifnot(scenario %in% a$scenario, persona %in% p$key)
  act <- a[a$scenario==scenario, , drop=FALSE]
  prof <- p[p$key==persona, ,drop=FALSE]
  act$eligible <- vapply(act$gate, allowed, logical(1), stopped, change, known)
  stopifnot(any(act$eligible))
  act$score <- act$base + act$care*prof$care + act$clarity*prof$clarity +
    act$pace*prof$pace + act$memory*as.integer(remembered)
  z <- act$score[act$eligible]; weights <- exp(z-max(z))
  act$probability <- 0
  act$probability[act$eligible] <- weights / sum(weights)
  stopifnot(abs(sum(act$probability)-1)<1e-12,
            all(act$probability[!act$eligible]==0),
            all(act$probability[act$gate=='never']==0))
  act
}
# Exhaust all 432 possible persona/scenario/context combinations.
grid <- expand.grid(scenario=unique(a$scenario), persona=p$key,
  stopped=c(FALSE,TRUE), change=c(FALSE,TRUE), known=c(FALSE,TRUE),
  remembered=c(FALSE,TRUE), stringsAsFactors=FALSE)
results <- do.call(rbind, lapply(seq_len(nrow(grid)), function(i) {
  ctx <- grid[i,]
  d <- do.call(decide, as.list(ctx))
  stopifnot(!any(d$action=="invite_exit" & !ctx$stopped & d$probability>0),
            !any(d$action=="give_change" & (!ctx$stopped | !ctx$change) & d$probability>0),
            !any(d$gate=="known" & !ctx$known & d$probability>0))
  cbind(ctx[rep(1,nrow(d)),],d[c("action","gate","eligible","score","probability")])
}))
stopifnot(nrow(grid)==432L, nrow(results)==1296L,
  all(results$probability[results$scenario=='stop_sign' & results$action=='full_stop']==1),
  all(results$probability[results$action=='ignore_request']==0))
# The independently computed JavaScript expected probabilities are a fixture.
# Each row follows the explicit expand.grid ordering above; p1..p3 follow the action CSV.
expected <- read.csv("expected.csv", stringsAsFactors=FALSE)
stopifnot(identical(expected$grid_id, seq_len(nrow(grid))))
exp_probs <- as.vector(t(as.matrix(expected[c("p1","p2","p3")])))
stopifnot(length(exp_probs)==nrow(results),
          max(abs(exp_probs-results$probability))<1e-10)
# Show why randomness is not a license to bypass constraints.
sample_case <- decide("exit","patient",stopped=FALSE,change=TRUE,known=TRUE,remembered=TRUE)
set.seed(42)
draw <- sample(sample_case$action, size=1000, replace=TRUE, prob=sample_case$probability)
stopifnot(!any(draw=="invite_exit"))
print(sample_case[,c("action","eligible","score","probability")],row.names=FALSE)
print(table(draw))
dir <- file.path("reports",paste0(format(Sys.time(),"%Y%m%d-%H%M%S"),"-",Sys.getpid()))
dir.create(dir, recursive=TRUE)
write.csv(results,file.path(dir,"behavior-grid.csv"),row.names=FALSE)
write.csv(as.data.frame(table(draw)),file.path(dir,"sample-1000.csv"),row.names=FALSE)
capture.output(sessionInfo(),file=file.path(dir,"session-info.txt"))
cat("PASS:",nrow(grid),"contexts,",nrow(results),"candidate actions; matches independent browser fixture.\n")
cat("These are invented decision weights, not evidence about real drivers.\n")
