"""Kirana10 - Hack4Hack Analytics Challenge 2026, Round 1 - Part A answers.
Author: Praveen Nanjundan. Usage: python kirana10_round1.py <path to unzipped dataset folder>
Cleaning: UTC->IST, drop exact duplicate rows, drop QA accounts and store S000,
Pune stores (P01-P03) recorded money in paise from 2026-09-15 IST -> divide by 100.
"""
import pandas as pd, numpy as np
import sys
D=(sys.argv[1] if len(sys.argv)>1 else 'Kirana10_Round1_Dataset')+'/'
o=pd.read_csv(D+'orders.csv')
o=o.drop_duplicates()
o['ist']=pd.to_datetime(o.order_ts_utc,utc=True).dt.tz_convert('Asia/Kolkata').dt.tz_localize(None)
o=o[~o.customer_id.str.startswith('QA') & (o.store_id!='S000')].copy()
pune=o.store_id.str.startswith('P') & (o.ist>=pd.Timestamp('2026-09-15'))
for c in ['gmv','discount','delivery_fee']: o.loc[pune,c]=o.loc[pune,c]/100
o['month']=o.ist.dt.to_period('M')
r=pd.read_csv(D+'refunds.csv')
c=pd.read_csv(D+'customers.csv')
c['signup_ist']=pd.to_datetime(c.signup_ts_utc,utc=True).dt.tz_convert('Asia/Kolkata').dt.tz_localize(None)
m=pd.read_csv(D+'marketing_spend.csv'); s=pd.read_csv(D+'app_sessions_daily.csv'); st=pd.read_csv(D+'stores.csv')

d=o[o.status=='delivered'].copy()
d['net']=d.gmv-d.discount+d.delivery_fee
ref=r.groupby('order_id').amount_inr.sum()
d['refund']=d.order_id.map(ref).fillna(0)
d['rider_cost']=32+1.5*d.delivered_minutes
d['pg']=np.where(d.payment_method.isin(['UPI','card']),0.018*d.net,0)
d['cm']=d.net-0.76*d.gmv-d.rider_cost-6-d.pg-d.refund
d['late']=d.delivered_minutes>d.promised_minutes+5
A={}
A['A1']=len(d)
A['A2']=round(d[d.month=='2026-10'].net.sum())
A['A3']=[round(d[d.month==p].cm.mean(),2) for p in ['2026-09','2026-11']]
d=d.sort_values('ist')
g=d.groupby('customer_id')
first=g.ist.nth(0); first=d.groupby('customer_id').ist.first()
second=d.groupby('customer_id').ist.apply(lambda x: x.iloc[1] if len(x)>1 else pd.NaT)
fo=d.groupby('customer_id').first()
cu=c.set_index('customer_id')
cust=pd.DataFrame({'first':first,'second':second,'first_late':fo.late})
cust['signup']=cu.signup_ist.reindex(cust.index)
cust=cust[cust.signup>=pd.Timestamp('2026-04-01')]
cust['rep']=(cust.second-cust['first'])<=pd.Timedelta(hours=720)
jul=cust[(cust['first']>='2026-07-01')&(cust['first']<'2026-08-01')]
A['A4']=[len(jul),round(100*jul.rep.mean(),2)]
aa=cust[(cust['first']>='2026-04-01')&(cust['first']<'2026-09-01')]
A['A5']=[round(100*aa[aa.first_late].rep.mean(),2),round(100*aa[~aa.first_late].rep.mean(),2),len(aa)]
nov=d[d.month=='2026-11'].groupby('store_id').late.mean().sort_values()
s6=nov.index[-1]
w=d[d.store_id==s6].copy(); w['wk']=(w.ist.dt.normalize()-pd.to_timedelta(w.ist.dt.day_of_week,unit='D'))
wl=w.groupby('wk').late.mean()
A['A6']=[s6,str(wl[wl>0.25].index[0].date()), round(nov.iloc[-1]*100,2), nov.tail(3).round(3).to_dict()]
A['A6wk']=wl.round(3).to_dict()
s['date']=pd.to_datetime(s.date_ist)
ss=s[(s.date>='2026-09-01')&(s.date<='2026-11-30')]
v=ss.groupby('app_version')[['sessions','orders_placed']].sum(); v['cr']=v.orders_placed/v.sessions*100
cv=ss.groupby(['city','app_version'])[['sessions','orders_placed']].sum().unstack()
cr=cv.orders_placed/cv.sessions*100
diff=(cr[5.0]-cr[4.9]); wts=cv.sessions[5.0]
A['A8']=[round(v.cr[4.9],3),round(v.cr[5.0],3),round((diff*wts).sum()/wts.sum(),3)]
pre=set(d[d.ist<'2026-10-01'].customer_id)
f=d[d.coupon_code=='FEST50']
ex=f.customer_id.isin(pre)
exc=set(f[ex].customer_id)
e=d[d.customer_id.isin(exc)]
A['A9']=[round(100*ex.mean(),2),round(e[e.month.isin([pd.Period('2026-08'),pd.Period('2026-09')])].gmv.mean(),2),round(e[e.month.isin([pd.Period('2026-10'),pd.Period('2026-11')])].gmv.mean(),2)]
m['date']=pd.to_datetime(m.date_ist)
sp=m[(m.date>='2026-10-01')&(m.date<='2026-10-31')].groupby('channel').spend_inr.sum()
cc=c[~c.customer_id.str.startswith('QA')&(c.signup_ist>='2026-10-01')&(c.signup_ist<'2026-11-01')].acquisition_channel.value_counts()
cac=(sp/cc.reindex(sp.index)).round(2)
A['A10']=[cac.to_dict(),cac.idxmin(),cac.idxmax(),sp.round(0).to_dict(),cc.to_dict()]
for k,vv in A.items(): print(k,vv)

# A7: refund-abuse ring = accounts sharing a device_id used by 5+ accounts
dv=c.device_id.value_counts(); ring=c[c.device_id.isin(dv[dv>=5].index)].customer_id
rg=d[d.customer_id.isin(ring)]
riders=rg.rider_id.value_counts(); riders=riders[riders>len(rg)*0.1].index.tolist()
print('A7', sorted(riders), len(ring), round(rg.refund.sum()))
