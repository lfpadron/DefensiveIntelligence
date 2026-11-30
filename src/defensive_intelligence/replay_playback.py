"""Nonblocking, clock-driven selection of original frames; never interpolates."""
from dataclasses import dataclass
import math


@dataclass
class Playback:
    playing: bool = False
    anchor_wall: float = 0
    anchor_position: int = 0
    last_position: int = 0
    presented: int = 0
    skipped: int = 0
    last_wall: float = 0
    speed: float = 1.0
    nominal_rate: float = 10.0

    def start(self, now, position, speed=1.0):
        if not math.isfinite(speed) or speed<=0: raise ValueError('Positive finite speed required')
        self.playing=True; self.anchor_wall=now; self.last_wall=now
        self.anchor_position=position; self.last_position=position; self.speed=speed
        self.presented=0; self.skipped=0

    def advance(self, now, count):
        if count<1: self.playing=False; return 0
        if not self.playing: return min(self.last_position,count-1)
        # Original record order, nominal 10 Hz; missing records are not synthesized.
        position=min(count-1,self.anchor_position+int(max(0,now-self.anchor_wall)*self.nominal_rate*self.speed))
        if position!=self.last_position:
            self.skipped+=max(0,position-self.last_position-1); self.presented+=1
        self.last_position=position; self.last_wall=now
        if position==count-1: self.playing=False
        return position

    @property
    def fps(self):
        elapsed=self.last_wall-self.anchor_wall
        return self.presented/elapsed if elapsed>0 else 0.0
