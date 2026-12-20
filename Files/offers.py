"""Detect the reward row and limited offers, separately from held items."""
import numpy as np
import cv2
from choice import vector,templates,advice
from functools import lru_cache

def region(game):
    h=game['height']
    scale=h/1152
    if game['width']<1.2*h:return None
    return dict(left=game['left']+game['width']//2-round(344*scale),
                top=game['top']+round(312*scale),width=round(960*scale),height=round(220*scale))

def detect(image,hero):
    groups,bank=templates(hero)
    if len(groups)<2:return ()
    rgb=cv2.resize(np.asarray(image.convert('RGB')),(960,220))
    def frame(x,y):
        stripe=rgb[y:y+68,x-3:x+4].mean(axis=0)
        return max(stripe[:,0]-stripe[:,2])>14 and stripe[:,0].max()>62
    def match(x,y,r,card=False):
        candidates=[]
        for radius in [r-2,r,r+2]:
            v=vector(rgb[y-radius:y+radius,x-radius:x+radius])
            scores=np.einsum('ij,j->i',bank,v)
            a,b=scores.argsort()[-2:]
            if len(groups[b])==1 and scores[b]>.83 and scores[b]-scores[a]>.075:
                candidates.append((scores[b],groups[b][0]))
            if card:
                for i,t in SPECIAL.items():
                    if (i==0 or [i] in groups) and v@t>.91:candidates.append((v@t,i))
        return max(candidates,default=(0,None))[1]
    if all(frame(x,35) for x in [18,356,694]):
        choices=tuple(match(x,71,30,True) for x in (177,515,853))
        if any(i is not None for i in choices):return ('cards',choices)
    shop=tuple(match(730,y,20) if frame(686,y-28) else None for y in (66,183))
    if any(shop):return ('shop',shop)
    return ()

@lru_cache(32)
def describe(hero,found,held):
    from souvenirs import rank,title
    if not found:return ''
    kind,ids=found
    cards=kind=='cards'
    lines=['Pick one 选择奖励 · Picked 选取胜率' if cards else 'Shop 商店 · Picked 选取胜率']
    known=set()
    for j,i in enumerate(ids,1):
        if i is None:
            if cards:lines.append(f'{j}  Unread / 未识别')
            continue
        if i==0:
            lines.append(f'{j}  Legendary augment 传说强化 · —')
            continue
        data=rank(hero,1,ids={i})
        rate=data[0][5] if data else None
        score='—' if rate is None else f'{rate:.1f}%'
        lines.append(f'{j}  {title(i)}  '+('Owned 已持有' if i in held else score))
        if i not in held:known.add(i)
    if known:lines.append(advice(hero,known))
    lines.append('Check penalties · 另看负面效果' if cards else 'Check cost · 请核对价格')
    return '\n'.join(lines)

# Normalized color features for the variant shield and random augment.
SPECIAL={
173:np.frombuffer(bytes.fromhex('d1d9e0e0f804ef1623f72530f21a23e90c11e20106e5040def131fec121de0fe07d2e2e7e0fa05033542f52838e40414f81423ff1b28eb0315e6fb1bf40b2d112e3f021d2ee8050e0f2d3a4c6c6f40646846656b465f6a243d54021d3c2b3c561c2c49051d302a3e4dfa1b2519454e022a2f0e363c12353b082534284154354b5f0c2653fc133def0e2a123748ef0e23f9262bf41a22f4111ae7fc03e5f5fc1a2a36ddeeffe0f209041d3d203f5b062345d8f018f01d20f21720eb0510d9e9f005131ad9e7eed5e4eddff0f9d9edfbe0f409f6083208294ced1619ed0b14d7f0f9e0f0f7e6f3facedce1cfdee2d1e0e7d4e3edd6e6efd6e3fff51537eb1315e60209e0f700f3020bd2dee7cfdbe2d0dce3d1dee6d8e7efd9e8f2d6ebfafa2033e60c0fdefa01e4f802effe08d1dde6cfdbe3d1dee6d2e0e8d9e8f0d9ebf4e9040aff282de6050ce1fa03e6fa04f2040dd4e3edd0dee8d4e0ebdae8f2d9e9f2e5f800e7ff07def7fdd6e7f2dff3fcdcf1fae2f600dbeef9dceef8d9e8f2dbebf4d9ebf4dbeff7d8ecf5cfd8e0c8cfd4d4e0e7d9e7f0daeaf5daecf7daebf7dbebf5dbebf5dcecf5d4e3ecced9e0c7c9cc'),dtype=np.int8).astype(np.float32)/750,
0:np.frombuffer(bytes.fromhex('1a06cb2815c82b18c9150cf4f1f51b01fc0bf80426fd0c291e1ae82815c81e0acc1b0ce32511ca2c1cc92d1ac91e08d41e0ad71cfecffe031cf401291d1ae62d1cc82614c81a08cb2918c82f1fc92f1fc82d1cc9301ecc1f0be1f30125ee02122821d3301fc82b1ac8210ec82b1bc82f1fc93120c93121ca2f1ecc141400e0fb1a0711ee2e22c93020c92e1dca2714c92c1bc92f1fc93021c83121c92918cdfc080adffc0a1718de3021ca3121c82f1ec92917c92c1ac92f1ec83021c83021c82613c909f9e40a0df12720d52e21c83121c82f1ec82715c82715ca2d1dc92f20c82f21c82b1bcc0510ffd9fc05f009ee2c21cc3020c82e1cc82411c8200eca2a18cb2e1ec92f20c82a1bcfee04fed1fc02d9fff3231dd02e1cca2a16c91e07c91601ce220dc92b18c92d1cc82b16cafef8e2ddfaf1f801df2a1acc2a17ca210cc814fbca1b06e914feca220cc82713ca2a15c91bffca0ff0cb1e0ace2510ca2009ca15fcc80bf2cc02f3db1401e012f8c81a02c91d05c91d03ca1a00cb1affcb13fac90df4c808eeca13fad9ece4d91d0bec11fbdb0bf1cd0cf5cc0ef7d012fcd814ffdb1300db1903e31a04e31901de'),dtype=np.int8).astype(np.float32)/750,
}
