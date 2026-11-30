"""Bounded deterministic histograms: exact counts/means, approximate quantiles."""
from array import array
import math


class Distribution:
    def __init__(self, *, scale=0.1, step=0.05, bins=512, thresholds=()):
        self.scale,self.step,self.bins=scale,step,bins
        self.log_step=math.log1p(step)
        self.counts=array('Q',[0])*bins
        self.count=0; self.mean=0.0; self.minimum=None; self.maximum=None; self.overflow=0
        self.thresholds=tuple(thresholds); self.within=[0]*len(thresholds)

    def bucket(self,value):
        # The division may overflow for extreme finite inputs; they go to overflow.
        ratio=value/self.scale
        return int(math.log1p(ratio)/self.log_step) if math.isfinite(ratio) else self.bins

    def add(self,value,bucket=None):
        if not math.isfinite(value) or value<0:
            raise ValueError('Distribution accepts finite nonnegative values only')
        self.count+=1; self.mean+=(value-self.mean)/self.count
        self.minimum=value if self.minimum is None else min(value,self.minimum)
        self.maximum=value if self.maximum is None else max(value,self.maximum)
        bucket=self.bucket(value) if bucket is None else bucket
        if bucket>=self.bins:self.overflow+=1
        else:self.counts[bucket]+=1
        for i,threshold in enumerate(self.thresholds):self.within[i]+=value<=threshold

    def merge(self,other):
        if (self.scale,self.step,self.bins,self.thresholds)!=(other.scale,other.step,other.bins,other.thresholds):
            raise ValueError('Histogram configurations differ')
        if not other.count:return
        total=self.count+other.count
        self.mean=self.mean*(self.count/total)+other.mean*(other.count/total)
        self.count=total;self.overflow+=other.overflow
        self.minimum=other.minimum if self.minimum is None else min(self.minimum,other.minimum)
        self.maximum=other.maximum if self.maximum is None else max(self.maximum,other.maximum)
        for i,n in enumerate(other.counts):self.counts[i]+=n
        for i,n in enumerate(other.within):self.within[i]+=n

    def quantile(self,q):
        if not self.count:return {'estimate':None,'lower':None,'upper':None}
        rank=max(1,math.ceil(q*self.count));cumulative=0
        for i,n in enumerate(self.counts):
            cumulative+=n
            if cumulative>=rank:
                lower=self.scale*math.expm1(i*self.log_step)
                upper=self.scale*math.expm1((i+1)*self.log_step)
                return {'estimate':(lower+upper)/2,'lower':lower,'upper':upper}
        return {'estimate':None,'lower':self.scale*math.expm1(self.bins*self.log_step),'upper':None}

    def result(self):
        result={'count':self.count,'mean':self.mean if self.count else None,
                'min':self.minimum,'max':self.maximum,'overflow_count':self.overflow,
                'quantile_method':'bounded logarithmic histogram; nearest-rank bucket midpoint',
                'quantile_scale':self.scale,'quantile_relative_step':self.step}
        for label,q in [('median',.5),('p90',.9),('p95',.95)]:
            for field,value in self.quantile(q).items():result[label if field=='estimate' else label+'_'+field]=value
        result['thresholds']=[{'threshold':t,'within':n,'denominator':self.count,'fraction':n/self.count if self.count else None}
                              for t,n in zip(self.thresholds,self.within)]
        return result
