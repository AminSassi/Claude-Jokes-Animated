"""Adds the wrists that show at long sleeves to the woman's closet (run in old/)"""
import sys,json; sys.path.insert(0,'.'); import neck; from glbio import *
j=json.load(open('../woman/joints.json')); G=Glb('orig/closet_woman_before.glb'); neck.wrists(G,j.get('J',j),'../models/woman.glb'); print('MB',round(G.save('closet_woman_new.glb'),1))
