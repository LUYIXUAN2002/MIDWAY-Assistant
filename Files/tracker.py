import numpy as np

row,col=np.divmod(np.arange(24),6)
def shape(x,y,z,lids=False):
    pitch=np.array([77,85,94,109] if lids else [70,79,88,99])[row]
    dy=np.array([-33,21,87,170] if lids else [0,53,117,196])[row]
    return np.stack([x+z*(col-2.5)*pitch,y+z*dy],axis=-1).round().astype(int)
from cover import bars,covered
from grid import small_motion,close_calls,local,fit,maps,observe,sample,pair,edges
from reveal import measure,identify
def name(i):return 'ABCD'[i//6]+str(i%6+1)
class Watch:
    def __init__(self,red=False):
        self.red=red
        self.state='Scanning'
        self.detail='Looking for rewards 寻找奖励'
        self.hits=self.confirm=self.waves=0
        self.history=[]
        self.film=[]
        self.dark=[]
        self.direct=[]
        self.ever_hidden=np.zeros(24,bool)
        self.clear_votes=[[] for _ in range(24)]
        self.recent=[]
        self.target=0
        self.result=None
        self.lastfit=-1
        self.moved=False
        self.burst=[]
        self.sparse=False
        self.inferred=0
    def update(self,img,now):
        if self.state=='Tracking':
            self.follow(img,now)
            return
        if now-self.lastfit<.083:return
        self.lastfit=now
        # Recover highlights on dim direct captures before measuring bag size.
        mid=img[60:380:3,200:850:3,1]
        if np.median(mid)<65:
            high=np.percentile(mid,99.5)
            if 85<high<185:
                import cv2
                img=cv2.convertScaleAbs(img,alpha=min(1.65,215/high))
        m=maps(img)
        p=fit(m,0)
        light=np.median(sample(m[2],p))
        # In a direct game capture the highlighted loot itself can be the
        # brightest part of the slot. Search around it before testing covers.
        if np.median(img[60:380:4,200:850:4,1])<65:
            from native import predict,combine,filmed
            votes,features=predict(img,p)
            confident=(votes[:,:4].max(1)>.54)
            golden=(features[:,2]>13)&(votes[:,:2].sum(1)>.55)
            if confident.sum()>=12 and golden.sum()>=7:
                if not self.direct:self.started=now
                hidden=covered(p,bars(img))
                self.ever_hidden |= hidden
                for i in np.flatnonzero(~hidden):
                    self.clear_votes[i].append(votes[i].copy())
                    self.clear_votes[i]=self.clear_votes[i][-40:]
                self.direct.append(votes)
                self.direct=self.direct[-40:]
                self.confirm=0
                self.hits=0
                self.anchor=p
                self.gold=light
                if len(self.direct)>=2:
                    self.state='Locked'
                    self.rewards=combine(self.direct)
                    for i,hist in enumerate(self.clear_votes):
                        if not hist:
                            self.rewards[i]=(None,'?',True)
                        elif self.ever_hidden[i]:
                            _,label,weak=combine(np.asarray(hist)[:,None,:])[0]
                            self.rewards[i]=(None,label,weak or len(hist)<2)
                    self.message=f'Reading items 识别物品 • {sum(v[1]!="?" for v in self.rewards)}/24'
                return
        if self.state=="Locked":
            grid=fit(m,1)
            knob=sample(m[1],grid)
            contrast=sample(m[0],grid)
            self.hits=int(((knob>7)&(contrast>17)).sum())
            lids_closed=(self.hits>=7 and (contrast>21).sum()>=15 and
                     (light<self.gold*.78 or np.median(grid[:,1]-self.anchor[:,1])<-22))
            if lids_closed:
                self.confirm+=1
                if self.confirm>=2:self.lock(img,m,grid,now)
                return
            self.confirm=0
            if now-self.started>26:
                self.__init__(self.red)
                self.detail='Reveal ended • scanning again 展示结束，重新扫描'
                return
        if self.direct and self.state=="Locked":return
        if (sample(m[0],p)>22).sum()<14 or light<13:return
        v=measure(img,p)
        bright=(v[:,0]>108).sum()>=9 and (v[:12,0]>115).sum()>=3
        if bright and light>32:
            self.history.append(v)
            from native import predict,combine,filmed
            votes,_=predict(img,p,True)
            self.film.append(votes)
            self.film=self.film[-60:]
            self.history=self.history[-60:]
        elif not self.history:
            from rewardmap import remember,consensus
            if np.median(img[:,:,1])>65:return
            items=remember(img,p.round().astype(int)-[0,6])
            if sum(label!='?' for _,label,_ in items)<9:return
            self.dark.append(items)
            self.dark=self.dark[-14:]
        else:return
        if max(len(self.history),len(self.dark))<2:return
        self.rewards=filmed(self.film,self.history) if self.film else consensus(self.dark)
        self.anchor=p
        if self.state=='Scanning':
            self.started=now
            self.gold=light
        self.gold=.85*self.gold+.15*light
        self.state='Locked'
        self.message='Reading rewards 识别奖励'
    def lock(self,img,m,p,now):
        self.state='Tracking'
        self.slots=p
        offset,strength=local(m[0]+.25*m[1],p,16)
        self.slots+=.75*offset*(strength>29)[:,None]
        self.pos=p.copy()
        self.order=np.arange(24)
        self.doubt=np.zeros(24,bool)
        self.broken=np.zeros(24,bool)
        self.miss=np.zeros(24,int)
        self.slots,self.L,self.M=observe(m,self.slots,img[:,:,1].astype('f'))
        self.refs=[]
        self.deltas=[]
        self.blocked=[]
        self.direct_mode=np.median(img[60:380:4,200:850:4,1])<65
        self.frames=[]
        self.settled=[img[:,:,1].copy()]
        self.last=now
        self.message='Lids detected 已发现箱盖'
    def apply(self,keys,progress):
        dest=np.arange(24)
        for i,j in edges[keys]:dest[i],dest[j]=j,i
        self.pos[self.order]=self.slots*(1-progress)+self.slots[dest]*progress
        if progress==1:self.order=self.order[dest]
    def resolve(self):
        q,m=zip(*self.burst)
        return pair(self.L,self.M,np.array(q),np.array(m),self.sparse)
    def commit(self):
        keys,s=self.resolve()
        if (keys or self.sparse) and self.frames:
            from motion import directions,alignment
            from grid import solve,cross_check
            hidden=np.mean(self.blocked,axis=0)>.32
            vectors=directions(self.settled[0],self.frames,self.current,self.slots,hidden.any())
            appearance=set(keys)
            direction=alignment(np.median(vectors,axis=0),self.slots)
            s=s+45*direction
            if hidden.any():
                from motion import obscured_scores
                s=obscured_scores(s,vectors,hidden,self.slots)
                self.doubt[self.order[hidden]]=True
            raw=s.copy()
            if self.sparse:
                # Require reciprocal travel, plus a return to two settled lids.
                returned=self.current_q[:,1] >= self.L[:,1]-32
                dim=(self.L[:,1]-np.min([q[:,1] for q,m in self.burst],axis=0))>38
                valid=(direction>1.15)&returned[edges].all(1)&dim[edges].all(1)&(s>35)
                if hidden.any():
                    one=hidden[edges].sum(1)==1
                    visible=(dim&~hidden)[edges].any(1)
                    valid|=one&visible&(direction>.80)&(s>35)&returned[edges].all(1)
                    self.doubt[self.order[dim]]=True
                if len(self.burst)<2:valid[:]=False
                s[~valid]=-1
                appearance={k for k in appearance if valid[k]}
            keys=solve(s)
            self.doubt[self.order[close_calls(s,keys)]]=True
            if len(self.burst)>=2:
                low=np.min([q[:,1] for q,m in self.burst],axis=0)
                moved=(self.L[:,1]-low>38)&(self.current_q[:,1]>=self.L[:,1]-32)
                corridor=np.max([m[:,4]-self.M[:,4] for q,m in self.burst],axis=0)
                extra=cross_check(raw,keys,hidden,moved,direction,corridor)
                if extra:
                    keys.extend(extra)
                    self.doubt[self.order[edges[extra].ravel()]]=True
                    self.inferred+=len(extra)
            for k in keys:
                if hidden[edges[k]].any():self.doubt[self.order[edges[k]]]=True
            # A conflicting path matters even if the endpoint is now empty.
            for k in appearance.symmetric_difference(keys):
                self.doubt[self.order[edges[k]]]=True
            if keys and len(self.burst)<2:self.doubt[:]=True
        self.sparse=False
        self.frames=[]
        self.blocked=[]
        if keys:
            self.waves+=1
            self.moved=True
            for k in keys:
                if s[k]<38:self.doubt[self.order[edges[k]]]=True
            q=np.array([x[0] for x in self.burst])
            lost=((self.L[:,1]-q[:,:,1]).max(0)>53)
            lost[edges[keys].ravel()]=False
            self.doubt[self.order[lost]]=True
            self.apply(keys,1)
        self.burst=[]
    def follow(self,img,now):
        self.deltas.append(now-self.last)
        if now-self.last>.14:self.doubt[:]=True
        self.last=now
        self.current=img[:,:,1].copy()
        green=self.current.astype('f')
        mm=maps(img,green)
        self.slots,q,m=observe(mm,self.slots,green)
        activity=np.clip((self.L[:,0]-q[:,0])/np.maximum(self.L[:,0],30),0,1.2).sum()
        self.current_q=q
        if activity>5.6:
            self.sparse=False
        elif not self.burst and self.direct_mode and activity>.45:
            self.sparse=small_motion(self.L,q)
            if not self.sparse and (self.L[:,1]-q[:,1]>45).any():
                hidden=covered(self.slots,bars(img))
                dim=self.L[:,1]-q[:,1]>45
                self.sparse=bool((hidden[edges].any(1)&(dim&~hidden)[edges].any(1)&(m[:,4]-self.M[:,4]>10)).any())
        if activity>(4 if self.burst else 5.6) or (self.sparse and (self.L[:,1]-q[:,1]>30).any()):
            self.burst.append((q,m))
            self.frames.append(self.current)
            self.blocked.append(covered(self.slots,bars(img) if self.direct_mode else []))
            if len(self.burst)>65:
                self.sparse=False
                self.burst=[]
                self.frames=[]
                self.blocked=[]
                self.doubt[:]=True
                self.L,self.M=q,m
                self.message='Board shifted 棋盘偏移，结果存疑'
                return
            keys,_=self.resolve()
            self.apply(keys,min(.8,.2+.034*len(self.burst)))
            self.message=f'Shuffle 洗牌 {self.waves+1} • {len(keys)} pairs 对'
        else:
            if self.burst:
                self.commit()
                self.refs=[]
                self.settled=[]
            self.settled.append(self.current)
            self.settled=self.settled[-5:]
            if activity<2.7:
                self.refs.append((q,m))
                self.refs=self.refs[-11:]
            self.pos[self.order]=self.slots
            if len(self.refs)>1:
                l,b=zip(*self.refs[:7])
                self.L=np.median(l,0)
                self.M=np.median(b,0)
            self.message=f'{self.waves} waves recorded 已记录轮数，监测中' if self.moved else 'Watching for motion 等待移动'
            self.recent=[(self.pos.copy(),self.miss.copy(),self.broken.copy(),self.doubt.copy(),now)]
    def freeze(self,now):
        if self.burst:
            if self.sparse:
                self.doubt[self.order[(self.L[:,1]-self.current_q[:,1])>30]]=True
            self.commit()
            self.pos[self.order]=self.slots
        if not self.moved:
            self.state='NoResult'
            self.message='No shuffle recorded 未记录到洗牌'
            return 'No reliable map'
        self.state='Result'
        self.result=-1
        good=[j for j,i in enumerate(self.order) if self.rewards[i][1]=='goldB' and not self.rewards[i][2] and not self.doubt[i]]
        fps=round(len(self.deltas)/max(.001,sum(self.deltas)))
        summary=f'{self.waves} waves 轮 • {fps} FPS 帧/秒'
        if self.inferred:summary+=f' • {self.inferred} inferred 推断互换'
        self.message=summary+' • Amber uncertain 橙框待确认'
        if good:
            self.result=good[0]
            self.message=summary+' • GB Big gold 大金袋  '+'  '.join(map(name,good))
            return 'Possible big gold. '+', '.join('row %d column %d'%(j//6+1,j%6+1) for j in good[:3])
        return 'Check map'
