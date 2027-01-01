# BASE R: BLUE ATLAS Fare, Memory and Hearth Loop v0.2
# Run in this folder with Rscript fare_hearth.R; no packages.
parse_state <- function(k) {
  x <- strsplit(k, "|", fixed=TRUE)[[1]]
  stopifnot(length(x)==5L)
  list(phase=x[1], fare=x[2], request=x[3]=="1",
       terminal=x[4]=="1", outcome=x[5])
}
state_key <- function(s) paste(s$phase,s$fare,as.integer(s$request),
                               as.integer(s$terminal),s$outcome,sep="|")
transition <- function(s,event) {
  original <- s
  allowed <- TRUE
  onboard <- s$phase %in% c("riding","traffic_stop","safe_stop","terminal")
  if (event=="board") {
    if(s$phase!="hearth") allowed <- FALSE else
      s <- list(phase="riding",fare="unpaid",request=FALSE,terminal=FALSE,outcome="none")
  } else if(event=="pay") {
    if(!onboard || s$fare!="unpaid") allowed <- FALSE else s$fare <- "paid"
  } else if(event=="remind") {
    allowed <- onboard && s$fare=="unpaid"
  } else if(event=="press_stop") {
    if(!onboard || s$phase=="terminal") allowed <- FALSE else s$request <- TRUE
  } else if(event=="cancel_request") {
    if(!onboard || !s$request) allowed <- FALSE else s$request <- FALSE
  } else if(event=="stop_sign") {
    if(s$phase!="riding") allowed <- FALSE else s$phase <- "traffic_stop"
  } else if(event=="continue") {
    if(!(s$phase %in% c("traffic_stop","safe_stop")) ||
       (s$phase=="safe_stop" && s$request)) allowed <- FALSE else s$phase <- "riding"
  } else if(event=="arrive_safe") {
    if(!(s$phase %in% c("riding","traffic_stop"))) allowed <- FALSE else s$phase <- "safe_stop"
  } else if(event=="arrive_terminal") {
    if(!(s$phase %in% c("riding","traffic_stop","safe_stop")) ||
       s$request) allowed <- FALSE else {
      s$phase <- "terminal"; s$terminal <- TRUE
    }
  } else if(event=="exit") {
    if(!(s$phase %in% c("safe_stop","terminal"))) allowed <- FALSE else {
      s$phase <- "offboard"; s$request <- FALSE
      s$outcome <- paste0(if(s$fare=="paid") "paid_" else "unpaid_",
                         if(s$terminal) "terminal" else "early")
    }
  } else if(event=="return_hearth") {
    if(s$phase!="offboard") allowed <- FALSE else s$phase <- "hearth"
  } else allowed <- FALSE
  if(!allowed) s <- original
  list(allowed=allowed, next_state=state_key(s))
}
# Independently enumerate reachable states to catch missing fixture coverage.
events <- c("board","pay","remind","press_stop","cancel_request","stop_sign",
            "continue","arrive_safe","arrive_terminal","exit","return_hearth")
states <- "hearth|none|0|0|none"
i <- 1L
while(i<=length(states)) {
  for(event in events) {
    t <- transition(parse_state(states[i]), event)
    if(!(t$next_state %in% states)) states <- c(states,t$next_state)
  }
  i <- i+1L
}
stopifnot(length(states)==23L)
fixture <- read.csv("fare-state-fixture.csv", stringsAsFactors=FALSE)
stopifnot(nrow(fixture)==253L, !anyDuplicated(fixture[c("state","event")]),
          setequal(fixture$state,states), setequal(fixture$event,events))
out <- do.call(rbind,lapply(seq_len(nrow(fixture)),function(i) {
  s <- parse_state(fixture$state[i]); e <- fixture$event[i]
  t <- transition(s,e)
  stopifnot(identical(t$allowed,fixture$allowed[i]),
            t$next_state==fixture$next_state[i])
  if(e=="exit") stopifnot(t$allowed == (s$phase %in% c("safe_stop","terminal")))
  n <- parse_state(t$next_state)
  if(startsWith(n$outcome,"paid_")) stopifnot(n$fare=="paid")
  if(!t$allowed) stopifnot(t$next_state==fixture$state[i])
  # A waiting stop request is honored or canceled before the terminal, wherever the vehicle is.
  if(e=="arrive_terminal" && s$request) stopifnot(!t$allowed)
  data.frame(state=fixture$state[i],event=e,allowed=t$allowed,next_state=t$next_state)
}))
# Four distinct passport endings, not a trained probability estimate.
endings <- unique(out$next_state[startsWith(out$next_state,"hearth|") &
                                  grepl("(paid|unpaid)_(early|terminal)$",out$next_state)])
stopifnot(length(endings)==4L)
print(endings)
dir <- file.path("reports",paste0(format(Sys.time(),"%Y%m%d-%H%M%S"),"-",Sys.getpid()))
dir.create(dir,recursive=TRUE)
write.csv(out,file.path(dir,"fare-transition-matrix.csv"),row.names=FALSE)
capture.output(sessionInfo(),file=file.path(dir,"session-info.txt"))
cat("PASS:",length(states),"reachable states,",nrow(out),"event transitions; four hearth endings.\n")
cat("Paid completion impossible while fare unpaid; safe exit unaffected.\n")
