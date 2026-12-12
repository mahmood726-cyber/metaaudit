suppressMessages(library(metafor))
d<-read.csv("sample.csv"); res<-list()
for(m in unique(d$ma_id)){ s<-d[d$ma_id==m,]; k<-nrow(s); if(k<2) next
 dl<-rma(s$yi,s$vi,method="DL",test="z")
 h<-tryCatch(rma(s$yi,s$vi,method="REML",test="knha"),error=function(e)NULL)
 w<-tryCatch(rma(s$yi,s$vi,method="REML",test="z"),error=function(e)NULL)
 if(is.null(h)||is.null(w)) {res[[m]]<-data.frame(ma_id=m,k=k,ok=FALSE);next}
 se<-h$se; lo<-h$ci.lb; hi<-h$ci.ub
 if(se<w$se){se<-w$se; tc<-qt(.975,k-1); lo<-h$beta[1]-tc*se; hi<-h$beta[1]+tc*se}
 res[[m]]<-data.frame(ma_id=m,k=k,ok=TRUE,dl_est=dl$beta[1],dl_lo=dl$ci.lb,dl_hi=dl$ci.ub,re_est=h$beta[1],re_lo=lo,re_hi=hi,tau2=h$tau2)}
write.csv(do.call(rbind,res),"sample_r.csv",row.names=FALSE)
