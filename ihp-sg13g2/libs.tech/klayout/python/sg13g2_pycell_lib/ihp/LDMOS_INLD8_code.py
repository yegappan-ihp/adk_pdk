########################################################################
#
# Copyright 2025 IHP PDK Authors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
########################################################################
__version__ = '$Revision: #3 $'

from cni.dlo import *
from .thermal import *
from .geometry import *
from .utility_functions import *
#import numpy as np
import math
class LDMOS_INLD8(DloGen):

    @classmethod
    def defineParamSpecs(cls, specs):
        techparams=specs.tech.getTechParams()
        model='sg13_LDMOS'
        CDFVersion = techparams['CDFVersion']
        defW       = '3.74u'#techparams['LDMOS_defW']
        defNx      = '1' #techparams['LDMOS_defNG']
        defNy      = '1' #
        defCorn    = '1'
        defRF      = '0'
#ifdef klayout
        specs('model', model, 'Model name')
        specs('w', defW, 'Width')
        specs('Nx', defNx, 'Number of Gates in x array')
        specs('Ny', defNy, 'Number of Gates in y array')
        specs('Corner_int', defCorn, 'Switch the NExt Layer corners ON/OFF= 1/0')
        specs('RF', defRF, 'Switch the RF mode= 1/0')

#else
        specs('cdf_version', CDFVersion, 'CDF Version')
        specs('Display', 'Selected', 'Display', ChoiceConstraint(['All', 'Selected']))
        specs('model', model, 'Model name')
        specs('w', defW, 'Width')
        specs('Nx', defNx, 'Number of Gates in x array')
        specs('Ny', defNy, 'Number of Gates in y array')
        specs('Corner_int', defCorn, 'Switch the NExt Layer corners ON/OFF= 1/0')
        specs('RF', defRF, 'Switch the RF mode= 1/0')
#endif
    def setupParams(self, params):
        # process parameter value enters by useres
        self.w  = Numeric(params['w'])*1e6
        self.l  = 0.5 # A fixed device channel length
        self.Nx = int(params['Nx'])
        self.Ny = int(params['Ny'])
        self.RF = int(params['RF'])
        self.Corn = int(params['Corner_int'])
        self.wmin = 1.1 #Minimum allowed width in um
        self.wmax = 10 #Maximum allowed width in um

    def genLayout(self):
         w=self.w
         wmin=self.wmin
         wmax=self.wmax
         Nx=self.Nx
         Ny=self.Ny
         RF=self.RF
         Corn=self.Corn
         l=self.l
         techparams      = self.tech.getTechParams()
         self.techparams = techparams
         self.epsilon    = techparams['epsilon1']
         Cell = self.__class__.__name__
         #*************************************************************************
         #*
         #* Cell Properties
         #*
         #************************************************************************

         dbReplaceProp(self, 'ivCellType', 'graphic')
         dbReplaceProp(self, 'viewSubType', 'maskLayoutParamCell')
         dbReplaceProp(self, 'instNamePrefix', 'M')
         dbReplaceProp(self, 'function', 'transistor')
         dbReplaceProp(self, 'pcellVersion', '$Revision: 1.0 $')
         dbReplaceProp(self, 'pin#', 5)
         #*************************************************************************
         #*
         #* Layer Definitions
         #*
         #************************************************************************
         metal1_layer = Layer('Metal1','drawing')
         metal1_layer_pin = Layer('Metal1', 'pin')
         metal2_layer_drawing=Layer('Metal2','drawing')
         metal3_layer_drawing=Layer('Metal3','drawing')
         metal4_layer_drawing=Layer('Metal4','drawing')
         metal5_layer_drawing=Layer('Metal5','drawing')
         activ_layer = Layer('Activ', 'drawing')
         via1_layer=Layer('Via1','drawing')
         via2_layer=Layer('Via2','drawing')
         via3_layer=Layer('Via3','drawing')
         via4_layer=Layer('Via4','drawing')
         poly_layer = Layer('GatPoly', 'drawing')
         poly_layer_pin = Layer('GatPoly', 'pin')
         nbulay_block=Layer('nBuLay','block')
         nbulay_drawing=Layer('nBuLay','drawing')
         P_Well=Layer('PWell','block')
         N_Well_drawing=Layer('NWell','drawing')
         nSD_layer_drawing=Layer('nSD','drawing')
         EXTBlock_layer=Layer('EXTBlock','drawing')
         nSD_layer_block=Layer('nSD', 'block')
         pSD_layer_drawing=Layer('pSD','drawing')
         salBlock_layer=Layer('SalBlock', 'drawing')
         Cont_Layer=Layer('Cont', 'drawing')
         text_layer_drawing=Layer('TEXT','drawing')
         redbulay=Layer('RedBuLay','drawing')
         NLDD_Layer=Layer('NLDD','drawing')
         Next_layer=Layer('NExt','drawing')
         INLDPWL_layer=Layer('INLDPWL','drawing')
         #*************************************************************************
         #*
         #* Generic Design Rule Definitions
         #*
         #************************************************************************
         epsilon = techparams['epsilon1']
         endcap = techparams['M1_c1']
         cont_size = techparams['Cnt_a']
         cont_dist = techparams['Cnt_b']
         cont_Activ_overRec = techparams['Cnt_c']
         cont_metal1_over = 0.07 #techparams['M1_c']
         gatpoly_Activ_over = techparams['Gat_c']
         gatpoly_cont_dist = techparams['Cnt_f']
         smallw_gatpoly_cont_dist = cont_Activ_overRec+techparams['Gat_d']
         contActMin = 2*cont_Activ_overRec+cont_size
         dbReplaceProp(self, 'pin#', 5)
         w = GridFix(w)
         l = GridFix(l)
         #*************************************************************************
         #*
         #* Main body of code
         #*
         #************************************************************************
         if endcap<cont_metal1_over:
             endcap=cont_metal1_over
         if w<contActMin-epsilon:
             gatepoly_cont_dist=smallw_cont_dist
         
         if w < wmin-self.epsilon :
            hiGetAttention()
            print('Warning message: the width is smaller than the minimum allowed limit wmin Width < '+str(wmin))
            w = wmin
         if w > wmax :
            hiGetAttention()
            print('Warning message: the width exceeds the maximum allowed limit wmax Width > '+str(wmax))
            w = wmax
         xoffset_active=0.12
         xdiff_beg=2.74+0.12
         ydiff_beg=4.23
         Ld=0.7
         Lg=0.5
         act_offset=0.52
         ydiff_end=4.87
         drain_offset=0.34
         source_offset=3.7
         xbeg_polycont=3.21
         xend_polycont=3.51
         poly_width=0.5
         xbeg_poly=xdiff_beg+0.3 #3.04
         xend_poly=xbeg_poly+poly_width #3.54
         ybeg_poly=3.07
         ybeg_polycont=ybeg_poly
         yend_polycont=ybeg_polycont+0.33
         ybeg_temp=ybeg_poly+0.29 #3.41
         ybeg_temp1_poly=ybeg_poly+0.31 #3.43
         yend_temp1_poly=ybeg_temp1_poly+0.47 #3.9
         
         polycont_thick=0.13
         
         xbeg_salblock=1.92
         xend_salblock=7.55
         ybeg_salblock=1.92
         xbeg_redbulay=0.91
         xend_redbulay=8.67
         pwell_offset=1.09
         stepX=xend_redbulay-xbeg_redbulay-2.22
         ybeg_temp2_poly=ybeg_poly+(yend_polycont-ybeg_polycont)+w+(yend_temp1_poly-ybeg_temp1_poly)+0.2 #5.2
         
         yend_temp2_poly= ybeg_poly+(yend_polycont-ybeg_polycont)+w+2*(yend_temp1_poly-ybeg_temp1_poly)+0.2 #5.7
         yend_temp=ybeg_poly+(yend_polycont-ybeg_polycont)+(yend_temp2_poly-ybeg_temp2_poly)+w+(yend_temp1_poly-ybeg_temp1_poly)+0.2 #5.68
         yend_poly=ybeg_poly+2*(yend_polycont-ybeg_polycont)+(yend_temp2_poly-ybeg_temp2_poly)+w+(yend_temp1_poly-ybeg_temp1_poly)+0.2 #5.98
         yend_salblock=yend_poly+1.11
         xanz=fix((w-2*cont_Activ_overRec+cont_dist)/(cont_size+cont_dist)+epsilon)
         w1=xanz*(cont_size+cont_dist)-cont_dist+cont_Activ_overRec
         xoffset=(w-w1)/2
         xoffset=GridFix(xoffset)
         diffoffset=0
         redbulay_offset=0.64
         nbulay_offset=0.84
         ybeg_pwell=ybeg_poly-pwell_offset
         yend_pwell=yend_poly+pwell_offset
         ybeg_redbulay=ybeg_pwell-act_offset-redbulay_offset+0.03
         yend_redbulay=yend_pwell+act_offset+redbulay_offset+0.03
         stepY=yend_redbulay-ybeg_redbulay-1.82-2.93-0.09
         nbulay_width=1
         if w<contActMin:
             xoffset=0
             diffoffset=(contActMin-w)/2
             diffoffset=Snap(diffoffset)
         lcon=w-2*cont_Activ_overRec
         distc=cont_size+cont_dist
         ncont=fix((w-2*cont_Activ_overRec+cont_dist)/(cont_size+cont_dist)+epsilon)
         if zerop(ncont):
            ncont=1
            
         diff_cont_offset = GridFix((w-2*cont_Activ_overRec-ncont*cont_size-(ncont-1)*cont_dist)/2)
         xbeg=0
         # draw the cont row
         for yindex in range(int(math.floor(Ny))):
            for xindex in range(int(math.floor(Nx))):
                xcont_beg = xdiff_beg+cont_Activ_overRec
                ycont_beg =ybeg_poly+(yend_polycont-ybeg_polycont)+(yend_temp1_poly-ybeg_temp1_poly) #ydiff_beg+cont_Activ_overRec
                ycont_cnt = ycont_beg+diffoffset+diff_cont_offset
                xcont_end = xcont_beg+cont_size
                SDcont_offset=0.7
                # calculate bot and top cont position
                yMet1 = ycont_cnt-endcap+0.5;#SDcont_offset #0.2
                yMet2 = ycont_cnt+w +0.28 #cont_size +(ncont-1)*distc #+endcap
                contactArray(self, 0, Cont_Layer, xcont_beg+xindex*stepX-0.09, yMet1+yindex*stepY-0.13, xcont_end+xindex*stepX-0.045, yMet2+yindex*stepY-SDcont_offset+0.26, 0, cont_Activ_overRec, cont_size, cont_dist)
                contactArray(self, 0, Cont_Layer, xcont_beg+source_offset+xindex*stepX-0.09, yMet1+yindex*stepY-0.13, xcont_end+source_offset+xindex*stepX-0.045, yMet2+yindex*stepY-SDcont_offset+0.26, 0, cont_Activ_overRec, cont_size, cont_dist)
                
                contactArray(self, 0, via1_layer, xcont_beg+xindex*stepX-0.155, yMet1+yindex*stepY-0.18, xcont_end+xindex*stepX-0.08, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, 0.19, 0.22)
                contactArray(self, 0, via1_layer, xcont_beg+source_offset+xindex*stepX-0.055, yMet1+yindex*stepY-0.18, xcont_end+source_offset+xindex*stepX+0.02, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, 0.19, 0.22)
                
                
                dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.115, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+xindex*stepX-0.07, yMet2+yindex*stepY-SDcont_offset+0.29))
                dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-0.07, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+source_offset+xindex*stepX-0.025, yMet2+yindex*stepY-SDcont_offset+0.29))
                if xindex==0 and yindex==0:
                	MkPin(self, 'S', 3, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.115, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+xindex*stepX-0.07, yMet2+yindex*stepY-SDcont_offset+0.29), metal1_layer_pin)

                Scont_Rect1=dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.08, yMet1+yindex*stepY-0.16, xbeg_poly+xindex*stepX-0.01, yMet2+yindex*stepY-SDcont_offset+0.29))
                Scont_Rect2=dbCreateRect(self, metal1_layer, Box(xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+0.03, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+source_offset+xindex*stepX-0.06, yMet2+yindex*stepY-SDcont_offset+0.29))
                dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.115, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+xindex*stepX-0.07, yMet2+yindex*stepY-SDcont_offset+0.29))
                dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-0.07, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+source_offset+xindex*stepX-0.025, yMet2+yindex*stepY-SDcont_offset+0.29))
                if Ny>1 or Nx>1:
                	
                	dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.115, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+xindex*stepX-0.07, yMet2+yindex*stepY-SDcont_offset+0.29))
                	dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-0.07, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+source_offset+xindex*stepX-0.025, yMet2+yindex*stepY-SDcont_offset+0.29))
                	contactArray(self, 0, via2_layer, xcont_beg+xindex*stepX-0.155, yMet1+yindex*stepY-0.18, xcont_end+xindex*stepX-0.08, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, 0.19, 0.22)
                	contactArray(self, 0, via2_layer, xcont_beg+source_offset+xindex*stepX-0.055, yMet1+yindex*stepY-0.18, xcont_end+source_offset+xindex*stepX+0.02, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, 0.19, 0.22)
                

                #*****************************************************************
                #                     Drain Contact
                #******************************************************************
                # draw the cont row
                xcont_beg = xdiff_beg+cont_Activ_overRec+l+Ld+Lg
                ycont_beg = ydiff_beg+cont_Activ_overRec
                ycont_cnt = ycont_beg+diffoffset+diff_cont_offset
                xcont_end = xcont_beg+cont_size

                # draw contacts
                # LI and Metall
                contactArray(self, 0, Cont_Layer, xcont_beg+xindex*stepX-0.09, yMet1+yindex*stepY-0.13, xcont_end+xindex*stepX-0.09, yMet2+yindex*stepY-SDcont_offset+0.26, 0, cont_Activ_overRec, cont_size, cont_dist)
                contactArray(self, 0, Cont_Layer, xcont_beg+drain_offset+xindex*stepX-0.09, yMet1+yindex*stepY-0.13, xcont_end+drain_offset+xindex*stepX-0.09, yMet2+yindex*stepY-SDcont_offset+0.26, 0, cont_Activ_overRec, cont_size, cont_dist)
                
                contactArray(self, 0, via1_layer, xcont_beg+xindex*stepX-0.14, yMet1+yindex*stepY-0.18, xcont_end+xindex*stepX-0.11, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, 0.19, 0.22)
                contactArray(self, 0, via1_layer, xcont_beg+drain_offset+xindex*stepX-0.07, yMet1+yindex*stepY-0.18, xcont_end+drain_offset+xindex*stepX-0.04, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, 0.19, 0.22)
                if Ny>1 or Nx>1:
                	contactArray(self, 0, via2_layer, xcont_beg+xindex*stepX-0.14, yMet1+yindex*stepY-0.18, xcont_end+xindex*stepX-0.11, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, 0.19, 0.22)
                	contactArray(self, 0, via2_layer, xcont_beg+drain_offset+xindex*stepX-0.07, yMet1+yindex*stepY-0.18, xcont_end+drain_offset+xindex*stepX-0.04, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, 0.19, 0.22)
                
                	contactArray(self, 0, via3_layer, xcont_beg+xindex*stepX-0.14, yMet1+yindex*stepY-0.18, xcont_end+xindex*stepX-0.11, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, 0.19, 0.22)
                	contactArray(self, 0, via3_layer, xcont_beg+drain_offset+xindex*stepX-0.07, yMet1+yindex*stepY-0.18, xcont_end+drain_offset+xindex*stepX-0.04, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, 0.19, 0.22)
                
                	contactArray(self, 0, via4_layer, xcont_beg+xindex*stepX-0.14, yMet1+yindex*stepY-0.18, xcont_end+xindex*stepX-0.11, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, 0.19, 0.22)
                	contactArray(self, 0, via4_layer, xcont_beg+drain_offset+xindex*stepX-0.07, yMet1+yindex*stepY-0.18, xcont_end+drain_offset+xindex*stepX-0.04, yMet2+yindex*stepY-SDcont_offset+0.31, 0, cont_Activ_overRec, 0.19, 0.22)
                
                Dcont_Rect1=dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.1, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.08, yMet2+yindex*stepY-SDcont_offset+0.29))
                if xindex==0 and yindex==0:
                	MkPin(self, 'D', 1, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.12, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.06, yMet2+yindex*stepY-SDcont_offset+0.29), metal1_layer_pin)
                dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.12, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.06, yMet2+yindex*stepY-SDcont_offset+0.29))
                dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.12, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.06, yMet2+yindex*stepY-SDcont_offset+0.29))
                if Ny>1 or Nx>1:
                	dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.12, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.06, yMet2+yindex*stepY-SDcont_offset+0.29))
                	dbCreateRect(self, metal4_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.12, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.06, yMet2+yindex*stepY-SDcont_offset+0.29))
                Dcont_Rect2=dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+drain_offset+xindex*stepX-0.08, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.08, yMet2+yindex*stepY-SDcont_offset+0.29))
                dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+xindex*stepX-0.08, yMet1+yindex*stepY-0.16, xcont_end+cont_metal1_over+drain_offset+xindex*stepX-0.08, yMet2+yindex*stepY-SDcont_offset+0.29))
                #if w > contActMin :
                #  MkPin(self, 'D', 3, Box(xcont_beg-cont_metal1_over, yMet1, xcont_end+cont_metal1_over, yMet2), metal1_layer)
                #else :
                #  MkPin(self, 'D', 3, Box(xcont_beg-cont_metal1_over, yMet1, xcont_end+cont_metal1_over, yMet2), metal1_layer)
                #********************************************************************
                #                Gate Contact
                #********************************************************************
                ymet2_offset=0.12
                cont_lay_yoffset=0.31
                contactArray(self, 0, Cont_Layer, xbeg_polycont+xindex*stepX+0.05, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.07, xend_polycont+xindex*stepX+0.05, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.03, 0, cont_Activ_overRec, cont_size, 0.6*(yend_temp-ybeg_temp))
                contactArray(self, 0, via1_layer, xbeg_polycont+xindex*stepX+0.05, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.055, xend_polycont+xindex*stepX+0.05, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.045, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                if Ny>1 or Nx>1:
                	contactArray(self, 0, via2_layer, xbeg_polycont+xindex*stepX+0.05, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.055, xend_polycont+xindex*stepX+0.05, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.045, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                	contactArray(self, 0, via3_layer, xbeg_polycont+xindex*stepX+0.05, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.055, xend_polycont+xindex*stepX+0.05, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.045, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                gate_cont_rect1=Rect(metal1_layer, Box(xbeg_polycont+xindex*stepX+0.05, ybeg_poly+yindex*stepY+0.05, xend_polycont+xindex*stepX+0.05,yend_poly+yindex*stepY+0.01))
                gate_cont_rect2=Rect(metal1_layer, Box(xbeg_polycont+xindex*stepX+0.05,ybeg_temp+yindex*stepY+0.06,xend_polycont+xindex*stepX+0.05,yend_temp+yindex*stepY+0.04))
                gate_cont_1=dbLayerXor( metal1_layer, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
                #***************************************************************************************
                gate_cont_rect1=Rect(metal2_layer_drawing, Box(xbeg_polycont+xindex*stepX+0.05, ybeg_poly+yindex*stepY+0.05, xend_polycont+xindex*stepX+0.05,yend_poly+yindex*stepY+0.01))
                gate_cont_rect2=Rect(metal2_layer_drawing, Box(xbeg_polycont+xindex*stepX+0.05,ybeg_temp+yindex*stepY+0.06,xend_polycont+xindex*stepX+0.05,yend_temp+yindex*stepY+0.04))
                gate_cont_1=dbLayerXor(metal2_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
         
                gate_cont_rect1=Rect(metal2_layer_drawing, Box(xbeg_polycont+xindex*stepX+0.05, ybeg_poly-ymet2_offset+yindex*stepY+0.1, xend_polycont+xindex*stepX+0.05,yend_poly+ymet2_offset+yindex*stepY-0.04))
                gate_cont_rect2=Rect(metal2_layer_drawing, Box(xbeg_polycont+xindex*stepX+0.05,ybeg_temp+ymet2_offset+yindex*stepY+0.07,xend_polycont+xindex*stepX+0.05,yend_temp-ymet2_offset+yindex*stepY+0.03))
                gate_cont_1=dbLayerXor(metal2_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
                #*****************************************************************************************
                if Ny>1 or Nx>1:
                	gate_cont_rect1=Rect(metal3_layer_drawing, Box(xbeg_polycont+xindex*stepX+0.05, ybeg_poly+yindex*stepY+0.05, xend_polycont+xindex*stepX+0.05,yend_poly+yindex*stepY+0.01))
                	gate_cont_rect2=Rect(metal3_layer_drawing, Box(xbeg_polycont+xindex*stepX+0.05,ybeg_temp+yindex*stepY+0.06,xend_polycont+xindex*stepX+0.05,yend_temp+yindex*stepY+0.04))
                	gate_cont_1=dbLayerXor(metal3_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                	dbDeleteObject(gate_cont_rect1)
                	dbDeleteObject(gate_cont_rect2)
         
                	gate_cont_rect1=Rect(metal3_layer_drawing, Box(xbeg_polycont+xindex*stepX+0.05, ybeg_poly-ymet2_offset+yindex*stepY+0.1, xend_polycont+xindex*stepX+0.05,yend_poly+ymet2_offset+yindex*stepY-0.04))
                	gate_cont_rect2=Rect(metal3_layer_drawing, Box(xbeg_polycont+xindex*stepX+0.05,ybeg_temp+ymet2_offset+yindex*stepY+0.07,xend_polycont+xindex*stepX+0.05,yend_temp-ymet2_offset+yindex*stepY+0.03))
                	gate_cont_1=dbLayerXor(metal3_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                	dbDeleteObject(gate_cont_rect1)
                	dbDeleteObject(gate_cont_rect2)
                #***************************************************************************************
                contactArray(self, 0, Cont_Layer, xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.07, xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.03, 0, cont_Activ_overRec, cont_size, 0.6*(yend_temp-ybeg_temp))
                contactArray(self, 0, via1_layer, xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.055, xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.045, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                if Ny>1 or Nx>1:
                	contactArray(self, 0, via2_layer, xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.055, xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.045, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                	contactArray(self, 0, via3_layer, xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07, ybeg_temp-cont_lay_yoffset+yindex*stepY+0.055, xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07, yend_temp+cont_lay_yoffset+diffoffset*2+yindex*stepY+0.045, 0, cont_Activ_overRec, 0.19, 0.6*(yend_temp-ybeg_temp))
                gate_cont_rect1=Rect(metal1_layer,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07,ybeg_poly+yindex*stepY+0.05,xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07,yend_poly+yindex*stepY+0.01))
                gate_cont_rect2=Rect(metal1_layer, Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07,ybeg_temp+yindex*stepY+0.06,xend_polycont+2*(Ld+Lg) +drain_offset+xindex*stepX+0.07,yend_temp+yindex*stepY+0.04))
                gate_cont_2=dbLayerXor(metal1_layer, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
                #********************************************************************************************
                gate_cont_rect1=Rect(metal2_layer_drawing,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07,ybeg_poly+yindex*stepY+0.05,xend_polycont+2*(Ld+Lg)+xindex*stepX+drain_offset+0.07,yend_poly+yindex*stepY+0.01))
                gate_cont_rect2=Rect(metal2_layer_drawing, Box(xbeg_polycont+2*(Ld+Lg)+xindex*stepX+drain_offset+0.07,ybeg_temp+yindex*stepY+0.06,xend_polycont+2*(Ld+Lg)+xindex*stepX+drain_offset+0.07,yend_temp+yindex*stepY+0.04))
                gate_cont_2=dbLayerXor(metal2_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
         
                gate_cont_rect1=Rect(metal2_layer_drawing,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07,ybeg_poly-ymet2_offset+yindex*stepY+0.1,xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07,yend_poly+ymet2_offset+yindex*stepY-0.04))
                gate_cont_rect2=Rect(metal2_layer_drawing, Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07,ybeg_temp+ymet2_offset+yindex*stepY+0.07,xend_polycont+2*(Ld+Lg) +drain_offset+xindex*stepX+0.07,yend_temp-ymet2_offset+yindex*stepY+0.03))
                gate_cont_2=dbLayerXor(metal2_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                dbDeleteObject(gate_cont_rect1)
                dbDeleteObject(gate_cont_rect2)
                #****************************************************************
                if Ny>1 or Nx>1:
                	gate_cont_rect1=Rect(metal3_layer_drawing,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07,ybeg_poly+yindex*stepY+0.05,xend_polycont+2*(Ld+Lg)+xindex*stepX+drain_offset+0.07,yend_poly+yindex*stepY+0.01))
                	gate_cont_rect2=Rect(metal3_layer_drawing, Box(xbeg_polycont+2*(Ld+Lg)+xindex*stepX+drain_offset+0.07,ybeg_temp+yindex*stepY+0.06,xend_polycont+2*(Ld+Lg)+xindex*stepX+drain_offset+0.07,yend_temp+yindex*stepY+0.04))
                	gate_cont_2=dbLayerXor(metal3_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                	dbDeleteObject(gate_cont_rect1)
                	dbDeleteObject(gate_cont_rect2)
         
                	gate_cont_rect1=Rect(metal3_layer_drawing,Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07,ybeg_poly-ymet2_offset+yindex*stepY+0.1,xend_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07,yend_poly+ymet2_offset+yindex*stepY-0.04))
                	gate_cont_rect2=Rect(metal3_layer_drawing, Box(xbeg_polycont+2*(Ld+Lg)+drain_offset+xindex*stepX+0.07,ybeg_temp+ymet2_offset+yindex*stepY+0.07,xend_polycont+2*(Ld+Lg) +drain_offset+xindex*stepX+0.07,yend_temp-ymet2_offset+yindex*stepY+0.03))
                	gate_cont_2=dbLayerXor(metal3_layer_drawing, gate_cont_rect1, gate_cont_rect2)
                	dbDeleteObject(gate_cont_rect1)
                	dbDeleteObject(gate_cont_rect2)
                #**************************************************************
                #
                #     Gate Poly1
                #
                #***************************************************************
                if (Ny>1):
                	if yindex==0:
                		Rect(poly_layer, Box(xbeg_poly+xindex*stepX,ybeg_poly-0.05+yindex*stepY,xend_poly+xindex*stepX,ybeg_poly-0.05+yindex*stepY+0.09))
                	elif yindex==Ny-1:
                		Rect(poly_layer, Box(xbeg_poly+xindex*stepX,yend_poly+0.11+yindex*stepY-0.09,xend_poly+xindex*stepX,yend_poly+0.11+yindex*stepY))
                	polyRect1=Rect(poly_layer, Box(xbeg_poly+xindex*stepX,ybeg_poly-0.05+yindex*stepY+0.09,xend_poly+xindex*stepX,yend_poly+0.11+yindex*stepY-0.09))
                	polyRect2=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX, ybeg_temp1_poly+0.05+yindex*stepY,xend_poly+xindex*stepX,yend_temp1_poly+yindex*stepY+0.05))
                	polyRect3=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX,ybeg_temp2_poly+yindex*stepY+0.03,xend_poly+xindex*stepX,yend_temp2_poly+0.03+yindex*stepY))
                	temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                	poly1=dbLayerXor(poly_layer, temp,polyRect3)
                else:
                	polyRect1=Rect(poly_layer, Box(xbeg_poly+xindex*stepX,ybeg_poly-0.05+yindex*stepY,xend_poly+xindex*stepX,yend_poly+0.11+yindex*stepY))
                	polyRect2=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX, ybeg_temp1_poly+0.05+yindex*stepY,xend_poly+xindex*stepX,yend_temp1_poly+yindex*stepY+0.05))
                	polyRect3=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX,ybeg_temp2_poly+yindex*stepY+0.03,xend_poly+xindex*stepX,yend_temp2_poly+0.03+yindex*stepY))
                	temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                	poly1=dbLayerXor(poly_layer, temp,polyRect3)
                dbDeleteObject(polyRect1)
                dbDeleteObject(temp)
                dbDeleteObject(polyRect2)
                dbDeleteObject(polyRect3)
                if xindex==0 and yindex==0:
                	MkPin(self, 'G', 2, Box(xbeg_poly+xindex*stepX,yend_temp1_poly+yindex*stepY+0.05,xend_poly+xindex*stepX,ybeg_temp2_poly+yindex*stepY+0.03), poly_layer_pin)
                #*************************************************************
                #
                #         Gate Poly2
                #
                #*************************************************************
                poly2_xoffset=0.02
                if (Ny>1):
                	if yindex==0:
                		Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_poly-0.05+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_poly-0.05+yindex*stepY+0.09))
                	elif yindex==Ny-1:
                		Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,yend_poly+0.11+yindex*stepY-0.09,xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,yend_poly+0.11+yindex*stepY))
                	
                	polyRect1=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_poly-0.05+yindex*stepY+0.09,xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,yend_poly+0.11+yindex*stepY-0.09))
                	polyRect2=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset, ybeg_temp1_poly+0.05+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset,yend_temp1_poly+yindex*stepY+0.05))
                	polyRect3=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_temp2_poly+yindex*stepY+0.03,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset,yend_temp2_poly+0.03+yindex*stepY))
                	temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                	poly2=dbLayerXor(poly_layer, temp,polyRect3)
                
                else: 
                	polyRect1=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_poly-0.05+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,yend_poly+0.11+yindex*stepY))
                	polyRect2=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset, ybeg_temp1_poly+0.05+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset,yend_temp1_poly+yindex*stepY+0.05))
                	polyRect3=Rect(poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset,ybeg_temp2_poly+yindex*stepY+0.03,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset,yend_temp2_poly+0.03+yindex*stepY))
                	temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                	poly2=dbLayerXor(poly_layer, temp,polyRect3)
                dbDeleteObject(polyRect1)
                dbDeleteObject(polyRect2)
                dbDeleteObject(polyRect3)
                dbDeleteObject(temp)

                #*********************************************************************
                #                     salBlock
                #
                #*************************************************************
                if Ny>1 or Nx>1:
                	salblockRect1=dbCreateRect(self, salBlock_layer, Box(xbeg_salblock+xindex*stepX+0.06+0.2, ybeg_salblock+yindex*stepY+1.09, xend_salblock+xindex*stepX+0.05-0.2, yend_salblock+yindex*stepY+0.1-1.09))
                	dbCreateRect(self, salBlock_layer, Box(xbeg_salblock+xindex*stepX+0.06+0.2, ybeg_salblock, xend_salblock+xindex*stepX+0.05-0.2, ybeg_salblock+1.09))
                	dbCreateRect(self, salBlock_layer, Box(xbeg_salblock+xindex*stepX+0.06+0.2, yend_salblock+(Ny-1)*stepY+0.1-1.09, xend_salblock+xindex*stepX+0.05-0.2, yend_salblock+(Ny-1)*stepY+0.1))
                	dbCreateRect(self, salBlock_layer, Box(xbeg_salblock+0.06, ybeg_salblock, xbeg_salblock+0.06+0.2, yend_salblock+(Ny-1)*stepY+0.1))
                	dbCreateRect(self, salBlock_layer, Box(xend_salblock+(Nx-1)*stepX+0.05-0.2, ybeg_salblock, xend_salblock+(Nx-1)*stepX+0.05, yend_salblock+(Ny-1)*stepY+0.1))
                else:
                	salblockRect1=dbCreateRect(self, salBlock_layer, Box(xbeg_salblock+xindex*stepX+0.06, ybeg_salblock+yindex*stepY, xend_salblock+xindex*stepX+0.05, yend_salblock+yindex*stepY+0.1))
                polyRect1=dbCreateRect(self, poly_layer, Box(xbeg_poly+xindex*stepX-0.01,ybeg_poly-0.06+yindex*stepY,xend_poly+xindex*stepX+0.01,yend_poly+0.12+yindex*stepY))
                polyRect2=dbCreateRect(self, poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX+0.01, ybeg_temp1_poly+0.06+yindex*stepY,xend_poly+xindex*stepX+0.01,yend_temp1_poly+yindex*stepY+0.13))
                polyRect3=Rect(poly_layer, Box(xbeg_poly+polycont_thick+xindex*stepX+0.01,ybeg_temp2_poly+yindex*stepY-0.05,xend_poly+xindex*stepX+0.01,yend_temp2_poly+0.02+yindex*stepY))
                temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                poly1_sal=dbLayerXor(poly_layer, temp,polyRect3)
                dbDeleteObject(polyRect1)
                dbDeleteObject(temp)
                dbDeleteObject(polyRect2)
                dbDeleteObject(polyRect3)
                
                poly2_xoffset=0.02
                polyRect1=dbCreateRect(self, poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset-0.01,ybeg_poly-0.06+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset+0.01,yend_poly+0.12+yindex*stepY))
                polyRect2=dbCreateRect(self, poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset-0.01, ybeg_temp1_poly+0.06+yindex*stepY,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset-0.01,yend_temp1_poly+yindex*stepY+0.13))
                polyRect3=dbCreateRect(self, poly_layer, Box(xbeg_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+poly2_xoffset-0.01,ybeg_temp2_poly+yindex*stepY-0.05,xend_poly+2*(Ld+Lg)+drain_offset-polycont_thick+xindex*stepX+poly2_xoffset-0.01,yend_temp2_poly+0.02+yindex*stepY))
                temp=dbLayerXor(poly_layer, polyRect1,polyRect2)
                poly2_sal=dbLayerXor(poly_layer, temp,polyRect3)
                dbDeleteObject(polyRect1)
                dbDeleteObject(polyRect2)
                dbDeleteObject(polyRect3)
                dbDeleteObject(temp)
                
                temp1=dbLayerXor(salBlock_layer, salblockRect1,Scont_Rect1)
                dbDeleteObject(salblockRect1)
                temp2=dbLayerXor(salBlock_layer, temp1,Scont_Rect2)
                dbDeleteObject(temp1)
                temp3=dbLayerXor(salBlock_layer, temp2,Dcont_Rect1)
                dbDeleteObject(temp2)
                #temp4=dbLayerXor(salBlock_layer, temp3,Dcont_Rect2)
                #dbDeleteObject(temp3)
                temp5=dbLayerXor(salBlock_layer, temp3,poly1_sal)
                dbDeleteObject(temp3)
                salblockRect=dbLayerXor(salBlock_layer, temp5,poly2_sal)
                dbDeleteObject(temp5)
                dbDeleteObject(Scont_Rect1)
                dbDeleteObject(Dcont_Rect1)
                dbDeleteObject(Scont_Rect2)
                dbDeleteObject(poly1_sal)
                dbDeleteObject(poly2_sal)
                dbCreateRect(self, salBlock_layer, Box(xbeg_poly+xindex*stepX-0.09, yMet1+yindex*stepY-0.16, xbeg_poly+xindex*stepX-0.01, yMet1+yindex*stepY-0.08))
                dbCreateRect(self, salBlock_layer, Box(xbeg_poly+xindex*stepX-0.09, yMet2+yindex*stepY-SDcont_offset+0.21, xbeg_poly+xindex*stepX-0.01, yMet2+yindex*stepY-SDcont_offset+0.29))
                dbCreateRect(self, salBlock_layer, Box(xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+0.03, yMet1+yindex*stepY-0.16, xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+0.11, yMet1+yindex*stepY-0.08))
                dbCreateRect(self, salBlock_layer, Box(xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+0.03, yMet2+yindex*stepY-SDcont_offset+0.21, xend_poly+2*(Ld+Lg)+drain_offset+xindex*stepX+0.11, yMet2+yindex*stepY-SDcont_offset+0.29))
                
                # *********************PWell**************************************
                pwell_block_width=2.94
                xbeg_pwell= xbeg_poly+0.5*(xend_poly-xbeg_poly)+xindex*stepX-0.03 #3.26+xindex*stepX
                xend_pwell=xbeg_poly+0.5*(xend_poly-xbeg_poly)+xindex*stepX+pwell_block_width-0.03#6.2+xindex*stepX
                NLDD_offset=0.20
                xbeg_NLDD=3.5+xindex*stepX
                xend_NLDD=5.96+xindex*stepX
                ybeg_NLDD=yend_temp1_poly+yindex*stepY+0.1 #yMet1 -NLDD_offset-0.14
                yend_NLDD=ybeg_temp2_poly+yindex*stepY-0.1 #yMet2 -NLDD_offset#+0.16
                
                dbCreateRect(self, P_Well, Box(xbeg_pwell-0.06,ybeg_pwell+yindex*stepY+0.04, xend_pwell-0.06,yend_pwell+yindex*stepY+0.02))
                dbCreateRect(self, NLDD_Layer, Box(xbeg_NLDD-0.04, ybeg_NLDD+0.05, xend_NLDD+0.16, yend_NLDD+0.03))
                dbCreateRect(self, Next_layer, Box(2.58+xindex*stepX, ybeg_NLDD+0.05, 3.41+xindex*stepX,yend_NLDD+0.03))
                dbCreateRect(self, Next_layer, Box(6.17+xindex*stepX, ybeg_NLDD+0.05, 7.00+xindex*stepX,yend_NLDD+0.03))
                dbCreateRect(self, nSD_layer_drawing, Box(2.68+xindex*stepX, ybeg_NLDD+0.15, 3.59+xindex*stepX,yend_NLDD-0.07))
                dbCreateRect(self, nSD_layer_drawing, Box(4.36+xindex*stepX, ybeg_NLDD+0.1, 5.22+xindex*stepX,yend_NLDD-0.02))
                dbCreateRect(self, nSD_layer_drawing, Box(5.99+xindex*stepX, ybeg_NLDD+0.15, 6.90+xindex*stepX,yend_NLDD-0.07))
                if Corn==1:
                    dbCreateRect(self, Next_layer, Box(2.58+xindex*stepX-0.07, ybeg_NLDD-0.02, 2.58+xindex*stepX+0.125, ybeg_NLDD+0.05+0.1+0.025))
                    dbCreateRect(self, Next_layer, Box(2.58+xindex*stepX-0.07,yend_NLDD+0.03-0.125, 2.58+xindex*stepX+0.1+0.025,yend_NLDD+0.03+0.1-0.03))
                    dbCreateRect(self, Next_layer, Box(7.00+xindex*stepX-0.1-0.025, ybeg_NLDD+0.05-0.07, 7.00+xindex*stepX+0.07, ybeg_NLDD+0.05+0.1+0.025))
                    dbCreateRect(self, Next_layer, Box(7.00+xindex*stepX-0.1-0.025,yend_NLDD+0.03-0.125, 7.07+xindex*stepX,yend_NLDD+0.1))
                #********************************************************************
                #
                #                       Active Layer
                #
                #****************************************************************
                xbeg_act=1.44+xoffset_active
                xend_act=7.9+xoffset_active
                x_global_shift = -1.29 
                y_global_shift = -0.59
                hole_w = 0.645
                hole_h = 0.725
                #test act_full=Rect(activ_layer, Box(xbeg_act+xindex*stepX,ybeg_pwell-act_offset+yindex*stepY+0.04, xend_act+xindex*stepX,yend_pwell+act_offset+yindex*stepY+0.02))
                act_full=Rect(activ_layer, Box(xbeg_act+xindex*stepX,ybeg_pwell-act_offset+yindex*stepY, xend_act+xindex*stepX,yend_pwell+act_offset+yindex*stepY+0.02))
                #act_hole1=Rect(activ_layer, Box(2.97+xoffset_active+xindex*stepX, 2.95+yindex*stepY, 3.61+xoffset_active+xindex*stepX, 3.49+yindex*stepY))
                #act_hole2=Rect(activ_layer, Box(5.73+xoffset_active+xindex*stepX, 2.95+yindex*stepY-0.1, 6.37+xindex*stepX+xoffset_active, 3.49+yindex*stepY+0.1))
                #act_hole3=Rect(activ_layer, Box(2.97+xoffset_active+xindex*stepX, yend_pwell+act_offset-1.97-0.1+yindex*stepY, 3.61+xindex*stepX+xoffset_active, yend_pwell+act_offset-1.43+yindex*stepY+0.1))
                #act_hole4=Rect(activ_layer, Box(5.73+xindex*stepX+xoffset_active, yend_pwell+act_offset-1.97+yindex*stepY, 6.37+xindex*stepX+xoffset_active, yend_pwell+act_offset-1.43+yindex*stepY))
                
                #yega_act_hole1=Rect(activ_layer, Box(2.97+xoffset_active+xindex*stepX, 2.95+yindex*stepY, 3.61+xoffset_active+xindex*stepX, 3.49+yindex*stepY))
                #act_hole1 = Rect(activ_layer, Box(2.97+xoffset_active+xindex*stepX + x_global_shift, 2.95+yindex*stepY + y_global_shift, 2.97+xoffset_active+xindex*stepX + x_global_shift + hole_w, 2.95+yindex*stepY + y_global_shift + hole_h))
                #act_hole2=Rect(activ_layer, Box(5.73+xoffset_active+xindex*stepX, 2.95+yindex*stepY, 6.37+xindex*stepX+xoffset_active, 3.49+yindex*stepY))
                #yega_act_hole3=Rect(activ_layer, Box(2.97+xoffset_active+xindex*stepX-0.07, yend_pwell+act_offset-1.97+yindex*stepY-0.11, 3.61+xindex*stepX+xoffset_active-0.07, yend_pwell+act_offset-1.43+yindex*stepY-0.11))
                #act_hole3 = Rect(activ_layer, Box(2.97+xoffset_active+xindex*stepX + x_global_shift, yend_pwell+act_offset-1.97+yindex*stepY + y_global_shift, 2.97+xoffset_active+xindex*stepX + x_global_shift + hole_w, yend_pwell+act_offset-1.97+yindex*stepY + y_global_shift + hole_h))
                #act_hole4=Rect(activ_layer, Box(5.73+xindex*stepX+xoffset_active, yend_pwell+act_offset-1.97+yindex*stepY, 6.37+xindex*stepX+xoffset_active, yend_pwell+act_offset-1.43+yindex*stepY))


                #------------------yega_new_logic-----------------------------------------
                # Applying -1.29 (X offset) and -0.59 (Y offset) from the XOR report.
                # For Rows 2 & 3 (yindex >= 1), expanding height by 0.34 upwards and 0.34 downwards (Total 0.68).

              # --- NEW REFINED LOGIC FOR 3x3 ARRAY ---
                

                #------------------new-logic-ends-----------------------------------------

                #-------------------new_change_logic_start--------------------------------------------###
             #-------------------updated_logic_with_row3_correction-------------------------###
                if yindex == 0:
                    # DEVICE ROW 1: Hole Row 1 (Bottom) and Hole Row 2 (Top)
                    x_shift = -1.29 + 1.37 +0.1 - 0.06
                    y_shift = -0.59 + 0.6
                    
                    act_hole1 = Rect(activ_layer, Box(2.97+xoffset_active+xindex*stepX + x_shift - 0.1 +0.04 - 0.06, 2.95+yindex*stepY + y_shift, 3.61+xindex*stepX+xoffset_active + x_shift - 0.1 , 3.49+yindex*stepY + y_shift))
                    act_hole2 = Rect(activ_layer, Box(5.73+xoffset_active+xindex*stepX + x_shift - 0.1 + 0.04 - 0.06, 2.95+yindex*stepY + y_shift, 6.37+xindex*stepX+xoffset_active + x_shift  - 0.1, 3.49+yindex*stepY + y_shift))
                    act_hole3 = Rect(activ_layer, Box(2.97+xoffset_active+xindex*stepX + x_shift - 0.1 - 0.06, yend_pwell+act_offset-1.97+yindex*stepY + y_shift, 3.61+xindex*stepX+xoffset_active + x_shift - 0.1 - 0.04, yend_pwell+act_offset-1.43+yindex*stepY + y_shift - 0.128))
                    act_hole4 = Rect(activ_layer, Box(5.73+xindex*stepX+xoffset_active + x_shift - 0.1 - 0.06, yend_pwell+act_offset-1.97+yindex*stepY + y_shift, 6.37+xindex*stepX+xoffset_active + x_shift - 0.1 - 0.04, yend_pwell+act_offset-1.43+yindex*stepY + y_shift - 0.128))

                else:
                    # DEVICE ROWS 2 & 3: Hole Rows 3, 4, 5, 6
                    x_shift = -1.29 + 1.38 + 0.11 - 0.06
                    y_bot_corr = -0.59 + 0.25 
                    y_top_corr = -0.59 + 0.92 
                    
                    # --- NEW CONDITION FOR TOP-MOST DEVICE (ROW 3) ---
                    # Reducing x-start by 0.6 if yindex is 2 (Device Row 3)
                    row3_x_corr = -0.6 if yindex == 2 else 0.0
                    
                    # Lower Hole Pair (Row 3 or 5)
                    # Applied row3_x_corr ONLY to the first X coordinate
                    act_hole1 = Rect(activ_layer, Box(2.97+xoffset_active+xindex*stepX + x_shift - 0.105 + 0.055 + row3_x_corr- 0.06, 2.95+yindex*stepY + y_bot_corr - 0.325, 3.61+xindex*stepX+xoffset_active + x_shift - 0.105- 0.04, 3.49+yindex*stepY + y_top_corr - 0.345))
                    act_hole2 = Rect(activ_layer, Box(5.73+xoffset_active+xindex*stepX + x_shift - 0.105 + row3_x_corr- 0.06, 2.95+yindex*stepY + y_bot_corr - 0.325, 6.37+xindex*stepX+xoffset_active + x_shift - 0.105- 0.04, 3.49+yindex*stepY + y_top_corr - 0.345))
                    
                    # Upper Hole Pair (Row 4 or 6)
                    # Applied row3_x_corr ONLY to the first X coordinate
                    act_hole3 = Rect(activ_layer, Box(2.97+xoffset_active+xindex*stepX + x_shift - 0.03 - 0.105 + 0.055- 0.06, yend_pwell+act_offset-1.97+yindex*stepY + y_bot_corr - 0.325 + 0.6, 3.61+xindex*stepX+xoffset_active + x_shift - 0.105- 0.04, yend_pwell+act_offset-1.43+yindex*stepY + y_top_corr - 0.345))
                    act_hole4 = Rect(activ_layer, Box(5.73+xindex*stepX+xoffset_active + x_shift - 0.03 - 0.105 + 0.055- 0.06, yend_pwell+act_offset-1.97+yindex*stepY + y_bot_corr - 0.325 + 0.6, 6.37+xindex*stepX+xoffset_active + x_shift - 0.105- 0.04, yend_pwell+act_offset-1.43+yindex*stepY + y_top_corr - 0.345))
                #--------------------new_logic_end----------------------------------------------------#
                
                temp1=dbLayerXor(activ_layer, act_full,act_hole1)
                temp2=dbLayerXor(activ_layer, temp1,act_hole2)
                temp3=dbLayerXor(activ_layer, temp2,act_hole3)
                active_region=dbLayerXor(activ_layer, temp3,act_hole4)
                dbDeleteObject(act_full)
                dbDeleteObject(act_hole1)
                dbDeleteObject(act_hole2)
                dbDeleteObject(act_hole3)
                dbDeleteObject(act_hole4)
                dbDeleteObject(temp1)
                dbDeleteObject(temp2)
                dbDeleteObject(temp3)
                dbCreateRect(self, activ_layer, Box(4.42+xindex*stepX, 4.23+yindex*stepY, 4.72+xindex*stepX,4.87+yindex*stepY))
                dbCreateRect(self, activ_layer, Box(4.76+xindex*stepX, 4.23+yindex*stepY, 5.0+xindex*stepX, 4.87+yindex*stepY))
                dbCreateRect(self, activ_layer, Box(6.44+xindex*stepX,4.23+yindex*stepY,6.74+xindex*stepX,4.87+yindex*stepY))
                #*********************************************************************
                #                   pSD drawing
                #********************************************************************
                pSD_thick=0.62
                #pSD_Rect1=dbCreateRect(self,pSD_layer_drawing, Box(xbeg_act+xindex*stepX-0.1,ybeg_pwell-act_offset+yindex*stepY-0.06, xend_act+xindex*stepX+0.1,yend_pwell+act_offset+yindex*stepY+0.12))
                
                #pSD_Rect2=dbCreateRect(self,pSD_layer_drawing,Box(xbeg_act+xindex*stepX+pSD_thick-0.1, ybeg_pwell-act_offset+yindex*stepY+pSD_thick-0.06, xend_act+xindex*stepX-pSD_thick+0.1,yend_pwell+act_offset+yindex*stepY-pSD_thick+0.12))
                if Ny>1 or Nx>1:
                	if xindex==0:
                		pSD_Rect2=dbCreateRect(self,pSD_layer_drawing,Box(xbeg_act+xindex*stepX-0.1, ybeg_pwell-act_offset+pSD_thick-0.06, xbeg_act+xindex*stepX+pSD_thick-0.1,yend_pwell+act_offset+(Ny-1)*stepY-pSD_thick+0.12))
                	
                	else:
                		pSD_Rect2=dbCreateRect(self,pSD_layer_drawing,Box(xbeg_act+xindex*stepX-0.1+0.31, ybeg_pwell-act_offset+pSD_thick-0.06, xbeg_act+xindex*stepX+pSD_thick-0.11+0.2,yend_pwell+act_offset+(Ny-1)*stepY-pSD_thick+0.12))
                
                else:
                	pSD_Rect2=dbCreateRect(self,pSD_layer_drawing,Box(xbeg_act+xindex*stepX-0.1, ybeg_pwell-act_offset+yindex*stepY+pSD_thick-0.06, xbeg_act+xindex*stepX+pSD_thick-0.1,yend_pwell+act_offset+yindex*stepY-pSD_thick+0.12))
                	pSD_Rect3=dbCreateRect(self,pSD_layer_drawing,Box(xend_act+xindex*stepX-pSD_thick+0.1, ybeg_pwell-act_offset+yindex*stepY+pSD_thick-0.06, xend_act+xindex*stepX+0.1,yend_pwell+act_offset+yindex*stepY-pSD_thick+0.12))
                #pSD_layer=dbLayerXor(pSD_layer_drawing, pSD_Rect1,pSD_Rect2)
                #dbDeleteObject(pSD_Rect1)
                #dbDeleteObject(pSD_Rect2)
                #*********************************************************************
                #                   met1 ring drawing
                #********************************************************************
                met1_thick=0.3
                
                if Ny>1 or Nx>1:
                	
                	contactArray(self, 0, Cont_Layer, xend_act+(Nx-1)*stepX-met1_thick-0.11, ybeg_pwell+yindex*stepY-act_offset+2.5, xend_act+(Nx-1)*stepX-0.11, yend_pwell+act_offset+yindex*stepY-2.5, 0, cont_Activ_overRec, cont_size, cont_dist)
                	if xindex==0:
                		met1_Rect2=dbCreateRect(self,metal1_layer,Box(xbeg_act+xindex*stepX+0.11, ybeg_pwell-act_offset+yindex*stepY+met1_thick+0.15, xbeg_act+xindex*stepX+met1_thick+0.11,yend_pwell+act_offset+yindex*stepY-met1_thick-0.09))
                		contactArray(self, 0, Cont_Layer, xbeg_act+xindex*stepX+0.11, ybeg_pwell-act_offset+yindex*stepY+2.5+0.13, xbeg_act+xindex*stepX+met1_thick+0.11, yend_pwell+act_offset+yindex*stepY-2.5, 0, cont_Activ_overRec, cont_size, cont_dist)
                	else:
                		met1_Rect2=dbCreateRect(self,metal1_layer,Box(xbeg_act+xindex*stepX+0.31, ybeg_pwell-act_offset+yindex*stepY+met1_thick+0.15, xbeg_act+xindex*stepX+met1_thick+0.31,yend_pwell+act_offset+yindex*stepY-met1_thick-0.09))
                		contactArray(self, 0, Cont_Layer, xbeg_act+xindex*stepX+0.31, ybeg_pwell-act_offset+yindex*stepY+2.5+0.13-0.07, xbeg_act+xindex*stepX+met1_thick+0.31, yend_pwell+act_offset+yindex*stepY-2.5-0.07, 0, cont_Activ_overRec, cont_size, cont_dist)
                	
                else:
                	contactArray(self, 0, Cont_Layer, xbeg_act+xindex*stepX+0.11, ybeg_pwell-act_offset+0.5+0.13, xbeg_act+xindex*stepX+met1_thick+0.11, yend_pwell+act_offset+((Ny-1)*stepY)-0.5, 0, cont_Activ_overRec, cont_size, cont_dist)
                	contactArray(self, 0, Cont_Layer, xend_act+(Nx-1)*stepX-met1_thick-0.11, ybeg_pwell-act_offset+0.5, xend_act+(Nx-1)*stepX-0.11, yend_pwell+act_offset+(Ny-1)*stepY-0.5, 0, cont_Activ_overRec, cont_size, cont_dist)
                	met1_Rect2=dbCreateRect(self,metal1_layer,Box(xbeg_act+xindex*stepX+0.11, ybeg_pwell-act_offset+yindex*stepY+met1_thick+0.15, xbeg_act+xindex*stepX+met1_thick+0.11,yend_pwell+act_offset+yindex*stepY-met1_thick-0.09))
                #******************************************************************
                #                     BuLay
                #*********************************************************************
                dbCreateRect(self, redbulay, Box(xbeg_redbulay+xindex*stepX,ybeg_redbulay+yindex*stepY, xend_redbulay+xindex*stepX, yend_redbulay+yindex*stepY))
                dbCreateRect(self, INLDPWL_layer, Box(xbeg_redbulay+xindex*stepX,ybeg_redbulay+yindex*stepY, xend_redbulay+xindex*stepX,yend_redbulay+yindex*stepY))


         contactArray(self, 0, Cont_Layer, xbeg_act+0.5, yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-0.09, xend_act+(Nx-1)*stepX-0.5, yend_pwell+act_offset+(Ny-1)*stepY-0.09, cont_Activ_overRec, 0, cont_size, cont_dist)
         cont1=contactArray(self, 0, Cont_Layer, xbeg_act+0.5, ybeg_pwell-act_offset+0.15, xend_act+(Nx-1)*stepX-0.4, ybeg_pwell-act_offset+met1_thick+0.15, cont_Activ_overRec, 0, cont_size, cont_dist)
         
         met1_Rect3=dbCreateRect(self,metal1_layer,Box(xend_act+(Nx-1)*stepX-met1_thick-0.11, ybeg_pwell-act_offset+met1_thick+0.15, xend_act+(Nx-1)*stepX-0.11,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-0.09))
         #contactArray(self, 0, Cont_Layer, xend_act+(Nx-1)*stepX-met1_thick-0.11, ybeg_pwell-act_offset+0.5, xend_act+(Nx-1)*stepX-0.11, yend_pwell+act_offset+(Ny-1)*stepY-0.5, 0, cont_Activ_overRec, cont_size, cont_dist)
         #contactArray(self, 0, Cont_Layer, xbeg_act+0.11, ybeg_pwell-act_offset+(Ny-1)*stepY+0.5+0.13, xbeg_act+(Nx-1)*stepX+met1_thick+0.11, yend_pwell+act_offset+(Ny-1)*stepY-0.5, 0, cont_Activ_overRec, cont_size, cont_dist)
         #contactArray(self, 0, Cont_Layer, xend_act+(Nx-1)*stepX-met1_thick-0.11, ybeg_pwell-act_offset+0.5, xend_act+(Nx-1)*stepX-0.11, yend_pwell+act_offset+(Ny-1)*stepY-0.5, 0, cont_Activ_overRec, cont_size, cont_dist)

         dbCreateRect(self, nSD_layer_block, Box(0.06, 0, 9.52+(Nx-1)*stepX, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY+0.04))
         dbCreateRect(self, nbulay_block, Box(0.06,0,9.52+(Nx-1)*stepX,yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY+0.04))
         dbCreateRect(self, EXTBlock_layer, Box(0.06,0,9.52+(Nx-1)*stepX,yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY+0.04))

         nbulay_Rect1=dbCreateRect(self, nbulay_drawing, Box(0.06, 0, 9.52+(Nx-1)*stepX, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY+0.04))
         nbulay_Rect2=dbCreateRect(self, nbulay_drawing, Box(nbulay_width+0.06,nbulay_width,9.52+(Nx-1)*stepX-nbulay_width,yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-nbulay_width+0.04))
         nbulay=dbLayerXor(nbulay_drawing, nbulay_Rect1,nbulay_Rect2)
         dbDeleteObject(nbulay_Rect1)
         dbDeleteObject(nbulay_Rect2)
         #******************************************************************
         #                     PSD
         #********************************************************************
         pSD_Rect1=dbCreateRect(self,pSD_layer_drawing, Box(xbeg_act-0.1,ybeg_pwell-act_offset-0.06, xend_act+(Nx-1)*stepX+0.1,ybeg_pwell-act_offset+pSD_thick-0.06))
         pSD_Rect4=dbCreateRect(self,pSD_layer_drawing, Box(xbeg_act-0.1,yend_pwell+act_offset+(Ny-1)*stepY-pSD_thick+0.12, xend_act+(Nx-1)*stepX+0.1,yend_pwell+act_offset+(Ny-1)*stepY+0.12))
         pSD_Rect3=dbCreateRect(self,pSD_layer_drawing,Box(xend_act+(Nx-1)*stepX-pSD_thick+0.1, ybeg_pwell-act_offset+pSD_thick-0.06, xend_act+(Nx-1)*stepX+0.1,yend_pwell+act_offset+(Ny-1)*stepY-pSD_thick+0.12))
         #**************************************************************************
         #            Metal1_ring
         #**************************************************************************
         met1_Rect1=dbCreateRect(self,metal1_layer, Box(xbeg_act+0.11,ybeg_pwell-act_offset+0.15, xend_act+(Nx-1)*stepX-0.11,ybeg_pwell-act_offset+met1_thick+0.15))
         met1_Rect1=dbCreateRect(self,metal1_layer, Box(xbeg_act+0.11,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-0.09, xend_act+(Nx-1)*stepX-0.11,yend_pwell+act_offset+(Ny-1)*stepY-0.09))
         #*****************************************************************************************
         #          NWell Drawing
         #*****************************************************************************************
         Nwell_Rect1=dbCreateRect(self, N_Well_drawing, Box(0.06, 0, 9.4+(Nx-1)*stepX+0.12, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY+0.04))
         Nwell_Rect2=dbCreateRect(self, N_Well_drawing, Box(nbulay_width+0.06,nbulay_width,9.4+(Nx-1)*stepX-nbulay_width+0.12,yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-nbulay_width+0.04))
         Nwell=dbLayerXor(N_Well_drawing, Nwell_Rect1,Nwell_Rect2)
         dbDeleteObject(Nwell_Rect1)
         dbDeleteObject(Nwell_Rect2)
         #*****************************************************************************************
         #          Active region
         #*****************************************************************************************
         Act_Rect1=dbCreateRect(self, activ_layer, Box(0.29+xoffset_active, 0.35, 9.4+(Nx-1)*stepX-0.35+xoffset_active, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.31))
         Act_Rect2=dbCreateRect(self, activ_layer, Box(0.59+xoffset_active,0.65,9.4+(Nx-1)*stepX-0.65+xoffset_active,yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.61))
         Act=dbLayerXor(activ_layer, Act_Rect1,Act_Rect2)
         dbDeleteObject(Act_Rect1)
         dbDeleteObject(Act_Rect2)
         #*****************************************************************************************
         #          nsd drawing
         #*****************************************************************************************
         nSD_Rect1=dbCreateRect(self, nSD_layer_drawing, Box(0.31, 0.25, 9.4+(Nx-1)*stepX-0.13, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.21))
         nSD_Rect2=dbCreateRect(self, nSD_layer_drawing, Box(0.81,0.75,9.4+(Nx-1)*stepX-0.63,yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.71))
         nSD_layer=dbLayerXor(nSD_layer_drawing,nSD_Rect1,nSD_Rect2)
         dbDeleteObject(nSD_Rect1)
         dbDeleteObject(nSD_Rect2)
         #*****************************************************************************************
         #          Outer Metal ring
         #*****************************************************************************************
         met1_outring_Rect1=dbCreateRect(self, metal1_layer, Box(0.41, 0.35, 9.4+(Nx-1)*stepX-0.23, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.31))
         met1_outring_Rect2=dbCreateRect(self, metal1_layer, Box(0.71,0.65,9.4+(Nx-1)*stepX-0.53,yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.61))
         temp_met1=dbLayerXor(metal1_layer, met1_outring_Rect1,met1_outring_Rect2)
         dbDeleteObject(met1_outring_Rect1)
         dbDeleteObject(met1_outring_Rect2)
         gap=[]
         for ni in range(Ny):
         
            met1_outring_Rect3=dbCreateRect(self, metal1_layer, Box(0.41, 3.87+(0)*stepY-0.19, 0.71, 3.6+w+(Ny-1)*stepY+0.72))
            met1_outring_Rect5=dbCreateRect(self, metal1_layer, Box(0.41+4.8, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.61, 9.4+(Nx-1)*stepX-5.03, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.31))
            met1_outring_Rect6=dbCreateRect(self, metal1_layer, Box(0.41+4.8, 0.35, 9.4+(Nx-1)*stepX-5.03, 0.65))
            if (Ny>1 or Nx>1):
            	if (ni==0 ):
            		
            		contactArray(self, 0, Cont_Layer, 0.41, 0.4, 0.71, 3.65, 0, cont_Activ_overRec, cont_size, cont_dist)
            		contactArray(self, 0, Cont_Layer, 0.41, 3.87+(Ny-1)*stepY+w+0.5, 0.71, yend_pwell+act_offset+(Ny-1)*stepY+1, 0, cont_Activ_overRec, cont_size, cont_dist)
            		
            		
            		
            		
            	elif (ni==Ny-1):
            		
            		contactArray(self, 0, Cont_Layer, 9.4+(Nx-1)*stepX-0.65+0.12, 0.4, 9.4+(Nx-1)*stepX-0.35+0.12, 3.85+(0)*stepY-0.2, 0, cont_Activ_overRec, cont_size, cont_dist)
            		contactArray(self, 0, Cont_Layer, 9.4+(Nx-1)*stepX-0.65+0.12, 3.87+(Ny-1)*stepY+w+0.5, 9.4+(Nx-1)*stepX-0.35+0.12, yend_pwell+act_offset+(Ny-1)*stepY+1, 0, cont_Activ_overRec, cont_size, cont_dist)
            	            		
            		
            else:
                contactArray(self, 0, Cont_Layer, 0.41, 0.65+(ni)*stepY+1.03, 0.71, 3.85+(ni)*stepY-0.2, 0, cont_Activ_overRec, cont_size, cont_dist)
                contactArray(self, 0, Cont_Layer, 0.41, 3.87+(ni)*stepY+w+0.5, 0.71, yend_pwell+act_offset+(ni)*stepY-0.43, 0, cont_Activ_overRec, cont_size, cont_dist)
                contactArray(self, 0, Cont_Layer, 9.4+(Nx-1)*stepX-0.65+0.12, 0.65+(ni)*stepY+1.03, 9.4+(Nx-1)*stepX-0.35+0.12, 3.85+(ni)*stepY-0.2, 0, cont_Activ_overRec, cont_size, cont_dist)
                contactArray(self, 0, Cont_Layer, 9.4+(Nx-1)*stepX-0.65+0.12, 3.87+(ni)*stepY+w+0.5, 9.4+(Nx-1)*stepX-0.35+0.12, yend_pwell+act_offset+(ni)*stepY-0.43, 0, cont_Activ_overRec, cont_size, cont_dist)
            met1_outring_Rect4=dbCreateRect(self, metal1_layer, Box(9.4+(Nx-1)*stepX-0.53, 3.87+0*stepY-0.19, 9.4+(Nx-1)*stepX-0.23, 3.6+w+(Ny-1)*stepY+0.72))
            gap.append(met1_outring_Rect3)
            gap.append(met1_outring_Rect4)
            gap.append(met1_outring_Rect5)
            gap.append(met1_outring_Rect6)
         temp_met2=dbLayerXorList(metal1_layer,temp_met1,gap)
         for met1 in gap:
            met1.destroy()
         temp_met1.destroy()
         for nj in range(Nx):
            if Nx==1:
            	contactArray(self, 0, Cont_Layer, 0.65+nj*stepX+1.14, 0.35, xend_poly+0.2, 0.65, cont_Activ_overRec, 0, cont_size, cont_dist)
            	contactArray(self, 0, Cont_Layer, xend_poly+nj*stepX+2*(Lg+Ld)-0.4, 0.35, 7.81+nj*stepX-0.15, 0.65, cont_Activ_overRec, 0, cont_size, cont_dist)
            	contactArray(self, 0, Cont_Layer, 0.65+nj*stepX+1.14, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.61, xend_poly, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.31, cont_Activ_overRec, 0, cont_size, cont_dist)
            	contactArray(self, 0, Cont_Layer, xend_poly+nj*stepX+2*(Lg+Ld)-0.4, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.61, 7.81+nj*stepX-0.15, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.31, cont_Activ_overRec, 0, cont_size, cont_dist)
            else:
            	contactArray(self, 0, Cont_Layer, 1.14, 0.35, xend_poly+1.2, 0.65, cont_Activ_overRec, 0, cont_size, cont_dist)
            	contactArray(self, 0, Cont_Layer, xend_poly+(Nx-1)*stepX+2*(Lg+Ld)-1.4, 0.35, 7.81+(Nx-1)*stepX+0.5, 0.65, cont_Activ_overRec, 0, cont_size, cont_dist)
            	contactArray(self, 0, Cont_Layer, 1.14, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.61, xend_poly+1, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.31, cont_Activ_overRec, 0, cont_size, cont_dist)
            	contactArray(self, 0, Cont_Layer, xend_poly+(Nx-1)*stepX+2*(Lg+Ld)-1.4, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.61, 7.81+(Nx-1)*stepX+0.5, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY-0.31, cont_Activ_overRec, 0, cont_size, cont_dist)

         #*****************************************************************************************************************************************
         #                  Backend Metal Contacts
         #*****************************************************************************************************************************************
         
         if Ny>1 or Nx>1:
         	#*************************************Metal1 Contacts*************************************************************************************************
         	if RF==1:
         		dbCreateRect(self,metal1_layer, Box(xbeg_act+0.11-1.38,ybeg_pwell-act_offset+met1_thick-2.05, xend_act+(Nx-1)*stepX-0.11+1.38,ybeg_pwell-act_offset+2-0.75))
         		dbCreateRect(self,metal1_layer, Box(xbeg_act+0.11-1.38,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-0.91, xend_act+(Nx-1)*stepX-0.11+1.38,yend_pwell+act_offset+(Ny-1)*stepY+1.79))
         	#*************************************Metal2 Contact***************************************************************************************************
         	dbCreateRect(self,metal2_layer_drawing, Box(xbeg_act+0.96,ybeg_pwell-act_offset+met1_thick-3.5-0.85, xend_act+(Nx-1)*stepX-0.93,ybeg_pwell-act_offset+2-2.05))
         	dbCreateRect(self,metal2_layer_drawing, Box(xbeg_act+0.96,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-0.61+1, xend_act+(Nx-1)*stepX-0.93,yend_pwell+act_offset+(Ny-1)*stepY+4.09))
         	#*************************************Metal3 Contact***************************************************************************************************
         	dbCreateRect(self,metal3_layer_drawing, Box(xbeg_act+0.96,ybeg_pwell-act_offset+met1_thick-3.5-0.85, xend_act+(Nx-1)*stepX-0.93,ybeg_pwell-act_offset+2-2.05))
         	dbCreateRect(self,metal3_layer_drawing, Box(xbeg_act+0.96,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-0.61+1, xend_act+(Nx-1)*stepX-0.93,yend_pwell+act_offset+(Ny-1)*stepY+4.09))
         	#***************************************************Metal4 Contact************************************************************************************
         	dbCreateRect(self,metal4_layer_drawing, Box(xbeg_act-3.17-1.1,ybeg_pwell-act_offset+2.1-0.6, xbeg_act-0.17-1.1,yend_pwell+act_offset+(Ny-1)*stepY-met1_thick-1.11))
         	#***************************************************Metal5 Contact**************************************************************************************
         	dbCreateRect(self, metal5_layer_drawing, Box(xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX-6.5+2.82, yMet1-0.31, xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX+3.5+2.82, yMet2+(Ny-1)*stepY-SDcont_offset+0.54))
         	#***************************************************pWELL-block**********************************************************************************************
         	pblock1_Rect=dbCreateRect(self, P_Well, Box(xbeg_act-4.5, ybeg_pwell-act_offset+met1_thick-4.76, xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX+6.25, yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY+3.04))
         	pblock2_Rect=dbCreateRect(self, P_Well, Box(xbeg_act-1.5,ybeg_pwell-act_offset+met1_thick-1.76,xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX+3.25,yend_pwell+act_offset+redbulay_offset+nbulay_offset+(Ny-1)*stepY+3.04-3))
         	temp_pblock=dbLayerXor(P_Well, pblock1_Rect,pblock2_Rect)
         	dbDeleteObject(pblock1_Rect)
         	dbDeleteObject(pblock2_Rect)
         	for yindex in range(int(math.floor(Ny))):
         		for xindex in range(int(math.floor(Nx))):
         			#******************************Metal1************************************************************************
         			dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+xindex*stepX-2.04, ybeg_pwell-act_offset+0.21+0.74, xcont_end+cont_metal1_over+xindex*stepX-1.84, yend_pwell+act_offset+(Ny-1)*stepY-0.21-0.68))
         			dbCreateRect(self, metal1_layer, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-1.7, ybeg_pwell-act_offset+0.21+0.74, xcont_end+cont_metal1_over+source_offset+xindex*stepX-1.5, yend_pwell+act_offset+(Ny-1)*stepY-0.21-0.68))
         			if RF==1:
         				if xindex >0:
         					dbCreateRect(self,metal1_layer, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45-0.5,yend_pwell+act_offset+(Ny-1)*stepY+0.15, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.52-0.5,yend_pwell+act_offset+(Ny-1)*stepY+0.85))
         					dbCreateRect(self,metal1_layer, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45-0.5,ybeg_pwell-act_offset+met1_thick-1.15, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.52-0.5,ybeg_pwell-act_offset+met1_thick-0.45))
         			
         			#*******************************Metal2****************************************************************************
         			dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-2.04, ybeg_pwell-act_offset-2.8, xcont_end+cont_metal1_over+xindex*stepX-1.84, yend_pwell+act_offset+(Ny-1)*stepY+2.8))
         			dbCreateRect(self, metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-1.7, ybeg_pwell-act_offset-2.8, xcont_end+cont_metal1_over+source_offset+xindex*stepX-1.5, yend_pwell+act_offset+(Ny-1)*stepY+2.8))
         			if RF==1:
         				
         				if xindex >0:
         					dbCreateRect(self,metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45-0.5,yend_pwell+act_offset+(Ny-1)*stepY+0.15, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.52-0.5,yend_pwell+act_offset+(Ny-1)*stepY+0.85))
         					dbCreateRect(self,metal2_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45-0.5,ybeg_pwell-act_offset+met1_thick-1.15, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.52-0.5,ybeg_pwell-act_offset+met1_thick-0.45))
         					contactArray(self, 0, via1_layer, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.4-0.5,yend_pwell+act_offset+(Ny-1)*stepY+0.13, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.57-0.5,yend_pwell+act_offset+(Ny-1)*stepY+0.87, 0.0, cont_Activ_overRec, 0.19, 0.22)
         					contactArray(self, 0, via1_layer, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.4-0.5,ybeg_pwell-act_offset+met1_thick-1.17, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.57-0.5,ybeg_pwell-act_offset+met1_thick-0.43, 0.0, cont_Activ_overRec, 0.19, 0.22)
         			#*****************************************Metal3*******************************************************************
         			dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+xindex*stepX-2.04, ybeg_pwell-act_offset-2.8, xcont_end+cont_metal1_over+xindex*stepX-1.84, yend_pwell+act_offset+(Ny-1)*stepY+2.8))
         			dbCreateRect(self, metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-1.7, ybeg_pwell-act_offset-2.8, xcont_end+cont_metal1_over+source_offset+xindex*stepX-1.5, yend_pwell+act_offset+(Ny-1)*stepY+2.8))
         			if RF==1:
         				if xindex >0:
         					dbCreateRect(self,metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45-0.5,yend_pwell+act_offset+(Ny-1)*stepY+0.15, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.52-0.5,yend_pwell+act_offset+(Ny-1)*stepY+0.85))
         					dbCreateRect(self,metal3_layer_drawing, Box(xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.45-0.5,ybeg_pwell-act_offset+met1_thick-1.15, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.52-0.5,ybeg_pwell-act_offset+met1_thick-0.45))
         					contactArray(self, 0, via2_layer, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.4-0.5,yend_pwell+act_offset+(Ny-1)*stepY+0.13, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.57-0.5,yend_pwell+act_offset+(Ny-1)*stepY+0.87, 0.0, cont_Activ_overRec, 0.19, 0.22)
         					contactArray(self, 0, via2_layer, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-5.4-0.5,ybeg_pwell-act_offset+met1_thick-1.17, xcont_beg-cont_metal1_over+source_offset+xindex*stepX-3.57-0.5,ybeg_pwell-act_offset+met1_thick-0.43, 0.0, cont_Activ_overRec, 0.19, 0.22)
         			#*****************************Metal4*****************************************************************************************************
         			dbCreateRect(self, metal4_layer_drawing, Box(xbeg_act-1.4, ybeg_poly-ymet2_offset+yindex*stepY+0.07, xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX-0.025+0.145, ybeg_temp+ymet2_offset+yindex*stepY+0.04))
         			dbCreateRect(self, metal4_layer_drawing, Box(xbeg_act-1.4, yend_poly+ymet2_offset+(Ny-1)*stepY-0.01, xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX-0.025+0.145, yend_temp-ymet2_offset+(Ny-1)*stepY+0.06))
         			#********************************Metal5***************************************************************************************************
         			dbCreateRect(self, metal5_layer_drawing, Box(xbeg_act+4.1-1.7, yMet1+yindex*stepY-0.21, xend_polycont+2*(Ld+Lg)+drain_offset+poly2_xoffset+xindex*stepX+3.0, yMet2+yindex*stepY-SDcont_offset+0.44))
